#!/usr/bin/env python3
"""Price audit: every Yahoo, World Bank and hand-rebuilt price history checked month by month against a second,
independent source.

Why: on 1 Jan 2027 the altcoin month-end closes turned out to be up to six days late in 75-80% of months (Yahoo had
sent weekly bars for a monthly request). Nothing compared whole histories with another source, so it went unseen
for weeks. This does, for every price series the engines read.

Pairs (primary -> second source, how compared, tolerance):
  crypto-prices-monthly.csv  Yahoo daily month-ends -> Binance monthly candle close (USDT), month-end vs month-end
  commodity-prices-monthly.csv  World Bank monthly averages -> IMF primary commodity prices (DBnomics mirror),
                             average vs average; the latest month (a Yahoo close) is left out
  *-inputs-monthly.csv       hand-rebuilt month-end prices (gold, silver, Brent, copper, DXY, USD/INR, Bitcoin) ->
                             Yahoo daily month-end closes; Nifty 50 -> NSE Indices month-end history in the repo.
                             Rows marked "month in progress" are left out (a mid-month close).
  same column, several files the value in each input file against the others, month by month (should be equal)

A second source has its own quirks (futures vs spot, USDT vs USD, the time of the close), so each pair has a
tolerance. Verdict per series: OK if no more than 5% of months are outside it, WARN up to 20%, FAIL beyond.
Yahoo is always asked for daily bars over an explicit period and refused unless it says "1d".

Writes research/price-audit/README.md and results.json. Never stops the build (display and review only).

    python3 -I scripts/audit_prices.py
"""
import csv, datetime, json, os, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, 'models')
OUT = os.path.join(ROOT, 'research', 'price-audit')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'}
LB_T = 2204.62   # lb per metric tonne


def get_json(url, tries=3):
    last = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except Exception as e:
            last = e
            time.sleep(2 * (k + 1))
    raise last


def num(v):
    try:
        x = float(v)
        return x if x == x else None
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------------------ second sources
def yahoo_month_ends(symbol, scale=1.0):
    end = int(time.time()) + 86400
    j = get_json('https://query1.finance.yahoo.com/v8/finance/chart/' + urllib.parse.quote(symbol, safe='')
                 + f'?period1=946684800&period2={end}&interval=1d')['chart']['result'][0]
    g = j['meta'].get('dataGranularity')
    if g != '1d':
        raise ValueError(f'{symbol}: asked for daily bars, got {g}')
    out = {}
    for t, c in zip(j['timestamp'], j['indicators']['quote'][0]['close']):
        if c:
            out[datetime.datetime.utcfromtimestamp(t).strftime('%Y-%m')] = float(c) * scale
    return out


def binance_month_ends(pair):
    out = {}
    for host in ('https://api.binance.com', 'https://data-api.binance.vision'):
        try:
            for k in get_json(f'{host}/api/v3/klines?symbol={pair}&interval=1M&limit=1000'):
                out[datetime.datetime.utcfromtimestamp(k[0] / 1000).strftime('%Y-%m')] = float(k[4])
            return out
        except Exception:
            continue
    raise RuntimeError(f'Binance {pair} unreachable')


def imf_monthly(code):
    d = get_json(f'https://api.db.nomics.world/v22/series/IMF/PCPS/M.W00.{code}.USD?observations=1&format=json')
    s = d['series']['docs'][0]
    return {p: float(v) for p, v in zip(s['period'], s['value']) if v not in (None, 'NA')}


def nse_nifty_month_ends():
    out = {}
    for r in csv.DictReader(open(os.path.join(M, 'nse-history', 'nifty50_monthly.csv'))):
        if r.get('close'):
            out[r['period']] = float(r['close'])
    return out


# ------------------------------------------------------------------ primaries
def read_csv(name):
    return list(csv.DictReader(open(os.path.join(M, name))))


def column(rows, col, skip_in_progress=False):
    out = {}
    for r in rows:
        if skip_in_progress and 'in progress' in (r.get('source') or ''):
            continue
        v = num(r.get(col))
        if v is not None:
            out[r['month']] = v
    return out


def compare(a, b, tol, months=None):
    """Months in both; share outside tolerance; the worst gaps."""
    ks = sorted(set(a) & set(b) & (set(months) if months else set(a)))
    gaps = [(k, a[k], b[k], a[k] / b[k] - 1) for k in ks if b[k]]
    out = [g for g in gaps if abs(g[3]) > tol]
    share = len(out) / len(gaps) if gaps else None
    verdict = 'NO OVERLAP' if not gaps else 'OK' if share <= 0.05 else 'WARN' if share <= 0.20 else 'FAIL'
    worst = sorted(out, key=lambda g: -abs(g[3]))[:5]
    med = sorted(abs(g[3]) for g in gaps)[len(gaps) // 2] if gaps else None
    return {'months': len(gaps), 'from': ks[0] if ks else None, 'to': ks[-1] if ks else None, 'tolerance': tol,
            'outside': len(out), 'share_outside': None if share is None else round(share, 3),
            'median_gap': None if med is None else round(med, 4), 'verdict': verdict,
            'worst': [{'month': k, 'primary': round(x, 6), 'second': round(y, 6), 'gap': round(g, 4)} for k, x, y, g in worst]}


def pairs():
    """(series label, file, column, primary label, second label, loader of primary, loader of second, tol, note)."""
    P = []
    cr = read_csv('crypto-prices-monthly.csv')
    last_cr = max(r['month'] for r in cr)
    for col, pair in (('btc_usd', 'BTCUSDT'), ('eth_usd', 'ETHUSDT'), ('xrp_usd', 'XRPUSDT'), ('bnb_usd', 'BNBUSDT'), ('sol_usd', 'SOLUSDT')):
        P.append((col.split('_')[0].upper() + ' month-end', 'crypto-prices-monthly.csv', col, 'Yahoo daily',
                  f'Binance {pair}', lambda c=col: {k: v for k, v in column(cr, c).items() if k < last_cr},
                  lambda p=pair: binance_month_ends(p), 0.015, 'USDT vs USD; the month in progress is left out'))
    cm = read_csv('commodity-prices-monthly.csv')
    last_cm = max(r['month'] for r in cm)
    # Definitions differ in two places, found on the first run (1 Jan 2027):
    #  iron ore  before 2009 the IMF series is the annual benchmark contract price (one value a year: 36.63 all of
    #            2007) while the World Bank's is the China import spot price (near $190 late 2007); from 2009 both
    #            are spot. Compared from 2009.
    #  natgas    both Henry Hub, equal within 0.3% in 2000-2013; they part when spot and front-month futures do
    #            (Feb 2021, the Texas freeze: +74%), consistent with IMF averaging futures and the World Bank spot.
    #            Tolerance 10%.
    for col, code, tol, since, note in (
            ('aluminium_usd_t', 'PALUM', 0.03, None, ''), ('zinc_usd_t', 'PZINC', 0.03, None, ''),
            ('ironore_usd_t', 'PIORECR', 0.03, '2009-01', 'from 2009: before it the IMF series is the annual contract price, the World Bank\'s China spot. Since 2009 the gaps are 3-10%, bunched in late 2021 and 2024-25 with no level shift: reviewed 1 Jan 2027 as two slightly different assessments, not a data error'),
            ('natgas_usd_mmbtu', 'PNGASUS', 0.10, None, 'both Henry Hub; they part when spot and futures do (Feb 2021 +74%), hence 10%; reviewed 1 Jan 2027, not a data error')):
        P.append((col.split('_')[0].capitalize() + ' monthly average', 'commodity-prices-monthly.csv', col, 'World Bank',
                  f'IMF {code}', lambda c=col, f=since: {k: v for k, v in column(cm, c).items() if k < last_cm and (not f or k >= f)},
                  lambda c=code: imf_monthly(c), tol, 'both monthly averages; the latest (Yahoo) month is left out' + ('; ' + note if note else '')))
    yahoo = {'gold_usd': ('GC=F', 1, 0.02), 'silver_usd': ('SI=F', 1, 0.03), 'brent_usd': ('BZ=F', 1, 0.03),
             'copper_usd_t': ('HG=F', LB_T, 0.03), 'dxy': ('DX-Y.NYB', 1, 0.01), 'usdinr': ('INR=X', 1, 0.01),
             'btc_usd': ('BTC-USD', 1, 0.02)}
    files = ('gold-inputs-monthly.csv', 'nifty-inputs-monthly.csv', 'btc-inputs-monthly.csv', 'commodities-inputs-monthly.csv')
    rows = {f: read_csv(f) for f in files}
    for f in files:
        for col, (sym, sc, tol) in yahoo.items():
            if col in rows[f][0]:
                P.append((f'{col} ({f.split("-inputs")[0]})', f, col, 'hand-rebuilt', f'Yahoo {sym} daily',
                          lambda f=f, c=col: column(rows[f], c, True), lambda s=sym, k=sc: yahoo_month_ends(s, k), tol,
                          'futures front month vs spot' if sym.endswith('=F') else ''))
    P.append(('nifty (nifty)', 'nifty-inputs-monthly.csv', 'nifty', 'hand-rebuilt', 'NSE Indices month-end (repo)',
              lambda: column(rows['nifty-inputs-monthly.csv'], 'nifty', True), nse_nifty_month_ends, 0.005, ''))
    return P, rows


def cross_file(rows):
    """The same column in several input files should hold the same value each month."""
    out = []
    cols = {}
    for f, rs in rows.items():
        for c in rs[0]:
            if c in ('month', 'source') or c.startswith('i') and c[1:].isdigit():
                continue
            cols.setdefault(c, []).append(f)
    for c, fs in sorted(cols.items()):
        if len(fs) < 2:
            continue
        base = column(rows[fs[0]], c)
        for f in fs[1:]:
            r = compare(column(rows[f], c), base, 0.001)
            r.update(series=f'{c}: {f.split("-inputs")[0]} vs {fs[0].split("-inputs")[0]}', column=c, file=f)
            out.append(r)
    return out


def run():
    P, rows = pairs()
    cache, res = {}, []
    for label, f, col, pl, sl, prim, sec, tol, note in P:
        r = {'series': label, 'file': f, 'column': col, 'primary': pl, 'second': sl, 'note': note}
        try:
            if sl not in cache:
                cache[sl] = sec()
            r.update(compare(prim(), cache[sl], tol))
        except Exception as e:
            r.update(verdict='SECOND SOURCE FAILED', error=f'{type(e).__name__}: {e}'[:160])
        res.append(r)
    return res, cross_file(rows)


def pct(x):
    return '—' if x is None else f'{x * 100:.1f}%'


def report(res, xf):
    bad = [r for r in res + xf if r['verdict'] in ('WARN', 'FAIL')]
    L = ['# Price audit', '',
         f'Every Yahoo, World Bank and hand-rebuilt price history the engines read, checked month by month against a '
         f'second, independent source. Written by `scripts/audit_prices.py`; updated {datetime.date.today().isoformat()}. '
         'Started after the altcoin month-ends turned out to be up to six days late (Yahoo had sent weekly bars).', '',
         f'**{sum(r["verdict"] == "OK" for r in res)} of {len(res)} series agree** with their second source; '
         f'{sum(r["verdict"] == "WARN" for r in res)} WARN, {sum(r["verdict"] == "FAIL" for r in res)} FAIL, '
         f'{sum(r["verdict"] not in ("OK", "WARN", "FAIL") for r in res)} could not be checked. '
         f'Across input files, {sum(r["verdict"] == "OK" for r in xf)} of {len(xf)} shared columns agree.', '',
         'Verdict: OK if no more than 5% of months are outside the tolerance, WARN up to 20%, FAIL beyond. The '
         'tolerance allows for the second source\'s own quirks (futures vs spot, USDT vs USD, time of the close).', '',
         '## Against a second source', '',
         '| Series | File | Primary | Second source | Months | Tolerance | Outside | Median gap | Verdict | Worst months (primary vs second) |',
         '|---|---|---|---|---:|---:|---:|---:|---|---|']
    for r in res:
        w = '; '.join(f"{x['month']} {x['primary']:g} vs {x['second']:g} ({x['gap'] * 100:+.1f}%)" for x in r.get('worst', [])[:3])
        L.append(f"| {r['series']} | `{r['file']}` | {r['primary']} | {r['second']} | {r.get('months', 0)}"
                 f"{' (' + r['from'] + ' to ' + r['to'] + ')' if r.get('from') else ''} | {pct(r.get('tolerance'))} | "
                 f"{r.get('outside', '—')} | {pct(r.get('median_gap'))} | **{r['verdict']}** | {w or r.get('error', '')} |")
    notes = [r for r in res if r.get('note')]
    if notes:
        L += ['', 'Notes: ' + ' '.join(f"**{r['series']}**: {r['note']}." for r in notes if r['note'])]
    L += ['', '## The same column across input files', '',
          '| Column | Months | Outside 0.1% | Verdict | Worst months |', '|---|---:|---:|---|---|']
    for r in xf:
        w = '; '.join(f"{x['month']} {x['primary']:g} vs {x['second']:g}" for x in r.get('worst', [])[:3])
        L.append(f"| {r['series']} | {r['months']} | {r['outside']} | **{r['verdict']}** | {w} |")
    L += ['', 'Not covered (no free second source reachable by script): LBMA gold and silver fixes and EIA Brent '
          '(both refuse scripts), Stooq (asks for JavaScript), FRED (times out here). The IMF mirror on DBnomics '
          'ends in mid-2025, so the World Bank series are checked up to then.']
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'README.md'), 'w').write('\n'.join(L) + '\n')
    json.dump({'updated': datetime.date.today().isoformat(), 'series': res, 'cross_file': xf},
              open(os.path.join(OUT, 'results.json'), 'w'), indent=1)
    return bad


def main():
    res, xf = run()
    bad = report(res, xf)
    for r in res:
        print(f"{r['verdict']:20} {r['series']:32} {r.get('months', 0):4} months, {r.get('outside', '-')} outside {pct(r.get('tolerance'))}"
              + (f"  {r.get('error')}" if r.get('error') else ''))
    for r in xf:
        if r['verdict'] != 'OK':
            print(f"{r['verdict']:20} {r['series']}  {r['outside']} of {r['months']} months differ")


if __name__ == '__main__':
    main()
