#!/usr/bin/env python3
"""Official feeds that replace or second-source hand research (board upgrade A3).

Writes models/official/ (none of these files is read by a scoring engine unless the flag in
models/official/official-feeds.json is switched on; see scripts/official_shadow.py):

  rbi-rates-daily.csv     RBI home page "current rates": repo, SDF, MSF, bank rate, 91-day T-bill
                          cut-off, CRR, SLR, USD/INR reference rate. One row per day it is read.
  nsdl-fpi-monthly.csv    NSDL monthly FPI net investment, equity and debt, Rs crore (calendar-year
                          report; older years via the page's own year selector). Current month partial.
  nse-valuation-monthly.csv  From the NSE Indices files already in models/nse-history (no new fetch):
                          Nifty 50 P/E, P/B, dividend yield; Midcap 150 and Smallcap 250 P/E; the
                          Midcap 150 / Nifty P/E ratio (Nifty model #16).
  breadth-weekly.csv      Share of the ~500 Nifty 500 stocks the board tracks that close above their
                          150-day EMA, one row per ISO week (its Friday) for 2 years, from data/parabolic.json (Nifty model #9 proxy:
                          the model's input is "% above 200-DMA").
  amfi equity flows are already official: models/amfi-thematic-monthly.csv (eq_net_cr).

Not automated (see knowledge/board-backlog.md, "Board upgrades"): SIP stoppage ratio (AMFI publishes it
only on its script-rendered site and in PDFs), DII flows (NSE's API refuses scripts; not worked around),
IPO counts (SEBI bulletin PDFs only).

Standard library only. Each feed fails on its own and keeps its previous file.
  python3 -I scripts/fetch_official.py              # daily (CI)
  python3 -I scripts/fetch_official.py --fpi-since 2016
"""
import argparse, csv, datetime, html, json, os, re, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'models', 'official')
NSE = os.path.join(ROOT, 'models', 'nse-history')
UA = {'User-Agent': 'Mozilla/5.0 (entry-exit-board official feeds)'}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode('utf-8', 'ignore')


def text(page):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', page)))


def write(path, fields, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in fields})


def read(path):
    return list(csv.DictReader(open(path))) if os.path.exists(path) else []


def today_ist():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)).date()


# ------------------------------------------------------------------ RBI
RBI_FIELDS = ['date', 'repo', 'sdf', 'msf', 'bank_rate', 'tbill91', 'crr', 'slr', 'usdinr_ref', 'as_on']
RBI_PAT = {'repo': r'Policy Repo Rate\s*:\s*([\d.]+)', 'sdf': r'Standing Deposit Facility Rate\s*:\s*([\d.]+)',
           'msf': r'Marginal Standing Facility Rate\s*:\s*([\d.]+)', 'bank_rate': r'Bank Rate\s*:\s*([\d.]+)',
           'tbill91': r'91 day T-bills?\s*:\s*([\d.]+)', 'crr': r'CRR\s*:\s*([\d.]+)', 'slr': r'SLR\s*:\s*([\d.]+)',
           'usdinr_ref': r'INR\s*/\s*1 USD\s*:\s*([\d.]+)'}


def parse_rbi(t):
    row = {}
    for k, p in RBI_PAT.items():
        m = re.search(p, t)
        row[k] = m.group(1) if m else ''
    m = re.search(r'as on ([A-Z][a-z]+ \d{1,2}, \d{4})', t)
    row['as_on'] = datetime.datetime.strptime(m.group(1), '%B %d, %Y').date().isoformat() if m else ''
    if not row['repo']:
        raise ValueError('repo rate not found on the RBI home page')
    return row


def rbi():
    path = os.path.join(OUT, 'rbi-rates-daily.csv')
    row = parse_rbi(text(get('https://www.rbi.org.in/')))
    row['date'] = today_ist().isoformat()
    rows = [r for r in read(path) if r['date'] != row['date']] + [row]
    write(path, RBI_FIELDS, sorted(rows, key=lambda r: r['date']))
    print(f"rbi: repo {row['repo']}, 91-d T-bill {row['tbill91']}, USD/INR ref {row['usdinr_ref']} ({row['as_on']})")


# ------------------------------------------------------------------ NSDL FPI
FPI_URL = 'https://www.fpi.nsdl.co.in/web/Reports/Yearwise.aspx?RptType=6'
FPI_FIELDS = ['month', 'equity_cr', 'debt_cr', 'total_cr', 'partial', 'fetched']


def parse_fpi(page, fetched):
    """Monthly rows of one calendar-year table, INR crore. The layout changed over time
    (Equity Debt Total; + Debt-VRR, Hybrid; + Debt-FAR, MF and AIF columns): equity is always the
    first column and the total the last; debt sums the direct Debt, Debt-VRR and Debt-FAR columns."""
    t = text(page)
    m = re.search(r'Calendar Year - (\d{4})', t)
    if not m:
        raise ValueError('no calendar-year table')
    year = int(m.group(1))
    head = t[t.find('INR Crores'):t.find('January', t.find('INR Crores'))]
    out = []
    for i, name in enumerate(MONTHS):
        mm = re.search(r'\b' + name + r'\s*(\*\*)?\s*((?:(?:-?[\d,]+|-)\s+)*(?:-?[\d,]+))', t[t.find('INR Crores'):])
        if not mm:
            continue
        v = [None if x == '-' else int(x.replace(',', '')) for x in mm.group(2).split()]
        n = len(v)
        debt_at = {3: [1], 5: [1, 2], 12: [1, 2, 3]}.get(n, [1, 2] if (n == 4 and 'Debt-VRR' in head) else [1] if n == 4 else [])
        debt = sum(v[j] or 0 for j in debt_at) if debt_at else ''
        out.append({'month': f'{year}-{i + 1:02d}', 'equity_cr': v[0], 'debt_cr': debt, 'total_cr': v[-1],
                    'partial': 'yes' if mm.group(1) else '', 'fetched': fetched})
    if not out:
        raise ValueError(f'no monthly rows for {year}')
    return year, out


def fpi_year(page, year):
    """The page's own year selector (an ordinary form post, as a browser sends it)."""
    form = {k: v for k, v in re.findall(r'<input type="hidden" name="([^"]+)" id="[^"]*" value="([^"]*)"', page)}
    form.update({'__EVENTTARGET': 'ddl', '__EVENTARGUMENT': '', 'ddl': str(year)})
    return get(FPI_URL, urllib.parse.urlencode(form).encode())


def fpi(since=None):
    path = os.path.join(OUT, 'nsdl-fpi-monthly.csv')
    have = {r['month']: r for r in read(path)}
    fetched = today_ist().isoformat()
    page = get(FPI_URL)
    year, rows = parse_fpi(page, fetched)
    for r in rows:
        have[r['month']] = r
    # older years: the --since backfill, and any earlier year still holding a partial month (December, read in January)
    stale = {int(m[:4]) for m, r in have.items() if r.get('partial') and int(m[:4]) < year}
    for y in sorted(set(range(since, year) if since else []) | stale):
        try:
            _, rs = parse_fpi(fpi_year(page, y), fetched)
            for r in rs:
                if y in stale or r['month'] not in have:
                    have[r['month']] = r
        except Exception as e:
            print(f'fpi {y}: {type(e).__name__}: {e}')
    write(path, FPI_FIELDS, [have[k] for k in sorted(have)])
    last = rows[-1]
    print(f"nsdl fpi: {len(have)} months; {last['month']} equity {last['equity_cr']} cr{' (partial)' if last['partial'] else ''}")


# ------------------------------------------------------------------ NSE valuation (from files already fetched)
def nse_valuation():
    path = os.path.join(OUT, 'nse-valuation-monthly.csv')
    n50 = {r['period']: r for r in read(os.path.join(NSE, 'nifty50_monthly.csv')) if r.get('pe')}
    board = {}
    for r in read(os.path.join(NSE, 'board_indices_monthly.csv')):
        if r['index'] in ('MIDCAP150', 'SMALLCAP250') and r.get('pe'):
            board.setdefault(r['period'], {})[r['index']] = r
    rows = []
    for p in sorted(n50):
        if p < '2005-01':
            continue
        r = n50[p]
        b = board.get(p, {})
        mid = b.get('MIDCAP150', {}).get('pe'); small = b.get('SMALLCAP250', {}).get('pe')
        rows.append({'month': p, 'date': r['date'], 'nifty_pe': r['pe'], 'nifty_pb': r['pb'], 'nifty_dy': r['div_yield'],
                     'mid150_pe': mid or '', 'small250_pe': small or '',
                     'mid_to_nifty_pe': round(float(mid) / float(r['pe']), 3) if mid else ''})
    write(path, ['month', 'date', 'nifty_pe', 'nifty_pb', 'nifty_dy', 'mid150_pe', 'small250_pe', 'mid_to_nifty_pe'], rows)
    print(f'nse valuation: {len(rows)} months to {rows[-1]["month"]}; Midcap 150/Nifty P/E {rows[-1]["mid_to_nifty_pe"]}')


# ------------------------------------------------------------------ breadth proxy (from data/parabolic.json)
def week_label(d):
    """The Friday of the ISO week a date falls in: one label per week, whatever day was sampled."""
    x = datetime.date.fromisoformat(d)
    return (x + datetime.timedelta(days=4 - x.weekday())).isoformat()


def breadth():
    """Weekly share of tracked Nifty 500 stocks above their 150-day EMA. One row per ISO week, labelled by its
    Friday; the week in progress is updated in place. Each run recomputes the two years it has from today's
    cross-section (weeks with at least 80% of the widest week's stocks); older weeks are kept as they were.
    Until 1 Jan 2027 the samples were counted back from each stock's last close, so dates drifted a day per run
    and a date could hold only part of the stocks; rows not on a week label are dropped."""
    path = os.path.join(OUT, 'breadth-weekly.csv')
    p = json.load(open(os.path.join(ROOT, 'data', 'parabolic.json')))
    weeks = {}
    for k, v in p['items'].items():
        if not k.startswith('STK_') or not isinstance(v, dict):
            continue
        g = v.get('gap_weekly_2y') or []
        if isinstance(g, str):
            continue
        for d, gap in g:
            if gap is not None:
                weeks.setdefault(week_label(d), {})[k] = gap   # a stock a day behind still counts in its week
    widest = max((len(g) for g in weeks.values()), default=0)
    fresh = {wk: {'week': wk, 'stocks': len(g), 'pct_above_ema150': round(100 * sum(x > 0 for x in g.values()) / len(g), 1)}
             for wk, g in weeks.items() if len(g) >= max(200, 0.8 * widest)}
    have = {r['week']: r for r in read(path) if week_label(r['week']) == r['week']}
    have.update(fresh)
    rows = [have[k] for k in sorted(have)]
    write(path, ['week', 'stocks', 'pct_above_ema150'], rows)
    print(f"breadth: {len(rows)} weeks; latest {rows[-1]['week']} {rows[-1]['pct_above_ema150']}% of {rows[-1]['stocks']} above the 150-day EMA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fpi-since', type=int)
    a = ap.parse_args()
    for name, fn in (('rbi', rbi), ('fpi', lambda: fpi(a.fpi_since)), ('nse valuation', nse_valuation), ('breadth', breadth)):
        try:
            fn()
        except Exception as e:
            print(f'WARN {name}: {type(e).__name__}: {e} (previous file kept)')


if __name__ == '__main__':
    main()
