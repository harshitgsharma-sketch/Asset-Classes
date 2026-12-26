#!/usr/bin/env python3
"""The 21 Nifty indices the board scores, since each index's first day, from niftyindices.com.

One request per index and series covers the whole history (price, total return, P/E P/B div
yield), so a run is ~63 small requests and always rewrites the files in full.

  -> models/nse-history/board_indices_monthly.csv   finished month-ends
     models/nse-history/board_indices_weekly.csv    finished week-ends (that week's Friday)
     models/nse-history/board_indices_latest.csv    last trading day so far, one row per index
     period, date, index, close, tri, pe, pb, div_yield
`index` uses the keys of models/nifty-sectors-config.json. File names avoid the tri_ / pe_
prefixes the backtests glob. An index whose requests fail keeps its previous rows.

  python3 -I scripts/fetch_board_indices_history.py
Standard library only.
"""
import csv, datetime, json, os, sys, time, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_index_history import NI, UA, NSE_DIR, num, period_ends, today_ist  # noqa: E402

NAMES = {  # board key -> niftyindices name
    'NIFTY50': 'NIFTY 50', 'BANK': 'NIFTY BANK', 'FINSERV': 'NIFTY FINANCIAL SERVICES',
    'NEXT50': 'NIFTY NEXT 50', 'MIDSELECT': 'NIFTY MIDCAP SELECT', 'MIDCAP150': 'NIFTY MIDCAP 150',
    'SMALLCAP250': 'NIFTY SMALLCAP 250', 'NIFTY500': 'NIFTY 500', 'PVTBANK': 'NIFTY PRIVATE BANK',
    'PSUBANK': 'NIFTY PSU BANK', 'IT': 'NIFTY IT', 'AUTO': 'NIFTY AUTO', 'FMCG': 'NIFTY FMCG',
    'PHARMA': 'NIFTY PHARMA', 'METAL': 'NIFTY METAL', 'ENERGY': 'NIFTY ENERGY',
    'REALTY': 'NIFTY REALTY', 'CPSE': 'NIFTY CPSE', 'DEFENCE': 'NIFTY INDIA DEFENCE',
    'INFRA': 'NIFTY INFRASTRUCTURE', 'CONSUMPTION': 'NIFTY INDIA CONSUMPTION',
}
EPS = {  # endpoint -> (date field, {our column: their field})
    'getHistoricaldatatabletoString': ('HistoricalDate', {'close': 'CLOSE'}),
    'getTotalReturnIndexString': ('Date', {'tri': 'TotalReturnsIndex'}),
    'getpepbHistoricaldataDBtoString': ('DATE', {'pe': 'pe', 'pb': 'pb', 'div_yield': 'divYield'}),
}
PE_NAMES = {  # the valuation series uses NSE's short names for these
    'FINSERV': 'NIFTY FIN SERVICE', 'MIDSELECT': 'NIFTY MID SELECT', 'SMALLCAP250': 'NIFTY SMLCAP 250',
    'PVTBANK': 'NIFTY PVT BANK', 'DEFENCE': 'NIFTY IND DEFENCE', 'INFRA': 'NIFTY INFRA',
    'CONSUMPTION': 'NIFTY CONSUMPTION',
}
COLS = ['period', 'date', 'index', 'close', 'tri', 'pe', 'pb', 'div_yield']
FILES = {k: os.path.join(NSE_DIR, f'board_indices_{k}.csv') for k in ('monthly', 'weekly', 'latest')}


def post(endpoint, name, today):
    cinfo = "{'name':'%s','startDate':'01-Jan-1990','endDate':'%s','indexName':'%s'}" % (
        name, today.strftime('%d-%b-%Y'), name)
    req = urllib.request.Request(NI + endpoint, data=json.dumps({'cinfo': cinfo}).encode(), headers={
        'User-Agent': UA, 'Content-Type': 'application/json; charset=utf-8',
        'Referer': 'https://www.niftyindices.com/reports/historical-data'})
    with urllib.request.urlopen(req, timeout=120) as r:
        body = json.load(r)
    d = body.get('d') if isinstance(body, dict) else body
    time.sleep(0.6)
    return json.loads(d) if isinstance(d, str) else (d or [])


def fetch(key, today):
    days = {}
    for ep, (dfield, fields) in EPS.items():
        name = PE_NAMES.get(key, NAMES[key]) if ep.startswith('getpepb') else NAMES[key]
        for rec in post(ep, name, today):
            d = datetime.datetime.strptime(rec[dfield].strip(), '%d %b %Y').date()
            row = days.setdefault(d, {})
            for col, f in fields.items():
                v = num(rec.get(f))
                row[col] = '' if col in ('pe', 'pb') and v in ('0.0', '') else v
    return {d: r for d, r in days.items() if r.get('close')}


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def main():
    today = today_ist()
    out = {k: [] for k in FILES}
    failed = []
    for key, name in NAMES.items():
        try:
            days = fetch(key, today)
            if not days:
                raise ValueError('no rows')
        except Exception as e:  # keep this index's previous rows
            failed.append(key)
            print(f'  {key}: failed ({e}); keeping previous rows', file=sys.stderr)
            for k, path in FILES.items():
                out[k] += [r for r in load(path) if r['index'] == key]
            continue
        for kind in ('monthly', 'weekly'):
            for p, (d, r) in period_ends(days, kind, today).items():
                out[kind].append({'period': p, 'date': d.isoformat(), 'index': key, **{c: r.get(c, '') for c in COLS[3:]}})
        last = max(days)
        out['latest'].append({'period': 'latest', 'date': last.isoformat(), 'index': key, **{c: days[last].get(c, '') for c in COLS[3:]}})
        first = {c: min((d for d, r in days.items() if r.get(c)), default=None) for c in ('close', 'tri', 'pe')}
        print(f'  {key:<12} close {first["close"]}  tri {first["tri"]}  pe {first["pe"]}  -> {last}', file=sys.stderr)
    for k, path in FILES.items():
        rows = sorted(out[k], key=lambda r: (r['index'], r['period']))
        with open(path + '.tmp', 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=COLS, lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
        os.replace(path + '.tmp', path)
        print(f'{os.path.basename(path)}: {len(rows)} rows')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
