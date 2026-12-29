"""Paper portfolio (board upgrade D8): follow the bands with real funds, real costs and Indian tax. Not advice.

Three sleeves, each held through the cheapest direct-plan fund that tracks it (from data/funds.json, expense
ratios from data/fund-ter.csv, which scripts/fetch_ter.py builds from AMFI):
  equity  a Nifty 50 index fund or ETF        return: Nifty 50 TRI (models/nse-history/nifty50_monthly.csv)
  gold    a gold ETF or gold fund              return: gold in rupees (Nifty TRI / the Nifty-gold ratio, data/nifty_gold.json)
  debt    a liquid or overnight fund           return: RBI repo rate accrued monthly (models/nifty-inputs-monthly.csv
                                               from May 2021; before that RBI's published policy-rate changes, below)
Each sleeve's return is cut by its fund's expense ratio, a twelfth a month.

The rule (tranches): ₹10,000 goes in every month. The month-end Nifty 50 band sets the equity target and the gold
band the gold target; debt is the rest.
  equity  Strong buy 80% · Buy 70% · Accumulate 60% · Hold 50% · Trim 40% · Exit 30%
  gold    Strong buy 25% · Buy 20% · Accumulate 15% · Hold 10% · Trim 5% · Exit 0%
New money goes to the sleeves furthest below target. A sleeve more than 5 points off target is moved a third of the
way back each month (tranches), so a band change is acted on over about three months, not at once.

Tax (Indian rules from 23 Jul 2024, applied to every sale, first in first out; also on the final value as if sold):
  equity fund  12.5% on gains held over 12 months, above ₹1.25 lakh a financial year; 20% within 12 months
  debt fund    slab rate on all gains (30% + 4% cess = 31.2% assumed)
  gold fund    slab rate on all gains, as the brief specifies. Since Apr 2025 gold ETFs held over 12 months (gold
               funds over 24) pay 12.5% instead, so this overstates gold's tax for long holdings.
  Losses offset gains of the same kind in the same financial year; nothing is carried forward.

Benchmarks with the same ₹10,000 a month: a Nifty 50 SIP; a static 70:30 equity:debt mix and an 80:20 equity:gold
mix, each rebalanced every April (taxed the same way).

Back-test 2018-2026 uses the Nifty and gold scores rebuilt from the repo's inputs with today's weights (the weights
were set knowing this history, so the rule's edge is flattered). Live tracking starts January 2027:
`research/paper-portfolio/live.csv` gains one row per new month and past rows are never rewritten.

    python3 scripts/paper_portfolio.py           back-test -> research/paper-portfolio/README.md, backtest.json
    python3 scripts/paper_portfolio.py live      append any new month from 2027-01 to live.csv (state in live-state.json)
"""
import csv, datetime, importlib, json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, 'models')
OUT = os.path.join(ROOT, 'research', 'paper-portfolio')
LIVE, STATE = os.path.join(OUT, 'live.csv'), os.path.join(OUT, 'live-state.json')
LIVE_FROM = '2027-01'
SIP = 10000.0
EQ = {'Strong buy': 0.80, 'Buy': 0.70, 'Accumulate': 0.60, 'Hold': 0.50, 'Trim': 0.40, 'Exit': 0.30}
GD = {'Strong buy': 0.25, 'Buy': 0.20, 'Accumulate': 0.15, 'Hold': 0.10, 'Trim': 0.05, 'Exit': 0.0}
DRIFT, TRANCHE = 0.05, 1 / 3
LTCG, STCG, SLAB, EXEMPT = 0.125, 0.20, 0.312, 125000.0
# RBI repo rate changes before May 2021 (RBI monetary policy statements, https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx)
REPO_PATH = [('2017-08', 6.00), ('2018-06', 6.25), ('2018-08', 6.50), ('2019-02', 6.25), ('2019-04', 6.00), ('2019-06', 5.75),
             ('2019-08', 5.40), ('2019-10', 5.15), ('2020-03', 4.40), ('2020-05', 4.00)]
FALLBACK_TER = {'equity': 0.05, 'gold': 0.20, 'debt': 0.10}   # used only if data/fund-ter.csv is missing


def band(x):
    return ('Strong buy' if x <= 20 else 'Buy' if x <= 35 else 'Accumulate' if x <= 50
            else 'Hold' if x <= 65 else 'Trim' if x <= 80 else 'Exit')


def fy(month):
    y, m = int(month[:4]), int(month[5:7])
    return y if m >= 4 else y - 1


def months_between(a, b):
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])


# ------------------------------------------------------------------ data
def scores():
    """Month-end Nifty 50 and gold scores rebuilt from the inputs with the live engines."""
    sys.path.insert(0, MODELS)
    cwd = os.getcwd()
    os.chdir(MODELS)
    try:
        import pandas as pd
        out = {}
        for e, key in (('nifty', 'NIFTY50'), ('gold', 'GOLD')):
            m = importlib.import_module(f'{e}_oscillator')
            df = m.fill_derived(pd.read_csv(m.INPUTS, dtype={'month': str}))
            for _, r in df.iterrows():
                out.setdefault(r['month'], {})[key] = float(m.score_row(r.to_dict())['Oscillator'])
        return out
    finally:
        os.chdir(cwd)


def prices():
    """{month: {'equity': TRI, 'gold': gold INR (index), 'repo': %}}."""
    px = {}
    for r in csv.DictReader(open(os.path.join(MODELS, 'nse-history', 'nifty50_monthly.csv'))):
        if r['tri']:
            px.setdefault(r['period'], {})['equity'] = float(r['tri'])
    ng = json.load(open(os.path.join(ROOT, 'data', 'nifty_gold.json')))
    for m, ratio, *_ in ng['history']:
        if ratio and m in px and 'equity' in px[m]:
            px[m]['gold'] = px[m]['equity'] / ratio
    repo = {}
    for r in csv.DictReader(open(os.path.join(MODELS, 'nifty-inputs-monthly.csv'))):
        if r.get('repo'):
            repo[r['month']] = float(r['repo'])
    path_v, known = None, None
    for m in sorted(px):
        for start, v in REPO_PATH:
            if start <= m:
                path_v = v
        known = repo.get(m, known)
        px[m]['repo'] = known if known is not None else path_v
    return px


def fund_picks():
    """Cheapest direct-plan fund per sleeve: funds.json entries for the reading, expense ratio from fund-ter.csv."""
    funds = json.load(open(os.path.join(ROOT, 'data', 'funds.json')))
    ter_p = os.path.join(ROOT, 'data', 'fund-ter.csv')
    if not os.path.exists(ter_p):
        return {k: {'fund': None, 'ter': v, 'note': 'fallback: data/fund-ter.csv missing'} for k, v in FALLBACK_TER.items()}, None
    ter = {}
    month = None
    for r in csv.DictReader(open(ter_p)):
        try:
            ter[norm(r['scheme'])] = (float(r['direct_ter_pct']), r['scheme'], r['category'])
            month = r['month']
        except ValueError:
            pass
    want = {'equity': lambda f: f[3] == 'NIFTY50' and f[4] == 'name' and ('nifty 50' in f[0].lower()) and 'next' not in f[0].lower(),
            'gold': lambda f: f[3] == 'GOLD' and f[4] == 'name',
            'debt': lambda f: f[3] == 'FI_SHORT_1Y' and ('Liquid' in f[2] or 'Overnight' in f[2])}
    out = {}
    for k, ok in want.items():
        best = None
        for f in funds:
            if not ok(f):
                continue
            t = ter.get(norm(f[0]))
            if t and t[0] > 0 and (best is None or t[0] < best[0]):
                best = (t[0], f[0], f[1], t[2])
        out[k] = ({'fund': best[1], 'amc': best[2], 'category': best[3], 'ter': best[0]} if best else
                  {'fund': None, 'ter': FALLBACK_TER[k], 'note': 'no match in the TER file'})
    return out, month


def norm(s):
    s = s.lower().replace('&', 'and')
    for w in (' - direct plan', ' direct plan', ' direct', ' growth', ' option', ' plan', ' - ', '-', '(', ')', ',', '.'):
        s = s.replace(w, ' ')
    return ' '.join(s.split())


# ------------------------------------------------------------------ simulation
class Book:
    """Lots per sleeve, NAV per sleeve, realised tax by financial year."""

    def __init__(self, ter):
        self.ter, self.nav, self.lots, self.tax_paid, self.realised = ter, {k: 100.0 for k in ter}, {k: [] for k in ter}, 0.0, {}
        self.trades = 0

    def grow(self, m0, m1, px):
        a, b = px[m0], px[m1]
        self.nav['equity'] *= b['equity'] / a['equity'] * (1 - self.ter['equity'] / 1200)
        self.nav['gold'] *= b['gold'] / a['gold'] * (1 - self.ter['gold'] / 1200)
        self.nav['debt'] *= (1 + a['repo'] / 1200) * (1 - self.ter['debt'] / 1200)

    def value(self, k=None):
        ks = [k] if k else list(self.lots)
        return sum(self.nav[kk] * u for kk in ks for _, u, _ in self.lots[kk])

    def to_json(self):
        return {'ter': self.ter, 'nav': self.nav, 'lots': self.lots, 'tax_paid': self.tax_paid,
                'realised': {str(k): v for k, v in self.realised.items()}, 'trades': self.trades}

    @classmethod
    def from_json(cls, d):
        b = cls(d['ter'])
        b.nav, b.tax_paid, b.trades = d['nav'], d['tax_paid'], d['trades']
        b.lots = {k: [tuple(x) for x in v] for k, v in d['lots'].items()}
        b.realised = {int(k): v for k, v in d['realised'].items()}
        return b

    def buy(self, k, amount, month):
        if amount > 1:
            self.lots[k].append((month, amount / self.nav[k], self.nav[k]))
            self.trades += 1

    def gains_tax(self, k, gain, held, year, final=False):
        r = self.realised.setdefault(year, {'eq_lt': 0.0, 'eq_st': 0.0, 'slab': 0.0})
        if k == 'equity':
            key = 'eq_lt' if held > 12 else 'eq_st'
        else:
            key = 'slab'
        before = self._tax(r)
        r[key] += gain
        return self._tax(r) - before

    @staticmethod
    def _tax(r):
        return LTCG * max(0.0, r['eq_lt'] - EXEMPT) + STCG * max(0.0, r['eq_st']) + SLAB * max(0.0, r['slab'])

    def sell(self, k, amount, month):
        """Sell `amount` of sleeve k FIFO; returns cash after tax."""
        left, tax = amount / self.nav[k], 0.0
        while left > 1e-9 and self.lots[k]:
            m0, u, cost = self.lots[k][0]
            take = min(u, left)
            tax += self.gains_tax(k, take * (self.nav[k] - cost), months_between(m0, month), fy(month))
            left -= take
            if take >= u - 1e-12:
                self.lots[k].pop(0)
            else:
                self.lots[k][0] = (m0, u - take, cost)
        self.tax_paid += tax
        self.trades += 1
        return amount - tax

    def liquidate_value(self, month):
        """Value after the tax due if everything were sold this month (a copy; the book is unchanged)."""
        import copy
        b = copy.deepcopy(self)
        cash = sum(b.sell(k, b.value(k), month) for k in list(b.lots) if b.value(k) > 0)
        return cash


def step(book, month, targets, cash_in):
    """Invest new money and move drifted sleeves a tranche of the way to target."""
    total = book.value() + cash_in
    gaps = {k: targets[k] * total - book.value(k) for k in targets}
    # new money to the sleeves below target, in proportion to how far below they are
    under = {k: g for k, g in gaps.items() if g > 0}
    s = sum(under.values())
    for k, g in under.items():
        book.buy(k, cash_in * g / s, month)
    if not under:
        for k in targets:
            book.buy(k, cash_in * targets[k], month)
    # tranches for drift beyond the band
    total = book.value()
    cash = 0.0
    for k in targets:
        g = targets[k] * total - book.value(k)
        if g < -DRIFT * total:
            cash += book.sell(k, -g * TRANCHE, month)
    if cash > 0:
        total = book.value() + cash
        need = {k: max(0.0, targets[k] * total - book.value(k)) for k in targets}
        s = sum(need.values())
        for k in targets:
            if s > 0:
                book.buy(k, cash * need[k] / s, month)


def run(px, sc, ter, start, end, strategy):
    ms = [m for m in sorted(px) if start <= m <= end and all(x in px[m] for x in ('equity', 'gold', 'repo'))]
    book = Book(ter)
    path, flows = [], []
    for i, m in enumerate(ms):
        if i:
            book.grow(ms[i - 1], m, px)
        if strategy == 'rule':
            e, g = EQ[band(sc[m]['NIFTY50'])], GD[band(sc[m]['GOLD'])]
            tg = {'equity': e, 'gold': g, 'debt': round(1 - e - g, 4)}
            step(book, m, tg, SIP)
        else:
            tg = {'nifty_sip': {'equity': 1, 'gold': 0, 'debt': 0}, '70_30': {'equity': 0.7, 'gold': 0, 'debt': 0.3},
                  '80_20_gold': {'equity': 0.8, 'gold': 0.2, 'debt': 0}}[strategy]
            for k, w in tg.items():
                book.buy(k, SIP * w, m)
            if m[5:7] == '04' and strategy != 'nifty_sip':      # yearly rebalance in April
                total = book.value()
                cash = sum(book.sell(k, book.value(k) - tg[k] * total, m) for k in tg if book.value(k) > tg[k] * total + 1)
                under = {k: tg[k] * total - book.value(k) for k in tg if book.value(k) < tg[k] * total}
                s = sum(under.values())
                for k, v in under.items():
                    book.buy(k, cash * v / s, m)
        flows.append((m, -SIP))
        path.append((m, book.value(), {k: book.value(k) for k in book.lots}))
    end_m = ms[-1]
    post = book.liquidate_value(end_m)
    return {'months': len(ms), 'from': ms[0], 'to': end_m, 'invested': SIP * len(ms), 'value': round(book.value()),
            'post_tax': round(post), 'tax_paid': round(book.tax_paid), 'trades': book.trades,
            'xirr_pre': xirr(flows, end_m, book.value()), 'xirr_post': xirr(flows, end_m, post),
            'max_dd': max_dd(path, flows), 'end_mix': {k: round(v / max(1, book.value()) * 100) for k, v in path[-1][2].items()},
            'path': [(m, round(v)) for m, v, _ in path]}


def xirr(flows, end, final):
    cf = flows + [(end, final)]
    t = [months_between(cf[0][0], m) / 12 for m, _ in cf]
    lo, hi = -0.9, 1.0
    f = lambda r: sum(c / (1 + r) ** tt for (_, c), tt in zip(cf, t))
    for _ in range(100):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return round(100 * mid, 1)


def max_dd(path, flows):
    """Largest fall of a unit value that strips out the monthly contributions (time-weighted)."""
    unit, peak, worst, prev = 1.0, 1.0, 0.0, None
    for (m, v, _), (_, c) in zip(path, flows):
        if prev is not None and prev > 0:
            unit *= (v + c) / prev if v + c > 0 else 1      # value before this month's contribution vs last month
            peak = max(peak, unit)
            worst = min(worst, unit / peak - 1)
        prev = v
    return round(100 * worst, 1)


# ------------------------------------------------------------------ outputs
def backtest():
    os.makedirs(OUT, exist_ok=True)
    px, sc = prices(), scores()
    picks, ter_month = fund_picks()
    ter = {k: v['ter'] for k, v in picks.items()}
    start = max('2018-01', min(m for m in sc if 'NIFTY50' in sc[m] and 'GOLD' in sc[m]))
    end = max(m for m in px if 'gold' in px[m] and m in sc)
    res = {k: run(px, sc, ter, start, end, k) for k in ('rule', 'nifty_sip', '70_30', '80_20_gold')}
    json.dump({'about': 'Paper portfolio back-test (board upgrade D8). Not investment advice.', 'picks': picks,
               'ter_month': ter_month, 'results': res}, open(os.path.join(OUT, 'backtest.json'), 'w'), indent=1)
    names = {'rule': 'Board rule (bands, tranches)', 'nifty_sip': 'Nifty 50 SIP', '70_30': '70:30 equity:debt, yearly rebalance',
             '80_20_gold': '80:20 equity:gold, yearly rebalance'}
    L = ['# Paper portfolio: following the bands with real funds, costs and tax', '',
         'Board upgrade D8. Rules, data and tax treatment: `scripts/paper_portfolio.py`. Not investment advice: a paper '
         'exercise to see whether acting on the bands would have paid after costs and tax.', '',
         '## Funds used (cheapest direct plan per sleeve)', '',
         f'Expense ratios: AMFI, {ter_month or "fallback values"} (`data/fund-ter.csv`, from `scripts/fetch_ter.py`).', '',
         '| Sleeve | Fund | Expense ratio |', '|---|---|---|']
    for k, v in picks.items():
        L.append(f"| {k} | {v.get('fund') or '(' + v.get('note', '') + ')'} | {v['ter']:.2f}% |")
    r0 = res['rule']
    L += ['', f"## Back-test, {r0['from']} to {r0['to']} (₹10,000 a month, {r0['months']} months, ₹{r0['invested'] / 1e5:.1f} lakh invested)", '',
          '| Strategy | Value | After tax if sold | XIRR before tax | XIRR after tax | Tax paid on the way | Worst fall | Trades | Mix at the end (equity / gold / debt) |',
          '|---|---|---|---|---|---|---|---|---|']
    for k, r in res.items():
        mix = r['end_mix']
        L.append(f"| {names[k]} | ₹{r['value'] / 1e5:.2f} L | ₹{r['post_tax'] / 1e5:.2f} L | {r['xirr_pre']}% | {r['xirr_post']}% | "
                 f"₹{r['tax_paid']:,} | {r['max_dd']}% | {r['trades']} | {mix.get('equity', 0)} / {mix.get('gold', 0)} / {mix.get('debt', 0)} |")
    L += ['', '**Read with care.** The scores for 2018-2026 are rebuilt with weights chosen in 2026, knowing this history, '
          'and the window holds one big fall (2020). Debt is a liquid-fund proxy at the repo rate. Gold tax is the '
          'brief\'s slab-rate rule, harsher than current law for long holdings. The live record below is the honest test.', '',
          '## Live record from January 2027', '',
          '`research/paper-portfolio/live.csv` gains one row per month once that month\'s scores exist (run by the daily '
          'Action); rows already written are never changed.', '']
    open(os.path.join(OUT, 'README.md'), 'w').write('\n'.join(L))
    print('\n'.join(L[8:20]))
    return res


LIVE_COLS = ['month', 'nifty_score', 'nifty_band', 'gold_score', 'gold_band', 'target_equity', 'target_gold', 'target_debt',
             'value', 'equity', 'gold', 'debt', 'invested', 'tax_paid', 'trades', 'written_at']


def live(today=None):
    """Append months from LIVE_FROM that are not yet in live.csv. Past rows are never rewritten."""
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(LIVE):
        with open(LIVE, 'w', newline='') as f:
            csv.writer(f, lineterminator='\n').writerow(LIVE_COLS)
    rows = list(csv.DictReader(open(LIVE)))
    done = rows[-1]['month'] if rows else None
    px, sc = prices(), scores()
    ready = [m for m in sorted(sc) if m >= LIVE_FROM and (done is None or m > done) and 'NIFTY50' in sc[m] and 'GOLD' in sc[m]
             and m in px and all(x in px[m] for x in ('equity', 'gold', 'repo'))]
    if not ready:
        print(f'paper portfolio: nothing new (live from {LIVE_FROM}; last row {done or "none"})')
        return 0
    if os.path.exists(STATE):
        st = json.load(open(STATE))
        book = Book.from_json(st['book'])
        last_m, invested = st['month'], st['invested']
    else:
        picks, _ = fund_picks()
        book, last_m, invested = Book({k: v['ter'] for k, v in picks.items()}), None, 0.0
    stamp = (today or datetime.datetime.utcnow()).strftime('%Y-%m-%dT%H:%MZ')
    with open(LIVE, 'a', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        for m in ready:
            if last_m:
                book.grow(last_m, m, px)
            e, g = EQ[band(sc[m]['NIFTY50'])], GD[band(sc[m]['GOLD'])]
            tg = {'equity': e, 'gold': g, 'debt': round(1 - e - g, 4)}
            step(book, m, tg, SIP)
            invested += SIP
            w.writerow([m, round(sc[m]['NIFTY50'], 1), band(sc[m]['NIFTY50']), round(sc[m]['GOLD'], 1), band(sc[m]['GOLD']),
                        e, g, tg['debt'], round(book.value()), round(book.value('equity')), round(book.value('gold')),
                        round(book.value('debt')), round(invested), round(book.tax_paid), book.trades, stamp])
            last_m = m
    json.dump({'about': 'Paper portfolio state after the last live.csv row (scripts/paper_portfolio.py live).',
               'month': last_m, 'invested': invested, 'book': book.to_json()}, open(STATE, 'w'), indent=1)
    print(f'paper portfolio: appended {len(ready)} month(s), through {last_m}')
    return len(ready)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'live':
        live()
    else:
        backtest()
