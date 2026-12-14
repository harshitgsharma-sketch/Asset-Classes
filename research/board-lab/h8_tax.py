"""H8 - Tax-aware action: after Indian taxes, did acting on rich readings beat simply holding?

Strategies on each NSE index from the first month with a valuation score (2009-2016 start) to Nov 2026:
  hold     - buy and hold the TRI; sell everything at the end.
  switch   - sell all when the valuation score reaches the Exit line (>= 80); park in debt; buy back the
             index when the score falls to <= 50 (Accumulate). One cycle can repeat.
  trim     - at >= 80 sell a third (once per rich episode); put it back at <= 50.
Taxes (FY2025-26 rules, held >12 months assumed for simplicity): equity LTCG 12.5% on realised gains
above Rs 1.25 lakh a year (exemption ignored for the "large" case, applied for a Rs 10 lakh "small"
portfolio), STCG 20% if sold within 12 months of the buy; debt funds taxed at slab (30%) on gains when
redeemed. Debt return 7%/yr pre-tax. No costs besides tax (a further 0.1-0.2% per switch would apply).
Output: after-tax CAGR gap vs hold per index and strategy, pre-tax gap, and the tax paid.
"""
import numpy as np, pandas as pd
import lab

DEBT, LTCG, STCG, SLAB, EXEMPT = 0.07, 0.125, 0.20, 0.30, 125000


def simulate(g, rule, start_value, exempt=False):
    tri = g.tri.values; val = g.val.values; months = g.month.astype(str).values
    eq_units = start_value / tri[0]; basis = start_value; buy_t = 0
    debt = 0.0; debt_basis = 0.0; tax_paid = 0.0; state = 'in'; trims = 0
    realised_year = {}

    def tax_eq(gain, t):
        nonlocal tax_paid
        if gain <= 0:
            return 0.0
        held = t - buy_t
        if held < 12:
            tx = gain * STCG
        else:
            yr = months[t][:4]
            used = realised_year.get(yr, 0.0)
            free = max(0.0, EXEMPT - used) if exempt else 0.0
            tx = max(0.0, gain - free) * LTCG
            realised_year[yr] = used + gain
        tax_paid += tx
        return tx

    for t in range(1, len(tri)):
        debt *= (1 + DEBT) ** (1 / 12)
        v = val[t]
        if np.isnan(v):
            continue
        if rule == 'switch':
            if state == 'in' and v >= 80:
                proceeds = eq_units * tri[t]; gain = proceeds - basis
                proceeds -= tax_eq(gain, t)
                debt += proceeds; debt_basis += proceeds; eq_units = 0; basis = 0; state = 'out'
            elif state == 'out' and v <= 50:
                gain = debt - debt_basis; tx = max(0.0, gain) * SLAB; tax_paid += tx
                cash = debt - tx; debt = debt_basis = 0
                eq_units = cash / tri[t]; basis = cash; buy_t = t; state = 'in'
        elif rule == 'trim':
            if state == 'in' and v >= 80 and eq_units > 0:
                sell_units = eq_units / 3; proceeds = sell_units * tri[t]; part_basis = basis / 3
                proceeds -= tax_eq(proceeds - part_basis, t)
                eq_units -= sell_units; basis -= part_basis
                debt += proceeds; debt_basis += proceeds; state = 'trimmed'; trims += 1
            elif state == 'trimmed' and v <= 50:
                gain = debt - debt_basis; tx = max(0.0, gain) * SLAB; tax_paid += tx
                cash = debt - tx; debt = debt_basis = 0
                eq_units += cash / tri[t]; basis += cash; state = 'in'
    # liquidate at the end
    T = len(tri) - 1
    final = eq_units * tri[T]
    final -= tax_eq(final - basis, T)
    dgain = debt - debt_basis
    final += debt - max(0.0, dgain) * SLAB
    if max(0.0, dgain) > 0:
        tax_paid += dgain * SLAB
    pre = None
    yrs = T / 12
    return dict(cagr=(final / start_value) ** (1 / yrs) - 1, tax=tax_paid / start_value, trims=trims)


def pretax(g, rule):
    """Same strategies with no tax, for comparison."""
    global LTCG, STCG, SLAB
    a = (LTCG, STCG, SLAB); LTCG = STCG = SLAB = 0.0
    try:
        return simulate(g, rule, 1e6)['cagr']
    finally:
        LTCG, STCG, SLAB = a


def run():
    P = lab.panel()
    out = {}
    for key, g in P.groupby('key'):
        g = g[g.val.notna().cummax()].reset_index(drop=True)
        g = g[g.tri.notna()]
        if len(g) < 60:
            continue
        res = {'from': str(g.month.iloc[0]), 'years': lab.r(len(g) / 12, 1)}
        for size, cap, ex in (('large', 1e7, False), ('small', 1e6, True)):
            h = simulate(g, 'hold', cap, ex)
            for rule in ('switch', 'trim'):
                s = simulate(g, rule, cap, ex)
                res[f'{rule}_{size}_gap_pp'] = lab.r((s['cagr'] - h['cagr']) * 100, 2)
                res[f'{rule}_{size}_tax_pct'] = lab.r(s['tax'] * 100, 1)
            res[f'hold_{size}_cagr'] = lab.r(h['cagr'] * 100, 2)
        for rule in ('switch', 'trim'):
            res[f'{rule}_pretax_gap_pp'] = lab.r((pretax(g, rule) - pretax(g, 'hold')) * 100, 2)
        res['months_exit'] = int((g.val >= 80).sum())
        out[key] = res
        print(key, res)
    gaps = pd.DataFrame(out).T
    summary = {c: lab.r(pd.to_numeric(gaps[c]).median(), 2) for c in gaps.columns if 'gap' in c}
    print('median across indices', summary)
    lab.save('h8_tax.json', {'per_index': out, 'median': summary})


if __name__ == '__main__':
    run()
