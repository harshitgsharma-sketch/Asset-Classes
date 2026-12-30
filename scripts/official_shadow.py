#!/usr/bin/env python3
"""Shadow comparison for board upgrade A3: the Nifty 50 score with official feeds in place of hand research.

Nothing live changes: the flag in models/official/official-feeds.json stays off. Writes
research/official-feeds/shadow.md with
  - each hand input next to its official value (live months, and how often they differ),
  - the oscillator before and after, month by month, with band changes,
  - the effect of each field on its own, for the latest month.
  python3 scripts/official_shadow.py
"""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, 'models')
OUT = os.path.join(ROOT, 'research', 'official-feeds', 'shadow.md')
sys.path.insert(0, M)
os.chdir(M)
import nifty_oscillator as no  # noqa: E402
import official_inputs as oi  # noqa: E402

LABEL = {'eps_ttm': 'EPS TTM (sets i02 P/E)', 'i23': '#23 P/B', 'i34': '#34 dividend yield', 'i16': '#16 Midcap 150 P/E ÷ Nifty P/E',
         'fii_net_kcr': 'FII net flow, month (sets #10)', 'mf_net_kcr': 'Equity MF net inflow (sets #24)', 'i09': '#9 breadth (proxy)'}


def scores(df):
    d = no.fill_derived(df.copy())
    has = d[no.COLS].notna().sum(axis=1) >= 12
    return pd.DataFrame([dict(month=r['month'], **{k: v for k, v in no.score_row(r.to_dict()).items() if k in ('Oscillator', 'Valuation', 'Timing', 'Filter', 'Signal')})
                         for _, r in d[has].iterrows()]).set_index('month')


def fmt(x, nd=2):
    return '—' if x is None or (isinstance(x, float) and np.isnan(x)) else f'{x:.{nd}f}'


def main():
    raw = pd.read_csv(no.INPUTS, dtype={'month': str})
    off = oi.apply_nifty(raw, force=True)
    live = raw['source'].fillna('').str.contains('live')
    before, after = scores(raw), scores(off)
    j = before.join(after, lsuffix='_hand', rsuffix='_official')
    j['change'] = j.Oscillator_official - j.Oscillator_hand
    j['band_hand'] = j.Oscillator_hand.map(no.band); j['band_official'] = j.Oscillator_official.map(no.band)
    flips = j[j.band_hand != j.band_official]
    L = ['# Official feeds: shadow comparison (Nifty 50)', '',
         'Board upgrade A3. **Nothing live has changed**: `models/official/official-feeds.json` has `"enabled": false`. '
         'This page shows what the Nifty 50 oscillator would have been with official feeds in place of the hand-researched inputs. '
         'Re-run with `python3 scripts/official_shadow.py`. Not investment advice.', '',
         '## Summary', '',
         f'- Months scored: {len(j)} ({j.index[0]} to {j.index[-1]}); live months: {", ".join(raw.month[live])}.',
         f'- Mean absolute change {j.change.abs().mean():.2f} points, largest {j.change.abs().max():.2f} ({j.change.abs().idxmax()}).',
         f'- Band changes in {len(flips)} of {len(j)} months' + (f': {", ".join(f"{m} {r.band_hand}→{r.band_official}" for m, r in flips.tail(8).iterrows())}' if len(flips) else '') + '.',
         f'- Latest month {j.index[-1]}: {j.Oscillator_hand.iloc[-1]:.1f} ({j.band_hand.iloc[-1]}) → {j.Oscillator_official.iloc[-1]:.1f} ({j.band_official.iloc[-1]}).', '']
    # per field, latest month
    last = raw.index[-1]
    base = scores(raw).Oscillator.iloc[-1]
    L += ['## Each feed on its own, latest month', '', '| Input | Hand value | Official value | Oscillator change |', '|---|---|---|---|']
    for f in oi.NIFTY_FIELDS:
        one = oi.apply_nifty(raw, force=True, fields=(f,))
        a, b = raw.at[last, f] if f in raw else None, one.at[last, f] if f in one else None
        L.append(f'| {LABEL[f]} | {fmt(a)} | {fmt(b)} | {scores(one).Oscillator.iloc[-1] - base:+.2f} |')
    # hand vs official on live months
    L += ['', '## Hand value vs official value, live months', '', '| Month | Input | Hand | Official | Difference |', '|---|---|---|---|---|']
    for i in raw.index[live]:
        for f in oi.NIFTY_FIELDS:
            a, b = raw.at[i, f], off.at[i, f]
            if pd.isna(a) and pd.isna(b):
                continue
            diff = '' if (pd.isna(a) or pd.isna(b)) else f'{(b - a) / abs(a) * 100:+.1f}%' if a else ''
            L.append(f"| {raw.at[i, 'month']} | {LABEL[f]} | {fmt(a)} | {fmt(b)} | {diff or ('filled' if pd.isna(a) else 'no feed')} |")
    # history
    L += ['', '## Oscillator by month, last 24', '', '| Month | Hand | Official | Change | Band (hand → official) |', '|---|---|---|---|---|']
    for m, r in j.tail(24).iterrows():
        L.append(f'| {m} | {r.Oscillator_hand:.1f} | {r.Oscillator_official:.1f} | {r.change:+.1f} | {r.band_hand}{" → " + r.band_official if r.band_official != r.band_hand else ""} |')
    L += ['', '## How to switch on', '',
          'After review, set `"enabled": true` in `models/official/official-feeds.json` (optionally trim `fields`), re-record the golden '
          'tests (`python3 tests/make_golden.py`) and note the change in the backlog. The provisional scorer uses the same switch.', '']
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L[:12]))


if __name__ == '__main__':
    main()
