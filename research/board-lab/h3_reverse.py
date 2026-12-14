"""H3 - Reverse oscillator: is each price-driven score monotonic in its own price, so that a band line
(35 = Buy, 50 = Accumulate, 65 = Trim, 80 = Exit) maps to a single price?

Method: hold every input at the last monthly run, move only the asset's own price from 0.3x to 3x the run
price, re-score with the model's own function (the provisional-score machinery), and check:
  (1) monotonic: share of steps where the score moves the same way as the price;
  (2) range: lowest and highest score reachable from price alone (if the band line is out of reach,
      no price gets you there without the hand-researched inputs changing);
  (3) cross-sensitivity: the same sweep for USD/INR (all INR readings) and gold (Nifty's gold ratio).
"""
import os, sys, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
sys.path.insert(0, os.path.join(ROOT, 'models'))
import provisional_scores as ps
import lab

JOBS = {  # item: (engine, price map, own price key)
    'GOLD': ('gold_oscillator', {'gold_usd': 'gold_usd', 'silver_usd': 'silver_usd', 'brent_usd': 'brent_usd', 'usdinr': 'usdinr'}, 'gold_usd'),
    'NIFTY50': ('nifty_oscillator', {'nifty': 'nifty', 'gold_usd': 'gold_usd', 'usdinr': 'usdinr', 'brent_usd': 'brent_usd'}, 'nifty'),
    'BTC': ('btc_oscillator', {'btc_usd': 'btc_usd', 'usdinr': 'usdinr'}, 'btc_usd'),
}
CMD = {'CMD_SILVER': 'silver_usd', 'CMD_BRENT': 'brent_usd', 'CMD_COPPER': 'copper_usd_t'}
MULTS = np.round(np.exp(np.linspace(np.log(0.3), np.log(3.0), 61)), 4)


def run_prices():
    """The prices each model was scored at (so a sweep starts from the official score)."""
    import pandas as pd
    M = os.path.join(ROOT, 'models')
    g = pd.read_csv(os.path.join(M, 'gold-inputs-monthly.csv')).dropna(subset=['gold_usd']).iloc[-1]
    n = pd.read_csv(os.path.join(M, 'nifty-inputs-monthly.csv')).dropna(subset=['nifty']).iloc[-1]
    b = pd.read_csv(os.path.join(M, 'btc-inputs-monthly.csv')).dropna(subset=['btc_usd']).iloc[-1]
    c = pd.read_csv(os.path.join(M, 'commodities-inputs-monthly.csv')).iloc[-1]
    return {'gold_usd': float(g.gold_usd), 'silver_usd': float(c.silver_usd), 'brent_usd': float(c.brent_usd),
            'copper_usd_t': float(c.copper_usd_t), 'usdinr': float(g.usdinr), 'nifty': float(n.nifty), 'btc_usd': float(b.btc_usd)}


def score(item, live):
    if item in JOBS:
        eng, pm, _ = JOBS[item]
        _, v = ps.gold_like(eng, item, pm, live)
        return v['score']
    return ps.commodities(live)[item]['score']


def sweep(item, key, base):
    out = []
    for m in MULTS:
        live = dict(base); live[key] = base[key] * m
        out.append((float(m), float(live[key]), score(item, live)))
    return out


def monotone(seq):
    d = np.diff([s for _, _, s in seq])
    nz = d[np.abs(d) > 1e-6]
    return float(np.mean(nz > 0)) if len(nz) else None


def run():
    os.chdir(os.path.join(ROOT, 'models'))
    base = run_prices()
    res = {}
    for item, key in [(k, v[2]) for k, v in JOBS.items()] + list(CMD.items()):
        s = sweep(item, key, base)
        sc = [x[2] for x in s]
        res[item] = {'own_price': key, 'run_price': base[key], 'score_at_run': score(item, base),
                     'monotone_up_share': lab.r(monotone(s)), 'min_score': lab.r(min(sc), 1), 'max_score': lab.r(max(sc), 1),
                     'curve': [[m, lab.r(p, 2), lab.r(v, 1)] for m, p, v in s]}
        u = sweep(item, 'usdinr', base)
        res[item]['usdinr_effect_pts_per_10pct'] = lab.r(np.interp(1.1, MULTS, [x[2] for x in u]) - np.interp(1.0, MULTS, [x[2] for x in u]), 2)
        if item == 'NIFTY50':
            gsw = sweep(item, 'gold_usd', base)
            res[item]['gold_effect_pts_per_10pct'] = lab.r(np.interp(1.1, MULTS, [x[2] for x in gsw]) - np.interp(1.0, MULTS, [x[2] for x in gsw]), 2)
        print(item, {k: v for k, v in res[item].items() if k != 'curve'})
    lab.save('h3_reverse.json', res)


if __name__ == '__main__':
    run()
