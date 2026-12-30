# Paper portfolio: following the bands with real funds, costs and tax

Board upgrade D8. Rules, data and tax treatment: `scripts/paper_portfolio.py`. Not investment advice: a paper exercise to see whether acting on the bands would have paid after costs and tax.

## Funds used (cheapest direct plan per sleeve)

Expense ratios: AMFI, fallback values (`data/fund-ter.csv`, from `scripts/fetch_ter.py`).

| Sleeve | Fund | Expense ratio |
|---|---|---|
| equity | (fallback: data/fund-ter.csv missing) | 0.05% |
| gold | (fallback: data/fund-ter.csv missing) | 0.20% |
| debt | (fallback: data/fund-ter.csv missing) | 0.10% |

## Back-test, 2018-01 to 2026-11 (₹10,000 a month, 107 months, ₹10.7 lakh invested)

| Strategy | Value | After tax if sold | XIRR before tax | XIRR after tax | Tax paid on the way | Worst fall | Trades | Mix at the end (equity / gold / debt) |
|---|---|---|---|---|---|---|---|---|
| Board rule (bands, tranches) | ₹16.99 L | ₹16.32 L | 10.2% | 9.4% | ₹59,269 | -8.3% | 237 | 57 / 9 / 34 |
| Nifty 50 SIP | ₹18.83 L | ₹17.96 L | 12.5% | 11.5% | ₹0 | -29.1% | 107 | 100 / 0 / 0 |
| 70:30 equity:debt, yearly rebalance | ₹17.19 L | ₹16.39 L | 10.5% | 9.5% | ₹2,374 | -20.1% | 232 | 71 / 0 / 29 |
| 80:20 equity:gold, yearly rebalance | ₹20.15 L | ₹19.00 L | 14.0% | 12.7% | ₹53,505 | -20.7% | 232 | 84 / 16 / 0 |

**Read with care.** The scores for 2018-2026 are rebuilt with weights chosen in 2026, knowing this history, and the window holds one big fall (2020). Debt is a liquid-fund proxy at the repo rate. Gold tax is the brief's slab-rate rule, harsher than current law for long holdings. The live record below is the honest test.

## Live record from January 2027

`research/paper-portfolio/live.csv` gains one row per month once that month's scores exist (run by the daily Action); rows already written are never changed.
