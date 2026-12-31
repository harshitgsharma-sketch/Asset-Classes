"""Do-nothing benchmark series for My portfolio's "Your return vs a do-nothing mix" card.

Writes data/benchmark.json: month-end index levels (each 100 at the start) for the three
building blocks of a plain, rebalance-once-a-year mix:
  equity  Nifty 50 total return index      models/nse-history/tri_large.csv (NSE)
  gold    gold in INR                       Nifty TRI / Nifty-to-gold ratio (data/nifty_gold.json)
  debt    10-yr G-sec total return, modelled from the yield: carry - duration x change
          + convexity (duration 7, convexity 60). Yield: IMF INTGSBINM193N to Nov 2011,
          OECD INDIRLTLT01STM after (FRED; research/safe-haven/data). The last known yield is
          carried forward for months the FRED files do not reach yet (flagged in the output).
Same method as research/safe-haven/safe_haven_backtest.py. Pre-tax, no costs.
The browser does the rest (cash flows, rebalancing, XIRR); no holdings ever leave the browser.
Standard library only. Run at the end of scripts/build_signals.py.
"""
import csv, datetime, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'benchmark.json')
FRED = os.path.join(ROOT, 'research', 'safe-haven', 'data')
DURATION, CONVEXITY = 7.0, 60.0


def read_fred(name):
    with open(os.path.join(FRED, name)) as f:
        rows = list(csv.reader(f))[1:]
    return {d[:7]: float(v) for d, v in rows if v not in ('', '.')}


def main():
    with open(os.path.join(ROOT, 'models', 'nse-history', 'tri_large.csv')) as f:
        tri = {r['Date'][:7]: float(r['Total Returns Index']) for r in csv.DictReader(f) if r['Total Returns Index']}
    with open(os.path.join(ROOT, 'data', 'nifty_gold.json')) as f:
        ratio = {h[0]: h[1] for h in json.load(f)['history']}
    months = sorted(m for m in tri if m in ratio)
    imf, oecd = read_fred('INTGSBINM193N.csv'), read_fred('INDIRLTLT01STM.csv')
    ys, last, carried = {}, None, []
    for m in months:
        y = imf.get(m) if m < '2011-12' else oecd.get(m)
        if y is None:
            y = last
            carried.append(m)
        ys[m] = last = y
    eq, au, dt = [100.0], [100.0], [100.0]
    for p, m in zip(months, months[1:]):
        eq.append(eq[-1] * tri[m] / tri[p])
        au.append(au[-1] * (tri[m] / ratio[m]) / (tri[p] / ratio[p]))
        dy = (ys[m] - ys[p]) / 100
        dt.append(dt[-1] * (1 + ys[p] / 1200 - DURATION * dy + 0.5 * CONVEXITY * dy * dy))
    R = lambda xs: [round(x, 3) for x in xs]
    out = {
        'built_at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
        'months': months, 'equity': R(eq), 'gold': R(au), 'debt': R(dt),
        'yield_carried': carried,
        'note': 'Month-end levels, 100 at the start. Equity = Nifty 50 TRI; gold = INR gold; '
                'debt = modelled 10-yr G-sec total return. Pre-tax, no costs.',
    }
    with open(OUT, 'w') as f:
        json.dump(out, f, separators=(',', ':'), allow_nan=False)
    print(f'benchmark: {months[0]} to {months[-1]} ({len(months)} months); yield carried for {carried or "none"}')


if __name__ == '__main__':
    try:
        main()
    except Exception as e:  # never fail the daily build; keep the previous file
        print(f'WARN benchmark: {type(e).__name__}: {e} (keeping previous file)')
