#!/usr/bin/env python3
"""One back-test harness for all 13 engines, and a report card for each (board upgrade #6).

Until now each engine was tested its own way (model court per input, band evidence per cut-off, lab tests per
question). This runs the same walk-forward tests on every reading whose score history exists, and says plainly which
engines cannot be tested yet and when they can.

Score history used, per engine:
  gold, nifty, btc, commodities, altcoins   the engine's headline score rebuilt month by month from repo inputs
        (scripts/research/model_court.py, live weights; matches the score logs to 0.05 points): 2018-2026 for
        gold, Nifty 50 and Bitcoin, late 2021-2026 for seven commodities and four coins. IN-SAMPLE: the cheap/rich anchors and weights
        were set in 2026 knowing this history, so a pass here is an upper bound, not proof.
  sectors   the engine has two months of inputs; a stand-in is reported beside it: ten NSE indices 2005-2026 scored
        on valuation alone (research/board-lab/lab.py), clearly labelled as a proxy, not the engine.
  the other seven   two months of scores (Nov-Dec 2026): untested; the card gives the month a first 12-month outcome
        exists and the month 48 months of outcomes (the court's minimum) will exist.

Tests, the same for every reading (outcome: the next 12-month log price return; total return for the NSE proxy):
  IC        Spearman rank correlation of score with the outcome. The claim is NEGATIVE (cheap before gains).
            Noise model: the score circularly shifted against fixed outcomes by 12+ months (1,000 draws), which keeps
            the slow rhythm and the overlap of 12-month windows. Pooled across an engine's readings.
  Halves    the IC has the right sign in the first and the second half of each reading's months.
  Bands     median outcome when the score is 35 or below (Strong buy, Buy) minus when it is above 65 (Trim, Exit),
            and how often each was followed by a rise.
  Timing    hold the asset by band (Strong buy/Buy 100%, Accumulate 75%, Hold 50%, Trim 25%, Exit 0%, rest in cash
            at 0%), set each month-end from that month's score, held over the next month. Compared with a constant
            holding equal to the strategy's own average exposure (same risk budget, no timing). Walk-forward by
            construction: each position uses only that month's score. No costs or tax (the paper portfolio has those).

Grade per engine:
  Evidence        pooled IC < 0 with shift p < 0.05, right sign in both halves of most readings, band gap > 0,
                  timing beats its matched constant holding
  Some evidence   IC < 0 with p < 0.20, band gap > 0
  No evidence     anything else with enough data
  Wrong way       IC > 0 with p < 0.05 the other way
  Untested        fewer than 48 months with a 12-month outcome

    python3 scripts/research/backtest.py   -> research/backtest/README.md, research/backtest/results.json
"""
import datetime, json, math, os, sys
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'research', 'backtest')
N_NULL = int(os.environ.get('N_NULL', 1000))
MIN_N = 48
POS = [(20, 1.0), (35, 1.0), (50, 0.75), (65, 0.5), (80, 0.25), (101, 0.0)]

# id prefix -> engine; every engine listed, with its score log (for the untested ones)
ENGINES = [
    ('gold', 'Gold', 'gold-score-log.csv'), ('nifty', 'Nifty 50', 'nifty-score-log.csv'),
    ('btc', 'Bitcoin', 'btc-score-log.csv'), ('commodities', 'Commodities', 'commodities-score-log.csv'),
    ('altcoins', 'Altcoins', 'altcoin-score-log.csv'), ('sectors', 'Sector and size indices', 'nifty-sectors-score-log.csv'),
    ('factors', 'Factor indices', 'nifty-factors-score-log.csv'), ('stocks', 'Nifty 500 stocks', 'nifty500-stocks-score-log.csv'),
    ('global', 'Global indices', 'global-indices-score-log.csv'), ('asset_classes', 'Asset classes', 'asset-classes-score-log.csv'),
    ('fixed_income', 'Fixed income', 'fixed-income-score-log.csv'), ('carry', 'Carry', 'carry-score-log.csv'),
    ('real_assets', 'Real assets', 'real-assets-score-log.csv'),
]


def engine_of(rid):
    return {'GOLD': 'gold', 'NIFTY50': 'nifty', 'BTC': 'btc'}.get(rid) or ('commodities' if rid.startswith('CMD_') else 'altcoins')


# ------------------------------------------------------------------ data
def board_readings():
    """{id: DataFrame(month, score, price)} for the readings the court can rebuild, live weights."""
    import importlib
    import model_court as mc
    res = json.load(open(os.path.join(ROOT, 'research', 'model-court', 'results.json')))['cases']
    cwd = os.getcwd(); os.chdir(mc.MODELS)
    try:
        live = {r['id']: r for r in mc.shadow_rows(res, {k: 1.0 for k in mc.MULT})}
        prices = {}
        for eng, col, rid in (('gold', 'gold_usd', 'GOLD'), ('nifty', 'nifty', 'NIFTY50'), ('btc', 'btc_usd', 'BTC')):
            m = importlib.import_module(f'{eng}_oscillator')
            df = m.fill_derived(pd.read_csv(m.INPUTS))
            prices[rid] = pd.Series(df[col].values, index=df.month.astype(str).values)
        co, cfg, frames = mc.commodity_frames()
        for c in cfg['commodities']:
            fr = frames[c['key']]
            prices['CMD_' + c['key']] = pd.Series(fr[c['price_col']].values, index=fr.month.astype(str).values)
        ac, af = mc.altcoin_frames()
        for key, _, _ in ac.COINS:
            prices['CRY_' + key] = pd.Series(af[key]['price'].values, index=af[key].index.astype(str))
    finally:
        os.chdir(cwd)
    out = {}
    for rid, r in live.items():
        months = sorted(r['series'])
        p = prices[rid].dropna()
        p = p[~p.index.duplicated(keep='last')]
        df = pd.DataFrame({'month': months, 'score': [r['series'][m][0] for m in months]})
        df['price'] = p.reindex(df.month).values
        out[rid] = (r['name'], df.dropna(subset=['score']).reset_index(drop=True))
    return out


def nse_proxy():
    sys.path.insert(0, os.path.join(ROOT, 'research', 'board-lab'))
    import lab
    cwd = os.getcwd(); os.chdir(os.path.join(ROOT, 'models'))
    try:
        P = lab.panel()
    finally:
        os.chdir(cwd)
    out = {}
    for key, g in P.groupby('key'):
        g = g.sort_values('month')
        out['NSE_' + key] = (g.label.iloc[0], pd.DataFrame({'month': [str(m) for m in g.month],
                                                            'score': g.val.values.astype(float),
                                                            'price': g.tri.values.astype(float)}))
    return out


def log_months(fname):
    import csv
    p = os.path.join(ROOT, 'models', fname)
    if not os.path.exists(p):
        return []
    return sorted({r['month'] for r in csv.DictReader(open(p)) if r.get('month')})


# ------------------------------------------------------------------ tests
def fwd(p, h=12):
    lp = np.log(np.asarray(p, float))
    return np.r_[lp[h:] - lp[:-h], np.full(min(h, len(lp)), np.nan)][:len(lp)]


def rank(a):
    return pd.Series(a).rank().values


def ic(pairs):
    """Pooled Spearman: each reading ranked within itself, then pooled (so level differences between readings
    do not count)."""
    xs, ys = [], []
    for s, y in pairs:
        if len(s) >= 3:
            xs.append((rank(s) - 0.5) / len(s)); ys.append((rank(y) - 0.5) / len(y))
    if not xs:
        return np.nan
    x, y = np.concatenate(xs), np.concatenate(ys)
    return float(np.corrcoef(x, y)[0, 1])


def shift_p(pairs, obs, rng):
    """One-sided p that the IC is this negative by chance, scores circularly shifted 12+ months."""
    null = []
    for _ in range(N_NULL):
        sh = [(np.roll(s, rng.integers(12, max(13, len(s) - 12))), y) for s, y in pairs]
        null.append(ic(sh))
    null = np.array(null)
    return float(((null <= obs).sum() + 1) / (len(null) + 1)), float(((null >= obs).sum() + 1) / (len(null) + 1))


def position(s):
    for hi, w in POS:
        if s <= hi:
            return w
    return 0.0


def timing(df):
    """Monthly band-timing vs a constant holding at the same average exposure."""
    p = df.price.values.astype(float)
    r = np.r_[p[1:] / p[:-1] - 1, np.nan]
    w = np.array([position(s) for s in df.score.values])
    ok = ~np.isnan(r) & ~np.isnan(w)
    if ok.sum() < 24:
        return None
    r, w = r[ok], w[ok]
    avg = float(w.mean())
    strat, const = np.cumprod(1 + w * r), np.cumprod(1 + avg * r)
    yrs = len(r) / 12
    dd = lambda c: float((c / np.maximum.accumulate(c) - 1).min())
    return {'months': int(len(r)), 'avg_exposure': round(avg, 2),
            'cagr': round((strat[-1] ** (1 / yrs) - 1) * 100, 1), 'cagr_const': round((const[-1] ** (1 / yrs) - 1) * 100, 1),
            'maxdd': round(dd(strat) * 100, 1), 'maxdd_const': round(dd(const) * 100, 1),
            'cagr_hold': round(((np.cumprod(1 + r))[-1] ** (1 / yrs) - 1) * 100, 1)}


def evaluate(readings, rng):
    """readings: {id: (name, DataFrame(month, score, price))} -> per-reading rows and a pooled summary."""
    rows, pairs, lo, hi, tims = [], [], [], [], []
    for rid, (name, df) in readings.items():
        df = df.dropna(subset=['price']).reset_index(drop=True)
        y = fwd(df.price.values)
        s = df.score.values.astype(float)
        ok = ~np.isnan(y) & ~np.isnan(s)
        n = int(ok.sum())
        row = {'id': rid, 'name': name, 'from': df.month.iloc[0] if len(df) else None,
               'to': df.month.iloc[-1] if len(df) else None, 'n': n}
        if n >= 24:
            so, yo = s[ok], y[ok]
            h = n // 2
            row['ic'] = round(ic([(so, yo)]), 3)
            row['halves'] = [round(ic([(so[:h], yo[:h])]), 3), round(ic([(so[h:], yo[h:])]), 3)]
            L, H = yo[so <= 35], yo[so > 65]
            row['n_cheap'], row['n_rich'] = int(len(L)), int(len(H))
            row['med_cheap'] = round((math.exp(np.median(L)) - 1) * 100, 1) if len(L) else None
            row['med_rich'] = round((math.exp(np.median(H)) - 1) * 100, 1) if len(H) else None
            row['up_cheap'] = round(float((L > 0).mean()) * 100) if len(L) else None
            row['up_rich'] = round(float((H > 0).mean()) * 100) if len(H) else None
            pairs.append((so, yo)); lo.append(L); hi.append(H)
        t = timing(df)
        if t:
            row['timing'] = t; tims.append(t)
        rows.append(row)
    n_all = sum(r['n'] for r in rows)
    summ = {'readings': len(rows), 'months_with_outcome': n_all}
    if pairs and n_all >= MIN_N:
        obs = ic(pairs)
        p, p_wrong = shift_p(pairs, obs, rng)
        L, H = np.concatenate(lo), np.concatenate(hi)
        gap = (math.exp(np.median(L)) - math.exp(np.median(H))) * 100 if len(L) and len(H) else None
        halves_ok = sum(1 for r in rows if 'halves' in r and r['halves'][0] < 0 and r['halves'][1] < 0)
        with_h = sum(1 for r in rows if 'halves' in r)
        beat = sum(1 for t in tims if t['cagr'] > t['cagr_const'])
        summ.update(ic=round(obs, 3), p=round(p, 4), p_wrong=round(p_wrong, 4),
                    med_cheap=round((math.exp(np.median(L)) - 1) * 100, 1) if len(L) else None,
                    med_rich=round((math.exp(np.median(H)) - 1) * 100, 1) if len(H) else None,
                    n_cheap=int(len(L)), n_rich=int(len(H)), gap=None if gap is None else round(gap, 1),
                    halves_ok=halves_ok, halves_of=with_h, timing_beats=beat, timing_of=len(tims))
        summ['grade'] = grade(summ)
    else:
        summ['grade'] = 'Untested'
    return rows, summ


def grade(s):
    if s['p_wrong'] < 0.05 and s['ic'] > 0:
        return 'Wrong way'
    gap_ok = s['gap'] is not None and s['gap'] > 0
    if (s['ic'] < 0 and s['p'] < 0.05 and s['halves_of'] and s['halves_ok'] * 2 > s['halves_of'] and gap_ok
            and s['timing_of'] and s['timing_beats'] * 2 > s['timing_of']):
        return 'Evidence'
    if s['ic'] < 0 and s['p'] < 0.20 and gap_ok:
        return 'Some evidence'
    return 'No evidence'


def add_months(m, k):
    y, mo = map(int, m.split('-'))
    t = y * 12 + mo - 1 + k
    return f'{t // 12}-{t % 12 + 1:02d}'


# ------------------------------------------------------------------ run and report
def run():
    rng = np.random.default_rng(6)
    board = board_readings()
    cards = []
    for key, label, log in ENGINES:
        months = log_months(log)
        mine = {rid: v for rid, v in board.items() if engine_of(rid) == key}
        card = {'engine': key, 'name': label, 'log_months': len(months),
                'log_from': months[0] if months else None, 'log_to': months[-1] if months else None}
        if mine:
            rows, summ = evaluate(mine, rng)
            card.update(source='rebuilt from repo inputs (live weights; in-sample)', readings=rows, summary=summ)
        else:
            first = months[0] if months else None
            card.update(source='score log only', readings=[], summary={'grade': 'Untested', 'months_with_outcome': 0},
                        first_outcome=add_months(first, 12) if first else None,
                        testable_from=add_months(first, 12 + MIN_N - 1) if first else None)
        if key == 'sectors':
            rows, summ = evaluate(nse_proxy(), rng)
            card['proxy'] = {'what': 'ten NSE indices 2005-2026 scored on valuation alone (research/board-lab/lab.py): '
                                     'a stand-in for the valuation side of this engine, not the engine',
                             'readings': rows, 'summary': summ}
        cards.append(card)
    return cards


def pct(v):
    return '—' if v is None else f'{v:+.1f}%'


def report(cards):
    tested = [c for c in cards if c['summary']['grade'] != 'Untested']
    L = ['# One back-test, all 13 engines', '',
         f'Board upgrade #6. Method: `scripts/research/backtest.py`. Updated {datetime.date.today().isoformat()}. '
         'The same walk-forward tests for every engine whose score history exists: rank correlation of score with the '
         'next 12 months (the claim is negative: cheap before gains), tested against the score shifted in time; the '
         'sign in each half; the median 12-month result after a score of 35 or below against one above 65; and '
         'holding the asset by band against a constant holding at the same average exposure. Not investment advice.', '',
         f'**Read this first.** {len(tested)} of 13 engines can be tested on history in this repo, and all of them are '
         '**in-sample**: their cheap/rich lines and weights were set in 2026 knowing this history, so a pass is an '
         'upper bound. The first out-of-sample test is the [2027 pre-registration](../preregistration-2027/README.md). '
         'The other engines have two months of scores; each card says when a first test becomes possible.', '',
         '## Report card', '',
         '| Engine | Grade | History | Months with outcome | Rank corr. (p) | After ≤35 | After >65 | Timing beats same-exposure hold |',
         '|---|---|---|---:|---|---|---|---|']
    for c in cards:
        s = c['summary']
        if s['grade'] == 'Untested':
            hist = f"{c['log_months']} months of scores" + (f"; first outcome {c['first_outcome']}, testable from {c['testable_from']}" if c.get('first_outcome') else '')
            L.append(f"| {c['name']} | Untested | {hist} | 0 | — | — | — | — |")
        else:
            r0 = c['readings']
            hist = f"{len(r0)} reading{'s' if len(r0) > 1 else ''}, {min(r['from'] for r in r0)} to {max(r['to'] for r in r0)}"
            L.append(f"| {c['name']} | **{s['grade']}** | {hist} | {s['months_with_outcome']} | {s['ic']:+.2f} ({s['p']:.3f}) | "
                     f"{pct(s['med_cheap'])} (n {s['n_cheap']}) | {pct(s['med_rich'])} (n {s['n_rich']}) | {s['timing_beats']} of {s['timing_of']} |")
        if c.get('proxy'):
            P = c['proxy']['summary']
            L.append(f"| ↳ proxy: NSE valuation only | {P['grade']} (proxy) | {len(c['proxy']['readings'])} indices, 2005–2026 | "
                     f"{P['months_with_outcome']} | {P['ic']:+.2f} ({P['p']:.3f}) | {pct(P['med_cheap'])} (n {P['n_cheap']}) | "
                     f"{pct(P['med_rich'])} (n {P['n_rich']}) | {P['timing_beats']} of {P['timing_of']} |")
    L += ['', 'Rank corr.: pooled Spearman of score with the next 12-month return (each reading ranked within itself); '
          'p: one-sided, scores circularly shifted 12+ months against fixed outcomes (1,000 draws). After ≤35 / >65: '
          'median next-12-month price change and months. Timing: readings where holding by band (100/100/75/50/25/0%) '
          'earned more a year than a constant holding at the same average exposure, no costs.', '',
          'Grades: **Evidence** = negative rank correlation with p < 0.05, right sign in both halves of most readings, '
          'cheap beats rich, timing beats its matched hold in most readings; **Some evidence** = negative with p < 0.20 '
          'and cheap beats rich; **Wrong way** = positive with p < 0.05; **Untested** = under 48 months with an outcome.', '']
    for c in cards:
        blocks = [('', c['readings'])] + ([(' (proxy: NSE valuation only)', c['proxy']['readings'])] if c.get('proxy') else [])
        if not any(rs for _, rs in blocks):
            continue
        L += [f"## {c['name']}", '']
        for tag, rs in blocks:
            if not rs:
                continue
            if tag:
                L += [f"**Proxy{tag}.** {c['proxy']['what']}.", '']
            L += ['| Reading | Months | Rank corr. | Halves | After ≤35 (up) | After >65 (up) | Band timing / same-exposure hold / buy and hold, a year | Worst fall, timing / hold |',
                  '|---|---:|---:|---|---|---|---|---|']
            for r in rs:
                t = r.get('timing')
                if 'ic' not in r:
                    L.append(f"| {r['name']} | {r['n']} | — | — | — | — | too few months with a price and a 12-month outcome | — |")
                    continue
                up = lambda v: '—' if v is None else f'{v}%'
                L.append(f"| {r['name']} | {r['n']} | {r['ic']:+.2f} | "
                         f"{' / '.join(f'{h:+.2f}' for h in r.get('halves', [])) or '—'} | "
                         f"{pct(r.get('med_cheap'))} ({up(r.get('up_cheap'))} up, n {r.get('n_cheap', 0)}) | "
                         f"{pct(r.get('med_rich'))} ({up(r.get('up_rich'))} up, n {r.get('n_rich', 0)}) | "
                         + (f"{t['cagr']:+.1f}% / {t['cagr_const']:+.1f}% / {t['cagr_hold']:+.1f}% (exposure {t['avg_exposure']:.0%}) | {t['maxdd']:.0f}% / {t['maxdd_const']:.0f}% |" if t else '— | — |'))
            L.append('')
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'README.md'), 'w').write('\n'.join(L) + '\n')
    json.dump({'about': 'Back-test harness report card (scripts/research/backtest.py). In-sample; display only.',
               'updated': datetime.date.today().isoformat(), 'cards': cards},
              open(os.path.join(OUT, 'results.json'), 'w'), indent=1, default=float)


def main():
    cards = run()
    report(cards)
    for c in cards:
        s = c['summary']
        extra = f" IC {s['ic']:+.2f} p {s['p']:.3f} gap {s['gap']} timing {s['timing_beats']}/{s['timing_of']}" if 'ic' in s else ''
        px = c.get('proxy', {}).get('summary')
        print(f"{c['name']:26} {s['grade']:14}{extra}" + (f"  | proxy {px['grade']} IC {px['ic']:+.2f}" if px else ''))


if __name__ == '__main__':
    main()
