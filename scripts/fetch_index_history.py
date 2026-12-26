#!/usr/bin/env python3
"""Nifty 50 and Sensex since inception, as month-end and week-end rows (official sources).

Nifty 50, niftyindices.com Historical Data (NSE Indices), fetched by year:
  price close from 3 Jul 1990, total return index from 30 Jun 1999, P/E P/B div yield from 1 Jan 1999
  -> models/nse-history/nifty50_monthly.csv, nifty50_weekly.csv
     period, date, close, tri, pe, pb, div_yield
Sensex, BSE (no total-return series in BSE's archive):
  daily close from 3 Apr 1979, P/E P/B div yield where BSE has them (zeros are left blank)
  -> models/bse-history/sensex_monthly.csv, sensex_weekly.csv
     period, date, close, pe, pb, div_yield
  BSE's history API refuses scripts, so the history before the last two years was saved once
  from BSE's own archive page (--sensex-seed). New periods come from BSE's daily snapshot file
  downloads/allindices/allindices_DDMMYYYY.csv, which scripts may fetch.

period = YYYY-MM (monthly) or the week's Friday (weekly); date = the actual last trading day.
Only finished periods are written. File names avoid the tri_ / pe_ prefixes the backtests glob.

  python3 -I scripts/fetch_index_history.py                # catch up (CI: daily)
  python3 -I scripts/fetch_index_history.py --nifty-since 1990
  python3 -I scripts/fetch_index_history.py --sensex-seed path/to/sensex_days.csv
Standard library only. A failed source keeps its previous files.
"""
import argparse, csv, datetime, io, json, os, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NSE_DIR = os.path.join(ROOT, 'models', 'nse-history')
BSE_DIR = os.path.join(ROOT, 'models', 'bse-history')
UA = 'Mozilla/5.0 (entry-exit-board index history)'
DAY = datetime.timedelta(days=1)
PAUSE = 0.6
NIFTY_COLS = ['period', 'date', 'close', 'tri', 'pe', 'pb', 'div_yield']
SENSEX_COLS = ['period', 'date', 'close', 'pe', 'pb', 'div_yield']


def today_ist():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)).date()


def num(s, zero_blank=False):
    s = str(s if s is not None else '').replace(',', '').strip()
    try:
        v = float(s)
    except ValueError:
        return ''
    return '' if zero_blank and v == 0 else repr(v)


# ---------- period ends ----------

def month_key(d):
    return f'{d.year}-{d.month:02d}'


def week_key(d):
    return (d + datetime.timedelta(days=4 - d.weekday())).isoformat()  # that week's Friday


def finished(kind, key, today):
    if kind == 'monthly':
        y, m = map(int, key.split('-'))
        return datetime.date(y + m // 12, m % 12 + 1, 1) <= today
    return datetime.date.fromisoformat(key) < today


def period_ends(days, kind, today):
    """days: {date: row}. Returns {period: (date, row)} for finished periods, last day wins."""
    key = month_key if kind == 'monthly' else week_key
    out = {}
    for d in sorted(days):
        k = key(d)
        if finished(kind, k, today):
            out[k] = (d, days[d])
    return out


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path, newline='') as f:
        return {r['period']: r for r in csv.DictReader(f)}


def save(path, cols, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.tmp', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n')
        w.writeheader()
        w.writerows(rows[k] for k in sorted(rows))
    os.replace(path + '.tmp', path)


def merge(path, cols, ends):
    rows = load(path)
    before = len(rows)
    for k, (d, r) in ends.items():
        rows[k] = {'period': k, 'date': d.isoformat(), **{c: r.get(c, '') for c in cols[2:]}}
    save(path, cols, rows)
    return len(rows) - before, len(rows)


# ---------- Nifty 50: niftyindices.com ----------

NI = 'https://www.niftyindices.com/BackPage/'
NI_EP = {  # endpoint -> (date field, {our column: their field})
    'getHistoricaldatatabletoString': ('HistoricalDate', {'close': 'CLOSE'}),
    'getTotalReturnIndexString': ('Date', {'tri': 'TotalReturnsIndex'}),
    'getpepbHistoricaldataDBtoString': ('DATE', {'pe': 'pe', 'pb': 'pb', 'div_yield': 'divYield'}),
}


def ni_post(endpoint, start, end):
    cinfo = "{'name':'NIFTY 50','startDate':'%s','endDate':'%s','indexName':'NIFTY 50'}" % (
        f'{start:%d-%b-%Y}', f'{end:%d-%b-%Y}')
    req = urllib.request.Request(NI + endpoint, data=json.dumps({'cinfo': cinfo}).encode(), headers={
        'User-Agent': UA, 'Content-Type': 'application/json; charset=utf-8',
        'Referer': 'https://www.niftyindices.com/reports/historical-data'})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    time.sleep(PAUSE)
    if isinstance(body, dict) and 'd' in body:  # older ASP.NET wrapping
        body = json.loads(body['d'])
    if not isinstance(body, list):
        raise RuntimeError(f'{endpoint}: unexpected reply {str(body)[:120]}')
    return body


def nifty(since_year, today):
    days = {}
    for year in range(since_year, today.year + 1):
        start, end = datetime.date(year, 1, 1), min(datetime.date(year, 12, 31), today)
        for ep, (dfield, fields) in NI_EP.items():
            for rec in ni_post(ep, start, end):
                d = datetime.datetime.strptime(rec[dfield].strip(), '%d %b %Y').date()
                row = days.setdefault(d, {})
                for col, f in fields.items():
                    row[col] = num(rec.get(f))
        print(f'  nifty {year}: {sum(1 for d in days if d.year == year)} days', file=sys.stderr)
    days = {d: r for d, r in days.items() if r.get('close')}
    for kind in ('monthly', 'weekly'):
        path = os.path.join(NSE_DIR, f'nifty50_{kind}.csv')
        added, total = merge(path, NIFTY_COLS, period_ends(days, kind, today))
        print(f'nifty50_{kind}.csv: {total} periods (+{added})')


def last_year_stored(path):
    rows = load(path)
    return int(max(rows)[:4]) if rows else None


# ---------- Sensex: BSE ----------

BSE_SNAP = 'https://www.bseindia.com/downloads/allindices/allindices_{:%d%m%Y}.csv'


class Holiday(Exception):
    pass


def bse_snapshot(day):
    req = urllib.request.Request(BSE_SNAP.format(day), headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode('utf-8-sig', 'replace')
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise Holiday from e
        raise
    finally:
        time.sleep(PAUSE)
    for rec in csv.DictReader(io.StringIO(body)):
        rec = {(k or '').strip(): v for k, v in rec.items()}
        if (rec.get('Index Code') or '').strip() == 'SENSEX':
            return {'close': num(rec.get('Close')), 'pe': num(rec.get('P/E'), True),
                    'pb': num(rec.get('P/B'), True), 'div_yield': num(rec.get('Div Yield'), True)}
    raise RuntimeError(f'{day}: no SENSEX row in snapshot')


def sensex_seed(path, today):
    days = {}
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            days[datetime.date.fromisoformat(r['date'])] = {
                'close': num(r['close']), 'pe': num(r.get('pe'), True),
                'pb': num(r.get('pb'), True), 'div_yield': num(r.get('div_yield'), True)}
    for kind in ('monthly', 'weekly'):
        p = os.path.join(BSE_DIR, f'sensex_{kind}.csv')
        added, total = merge(p, SENSEX_COLS, period_ends(days, kind, today))
        print(f'sensex_{kind}.csv: {total} periods (+{added}) from seed')


def sensex_update(today):
    """Fill finished periods after the last stored one from BSE's daily snapshot files."""
    for kind in ('monthly', 'weekly'):
        p = os.path.join(BSE_DIR, f'sensex_{kind}.csv')
        rows = load(p)
        if not rows:
            print(f'sensex_{kind}.csv: no seed yet, skipped')
            continue
        last = datetime.date.fromisoformat(rows[max(rows)]['date'])
        ends, day, err = {}, last + DAY, None
        # walk forward period by period: try each period's last weekday, stepping back on holidays
        key = month_key if kind == 'monthly' else week_key
        try:
            while day < today:
                if kind == 'weekly' and day.weekday() > 4:  # Sat/Sun belong to the week just stored
                    day += datetime.timedelta(days=7 - day.weekday())
                    continue
                k = key(day)
                if not finished(kind, k, today):
                    break
                # last calendar day of this period
                if kind == 'monthly':
                    y, m = map(int, k.split('-'))
                    pend = datetime.date(y + m // 12, m % 12 + 1, 1) - DAY
                else:
                    pend = datetime.date.fromisoformat(k)
                d = pend
                while d >= day:
                    if d.weekday() < 5:
                        try:
                            ends[k] = (d, bse_snapshot(d))
                            break
                        except Holiday:
                            pass
                    d -= DAY
                day = pend + DAY
        except Exception as e:
            err = e
        added, total = merge(p, SENSEX_COLS, ends)
        print(f'sensex_{kind}.csv: {total} periods (+{added})' + (f' (stopped: {err})' if err else ''))


def main():
    global PAUSE
    ap = argparse.ArgumentParser()
    ap.add_argument('--nifty-since', type=int, help='first year to (re)fetch for Nifty 50 '
                    '(default: the last stored year, or 1990)')
    ap.add_argument('--sensex-seed', help='CSV of Sensex days (date, close, pe, pb, div_yield)')
    ap.add_argument('--only', choices=['nifty', 'sensex'])
    ap.add_argument('--pause', type=float, default=PAUSE)
    a = ap.parse_args()
    PAUSE = a.pause
    today = today_ist()
    ok = True
    if a.only != 'sensex':
        since = a.nifty_since or last_year_stored(os.path.join(NSE_DIR, 'nifty50_weekly.csv')) or 1990
        try:
            nifty(max(1990, since), today)
        except Exception as e:
            ok = False
            print(f'nifty failed, files kept: {e}')
    if a.only != 'nifty':
        try:
            if a.sensex_seed:
                sensex_seed(a.sensex_seed, today)
            sensex_update(today)
        except Exception as e:
            ok = False
            print(f'sensex failed, files kept: {e}')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
