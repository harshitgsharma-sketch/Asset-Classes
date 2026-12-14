"""H1 - Forecast ledger: can a valuation band be turned into a calibrated probability?

Hypothesis: a probability estimated from past outcomes in the same band (shrunk towards the base rate)
beats the plain base rate out of sample (Brier skill score > 0) and is calibrated (stated 60% comes true ~60%).

Method (honest walk-forward): for every month t from 2013, fit only on index-months whose outcome was
already known at t (month + horizon <= t), pooled across the 10 NSE indices; predict the months at t.
Models: (a) climatology = past base rate; (b) band frequency shrunk to the base rate with k=20 pseudo-obs;
(c) logistic regression on the valuation score (plus 12-m momentum).
Events: E1 beats Nifty 50 over 3 yrs (sectors and size, Nifty itself excluded); E2 beats 7%/yr over 3 yrs;
E3 falls 10%+ over the next 12 months.
"""
import numpy as np, pandas as pd
import lab

EVENTS = {
    'beat_nifty_3y': ('rel36', lambda x: x > 0, 36, True),
    'beat_7pct_3y': ('fwd36', lambda x: x > 0.07, 36, False),
    'fall10_12m': ('fwd12', lambda x: x < -0.10, 12, False),
}


def logit_fit(X, y, l2=1.0, it=50):
    X = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) + l2 * np.r_[0, w[1:]]
        H = (X.T * (p * (1 - p))) @ X + l2 * np.diag(np.r_[0, np.ones(len(w) - 1)])
        w -= np.linalg.solve(H, g)
    return w


def logit_pred(w, X):
    X = np.column_stack([np.ones(len(X)), X])
    return 1 / (1 + np.exp(-X @ w))


def brier(p, y):
    return float(np.mean((p - y) ** 2))


def run():
    P = lab.panel()
    P['t'] = P['month'].apply(lambda m: m.ordinal)
    out = {}
    for ev, (col, fn, h, rel_only) in EVENTS.items():
        D = P[P.val.notna() & P[col].notna()].copy()
        if rel_only:
            D = D[D.key != 'NIFTY50']
        D['y'] = fn(D[col]).astype(float)
        D['z_val'] = (D.val - 50) / 30
        D['z_mom'] = D.mom12.fillna(0).clip(-0.6, 1.2) / 0.3
        recs = []
        start = pd.Period('2013-01', 'M').ordinal
        for t in sorted(D.t.unique()):
            if t < start:
                continue
            tr = D[D.t + h <= t]
            te = D[D.t == t]
            if len(tr) < 150 or not len(te):
                continue
            base = tr.y.mean()
            k = 20
            bf = tr.groupby('band').y.agg(['sum', 'count'])
            pb = te.band.map(lambda b: (bf.loc[b, 'sum'] + k * base) / (bf.loc[b, 'count'] + k) if b in bf.index else base)
            w1 = logit_fit(tr[['z_val']].values, tr.y.values)
            w2 = logit_fit(tr[['z_val', 'z_mom']].values, tr.y.values)
            for (_, row), p_b, p_l1, p_l2 in zip(te.iterrows(), pb, logit_pred(w1, te[['z_val']].values), logit_pred(w2, te[['z_val', 'z_mom']].values)):
                recs.append(dict(t=t, key=row.key, band=row.band, val=row.val, y=row.y, clim=base, band_p=p_b, logit=p_l1, logit_mom=p_l2))
        R = pd.DataFrame(recs)
        res = {'n': len(R), 'months': int(R.t.nunique()), 'base_rate': lab.r(R.y.mean())}
        bc = brier(R.clim.values, R.y.values)
        for m in ('clim', 'band_p', 'logit', 'logit_mom'):
            b = brier(R[m].values, R.y.values)
            res[m] = {'brier': lab.r(b, 4), 'skill_vs_clim': lab.r(1 - b / bc, 3)}
        # reliability of the band model: stated probability deciles vs observed frequency
        R['bin'] = pd.cut(R.band_p, [0, .2, .3, .4, .5, .6, .7, .8, 1])
        rel = R.groupby('bin', observed=True).agg(n=('y', 'size'), stated=('band_p', 'mean'), observed=('y', 'mean'))
        res['reliability_band_model'] = [dict(bin=str(i), n=int(x.n), stated=lab.r(x.stated), observed=lab.r(x.observed)) for i, x in rel.iterrows()]
        # by band: what the board would have said vs what happened
        bb = R.groupby('band').agg(n=('y', 'size'), stated=('band_p', 'mean'), observed=('y', 'mean'))
        res['by_band'] = {b: dict(n=int(x.n), stated=lab.r(x.stated), observed=lab.r(x.observed)) for b, x in bb.iterrows()}
        # first half vs second half of the forecast period (stability)
        mid = R.t.median()
        for half, S in (('first_half', R[R.t <= mid]), ('second_half', R[R.t > mid])):
            bc2 = brier(S.clim.values, S.y.values)
            res[half] = {m: lab.r(1 - brier(S[m].values, S.y.values) / bc2, 3) for m in ('band_p', 'logit', 'logit_mom')}
        out[ev] = res
        print(ev, {k: v for k, v in res.items() if k not in ('reliability_band_model', 'by_band')})
        print('  by band', res['by_band'])
    # the current probabilities a ledger entry would carry (fit on everything resolved by today)
    lab.save('h1_calibration.json', out)
    return out


if __name__ == '__main__':
    run()
