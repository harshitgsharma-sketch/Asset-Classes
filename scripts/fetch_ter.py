"""Expense ratios (TER) of every Indian mutual fund scheme, for the paper portfolio (board upgrade D8).

Source: AMFI's "TER of MF Schemes" page (https://www.amfiindia.com/ter-of-mf-schemes), which reads a public JSON
endpoint one fund house at a time. Polite: one request per fund house, 12 seconds apart; on HTTP 429 it waits as told (Retry-After) once, then stops
and keeps the previous file. Uses the last complete month AMFI lists. Not part of the daily refresh: run it monthly.
Writes data/fund-ter.csv: scheme, category, direct-plan TER %, regular-plan TER %, month, fund-house id.
Best effort: keeps the previous file if AMFI cannot be reached. Standard library only.
"""
import csv, json, os, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'fund-ter.csv')
API = 'https://www.amfiindia.com/api/'
PACE = 12          # seconds between fund houses; AMFI rate-limits faster use
UA = {'User-Agent': 'Mozilla/5.0 (board-refresh; expense ratios for a paper portfolio)', 'Accept': 'application/json'}


def get(path):
    req = urllib.request.Request(API + path, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def latest_month(today=None):
    import datetime
    d = today or datetime.date.today()
    fy = d.year if d.month >= 4 else d.year - 1
    for y in (f'{fy}-{fy + 1}', f'{fy - 1}-{fy}'):
        try:
            m = get(f'populate-ter-month?year={y}')
        except Exception:
            continue
        if m:
            x = m[1] if len(m) > 1 else m[0]          # the newest month is still being filled in
            return x['MonthNumber'], x['MonthYear']
    return None, None


def main():
    month, label = latest_month()
    if not month:
        print('TER: AMFI month list unavailable; keeping the previous file')
        return
    rows, empty, waited = [], 0, False
    for mf in range(1, 121):
        path = f'populate-te-rdata-revised?MF_ID={mf}&Month={month}&strCat=-1&strType=-1&page=1&pageSize=2000'
        try:
            d = get(path)
        except urllib.error.HTTPError as e:
            if e.code == 429 and not waited:
                wait = max(300, min(900, int(e.headers.get("Retry-After") or 300)))
                print(f'TER: AMFI asked to slow down; waiting {wait} s once')
                time.sleep(wait)
                waited = True
                try:
                    d = get(path)
                except Exception as e2:
                    print(f'TER: stopped at fund house {mf} ({e2}); keeping the previous file')
                    return
            elif e.code == 429:
                print(f'TER: rate-limited again at fund house {mf}; keeping the previous file')
                return
            else:
                print(f'TER: fund house {mf}: {e}')
                continue
        except Exception as e:
            print(f'TER: fund house {mf}: {e}')
            continue
        data = (d or {}).get('data') or []
        empty = empty + 1 if not data else 0
        for x in data:
            rows.append([x['Scheme_Name'].strip(), x['SchemeCat_Desc'].strip(), x.get('D_TER') or '', x.get('R_TER') or '',
                         x.get('Month') or month, x.get('MF_ID')])
        if empty >= 25 and mf > 60:
            break
        time.sleep(PACE)
    if len({r[0] for r in rows}) < 500:
        print(f'TER: only {len(rows)} rows; keeping the previous file')
        return
    seen, out = set(), []
    for r in rows:
        if r[0] in seen:
            continue
        seen.add(r[0])
        out.append(r)
    with open(OUT, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['scheme', 'category', 'direct_ter_pct', 'regular_ter_pct', 'month', 'amc_id'])
        w.writerows(sorted(out))
    print(f'TER: {len(out)} schemes, {label}')


if __name__ == '__main__':
    sys.exit(main())
