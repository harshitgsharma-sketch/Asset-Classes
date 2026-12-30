# Model court: Bitcoin

Inputs 2018-2026 (`models/btc-inputs-monthly.csv`); outcome: Bitcoin in US dollars.

Tests: rank correlation of each input's score with the next 12- and 36-month return (averaged; the model expects it to be negative), against 1,000 IAAFT surrogates; Holm within this model (8 tested inputs); halves; walk-forward cheap-minus-rich next-12-month median return. Method and thresholds: `scripts/research/model_court.py`. Not investment advice.

**Verdicts:** untested 7, no evidence 4, earns 3, wrong way 1.
**Share of live weight by verdict:** untested 39%, no evidence 37%, earns 16%, wrong way 8%.

| Input | Bucket | Weight | Months | rho | p | Holm p | Shift p | Halves | Cheap / rich next 12 m | Verdict | Shadow weight |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Distance from ATH | Valuation | 14.00 | 96 | -0.67 | <0.001 | 0.008 | 0.016 | -0.66, -0.70 | +54% / -20% | **earns** | 1 (lenient 1) |
| Monthly RSI(14) | Timing | 6.00 | 82 | -0.65 | 0.003 | 0.018 | 0.021 | -0.62, -0.61 | +69% / +4% | **earns** | 1 (lenient 1) |
| Halving-cycle phase heat | Valuation | 6.75 | 96 | -0.57 | 0.009 | 0.045 | 0.016 | -0.56, -0.57 | +113% / -29% | **earns** | 1 (lenient 1) |
| Dollar index (DXY) | Filter | 14.00 | 50 | +0.57 | 0.995 | 1.000 | 1.000 | +0.54, +0.46 |  | **wrong way** | 0 (lenient 0) |
| Price / 200-week MA | Valuation | 20.00 | 51 | -0.81 | <0.001 | 0.008 | 0.059 | -0.76, -0.63 |  | **no evidence** | 0 (lenient 0.5) |
| Price / 200-day MA (Mayer) | Timing | 16.00 | 90 | -0.31 | 0.107 | 0.428 | 0.018 | -0.33, +0.15 | -14% / +69% | **no evidence** | 0 (lenient 0.5) |
| Expected Fed change next ~6m | Filter | 16.00 | 50 | -0.01 | 0.500 | 1.000 | 0.688 | -0.23, -0.63 |  | **no evidence** | 0 (lenient 0.5) |
| US 10-yr real yield (TIPS) | Filter | 12.00 | 50 | +0.08 | 0.607 | 1.000 | 0.438 | +0.47, -0.21 |  | **no evidence** | 0 (lenient 0.5) |
| MVRV (price / realized price) | Valuation | 25.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Puell multiple | Valuation | 5.06 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Perp funding, 30-d annualised | Timing | 10.50 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| US spot ETF net flow, month | Timing | 9.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Crypto Fear & Greed | Timing | 6.75 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Stablecoin supply, 3-m change | Timing | 5.06 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| US M2 YoY (liquidity proxy) | Filter | 5.06 | 38 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
