"""H2 - Historical twins: do the most similar past index-months forecast the next 1 and 3 years better than
the board's band, a regression on valuation, or the plain past average?

State vector per index-month (all trailing, point-in-time): valuation percentile, P/E pct, P/B pct,
dividend-yield pct, 12-m and 36-m return, drawdown from high, gap to 10-m average, 12-m return vs Nifty,
12-m earnings growth (TRI / P/E proxy). Standardised with the training sample's mean and s.d.

Walk-forward from 2013: candidates are index-months whose outcome was known at t (month + h <= t), from any
of the 10 indices (pooled) or the same index only. Forecast = distance-weighted mean outcome of the k nearest.
Scored by information coefficient (rank correlation of forecast with outcome, per month, then averaged),
hit rate of the forecast's sign vs the cross-sectional median, and MSE skill vs the past average.
"""
import numpy as np, pandas as pd
import lab

FEATS = {
    'valuation_only': ['val'],
    'valuation_set': ['val', 'pe_pct', 'pb_pct', 'dy_pct'],
    'full': ['val', 'pe_pct', 'pb_pct', 'dy_pct', 'mom12', 'mom36', 'dd', 'ma10_gap', 'rs12', 'eps_g12'],
    'price_only': ['mom12', 'mom36', 'dd', 'ma10_gap', 'rs12'],
}


def spearman(a, b):
    a, b = pd.Series(a).rank(), pd.Series(b).rank()
    return a.corr(b)


def run(k=15):
    P = lab.panel()
    P['t'] = P.month.apply(lambda m: m.ordinal)
    out = {}
    for target, h in (('rel36', 36), ('fwd36', 36), ('fwd12', 12)):
        for fs_name, fs in FEATS.items():
            for pool in ('pooled', 'same_index'):
                D = P.dropna(subset=['val', target]).copy()
                for f in fs:
                    D[f] = D[f].fillna(D[f].median())
                if target == 'rel36':
                    D = D[D.key != 'NIFTY50']
                recs = []
                for t in sorted(D.t.unique()):
                    if t < pd.Period('2013-01', 'M').ordinal:
                        continue
                    tr = D[D.t + h <= t]
                    te = D[D.t == t]
                    if len(tr) < 120:
                        continue
                    mu, sd = tr[fs].mean(), tr[fs].std().replace(0, 1)
                    Xtr = ((tr[fs] - mu) / sd).values
                    for _, row in te.iterrows():
                        cand = tr if pool == 'pooled' else tr[tr.key == row.key]
                        if len(cand) < k * 2:
                            continue
                        Xc = Xtr if pool == 'pooled' else ((cand[fs] - mu) / sd).values
                        x = ((row[fs] - mu) / sd).values.astype(float)
                        d = np.sqrt(((Xc - x) ** 2).sum(axis=1))
                        idx = np.argsort(d)[:k]
                        wts = 1 / (d[idx] + 0.25)
                        fc = float(np.sum(cand[target].values[idx] * wts) / wts.sum())
                        recs.append(dict(t=t, key=row.key, y=row[target], twin=fc, base=tr[target].mean(),
                                         band=tr[tr.band == row.band][target].mean() if (tr.band == row.band).sum() >= 10 else tr[target].mean(),
                                         spread=float(np.percentile(cand[target].values[idx], 75) - np.percentile(cand[target].values[idx], 25))))
                R = pd.DataFrame(recs)
                if R.empty:
                    continue
                ic = R.groupby('t').apply(lambda g: spearman(g.twin, g.y) if len(g) >= 5 else np.nan, include_groups=False).dropna()
                icb = R.groupby('t').apply(lambda g: spearman(g.band, g.y) if len(g) >= 5 else np.nan, include_groups=False).dropna()
                mse = lambda c: float(np.mean((R[c] - R.y) ** 2))
                res = dict(n=len(R), ic_twin=lab.r(ic.mean()), ic_band=lab.r(icb.mean()), ic_twin_tstat=lab.r(ic.mean() / ic.std() * np.sqrt(len(ic) / (h / 1.0)) if len(ic) > 3 else None),
                           mse_skill_twin=lab.r(1 - mse('twin') / mse('base')), mse_skill_band=lab.r(1 - mse('band') / mse('base')),
                           pooled_corr_twin=lab.r(R.twin.corr(R.y)), pooled_corr_band=lab.r(R.band.corr(R.y)),
                           # does a narrow twin spread (twins agree) mean a more accurate forecast?
                           err_narrow=lab.r(np.mean(np.abs(R.twin - R.y)[R.spread <= R.spread.median()])),
                           err_wide=lab.r(np.mean(np.abs(R.twin - R.y)[R.spread > R.spread.median()])))
                out[f'{target}|{fs_name}|{pool}'] = res
                print(target, fs_name, pool, res)
    lab.save('h2_twins.json', out)


if __name__ == '__main__':
    run()
