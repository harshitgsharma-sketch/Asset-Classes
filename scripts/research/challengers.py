"""Challenger engines (enhancement #3): slimmer versions of each engine, kept only on inputs with a record, run in
shadow next to the live engine and graded on what happened next.

The model court (scripts/research/model_court.py) already gives each input a verdict and a strict and lenient shadow
score. Those verdicts use the whole history, so a back-test of the court's shadow score is in-sample: the inputs were
picked knowing how things turned out. This script adds the missing honest version and a forward contest:

  Live            the engine as it is (rebuilt from inputs the court's way, with the same buckets and weights).
  Walk-forward    each month, each input's weight depends only on what was known at the time: the rank
                  correlation between its 1-100 score and the next 12 months' return, over months whose 12-month
                  outcome had already happened (at least 36 of them). The model expects a negative correlation
                  (rich score, lower return):
                      rho <= -0.10       keep (x1)
                      -0.10 < rho < 0.10 halve (x0.5)
                      rho >= +0.10       drop (x0)        pointing the wrong way so far
                      fewer than 36      keep (x1)        not enough record yet, as the court does
                  Altcoin inputs are judged pooled over the four coins, as the court pools them.
  Court (strict)  the court's strict shadow weights (earns 1, suggestive 0.5, no evidence 0, wrong way 0, untested 1).
                  Picked with hindsight: its back-test is shown but flagged in-sample.

Graded on months with a known 12-month outcome after the walk-forward rule could first judge an input:
  rank correlation of score with the next 12-month return (more negative = better ranking), and the median annualised
  12-month return after scores of 35 or below minus after 65 or above.

Forward contest: runs daily in the refresh Action. From the 5th of each month (after the monthly model run on the 3rd,
as the forecast ledger does) the first run appends that month's three scores for each reading to research/challengers/ledger.csv
(never rewritten). Scores in the ledger are the published score plus the challenger's difference from the rebuilt
live score, so vetoes and rules the engines apply stay in. Promotion rule, proposed: a challenger replaces a live
engine only after 24 ledger months, if it ranks the 12-month outcomes better than live in both halves of them. That
is the owner's call. Nothing here changes a live score.

Covers the engines the court can test (gold, Nifty 50, Bitcoin, seven commodities, four altcoins). The other engines
have two months of inputs: nothing to judge yet.

    python3 scripts/research/challengers.py   -> research/challengers/README.md, results.json, ledger.csv (appended)
"""
import csv, json, math, os, sys
from datetime import date
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS = os.path.join(ROOT, 'models')
OUT = os.path.join(ROOT, 'research', 'challengers')
sys.path.insert(0, MODELS)
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'research'))
sys.path.insert(0, os.path.join(ROOT, 'research', 'board-lab'))
import model_court as mc   # noqa: E402

MIN_KNOWN = 36
KEEP, DROP = -0.10, 0.10
TIE = 0.02                # rank correlations closer than this count as the same in the report
VARIANTS = ('live', 'walk_forward', 'court_strict')
LEDGER_COLS = ['month', 'reading', 'name', 'published', 'walk_forward', 'court_strict', 'live_rebuilt', 'recorded']
# score log -> (id prefix, key column) for the published scores
LOGS = {'gold': ('gold-score-log.csv', None), 'nifty': ('nifty-score-log.csv', None), 'btc': ('btc-score-log.csv', None),
        'commodities': ('commodities-score-log.csv', 'commodity'), 'altcoins': ('altcoin-score-log.csv', 'coin')}


def spearman(a, b):
    ok = ~np.isnan(a) & ~np.isnan(b)
    if ok.sum() < MIN_KNOWN:
        return np.nan
    x, y = pd.Series(a[ok]).rank().values, pd.Series(b[ok]).rank().values
    if x.std() == 0 or y.std() == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def fwd12(price):
    lp = np.log(np.asarray(price, float))
    return np.r_[lp[12:] - lp[:-12], np.full(12, np.nan)]


def mult(rho):
    if rho is None or np.isnan(rho):
        return 1.0
    return 1.0 if rho <= KEEP else 0.0 if rho >= DROP else 0.5


# ------------------------------------------------------------------ readings: inputs as 1-100 score series
def readings():
    """[{id, name, model, months, f12, inputs: [(key, name, bucket, weight, s)], bucket_w, thin, min_live}]"""
    out = []
    for engine, price, model, rid, name in (('gold', 'gold_usd', 'gold', 'GOLD', 'Gold'),
                                            ('nifty', 'nifty', 'nifty', 'NIFTY50', 'Nifty 50'),
                                            ('btc', 'btc_usd', 'btc', 'BTC', 'Bitcoin')):
        m, df, cases = mc.spec_cases(engine, price, model)
        ins = [(c['key'], c['name'], c['bucket'], c['weight'], c['pairs'][0][0] if c['pairs'] else np.full(len(df), np.nan))
               for c in cases]
        out.append({'id': rid, 'name': name, 'model': model, 'months': [str(x) for x in df.month],
                    'f12': fwd12(df[price].values), 'inputs': ins, 'bucket_w': m.BUCKET_W, 'thin': None, 'min_live': 1})
    co, cfg, frames = mc.commodity_frames()
    for c in cfg['commodities']:
        fr = frames[c['key']]
        recs = fr.to_dict('records')
        ins = []
        for ind in c['indicators']:
            x = np.array([co.DERIVE[ind['derive']](r, c['key']) for r in recs], dtype=float)
            s = np.array([co.ind_score(ind['cheap'], ind['rich'], v) if not np.isnan(v) else np.nan for v in x])
            ins.append((ind['id'], ind['name'], ind['bucket'], ind['I'] * ind['S'] * ind['R'] * ind['St'], s))
        out.append({'id': 'CMD_' + c['key'], 'name': c['key'].title(), 'model': 'commodities',
                    'months': [str(x) for x in fr.month], 'f12': fwd12(fr[c['price_col']].values), 'inputs': ins,
                    'bucket_w': c['buckets'], 'thin': co.THIN_SHRINK, 'min_live': co.MIN_LIVE})
    ac, frames = mc.altcoin_frames()
    for key, name, _ in ac.COINS:
        d = frames[key]
        ins = []
        for i in ac.IND:
            x = pd.to_numeric(d[i[3]], errors='coerce').values
            s = np.where(np.isnan(x), np.nan, np.clip(1 + 99 * (x - i[8]) / (i[9] - i[8]), 1, 100))
            ins.append((i[0], i[1], i[2], i[4] * i[5] * i[6] * i[7], s))
        out.append({'id': 'CRY_' + key, 'name': name, 'model': 'altcoins', 'months': [str(x) for x in d.index],
                    'f12': fwd12(d['price'].values), 'inputs': ins, 'bucket_w': ac.BUCKETS, 'thin': ac.THIN_SHRINK,
                    'min_live': ac.MIN_LIVE})
    return out


# ------------------------------------------------------------------ walk-forward weights
def wf_rhos(group):
    """For readings judged together (one reading, or the four pooled altcoins): {input key: [rho known at month t]}
    per reading, using only pairs whose 12-month outcome had happened by t (month index <= t - 12)."""
    keys = [k for k, *_ in group[0]['inputs']]
    out = [{} for _ in group]
    for j, k in enumerate(keys):
        for g, r in enumerate(group):
            T = len(r['months'])
            rhos = np.full(T, np.nan)
            for t in range(T):
                ss, ff = [], []
                for r2 in group:
                    # align the pooled reading by calendar month: outcome known by r's month t
                    cut = r['months'][t]
                    idx = [i for i, m in enumerate(r2['months']) if m <= cut]
                    if len(idx) <= 12:
                        continue
                    lim = idx[-1] - 12
                    ss.append(r2['inputs'][j][4][:lim + 1]); ff.append(r2['f12'][:lim + 1])
                if ss:
                    rhos[t] = spearman(np.concatenate(ss), np.concatenate(ff))
            out[g][k] = rhos
    return out


def scores(r, w_of):
    """Score per month with weight multipliers w_of(key, t)."""
    T = len(r['months'])
    res = np.full(T, np.nan)
    for t in range(T):
        it = [(b, w * w_of(k, t), s[t]) for k, _, b, w, s in r['inputs']]
        if sum(not np.isnan(s) for _, _, s in it) < r['min_live']:
            continue
        res[t] = mc.bucket_osc(it, r['bucket_w'], r['thin'])
    return res


def grade(x, f, ok):
    x, f = x[ok], f[ok]
    rho = spearman(x, f)
    ann = lambda v: (math.exp(float(np.median(v))) - 1) * 100 if len(v) >= 6 else None
    c, h = ann(f[x <= 35]), ann(f[x >= 65])
    return {'rho': None if np.isnan(rho) else round(rho, 3), 'cheap_med12': None if c is None else round(c, 1),
            'rich_med12': None if h is None else round(h, 1), 'n_cheap': int((x <= 35).sum()), 'n_rich': int((x >= 65).sum()),
            'edge': None if c is None or h is None else round(c - h, 1)}


def band(x):
    return mc._band(x)


def published(model):
    f, key = LOGS[model]
    rows = list(csv.DictReader(open(os.path.join(MODELS, f), encoding='utf-8')))
    out = {}
    for r in rows:
        k = r[key] if key else ''
        try:
            out[(k, r['month'])] = float(r['oscillator'])
        except (TypeError, ValueError):
            pass
    return out


# ------------------------------------------------------------------ run
def run():
    os.chdir(MODELS)
    sw = json.load(open(os.path.join(ROOT, 'research', 'model-court', 'shadow-weights.json')))['models']
    rs = readings()
    groups = [[r] for r in rs if r['model'] != 'altcoins'] + [[r for r in rs if r['model'] == 'altcoins']]
    results = []
    for g in groups:
        rh = wf_rhos(g)
        for r, rho in zip(g, rh):
            court = {k: sw.get(r['model'], {}).get(k, {}).get('strict', 1.0) for k, *_ in r['inputs']}
            v = {'live': scores(r, lambda k, t: 1.0),
                 'walk_forward': scores(r, lambda k, t: mult(rho[k][t])),
                 'court_strict': scores(r, lambda k, t: court[k])}
            judged = np.array([any(not np.isnan(rho[k][t]) for k in rho) for t in range(len(r['months']))])
            ok = judged & ~np.isnan(r['f12']) & ~np.isnan(v['live']) & ~np.isnan(v['walk_forward'])
            okc = ok & ~np.isnan(v['court_strict'])     # the strict court version is blank where it drops every input
            last = max(t for t in range(len(r['months'])) if not np.isnan(v['live'][t]))
            today = []
            for k, nm, b, w, s in r['inputs']:
                x = rho[k][last]
                today.append({'key': k, 'name': nm, 'bucket': b, 'rho_known': None if np.isnan(x) else round(float(x), 3),
                              'walk_forward': mult(x), 'court_strict': court[k]})
            okb = ~np.isnan(v['live']) & ~np.isnan(v['walk_forward'])
            results.append({
                'id': r['id'], 'name': r['name'], 'model': r['model'], 'month': r['months'][last],
                'latest': {k: (None if np.isnan(v[k][last]) else round(float(v[k][last]), 1)) for k in VARIANTS},
                'graded_months': int(ok.sum()),
                'graded_from': r['months'][int(np.argmax(ok))] if ok.any() else None,
                'graded_to': r['months'][len(ok) - 1 - int(np.argmax(ok[::-1]))] if ok.any() else None,
                'grades': {k: grade(v[k], r['f12'], ok) for k in VARIANTS[:2]} if ok.sum() >= MIN_KNOWN else None,
                'court_grade': grade(v['court_strict'], r['f12'], okc) if okc.sum() >= MIN_KNOWN else None,
                'court_graded_months': int(okc.sum()),
                'wf_other_band_months': int(sum(band(a) != band(b) for a, b in zip(v['live'][okb], v['walk_forward'][okb]))),
                'wf_months': int(okb.sum()),
                'wf_mean_move': round(float(np.mean(np.abs(v['live'][okb] - v['walk_forward'][okb]))), 1) if okb.any() else None,
                'inputs_today': today})
    return results


FREEZE_DAY = 5           # ledger rows are written from this day of the month, after the monthly model run


def ledger(results, today=None):
    today = today or date.today()
    if today.day < FREEZE_DAY:
        return 0
    p = os.path.join(OUT, 'ledger.csv')
    have = set()
    if os.path.exists(p):
        have = {(r['month'], r['reading']) for r in csv.DictReader(open(p, encoding='utf-8'))}
    pubs = {}
    new = []
    for r in results:
        if (r['month'], r['id']) in have:
            continue
        if r['model'] not in pubs:
            pubs[r['model']] = published(r['model'])
        key = r['id'].split('_', 1)[1] if '_' in r['id'] else ''
        pub = pubs[r['model']].get((key, r['month']))
        if pub is None:
            continue
        lv = r['latest']['live']
        new.append({'month': r['month'], 'reading': r['id'], 'name': r['name'], 'published': pub,
                    'walk_forward': round(min(100, max(1, pub + r['latest']['walk_forward'] - lv)), 1),
                    'court_strict': '' if r['latest']['court_strict'] is None else round(min(100, max(1, pub + r['latest']['court_strict'] - lv)), 1),
                    'live_rebuilt': lv, 'recorded': today.isoformat()})
    if new:
        exists = os.path.exists(p)
        with open(p, 'a', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, LEDGER_COLS, lineterminator='\n')
            if not exists:
                w.writeheader()
            w.writerows(new)
    return len(new)


def fmt(g, k):
    x = g[k]
    return '–' if x is None else (f'{x:+.2f}' if k == 'rho' else f'{x:+.0f}%' if k in ('cheap_med12', 'rich_med12', 'edge') else str(x))


def report(results, n_new):
    L = ['# Challenger engines (shadow)', '',
         'Enhancement #3. Slimmer versions of each engine that keep weight only on inputs with a record, run in shadow '
         'next to the live engine. Method, rules and limits: [`scripts/research/challengers.py`](../../scripts/research/challengers.py). '
         '**No live score changes.**', '',
         '- **Walk-forward**: each month, an input keeps its weight only if, on outcomes already known at the time, a rich '
         'score had come before lower 12-month returns (rank correlation -0.10 or below). Between -0.10 and +0.10 it is '
         'halved; at +0.10 or above it is dropped. Fewer than 36 known outcomes: kept. No hindsight.',
         '- **Court (strict)**: the [model court](../model-court/README.md)\'s strict weights. They were chosen on the whole '
         'history, so their back-test below is **in-sample** and flatters them.', '',
         '## Back-test: how well each version ranked the next 12 months', '',
         'Rank correlation of score with the next 12-month return (more negative = better: rich scores came before '
         'lower returns), over months after the walk-forward rule could first judge an input and whose outcome is known. '
         'Edge = median annualised 12-month return after a score of 35 or below minus after 65 or above.', '',
         '| Reading | Months graded | Live rho | Walk-forward rho | Live edge | Walk-forward edge | Court rho, in-sample (months) | Court edge, in-sample |',
         '|---|---|---|---|---|---|---|---|']
    better = worse = 0; tested = 0
    for r in results:
        g = r['grades']
        if not g:
            L.append(f"| {r['name']} | {r['graded_months']} | – | – | – | – | – | – |")
            continue
        tested += 1
        a, b = g['walk_forward']['rho'], g['live']['rho']
        if a is not None and b is not None:
            better += a < b - TIE; worse += a > b + TIE
        cg = r['court_grade']
        L.append(f"| {r['name']} | {r['graded_months']} ({r['graded_from']} to {r['graded_to']}) | {fmt(g['live'], 'rho')} | "
                 f"{fmt(g['walk_forward'], 'rho')} | {fmt(g['live'], 'edge')} | {fmt(g['walk_forward'], 'edge')} | "
                 f"{fmt(cg, 'rho') if cg else '–'} ({r['court_graded_months']}) | {fmt(cg, 'edge') if cg else '–'} |")
    L += ['', f'Of {tested} readings with enough graded months, the walk-forward challenger ranked the next 12 months '
          f'**better** than live for {better}, **worse** for {worse} and about the same (within {TIE}) for {tested - better - worse}. Monthly windows overlap, so a dozen graded months hold roughly one independent '
          'outcome: read these as leanings, not verdicts.', '',
          '## Latest month: live vs challengers', '',
          'Rebuilt scores (the court\'s way, before vetoes and special rules); the ledger stores them on the published scale.', '',
          '| Reading | Month | Live | Walk-forward | Court (strict) | Walk-forward in another band (months) | Inputs kept / halved / dropped today |',
          '|---|---|---|---|---|---|---|']
    for r in results:
        t = r['inputs_today']; lt = r['latest']
        kp = sum(x['walk_forward'] == 1 for x in t); hv = sum(x['walk_forward'] == 0.5 for x in t); dr = sum(x['walk_forward'] == 0 for x in t)
        cs = '–' if lt['court_strict'] is None else f"{lt['court_strict']} {band(lt['court_strict'])}"
        L.append(f"| {r['name']} | {r['month']} | {lt['live']} {band(lt['live'])} | {lt['walk_forward']} {band(lt['walk_forward'])} | "
                 f"{cs} | {r['wf_other_band_months']} of {r['wf_months']} | {kp} / {hv} / {dr} |")
    L += ['', '## Inputs the walk-forward rule drops today', '',
          'Known record says a rich score of these inputs came before **higher** 12-month returns so far (rank correlation +0.10 or above).', '']
    seen = set()
    for r in results:
        for x in r['inputs_today']:
            tag = (r['model'] if r['model'] == 'altcoins' else r['id'], x['key'])
            if x['walk_forward'] == 0 and tag not in seen:
                seen.add(tag)
                L.append(f"- **{x['name']}** ({'altcoins, pooled' if r['model'] == 'altcoins' else r['name']}): rho {x['rho_known']:+.2f}; "
                         f"court verdict weight {x['court_strict']}")
    if not seen:
        L.append('- None.')
    L += ['', '## Forward contest', '',
          f'From the 5th of each month, after the monthly model run, the daily refresh appends that month to [`ledger.csv`](ledger.csv) (append-only; {n_new} rows added this run). '
          'Proposed promotion rule: after 24 ledger months, a challenger replaces its live engine only if it ranks the '
          '12-month outcomes better in both halves of them. Switching is the owner\'s call.', '',
          '## Limits', '',
          '- Gold, Nifty 50 and Bitcoin have inputs from 2018, so the walk-forward rule first judges in 2022 and only '
          'about four years are graded. Commodities and altcoins have longer price histories but short macro inputs.',
          '- Rebuilt live scores are the court\'s reconstruction: close to, but not exactly, the published scores '
          '(vetoes and euphoria rules are not applied).',
          '- Thresholds (36 outcomes, ±0.10) are set once here, not tuned; changing them after seeing results would '
          'bring hindsight back.', '']
    return '\n'.join(L)


def main():
    os.makedirs(OUT, exist_ok=True)
    res = run()
    n_new = ledger(res)
    json.dump({'about': 'Challenger engines (enhancement #3). Shadow only; no live score changes.',
               'rule': {'min_known': MIN_KNOWN, 'keep_at_or_below': KEEP, 'drop_at_or_above': DROP},
               'readings': res}, open(os.path.join(OUT, 'results.json'), 'w'), indent=1, default=float)
    open(os.path.join(OUT, 'README.md'), 'w').write(report(res, n_new))
    print(f'{len(res)} readings; {n_new} ledger rows added', file=sys.stderr)


if __name__ == '__main__':
    main()
