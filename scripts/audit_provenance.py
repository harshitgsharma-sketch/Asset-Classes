#!/usr/bin/env python3
"""Provenance audit of the hand-entered monthly inputs (board upgrade A2).

Modelled on Politics/tools/audit_provenance.py: a source register and a rule ledger, then coverage
and cross-checks.

  models/provenance/sources.csv  source_id, name, publisher, kind, url, automated, note
  models/provenance/ledger.csv   file, column, source_id, second_source_id, check, tolerance, note
                                 (one rule per input column; column "*" covers a whole feed file)

Checks
  FAIL  coverage: a non-blank input in the latest month of any models/*-inputs-monthly.csv (or a feed
        file in the ledger) has no ledger rule, or its rule names an unknown source.
  FAIL  score logs: a reading in the latest month of a models/*-score-log.csv has no `source` text.
  WARN  no retrieval date in a latest-month row's source text (dd-Mon-yy or dd-Mon-yyyy).
  WARN  second source disagrees beyond the rule's tolerance (relative, or absolute for p.p. rules),
        on every live row (source text with a retrieval date) where the official value exists:
          nse_pe / nse_pb / nse_dy   Nifty 50 P/E, P/B, dividend yield vs NSE Indices, at the retrieval date
          nse_board_pe               index P/E vs NSE Indices for that index, at the retrieval date
          nsdl_fii                   FII equity flow vs NSDL, finished months only
          amfi_equity                equity MF net inflow vs AMFI's monthly report
          rbi_repo / rbi_tbill / rbi_usdinr   vs the RBI home page snapshot on or before the retrieval date
Only FAILs stop publishing (scripts/check_signals.py). Writes research/provenance/audit.md.
Standard library only.

  python3 -I scripts/audit_provenance.py     (exit 1 on any FAIL)
"""
import csv, datetime, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, 'models')
PROV = os.path.join(M, 'provenance')
OFF = os.path.join(M, 'official')
NSE = os.path.join(M, 'nse-history')
REPORT = os.path.join(ROOT, 'research', 'provenance', 'audit.md')
ID_COLS = {'month', 'source', 'index', 'key', 'ticker', 'coin', 'commodity'}
MON = {m: i for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], 1)}


def rows(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def num(x):
    try:
        return float(str(x).replace(',', ''))
    except (TypeError, ValueError):
        return None


def retrieval_date(text, today=None):
    """Latest date written in the source text (dd-Mon-yy or dd-Mon-yyyy), not after today."""
    today = today or datetime.date.today()
    best = None
    for dd, mm, yy in re.findall(r'(\d{1,2})[- ]([A-Za-z]{3})[a-z]*[- ](\d{4}|\d{2})\b', text or ''):
        if mm.lower() not in MON:
            continue
        y = int(yy) + (2000 if len(yy) == 2 else 0)
        try:
            d = datetime.date(y, MON[mm.lower()], int(dd))
        except ValueError:
            continue
        if d <= today and (best is None or d > best):
            best = d
    return best


def latest(rs):
    m = max(r['month'] for r in rs)
    return m, [r for r in rs if r['month'] == m]


# ------------------------------------------------------------------ official series for the cross-checks
class Official:
    def __init__(self):
        self.n50 = sorted((r['date'], r) for r in self._read(os.path.join(NSE, 'nifty50_weekly.csv')))
        self.board = {}
        for f in ('board_indices_weekly.csv', 'board_indices_latest.csv'):
            for r in self._read(os.path.join(NSE, f)):
                self.board.setdefault(r['index'], []).append((r['date'], r))
        for k in self.board:
            self.board[k].sort(key=lambda t: t[0])
        self.fpi = {r['month']: r for r in self._read(os.path.join(OFF, 'nsdl-fpi-monthly.csv'))}
        self.amfi = {r['month']: r for r in self._read(os.path.join(M, 'amfi-thematic-monthly.csv'))}
        self.rbi = sorted((r['as_on'] or r['date'], r) for r in self._read(os.path.join(OFF, 'rbi-rates-daily.csv')))

    @staticmethod
    def _read(p):
        return rows(p) if os.path.exists(p) else []

    @staticmethod
    def at(series, d, field, max_days=8):
        """Value on the last date on or before d, if within max_days."""
        best = None
        for ds, r in series:
            if ds <= d.isoformat():
                best = (ds, r)
            else:
                break
        if not best or (d - datetime.date.fromisoformat(best[0])).days > max_days:
            return None, None
        return num(best[1].get(field)), best[0]

    def value(self, check, row, col, d):
        """(official value, its date or month) for a check, or (None, None) if not available."""
        if check in ('nse_pe', 'nse_pb', 'nse_dy'):
            return self.at(self.n50, d, {'nse_pe': 'pe', 'nse_pb': 'pb', 'nse_dy': 'div_yield'}[check])
        if check == 'nse_board_pe':
            idx = row.get('index') or {'mid150_pe': 'MIDCAP150', 'small250_pe': 'SMALLCAP250'}.get(col)
            return self.at(self.board.get(idx, []), d, 'pe')
        if check in ('rbi_repo', 'rbi_tbill', 'rbi_usdinr'):
            return self.at(self.rbi, d, {'rbi_repo': 'repo', 'rbi_tbill': 'tbill91', 'rbi_usdinr': 'usdinr_ref'}[check], max_days=10)
        y, m = map(int, row['month'].split('-'))
        month_end = datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)
        if check == 'nsdl_fii':
            r = self.fpi.get(row['month'])
            if r and d > month_end and not r.get('partial'):
                return num(r['equity_cr']) / 1000, row['month']
            return None, None
        if check == 'amfi_equity':
            # AMFI publishes around the 10th of the next month; a row retrieved earlier holds the previous month
            use = row['month'] if d >= month_end + datetime.timedelta(days=12) else f'{y - (m == 1)}-{(m - 2) % 12 + 1:02d}'
            r = self.amfi.get(use)
            return (num(r['eq_net_cr']) / 1000, use) if r else (None, None)
        return None, None


def compared(check, row, col):
    """The input's value as the check sees it (the Nifty P/E is implied by price and EPS)."""
    if check == 'nse_pe':
        n, e = num(row.get('nifty')), num(row.get('eps_ttm'))
        return n / e if n and e else None
    return num(row.get(col))


def agree(a, b, tol, rule_note):
    if tol is None:
        return True
    absolute = 'percentage points' in (rule_note or '') or tol >= 0.1
    return abs(a - b) <= tol if absolute else abs(a - b) <= tol * max(abs(b), 1e-9)


# ------------------------------------------------------------------ audit
def audit(write_report=True, today=None):
    today = today or datetime.date.today()
    S = {r['source_id']: r for r in rows(os.path.join(PROV, 'sources.csv'))}
    LED = rows(os.path.join(PROV, 'ledger.csv'))
    rule = {(r['file'], r['column']): r for r in LED}
    fails, warns, cover, cross = [], [], [], []
    for r in LED:
        for s in (r['source_id'], r['second_source_id']):
            if s and s not in S:
                fails.append(f"ledger rule {r['file']}:{r['column']} names unknown source '{s}'")
    files = sorted({os.path.basename(p) for p in glob.glob(os.path.join(M, '*-inputs-monthly.csv'))} | {r['file'] for r in LED})
    off = Official()
    for f in files:
        p = os.path.join(M, f)
        if not os.path.exists(p):
            warns.append(f'{f}: in the ledger but not in models/')
            continue
        rs = rows(p)
        if not rs:
            continue
        month, last = latest(rs)
        cols = [c for c in rs[0].keys() if c and c not in ID_COLS]
        missing, n_vals = set(), 0
        for r in last:
            for c in cols:
                if (r.get(c) or '').strip() == '':
                    continue
                n_vals += 1
                ru = rule.get((f, c)) or rule.get((f, '*'))
                if not ru:
                    missing.add(c)
        for c in sorted(missing):
            fails.append(f'{f} {month}: input `{c}` has no source in models/provenance/ledger.csv')
        dated = [retrieval_date(r.get('source'), today) for r in last] if 'source' in rs[0] else []
        undated = sum(d is None for d in dated)
        if 'source' in rs[0] and undated:
            warns.append(f'{f} {month}: {undated} of {len(last)} row(s) have no retrieval date in their source text')
        carried = sum('carried' in (r.get('source') or '').lower() for r in last)
        cover.append(dict(file=f, month=month, rows=len(last), values=n_vals, unsourced=len(missing),
                          retrieved=max((d for d in dated if d), default=None), undated=undated, carried=carried))
        # second-source cross-checks on every live row
        checks = [(c, rule[(f, c)]) for c in cols if (f, c) in rule and rule[(f, c)]['check']]
        if not checks or 'source' not in rs[0]:
            continue
        for r in rs:
            if 'reconstructed' in (r.get('source') or '').lower():
                continue
            d = retrieval_date(r.get('source'), today)
            if not d:
                continue
            for c, ru in checks:
                a = compared(ru['check'], r, c)
                if a is None:
                    continue
                b, when = off.value(ru['check'], r, c, d)
                if b is None:
                    continue
                ok = agree(a, b, num(ru['tolerance']), ru['note'])
                key = r.get('index') or r.get('key') or ''
                cross.append(dict(file=f, month=r['month'], key=key, column=c, check=ru['check'], value=round(a, 3),
                                  official=round(b, 3), official_at=when, retrieved=d.isoformat(), ok=ok))
                if not ok:
                    warns.append(f"{f} {r['month']} {key} `{c}`: {a:.3g} vs {ru['check']} {b:.3g} ({when}), beyond tolerance {ru['tolerance']}")
    # score logs: every latest reading needs source text
    for p in sorted(glob.glob(os.path.join(M, '*-score-log.csv'))):
        f = os.path.basename(p)
        rs = rows(p)
        if not rs:
            continue
        if 'source' not in rs[0]:
            fails.append(f'{f}: no `source` column')
            continue
        month, last = latest(rs)
        bad = [r for r in last if not (r.get('source') or '').strip()]
        if bad:
            fails.append(f'{f} {month}: {len(bad)} reading(s) without source text')
    if write_report:
        report(S, LED, cover, cross, fails, warns, today)
    return dict(fails=fails, warns=warns, cover=cover, cross=cross)


def report(S, LED, cover, cross, fails, warns, today):
    L = [f'# Provenance audit ({today.isoformat()})', '',
         'Written by `scripts/audit_provenance.py` on every refresh. Sources: `models/provenance/sources.csv`; '
         'one rule per input column: `models/provenance/ledger.csv`. A FAIL stops publishing.', '',
         f'**{len(fails)} fail(s), {len(warns)} warning(s).** {sum(c["values"] for c in cover)} latest-month input values in {len(cover)} files; '
         f'{sum(1 for x in cross if x["ok"])} of {len(cross)} second-source comparisons agree.', '']
    if fails:
        L += ['## Fails', ''] + [f'- {x}' for x in fails] + ['']
    L += ['## Latest month by file', '', '| File | Month | Rows | Values | Unsourced | Retrieved | Rows carried |', '|---|---|---|---|---|---|---|']
    L += [f"| {c['file']} | {c['month']} | {c['rows']} | {c['values']} | {c['unsourced']} | {c['retrieved'] or '—'} | {c['carried']} |" for c in cover]
    kinds = {}
    for r in LED:
        kinds[S.get(r['source_id'], {}).get('kind', '?')] = kinds.get(S.get(r['source_id'], {}).get('kind', '?'), 0) + 1
    L += ['', '## Ledger rules by source kind', '', ', '.join(f'{k}: {v}' for k, v in sorted(kinds.items(), key=lambda t: -t[1])),
          f"\n{sum(1 for r in LED if r['second_source_id'])} of {len(LED)} rules name a second source; "
          f"{sum(1 for r in LED if r['check'])} are cross-checked automatically.", '']
    L += ['## Second-source comparisons', '']
    if cross:
        L += ['| File | Month | Key | Input | Check | Value | Official | Official at | Retrieved | Agree |', '|---|---|---|---|---|---|---|---|---|---|']
        L += [f"| {x['file']} | {x['month']} | {x['key']} | {x['column']} | {x['check']} | {x['value']} | {x['official']} | {x['official_at']} | {x['retrieved']} | {'yes' if x['ok'] else '**no**'} |"
              for x in sorted(cross, key=lambda x: (x['file'], x['month'], x['key'], x['column']))[-120:]]
    else:
        L.append('None available yet.')
    L += ['', '## Warnings', ''] + ([f'- {x}' for x in warns] or ['None.']) + ['']
    L += ['## Sources', '', '| Id | Name | Publisher | Kind | URL | Automated |', '|---|---|---|---|---|---|']
    L += [f"| {s['source_id']} | {s['name']} | {s['publisher']} | {s['kind']} | {s['url']} | {s['automated']} |" for s in S.values()]
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    open(REPORT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def main():
    res = audit()
    for x in res['fails']:
        print('FAIL', x)
    for x in res['warns']:
        print('WARN', x)
    print(f"provenance: {len(res['fails'])} fail(s), {len(res['warns'])} warning(s); "
          f"{sum(1 for x in res['cross'] if x['ok'])}/{len(res['cross'])} second-source checks agree -> {os.path.relpath(REPORT, ROOT)}")
    sys.exit(1 if res['fails'] else 0)


if __name__ == '__main__':
    main()
