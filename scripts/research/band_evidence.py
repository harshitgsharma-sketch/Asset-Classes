"""Bands from evidence (board upgrade C7). Shadow only: the live bands are unchanged.

Question: the board cuts every score into six bands (<=20 Strong buy ... >80 Exit). The lab's forecast-ledger test
(backlog #74) found band odds do not beat the base rate overall, but the extremes rank well. Where, on the score
scale, does the history in this repo show an edge, and where does it not?

Data, two families tested separately:
  board     the 14 readings whose score can be rebuilt month by month from inputs in the repo: gold, Nifty 50 and
            Bitcoin (2018-2026), seven commodities, four altcoins (scores rebuilt with the live weights by
            scripts/research/model_court.py, which matches the score logs to 0.05 points). Outcome: the next
            12-month price return, minus that reading's own average 12-month return (so a reading that just rose
            a lot does not count as an edge).
  nse       ten NSE indices 2005-2026 scored on valuation alone (research/board-lab/lab.py `val`): a longer, cleaner
            stand-in for the valuation side of the board.

Test, for each candidate cut-off (low side 10-35, high side 65-90): mean excess return of the months beyond it.
Noise model: each reading's score circularly shifted against its own returns (random shift of 1+ year, 2,000 draws),
which keeps each series' slow rhythm and the overlap of 12-month windows. Holm across the 12 cut-offs per family.
The proposed bands are the widest tails that pass; everything between them is labelled "no edge".

Per reading: in its own rebuilt history, the months whose score was within 7.5 points of today's, and what followed
over 12 months (how often up, median), next to the reading's all-month base rate. This is history, not a forecast.

    python3 scripts/research/band_evidence.py   -> research/bands/README.md, research/bands/odds.json
"""
import json, math, os, sys
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_court as mc

OUT = os.path.join(ROOT, 'research', 'bands')
LOWS, HIGHS = (10, 15, 20, 25, 30, 35), (65, 70, 75, 80, 85, 90)
N_NULL = int(os.environ.get('N_NULL', 2000))
NEAR = 7.5
RNG = np.random.default_rng(7)
BANDS = [('Strong buy', 0, 20), ('Buy', 20, 35), ('Accumulate', 35, 50), ('Hold', 50, 65), ('Trim', 65, 80), ('Exit', 80, 101)]


def fwd12(p):
    lp = np.log(np.asarray(p, float))
    if len(lp) <= 12:
        return np.full(len(lp), np.nan)
    return np.r_[lp[12:] - lp[:-12], np.full(12, np.nan)]


def board_series():
    """{id: dict(name, months, score (live), shadow (strict court weights, may be nan), ret12)} for the 14 readings."""
    res = json.load(open(os.path.join(ROOT, 'research', 'model-court', 'results.json')))['cases']
    os.chdir(mc.MODELS)
    ones = {k: 1.0 for k in mc.MULT}
    live = {r['id']: r for r in mc.shadow_rows(res, ones)}
    strict = {r['id']: r for r in mc.shadow_rows(res, mc.MULT)}
    prices = {}
    import importlib
    for engine, col, rid in (('gold', 'gold_usd', 'GOLD'), ('nifty', 'nifty', 'NIFTY50'), ('btc', 'btc_usd', 'BTC')):
        m = importlib.import_module(f'{engine}_oscillator')
        df = m.fill_derived(pd.read_csv(m.INPUTS))
        prices[rid] = pd.Series(df[col].values, index=df.month.astype(str).values)
    co, cfg, frames = mc.commodity_frames()
    for c in cfg['commodities']:
        fr = frames[c['key']]
        prices['CMD_' + c['key']] = pd.Series(fr[c['price_col']].values, index=fr.month.astype(str).values)
    ac, af = mc.altcoin_frames()
    for key, _, _ in ac.COINS:
        prices['CRY_' + key] = pd.Series(af[key]['price'].values, index=af[key].index.astype(str))
    out = {}
    for rid, r in live.items():
        p = prices[rid].dropna()
        r12 = pd.Series(fwd12(p.values), index=p.index)
        months = list(r['series'])
        sc = np.array([r['series'][m][0] for m in months])
        sh = np.array([strict[rid]['series'].get(m, [np.nan, np.nan])[1] for m in months])
        out[rid] = {'name': r['name'], 'months': months, 'score': sc, 'shadow': sh,
                    'ret12': r12.reindex(months).values.astype(float)}
    return out


def nse_series():
    import lab
    P = lab.panel()
    out = {}
    for key, g in P.groupby('key'):
        g = g.sort_values('month')
        lp = np.log(g.tri.values.astype(float))
        out[key] = {'name': g.label.iloc[0], 'months': [str(m) for m in g.month], 'score': g.val.values.astype(float),
                    'ret12': np.r_[lp[12:] - lp[:-12], np.full(12, np.nan)]}
    return out


def excess(series, col='score'):
    """Per reading: (score, 12-m return minus the reading's own mean) on months with both."""
    out = []
    for r in series.values():
        s, y = np.asarray(r[col], float), np.asarray(r['ret12'], float)
        ok = ~np.isnan(s) & ~np.isnan(y)
        if ok.sum() < 24:
            continue
        out.append((s[ok], y[ok] - y[ok].mean()))
    return out


def tail_stats(data):
    st = {}
    for L in LOWS:
        v = np.concatenate([y[s <= L] for s, y in data])
        st[('low', L)] = (float(v.mean()) if len(v) else np.nan, len(v))
    for H in HIGHS:
        v = np.concatenate([y[s > H] for s, y in data])
        st[('high', H)] = (float(-v.mean()) if len(v) else np.nan, len(v))   # sign: positive = edge
    return st


def tail_test(data):
    obs = tail_stats(data)
    null = {k: [] for k in obs}
    for _ in range(N_NULL):
        sh = []
        for s, y in data:
            k = RNG.integers(12, max(13, len(s) - 12))
            sh.append((np.roll(s, k), y))
        st = tail_stats(sh)
        for k in obs:
            if not np.isnan(st[k][0]):
                null[k].append(st[k][0])
    rows = []
    for k, (v, n) in obs.items():
        nl = np.array(null[k])
        p = float(((nl >= v).sum() + 1) / (len(nl) + 1)) if n >= 12 and not np.isnan(v) else None
        rows.append({'side': k[0], 'cut': k[1], 'n': n, 'excess_ann': None if np.isnan(v) else round((math.exp(v) - 1) * 100, 1), 'p': p})
    ps = [r['p'] for r in rows if r['p'] is not None]
    adj = iter(mc.holm(ps)) if ps else iter([])
    for r in rows:
        r['p_holm'] = float(next(adj)) if r['p'] is not None else None
    return rows


def proposal(rows):
    lo = [r['cut'] for r in rows if r['side'] == 'low' and r['p_holm'] is not None and r['p_holm'] < 0.05 and r['excess_ann'] > 0]
    hi = [r['cut'] for r in rows if r['side'] == 'high' and r['p_holm'] is not None and r['p_holm'] < 0.05 and r['excess_ann'] > 0]
    return (max(lo) if lo else None), (min(hi) if hi else None)


def band_table(series, col='score'):
    rows = []
    for b, lo, hi in BANDS:
        up, ex, n = [], [], 0
        for r in series.values():
            s, y = np.asarray(r[col], float), np.asarray(r['ret12'], float)
            ok = ~np.isnan(s) & ~np.isnan(y)
            m = ok & (s > lo) & (s <= hi) if lo else ok & (s <= hi)
            up += list(y[m] > 0)
            ex += list(y[m] - y[ok].mean())
            n += int(m.sum())
        rows.append({'band': b, 'n': n, 'up_pct': round(100 * np.mean(up)) if n else None,
                     'excess_ann': round((math.exp(np.mean(ex)) - 1) * 100, 1) if n else None})
    base = [y > 0 for r in series.values() for y in np.asarray(r['ret12'], float) if not np.isnan(y)]
    return rows, round(100 * np.mean(base))


def zone(score, lo, hi):
    if lo is not None and score <= lo:
        return 'cheap end: edge'
    if hi is not None and score > hi:
        return 'rich end: edge'
    return 'no edge'


def odds(series, lo, hi):
    out = {}
    for rid, r in series.items():
        s, y = np.asarray(r['score'], float), np.asarray(r['ret12'], float)
        now = s[~np.isnan(s)][-1]
        known = ~np.isnan(s) & ~np.isnan(y)
        near = known & (np.abs(s - now) <= NEAR)
        idx = [i for i in np.where(near)[0]]
        o = {'score': round(float(now), 1), 'zone': zone(now, lo, hi), 'n': len(idx),
             'base_up_pct': round(100 * float((y[known] > 0).mean())) if known.any() else None,
             'base_median_pct': round((math.exp(np.median(y[known])) - 1) * 100) if known.any() else None,
             'from': r['months'][int(np.where(known)[0][0])] if known.any() else None,
             'to': r['months'][int(np.where(known)[0][-1])] if known.any() else None}
        if len(idx) >= 6:
            o['up_pct'] = round(100 * float((y[idx] > 0).mean()))
            o['median_pct'] = round((math.exp(np.median(y[idx])) - 1) * 100)
            o['episodes'] = int(1 + np.sum(np.diff(idx) > 1))
        out[rid] = o
    return out


def fmt_p(p):
    return '' if p is None else ('<0.001' if p < 0.001 else f'{p:.3f}')


def main():
    os.makedirs(OUT, exist_ok=True)
    board = board_series()
    nse = nse_series()
    fam = {'board': (board, 'score'), 'board, strict court weights': (board, 'shadow'), 'nse': (nse, 'score')}
    tests, props, tables = {}, {}, {}
    for name, (ser, col) in fam.items():
        tests[name] = tail_test(excess(ser, col))
        props[name] = proposal(tests[name])
        tables[name] = band_table(ser, col)
    lo, hi = props['board']
    od = odds(board, lo, hi)
    json.dump({'about': 'Shadow band evidence (board upgrade C7). History, not a forecast; the live bands are unchanged.',
               'proposal': {k: {'cheap_edge_at_or_below': v[0], 'rich_edge_above': v[1]} for k, v in props.items()},
               'near_points': NEAR, 'odds': od, 'tests': tests, 'bands': {k: v[0] for k, v in tables.items()}},
              open(os.path.join(OUT, 'odds.json'), 'w'), indent=1)
    L = ['# Bands from evidence (shadow)', '',
         'Board upgrade C7. Where on the 1-100 scale does the history in this repo show an edge? Method: '
         '`scripts/research/band_evidence.py`. **The live bands are unchanged**; this is a proposal for review. '
         'Not investment advice.', '',
         '## Proposal', '']
    for name, (l, h) in props.items():
        L.append(f"- **{name}**: cheap-end edge at or below **{l if l is not None else 'none found'}**, "
                 f"rich-end edge above **{h if h is not None else 'none found'}**; between them: no edge.")
    L += ['', '**Caution on the "board" family.** Its scores are rebuilt with today\'s weights and cheap/rich bounds, which '
          'were set in 2026 knowing much of this history, and its months are dominated by crypto and commodities, whose '
          'swings are large. Its edge is therefore overstated. The "nse" family (valuation only, 2005-2026, ten '
          'indices) is the cleaner test: it supports an edge at the cheap end (score 35 or below) and only a weak, '
          'not-quite-significant one at the rich end, which matches the lab\'s #74 finding and the Time-Cycles result '
          'that valuation is what survives. The safest reading of all three: act at the cheap end, be wary at the '
          'rich end, and treat the middle (about 35-65) as no edge.', '',
          'Read: "board" uses the 14 readings whose scores can be rebuilt from repo inputs (gold, Nifty 50, Bitcoin '
          '2018-2026; seven commodities; four altcoins). "Strict court weights" is the same readings scored with the C6 '
          'shadow weights. "nse" is ten NSE indices 2005-2026 scored on valuation only.', '',
          'A proposed display, if the owner adopts it: keep the six band names for continuity, but mark only the '
          'evidenced tails as actionable and label the middle "no edge" (for example "Hold · no edge"). '
          'Until then the board shows the history line below in each reading\'s panel, marked as shadow.', '']
    for name, rows in tests.items():
        L += [f'## Cut-off tests: {name}', '',
              'Mean next-12-month return beyond the cut-off, above (cheap side) or below (rich side) the reading\'s own '
              f'average, annualised; noise model: each score circularly shifted against its returns ({N_NULL:,} draws); Holm across the 12 cut-offs.', '',
              '| Side | Cut-off | Months | Excess return | p | Holm p |', '|---|---|---|---|---|---|']
        for r in rows:
            side = f"score ≤ {r['cut']}" if r['side'] == 'low' else f"score > {r['cut']}"
            ex = '' if r['excess_ann'] is None else (f"{r['excess_ann']:+.1f}%" if r['side'] == 'low' else f"{-r['excess_ann']:+.1f}%")
            L.append(f"| {r['side']} | {side} | {r['n']} | {ex} | {fmt_p(r['p'])} | {fmt_p(r['p_holm'])} |")
        L.append('')
    for name, (rows, base) in tables.items():
        L += [f'## Current bands, what followed: {name}', '', f'All months: up after 12 months {base}% of the time.', '',
              '| Band | Months | Up after 12 m | Excess return vs own average |', '|---|---|---|---|']
        for r in rows:
            up = '' if r['up_pct'] is None else f"{r['up_pct']}%"
            ex = '' if r['excess_ann'] is None else f"{r['excess_ann']:+.1f}%"
            L.append(f"| {r['band']} | {r['n']} | {up} | {ex} |")
        L.append('')
    L += ['## Each reading today: what followed similar scores', '',
          f'Months in the reading\'s own rebuilt history with a score within {NEAR} points of today\'s, and the next 12 months. '
          'Fewer than 6 such months: not shown.', '',
          '| Reading | Score | Zone (proposal) | Similar months | Up after 12 m | Median 12 m | All months: up / median |',
          '|---|---|---|---|---|---|---|']
    for rid, o in od.items():
        ep = o.get('episodes', 0)
        sim = f"{o['n']} ({ep} episode{'s' if ep != 1 else ''})" if o['n'] >= 6 else f"{o['n']}"
        L.append(f"| {board[rid]['name']} | {o['score']} | {o['zone']} | {sim} | {str(o['up_pct']) + '%' if 'up_pct' in o else ''} | "
                 f"{'{:+d}%'.format(o['median_pct']) if 'median_pct' in o else ''} | "
                 f"{'' if o['base_up_pct'] is None else '{}% / {:+d}%'.format(o['base_up_pct'], o['base_median_pct'])} |")
    L += ['', 'Caveats: 2018-2026 holds one or two cycles per asset, the 12-month windows overlap, and similar scores '
          'cluster in the same episodes (the episode count says how many separate stretches). Treat as context.', '']
    open(os.path.join(OUT, 'README.md'), 'w').write('\n'.join(L))
    print('\n'.join(L[:16]))


if __name__ == '__main__':
    main()
