"""Model court (board upgrade C6): does each input of each model earn its weight?

Every input that has enough history is put through the same tests the Time-Cycles repo uses for its
Nifty long-run study (research/multi_year.py there), adapted to the board's 1-3 year horizons:

  Statistic   rank correlation (Spearman) between the input's 1-100 score and the asset's next 12-month and
              36-month log return, averaged. A rich (high) score should be followed by lower returns, so the
              model's claim is a NEGATIVE correlation; the tests are one-sided in that direction.
  Noise model IAAFT surrogates of the input score (same values, same slow rhythm, phases scrambled), 1,000 each.
              A slow-moving input meets a slow-moving price by chance often; this null keeps that.
  Check       circular shift of the input against fixed future returns (every shift of 2+ years); too coarse
              to pass Holm alone, but must also be below 0.05.
  Holm        within each model (family = every testable input of that model).
  Halves      same sign in the first and second half of the sample.
  Walk-forward each month the input's percentile against its own past only (36+ months known); "cheap" =
              bottom 30%, "rich" = top 30%. Median next-12-month return when cheap minus when rich must be > 0.
              No fitted direction, no fitted thresholds: the model's own direction is used.

Verdicts and shadow weights (weights multiply the live weight; the live board is not changed):
  earns        Holm p < 0.05, shift p < 0.05, both halves the right sign, walk-forward edge > 0  -> 1.0
  suggestive   raw p < 0.10, both halves the right sign, walk-forward edge > 0                   -> 0.5
  no evidence  anything else                                                       -> 0 (strict) / 0.5 (lenient)
  wrong way    significantly the opposite sign (raw p < 0.05 the other way)                     -> 0
  untested     fewer than 48 months with a 12-month outcome: cannot be judged here            -> 1.0 (kept)

Data in the repo: gold, Nifty 50 and Bitcoin inputs 2018-2026 (models/*-inputs-monthly.csv), Nifty 50 valuation
2005-2026 and ten NSE indices (models/nse-history, via research/board-lab/lab.py), commodity prices 2000-2026
(aluminium, zinc, iron ore, natural gas), crypto prices 2014-2026. Everything else (fixed income, real assets,
carry, asset classes, global indices, stocks, most sector and factor inputs) has two months of inputs and
cannot be tested yet; the report says so.

    python3 scripts/research/model_court.py          -> research/model-court/*.md, results.json, shadow-weights.json
"""
import importlib, json, math, os, sys
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS = os.path.join(ROOT, 'models')
OUT = os.path.join(ROOT, 'research', 'model-court')
sys.path.insert(0, MODELS)
sys.path.insert(0, os.path.join(ROOT, 'research', 'board-lab'))
HS = (12, 36)
N_SUR = int(os.environ.get('N_SUR', 1000))
MIN_N = 48
RNG = np.random.default_rng(74)
MULT = {'earns': 1.0, 'suggestive': 0.5, 'no evidence': 0.0, 'wrong way': 0.0, 'untested': 1.0}
MULT_LENIENT = {**MULT, 'no evidence': 0.5}


# ------------------------------------------------------------------ statistics (after Time-Cycles)
def _rank(a):
    return pd.Series(a).rank().values


def spearman(s, f):
    ok = ~np.isnan(s) & ~np.isnan(f)
    if ok.sum() < 24:
        return np.nan
    a, b = _rank(s[ok]), _rank(f[ok])
    if a.std() == 0 or b.std() == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def stat(pairs):
    """Mean over horizons of the mean over pairs (assets) of Spearman(score, forward return)."""
    vals = []
    for h in HS:
        r = [spearman(s, f[h]) for s, f in pairs]
        r = [x for x in r if not np.isnan(x)]
        if r:
            vals.append(np.mean(r))
    return float(np.mean(vals)) if vals else np.nan


def iaaft(x, rng, n_iter=30):
    amp = np.abs(np.fft.rfft(x))
    srt = np.sort(x)
    y = rng.permutation(x)
    for _ in range(n_iter):
        y = np.fft.irfft(amp * np.exp(1j * np.angle(np.fft.rfft(y))), n=len(x))
        y = srt[np.argsort(np.argsort(y))]
    return y


def _segment(s):
    ok = np.where(~np.isnan(s))[0]
    return ok[0], ok[-1] + 1


def surrogate_null(pairs, n):
    segs = []
    for s, _ in pairs:
        lo, hi = _segment(s)
        segs.append((lo, hi, pd.Series(s[lo:hi]).ffill().bfill().values, np.isnan(s[lo:hi])))
    null = np.empty(n)
    for j in range(n):
        sur = []
        for (lo, hi, seg, mask), (s, f) in zip(segs, pairs):
            ss = np.full_like(s, np.nan)
            y = iaaft(seg, RNG)
            y[mask] = np.nan
            ss[lo:hi] = y
            sur.append((ss, f))
        null[j] = stat(sur)
    return null[~np.isnan(null)]


def shift_null(pairs, min_shift=24):
    lens = [_segment(s) for s, _ in pairs]
    L = min(hi - lo for lo, hi in lens)
    null = []
    for k in range(min_shift, L - min_shift + 1):
        sur = []
        for (lo, hi), (s, f) in zip(lens, pairs):
            ss = np.full_like(s, np.nan)
            ss[lo:hi] = np.roll(s[lo:hi], k)
            sur.append((ss, f))
        null.append(stat(sur))
    null = np.array(null)
    return null[~np.isnan(null)]


def halves(pairs):
    a, b = [], []
    for s, f in pairs:
        ok = np.where(~np.isnan(s) & ~np.isnan(f[12]))[0]
        if len(ok) < 24:
            continue
        mid = ok[len(ok) // 2]
        x = s.copy(); x[mid:] = np.nan; a.append((x, f))
        y = s.copy(); y[:mid] = np.nan; b.append((y, f))
    return (stat(a) if a else np.nan), (stat(b) if b else np.nan)


def walk_forward(pairs, min_known=36):
    """Percentile of the score against its own past only; cheap = bottom 30%, rich = top 30%.
    Returns median annualised next-12-month return when cheap, when rich, and the counts."""
    cheap, rich = [], []
    for s, f in pairs:
        for t in range(len(s)):
            if np.isnan(s[t]) or np.isnan(f[12][t]):
                continue
            hist = s[:t + 1][~np.isnan(s[:t + 1])]
            if len(hist) < min_known:
                continue
            p = (hist < s[t]).mean() + 0.5 * (hist == s[t]).mean()
            if p <= 0.3:
                cheap.append(f[12][t])
            elif p >= 0.7:
                rich.append(f[12][t])
    ann = lambda v: round(float((math.exp(np.median(v)) - 1) * 100), 1) if len(v) >= 6 else None
    c, r = ann(cheap), ann(rich)
    return {'cheap_med12': c, 'rich_med12': r, 'n_cheap': len(cheap), 'n_rich': len(rich),
            'edge': None if c is None or r is None else round(c - r, 1)}


def holm(ps):
    ps = np.asarray(ps, float)
    order = np.argsort(ps)
    adj = np.empty_like(ps)
    run, m = 0.0, len(ps)
    for i, j in enumerate(order):
        run = max(run, min(1.0, (m - i) * ps[j]))
        adj[j] = run
    return adj


def fwd(price):
    lp = np.log(np.asarray(price, float))
    return {h: np.r_[lp[h:] - lp[:-h], np.full(h, np.nan)] for h in HS}


def n_outcomes(pairs):
    return int(sum((~np.isnan(s) & ~np.isnan(f[12])).sum() for s, f in pairs))


def judge(case):
    """case: dict(model, key, name, bucket, weight, pairs). Adds the test results (Holm applied later)."""
    pairs = case.pop('pairs')
    case['n'] = n_outcomes(pairs)
    case['assets'] = len(pairs)
    if case['n'] < MIN_N:
        case.update(rho=None, p=None, p_wrong=None, p_shift=None, half1=None, half2=None, wf=None)
        return case
    obs = stat(pairs)
    null = surrogate_null(pairs, N_SUR)
    sh = shift_null(pairs)
    case['rho'] = round(obs, 3)
    case['p'] = float(((null <= obs).sum() + 1) / (len(null) + 1))
    case['p_wrong'] = float(((null >= obs).sum() + 1) / (len(null) + 1))
    case['p_shift'] = float(((sh <= obs).sum() + 1) / (len(sh) + 1)) if len(sh) else None
    h1, h2 = halves(pairs)
    case['half1'], case['half2'] = (None if np.isnan(h1) else round(h1, 3)), (None if np.isnan(h2) else round(h2, 3))
    case['wf'] = walk_forward(pairs)
    return case


def verdict(c):
    if c['p'] is None:
        return 'untested'
    halves_ok = c['half1'] is not None and c['half2'] is not None and c['half1'] < 0 and c['half2'] < 0
    wf_ok = (c['wf'] or {}).get('edge') is not None and c['wf']['edge'] > 0
    if c['p_wrong'] < 0.05:
        return 'wrong way'
    if c['p_holm'] < 0.05 and (c['p_shift'] or 1) < 0.05 and halves_ok and wf_ok:
        return 'earns'
    if c['p'] < 0.10 and halves_ok and wf_ok:
        return 'suggestive'
    return 'no evidence'


# ------------------------------------------------------------------ cases per model
def spec_cases(engine, price_col, model, extra_note=''):
    m = importlib.import_module(f'{engine}_oscillator')
    df = m.fill_derived(pd.read_csv(m.INPUTS))
    f = fwd(df[price_col].values)
    cases = []
    for k, v in m.SPEC.items():
        x = pd.to_numeric(df[f'i{k:02d}'], errors='coerce').values
        s = np.array([m.ind_score(k, xx) if not np.isnan(xx) else np.nan for xx in x])
        cases.append({'model': model, 'key': f'i{k:02d}', 'name': v[0], 'bucket': v[1], 'weight': m.WEIGHT[k],
                      'pairs': [(s, f)] if (~np.isnan(s)).any() else []})
    return m, df, cases


def nifty_long_cases(m):
    """Nifty 50 valuation inputs over NSE history 2005-2026 (the 2018 inputs file is too short for them)."""
    import lab
    P = lab.panel()
    n = P[P.key == 'NIFTY50'].sort_values('month')
    lp = np.log(n.tri.values.astype(float))
    f = {h: np.r_[lp[h:] - lp[:-h], np.full(h, np.nan)] for h in HS}
    out = []
    for k, col in ((2, 'pe'), (23, 'pb'), (34, 'dy')):
        x = n[col].values.astype(float)
        s = np.array([m.ind_score(k, xx) if not np.isnan(xx) else np.nan for xx in x])
        out.append({'model': 'nifty', 'key': f'i{k:02d}', 'name': m.SPEC[k][0] + ' (NSE 2005-2026, TRI)',
                    'bucket': m.SPEC[k][1], 'weight': m.WEIGHT[k], 'long': True, 'pairs': [(s, f)]})
    return out


def commodity_frames():
    import commodities_oscillator as co
    cfg, df = co.load()
    frames = {}
    for c in cfg['commodities']:
        if c.get('history'):
            oh = co.own_history(c)
            macro = df.drop(columns=[x for x in oh.columns if x != 'month' and x in df.columns])
            fr = oh.merge(macro, on='month', how='left')
        else:
            fr = df.copy()
        frames[c['key']] = fr.sort_values('month').reset_index(drop=True)
    return co, cfg, frames


def commodity_cases():
    co, cfg, frames = commodity_frames()
    cases = []
    for c in cfg['commodities']:
        fr = frames[c['key']]
        f = fwd(fr[c['price_col']].values)
        for ind in c['indicators']:
            x = np.array([co.DERIVE[ind['derive']](r, c['key']) for r in fr.to_dict('records')], dtype=float)
            s = np.array([co.ind_score(ind['cheap'], ind['rich'], xx) if not np.isnan(xx) else np.nan for xx in x])
            cases.append({'model': 'commodities', 'key': ind['id'], 'name': f"{c['key'].title()}: {ind['name']}",
                          'bucket': ind['bucket'], 'weight': ind['I'] * ind['S'] * ind['R'] * ind['St'],
                          'pairs': [(s, f)] if (~np.isnan(s)).any() else []})
    return cases


def altcoin_frames():
    import altcoin_oscillator as ac
    px = pd.read_csv(os.path.join(MODELS, 'crypto-prices-monthly.csv'), dtype={'month': str}).set_index('month')
    bl = pd.read_csv(os.path.join(MODELS, 'btc-score-log.csv'), dtype={'month': str}).set_index('month')['filter']
    return ac, {key: ac.derive(px[col], px['btc_usd'], bl) for key, _, col in ac.COINS}


def altcoin_cases():
    ac, frames = altcoin_frames()
    cases = []
    for i in ac.IND:
        pairs = []
        for key, d in frames.items():
            f = fwd(d['price'].values)
            x = pd.to_numeric(d[i[3]], errors='coerce').values
            s = np.where(np.isnan(x), np.nan, np.clip(1 + 99 * (x - i[8]) / (i[9] - i[8]), 1, 100))
            if (~np.isnan(s)).any():
                pairs.append((s, f))
        cases.append({'model': 'altcoins', 'key': i[0], 'name': i[1] + ' (ETH, XRP, BNB, SOL pooled)', 'bucket': i[2],
                      'weight': i[4] * i[5] * i[6] * i[7], 'pairs': pairs})
    return cases


def nse_panel_cases():
    """Sector and size valuation and momentum over ten NSE indices, 2005-2026: the inputs the sectors, factors and
    asset-class models lean on most. Outcome: return relative to the Nifty 50 (12 and 36 months)."""
    import lab
    P = lab.panel()
    cases = []
    specs = [('val', 'Valuation score (P/E or P/B percentile, as the sectors model)', 'Valuation', 1),
             ('pe_pct', 'P/E percentile in own 10 years', 'Valuation', 1),
             ('pb_pct', 'P/B percentile in own 10 years', 'Valuation', 1),
             ('dy_pct', 'Dividend-yield percentile (low yield = rich)', 'Valuation', -1),
             ('mom12', '12-month momentum (high = rich, as the board scores it)', 'Timing', 1),
             ('ma10_gap', 'Price vs 10-month average', 'Timing', 1)]
    for col, name, bucket, sign in specs:
        pairs = []
        for key, g in P[P.key != 'NIFTY50'].groupby('key'):
            g = g.sort_values('month')
            s = sign * g[col].values.astype(float)
            f = {12: g.rel12.values.astype(float), 36: g.rel36.values.astype(float)}
            pairs.append((s, f))
        cases.append({'model': 'nse-panel', 'key': col, 'name': name + ' (9 NSE indices vs Nifty 50)',
                      'bucket': bucket, 'weight': None, 'pairs': pairs})
    return cases


UNTESTABLE = {
    'fixed-income': 'fixed-income-inputs-monthly.csv', 'real-assets': 'real-assets-inputs-monthly.csv',
    'carry': 'carry-inputs-monthly.csv', 'asset-classes': 'asset-classes-inputs-monthly.csv',
    'global': 'global-indices-inputs-monthly.csv', 'stocks': 'nifty500-stocks-inputs-monthly.csv',
    'sectors': 'nifty-sectors-inputs-monthly.csv', 'factors': 'nifty-factors-inputs-monthly.csv',
}


# ------------------------------------------------------------------ shadow scores
def bucket_osc(items, bucket_w, thin=None):
    """items: [(bucket, weight, score)]. Weighted mean per bucket, buckets renormalised; thin = shrink when a
    bucket has one live input (commodities, altcoins)."""
    bs = {}
    for b in bucket_w:
        it = [(w, s) for bb, w, s in items if bb == b and w > 0 and not np.isnan(s)]
        if not it:
            continue
        sc = sum(w * s for w, s in it) / sum(w for w, _ in it)
        bs[b] = 50 + (sc - 50) * thin if thin and len(it) == 1 else sc
    if not bs:
        return np.nan
    return sum(bucket_w[b] * bs[b] for b in bs) / sum(bucket_w[b] for b in bs)


def shadow_rows(results, mult):
    """Latest-month live vs shadow score for each headline reading of the testable models; plus band changes
    over the history."""
    w = {(c['model'], c['key']): mult[c['verdict']] for c in results if c['model'] != 'nse-panel'}
    rows = []
    for engine, price, model, rid, name in (('gold', 'gold_usd', 'gold', 'GOLD', 'Gold'),
                                            ('nifty', 'nifty', 'nifty', 'NIFTY50', 'Nifty 50'),
                                            ('btc', 'btc_usd', 'btc', 'BTC', 'Bitcoin')):
        m = importlib.import_module(f'{engine}_oscillator')
        df = m.fill_derived(pd.read_csv(m.INPUTS))
        live, shad = [], []
        for _, r in df.iterrows():
            it = [(v[1], m.WEIGHT[k], m.ind_score(k, float(r[f'i{k:02d}'])) if not pd.isna(r[f'i{k:02d}']) else np.nan)
                  for k, v in m.SPEC.items()]
            live.append(bucket_osc(it, m.BUCKET_W))
            shad.append(bucket_osc([(b, wt * w[(model, f'i{k:02d}')], s) for (b, wt, s), k in zip(it, m.SPEC)], m.BUCKET_W))
        rows.append(_row(rid, name, df.month.values, live, shad))
    co, cfg, frames = commodity_frames()
    for c in cfg['commodities']:
        fr = frames[c['key']]
        fr = fr[fr.month >= '2021-11']
        live, shad = [], []
        for r in fr.to_dict('records'):
            it = []
            for ind in c['indicators']:
                x = co.DERIVE[ind['derive']](r, c['key'])
                s = np.nan if x is None or (isinstance(x, float) and np.isnan(x)) else co.ind_score(ind['cheap'], ind['rich'], x)
                it.append((ind['bucket'], ind['I'] * ind['S'] * ind['R'] * ind['St'], s, ind['id']))
            if sum(not np.isnan(s) for _, _, s, _ in it) < co.MIN_LIVE:
                live.append(np.nan); shad.append(np.nan); continue
            live.append(bucket_osc([i[:3] for i in it], c['buckets'], co.THIN_SHRINK))
            shad.append(bucket_osc([(b, wt * w[('commodities', k)], s) for b, wt, s, k in it], c['buckets'], co.THIN_SHRINK))
        rows.append(_row('CMD_' + c['key'], c['key'].title(), fr.month.values, live, shad))
    ac, frames = altcoin_frames()
    for key, name, _ in ac.COINS:
        d = frames[key]
        d = d[d.index >= ac.FIRST]
        live, shad = [], []
        for _, r in d.iterrows():
            it = []
            for i in ac.IND:
                x = r.get(i[3])
                s = np.nan if x is None or pd.isna(x) else float(np.clip(1 + 99 * (x - i[8]) / (i[9] - i[8]), 1, 100))
                it.append((i[2], i[4] * i[5] * i[6] * i[7], s, i[0]))
            if sum(not np.isnan(s) for _, _, s, _ in it) < ac.MIN_LIVE:
                live.append(np.nan); shad.append(np.nan); continue
            live.append(bucket_osc([x[:3] for x in it], ac.BUCKETS, ac.THIN_SHRINK))
            shad.append(bucket_osc([(b, wt * w[('altcoins', k)], s) for b, wt, s, k in it], ac.BUCKETS, ac.THIN_SHRINK))
        rows.append(_row('CRY_' + key, name, d.index.values, live, shad))
    return rows


def _band(x):
    if x is None or np.isnan(x):
        return None
    return ('Strong buy' if x <= 20 else 'Buy' if x <= 35 else 'Accumulate' if x <= 50
            else 'Hold' if x <= 65 else 'Trim' if x <= 80 else 'Exit')


def _row(rid, name, months, live, shad):
    live, shad = np.array(live, float), np.array(shad, float)
    ok = ~np.isnan(live) & ~np.isnan(shad)
    i = np.where(ok)[0][-1]
    flips = int(sum(_band(a) != _band(b) for a, b in zip(live[ok], shad[ok])))
    return {'id': rid, 'name': name, 'month': str(months[i]), 'live': round(float(live[i]), 1),
            'shadow': round(float(shad[i]), 1), 'live_band': _band(live[i]), 'shadow_band': _band(shad[i]),
            'months': int(ok.sum()), 'months_other_band': flips,
            'mean_abs_move': round(float(np.mean(np.abs(live[ok] - shad[ok]))), 1),
            'series': {str(m): [round(float(a), 2), round(float(b), 2)] for m, a, b in zip(np.asarray(months)[ok], live[ok], shad[ok])}}


# ------------------------------------------------------------------ report
def fmt_p(p):
    return '' if p is None else ('<0.001' if p < 0.001 else f'{p:.3f}')


def card(model, cs, title, note):
    L = [f'# Model court: {title}', '', note, '',
         f'Tests: rank correlation of each input\'s score with the next 12- and 36-month return (averaged; the model '
         f'expects it to be negative), against {N_SUR:,} IAAFT surrogates; Holm within this model ({sum(c["p"] is not None for c in cs)} '
         f'tested inputs); halves; walk-forward cheap-minus-rich next-12-month median return. Method and thresholds: '
         f'`scripts/research/model_court.py`. Not investment advice.', '']
    cnt = {}
    for c in cs:
        cnt[c['verdict']] = cnt.get(c['verdict'], 0) + 1
    L.append('**Verdicts:** ' + ', '.join(f'{k} {v}' for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])) + '.')
    tw = sum(c['weight'] or 0 for c in cs)
    if tw:
        share = {}
        for c in cs:
            share[c['verdict']] = share.get(c['verdict'], 0) + c['weight'] / tw * 100
        L.append('**Share of live weight by verdict:** ' + ', '.join(f'{k} {v:.0f}%' for k, v in sorted(share.items(), key=lambda kv: -kv[1])) + '.')
    L += ['', '| Input | Bucket | Weight | Months | rho | p | Holm p | Shift p | Halves | Cheap / rich next 12 m | Verdict | Shadow weight |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|']
    order = {'earns': 0, 'suggestive': 1, 'wrong way': 2, 'no evidence': 3, 'untested': 4}
    for c in sorted(cs, key=lambda c: (order[c['verdict']], c['p'] if c['p'] is not None else 9)):
        wf = c['wf'] or {}
        wfs = '' if wf.get('edge') is None else f"{wf['cheap_med12']:+.0f}% / {wf['rich_med12']:+.0f}%"
        hv = '' if c['half1'] is None else f"{c['half1']:+.2f}, {c['half2']:+.2f}"
        wt = '' if c['weight'] is None else f"{c['weight']:.2f}"
        rho = '' if c['rho'] is None else f"{c['rho']:+.2f}"
        L.append(f"| {c['name']} | {c['bucket']} | {wt} | {c['n']} | {rho} | "
                 f"{fmt_p(c['p'])} | {fmt_p(c.get('p_holm'))} | {fmt_p(c['p_shift'])} | {hv} | {wfs} | **{c['verdict']}** | "
                 f"{MULT[c['verdict']]:g} (lenient {MULT_LENIENT[c['verdict']]:g}) |")
    return '\n'.join(L) + '\n'


NOTES = {
    'gold': 'Inputs 2018-2026 (`models/gold-inputs-monthly.csv`); outcome: gold in US dollars. Eight or nine years is short: '
            'with overlapping 12- and 36-month windows there are only a handful of independent outcomes, so "no evidence" '
            'mostly means "not enough history to tell", not "useless".',
    'nifty': 'Inputs 2018-2026 (`models/nifty-inputs-monthly.csv`), outcome: the Nifty 50 price. P/E, P/B and dividend '
             'yield are tested over NSE history 2005-2026 against the total-return index instead, '
             'because the inputs file has only a few months of them.',
    'btc': 'Inputs 2018-2026 (`models/btc-inputs-monthly.csv`); outcome: Bitcoin in US dollars.',
    'commodities': 'Silver, Brent and copper inputs 2021-2026 (`models/commodities-inputs-monthly.csv`): too short for most '
                   'tests. Aluminium, zinc, iron ore and natural gas are scored from their own price history 2000-2026 '
                   '(`models/commodity-prices-monthly.csv`), so their price-based inputs are testable.',
    'altcoins': 'Ethereum, XRP, BNB and Solana from `models/crypto-prices-monthly.csv` (2015-2026, each from its listing), '
                'pooled: the statistic is the average across the four coins. The Bitcoin filter input starts 2021-11.',
    'nse-panel': 'Ten NSE indices 2005-2026 (`models/nse-history/nse_sector_data.csv`, via `research/board-lab/lab.py`); outcome: '
                 'return relative to the Nifty 50, pooled across nine indices. These stand in for the valuation and '
                 'momentum inputs of the sectors, factors and asset-class models, whose own input files hold two months. '
                 'No live weights are proposed from this panel; it says whether the inputs those models lean on rank '
                 'future relative returns at all.',
}
TITLES = {'gold': 'Gold', 'nifty': 'Nifty 50', 'btc': 'Bitcoin', 'commodities': 'Commodities',
          'altcoins': 'Altcoins', 'nse-panel': 'NSE sector and size panel (proxy for sectors, factors, asset classes)'}


def main():
    os.makedirs(OUT, exist_ok=True)
    os.chdir(MODELS)
    cases = []
    for engine, price, model in (('gold', 'gold_usd', 'gold'), ('nifty', 'nifty', 'nifty'), ('btc', 'btc_usd', 'btc')):
        m, df, cs = spec_cases(engine, price, model)
        cases += cs
        if engine == 'nifty':
            long = nifty_long_cases(m)
            keys = {c['key'] for c in long}
            cases = [c for c in cases if not (c['model'] == 'nifty' and c['key'] in keys)] + long
    cases += commodity_cases() + altcoin_cases() + nse_panel_cases()
    res = []
    for i, c in enumerate(cases):
        res.append(judge(c))
        if (i + 1) % 25 == 0:
            print(f"{i + 1}/{len(cases)} inputs tested", file=sys.stderr)
    for model in TITLES:
        cs = [c for c in res if c['model'] == model and c['p'] is not None]
        adj = holm([c['p'] for c in cs]) if cs else []
        for c, a in zip(cs, adj):
            c['p_holm'] = float(a)
    for c in res:
        c.setdefault('p_holm', None)
        c['verdict'] = verdict(c)
    strict, lenient = shadow_rows(res, MULT), shadow_rows(res, MULT_LENIENT)
    weights = {}
    for c in res:
        if c['model'] == 'nse-panel':
            continue
        weights.setdefault(c['model'], {})[c['key']] = {'name': c['name'], 'verdict': c['verdict'],
                                                         'strict': MULT[c['verdict']], 'lenient': MULT_LENIENT[c['verdict']]}
    json.dump({'about': 'Shadow weight multipliers from the model court (board upgrade C6). NOT used by the live engines.',
               'rules': {'strict': MULT, 'lenient': MULT_LENIENT}, 'models': weights},
              open(os.path.join(OUT, 'shadow-weights.json'), 'w'), indent=1)
    json.dump({'n_surrogates': N_SUR, 'horizons': HS, 'cases': res,
               'shadow': {'strict': [{k: v for k, v in r.items()} for r in strict],
                          'lenient': [{k: v for k, v in r.items() if k != 'series'} for r in lenient]}},
              open(os.path.join(OUT, 'results.json'), 'w'), indent=1, default=float)
    for model, title in TITLES.items():
        cs = [c for c in res if c['model'] == model]
        open(os.path.join(OUT, f'{model}.md'), 'w').write(card(model, cs, title, NOTES[model]))
    # summary
    L = ['# Model court: summary', '',
         'Board upgrade C6. Every input with enough history, tested the Time-Cycles way (walk-forward, noise models that '
         'keep each input\'s slow rhythm, Holm correction). Report cards per model are in this folder; '
         'the shadow weights are in `shadow-weights.json`. **The live board is unchanged**: the shadow scores below are '
         'for review only. Not investment advice.', '',
         '| Model | Inputs | Tested | Earns | Suggestive | No evidence | Wrong way | Untested |', '|---|---|---|---|---|---|---|---|']
    for model, title in TITLES.items():
        cs = [c for c in res if c['model'] == model]
        v = lambda k: sum(c['verdict'] == k for c in cs)
        L.append(f"| [{title}]({model}.md) | {len(cs)} | {sum(c['p'] is not None for c in cs)} | {v('earns')} | {v('suggestive')} | "
                 f"{v('no evidence')} | {v('wrong way')} | {v('untested')} |")
    L += ['', 'Models whose inputs have only two months of history in the repo, so no input can be tested yet: ' +
          ', '.join(f'{k} (`models/{f}`)' for k, f in UNTESTABLE.items()) +
          '. Their valuation and momentum inputs are judged indirectly through the NSE panel.', '',
          '## Inputs with some evidence (earns or suggestive)', '']
    good = [c for c in res if c['verdict'] in ('earns', 'suggestive')]
    L += [f"- **{c['name']}** ({TITLES[c['model']]}): {c['verdict']}, rho {c['rho']:+.2f}, Holm p {fmt_p(c['p_holm'])}, "
          f"cheap {c['wf']['cheap_med12']:+.0f}% vs rich {c['wf']['rich_med12']:+.0f}% next 12 m" for c in good] or ['- None.']
    wrong = [c for c in res if c['verdict'] == 'wrong way']
    if wrong:
        L += ['', '## Inputs that pointed the wrong way', '']
        L += [f"- **{c['name']}** ({TITLES[c['model']]}): rho {c['rho']:+.2f} (the model expects negative), p {fmt_p(c['p_wrong'])}" for c in wrong]
    L += ['', '## Shadow scores: live vs court-weighted (latest month)', '',
          'Strict: inputs with no evidence get weight 0; lenient: half weight. Untested inputs keep their weight. '
          '"Months in another band" counts months, over the reading\'s scored history, where the shadow band differs. '
          'A strict shadow with few months means that, once unproven inputs are dropped, the reading rests only on inputs '
          'that started recently.', '',
          '| Reading | Month | Live | Strict shadow | Lenient shadow | Months in another band (strict / lenient) | Mean move (strict) |',
          '|---|---|---|---|---|---|---|']
    for a, b in zip(strict, lenient):
        L.append(f"| {a['name']} | {a['month']} | {a['live']} {a['live_band']} | {a['shadow']} {a['shadow_band']} | "
                 f"{b['shadow']} {b['shadow_band']} | {a['months_other_band']} of {a['months']} / {b['months_other_band']} of {b['months']} | {a['mean_abs_move']} |")
    L += ['', '## Reading the verdicts', '',
          '- Eight or nine years of monthly data with 12- and 36-month outcomes hold few independent episodes. Holm across '
          'every input of a model is strict by design; "no evidence" mostly means the repo\'s history cannot tell yet.',
          '- The court tests ranking (does a richer score come before lower returns?), not the cheap/rich bounds. Rank '
          'tests ignore the bounds except where scores pile up at 1 or 100.',
          '- The shadow scores are a proposal. Switching any weight live is the owner\'s call, after review.', '']
    open(os.path.join(OUT, 'README.md'), 'w').write('\n'.join(L))
    print('\n'.join(L[:20]))


if __name__ == '__main__':
    main()
