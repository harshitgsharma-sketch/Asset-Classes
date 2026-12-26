#!/usr/bin/env python3
"""Month-end and week-end NSE closes for the 5 size indices, from NSE's daily archive file.

Source: https://nsearchives.nseindia.com/content/indices/ind_close_all_DDMMYYYY.csv
(one file per trading day, every NSE index; the archive starts in 2013). Only the last
trading day of each month and of each week (Mon-Fri) is fetched: about 900 files for the
whole history, not 3,500. Price index only, no total return.

Indices (only these five, no overlapping composites):
  large = Nifty 50, next50 = Nifty Next 50, mid = Nifty Midcap 150,
  small = Nifty Smallcap 250, micro = Nifty Microcap 250
Midcap 150 / Smallcap 250 are in the archive from Apr 2016, Microcap 250 from 2021.
Before 9 Nov 2015 Nifty 50 and Next 50 are listed as "CNX Nifty" (to Feb 2013 "S&P CNX Nifty")
and "CNX Nifty Junior".

Writes, in models/nse-history (names avoid the tri_ / pe_ prefixes the backtests glob):
  size_monthly.csv  period YYYY-MM     size_weekly.csv  period = that week's Friday
  columns: period, date (actual trading day), index, close, pe, pb, div_yield
Only finished periods are written. Incremental: periods already stored are skipped. A day
that 404s is a holiday, so the day before is tried; any other failure stops the run and the
period is retried next time. Standard library only.

  python3 -I scripts/fetch_nse_index_archive.py               # catch up (CI: daily)
  python3 -I scripts/fetch_nse_index_archive.py --since 2013-01
"""
import argparse, csv, datetime, io, os, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIST = os.path.join(ROOT, 'models', 'nse-history')
FILES = {'monthly': os.path.join(HIST, 'size_monthly.csv'),
         'weekly': os.path.join(HIST, 'size_weekly.csv')}
URL = 'https://nsearchives.nseindia.com/content/indices/ind_close_all_{:%d%m%Y}.csv'
UA = {'User-Agent': 'Mozilla/5.0 (entry-exit-board index archive)', 'Accept': 'text/csv,*/*'}
INDICES = {  # archive name (lower case) -> key
    'nifty 50': 'large', 'cnx nifty': 'large', 's&p cnx nifty': 'large',
    'nifty next 50': 'next50', 'cnx nifty junior': 'next50',
    'nifty midcap 150': 'mid', 'nifty smallcap 250': 'small', 'nifty microcap 250': 'micro',
}
ORDER = ['large', 'next50', 'mid', 'small', 'micro']
COLS = ['period', 'date', 'index', 'close', 'pe', 'pb', 'div_yield']
SRC = {'close': 'Closing Index Value', 'pe': 'P/E', 'pb': 'P/B', 'div_yield': 'Div Yield'}
FIRST = datetime.date(2013, 1, 1)
DAY = datetime.timedelta(days=1)


def num(s):
    s = (s or '').strip()
    try:
        return repr(float(s)) if s not in ('', '-') else ''
    except ValueError:
        return ''


class Holiday(Exception):
    pass


_cache = {}


def fetch_day(day):
    if day in _cache:
        return _cache[day]
    req = urllib.request.Request(URL.format(day), headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode('utf-8-sig', 'replace')
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise Holiday from e
        raise
    finally:
        time.sleep(PAUSE)
    if not body.lstrip().lower().startswith('index name'):
        raise RuntimeError(f'{day}: not a CSV (blocked?)')
    rows = {}
    for rec in csv.DictReader(io.StringIO(body)):
        rec = {(k or '').strip(): v for k, v in rec.items()}
        key = INDICES.get((rec.get('Index Name') or '').strip().lower())
        if key:
            row = {c: num(rec.get(SRC[c])) for c in SRC}
            if row['close']:
                rows[key] = row
    _cache[day] = rows
    return rows


def last_trading_day(last, first):
    """Walk back from `last` to `first` until an archive file exists."""
    day = last
    while day >= first:
        if day.weekday() < 5:
            try:
                return day, fetch_day(day)
            except Holiday:
                pass
        day -= DAY
    return None, {}


def periods(kind, start, today):
    """(period label, first day, last day) for every finished period from `start`."""
    if kind == 'monthly':
        y, m = start.year, start.month
        while True:
            first = datetime.date(y, m, 1)
            nxt = datetime.date(y + m // 12, m % 12 + 1, 1)
            if nxt > today:
                return
            yield f'{y}-{m:02d}', first, nxt - DAY
            y, m = nxt.year, nxt.month
    else:
        fri = start + datetime.timedelta(days=(4 - start.weekday()) % 7)
        while fri < today:
            yield fri.isoformat(), fri - datetime.timedelta(days=4), fri
            fri += datetime.timedelta(days=7)


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def save(path, rows):
    rows = {(r['period'], r['index']): r for r in rows}
    out = sorted(rows.values(), key=lambda r: (r['period'], ORDER.index(r['index'])))
    with open(path + '.tmp', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    os.replace(path + '.tmp', path)
    return out


def run(kind, start, today):
    path = FILES[kind]
    rows = load(path)
    done = {r['period'] for r in rows}
    added, err = 0, None
    try:
        for label, first, last in periods(kind, start, today):
            if label in done:
                continue
            day, found = last_trading_day(last, first)
            if day is None:
                continue  # no trading day at all (archive gap)
            rows += [dict(period=label, date=day.isoformat(), index=k, **v) for k, v in found.items()]
            added += 1
            if added % 50 == 0:
                save(path, rows)
                print(f'  {kind}: ... {label}', file=sys.stderr)
    except Exception as e:  # network / block: keep what we have, retry next run
        err = f'stopped at {label}: {e}'
    out = save(path, rows)
    print(f'{os.path.basename(path)}: +{added} periods, {len(out)} rows, '
          f'last {out[-1]["period"] if out else None}' + (f' ({err})' if err else ''))
    return err is None


def main():
    global PAUSE
    ap = argparse.ArgumentParser()
    ap.add_argument('--since', default='2013-01', help='first month, YYYY-MM (default 2013-01)')
    ap.add_argument('--only', choices=list(FILES), help='fetch just one of the two files')
    ap.add_argument('--pause', type=float, default=0.3, help='seconds between requests')
    a = ap.parse_args()
    PAUSE = a.pause
    start = max(FIRST, datetime.date.fromisoformat(a.since + '-01'))
    # NSE posts the file in the evening IST; count a period as finished from the next day.
    today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)).date()
    ok = all([run(k, start, today) for k in FILES if not a.only or k == a.only])
    sys.exit(0 if ok else 1)


PAUSE = 0.3
if __name__ == '__main__':
    main()
