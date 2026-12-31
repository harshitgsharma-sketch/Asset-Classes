"""Price triggers (enhancement #4): the price at which each reading would move into the next band, up or down.

People act on prices more easily than on scores. For each reading whose price is fetched daily (gold, the Nifty 50,
Bitcoin, silver, Brent, copper), this script moves only that reading's own price, re-scores the current month with the
model's own scoring function (the same machinery as scripts/provisional_scores.py: price-driven indicators move with
the price, the Nifty's P/E and P/B scale with it, everything researched by hand stays as set on the monthly run) and
finds the nearest price below and above the run price where the band changes.

Search: steps of 1% of the run price, down to -50% and up to +100%, then bisection to within 0.05%. Scores need not
move smoothly with price (momentum and RSI can turn), so the first crossing in each direction is reported.

Sector and size indices (the 20 SEC_ readings): the sectors engine has no price input, so a price move is passed on
through what it moves with earnings held fixed: P/E (and with it the P/E percentile, P/E vs its 5-yr median, P/E vs the
Nifty 50, index P/E / Nifty P/E), the 1-yr return and the 5-yr return and price CAGR. The Nifty 50 row stays fixed.
Levels are the index close on the P/E date in the input's source (models/nse-history/board_indices_weekly.csv) and the
latest close (board_indices_latest.csv). Two approximations are flagged: the P/E percentile comes from the fifth of
history the P/E sits in (indexpe.in bands), so past the band's edge the engine's estimate stops moving and the trigger is
marked approximate; and P/B percentiles cannot be moved (banks score on P/B), so they are held.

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


SEC_HIST = os.path.join(M, 'nse-history')


def index_levels():
    """{index: [(date, close)]} weekly, and {index: (date, close)} latest."""
    import csv
    wk, lt = {}, {}
    for r in csv.DictReader(open(os.path.join(SEC_HIST, 'board_indices_weekly.csv'))):
        if r['close']:
            wk.setdefault(r['index'], []).append((r['date'], float(r['close'])))
    for r in csv.DictReader(open(os.path.join(SEC_HIST, 'board_indices_latest.csv'))):
        if r['close']:
            lt[r['index']] = (r['date'], float(r['close']))
    return wk, lt


def source_date(src):
    """'indexpe.in 24-Dec-26 ...' -> '2026-12-24'."""
    import re, datetime
    m = re.search(r'indexpe\.in (\d{1,2}-[A-Z][a-z]{2}-\d{2})', str(src))
    return datetime.datetime.strptime(m.group(1), '%d-%b-%y').date().isoformat() if m else None


class IndexScorer:
    """score(level) for a sector or size index: the engine's own derive() and score_index() on the current month with
    the price-linked inputs moved by level / run level."""

    def __init__(self, key, so, cfg, df, levels):
        self.so, self.key = so, key
        self.ci = next(c for c in cfg['indices'] if c['key'] == key)
        self.month = str(df.month.max())
        g = df[df.month == self.month].set_index('index')
        self.nifty = g.loc['NIFTY50'].to_dict()
        self.row = g.loc[key].to_dict()
        self.row['_n500_pe'] = g.loc['NIFTY500', 'pe'] if 'NIFTY500' in g.index else None
        self.row['month'] = self.month
        self.col = key
        wk, lt = levels
        d = source_date(self.row.get('source'))
        hist = [x for x in wk.get(key, []) if d and x[0] <= d]
        self.p0 = hist[-1][1] if hist else None
        self.p0_date = hist[-1][0] if hist else None
        self.latest = lt.get(key)
        pe, lo, hi = (so.num(self.row.get(c)) for c in ('pe', 'pe_band_lo', 'pe_band_hi'))
        self.band_edges = (lo, hi) if so.num(self.row.get('pe_pct')) is None and None not in (pe, lo, hi) else None
        self.pe0 = pe

    def moved(self, f):
        r = dict(self.row)
        num = self.so.num
        if num(r.get('pe')) is not None: r['pe'] = num(r['pe']) * f
        if num(r.get('ret1y')) is not None: r['ret1y'] = ((1 + num(r['ret1y']) / 100) * f - 1) * 100
        for c in ('ret5y', 'px5'):
            if num(r.get(c)) is not None:
                r[c] = (((1 + num(r[c]) / 100) ** 5 * f) ** 0.2 - 1) * 100
        return r

    def at(self, f):
        s = self.so.score_index(self.so.derive(self.moved(f), self.nifty, self.ci), self.ci)['osc']
        return float('nan') if s is None else float(s)

    def approx(self, f):
        """True when the P/E leaves the fifth of history its percentile is read from."""
        if not self.band_edges:
            return False
        lo, hi = self.band_edges
        return not (lo <= self.pe0 * f <= hi)


def index_triggers():
    import sector_oscillator as so
    cfg, df = so.load()
    levels = index_levels()
    out = {}
    for c in cfg['indices']:
        k = c['key']
        if k == 'NIFTY50':
            continue
        try:
            sc = IndexScorer(k, so, cfg, df, levels)
            f = lambda p: sc.at(p / 100.0)               # search in "index = 100 at the run" units
            s0 = f(100.0); b0 = band(s0)
            t = {'month': sc.month, 'price_col': 'index', 'index': k, 'score': round(s0, 1), 'band': b0,
                 'run_price': sc.p0, 'run_date': sc.p0_date, 'search': {'down_pct': -DOWN * 100, 'up_pct': UP * 100},
                 'pb_held': c['primary'] == 'pb'}
            for d, sgn in (('down', -1), ('up', +1)):
                x = crossing(f, 100.0, b0, sgn)
                if x:
                    fx = x['price'] / 100.0
                    x['approx'] = sc.approx(fx)
                    x['price'] = round(sc.p0 * fx, 2) if sc.p0 else None
                t[d] = x
            if sc.latest and sc.p0:
                t['latest_price'], t['latest_date'] = sc.latest[1], sc.latest[0]
                for d in ('down', 'up'):
                    if t[d] and t[d]['price']:
                        t[d]['from_latest_pct'] = round((t[d]['price'] / sc.latest[1] - 1) * 100, 1)
            out['SEC_' + k] = t
        except Exception as e:
            print(f'WARN SEC_{k}: {type(e).__name__}: {e}')
    return out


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
        out.update(index_triggers())
    finally:
        os.chdir(cwd)
    return out


def main():
    t = triggers()
    json.dump({'about': 'Price triggers (enhancement #4): the price at which each reading would change band if only its '
                        'own price moved. Display only.', 'items': t}, open(OUT, 'w'), indent=1)
    side = lambda x: '-' if not x else f"{x['band']} at {x['price'] or 0:.2f} ({x['move_pct']:+}%){' ~' if x.get('approx') else ''}"
    for k, v in t.items():
        print(f"{k:16} {v['score']:5} {v['band']:10} at {v['run_price'] or 0:>10}  down: {side(v['down'])}  up: {side(v['up'])}")


if __name__ == '__main__':
    main()
