"""Price triggers (enhancement #4): the price at which each reading would move into the next band, up or down.

People act on prices more easily than on scores. For each reading whose price is fetched daily (gold, the Nifty 50,
Bitcoin, silver, Brent, copper), this script moves only that reading's own price, re-scores the current month with the
model's own scoring function (the same machinery as scripts/provisional_scores.py: price-driven indicators move with
the price, the Nifty's P/E and P/B scale with it, everything researched by hand stays as set on the monthly run) and
finds the nearest price below and above the run price where the band changes.

Search: steps of 1% of the run price, down to -50% and up to +100%, then bisection to within 0.05%. Scores need not
move smoothly with price (momentum and RSI can turn), so the first crossing in each direction is reported.

Limits: every other input is held where the monthly run set it, so a trigger is "if only the price moved". The
official band changes only on the next monthly run, and alerts add a 3-point margin. Display only.

    python3 scripts/price_triggers.py   -> data/triggers.json  (build_signals.py attaches it to the items)
"""
import json, os, sys
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, 'models')
OUT = os.path.join(ROOT, 'data', 'triggers.json')
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
sys.path.insert(0, M)
import provisional_scores as ps   # noqa: E402

DOWN, UP, STEP, TOL = 0.50, 1.00, 0.01, 0.0005
BANDS = ((20, 'Strong buy'), (35, 'Buy'), (50, 'Accumulate'), (65, 'Hold'), (80, 'Trim'), (101, 'Exit'))
# reading -> (engine module or 'commodities', price column)
READINGS = {'GOLD': ('gold_oscillator', 'gold_usd'), 'NIFTY50': ('nifty_oscillator', 'nifty'),
            'BTC': ('btc_oscillator', 'btc_usd'), 'CMD_SILVER': ('commodities', 'silver_usd'),
            'CMD_BRENT': ('commodities', 'brent_usd'), 'CMD_COPPER': ('commodities', 'copper_usd_t')}


def band(x):
    return next(n for c, n in BANDS if x <= c)


class Scorer:
    """score(price): the reading's current month re-scored with only its own price moved. Inputs are read once."""

    def __init__(self, rid):
        self.rid = rid
        eng, self.col = READINGS[rid]
        if eng == 'commodities':
            import commodities_oscillator as co
            self.co = co
            self.cfg = json.load(open(co.CONFIG))
            self.raw = pd.read_csv(co.INPUTS, dtype={'month': str})
            self.c = next(c for c in self.cfg['commodities'] if 'CMD_' + c['key'] == rid)
        else:
            self.co = None
            self.mod = __import__(eng)
            self.raw = pd.read_csv(self.mod.INPUTS, dtype={'month': str})
        last = self.raw.index[-1]
        if self.co is None:
            have = self.raw[self.mod.COLS].notna().sum(axis=1) >= getattr(self.mod, 'MIN_INPUTS', 1)
            last = self.raw[have].index[-1]
        self.month = str(self.raw.loc[last, 'month'])
        self.p0 = float(self.raw.loc[last, self.col])

    def __call__(self, price):
        if self.co is None:
            orig = pd.read_csv
            inputs = self.mod.INPUTS                                 # rescore_filled reads INPUTS: hand it the cached copy
            pd.read_csv = lambda p, *a, **k: self.raw.copy() if p == inputs else orig(p, *a, **k)
            try:
                _, _, prov, _, _ = ps.rescore_filled(self.mod, {self.col: self.col}, {self.col: price})
            finally:
                pd.read_csv = orig
            return float(prov['Oscillator'])
        last = self.raw.index[-1]
        moved = self.raw.copy()
        moved.loc[last, self.col] = price
        row = self.co.add_derived(moved, self.cfg).loc[last].to_dict()
        s = self.co.score_row(self.c, row)
        return float(s['Oscillator']) if s else float('nan')


def crossing(f, p0, b0, direction):
    """Nearest price from p0 in one direction where the band differs from b0: (price, new band, score) or None."""
    lim = DOWN if direction < 0 else UP
    k, prev = 1, 0.0
    while k * STEP <= lim + 1e-9:
        m = direction * k * STEP
        s = f(p0 * (1 + m))
        if s == s and band(s) != b0:
            lo, hi = prev, m                       # inside b0 at lo, outside at hi
            while abs(hi - lo) > TOL:
                mid = (lo + hi) / 2
                sm = f(p0 * (1 + mid))
                if sm == sm and band(sm) != b0:
                    hi = mid
                else:
                    lo = mid
            s = f(p0 * (1 + hi))
            return {'price': round(p0 * (1 + hi), 4), 'move_pct': round(hi * 100, 1), 'band': band(s), 'score': round(s, 1)}
        prev = m
        k += 1
    return None


def triggers():
    live = {}
    try:
        live = ps.live_prices()[1]
    except Exception:
        pass
    out = {}
    cwd = os.getcwd(); os.chdir(M)
    try:
        for rid in READINGS:
            try:
                f = Scorer(rid)
                s0 = f(f.p0)
                b0 = band(s0)
                t = {'month': f.month, 'price_col': f.col, 'run_price': f.p0, 'score': round(s0, 1), 'band': b0,
                     'down': crossing(f, f.p0, b0, -1), 'up': crossing(f, f.p0, b0, +1),
                     'search': {'down_pct': -DOWN * 100, 'up_pct': UP * 100}}
                lp = live.get(f.col)
                if lp:
                    t['latest_price'] = lp
                    for d in ('down', 'up'):
                        if t[d]:
                            t[d]['from_latest_pct'] = round((t[d]['price'] / lp - 1) * 100, 1)
                out[rid] = t
            except Exception as e:
                print(f'WARN {rid}: {type(e).__name__}: {e}')
    finally:
        os.chdir(cwd)
    return out


def main():
    t = triggers()
    json.dump({'about': 'Price triggers (enhancement #4): the price at which each reading would change band if only its '
                        'own price moved. Display only.', 'items': t}, open(OUT, 'w'), indent=1)
    side = lambda x: '-' if not x else f"{x['band']} at {x['price']:.2f} ({x['move_pct']:+}%)"
    for k, v in t.items():
        print(f"{k:11} {v['score']:5} {v['band']:10} at {v['run_price']:>10}  down: {side(v['down'])}  up: {side(v['up'])}")


if __name__ == '__main__':
    main()
