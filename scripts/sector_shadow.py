#!/usr/bin/env python3
"""Shadow run of the sector / size / theme scores with valuation read against each index's
whole history, next to the live scores. Changes nothing the board reads.

What the shadow swaps (everything else is the board's own input row for that month):
  pe_pct, pb_pct  percentile of this month's P/E, P/B among ALL earlier month-ends since the
                  index's valuation series starts (past-only: the month itself is not in its
                  own history). Live inputs use indexpe.in's 5-year quintile bands.
  pe_med5         the median P/E of all earlier month-ends (live: 5-year median). Rescaled to
                  the board's P/E source, so C18 = NSE P/E / NSE long-run median.
Needs 60 earlier month-ends; with less, the live value is kept and the row says so.

Two methodology breaks in NSE's valuation series are chain-linked before percentiles:
  P/E  1 Apr 2021, standalone -> consolidated earnings
  P/B  week of 29 Sep 2023, standalone -> consolidated book value
History before each break is scaled by the jump in the break week net of the price move.
Where loss-making members distort that P/E jump (factor outside 0.70-1.05: Auto, Metal, Midcap 150,
Next 50, Infra, Consumption) the Nifty 500 factor is used instead. P/E above 80 or <= 0 counts as
missing, as elsewhere in the project.

Reads models/nse-history/board_indices_{monthly,weekly,latest}.csv
(scripts/fetch_board_indices_history.py) and the live sector inputs.
Writes models/nifty-sectors-shadow-log.csv.

  python3 -I scripts/sector_shadow.py            # all input months, ranked table for the latest
"""
import csv, collections, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, 'models')
HIST = os.path.join(MODELS, 'nse-history')
OUT = os.path.join(MODELS, 'nifty-sectors-shadow-log.csv')
MIN_HIST = 60
BREAKS = {'pe': '2021-04-02', 'pb': '2023-09-29'}  # week (Friday) in which each series jumps
PE_FACTOR_OK = (0.70, 1.05)
PE_MAX = 80


def fnum(s):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else v


def read(name):
    with open(os.path.join(HIST, name), newline='') as f:
        return list(csv.DictReader(f))


def break_factors(weekly):
    """{(index, metric): factor} to multiply history before the break by."""
    by = collections.defaultdict(dict)
    for r in weekly:
        by[r['index']][r['period']] = r
    out = {}
    for idx, rows in by.items():
        ps = sorted(rows)
        for m, wk in BREAKS.items():
            if wk not in rows:
                continue
            i = ps.index(wk)
            if i == 0:
                continue
            a, b = rows[ps[i - 1]], rows[wk]
            va, vb, pa, pb_ = fnum(a[m]), fnum(b[m]), fnum(a['close']), fnum(b['close'])
            if None in (va, vb, pa, pb_) or va <= 0:
                continue
            out[(idx, m)] = (vb / va) / (pb_ / pa)
    proxy = out.get(('NIFTY500', 'pe'))
    for (idx, m), f in list(out.items()):
        if m == 'pe' and not PE_FACTOR_OK[0] <= f <= PE_FACTOR_OK[1] and proxy:
            out[(idx, m)] = proxy
            PROXIED.add(idx)
    return out


PROXIED = set()


def series(monthly, factors):
    """{index: {metric: [(period, value)]}} adjusted for the breaks, sorted by period."""
    s = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in monthly:
        for m in ('pe', 'pb'):
            v = fnum(r[m])
            if v is None or v <= 0 or (m == 'pe' and v > PE_MAX):
                continue
            f = factors.get((r['index'], m))
            if f and r['date'] < BREAKS[m]:
                v *= f
            s[r['index']][m].append((r['period'], v))
    for idx in s:
        for m in s[idx]:
            s[idx][m].sort()
    return s


def pctl(hist, x):
    below = sum(1 for v in hist if v < x)
    equal = sum(1 for v in hist if v == x)
    return 100 * (below + 0.5 * equal) / len(hist)


def median(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def main():
    monthly, weekly, latest = read('board_indices_monthly.csv'), read('board_indices_weekly.csv'), read('board_indices_latest.csv')
    factors = break_factors(weekly)
    ser = series(monthly, factors)
    month_row = {(r['index'], r['period']): r for r in monthly}
    latest_row = {r['index']: r for r in latest}

    sys.path.insert(0, MODELS)
    os.chdir(MODELS)
    import sector_oscillator as so  # noqa: E402  (reads its files relative to models/)
    cfg, df = so.load()
    idx_cfg = {c['key']: c for c in cfg['indices']}
    live = {(r['month'], r['index']): r for r in csv.DictReader(open(so.LOG))}

    rows = []
    for month, g in df.groupby('month'):
        g = g.set_index('index')
        if 'NIFTY50' not in g.index:
            continue
        shadow, nse5, info = {}, {}, {}
        for key, r in g.iterrows():
            rd = r.to_dict()
            rd['month'] = month
            r5 = dict(rd)  # same NSE data, last 5 years only: separates source from window
            cur = month_row.get((key, month)) or latest_row.get(key)  # month not finished yet -> latest day
            note = []
            for m in ('pe', 'pb'):
                hist = [v for p, v in ser[key][m] if p < month]
                x = fnum(cur[m]) if cur else None
                if x is not None and (x <= 0 or (m == 'pe' and x > PE_MAX)):
                    x = None
                if x is None or len(hist) < MIN_HIST:
                    note.append(f'{m} kept live ({len(hist)} months of history)')
                    info[(key, m)] = (None, None, len(hist), None)
                    continue
                p_all = pctl(hist, x)
                p_5y = pctl(hist[-60:], x)
                info[(key, m)] = (p_all, p_5y, len(hist), ser[key][m][0][0])
                rd[f'{m}_pct'] = round(p_all, 1)
                r5[f'{m}_pct'] = round(p_5y, 1)
                if m == 'pe':
                    board_pe = fnum(rd.get('pe'))
                    med = median(hist)
                    info[(key, 'med')] = med
                    if board_pe:
                        rd['pe_med5'] = board_pe * med / x  # keeps C18 = NSE P/E / NSE median
                        r5['pe_med5'] = board_pe * median(hist[-60:]) / x
            if key in PROXIED:
                note.append('P/E 2021 break linked with the Nifty 500 factor')
            info[(key, 'note')] = '; '.join(note)
            shadow[key] = rd
            nse5[key] = r5
        nifty, nifty5 = shadow['NIFTY50'], nse5['NIFTY50']
        n500 = shadow.get('NIFTY500', {}).get('pe')
        for key, rd in shadow.items():
            if key == 'NIFTY50' or key not in idx_cfg:
                continue
            ci = idx_cfg[key]
            rd['_n500_pe'] = nse5[key]['_n500_pe'] = n500
            s = so.score_index(so.derive(rd, nifty, ci), ci)
            s5 = so.score_index(so.derive(nse5[key], nifty5, ci), ci)
            if s['osc'] is None:
                continue
            lv = live.get((month, key), {})
            rnd = lambda v, n=1: '' if v is None else round(v, n)
            pe_all, pe_5y, n_pe, pe_from = info[(key, 'pe')]
            pb_all, pb_5y, n_pb, pb_from = info[(key, 'pb')]
            r0 = g.loc[key]
            live_pe_pct = fnum(r0.get('pe_pct'))
            k, lo, hi, pe = (fnum(r0.get(c)) for c in ('pe_band', 'pe_band_lo', 'pe_band_hi', 'pe'))
            if live_pe_pct is None and None not in (k, lo, hi, pe) and hi > lo:
                live_pe_pct = 20 * (k - 1) + 20 * min(max((pe - lo) / (hi - lo), 0), 1)
            rows.append({
                'month': month, 'index': key, 'primary': ci['primary'],
                'live_abs': lv.get('absolute', ''), 'nse5y_abs': rnd(s5['osc']), 'shadow_abs': round(s['osc'], 1),
                'diff': rnd(s['osc'] - fnum(lv.get('absolute'))) if fnum(lv.get('absolute')) is not None else '',
                'window_effect': rnd(s['osc'] - s5['osc']) if s5['osc'] is not None else '',
                'live_signal': lv.get('signal', ''), 'nse5y_signal': s5['signal'], 'shadow_signal': s['signal'],
                'live_val': lv.get('valuation', ''), 'shadow_val': rnd(s['buckets'].get('V')),
                'live_rel': lv.get('relative', ''), 'shadow_rel': rnd(s['rel']),
                'pe_pct_live': rnd(live_pe_pct), 'pe_pct_nse5y': rnd(pe_5y), 'pe_pct_all': rnd(pe_all),
                'pb_pct_live': rnd(fnum(r0.get('pb_pct'))), 'pb_pct_nse5y': rnd(pb_5y), 'pb_pct_all': rnd(pb_all),
                'pe_med5_live': rnd(fnum(r0.get('pe_med5')), 2), 'pe_med_all_nse': rnd(info.get((key, 'med')), 2),
                'pe_from': pe_from or '', 'pb_from': pb_from or '', 'note': info[(key, 'note')],
            })
    rows.sort(key=lambda r: (r['month'], r['shadow_abs']))
    with open(OUT, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    last = max(r['month'] for r in rows)
    print(f'chain-link factors (P/E Apr-2021, P/B Sep-2023), Nifty 50: '
          f"pe {factors.get(('NIFTY50', 'pe'), float('nan')):.3f}, pb {factors.get(('NIFTY50', 'pb'), float('nan')):.3f}")
    print(f'\n{last}  live vs shadow (valuation vs whole history), cheapest shadow first')
    hdr = f"{'index':<12}{'live':>6}{'nse5y':>7}{'shadow':>8}{'window':>8}  {'live signal':<22}{'shadow signal':<22}{'PE%5y':>6}{'PE%all':>7}{'PB%5y':>6}{'PB%all':>7}  from"
    print(hdr)
    for r in rows:
        if r['month'] != last:
            continue
        print(f"{r['index']:<12}{r['live_abs']:>6}{r['nse5y_abs']!s:>7}{r['shadow_abs']:>8}{r['window_effect']!s:>8}  {r['live_signal']:<22}{r['shadow_signal']:<22}"
              f"{r['pe_pct_nse5y']!s:>6}{r['pe_pct_all']!s:>7}{r['pb_pct_nse5y']!s:>6}{r['pb_pct_all']!s:>7}  pe {r['pe_from']} pb {r['pb_from']} {r['note']}")
    print(f'\nwrote {os.path.relpath(OUT, ROOT)}')


if __name__ == '__main__':
    main()
