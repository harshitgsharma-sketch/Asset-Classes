"""H7 - Value-trap red flags: among cheap index-months (valuation score <= 35, Strong buy or Buy), which
trailing red flags were followed by worse 3-year returns (absolute and vs the Nifty 50)?

Flags (all trailing, point-in-time):
  below_trend  - TRI below its 10-month average (no price confirmation)
  eps_falling  - 12-month earnings (TRI / P/E proxy) down more than 10%
  deep_dd      - 40%+ below the all-time high
  crash12      - down 20%+ over 12 months
  derating     - P/E down 20%+ over 12 months (cheap because the multiple is collapsing)
  long_base    - 3-year CAGR below 3% (dead money already)
Reported per flag: n, median 3-yr relative and absolute return with and without the flag, the split by
period (2009-15 vs 2016-23 starts), and a combined count of flags. Months overlap, so n overstates the
independent evidence (roughly n / 36 independent episodes per index).
"""
import numpy as np, pandas as pd
import lab

FLAGS = {
    'below_trend': lambda d: d.ma10_gap < 0,
    'eps_falling': lambda d: d.eps_g12 < -0.10,
    'deep_dd': lambda d: d.dd < -0.40,
    'crash12': lambda d: d.mom12 < -0.20,
    'derating': lambda d: d.pe_chg12 < -0.20,
    'long_base': lambda d: d.mom36 < 0.03,
}


def summ(g):
    return dict(n=int(len(g)), indices=int(g.key.nunique()), rel36=lab.r(g.rel36.median()), fwd36=lab.r(g.fwd36.median()),
                loss36=lab.r((g.cum36 < 0).mean()), mdd36=lab.r(g.mdd36.median()))


def run():
    P = lab.panel()
    C = P[(P.val <= 35) & P.cum36.notna()].copy()
    out = {'cheap_all': summ(C), 'flags': {}}
    for nm, fn in FLAGS.items():
        m = fn(C).fillna(False)
        early = C.month.astype(str) < '2016-01'
        res = {'with': summ(C[m]), 'without': summ(C[~m])}
        for per, pm in (('2009_15', early), ('2016_23', ~early)):
            a, b = C[m & pm], C[~m & pm]
            res[per] = dict(n_with=int(len(a)), rel36_with=lab.r(a.rel36.median()), rel36_without=lab.r(b.rel36.median()))
        res['gap_rel36'] = lab.r((res['with']['rel36'] or 0) - (res['without']['rel36'] or 0))
        out['flags'][nm] = res
        print(f"{nm:12} with {res['with']} | without rel {res['without']['rel36']} | gap {res['gap_rel36']} | {res['2009_15']} {res['2016_23']}")
    C['nflags'] = sum(fn(C).fillna(False).astype(int) for fn in FLAGS.values())
    out['by_count'] = {int(k): summ(g) for k, g in C.groupby(C.nflags.clip(upper=3))}
    print('by count', out['by_count'])
    # same flags among rich months (val >= 65): do they mark the falls?
    R = P[(P.val >= 65) & P.cum36.notna()].copy()
    out['rich_flags'] = {nm: {'with': summ(R[fn(R).fillna(False)]), 'without': summ(R[~fn(R).fillna(False)])} for nm, fn in FLAGS.items()}
    lab.save('h7_traps.json', out)


if __name__ == '__main__':
    run()
