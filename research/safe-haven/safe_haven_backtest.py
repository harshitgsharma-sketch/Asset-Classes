"""Safe-haven back-test: which diversifier actually helped a Nifty 50 investor compound?

Idea from Universa Investments / Mark Spitznagel (see knowledge/universa-spitznagel-tail-hedging.md):
judge a "safe haven" by what it does to the WHOLE portfolio's compound growth (CAGR), not by
its own return or by how much it cuts volatility.

Data (monthly, Jan 2005 -> Nov 2026, INR, pre-tax, no costs):
  Nifty 50      models/nse-history/tri_large.csv (total return index)
  Midcap/Small  models/nse-history/tri_mid.csv, tri_small.csv (volatility-tax table only)
  Gold (INR)    data/nifty_gold.json: Nifty TRI / (Nifty TRI : gold ratio)
  10y G-sec     modelled total return from the 10y yield: carry - duration x change + convexity.
                Yield: IMF INTGSBINM193N to Nov 2011, OECD INDIRLTLT01STM after (FRED, monthly averages).
  Gold (handicapped) gold's monthly moves with its average return cut to cash's (gold_h).
  Cash          India call-money rate IRSTCI01INM156N (FRED), earned monthly: a liquid-fund proxy.

Usage: python3 research/safe-haven/safe_haven_backtest.py   (stdlib only)
Writes research/safe-haven/results/safe_haven.json and prints markdown tables.
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
START, END = '2005-01', '2026-11'
DURATION, CONVEXITY = 7.0, 60.0  # constant-maturity 10y G-sec approximation


def month_range(a, b):
    y, m = map(int, a.split('-'))
    out = []
    while f'{y:04d}-{m:02d}' <= b:
        out.append(f'{y:04d}-{m:02d}')
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def read_tri(name):
    with open(os.path.join(ROOT, 'models', 'nse-history', name)) as f:
        return {r['Date'][:7]: float(r['Total Returns Index']) for r in csv.DictReader(f) if r['Total Returns Index']}


def read_fred(name):
    with open(os.path.join(HERE, 'data', name)) as f:
        rows = list(csv.reader(f))[1:]
    return {d[:7]: float(v) for d, v in rows if v not in ('', '.')}


def load():
    months = month_range(START, END)
    nifty = read_tri('tri_large.csv')
    mid, small = read_tri('tri_mid.csv'), read_tri('tri_small.csv')
    with open(os.path.join(ROOT, 'data', 'nifty_gold.json')) as f:
        ratio = {h[0]: h[1] for h in json.load(f)['history']}
    gold = {m: nifty[m] / ratio[m] for m in months if m in nifty and m in ratio}
    imf, oecd = read_fred('INTGSBINM193N.csv'), read_fred('INDIRLTLT01STM.csv')
    gsec_y = {m: (imf[m] if m < '2011-12' else oecd[m]) for m in months}
    call = read_fred('IRSTCI01INM156N.csv')

    rets = {k: [] for k in ('nifty', 'gold', 'gsec', 'cash', 'mid', 'small')}
    used = []
    for p, m in zip(months, months[1:]):
        if not all(p in s and m in s for s in (nifty, gold)):
            continue
        used.append(m)
        rets['nifty'].append(nifty[m] / nifty[p] - 1)
        rets['gold'].append(gold[m] / gold[p] - 1)
        dy = (gsec_y[m] - gsec_y[p]) / 100
        rets['gsec'].append(gsec_y[p] / 1200 - DURATION * dy + 0.5 * CONVEXITY * dy * dy)
        rets['cash'].append(call[p] / 1200)
        rets['mid'].append(mid[m] / mid[p] - 1 if p in mid and m in mid else None)
        rets['small'].append(small[m] / small[p] - 1 if p in small and m in small else None)
    # Handicapped gold: same month-to-month moves, but its average return cut to cash's.
    # Tests whether gold helped through crash timing (Spitznagel's point) or just by outperforming.
    gap = sum(rets['gold']) / len(used) - sum(rets['cash']) / len(used)
    rets['gold_h'] = [x - gap for x in rets['gold']]
    return used, rets


def stats(r):
    r = [x for x in r if x is not None]
    n = len(r)
    growth = math.prod(1 + x for x in r)
    cagr = growth ** (12 / n) - 1
    mean = sum(r) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in r) / (n - 1))
    arith = (1 + mean) ** 12 - 1
    peak, val, mdd = 1.0, 1.0, 0.0
    for x in r:
        val *= 1 + x
        peak = max(peak, val)
        mdd = min(mdd, val / peak - 1)
    return {'cagr': cagr, 'arith': arith, 'vol': sd * math.sqrt(12), 'vol_tax': arith - cagr, 'max_dd': mdd, 'months': n}


def portfolio(months, rets, weights, rebalance_month='01'):
    """Monthly returns of a fixed-weight mix, rebalanced every January."""
    w = dict(weights)
    out = []
    for i, m in enumerate(months):
        if m[5:] == rebalance_month and i > 0:
            w = dict(weights)
        total = sum(w.values())
        r = sum(w[k] / total * rets[k][i] for k in w)
        out.append(r)
        w = {k: w[k] / total * (1 + rets[k][i]) for k in w}
    return out


def crashes(months, r, threshold=-0.15):
    """Nifty peak-to-trough episodes (month-end TRI) deeper than the threshold."""
    val, peak, peak_m = 1.0, 1.0, None
    episodes, cur = [], None
    for m, x in zip(months, r):
        val *= 1 + x
        if val >= peak:
            if cur and cur['dd'] <= threshold:
                episodes.append(cur)
            peak, peak_m, cur = val, m, None
        else:
            dd = val / peak - 1
            if cur is None or dd < cur['dd']:
                cur = {'peak': peak_m, 'trough': m, 'dd': dd}
    if cur and cur['dd'] <= threshold:
        cur['open'] = True
        episodes.append(cur)
    return episodes


def window(months, r, a, b):
    """Compound return over the months after `a` up to and including `b`."""
    i, j = months.index(a) + 1 if a in months else 0, months.index(b)
    return math.prod(1 + x for x in r[i:j + 1]) - 1


def rolling_beat(months, r, base, years=5):
    n = years * 12
    wins = tot = 0
    for i in range(len(months) - n + 1):
        a = math.prod(1 + x for x in r[i:i + n])
        b = math.prod(1 + x for x in base[i:i + n])
        tot += 1
        wins += a > b
    return wins / tot if tot else None


def main():
    months, rets = load()
    out = {'period': [months[0], months[-1]], 'assets': {}, 'crashes': [], 'mixes': []}

    for k in ('nifty', 'mid', 'small', 'gold', 'gold_h', 'gsec', 'cash'):
        out['assets'][k] = stats(rets[k])

    eps = crashes(months, rets['nifty'])
    for e in eps:
        row = dict(e)
        for k in ('nifty', 'gold', 'gold_h', 'gsec', 'cash'):
            row[k] = window(months, rets[k], e['peak'], e['trough'])
        out['crashes'].append(row)

    mixes = [('Nifty 100', {'nifty': 1.0})]
    for x in ('gold', 'gold_h', 'gsec', 'cash'):
        for w in (0.1, 0.2, 0.3):
            mixes.append((f'Nifty {int(100 - w * 100)} / {x} {int(w * 100)}', {'nifty': 1 - w, x: w}))
    mixes.append(('Nifty 80 / gold 10 / gsec 10', {'nifty': 0.8, 'gold': 0.1, 'gsec': 0.1}))
    mixes.append(('Nifty 70 / gold 15 / gsec 15', {'nifty': 0.7, 'gold': 0.15, 'gsec': 0.15}))
    base = portfolio(months, rets, {'nifty': 1.0})
    for name, wts in mixes:
        r = portfolio(months, rets, wts)
        s = stats(r)
        s['name'] = name
        s['crash_returns'] = [window(months, r, e['peak'], e['trough']) for e in eps]
        s['beat_nifty_5y'] = rolling_beat(months, r, base)
        out['mixes'].append(s)

    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    with open(os.path.join(HERE, 'results', 'safe_haven.json'), 'w') as f:
        json.dump(out, f, indent=1)

    pct = lambda x: f'{x * 100:+.1f}%' if x is not None else 'n/a'
    print(f"Period {months[0]} to {months[-1]} ({len(months)} months)\n")
    print('| Asset | Avg yearly return | CAGR | Volatility tax | Volatility | Max drawdown |')
    print('|---|---|---|---|---|---|')
    for k, s in out['assets'].items():
        print(f"| {k} | {pct(s['arith'])} | {pct(s['cagr'])} | {s['vol_tax'] * 100:.1f} pp | {s['vol'] * 100:.1f}% | {pct(s['max_dd'])} |")
    print('\n| Nifty crash (peak → trough) | Nifty | Gold | Gold at cash return | 10y G-sec | Cash |')
    print('|---|---|---|---|---|---|')
    for c in out['crashes']:
        tag = ' (still open)' if c.get('open') else ''
        print(f"| {c['peak']} → {c['trough']}{tag} | {pct(c['nifty'])} | {pct(c['gold'])} | {pct(c['gold_h'])} | {pct(c['gsec'])} | {pct(c['cash'])} |")
    print('\n| Mix (rebalanced each Jan) | CAGR | vs Nifty | Volatility | Max drawdown | Beat Nifty over 5y |')
    print('|---|---|---|---|---|---|')
    b = out['mixes'][0]['cagr']
    for s in out['mixes']:
        print(f"| {s['name']} | {pct(s['cagr'])} | {(s['cagr'] - b) * 100:+.2f} pp | {s['vol'] * 100:.1f}% | {pct(s['max_dd'])} | {s['beat_nifty_5y'] * 100:.0f}% |")
    print('\n| Mix: return in each crash | ' + ' | '.join(c['peak'] for c in out['crashes']) + ' |')
    print('|---|' + '---|' * len(out['crashes']))
    for s in out['mixes']:
        print(f"| {s['name']} | " + ' | '.join(pct(x) for x in s['crash_returns']) + ' |')


if __name__ == '__main__':
    main()
