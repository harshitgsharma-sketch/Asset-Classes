"""Score all Nifty 50 stocks on value and quality. Usage: python3 -I score_all.py ind.csv parsed.json raw_pe_dir out.csv"""
import csv, html, json, os, sys
ind_p, parsed_p, pe_dir, out_p = sys.argv[1:5]
R = list(csv.DictReader(open(ind_p)))
P = json.load(open(parsed_p))
GSEC = 7.21
def n(v):
    try:
        x = float(str(v).replace(',', ''))
        return x
    except Exception:
        return None

def band(t, k, metric):
    p = os.path.join(pe_dir, f"{t}_{k}.json")
    if not os.path.exists(p): return None, None, None
    try: js = json.load(open(p))
    except Exception: return None, None, None
    for ds in js.get("datasets", []):
        if ds.get("metric") == metric:
            ser = [(a, b) for a, b in ds["values"] if b not in (None, 0)]
            if len(ser) < 50: return None, None, None   # need about a year of weekly points
            vals = [b for _, b in ser]; cur = vals[-1]
            if cur <= 0: return None, None, None
            pos = [v for v in vals if v > 0]
            yrs = round((int(ser[-1][0][:4]) * 12 + int(ser[-1][0][5:7]) - int(ser[0][0][:4]) * 12 - int(ser[0][0][5:7])) / 12, 1)
            return round(sum(1 for v in pos if v <= cur) / len(pos) * 100), cur, yrs
    return None, None, None

def pctrank(rows, key, higher_better, pool=None):
    pool = pool or rows
    vals = sorted(r[key] for r in pool if r.get(key) is not None)
    out = {}
    for r in rows:
        v = r.get(key)
        if v is None or not vals: continue
        below = sum(1 for x in vals if x < v); eq = sum(1 for x in vals if x == v)
        p = (below + (eq - 1) / 2) / max(1, len(vals) - 1) * 100
        out[r['ticker']] = round(p if higher_better else 100 - p)
    return out

FLAGS = {
 'COALINDIA': 'Government-owned; coal earnings are cyclical', 'ONGC': 'Government-owned; oil earnings swing with crude prices',
 'HINDALCO': 'Metals: a low PE can mean peak earnings', 'JSWSTEEL': 'Steel: a low PE can mean peak earnings', 'TATASTEEL': 'Steel: a low PE can mean peak earnings',
 'NTPC': 'Government-owned regulated utility; heavy capex', 'POWERGRID': 'Government-owned regulated utility', 'BEL': 'Government-owned defence supplier',
 'SBIN': 'Government-owned; returns depend on the credit cycle', 'SHRIRAMFIN': 'Vehicle lender; credit-cycle sensitive',
 'BSE': 'Exchange earnings swing with trading volumes', 'TMPV': 'Demerged in 2025: history is pre-demerger Tata Motors', 'INDIGO': 'Recent losses; leases inflate debt',
 'JIOFIN': 'Listed 2023', 'MAXHEALTH': 'Shorter valuation history (about 6 years)', 'SBILIFE': 'Not scored: no price or valuation data in the source; PE is a poor gauge for insurers',
 'HDFCLIFE': 'Insurer: PE is a poor gauge (embedded value is better)', 'ETERNAL': 'Profits too small for a meaningful PE', 'BHARTIARTL': 'Own-history PE is distorted by loss years (FY20-21)', 'NESTLEIND': 'Valuation series restarts in 2025', 'ADANIENT': 'High debt and heavy capex; returns still low',
 'BAJAJFINSV': 'Holding company (Bajaj Finance, insurers)', 'GRASIM': 'Holding company: consolidated figures mix many businesses',
}
def name_of(t):
    ti = html.unescape(((P.get(t) or {}).get("title") or t).split(" share price")[0])
    for suf in [' Ltd', ' Limited']:
        ti = ti.replace(suf, '')
    return ti.strip()

rows = []
for r in R:
    t = r['ticker']; typ = r['type']
    pe_pct, pe_now, pe_yrs = band(t, "PE", "Price to Earning")
    pb_pct, _, _ = band(t, "PB", "Price to book value")
    ev_pct, _, _ = band(t, "EV", "EV Multiple")
    pe = n(r['pe']) or pe_now
    ey = round(100 / pe, 2) if pe and pe > 0 else None
    ag = n(r['eps_cagr_10']); ag_src = '10y'
    if ag is None: ag = n(r['eps_cagr_5']); ag_src = '5y' if ag is not None else ''
    ig = n(r['implied_eps_g_10y'])
    if ig is not None and ig > 60: ig = 60.0
    hilo = (P.get(t, {}) or {}).get('hilo') or ''
    price = n(r['price'])
    hi = n(hilo.split('/')[0]) if '/' in hilo else None
    cfo = n(r['cfo_to_pat_10y'])
    mcap = n(r['mcap_cr']); prom = n(r['prom_now']) or 0
    row = dict(ticker=t, name=name_of(t), type=typ, industry=r['industry'], mcap_cr=mcap,
        ff_mcap_cr=round(mcap * (1 - prom / 100)) if mcap else None,
        pe=pe, pb=n(r['pb']), earnings_yield=ey, ey_vs_gsec=round(ey - GSEC, 1) if ey is not None else None,
        pe_pctile=pe_pct, pb_pctile=pb_pct, ev_pctile=ev_pct, own_val_pctile=(pb_pct if typ != 'nonfin' else pe_pct) if (pb_pct if typ != 'nonfin' else pe_pct) is not None else (pe_pct if pe_pct is not None else pb_pct),
        band_years=pe_yrs, implied_g=ig, achieved_g=ag, achieved_src=ag_src,
        gap_pp=round(ig - ag, 1) if ig is not None and ag is not None else None,
        roe_now=n(r['roe_now']), roe_10y_avg=n(r['roe_r_10']), roce_10y_med=n(r['roce_10y_med']),
        roa=n(r['roa_last']), cfo_to_pat_10y=cfo, cfo_capped=min(cfo, 1.2) if cfo is not None else None,
        debt_equity=n(r['debt_equity']) if typ == 'nonfin' else None, eps_down_years_10=n(r['eps_down_years_10']),
        div_yield=n(r['div_yield']), px_1y=n(r['px_1']), px_3y_cagr=n(r['px_3']),
        off_52w_high=round((price / hi - 1) * 100, 1) if price and hi else None,
        fii_chg_3y=n(r['fii_chg_3y']), dii_chg_3y=n(r['dii_chg_3y']), prom_chg_3y=n(r['prom_chg_3y']), flag=FLAGS.get(t, ''))
    rows.append(row)

nonfin = [r for r in rows if r['type'] == 'nonfin']
fin = [r for r in rows if r['type'] != 'nonfin']
V = {
  'v_own': pctrank(rows, 'own_val_pctile', False),
  'v_gap': pctrank(rows, 'gap_pp', False),
  'v_ey': pctrank(rows, 'earnings_yield', True),
  'v_ev': pctrank(nonfin, 'ev_pctile', False),
}
Qm = {
  'q_roe10': pctrank(rows, 'roe_10y_avg', True),
  'q_stab': pctrank(rows, 'eps_down_years_10', False),
  'q_roce': pctrank(nonfin, 'roce_10y_med', True),
  'q_cash': pctrank(nonfin, 'cfo_capped', True),
  'q_debt': pctrank(nonfin, 'debt_equity', False),
  'q_roa': pctrank(fin, 'roa', True),
}
for r in rows:
    t = r['ticker']
    for k, d in {**V, **Qm}.items(): r[k] = d.get(t)
    vs = [r[k] for k in V if r[k] is not None]; qs = [r[k] for k in Qm if r[k] is not None]
    r['n_value_measures'] = len(vs); r['n_quality_measures'] = len(qs)
    excluded = t in ('TMPV',)  # history belongs to the pre-demerger company
    r['value_score'] = round(sum(vs) / len(vs), 1) if len(vs) >= 2 and not excluded else None
    r['quality_score'] = round(sum(qs) / len(qs), 1) if len(qs) >= 2 and not excluded else None
    if r['band_years'] is not None and r['band_years'] < 5:
        r['flag'] = (r['flag'] + '; ' if r['flag'] else '') + f"only {r['band_years']} years of valuation history"
    if r['value_score'] is None or r['quality_score'] is None: r['quadrant'] = 'Not scored'
    else:
        hv, hq = r['value_score'] >= 50, r['quality_score'] >= 50
        r['quadrant'] = {(True, True): 'Quality at a good price', (False, True): 'Quality, priced richly',
                         (True, False): 'Cheap for a reason?', (False, False): 'Expensive, weaker quality'}[(hv, hq)]
    r['combined'] = round((r['value_score'] + r['quality_score']) / 2, 1) if r['quadrant'] != 'Not scored' else None
rows.sort(key=lambda r: -(r['combined'] or -1))
w = csv.DictWriter(open(out_p, 'w', newline=''), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    print(f"{r['ticker']:11}{r['type']:8} V{r['value_score']!s:>6} Q{r['quality_score']!s:>6} C{r['combined']!s:>6}  {r['quadrant']:26} own{r['own_val_pctile']!s:>5} gap{r['gap_pp']!s:>6} ey{r['earnings_yield']!s:>6} yrs{r['band_years']}")
