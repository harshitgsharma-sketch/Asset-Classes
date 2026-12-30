"""Grade the creators' dated stances (board upgrade D10). Display and report only.

Reads knowledge/creator-stances.csv (one row per dated call; schema below) and grades every call 6, 12 and 36 months
after its date against prices, once that much time has passed:

  Indian sectors and size indices (SEC_*)  return minus the Nifty 50 total return over the same months
  Nifty 50                                  total return minus cash (6.5% a year, pro rata)
  US S&P 500 (GLB_SP500)                    price return minus US cash (4% a year, pro rata); FRED SP500, monthly average
                                            (research/creators/fred-monthly.csv; FRED's CSV download does not answer this
                                            script reliably, so the cached file is refreshed by hand when it fails)
  Commodities (CMD_*)                       US-dollar price return (models/commodities-inputs-monthly.csv)
  US Treasuries (US_TREASURY)               fall in the 10-year yield, percentage points (FRED DGS10, monthly average)

A bullish call (stance > 0) is right when that excess is above zero, a bearish one (< 0) when it is below zero, and a
neutral one (0) when the excess stays within 5 points a year either way. Calls dated only to the year are listed but
not graded: the date is too vague to grade fairly. Grades are recomputed from prices on every run, so they never drift
from the data; a call's verdict at a horizon cannot change once its horizon has passed and its prices are final.

Schema of knowledge/creator-stances.csv (built to merge into a cross-repository claims ledger):
  ledger_id        stable id in this repo (CS-0001...); repository-qualified as asset-classes:CS-0001
  date             date of the video (YYYY-MM-DD); date_precision: day | month | year
  channel, speaker source and the person speaking (blank = the channel's own presenter)
  video, url       title and link
  item, item_kind  board reading id (board) or another subject (external)
  stance           -2 strongly bearish ... +2 strongly bullish; confidence: stated | inferred
  horizon_months   the call's own horizon if it stated one (graded at 6, 12 and 36 months regardless)
  evidence         the claim in one line; source_note: the knowledge note it was taken from; added: date logged

    python3 scripts/grade_creators.py   -> research/creators/grades.csv, research/creators/README.md
"""
import csv, datetime, json, math, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STANCES = os.path.join(ROOT, 'knowledge', 'creator-stances.csv')
OUT = os.path.join(ROOT, 'research', 'creators')
FRED = os.path.join(OUT, 'fred-monthly.csv')
HS = (6, 12, 36)
CASH_IN, CASH_US, NEUTRAL_BAND = 0.065, 0.04, 0.05


def month_add(m, k):
    y, mo = int(m[:4]), int(m[5:7]) - 1 + k
    return f'{y + mo // 12:04d}-{mo % 12 + 1:02d}'


def load_board():
    """{index: {month: level}} from the NSE board history (TRI where present, else close)."""
    out = {}
    for r in csv.DictReader(open(os.path.join(ROOT, 'models', 'nse-history', 'board_indices_monthly.csv'))):
        v = r['tri'] or r['close']
        if v:
            out.setdefault(r['index'], {})[r['period']] = float(v)
    for r in csv.DictReader(open(os.path.join(ROOT, 'models', 'nse-history', 'nifty50_monthly.csv'))):
        v = r['tri'] or r['close']
        if v and r['period'] not in out.get('NIFTY50', {}):
            out.setdefault('NIFTY50', {})[r['period']] = float(v)
    return out


def load_fred(refresh=True):
    """SP500 and DGS10 monthly averages from FRED, cached in research/creators/fred-monthly.csv."""
    data = {}
    if refresh:
        try:
            for s in ('SP500', 'DGS10'):
                u = f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2015-01-01&fq=Monthly&fam=avg'
                with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15) as r:
                    for row in csv.DictReader(r.read().decode().splitlines()):
                        v = row.get(s)
                        if v and v != '.':
                            data.setdefault(row['observation_date'][:7], {})[s] = float(v)
            if data:
                os.makedirs(OUT, exist_ok=True)
                with open(FRED, 'w', newline='') as f:
                    w = csv.writer(f, lineterminator='\n')
                    w.writerow(['month', 'SP500', 'DGS10'])
                    for m in sorted(data):
                        w.writerow([m, data[m].get('SP500', ''), data[m].get('DGS10', '')])
        except Exception as e:
            print('FRED unavailable, using the cached file:', e)
            data = {}
    if not data and os.path.exists(FRED):
        for r in csv.DictReader(open(FRED)):
            data[r['month']] = {k: float(r[k]) for k in ('SP500', 'DGS10') if r[k]}
    return data


def load_commodities():
    out = {}
    for r in csv.DictReader(open(os.path.join(ROOT, 'models', 'commodities-inputs-monthly.csv'))):
        for k, col in (('CMD_COPPER', 'copper_usd_t'), ('CMD_SILVER', 'silver_usd'), ('CMD_BRENT', 'brent_usd')):
            if r.get(col):
                out.setdefault(k, {})[r['month']] = float(r[col])
    return out


def excess(item, m0, h, board, fred, cmd):
    """(excess, benchmark label) for a call made in month m0, over h months; None if prices are missing."""
    m1 = month_add(m0, h)

    def ret(series):
        a, b = series.get(m0), series.get(m1)
        return None if a is None or b is None else b / a - 1
    if item.startswith('SEC_'):
        r, n = ret(board.get(item[4:], {})), ret(board.get('NIFTY50', {}))
        return (None, '') if r is None or n is None else (r - n, 'vs Nifty 50 TRI')
    if item == 'NIFTY50':
        r = ret(board.get('NIFTY50', {}))
        return (None, '') if r is None else (r - CASH_IN * h / 12, 'vs cash 6.5%/yr')
    if item == 'GLB_SP500':
        r = ret({m: v['SP500'] for m, v in fred.items() if 'SP500' in v})
        return (None, '') if r is None else (r - CASH_US * h / 12, 'vs US cash 4%/yr')
    if item.startswith('CMD_'):
        r = ret(cmd.get(item, {}))
        return (None, '') if r is None else (r, 'USD price')
    if item == 'US_TREASURY':
        y = {m: v['DGS10'] for m, v in fred.items() if 'DGS10' in v}
        if m0 in y and m1 in y:
            return (-(y[m1] - y[m0]) / 100, '10-yr yield fall')
        return None, ''
    return None, ''


def grade(rows, board, fred, cmd, today):
    last = today.strftime('%Y-%m')
    out = []
    for r in rows:
        st = int(r['stance'])
        m0 = r['date'][:7]
        for h in HS:
            due = month_add(m0, h)
            g = {'ledger_id': r['ledger_id'], 'channel': r['channel'], 'item': r['item'], 'date': r['date'],
                 'stance': st, 'horizon_months': h, 'due': due, 'excess_pct': '', 'benchmark': '', 'correct': '', 'status': ''}
            if r.get('date_precision') == 'year':
                g['status'] = 'not graded: dated to the year only'
            elif due >= last:
                g['status'] = 'pending'
            else:
                x, bench = excess(r['item'], m0, h, board, fred, cmd)
                if x is None:
                    g['status'] = 'no price data'
                else:
                    ok = x > 0 if st > 0 else x < 0 if st < 0 else abs(x) <= NEUTRAL_BAND * h / 12
                    g.update(status='graded', excess_pct=round(100 * x, 1), benchmark=bench, correct=int(ok))
            out.append(g)
    return out


def report(rows, grades):
    by = {}
    for g in grades:
        by.setdefault(g['channel'], []).append(g)
    calls = {}
    for r in rows:
        calls.setdefault(r['channel'], []).append(r)
    L = ['# Creator report cards', '',
         'Board upgrade D10. Every dated stance in `knowledge/creator-stances.csv`, graded 6, 12 and 36 months after the '
         'video against prices (`scripts/grade_creators.py`, which explains the yardsticks). Calls dated only to the '
         'year are listed but not graded. Small samples: a report card with fewer than 10 graded calls is a log, not a '
         'verdict. Not investment advice.', '',
         '| Channel | Calls | Graded (call × horizon) | Right | Hit rate | Avg. excess in the call\'s direction | Pending (call × horizon) | Not gradeable (call × horizon) |',
         '|---|---|---|---|---|---|---|---|']
    for ch in sorted(calls, key=lambda c: (-len(calls[c]), c)):
        gs = by.get(ch, [])
        gd = [g for g in gs if g['status'] == 'graded']
        right = sum(g['correct'] for g in gd)
        signed = [g['excess_pct'] * (1 if g['stance'] > 0 else -1) for g in gd if g['stance'] != 0]
        L.append(f"| {ch} | {len(calls[ch])} | {len(gd)} | {right} | {f'{100 * right / len(gd):.0f}%' if gd else '—'} | "
                 f"{f'{sum(signed) / len(signed):+.1f} pp' if signed else '—'} | {sum(g['status'] == 'pending' for g in gs)} | "
                 f"{sum(g['status'].startswith('not') or g['status'] == 'no price data' for g in gs)} |")
    L += ['', '## Every call', '', '| Id | Date | Channel | Reading | Stance | 6 m | 12 m | 36 m | Claim |', '|---|---|---|---|---|---|---|---|---|']
    gi = {(g['ledger_id'], g['horizon_months']): g for g in grades}

    def cell(g):
        if g['status'] == 'graded':
            return f"{'✔' if g['correct'] else '✘'} {g['excess_pct']:+.1f}%"
        return {'pending': f"due {g['due']}", 'not graded: dated to the year only': 'year only'}.get(g['status'], g['status'])
    for r in rows:
        st = int(r['stance'])
        L.append(f"| {r['ledger_id']} | {r['date'][:7] if r['date_precision'] != 'year' else r['date'][:4]} | {r['channel']} | {r['item']} | "
                 f"{st:+d}".replace('+0', '0') + f"{'*' if r['confidence'] == 'inferred' else ''} | {cell(gi[(r['ledger_id'], 6)])} | {cell(gi[(r['ledger_id'], 12)])} | "
                 f"{cell(gi[(r['ledger_id'], 36)])} | {r['evidence']} |")
    L += ['', '\\* inferred from the video rather than stated outright. Excess: see the yardsticks in the script; for a '
          'bearish call a negative excess is right.', '',
          '## Merging into a cross-repository ledger', '',
          '`ledger_id` is stable and repository-qualified as `asset-classes:<ledger_id>`. Field mapping to a generic claims '
          'ledger: `date`/`date_precision` → when, `channel`/`speaker` → source, `video`/`url` → document, `item`/`item_kind` '
          '→ subject, `stance` (−2…+2) → direction, `confidence` → stated or inferred, `horizon_months` → horizon, '
          '`evidence` → claim text, `source_note` → where it was logged. Grades live apart in `research/creators/grades.csv`, '
          'keyed by `ledger_id` and `horizon_months`, so the stance log stays append-only.', '']
    return '\n'.join(L)


def main(today=None, refresh=True):
    today = today or datetime.date.today()
    rows = list(csv.DictReader(open(STANCES, encoding='utf-8')))
    grades = grade(rows, load_board(), load_fred(refresh), load_commodities(), today)
    os.makedirs(OUT, exist_ok=True)
    cols = ['ledger_id', 'channel', 'item', 'date', 'stance', 'horizon_months', 'due', 'status', 'excess_pct', 'benchmark', 'correct']
    with open(os.path.join(OUT, 'grades.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n', extrasaction='ignore')
        w.writeheader()
        w.writerows(grades)
    open(os.path.join(OUT, 'README.md'), 'w').write(report(rows, grades))
    n = sum(g['status'] == 'graded' for g in grades)
    print(f'creators: {len(rows)} calls, {n} graded call-horizons')
    return grades


if __name__ == '__main__':
    main()
