"""Board lab: ten tools built on the tests in knowledge/board-lab-research-2026-12.md.

Runs daily at the end of build_signals.py (after data/signals.json is written). Writes:
  data/lab.json             - everything the Lab tab and the item panels show
  data/forecast-ledger.json - append-only: one frozen entry per headline reading per month, graded later

Display only: nothing here changes a score. Each part is wrapped so one failure leaves the others.
"""
import os, sys, json, csv, math, datetime, traceback
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'research', 'board-lab'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import lab  # noqa: E402  (panel, gold, helpers)

D = os.path.join(ROOT, 'data')
OUT = os.path.join(D, 'lab.json')
LEDGER = os.path.join(D, 'forecast-ledger.json')
RES = os.path.join(ROOT, 'research', 'board-lab', 'results')
KEY2ID = {'NIFTY50': 'NIFTY50', 'MIDCAP': 'SEC_MIDCAP150', 'SMALLCAP': 'SEC_SMALLCAP250', 'BANK': 'SEC_BANK', 'IT': 'SEC_IT',
          'FMCG': 'SEC_FMCG', 'PHARMA': 'SEC_PHARMA', 'METAL': 'SEC_METAL', 'REALTY': 'SEC_REALTY', 'AUTO': 'SEC_AUTO'}
QS = [0.1, 0.25, 0.5, 0.75, 0.9]
R = lab.r
TODAY = datetime.date.today()


def res(name):
    p = os.path.join(RES, name)
    return json.load(open(p)) if os.path.exists(p) else None


def signals():
    return json.load(open(os.path.join(D, 'signals.json')))


# ------------------------------------------------------------------ 2 · twins, 7 · path risk, 4 · ranges (NSE indices)
TWIN_FEATS = ['val', 'pe_pct', 'pb_pct', 'dy_pct', 'mom12', 'mom36', 'dd', 'ma10_gap', 'rs12', 'eps_g12']
rng = np.random.default_rng(11)


def boot(rets, h=36, n=3000, block=12):
    rets = np.asarray(rets, float); rets = rets[~np.isnan(rets)]
    if len(rets) < 48:
        return None
    starts = rng.integers(0, len(rets) - block, size=(n, h // block))
    paths = np.array([np.prod(1 + np.concatenate([rets[s:s + block] for s in row])) - 1 for row in starts])
    return np.quantile(paths, QS), float(np.mean(paths < 0))


def nse_parts(P):
    out = {}
    P = P.copy()
    P['r1'] = P.groupby('key').tri.pct_change()
    known = P.dropna(subset=['val', 'cum36']).copy()
    for f in TWIN_FEATS:
        known[f] = known[f].fillna(known[f].median())
    mu, sd = known[TWIN_FEATS].mean(), known[TWIN_FEATS].std().replace(0, 1)
    X = ((known[TWIN_FEATS] - mu) / sd).values
    bandq = {b: (np.quantile(g.cum36, QS), float((g.cum36 < 0).mean()), len(g)) for b, g in known.groupby('band')}
    for key, iid in KEY2ID.items():
        g = P[(P.key == key) & P.val.notna()]
        if g.empty:
            continue
        now = g.iloc[-1]
        x = ((now[TWIN_FEATS].astype(float).fillna(known[TWIN_FEATS].median()) - mu) / sd).values
        d = np.sqrt(((X - x) ** 2).sum(axis=1))
        order = np.argsort(d)
        picked, seen = [], set()
        for i in order:   # five twins, at most one per index per 12 months so the list is not one episode
            r = known.iloc[i]
            tag = (r.key, r.month.ordinal // 12)
            if tag in seen:
                continue
            seen.add(tag); picked.append((i, d[i]))
            if len(picked) == 5:
                break
        top15 = known.iloc[order[:15]]
        twins = [dict(key=known.iloc[i].key, name=lab.INDICES[known.iloc[i].key][3].split(' (')[0], month=str(known.iloc[i].month),
                      val=R(known.iloc[i].val, 0), dist=R(dd, 2), fwd12=R(known.iloc[i].fwd12), cum36=R(known.iloc[i].cum36),
                      rel36=R(known.iloc[i].rel36), mdd36=R(known.iloc[i].mdd36)) for i, dd in picked]
        spread = float(np.percentile(top15.cum36, 75) - np.percentile(top15.cum36, 25))
        # 3-yr range: average of the band's pooled history and a block bootstrap of the index's own returns
        bq, bl, bn = bandq.get(now.band, (np.quantile(known.cum36, QS), float((known.cum36 < 0).mean()), len(known)))
        bt = boot(P[P.key == key].r1.values)
        blend = (bq + bt[0]) / 2 if bt else bq
        flags = []
        if pd.notna(now.eps_g12) and now.eps_g12 < -0.10:
            flags.append(dict(k='eps_falling', txt=f'Earnings down {abs(now.eps_g12) * 100:.0f}% over 12 months'))
        if pd.notna(now.dd) and now.dd < -0.40:
            flags.append(dict(k='deep_dd', txt=f'{abs(now.dd) * 100:.0f}% below its high'))
        out[iid] = dict(key=key, label=lab.INDICES[key][3], month=str(now.month), val=R(now.val, 0), band=now.band,
                        state=dict(pe=R(now.pe, 1), pb=R(now.pb, 2), pe_pct=R(now.pe_pct, 0), pb_pct=R(now.pb_pct, 0), mom12=R(now.mom12),
                                   dd=R(now.dd), eps_g12=R(now.eps_g12)),
                        twins=twins, twin_spread36=R(spread), twin_median36=R(float(np.median(top15.cum36))),
                        range36=dict(q=[R(v) for v in blend], p_loss=R((bl + bt[1]) / 2 if bt else bl), band_n=bn, method='blend' if bt else 'band'),
                        path_risk=flags)
    return out


# ------------------------------------------------------------------ 4 · ranges for gold, Bitcoin, base metals (own returns only)
def other_ranges():
    out = {}
    g = lab.gold_inr()
    out['GOLD'] = ('Gold in INR', g.gold.pct_change().values, 'monthly since 2005')
    cr = pd.read_csv(os.path.join(ROOT, 'models', 'crypto-prices-monthly.csv'))
    out['BTC'] = ('Bitcoin in USD', cr.btc_usd.pct_change().values, 'monthly since 2014')
    cm = pd.read_csv(os.path.join(ROOT, 'models', 'commodity-prices-monthly.csv'))
    for col, iid, nm in (('aluminium_usd_t', 'CMD_ALUMINIUM', 'Aluminium'), ('zinc_usd_t', 'CMD_ZINC', 'Zinc'),
                         ('ironore_usd_t', 'CMD_IRONORE', 'Iron ore'), ('natgas_usd_mmbtu', 'CMD_NATGAS', 'Natural gas')):
        out[iid] = (nm + ' in USD', cm[col].pct_change().values, 'World Bank monthly since 2000')
    res_ = {}
    for iid, (nm, r, src) in out.items():
        b = boot(r)
        if b:
            res_[iid] = dict(label=nm, q=[R(v) for v in b[0]], p_loss=R(b[1]), method='bootstrap', source=src)
    return res_


# ------------------------------------------------------------------ 3 · price ladder
def ladder():
    import provisional_scores as ps
    sys.path.insert(0, os.path.join(ROOT, 'models'))
    cwd = os.getcwd(); os.chdir(os.path.join(ROOT, 'models'))
    try:
        import h3_reverse as h3
        base = h3.run_prices()
        mults = np.round(np.exp(np.linspace(np.log(0.3), np.log(3.0), 41)), 4)
        out = {}
        for item, key in [(k, v[2]) for k, v in h3.JOBS.items()] + list(h3.CMD.items()):
            curve = []
            for m in mults:
                live = dict(base); live[key] = base[key] * m
                curve.append((float(live[key]), float(h3.score(item, live))))
            px = np.array([c[0] for c in curve]); sc = np.array([c[1] for c in curve])
            lines = {}
            for line in (20, 35, 50, 65, 80):
                if sc.min() <= line <= sc.max() and np.all(np.diff(sc) >= -1e-6):
                    lines[str(line)] = R(float(np.interp(line, sc, px)), 2)
                else:
                    lines[str(line)] = None
            out[item] = dict(price_key=key, run_price=base[key], usdinr=base['usdinr'], score_at_run=R(h3.score(item, base), 1),
                             lines=lines, reach=[R(sc.min(), 1), R(sc.max(), 1)],
                             curve=[[R(p, 2), R(s, 1)] for p, s in curve[::2]])
        return out
    finally:
        os.chdir(cwd)


# ------------------------------------------------------------------ 10 · contradictions
def contradictions(P):
    G = lab.gold_inr()
    n = P[P.key == 'NIFTY50'].set_index('month')
    m = P[P.key == 'MIDCAP'].set_index('month')
    s = P[P.key == 'SMALLCAP'].set_index('month')
    gold_pct = lab.pit_pct(G.gold.where(G.gold > 0), min_n=60)
    last = lambda x: R(x.dropna().iloc[-1], 0) if x.dropna().size else None
    hist = res('h10_contradictions.json') or {}
    pairs = [
        dict(id='nifty_gold', name='Nifty 50 vs gold', a_label='Valuation gap (Nifty valuation vs gold price percentile)',
             a=last((n.val - gold_pct + 50).clip(1, 100)), b_label='Nifty TRI ÷ gold ratio percentile', b=last(G['pct']),
             items=['NIFTY50', 'GOLD'], hist=hist.get('nifty_vs_gold'), winner='ratio'),
        dict(id='mid_large', name='Midcap vs Nifty 50', a_label='Valuation gap (Midcap − Nifty valuation, centred on 50)',
             a=last((m.val - n.val + 50).clip(1, 100)), b_label='Midcap ÷ Nifty TRI ratio percentile', b=last(lab.pit_pct(m.tri / n.tri, min_n=60)),
             items=['SEC_MIDCAP150', 'NIFTY50'], hist=hist.get('mid_vs_large'), winner='ratio'),
        dict(id='small_large', name='Smallcap vs Nifty 50', a_label='Valuation gap (Smallcap − Nifty valuation, centred on 50)',
             a=last((s.val - n.val + 50).clip(1, 100)), b_label='Smallcap ÷ Nifty TRI ratio percentile', b=last(lab.pit_pct(s.tri / n.tri, min_n=60)),
             items=['SEC_SMALLCAP250', 'NIFTY50'], hist=hist.get('small_vs_large'), winner='ratio'),
    ]
    for p in pairs:
        a, b = p['a'], p['b']
        p['state'] = None if a is None or b is None else ('disagree' if (a - 50) * (b - 50) < 0 and abs(a - b) >= 30 else 'agree')
        p['lean'] = None if b is None else ('first rich' if b > 66 else 'first cheap' if b < 34 else 'middle')
    return pairs


# ------------------------------------------------------------------ 9 · time machine
def timeline(P):
    months = sorted(set(str(m) for m in P[P.val.notna()].month))
    idx = {}
    for key, iid in KEY2ID.items():
        g = P[P.key == key].set_index(P[P.key == key].month.astype(str))
        idx[iid] = {'label': lab.INDICES[key][3].split(' (')[0],
                    'val': [R(g.val.get(m), 0) if m in g.index else None for m in months],
                    'fwd12': [R(g.fwd12.get(m)) if m in g.index else None for m in months],
                    'cum36': [R(g.cum36.get(m)) if m in g.index else None for m in months]}
    board = {}
    M = os.path.join(ROOT, 'models')
    for iid, f, nm, filt in (('GOLD', 'gold-score-log.csv', 'Gold', None), ('NIFTY50', 'nifty-score-log.csv', 'Nifty 50 (board)', None),
                             ('BTC', 'btc-score-log.csv', 'Bitcoin', None)):
        d = pd.read_csv(os.path.join(M, f)).set_index('month')
        board[iid] = dict(label=nm, score=[R(d.oscillator.get(m), 1) if m in d.index else None for m in months],
                          live=[('reconstructed' not in str(d.source.get(m, ''))) if m in d.index else None for m in months])
    c = pd.read_csv(os.path.join(M, 'commodities-score-log.csv'))
    for k, nm in (('SILVER', 'Silver'), ('BRENT', 'Brent crude'), ('COPPER', 'Copper')):
        d = c[c.commodity == k].set_index('month')
        board['CMD_' + k] = dict(label=nm, score=[R(d.oscillator.get(m), 1) if m in d.index else None for m in months],
                                 live=[('reconstructed' not in str(d.source.get(m, ''))) if m in d.index else None for m in months])
    moments = {'2018-01': 'Small-cap peak', '2020-03': 'Covid crash', '2021-10': 'Post-Covid peak', '2022-06': '2022 low',
               '2024-09': '2024 peak', '2025-03': '2025 correction low'}
    return dict(months=months, indices=idx, board=board, moments=moments)


# ------------------------------------------------------------------ 6 · claims atlas, 5 · creator consensus
def claims():
    import h6_claims as h6
    C = h6.parse()
    base, S = h6.score(C)
    keep = ('id', 'idea', 'decision', 'outcome', 'where', 'verdict', 'verdict_note', 'source', 'note', 'person', 'week')
    C = [{k: c.get(k) for k in keep} for c in C]
    queue = [c for c in C if c['outcome'] == 'candidate']
    momentum = [c for c in C if c['verdict'] is not None and any(w in c['idea'].lower() for w in ('momentum', 'strength', 'parabolic', 'trend'))]
    return dict(truth_rate=R(base, 2), n=len(C), judged=sum(c['verdict'] is not None for c in C),
                by_outcome={o: sum(c['outcome'] == o for c in C) for o in ('held', 'failed', 'covered', 'covered_checked', 'candidate', 'knowledge')},
                sources=S, claims=C, queue=[c['id'] for c in queue],
                momentum_note=dict(n=len(momentum), mean_verdict=R(np.mean([c['verdict'] for c in momentum]), 2) if momentum else None))


def consensus(items_by_id):
    p = os.path.join(ROOT, 'knowledge', 'creator-stances.csv')
    rows = list(csv.DictReader(open(p, encoding='utf-8'))) if os.path.exists(p) else []
    cutoff = (TODAY - datetime.timedelta(days=365)).isoformat()
    by = {}
    for r in rows:
        try:
            r['stance'] = int(r['stance'])
        except ValueError:
            continue
        by.setdefault(r['item'], []).append(r)
    out = []
    for item, rs in by.items():
        recent = [r for r in rs if r['date'] >= cutoff]
        latest = {}
        for r in sorted(recent, key=lambda r: r['date']):
            latest[r['channel']] = r          # one vote per channel: its latest stance
        votes = list(latest.values())
        if not votes:
            continue
        mean = float(np.mean([v['stance'] for v in votes]))
        same = max(sum(v['stance'] > 0 for v in votes), sum(v['stance'] < 0 for v in votes))
        it = items_by_id.get(item, {})
        out.append(dict(item=item, name=it.get('name', item), score=it.get('score'), channels=len(votes), mean=R(mean, 2),
                        agree=same, crowded=len(votes) >= 3 and same == len(votes),
                        against_board=(it.get('score') is not None and ((mean > 0 and it['score'] > 65) or (mean < 0 and it['score'] < 35))),
                        votes=[dict(date=v['date'], channel=v['channel'], stance=v['stance'], confidence=v['confidence'], evidence=v['evidence'], video=v['video']) for v in votes]))
    return dict(rows=len(rows), assets=sorted(out, key=lambda x: (-x['channels'], x['mean'])), window_days=365)


# ------------------------------------------------------------------ 1 · forecast ledger
LEDGER_MODELS = ('core', 'sectors', 'factors', 'global', 'commodities', 'crypto', 'reits')


def price_now(sig, para):
    """Latest price per item id: daily closes from the parabolic check, else the board's live prices."""
    px = {}
    for iid, v in (para.get('items') or {}).items():
        if isinstance(v, dict) and v.get('close'):
            px[iid] = (float(v['close']), v.get('asof'))
    pv = (sig.get('prices') or {}).get('values') or {}
    for iid, k in (('GOLD', 'gold_usd'), ('NIFTY50', 'nifty'), ('BTC', 'btc_usd'), ('CMD_SILVER', 'silver_usd'), ('CMD_BRENT', 'brent_usd'), ('CMD_COPPER', 'copper_usd_t')):
        if iid not in px and pv.get(k, {}).get('value'):
            px[iid] = (float(pv[k]['value']), (pv[k].get('at') or '')[:10])
    return px


def stated_odds():
    """Chance of beating 7%/yr over 3 yrs and of a 10% fall within 12 months, by band, from the NSE panel,
    shrunk hard to the base rate (k = 100 pseudo-months) because band odds did not beat it out of sample (H1)."""
    P = lab.panel()
    out = {}
    for ev, col, fn in (('beat7_3y', 'cum36', lambda x: x > 1.07 ** 3 - 1), ('fall10_12m', 'fwd12', lambda x: x < -0.10)):
        Dd = P.dropna(subset=['val', col]); y = fn(Dd[col]).astype(float); base = y.mean()
        out[ev] = {'base': R(base)}
        for b, g in Dd.assign(y=y).groupby('band'):
            out[ev][b] = R((g.y.sum() + 100 * base) / (len(g) + 100))
    return out


def ledger(sig, para):
    L = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {'about': (
        'Append-only. On the first run of each month every headline reading is frozen with its score, band, price and stated odds. '
        'Entries are graded when 12 and 36 months have passed. Never edit past entries.'), 'cohorts': []}
    px = price_now(sig, para)
    month = TODAY.strftime('%Y-%m')
    odds = None
    # freeze once a month, from the 5th, so the monthly model run (3rd) is in the frozen scores
    if TODAY.day >= 5 and not any(c['month'] == month for c in L['cohorts']):
        odds = stated_odds()
        entries = []
        for i in sig['items']:
            if i.get('score') is None or i.get('model') not in LEDGER_MODELS or i.get('wide'):
                continue
            p = px.get(i['id'])
            e = dict(id=i['id'], name=i['name'], model=i['model'], score=i['score'], band=i['band'],
                     price=p[0] if p else None, price_date=p[1] if p else None)
            if i['id'] in KEY2ID.values() or i['model'] in ('sectors', 'factors'):
                e['p_beat7_3y'] = odds['beat7_3y'].get(i['band'], odds['beat7_3y']['base'])
                e['p_fall10_12m'] = odds['fall10_12m'].get(i['band'], odds['fall10_12m']['base'])
            entries.append(e)
        L['cohorts'].append(dict(month=month, frozen=TODAY.isoformat(), signals_built=sig.get('built_at'), entries=entries))
    # grade entries whose horizon has passed (first run after the date, with that day's price)
    for c in L['cohorts']:
        frozen = datetime.date.fromisoformat(c['frozen'])
        for h, lab_ in ((12, 'ret12'), (36, 'ret36')):
            due = frozen.replace(year=frozen.year + h // 12)
            if TODAY < due:
                continue
            for e in c['entries']:
                if lab_ in e or not e.get('price') or e['id'] not in px:
                    continue
                e[lab_] = R(px[e['id']][0] / e['price'] - 1, 4); e[lab_ + '_date'] = px[e['id']][1]
    json.dump(L, open(LEDGER, 'w'), indent=1)
    # summary for the page
    summ = []
    for c in L['cohorts']:
        g12 = [e for e in c['entries'] if 'ret12' in e]
        row = dict(month=c['month'], n=len(c['entries']), priced=sum(1 for e in c['entries'] if e.get('price')), graded12=len(g12),
                   due12=(datetime.date.fromisoformat(c['frozen']).replace(year=datetime.date.fromisoformat(c['frozen']).year + 1)).isoformat(),
                   due36=(datetime.date.fromisoformat(c['frozen']).replace(year=datetime.date.fromisoformat(c['frozen']).year + 3)).isoformat())
        if len(g12) >= 8:
            s = pd.Series([e['score'] for e in g12]); r = pd.Series([e['ret12'] for e in g12])
            row['rank_corr12'] = R(s.rank().corr(r.rank()))        # negative = cheaper readings did better (what the board claims)
            cheap, rich = r[s <= s.median()], r[s > s.median()]
            row['cheap_minus_rich12'] = R(cheap.median() - rich.median())
            pr = [(e['p_fall10_12m'], float(e['ret12'] < -0.10)) for e in g12 if 'p_fall10_12m' in e]
            if pr:
                row['brier_fall10'] = R(np.mean([(a - b) ** 2 for a, b in pr]), 4)
        summ.append(row)
    latest = L['cohorts'][-1] if L['cohorts'] else None
    return dict(cohorts=summ, latest=latest and dict(month=latest['month'], frozen=latest['frozen'], entries=latest['entries']),
                odds=odds or stated_odds())


# ------------------------------------------------------------------ evidence from the research runs (static)
def evidence():
    h1 = res('h1_calibration.json') or {}
    h1b = res('h1b_ranking.json') or {}
    h4 = res('h4_fans.json') or {}
    h4b = res('h4b_fixes.json') or {}
    h7 = res('h7_traps.json') or {}
    h8 = res('h8_tax.json') or {}
    h2 = res('h2_twins.json') or {}
    return dict(
        calibration={ev: dict(base=v.get('base_rate'), skill=v.get('band_p', {}).get('skill_vs_clim'), by_band=v.get('by_band'),
                              first_half=v.get('first_half', {}).get('band_p'), second_half=v.get('second_half', {}).get('band_p'))
                     for ev, v in h1.items()},
        ranking=h1b,
        bands=(h4.get('full_sample_by_band') or {}),
        coverage={k: h4.get(k) for k in ('uncond', 'band', 'boot')} | {'blend': {'cover80': h4b.get('blend_cover80'), 'cover50': h4b.get('blend_cover50')}},
        traps=dict(flags={k: dict(n=v['with']['n'], rel36_with=v['with']['rel36'], rel36_without=v['without']['rel36'], loss_with=v['with']['loss36'],
                                  mdd_with=v['with']['mdd36'], loss_without=v['without']['loss36']) for k, v in (h7.get('flags') or {}).items()},
                   cheap_all=h7.get('cheap_all')),
        tax=h8.get('median'), tax_per_index=h8.get('per_index'),
        twins_skill={k: dict(ic=v['ic_twin'], mse_skill=v['mse_skill_twin'], err_narrow=v['err_narrow'], err_wide=v['err_wide'])
                     for k, v in h2.items() if k.split('|')[2] == 'pooled' and k.split('|')[1] in ('full', 'price_only')})


# ------------------------------------------------------------------ sector playbook (knowledge/contra-value-entry-exit-2026-12.md)
def playbook(sig, para):
    """Live status for the hand-kept enter/exit levels in knowledge/sector-playbook.json."""
    pb = json.load(open(os.path.join(ROOT, 'knowledge', 'sector-playbook.json')))
    px = price_now(sig, para)
    items = {i['id']: i for i in sig['items']}
    pit = para.get('items') or {}
    asof = datetime.date.fromisoformat(pb['asof'])
    age = (TODAY - asof).days

    def trend(iid):
        g = (pit.get(iid) or {}).get('gap')
        return None if g is None else float(g)

    rows = []
    for r in pb['rows']:
        iid = r['id']
        p, pat = px.get(iid, (None, None))
        it = items.get(iid) or {}
        o = dict(r, name=it.get('name', iid), score=it.get('score'), price=R(p, 2) if p else None, price_at=pat, trend_gap=trend(iid))
        o['since_ref'] = R(p / r['ref'] - 1, 4) if p and r.get('ref') else None
        st = []   # (kind, text) kind: due / next / wait / info
        if p:
            if r['side'] in ('enter', 'watch'):
                trims = r.get('trim') or []
                hit = [t for t in trims if p >= t]
                nxt = next((t for t in trims if p < t), None)
                adds = r.get('add') or []
                got = [a for a in adds if p <= a]
                nadd = next((a for a in adds if p > a), None)
                if hit:
                    st.append(('due', f'Trim {len(hit)}/3 due: above {hit[-1]:,}'))
                if got:
                    st.append(('due', f'Buy {len(got)}/3: at or below {got[-1]:,}'))
                elif r['side'] == 'enter' and not adds and not hit and r.get('pctl') is not None and r['pctl'] <= 30:
                    st.append(('due', 'In the entry zone'))
                if r.get('confirm') == 'enter':
                    g = o['trend_gap']
                    if g is not None:
                        st.append(('info' if g > 0 else 'wait', f'Trend confirmed: {g * 100:+.1f}% vs 150-day EMA' if g > 0 else f'Below trend ({g * 100:+.1f}% vs 150-day EMA): wait to add'))
                if nadd and not got:
                    st.append(('next', f'Next buy {nadd:,} ({nadd / p - 1:+.1%})'))
                if nxt:
                    st.append(('next', f'Next trim {nxt:,} ({nxt / p - 1:+.1%})'))
            else:
                sells = r.get('sell') or []
                hit = [t for t in sells if p >= t]
                nxt = next((t for t in sells if p < t), None)
                if sells:
                    st.append(('due', f'Sell {len(hit)}/3 now' if hit else 'Below the first sell level'))
                    if nxt:
                        st.append(('next', f'Next sell {nxt:,} ({nxt / p - 1:+.1%})'))
                bb = r.get('buyback') or []
                if bb:
                    st.append(('next', f'Buy back ⅓ at {bb[0]:,} ({bb[0] / p - 1:+.1%})'))
                if r.get('confirm') == 'exit' and o['trend_gap'] is not None and o['trend_gap'] < 0:
                    st.append(('due', f'Below its 150-day EMA ({o["trend_gap"] * 100:+.1f}%): early-exit warning for the rest'))
        sc = it.get('score')
        if sc is not None and r['side'] in ('enter', 'watch') and sc > 65:
            st.append(('due', f'Board score {sc:.0f} is past 65: a trim signal'))
        o['status'] = st
        rows.append(o)

    stocks = []
    for s in pb.get('stocks', []):
        it = items.get(s['id'])
        if not it:
            continue
        g = trend(s['id'])
        stocks.append(dict(s, name=it['name'], score=it.get('score'), band=it.get('band'), trend_gap=g,
                           ok=(not s.get('confirm')) or (g is not None and g > 0)))
    due = sum(1 for o in rows for k, _ in o['status'] if k == 'due')
    return {'asof': pb['asof'], 'age_days': age, 'stale': age > pb.get('recompute_after_days', 35), 'note': pb['note'],
            'rows': rows, 'stocks': stocks, 'evidence': pb['evidence'], 'rules': pb['rules'], 'actions_due': due}


def main():
    sig = signals()
    para = json.load(open(os.path.join(D, 'parabolic.json'))) if os.path.exists(os.path.join(D, 'parabolic.json')) else {}
    items_by_id = {i['id']: i for i in sig['items']}
    out = {'built_at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), 'errors': {}}
    P = lab.panel()
    parts = [('indices', lambda: nse_parts(P)), ('ranges', other_ranges), ('ladder', ladder), ('pairs', lambda: contradictions(P)),
             ('timeline', lambda: timeline(P)), ('claims', claims), ('consensus', lambda: consensus(items_by_id)),
             ('ledger', lambda: ledger(sig, para)), ('evidence', evidence), ('playbook', lambda: playbook(sig, para))]
    for name, fn in parts:
        try:
            out[name] = fn()
        except Exception as e:  # keep the rest
            out['errors'][name] = f'{type(e).__name__}: {e}'
            traceback.print_exc()
    out['panel_asof'] = str(P[P.val.notna()].month.max())
    json.dump(out, open(OUT, 'w'), separators=(',', ':'), default=lambda x: None if (isinstance(x, float) and math.isnan(x)) else (x.item() if hasattr(x, 'item') else str(x)))
    print('lab.json written', {k: ('ok' if k not in out['errors'] else 'FAILED') for k, _ in parts}, f'{os.path.getsize(OUT) // 1024} KB')


if __name__ == '__main__':
    main()
