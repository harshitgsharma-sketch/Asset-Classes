"""H10 - Contradiction detector: when two readings that should agree point opposite ways, which one was right?

Pairs with 15+ years of point-in-time history:
  A. Nifty 50 vs gold: (1) Nifty valuation score minus a gold "valuation" (gold's own 10-yr price-in-INR
     percentile), (2) the Nifty-to-gold ratio percentile. Target: Nifty TRI vs gold, next 3 yrs.
  B. Mid vs large: Midcap valuation score minus Nifty 50 valuation score vs the Midcap/Nifty TRI ratio's
     own 10-yr percentile (price-only). Target: Midcap vs Nifty, next 3 yrs.
For each pair: correlation of each reading with the outcome; when the two readings disagree by 30+ points,
whose sign was right; and whether the gap closes (half-life of the disagreement).
"""
import numpy as np, pandas as pd
import lab


def half_life(x):
    x = x.dropna()
    if len(x) < 24:
        return None
    b = np.polyfit(x.shift(1).dropna().values, x.iloc[1:].values, 1)[0]
    return lab.r(np.log(0.5) / np.log(b), 1) if 0 < b < 1 else None


def pair_stats(a, b, y, name_a, name_b):
    d = pd.DataFrame({'a': a, 'b': b, 'y': y}).dropna()
    out = {'n': len(d), f'corr_{name_a}': lab.r(d.a.corr(d.y)), f'corr_{name_b}': lab.r(d.b.corr(d.y))}
    dis = d[(d.a - 50) * (d.b - 50) < 0]
    dis = dis[(dis.a - dis.b).abs() >= 30]
    # a reading "says" the first asset is rich if > 50 -> expects y < 0
    if len(dis):
        out['disagree_months'] = len(dis)
        out[f'{name_a}_right'] = lab.r(np.mean(np.sign(50 - dis.a) == np.sign(dis.y)))
        out[f'{name_b}_right'] = lab.r(np.mean(np.sign(50 - dis.b) == np.sign(dis.y)))
        out['disagree_periods'] = sorted(set(str(m)[:4] for m in dis.index))
    out['gap_half_life_months'] = half_life((d.a - d.b))
    return out


def run():
    P = lab.panel().set_index(['key', 'month'])
    G = lab.gold_inr()
    n = P.loc['NIFTY50']
    gold_pct = lab.pit_pct(G.gold.where(G.gold > 0), min_n=60)
    ratio_pct = G['pct'] if 'pct' in G else lab.pit_pct(G.ratio)
    y_ng = (G.nifty_tri.shift(-36) / G.nifty_tri) / (G.gold.shift(-36) / G.gold) - 1
    out = {}
    out['nifty_vs_gold'] = pair_stats((n.val - gold_pct + 50).clip(1, 100), ratio_pct, y_ng, 'valuation_gap', 'ratio_pct')
    m = P.loc['MIDCAP']
    rel = (m.tri / n.tri)
    rel_pct = lab.pit_pct(rel, min_n=60)
    y_ml = (m.tri.shift(-36) / m.tri) / (n.tri.shift(-36) / n.tri) - 1
    out['mid_vs_large'] = pair_stats((m.val - n.val + 50).clip(1, 100), rel_pct, y_ml, 'valuation_gap', 'price_ratio_pct')
    s = P.loc['SMALLCAP']
    rel_s = lab.pit_pct(s.tri / n.tri, min_n=60)
    y_sl = (s.tri.shift(-36) / s.tri) / (n.tri.shift(-36) / n.tri) - 1
    out['small_vs_large'] = pair_stats((s.val - n.val + 50).clip(1, 100), rel_s, y_sl, 'valuation_gap', 'price_ratio_pct')
    # today's readings
    out['today'] = {'nifty_val': lab.r(n.val.dropna().iloc[-1], 0), 'gold_price_pct': lab.r(gold_pct.dropna().iloc[-1], 0),
                    'nifty_gold_ratio_pct': lab.r(ratio_pct.dropna().iloc[-1], 0), 'mid_val': lab.r(m.val.dropna().iloc[-1], 0),
                    'mid_large_ratio_pct': lab.r(rel_pct.dropna().iloc[-1], 0), 'small_val': lab.r(s.val.dropna().iloc[-1], 0),
                    'small_large_ratio_pct': lab.r(rel_s.dropna().iloc[-1], 0)}
    for k, v in out.items():
        print(k, v)
    lab.save('h10_contradictions.json', out)


if __name__ == '__main__':
    run()
