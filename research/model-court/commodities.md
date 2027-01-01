# Model court: Commodities

Silver, Brent and copper inputs 2021-2026 (`models/commodities-inputs-monthly.csv`): too short for most tests. Aluminium, zinc, iron ore and natural gas are scored from their own price history 2000-2026 (`models/commodity-prices-monthly.csv`), so their price-based inputs are testable.

Tests: rank correlation of each input's score with the next 12- and 36-month return (averaged; the model expects it to be negative), against 1,000 IAAFT surrogates; Holm within this model (44 tested inputs); halves; walk-forward cheap-minus-rich next-12-month median return. Method and thresholds: `scripts/research/model_court.py`. Not investment advice.

**Verdicts:** no evidence 31, untested 31, suggestive 10, earns 2, wrong way 1.
**Share of live weight by verdict:** no evidence 42%, untested 39%, suggestive 14%, earns 3%, wrong way 1%.

| Input | Bucket | Weight | Months | rho | p | Holm p | Shift p | Halves | Cheap / rich next 12 m | Verdict | Shadow weight |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Natgas: Price percentile in its own 10-year record (nominal) | Valuation | 17.50 | 253 | -0.51 | <0.001 | 0.044 | 0.005 | -0.40, -0.58 | +9% / -26% | **earns** | 1 (lenient 1) |
| Natgas: Price vs its 10-year average (nominal, %) | Valuation | 6.75 | 253 | -0.46 | <0.001 | 0.044 | 0.005 | -0.41, -0.50 | +11% / -40% | **earns** | 1 (lenient 1) |
| Zinc: Price vs its 10-year average (nominal, %) | Valuation | 6.75 | 252 | -0.61 | 0.003 | 0.120 | 0.005 | -0.52, -0.76 | +12% / -17% | **suggestive** | 0.5 (lenient 0.5) |
| Natgas: 12-m price change (%) | Filter | 4.50 | 300 | -0.36 | 0.004 | 0.156 | 0.004 | -0.27, -0.47 | +13% / -10% | **suggestive** | 0.5 (lenient 0.5) |
| Zinc: Price percentile in its own 10-year record (nominal) | Valuation | 17.50 | 252 | -0.46 | 0.009 | 0.342 | 0.005 | -0.27, -0.75 | +12% / -9% | **suggestive** | 0.5 (lenient 0.5) |
| Natgas: Price / 200-week MA (46-month proxy) | Filter | 12.00 | 267 | -0.37 | 0.010 | 0.370 | 0.004 | -0.19, -0.53 | +14% / -38% | **suggestive** | 0.5 (lenient 0.5) |
| Natgas: Price / 200-day MA (10-month proxy) | Timing | 20.00 | 303 | -0.25 | 0.019 | 0.683 | 0.004 | -0.20, -0.34 | +6% / -19% | **suggestive** | 0.5 (lenient 0.5) |
| Natgas: Monthly RSI(14) | Timing | 6.00 | 298 | -0.30 | 0.025 | 0.874 | 0.004 | -0.11, -0.54 | +9% / -25% | **suggestive** | 0.5 (lenient 0.5) |
| Zinc: Price / 200-week MA (46-month proxy) | Filter | 12.00 | 266 | -0.40 | 0.033 | 1.000 | 0.004 | -0.22, -0.69 | +16% / -16% | **suggestive** | 0.5 (lenient 0.5) |
| Aluminium: Price / 200-week MA (46-month proxy) | Filter | 12.00 | 267 | -0.33 | 0.039 | 1.000 | 0.004 | -0.25, -0.55 | +7% / -11% | **suggestive** | 0.5 (lenient 0.5) |
| Aluminium: Price vs its 10-year average (nominal, %) | Valuation | 6.75 | 253 | -0.40 | 0.053 | 1.000 | 0.032 | -0.38, -0.39 | +6% / -8% | **suggestive** | 0.5 (lenient 0.5) |
| Zinc: Monthly RSI(14) | Timing | 6.00 | 297 | -0.32 | 0.053 | 1.000 | 0.004 | -0.18, -0.56 | +24% / +20% | **suggestive** | 0.5 (lenient 0.5) |
| Silver: US 10-yr real yield (TIPS) [= gold i01] | Timing | 10.50 | 50 | +0.58 | 0.987 | 1.000 | 1.000 | +0.64, +0.22 |  | **wrong way** | 0 (lenient 0) |
| Brent: Brent / US CPI x100 (real price) | Valuation | 17.50 | 50 | -0.75 | <0.001 | 0.044 | 0.062 | -0.84, -0.85 |  | **no evidence** | 0 (lenient 0.5) |
| Brent: Gold / Brent (high = oil cheap vs gold) [= gold i30] | Valuation | 1.50 | 50 | -0.72 | <0.001 | 0.044 | 0.062 | -0.82, -0.82 |  | **no evidence** | 0 (lenient 0.5) |
| Silver: Gold / silver ratio (high = silver cheap) | Valuation | 17.50 | 50 | -0.51 | 0.045 | 1.000 | 0.062 | -0.45, -0.81 |  | **no evidence** | 0 (lenient 0.5) |
| Aluminium: Monthly RSI(14) | Timing | 6.00 | 298 | -0.27 | 0.074 | 1.000 | 0.004 | -0.15, -0.46 | +6% / +7% | **no evidence** | 0 (lenient 0.5) |
| Aluminium: 12-m price change (%) | Filter | 4.50 | 300 | -0.23 | 0.106 | 1.000 | 0.056 | -0.10, -0.45 | +4% / +8% | **no evidence** | 0 (lenient 0.5) |
| Aluminium: Price percentile in its own 10-year record (nominal) | Valuation | 17.50 | 253 | -0.30 | 0.109 | 1.000 | 0.096 | -0.20, -0.41 | +6% / -6% | **no evidence** | 0 (lenient 0.5) |
| Ironore: USD/INR 12-m change | Timing | 9.00 | 50 | -0.42 | 0.117 | 1.000 | 0.250 | -0.54, -0.08 |  | **no evidence** | 0 (lenient 0.5) |
| Brent: Dollar index (DXY) [= gold i04] | Timing | 4.50 | 50 | -0.30 | 0.133 | 1.000 | 0.188 | -0.14, -0.80 |  | **no evidence** | 0 (lenient 0.5) |
| Aluminium: Price / 200-day MA (10-month proxy) | Timing | 20.00 | 303 | -0.16 | 0.143 | 1.000 | 0.093 | -0.10, -0.28 | -3% / +8% | **no evidence** | 0 (lenient 0.5) |
| Silver: Expected Fed change next ~6m [= gold i02] | Timing | 14.00 | 50 | -0.49 | 0.158 | 1.000 | 0.062 | -0.44, +0.08 |  | **no evidence** | 0 (lenient 0.5) |
| Ironore: Price vs its 10-year average (nominal, %) | Valuation | 6.75 | 253 | -0.25 | 0.158 | 1.000 | 0.068 | +0.17, -0.75 | +6% / -28% | **no evidence** | 0 (lenient 0.5) |
| Zinc: 12-m price change (%) | Filter | 4.50 | 299 | -0.21 | 0.165 | 1.000 | 0.113 | -0.03, -0.48 | +8% / +15% | **no evidence** | 0 (lenient 0.5) |
| Silver: Distance from all-time high | Timing | 4.50 | 50 | -0.28 | 0.249 | 1.000 | 0.062 |  |  | **no evidence** | 0 (lenient 0.5) |
| Zinc: Price / 200-day MA (10-month proxy) | Timing | 20.00 | 302 | -0.09 | 0.317 | 1.000 | 0.295 | +0.07, -0.32 | +5% / +19% | **no evidence** | 0 (lenient 0.5) |
| Ironore: Price percentile in its own 10-year record (nominal) | Valuation | 17.50 | 253 | -0.15 | 0.317 | 1.000 | 0.201 | +0.35, -0.73 | +6% / -25% | **no evidence** | 0 (lenient 0.5) |
| Natgas: Dollar index (DXY) | Timing | 4.50 | 50 | -0.11 | 0.379 | 1.000 | 0.688 | -0.27, +0.56 |  | **no evidence** | 0 (lenient 0.5) |
| Silver: Silver / US CPI x100 (real price) | Valuation | 14.00 | 50 | -0.07 | 0.386 | 1.000 | 0.062 | -0.51, -0.09 |  | **no evidence** | 0 (lenient 0.5) |
| Silver: USD/INR 12-m change [= gold i13] | Timing | 9.00 | 50 | -0.14 | 0.392 | 1.000 | 1.000 | -0.32, -0.02 |  | **no evidence** | 0 (lenient 0.5) |
| Ironore: 12-m price change (%) | Filter | 4.50 | 300 | -0.03 | 0.429 | 1.000 | 0.564 | -0.03, -0.09 | +2% / +4% | **no evidence** | 0 (lenient 0.5) |
| Ironore: Price / 200-week MA (46-month proxy) | Filter | 12.00 | 267 | -0.02 | 0.481 | 1.000 | 0.571 | +0.14, -0.27 | +2% / -10% | **no evidence** | 0 (lenient 0.5) |
| Zinc: Dollar index (DXY) | Timing | 4.50 | 49 | +0.03 | 0.500 | 1.000 | 0.867 | +0.10, -0.68 |  | **no evidence** | 0 (lenient 0.5) |
| Ironore: Price / 200-day MA (10-month proxy) | Timing | 20.00 | 303 | +0.01 | 0.519 | 1.000 | 0.625 | -0.00, -0.05 | +2% / +4% | **no evidence** | 0 (lenient 0.5) |
| Silver: Gold model Valuation bucket (import; monetary-metal level) | Valuation | 6.75 | 50 | +0.06 | 0.522 | 1.000 | 0.062 | -0.33, -0.01 |  | **no evidence** | 0 (lenient 0.5) |
| Brent: USD/INR 12-m change [= gold i13] | Timing | 9.00 | 50 | +0.06 | 0.539 | 1.000 | 1.000 | +0.06, -0.47 |  | **no evidence** | 0 (lenient 0.5) |
| Aluminium: USD/INR 12-m change | Timing | 9.00 | 50 | +0.07 | 0.559 | 1.000 | 1.000 | -0.07, -0.13 |  | **no evidence** | 0 (lenient 0.5) |
| Zinc: USD/INR 12-m change | Timing | 9.00 | 49 | +0.22 | 0.626 | 1.000 | 1.000 | +0.21, -0.44 |  | **no evidence** | 0 (lenient 0.5) |
| Aluminium: Dollar index (DXY) | Timing | 4.50 | 50 | +0.18 | 0.638 | 1.000 | 1.000 | +0.37, -0.34 |  | **no evidence** | 0 (lenient 0.5) |
| Ironore: Monthly RSI(14) | Timing | 6.00 | 298 | +0.09 | 0.641 | 1.000 | 0.795 | +0.16, -0.13 |  | **no evidence** | 0 (lenient 0.5) |
| Natgas: USD/INR 12-m change | Timing | 9.00 | 50 | +0.35 | 0.784 | 1.000 | 1.000 | +0.23, +0.55 |  | **no evidence** | 0 (lenient 0.5) |
| Ironore: Dollar index (DXY) | Timing | 4.50 | 50 | +0.24 | 0.844 | 1.000 | 0.875 | +0.31, -0.14 |  | **no evidence** | 0 (lenient 0.5) |
| Silver: Dollar index (DXY) [= gold i04] | Timing | 10.50 | 50 | +0.41 | 0.928 | 1.000 | 1.000 | +0.61, +0.21 |  | **no evidence** | 0 (lenient 0.5) |
| Silver: INR price vs its 36-m average (%) | Valuation | 6.75 | 15 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Silver: Silver / 200-day MA (10-month proxy) | Timing | 20.00 | 41 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Silver: Monthly RSI(14) of silver | Timing | 6.00 | 36 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Silver: COMEX silver non-commercial net long (% OI) | Timing | 10.50 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Silver: Global silver ETP flow, last month | Timing | 5.06 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Silver: J.P. Morgan Global Manufacturing PMI (industrial demand) | Timing | 5.06 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Silver: Silver / 200-week MA (46-month proxy) | Filter | 12.00 | 5 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Silver: Silver market balance, current year (Silver Institute; - = deficit) | Filter | 6.75 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Silver: Silver USD 12-m change | Filter | 4.50 | 38 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Brent: Brent / 200-day MA (10-month proxy) | Timing | 20.00 | 41 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Brent: Monthly RSI(14) of Brent | Timing | 6.00 | 36 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Brent: Brent 1st minus 12th month spread (+ = backwardation) | Timing | 9.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Brent: EIA STEO global stock change, next 2 qtrs (+ = build) | Timing | 11.25 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Brent: J.P. Morgan Global Manufacturing PMI | Timing | 5.06 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Brent: Brent / 200-week MA (46-month proxy) | Filter | 12.00 | 5 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Brent: Brent USD 12-m change | Filter | 4.50 | 38 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: Copper / US CPI (real price, $/t per CPI point) | Valuation | 17.50 | 1 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: Copper ($/lb) / gold ($/oz) x1000 (low = copper cheap vs gold) | Valuation | 2.81 | 1 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: COMEX copper non-commercial net long (% OI) | Timing | 10.50 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: ICSG refined balance, next year (+ = surplus) | Timing | 9.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: Distance from all-time high | Timing | 4.50 | 1 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: Dollar index (DXY) [= gold i04] | Timing | 4.50 | 1 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: USD/INR 12-m change [= gold i13] | Timing | 9.00 | 1 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: J.P. Morgan Global Manufacturing PMI | Timing | 9.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: Copper / 200-day MA (10-month proxy) | Timing | 20.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: ICSG refined balance, current year (+ = surplus) | Filter | 5.06 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Copper: Copper / 200-week MA (46-month proxy) | Filter | 12.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Aluminium: Global Manufacturing PMI | Timing | 9.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Zinc: Global Manufacturing PMI | Timing | 9.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Ironore: Global Manufacturing PMI | Timing | 9.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Natgas: Global Manufacturing PMI | Timing | 4.50 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
