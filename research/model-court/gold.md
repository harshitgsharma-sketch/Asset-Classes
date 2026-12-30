# Model court: Gold

Inputs 2018-2026 (`models/gold-inputs-monthly.csv`); outcome: gold in US dollars. Eight or nine years is short: with overlapping 12- and 36-month windows there are only a handful of independent outcomes, so "no evidence" mostly means "not enough history to tell", not "useless".

Tests: rank correlation of each input's score with the next 12- and 36-month return (averaged; the model expects it to be negative), against 1,000 IAAFT surrogates; Holm within this model (18 tested inputs); halves; walk-forward cheap-minus-rich next-12-month median return. Method and thresholds: `scripts/research/model_court.py`. Not investment advice.

**Verdicts:** no evidence 16, untested 12, wrong way 2.
**Share of live weight by verdict:** no evidence 57%, untested 28%, wrong way 15%.

| Input | Bucket | Weight | Months | rho | p | Holm p | Shift p | Halves | Cheap / rich next 12 m | Verdict | Shadow weight |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Dollar index (DXY) | Timing | 14.00 | 50 | +0.54 | 0.974 | 1.000 | 1.000 | +0.55, +0.81 |  | **wrong way** | 0 (lenient 0) |
| US 10-yr real yield (TIPS) | Timing | 18.75 | 50 | +0.63 | 0.996 | 1.000 | 1.000 | +0.76, +0.36 |  | **wrong way** | 0 (lenient 0) |
| Central-bank buying, last qtr | Filter | 11.25 | 50 | -0.55 | 0.014 | 0.252 | 0.062 | -0.68, -0.11 |  | **no evidence** | 0 (lenient 0.5) |
| 10-yr term premium (ACM) | Valuation | 6.75 | 50 | -0.38 | 0.185 | 1.000 | 0.062 | -0.48, +0.34 |  | **no evidence** | 0 (lenient 0.5) |
| Yield curve 10y-2y | Timing | 5.91 | 50 | -0.48 | 0.196 | 1.000 | 0.062 | -0.71, -0.37 |  | **no evidence** | 0 (lenient 0.5) |
| Expected Fed change next ~6m | Timing | 20.00 | 50 | -0.44 | 0.241 | 1.000 | 0.062 | -0.53, +0.10 |  | **no evidence** | 0 (lenient 0.5) |
| Gold / industry AISC | Filter | 6.75 | 50 | -0.22 | 0.354 | 1.000 | 0.062 | -0.58, -0.41 |  | **no evidence** | 0 (lenient 0.5) |
| Gold / 200-day MA | Timing | 15.00 | 87 | -0.08 | 0.367 | 1.000 | 0.604 | -0.23, +0.17 | +11% / +37% | **no evidence** | 0 (lenient 0.5) |
| Gold / US CPI index | Valuation | 16.00 | 50 | -0.11 | 0.394 | 1.000 | 0.062 | -0.35, -0.41 |  | **no evidence** | 0 (lenient 0.5) |
| Gold / 200-week MA | Filter | 8.00 | 51 | -0.27 | 0.397 | 1.000 | 0.059 | -0.67, -0.35 |  | **no evidence** | 0 (lenient 0.5) |
| USD/INR 12-mo change | Timing | 9.00 | 50 | -0.13 | 0.402 | 1.000 | 1.000 | -0.41, +0.34 |  | **no evidence** | 0 (lenient 0.5) |
| Gold share of CB reserves | Filter | 6.00 | 50 | +0.17 | 0.556 | 1.000 | 0.312 | +0.18, -0.42 |  | **no evidence** | 0 (lenient 0.5) |
| Gold / Brent | Timing | 0.50 | 50 | +0.23 | 0.605 | 1.000 | 0.625 | +0.23, -0.42 |  | **no evidence** | 0 (lenient 0.5) |
| Distance from ATH | Timing | 4.50 | 96 | +0.24 | 0.619 | 1.000 | 0.790 | -0.65, +0.17 |  | **no evidence** | 0 (lenient 0.5) |
| Dow / Gold | Valuation | 6.75 | 50 | +0.21 | 0.643 | 1.000 | 0.375 | +0.13, -0.41 |  | **no evidence** | 0 (lenient 0.5) |
| Gold per $1T US M2 | Valuation | 5.06 | 50 | +0.29 | 0.661 | 1.000 | 0.750 | +0.39, -0.40 |  | **no evidence** | 0 (lenient 0.5) |
| US CPI YoY | Filter | 1.50 | 50 | +0.34 | 0.710 | 1.000 | 1.000 | +0.46, +0.05 |  | **no evidence** | 0 (lenient 0.5) |
| Gold / silver | Timing | 1.88 | 50 | +0.38 | 0.882 | 1.000 | 1.000 | +0.27, +0.34 |  | **no evidence** | 0 (lenient 0.5) |
| Gold ETF flow, last month | Timing | 14.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| CFTC managed-money net long | Timing | 10.50 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| China physical premium | Timing | 6.75 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Monthly RSI(14) | Timing | 6.00 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Geopolitical Risk Index | Timing | 3.75 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Gold share of global fin. assets | Filter | 2.81 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Gold volatility (GVZ) | Timing | 4.50 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| GDX/GLD 3-mo change | Timing | 3.38 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Z-score vs 3-yr trend | Timing | 4.50 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Hulbert Gold Newsletter Sentiment | Timing | 4.50 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Gold miners Bullish % Index | Timing | 1.12 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| JM Bullion Fear & Greed | Timing | 0.50 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
