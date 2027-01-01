# One back-test, all 13 engines

Board upgrade #6. Method: `scripts/research/backtest.py`. Updated 2027-01-01. The same walk-forward tests for every engine whose score history exists: rank correlation of score with the next 12 months (the claim is negative: cheap before gains), tested against the score shifted in time; the sign in each half; the median 12-month result after a score of 35 or below against one above 65; and holding the asset by band against a constant holding at the same average exposure. Not investment advice.

**Read this first.** 5 of 13 engines can be tested on history in this repo, and all of them are **in-sample**: their cheap/rich lines and weights were set in 2026 knowing this history, so a pass is an upper bound. The first out-of-sample test is the [2027 pre-registration](../preregistration-2027/README.md). The other engines have two months of scores; each card says when a first test becomes possible.

## Report card

| Engine | Grade | History | Months with outcome | Rank corr. (p) | After ≤35 | After >65 | Timing beats same-exposure hold |
|---|---|---|---:|---|---|---|---|
| Gold | **No evidence** | 1 reading, 2018-01 to 2026-12 | 96 | +0.06 (0.676) | +12.9% (n 16) | -8.0% (n 2) | 1 of 1 |
| Nifty 50 | **No evidence** | 1 reading, 2018-01 to 2026-12 | 96 | -0.11 (0.371) | +38.7% (n 8) | +7.6% (n 16) | 0 of 1 |
| Bitcoin | **Some evidence** | 1 reading, 2018-01 to 2026-12 | 96 | -0.48 (0.158) | +69.1% (n 29) | -22.7% (n 19) | 0 of 1 |
| Commodities | **Evidence** | 7 readings, 2021-11 to 2026-12 | 287 | -0.47 (0.001) | +19.5% (n 55) | -25.6% (n 35) | 5 of 6 |
| Altcoins | **Evidence** | 4 readings, 2021-11 to 2027-01 | 200 | -0.54 (0.001) | +63.8% (n 31) | -32.3% (n 58) | 3 of 4 |
| Sector and size indices | Untested | 2 months of scores; first outcome 2027-11, testable from 2031-10 | 0 | — | — | — | — |
| ↳ proxy: NSE valuation only | Evidence (proxy) | 10 indices, 2005–2026 | 1647 | -0.28 (0.001) | +21.7% (n 349) | +8.8% (n 884) | 7 of 10 |
| Factor indices | Untested | 2 months of scores; first outcome 2027-11, testable from 2031-10 | 0 | — | — | — | — |
| Nifty 500 stocks | Untested | 2 months of scores; first outcome 2027-11, testable from 2031-10 | 0 | — | — | — | — |
| Global indices | Untested | 2 months of scores; first outcome 2027-11, testable from 2031-10 | 0 | — | — | — | — |
| Asset classes | Untested | 2 months of scores; first outcome 2027-11, testable from 2031-10 | 0 | — | — | — | — |
| Fixed income | Untested | 2 months of scores; first outcome 2027-11, testable from 2031-10 | 0 | — | — | — | — |
| Carry | Untested | 2 months of scores; first outcome 2027-11, testable from 2031-10 | 0 | — | — | — | — |
| Real assets | Untested | 2 months of scores; first outcome 2027-11, testable from 2031-10 | 0 | — | — | — | — |

Rank corr.: pooled Spearman of score with the next 12-month return (each reading ranked within itself); p: one-sided, scores circularly shifted 12+ months against fixed outcomes (1,000 draws). After ≤35 / >65: median next-12-month price change and months. Timing: readings where holding by band (100/100/75/50/25/0%) earned more a year than a constant holding at the same average exposure, no costs.

Grades: **Evidence** = negative rank correlation with p < 0.05, right sign in both halves of most readings, cheap beats rich, timing beats its matched hold in most readings; **Some evidence** = negative with p < 0.20 and cheap beats rich; **Wrong way** = positive with p < 0.05; **Untested** = under 48 months with an outcome.

## Gold

| Reading | Months | Rank corr. | Halves | After ≤35 (up) | After >65 (up) | Band timing / same-exposure hold / buy and hold, a year | Worst fall, timing / hold |
|---|---:|---:|---|---|---|---|---|
| Gold | 96 | +0.06 | -0.23 / +0.24 | +12.9% (75% up, n 16) | -8.0% (0% up, n 2) | +9.2% / +8.3% / +11.9% (exposure 69%) | -14% / -22% |

## Nifty 50

| Reading | Months | Rank corr. | Halves | After ≤35 (up) | After >65 (up) | Band timing / same-exposure hold / buy and hold, a year | Worst fall, timing / hold |
|---|---:|---:|---|---|---|---|---|
| Nifty 50 | 96 | -0.11 | -0.21 / -0.04 | +38.7% (100% up, n 8) | +7.6% (75% up, n 16) | +5.3% / +5.7% / +9.8% (exposure 55%) | -26% / -17% |

## Bitcoin

| Reading | Months | Rank corr. | Halves | After ≤35 (up) | After >65 (up) | Band timing / same-exposure hold / buy and hold, a year | Worst fall, timing / hold |
|---|---:|---:|---|---|---|---|---|
| Bitcoin | 96 | -0.48 | -0.49 / -0.49 | +69.1% (97% up, n 29) | -22.7% (32% up, n 19) | +14.1% / +17.6% / +19.2% (exposure 66%) | -59% / -56% |

## Commodities

| Reading | Months | Rank corr. | Halves | After ≤35 (up) | After >65 (up) | Band timing / same-exposure hold / buy and hold, a year | Worst fall, timing / hold |
|---|---:|---:|---|---|---|---|---|
| Silver | 50 | +0.19 | -0.04 / -0.29 | +28.8% (100% up, n 4) | -33.5% (0% up, n 2) | +10.2% / +9.8% / +12.8% (exposure 67%) | -25% / -40% |
| Brent | 38 | -0.84 | -0.85 / -0.88 | +47.3% (100% up, n 9) | -24.7% (0% up, n 1) | +10.1% / +2.3% / +1.5% (exposure 69%) | -22% / -26% |
| Copper | 0 | — | — | — | — | too few months with a price and a 12-month outcome | — |
| Aluminium | 50 | -0.29 | -0.69 / -0.70 | — (— up, n 0) | -13.9% (0% up, n 8) | +0.1% / +0.2% / -0.7% (exposure 51%) | -15% / -22% |
| Zinc | 49 | -0.65 | -0.68 / -0.64 | +18.6% (91% up, n 11) | -19.5% (0% up, n 8) | +3.7% / +2.1% / +2.4% (exposure 62%) | -26% / -31% |
| Ironore | 50 | -0.81 | -0.84 / -0.84 | +9.2% (82% up, n 11) | -25.5% (0% up, n 3) | +4.0% / -0.7% / -1.7% (exposure 76%) | -25% / -32% |
| Natgas | 50 | -0.53 | -0.67 / -0.72 | +19.8% (60% up, n 20) | -52.9% (15% up, n 13) | +11.4% / -2.3% / -11.5% (exposure 68%) | -52% / -66% |

## Altcoins

| Reading | Months | Rank corr. | Halves | After ≤35 (up) | After >65 (up) | Band timing / same-exposure hold / buy and hold, a year | Worst fall, timing / hold |
|---|---:|---:|---|---|---|---|---|
| Ethereum | 51 | -0.53 | -0.45 / -0.48 | +28.4% (67% up, n 3) | -44.7% (0% up, n 10) | +9.6% / -5.2% / -17.2% (exposure 63%) | -46% / -51% |
| XRP | 51 | -0.68 | -0.60 / -0.67 | +63.8% (100% up, n 11) | -44.0% (0% up, n 12) | +21.7% / +7.5% / -1.6% (exposure 66%) | -51% / -57% |
| BNB | 51 | -0.55 | -0.81 / -0.28 | — (— up, n 0) | -13.5% (32% up, n 19) | +13.3% / +2.4% / -3.5% (exposure 46%) | -22% / -31% |
| Solana | 47 | -0.41 | -0.54 / +0.30 | +359.5% (65% up, n 17) | -1.2% (47% up, n 17) | -11.1% / +1.0% / -15.7% (exposure 66%) | -85% / -71% |

## Sector and size indices

**Proxy (proxy: NSE valuation only).** ten NSE indices 2005-2026 scored on valuation alone (research/board-lab/lab.py): a stand-in for the valuation side of this engine, not the engine.

| Reading | Months | Rank corr. | Halves | After ≤35 (up) | After >65 (up) | Band timing / same-exposure hold / buy and hold, a year | Worst fall, timing / hold |
|---|---:|---:|---|---|---|---|---|
| Nifty Auto | 114 | -0.14 | -0.28 / -0.46 | +13.1% (63% up, n 27) | +9.6% (76% up, n 42) | +3.3% / +4.7% / +17.4% (exposure 25%) | -53% / -18% |
| Nifty Bank | 192 | -0.55 | -0.67 / -0.46 | +33.6% (90% up, n 39) | +5.1% (60% up, n 86) | +8.5% / +6.6% / +15.3% (exposure 38%) | -20% / -26% |
| Nifty FMCG | 192 | -0.38 | -0.62 / -0.43 | +24.6% (100% up, n 2) | +12.6% (86% up, n 155) | +2.7% / +2.6% / +15.5% (exposure 17%) | -20% / -6% |
| Nifty IT | 192 | -0.28 | -0.46 / -0.26 | +13.9% (80% up, n 56) | +8.2% (59% up, n 70) | +6.6% / +6.5% / +13.5% (exposure 44%) | -20% / -32% |
| Nifty Metal | 114 | -0.31 | -0.48 / -0.75 | +46.1% (84% up, n 19) | +14.8% (71% up, n 82) | +2.4% / +2.2% / +13.4% (exposure 12%) | -45% / -13% |
| Midcap 150 (Midcap 100 valuation) | 186 | -0.23 | -0.27 / -0.45 | +13.5% (74% up, n 47) | +8.4% (77% up, n 92) | +5.6% / +6.0% / +17.0% (exposure 32%) | -32% / -29% |
| Nifty 50 | 192 | -0.30 | -0.38 / -0.30 | +17.2% (95% up, n 38) | +7.9% (75% up, n 84) | +5.8% / +5.5% / +13.6% (exposure 38%) | -18% / -24% |
| Nifty Pharma | 186 | -0.25 | +0.13 / -0.55 | +24.0% (80% up, n 61) | +3.0% (56% up, n 78) | +6.2% / +5.8% / +13.9% (exposure 40%) | -21% / -19% |
| Nifty Realty | 161 | +0.03 | -0.34 / -0.10 | +17.5% (63% up, n 51) | +5.7% (54% up, n 93) | +1.9% / +2.2% / +0.2% (exposure 28%) | -51% / -40% |
| Smallcap 250 (Smallcap 100 valuation) | 118 | -0.25 | -0.33 / -0.43 | +40.6% (100% up, n 9) | +5.5% (61% up, n 102) | +3.7% / +1.4% / +15.6% (exposure 8%) | -9% / -9% |

