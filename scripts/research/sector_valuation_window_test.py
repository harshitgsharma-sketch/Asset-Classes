#!/usr/bin/env python3
"""Backtest: does the sector model's valuation read better against the last 5 years or
against each index's whole history? (shadow scorer: scripts/sector_shadow.py)

For every index and month-end with at least 60 earlier month-ends of P/E or P/B, the
sector model's Valuation bucket (C1 primary pctl, C12 secondary pctl, C18 P/E vs median,
C3 relative P/E vs Nifty 50 norm) is scored twice with the live engine:
  5y   percentiles and median over the last 60 earlier month-ends (what the board does,
       but on NSE data rather than indexpe.in)
  all  percentiles and median over every earlier month-end since the series starts
Only past data enters a month's score. P/E and P/B are chain-linked across NSE's
consolidated switches (sector_shadow.py); a uniform rescale of a month's own history
leaves its percentile and P/E-to-median ratio unchanged, so this adds no look-ahead.

Forward returns are total return index (TRI) changes over the next 12 and 36 months,
absolute and in excess of Nifty 50 TRI. High score = expensive, so a working score has a
NEGATIVE rank correlation with forward returns.
  time-series IC   per index, Spearman(score_t, fwd return) across months; median of indices
  cross-section IC per month, Spearman across indices of score vs fwd excess return; mean
  bands           mean fwd return when score <=35 (cheap) / 35-65 / >=66 (rich)
Monthly observations overlap (12/36-month windows), so treat t-stats as rough.

  python3 -I scripts/research/sector_valuation_window_test.py   (needs pandas, numpy)
Writes research/sector-valuation-window/results.csv and prints the summary.
"""
import collections, os, sys

import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import sector_shadow as sh  # noqa: E402

def sp(a, b):
    """Spearman rank correlation without scipy."""
    return a.rank().corr(b.rank())


OUT_DIR = os.path.join(ROOT, 'research', 'sector-valuation-window')


def main():
    monthly, weekly = sh.read('board_indices_monthly.csv'), sh.read('board_indices_weekly.csv')
    ser = sh.series(monthly, sh.break_factors(weekly))
    tri = collections.defaultdict(dict)
    for r in monthly:
        v = sh.fnum(r['tri']) or sh.fnum(r['close'])
        if v: tri[r['index']][r['period']] = v

    sys.path.insert(0, sh.MODELS); os.chdir(sh.MODELS)
    import sector_oscillator as so  # noqa: E402
    cfg, _ = so.load()
    idx_cfg = {c['key']: c for c in cfg['indices']}

    def inputs(key, month, window):
        """Row dict for derive(): pe, pe_pct, pb_pct, pe_med5 as of `month`."""
        rd = {'month': month}
        for m in ('pe', 'pb'):
            s = ser[key].get(m, [])
            vals = dict(s)
            if month not in vals: continue
            hist = [v for p, v in s if p < month]
            if len(hist) < sh.MIN_HIST: continue
            if window: hist = hist[-window:]
            x = vals[month]
            rd[f'{m}_pct'] = sh.pctl(hist, x)
            if m == 'pe':
                rd['pe'], rd['pe_med5'] = x, sh.median(hist)
        return rd

    months = sorted({r['period'] for r in monthly})
    rows = []
    for month in months:
        for window, tag in ((60, '5y'), (None, 'all')):
            nifty = inputs('NIFTY50', month, window)
            for key, ci in idx_cfg.items():
                if key == 'NIFTY50': continue
                rd = inputs(key, month, window)
                if len(rd) == 1: continue
                s = so.score_index(so.derive(rd, nifty, ci), ci)
                v = s['buckets'].get('V')
                if v is not None:
                    rows.append({'month': month, 'index': key, 'tag': tag, 'score': v})
    df = pd.DataFrame(rows).pivot_table(index=['month', 'index'], columns='tag', values='score').dropna().reset_index()

    def fwd(key, month, n):
        y, m = map(int, month.split('-')); m += n
        later = f'{y + (m - 1) // 12}-{(m - 1) % 12 + 1:02d}'
        a, b = tri[key].get(month), tri[key].get(later)
        return None if a is None or b is None else b / a - 1
    for n in (12, 36):
        df[f'r{n}'] = [fwd(k, m, n) for k, m in zip(df['index'], df['month'])]
        nf = {m: fwd('NIFTY50', m, n) for m in df['month'].unique()}
        df[f'x{n}'] = df[f'r{n}'] - df['month'].map(nf)
    os.makedirs(OUT_DIR, exist_ok=True)
    df.round(4).to_csv(os.path.join(OUT_DIR, 'results.csv'), index=False)

    print(f"{df['index'].nunique()} indices, {df['month'].min()} -> {df['month'].max()}, {len(df)} index-months "
          f"(both scores need 60 months of valuation history)\n")
    print('Rank correlation of score with forward return (more negative = better):')
    print(f"{'':<52}{'5y':>8}{'all':>8}")
    summary = {}
    for col, label in (('r12', 'fwd 1y return'), ('r36', 'fwd 3y return'), ('x12', 'fwd 1y excess vs Nifty'), ('x36', 'fwd 3y excess vs Nifty')):
        d = df.dropna(subset=[col])
        ts = {t: d.groupby('index').apply(lambda g: sp(g[t], g[col]) if len(g) >= 24 else np.nan).median() for t in ('5y', 'all')}
        print(f"  time-series, median index, {label:<24}" + f"{ts['5y']:>8.2f}{ts['all']:>8.2f}")
        summary[('ts', col)] = ts
        if col.startswith('x'):
            cs = {t: d.groupby('month').apply(lambda g: sp(g[t], g[col]) if len(g) >= 6 else np.nan) for t in ('5y', 'all')}
            print(f"  cross-section, mean month, {label:<24}" + f"{cs['5y'].mean():>8.2f}{cs['all'].mean():>8.2f}"
                  f"   (share of months < 0: {(cs['5y'] < 0).mean():.0%} / {(cs['all'] < 0).mean():.0%})")
    print('\nMean forward return by score band  [5y | all]  (n = index-months)')
    for col in ('r12', 'r36', 'x12', 'x36'):
        d = df.dropna(subset=[col]); out = []
        for t in ('5y', 'all'):
            b = pd.cut(d[t], [0, 35, 65, 101], labels=['cheap<=35', 'mid', 'rich>=66'])
            g = d.groupby(b, observed=False)[col].agg(['mean', 'count'])
            out.append('  '.join(f"{i} {r['mean']*100:+5.1f}% (n{int(r['count'])})" for i, r in g.iterrows()))
        print(f"  {col}: 5y  {out[0]}\n       all {out[1]}")
    print('\nPer index, time-series rank corr with fwd 3y return [5y | all]:')
    d = df.dropna(subset=['r36'])
    for key, g in d.groupby('index'):
        if len(g) < 24: continue
        print(f"  {key:<12} {sp(g['5y'], g['r36']):+.2f} | {sp(g['all'], g['r36']):+.2f}   "
              f"{g['month'].min()}->{g['month'].max()} n{len(g)}")
    print('\nBy period: cheap(<=35) minus rich(>=66) mean fwd excess return, and cross-section IC  [5y | all]')
    for lo, hi in (('2001-01', '2015-12'), ('2016-01', '2026-12')):
        d = df[(df['month'] >= lo) & (df['month'] <= hi)]
        parts = []
        for col in ('x12', 'x36'):
            e = d.dropna(subset=[col])
            spr = [e.loc[e[t] <= 35, col].mean() - e.loc[e[t] >= 66, col].mean() for t in ('5y', 'all')]
            ic = [e.groupby('month').apply(lambda g: sp(g[t], g[col]) if len(g) >= 6 else np.nan).mean() for t in ('5y', 'all')]
            parts.append(f"{col} spread {spr[0]*100:+.1f} | {spr[1]*100:+.1f} pp, IC {ic[0]:+.2f} | {ic[1]:+.2f}")
        print(f"  {lo[:4]}-{hi[:4]}: " + ';  '.join(parts))
    late = df[df['month'] >= '2016-01'].dropna(subset=['r12'])
    print(f"\nSince 2016 only (windows have diverged): pooled rank corr with fwd 1y return  5y {sp(late['5y'], late['r12']):+.2f}"
          f"  all {sp(late['all'], late['r12']):+.2f}  (n {len(late)})")


if __name__ == '__main__':
    main()
