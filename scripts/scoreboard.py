"""Monthly scoreboard for the 2027 pre-registration (enhancement #1): the board against doing nothing, on the terms
fixed in research/preregistration-2027/README.md before the year started.

Reads only append-only records, never rebuilt scores:
  data/forecast-ledger.json            each month's frozen readings (score, band, price), graded at 12 and 36 months
  research/paper-portfolio/live.csv    the paper portfolio that follows the bands, from Jan 2027
  research/challengers/ledger.csv      the challenger contest
and compares them with doing nothing: holding every reading equally (H1, H2) and plain mixes with the same money on the
same dates (H3). Until a cohort is 12 months old its returns are marked to today's price and labelled interim: an
interim number is not a grade.

    python3 scripts/scoreboard.py   -> research/preregistration-2027/scoreboard.md and scoreboard.json
Runs daily in the refresh Action after the paper portfolio; display only.
"""
import csv, datetime, json, os, sys
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
D = os.path.join(ROOT, 'data')
OUT = os.path.join(ROOT, 'research', 'preregistration-2027')
TEST_FROM, TEST_TO = '2027-01', '2027-12'
CHEAP, RICH = 35, 65
MIN_N = 8


def rank_corr(s, r):
    s, r = pd.Series(s, dtype=float), pd.Series(r, dtype=float)
    if len(s) < MIN_N or s.nunique() < 2 or r.nunique() < 2:
        return None
    return round(float(s.rank().corr(r.rank())), 3)


def med(v):
    return round(float(np.median(v)), 4) if len(v) else None


def cohorts(ledger, px):
    """One row per cohort: graded 12-month returns where due, else marked to today's price (interim)."""
    out = []
    for c in ledger.get('cohorts', []):
        rows = []
        for e in c['entries']:
            if 'ret12' in e:
                rows.append((e, e['ret12'], True))
            elif e.get('price') and e['id'] in px:
                rows.append((e, px[e['id']][0] / e['price'] - 1, False))
        if not rows:
            out.append({'month': c['month'], 'n': 0}); continue
        graded = all(g for *_, g in rows)
        sc = [e['score'] for e, *_ in rows]; rt = [r for _, r, _ in rows]
        sec = [(e['score'], r) for e, r, _ in rows if e['id'].startswith('SEC_')]
        cheap = [r for e, r, _ in rows if e['score'] <= CHEAP]; rich = [r for e, r, _ in rows if e['score'] > RICH]
        row = {'month': c['month'], 'frozen': c['frozen'], 'n': len(rows), 'graded': graded,
               'in_test': TEST_FROM <= c['month'] <= TEST_TO,
               'rank_corr': rank_corr(sc, rt), 'rank_corr_sectors': rank_corr([a for a, _ in sec], [b for _, b in sec]),
               'n_cheap': len(cheap), 'n_rich': len(rich), 'med_cheap': med(cheap), 'med_rich': med(rich), 'med_all': med(rt)}
        row['gap'] = None if row['med_cheap'] is None or row['med_rich'] is None else round(row['med_cheap'] - row['med_rich'], 4)
        pr = [(e['p_fall10_12m'], float(r < -0.10)) for e, r, g in rows if g and 'p_fall10_12m' in e]
        if graded and pr:
            base = float(np.mean([y for _, y in pr]))
            row['brier'] = round(float(np.mean([(p - y) ** 2 for p, y in pr])), 4)
            row['brier_base'] = round(float(np.mean([(base - y) ** 2 for _, y in pr])), 4)
        out.append(row)
    return out


def portfolio():
    """Board rule (live record) against do-nothing mixes with the same money on the same dates."""
    import paper_portfolio as pp
    if not os.path.exists(pp.LIVE):
        return None
    live = list(csv.DictReader(open(pp.LIVE)))
    if not live:
        return None
    months = [r['month'] for r in live]
    end = months[-1]
    flows = [(m, -pp.SIP) for m in months]
    st = json.load(open(pp.STATE))
    book = pp.Book.from_json(st['book'])
    value = float(live[-1]['value'])
    board = {'value': round(value), 'post_tax': round(book.liquidate_value(end)), 'invested': round(float(live[-1]['invested'])),
             'xirr_pre': pp.xirr(flows, end, value), 'xirr_post': pp.xirr(flows, end, book.liquidate_value(end)),
             'max_dd': pp.max_dd([(r['month'], float(r['value']), None) for r in live], flows),
             'tax_paid': round(float(live[-1]['tax_paid'])), 'trades': int(live[-1]['trades'])}
    px = pp.prices()
    ter = {k: v['ter'] for k, v in pp.fund_picks()[0].items()}
    out = {'from': months[0], 'to': end, 'months': len(months), 'board': board}
    for k in ('70_30', 'nifty_sip', '80_20_gold'):
        r = pp.run(px, {}, ter, months[0], end, k)
        out[k] = {x: r[x] for x in ('value', 'post_tax', 'invested', 'xirr_pre', 'xirr_post', 'max_dd', 'tax_paid', 'trades')}
        out[k]['months'] = r['months']
    return out


def challenger_ledger():
    p = os.path.join(ROOT, 'research', 'challengers', 'ledger.csv')
    if not os.path.exists(p):
        return None
    rows = list(csv.DictReader(open(p)))
    return {'rows': len(rows), 'months': sorted({r['month'] for r in rows}), 'readings': len({r['reading'] for r in rows})}


def pct(x, d=1):
    return '–' if x is None else f'{x * 100:+.{d}f}%'


def verdicts(cs, port, today):
    test = [c for c in cs if c.get('in_test') and c.get('n')]
    graded = [c for c in test if c.get('graded')]
    v = {}
    if len(graded) < 12:
        v['H1'] = v['H2'] = v['H4'] = f'waiting: {len(graded)} of 12 cohorts graded (first due Jan 2028)'
    else:
        rc = [c['rank_corr'] for c in graded if c['rank_corr'] is not None]
        m = float(np.median(rc)) if rc else None
        v['H1'] = ('PASS' if m is not None and m <= -0.10 and sum(x < 0 for x in rc) >= 8 else
                   'FAIL' if m is None or m >= 0 else 'NEITHER') + f' (median {m:+.2f}, negative in {sum(x < 0 for x in rc)} of {len(rc)})'
        gaps = [c['gap'] for c in graded if c['gap'] is not None]
        pg = float(np.median(gaps)) if gaps else None
        v['H2'] = ('PASS' if pg is not None and pg > 0 and sum(g > 0 for g in gaps) >= 8 else
                   'FAIL' if pg is None or pg <= 0 else 'NEITHER') + f' (median gap {pct(pg)}, positive in {sum(g > 0 for g in gaps)} of {len(gaps)})'
        b = [c for c in graded if 'brier' in c]
        if b:
            s, sb = float(np.mean([c['brier'] for c in b])), float(np.mean([c['brier_base'] for c in b]))
            v['H4'] = ('PASS' if s < sb else 'FAIL') + f' (Brier {s:.3f} vs base rate {sb:.3f})'
        else:
            v['H4'] = 'no stated odds graded'
    if not port:
        v['H3'] = 'waiting: the paper portfolio starts with the January 2027 scores'
    else:
        b, n = port['board'], port['70_30']
        tag = 'judged after Dec 2029' if port['to'] < '2029-12' else (
            'PASS' if b['xirr_post'] >= n['xirr_post'] and b['max_dd'] > n['max_dd'] else
            'FAIL' if b['xirr_post'] < n['xirr_post'] - 1 else 'NEITHER')
        v['H3'] = f"{tag}; after {port['months']} months: board {b['xirr_post']:+.1f}%/yr after tax vs 70:30 {n['xirr_post']:+.1f}%/yr"
    v['H5'] = 'contest from Dec 2028 (24 ledger months)'
    return v


def report(today, freeze, cs, port, chl, v):
    L = ['# Scoreboard: the 2027 live test against doing nothing', '',
         f'Updated {today}. The claims and their pass/fail lines were fixed before 2027 began: '
         '[pre-registration](README.md). Built by [`scripts/scoreboard.py`](../../scripts/scoreboard.py) from '
         'append-only records only. **Interim numbers are not grades.**', '']
    if freeze is None:
        L += ['**Rules:** no manifest yet.', '']
    else:
        ok = not freeze['unexplained'] and not freeze['hypotheses_changed']
        ch = freeze['changed'] + freeze['added'] + freeze['removed']
        L += [f"**Rules:** {'unchanged since the freeze' if not ch else f'{len(ch)} changed, each with an amendment' if ok else 'CHANGED WITHOUT AN AMENDMENT: ' + ', '.join(freeze['unexplained'])}"
              f" · amendments logged: {freeze['amendments']}"
              f"{' · **hypotheses edited after the freeze**' if freeze['hypotheses_changed'] else ''}", '']
    L += ['## Verdicts so far', '', '| Claim | Status |', '|---|---|'] + [f'| {k} | {s} |' for k, s in v.items()]
    L += ['', '## H3. Following the bands vs doing nothing (paper portfolio, ₹10,000 a month)', '']
    if not port:
        L += ['Starts with the January 2027 scores. Nothing to show yet.', '']
    else:
        L += [f"{port['from']} to {port['to']}, {port['months']} months. Same money, same dates, same funds and tax rules.", '',
              '| Strategy | Value | After tax if sold | XIRR before tax | XIRR after tax | Worst fall | Tax paid | Trades |',
              '|---|---|---|---|---|---|---|---|']
        names = {'board': 'Board rule (bands)', '70_30': '70:30 equity:debt (the do-nothing to beat)', 'nifty_sip': 'Nifty 50 SIP',
                 '80_20_gold': '80:20 equity:gold'}
        for k, nm in names.items():
            x = port[k]
            L.append(f"| {nm} | ₹{x['value']:,} | ₹{x['post_tax']:,} | {x['xirr_pre']:+.1f}% | {x['xirr_post']:+.1f}% | "
                     f"{x['max_dd']:.1f}% | ₹{x['tax_paid']:,} | {x['trades']} |")
        L.append('')
    L += ['## H1, H2, H4. Each month\'s frozen readings vs holding them all equally', '',
          f'Cohorts from `data/forecast-ledger.json`. Cheap = frozen at {CHEAP} or below; rich = above {RICH}; all = '
          'every reading in the cohort held equally (doing nothing). Returns are 12-month once graded, else to today '
          '(interim). Rank correlation: negative means lower scores did better, as the board claims.', '',
          '| Cohort | Part of the test? | Readings | Status | Rank corr. (all) | Rank corr. (Indian sectors) | Cheap median | Rich median | All median (do nothing) | Cheap minus rich |',
          '|---|---|---|---|---|---|---|---|---|---|']
    for c in cs:
        if not c.get('n'):
            L.append(f"| {c['month']} | {'yes' if TEST_FROM <= c['month'] <= TEST_TO else 'no'} | 0 | no prices | | | | | | |"); continue
        rc = lambda x: '–' if x is None else f'{x:+.2f}'
        L.append(f"| {c['month']} | {'yes' if c['in_test'] else 'no, dry run'} | {c['n']} | {'graded (12 m)' if c['graded'] else 'interim'} | "
                 f"{rc(c['rank_corr'])} | {rc(c['rank_corr_sectors'])} | {pct(c['med_cheap'])} ({c['n_cheap']}) | "
                 f"{pct(c['med_rich'])} ({c['n_rich']}) | {pct(c['med_all'])} | {pct(c['gap'])} |")
    L += ['', 'Cohorts before 2027 are shown as a dry run of the scoreboard itself; they are not part of the test.', '',
          '## H5. Challenger contest', '',
          ('No ledger yet.' if not chl else
           f"`research/challengers/ledger.csv`: {chl['rows']} rows, {chl['readings']} readings, months {', '.join(chl['months'])}. "
           'Graded from December 2028.'), '']
    return '\n'.join(L)


def main(today=None):
    today = today or datetime.date.today().isoformat()
    import preregister
    freeze = preregister.check() if os.path.exists(preregister.MANIFEST) else None
    ledger = json.load(open(os.path.join(D, 'forecast-ledger.json')))
    sig = json.load(open(os.path.join(D, 'signals.json')))
    pp_ = os.path.join(D, 'parabolic.json')
    para = json.load(open(pp_)) if os.path.exists(pp_) else {}
    import build_lab
    cs = cohorts(ledger, build_lab.price_now(sig, para))
    port = portfolio()
    chl = challenger_ledger()
    v = verdicts(cs, port, today)
    os.makedirs(OUT, exist_ok=True)
    json.dump({'about': 'Scoreboard for the 2027 pre-registration (scripts/scoreboard.py). Display only.', 'updated': today,
               'freeze': freeze, 'verdicts': v, 'portfolio': port, 'cohorts': cs, 'challenger_ledger': chl},
              open(os.path.join(OUT, 'scoreboard.json'), 'w'), indent=1)
    open(os.path.join(OUT, 'scoreboard.md'), 'w').write(report(today, freeze, cs, port, chl, v))
    print('scoreboard written', v)


if __name__ == '__main__':
    main()
