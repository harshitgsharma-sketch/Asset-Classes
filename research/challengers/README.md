# Challenger engines (shadow)

Enhancement #3. Slimmer versions of each engine that keep weight only on inputs with a record, run in shadow next to the live engine. Method, rules and limits: [`scripts/research/challengers.py`](../../scripts/research/challengers.py). **No live score changes.**

- **Walk-forward**: each month, an input keeps its weight only if, on outcomes already known at the time, a rich score had come before lower 12-month returns (rank correlation -0.10 or below). Between -0.10 and +0.10 it is halved; at +0.10 or above it is dropped. Fewer than 36 known outcomes: kept. No hindsight.
- **Court (strict)**: the [model court](../model-court/README.md)'s strict weights. They were chosen on the whole history, so their back-test below is **in-sample** and flatters them.

## Back-test: how well each version ranked the next 12 months

Rank correlation of score with the next 12-month return (more negative = better: rich scores came before lower returns), over months after the walk-forward rule could first judge an input and whose outcome is known. Edge = median annualised 12-month return after a score of 35 or below minus after 65 or above.

| Reading | Months graded | Live rho | Walk-forward rho | Live edge | Walk-forward edge | Court rho, in-sample (months) | Court edge, in-sample |
|---|---|---|---|---|---|---|---|
| Gold | 49 (2021-12 to 2025-12) | +0.24 | +0.45 | – | – | – (0) | – |
| Nifty 50 | 49 (2021-12 to 2025-12) | -0.05 | -0.13 | – | – | +0.42 (49) | – |
| Bitcoin | 49 (2021-12 to 2025-12) | -0.50 | -0.51 | +92% | +107% | -0.43 (49) | +60% |
| Silver | 3 | – | – | – | – | – | – |
| Brent | 3 | – | – | – | – | – | – |
| Copper | 0 | – | – | – | – | – | – |
| Aluminium | 253 (2004-12 to 2025-12) | -0.18 | -0.18 | +8% | +8% | -0.32 (253) | +19% |
| Zinc | 252 (2004-12 to 2025-11) | -0.19 | -0.36 | +17% | +47% | -0.33 (252) | +51% |
| Ironore | 253 (2004-12 to 2025-12) | -0.12 | -0.12 | +12% | +9% | – (0) | – |
| Natgas | 253 (2004-12 to 2025-12) | -0.36 | -0.36 | +52% | +49% | -0.36 (253) | +47% |
| Ethereum | 76 (2019-10 to 2026-01) | -0.44 | -0.38 | +337% | +224% | -0.48 (76) | +135% |
| XRP | 76 (2019-10 to 2026-01) | -0.69 | -0.73 | +192% | +240% | -0.68 (76) | +154% |
| BNB | 76 (2019-10 to 2026-01) | -0.44 | -0.35 | – | – | -0.43 (76) | +168% |
| Solana | 47 (2022-03 to 2026-01) | -0.34 | -0.41 | +319% | +468% | -0.35 (47) | +383% |

Of 11 readings with enough graded months, the walk-forward challenger ranked the next 12 months **better** than live for 4, **worse** for 3 and about the same (within 0.02) for 4. Monthly windows overlap, so a dozen graded months hold roughly one independent outcome: read these as leanings, not verdicts.

## Latest month: live vs challengers

Rebuilt scores (the court's way, before vetoes and special rules); the ledger stores them on the published scale.

| Reading | Month | Live | Walk-forward | Court (strict) | Walk-forward in another band (months) | Inputs kept / halved / dropped today |
|---|---|---|---|---|---|---|
| Gold | 2026-12 | 51.1 Hold | 43.6 Accumulate | 52.1 Hold | 8 of 108 | 16 / 0 / 14 |
| Nifty 50 | 2026-12 | 52.8 Hold | 53.0 Hold | 49.7 Accumulate | 5 of 108 | 25 / 4 / 11 |
| Bitcoin | 2026-12 | 27.0 Buy | 29.2 Buy | 24.8 Buy | 5 of 108 | 11 / 2 / 2 |
| Silver | 2026-12 | 36.9 Accumulate | 27.2 Buy | 23.3 Buy | 3 of 62 | 10 / 1 / 6 |
| Brent | 2026-12 | 57.5 Hold | 57.5 Hold | 60.2 Hold | 0 of 50 | 11 / 0 / 0 |
| Copper | 2026-12 | 55.1 Hold | 55.1 Hold | 55.1 Hold | 0 of 2 | 11 / 0 / 0 |
| Aluminium | 2026-12 | 39.5 Accumulate | 38.3 Accumulate | 40.5 Accumulate | 64 of 265 | 5 / 3 / 1 |
| Zinc | 2026-11 | 62.1 Hold | 63.8 Hold | 57.1 Hold | 118 of 264 | 6 / 1 / 2 |
| Ironore | 2026-12 | 21.4 Buy | 19.7 Strong buy | 36.8 Accumulate | 71 of 265 | 3 / 5 / 1 |
| Natgas | 2026-12 | 32.7 Buy | 31.2 Buy | 29.3 Buy | 3 of 265 | 7 / 1 / 1 |
| Ethereum | 2027-01 | 22.4 Buy | 22.5 Buy | 20.4 Buy | 11 of 88 | 6 / 1 / 1 |
| XRP | 2027-01 | 19.6 Strong buy | 20.0 Strong buy | 22.3 Buy | 16 of 88 | 6 / 1 / 1 |
| BNB | 2027-01 | 35.4 Accumulate | 35.9 Accumulate | 30.7 Buy | 14 of 88 | 6 / 1 / 1 |
| Solana | 2027-01 | 19.8 Strong buy | 19.9 Strong buy | 16.9 Strong buy | 12 of 59 | 6 / 1 / 1 |

## Inputs the walk-forward rule drops today

Known record says a rich score of these inputs came before **higher** 12-month returns so far (rank correlation +0.10 or above).

- **US 10-yr real yield (TIPS)** (Gold): rho +0.72; court verdict weight 0.0
- **Dollar index (DXY)** (Gold): rho +0.50; court verdict weight 0.0
- **Gold / US CPI index** (Gold): rho +0.26; court verdict weight 0.0
- **Gold / 200-day MA** (Gold): rho +0.22; court verdict weight 0.0
- **Gold per $1T US M2** (Gold): rho +0.40; court verdict weight 0.0
- **Gold / industry AISC** (Gold): rho +0.14; court verdict weight 0.0
- **Dow / Gold** (Gold): rho +0.23; court verdict weight 0.0
- **USD/INR 12-mo change** (Gold): rho +0.51; court verdict weight 0.0
- **Gold share of CB reserves** (Gold): rho +0.37; court verdict weight 0.0
- **Gold / 200-week MA** (Gold): rho +0.14; court verdict weight 0.0
- **US CPI YoY** (Gold): rho +0.56; court verdict weight 0.0
- **Distance from ATH** (Gold): rho +0.23; court verdict weight 0.0
- **Gold / silver** (Gold): rho +0.51; court verdict weight 0.0
- **Gold / Brent** (Gold): rho +0.33; court verdict weight 0.0
- **Expected RBI repo change ~6m** (Nifty 50): rho +0.32; court verdict weight 0.0
- **10y G-sec 6-m change** (Nifty 50): rho +0.14; court verdict weight 0.0
- **FII net flow, 3 m** (Nifty 50): rho +0.16; court verdict weight 0.0
- **Dollar index (DXY)** (Nifty 50): rho +0.48; court verdict weight 0.0
- **Brent crude** (Nifty 50): rho +0.47; court verdict weight 0.0
- **FII ownership (Nifty 500)** (Nifty 50): rho +0.43; court verdict weight 0.0
- **India CPI YoY** (Nifty 50): rho +0.52; court verdict weight 0.0
- **Real GDP growth YoY** (Nifty 50): rho +0.33; court verdict weight 0.0
- **Manufacturing PMI** (Nifty 50): rho +0.22; court verdict weight 0.0
- **Nifty 3-yr CAGR** (Nifty 50): rho +0.22; court verdict weight 0.0
- **Nifty / Gold (Rs/10 g parity)** (Nifty 50): rho +0.32; court verdict weight 0.0
- **Dollar index (DXY)** (Bitcoin): rho +0.47; court verdict weight 0.0
- **US M2 YoY (liquidity proxy)** (Bitcoin): rho +0.92; court verdict weight 1.0
- **Silver / US CPI x100 (real price)** (Silver): rho +0.20; court verdict weight 0.0
- **Gold model Valuation bucket (import; monetary-metal level)** (Silver): rho +0.28; court verdict weight 0.0
- **US 10-yr real yield (TIPS) [= gold i01]** (Silver): rho +0.61; court verdict weight 0.0
- **Dollar index (DXY) [= gold i04]** (Silver): rho +0.33; court verdict weight 0.0
- **USD/INR 12-m change [= gold i13]** (Silver): rho +0.35; court verdict weight 0.0
- **Silver USD 12-m change** (Silver): rho +0.22; court verdict weight 1.0
- **USD/INR 12-m change** (Aluminium): rho +0.34; court verdict weight 0.0
- **Price / 200-day MA (10-month proxy)** (Zinc): rho +0.13; court verdict weight 0.0
- **USD/INR 12-m change** (Zinc): rho +0.37; court verdict weight 0.0
- **Dollar index (DXY)** (Ironore): rho +0.13; court verdict weight 0.0
- **USD/INR 12-m change** (Natgas): rho +0.64; court verdict weight 0.0
- **Bitcoin model Filter bucket (macro, liquidity)** (altcoins, pooled): rho +0.32; court verdict weight 0.0

## Forward contest

From the 5th of each month, after the monthly model run, the daily refresh appends that month to [`ledger.csv`](ledger.csv) (append-only; 0 rows added this run). Proposed promotion rule: after 24 ledger months, a challenger replaces its live engine only if it ranks the 12-month outcomes better in both halves of them. Switching is the owner's call.

## Limits

- Gold, Nifty 50 and Bitcoin have inputs from 2018, so the walk-forward rule first judges in 2022 and only about four years are graded. Commodities and altcoins have longer price histories but short macro inputs.
- Rebuilt live scores are the court's reconstruction: close to, but not exactly, the published scores (vetoes and euphoria rules are not applied).
- Thresholds (36 outcomes, ±0.10) are set once here, not tuned; changing them after seeing results would bring hindsight back.
