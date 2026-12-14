"""H4 - Conditional outcome ranges ("fan charts"): does the spread of past outcomes in the same band give an
honest range for the next 3 years?

For every index-month from 2013 (walk-forward, only outcomes known at t), three ways to build the range of
the 3-year cumulative return:
  uncond   - all past index-months (pooled);
  band     - past index-months in the same valuation band (pooled across indices);
  boot     - block bootstrap of the index's own past monthly returns (12-month blocks), 2,000 paths.
Checks: coverage of the 10-90 range (should be 80%), of the 25-75 range (50%), the stated vs observed
probability of a loss, and the pinball (quantile) loss vs uncond (lower is better).
Also reports, on all data, the 3-year and 5-year range by band - what the board would show today.
"""
import numpy as np, pandas as pd
import lab

QS = [0.1, 0.25, 0.5, 0.75, 0.9]
rng = np.random.default_rng(7)


def pinball(qv, y):
    return float(np.mean([max(q * (y - v), (q - 1) * (y - v)) for q, v in zip(QS, qv)]))


def boot_q(rets, n=2000, h=36, block=12):
    rets = rets[~np.isnan(rets)]
    if len(rets) < 48:
        return None
    starts = rng.integers(0, len(rets) - block, size=(n, h // block))
    paths = np.prod(1 + np.concatenate([np.stack([rets[s:s + block] for s in row]) for row in starts]).reshape(n, -1), axis=1) - 1
    return np.quantile(paths, QS), float(np.mean(paths < 0))


def run():
    P = lab.panel()
    P['t'] = P.month.apply(lambda m: m.ordinal)
    P['r1'] = P.groupby('key').tri.pct_change()
    D = P.dropna(subset=['val', 'cum36'])
    recs = []
    for t in sorted(D.t.unique()):
        if t < pd.Period('2013-01', 'M').ordinal:
            continue
        tr = D[D.t + 36 <= t]
        te = D[D.t == t]
        if len(tr) < 150:
            continue
        uq, ul = np.quantile(tr.cum36, QS), float((tr.cum36 < 0).mean())
        for _, row in te.iterrows():
            sb = tr[tr.band == row.band]
            bq, bl = (np.quantile(sb.cum36, QS), float((sb.cum36 < 0).mean())) if len(sb) >= 30 else (uq, ul)
            past = P[(P.key == row.key) & (P.t <= t)].r1.values
            b = boot_q(past)
            rec = dict(t=t, key=row.key, band=row.band, y=row.cum36, loss=float(row.cum36 < 0))
            for nm, (q, l) in (('uncond', (uq, ul)), ('band', (bq, bl)), ('boot', b if b else (uq, ul))):
                rec[nm + '_in80'] = q[0] <= row.cum36 <= q[4]
                rec[nm + '_in50'] = q[1] <= row.cum36 <= q[3]
                rec[nm + '_ploss'] = l
                rec[nm + '_pin'] = pinball(q, row.cum36)
            recs.append(rec)
    R = pd.DataFrame(recs)
    out = {'n': len(R), 'months': int(R.t.nunique())}
    for nm in ('uncond', 'band', 'boot'):
        out[nm] = dict(cover80=lab.r(R[nm + '_in80'].mean()), cover50=lab.r(R[nm + '_in50'].mean()),
                       stated_loss=lab.r(R[nm + '_ploss'].mean()), observed_loss=lab.r(R.loss.mean()),
                       pinball=lab.r(R[nm + '_pin'].mean(), 4), brier_loss=lab.r(np.mean((R[nm + '_ploss'] - R.loss) ** 2), 4))
    out['band_cover80_by_band'] = R.groupby('band').band_in80.mean().round(2).to_dict()
    out['loss_by_band_walkforward'] = R.groupby('band').agg(stated=('band_ploss', 'mean'), observed=('loss', 'mean'), n=('loss', 'size')).round(3).to_dict('index')
    # what the board would show today: full-sample ranges by band, 3 and 5 years
    A = P.dropna(subset=['val'])
    today = {}
    for h in (36, 60):
        c = A.dropna(subset=[f'cum{h}'])
        today[f'{h}m'] = {b: dict(n=int(len(g)), q=[lab.r(x) for x in np.quantile(g[f'cum{h}'], QS)], p_loss=lab.r((g[f'cum{h}'] < 0).mean()),
                                  p_beat_debt=lab.r((g[f'cum{h}'] > 1.07 ** (h / 12) - 1).mean()), worst=lab.r(g[f'cum{h}'].min()),
                                  indices=int(g.key.nunique()))
                          for b, g in c.groupby('band')}
    out['full_sample_by_band'] = today
    print({k: v for k, v in out.items() if k != 'full_sample_by_band'})
    for h, d in today.items():
        print(h, {b: (x['n'], x['q'][0], x['q'][2], x['q'][4], x['p_loss']) for b, x in d.items()})
    lab.save('h4_fans.json', out)


if __name__ == '__main__':
    run()
