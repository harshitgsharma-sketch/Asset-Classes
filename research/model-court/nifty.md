# Model court: Nifty 50

Inputs 2018-2026 (`models/nifty-inputs-monthly.csv`), outcome: the Nifty 50 price. P/E, P/B and dividend yield are tested over NSE history 2005-2026 against the total-return index instead, because the inputs file has only a few months of them.

Tests: rank correlation of each input's score with the next 12- and 36-month return (averaged; the model expects it to be negative), against 1,000 IAAFT surrogates; Holm within this model (29 tested inputs); halves; walk-forward cheap-minus-rich next-12-month median return. Method and thresholds: `scripts/research/model_court.py`. Not investment advice.

**Verdicts:** no evidence 25, untested 11, suggestive 2, wrong way 1, earns 1.
**Share of live weight by verdict:** no evidence 69%, untested 24%, suggestive 3%, wrong way 2%, earns 1%.

| Input | Bucket | Weight | Months | rho | p | Holm p | Shift p | Halves | Cheap / rich next 12 m | Verdict | Shadow weight |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Nifty dividend yield (NSE 2005-2026, TRI) | Valuation | 3.38 | 251 | -0.57 | <0.001 | 0.029 | 0.005 | -0.74, -0.31 | +40% / +8% | **earns** | 1 (lenient 1) |
| Nifty price-to-book (NSE 2005-2026, TRI) | Valuation | 5.06 | 251 | -0.36 | 0.003 | 0.084 | 0.005 | -0.38, -0.38 | +19% / +8% | **suggestive** | 0.5 (lenient 0.5) |
| Distance from ATH | Timing | 4.50 | 96 | -0.32 | 0.012 | 0.312 | 0.016 | -0.49, -0.38 | +10% / +7% | **suggestive** | 0.5 (lenient 0.5) |
| FII ownership (Nifty 500) | Valuation | 6.75 | 50 | +0.53 | 0.992 | 1.000 | 1.000 | -0.11, +0.18 |  | **wrong way** | 0 (lenient 0) |
| India-US 10y spread | Timing | 6.75 | 50 | -0.59 | 0.008 | 0.216 | 0.062 | -0.08, -0.32 |  | **no evidence** | 0 (lenient 0.5) |
| Nifty trailing PE (NSE 2005-2026, TRI) | Valuation | 18.75 | 251 | -0.28 | 0.017 | 0.425 | 0.005 | -0.75, +0.05 | +31% / +8% | **no evidence** | 0 (lenient 0.5) |
| Market cap / GDP | Valuation | 5.62 | 50 | -0.61 | 0.021 | 0.503 | 0.062 | -0.38, -0.15 |  | **no evidence** | 0 (lenient 0.5) |
| Nifty EPS growth, TTM YoY | Filter | 5.06 | 50 | -0.53 | 0.035 | 0.804 | 0.062 | +0.11, -0.46 |  | **no evidence** | 0 (lenient 0.5) |
| US high-yield OAS | Timing | 6.75 | 50 | -0.53 | 0.040 | 0.879 | 0.062 | -0.35, +0.02 |  | **no evidence** | 0 (lenient 0.5) |
| India VIX | Timing | 10.50 | 50 | -0.32 | 0.047 | 0.986 | 0.062 | +0.02, -0.52 |  | **no evidence** | 0 (lenient 0.5) |
| Corporate profit / GDP | Filter | 2.81 | 50 | -0.57 | 0.052 | 1.000 | 0.062 | +0.11, -0.63 |  | **no evidence** | 0 (lenient 0.5) |
| Nifty 3-yr CAGR | Filter | 4.50 | 60 | -0.30 | 0.130 | 1.000 | 0.231 | -0.47, +0.36 |  | **no evidence** | 0 (lenient 0.5) |
| Monthly RSI(14) | Timing | 6.00 | 95 | -0.34 | 0.156 | 1.000 | 0.049 | -0.03, -0.47 |  | **no evidence** | 0 (lenient 0.5) |
| Nifty / 200-day MA | Timing | 15.00 | 87 | -0.24 | 0.158 | 1.000 | 0.094 | -0.28, -0.23 | +10% / +6% | **no evidence** | 0 (lenient 0.5) |
| Equity MF net inflow, 3-m avg | Timing | 5.06 | 50 | -0.34 | 0.215 | 1.000 | 0.062 | -0.17, +0.10 |  | **no evidence** | 0 (lenient 0.5) |
| FII net flow, 3 m | Timing | 9.00 | 51 | -0.14 | 0.310 | 1.000 | 0.353 | +0.07, -0.12 |  | **no evidence** | 0 (lenient 0.5) |
| Nifty / 200-week MA | Filter | 8.00 | 51 | -0.11 | 0.330 | 1.000 | 0.176 | -0.42, +0.21 |  | **no evidence** | 0 (lenient 0.5) |
| Rupee REER (40-ccy) | Valuation | 4.50 | 50 | -0.11 | 0.334 | 1.000 | 0.250 | -0.34, +0.59 |  | **no evidence** | 0 (lenient 0.5) |
| Bank credit growth YoY | Timing | 2.81 | 50 | -0.11 | 0.350 | 1.000 | 0.062 | -0.16, -0.51 |  | **no evidence** | 0 (lenient 0.5) |
| BEER (10y G-sec / earnings yield) | Valuation | 20.00 | 56 | +0.04 | 0.548 | 1.000 | 1.000 | -0.26, +0.27 |  | **no evidence** | 0 (lenient 0.5) |
| Nifty / Gold (Rs/10 g parity) | Valuation | 1.88 | 50 | +0.12 | 0.602 | 1.000 | 0.750 | -0.23, +0.53 |  | **no evidence** | 0 (lenient 0.5) |
| 10y G-sec 6-m change | Timing | 14.00 | 50 | +0.34 | 0.838 | 1.000 | 1.000 | -0.03, -0.03 |  | **no evidence** | 0 (lenient 0.5) |
| Real GDP growth YoY | Filter | 5.06 | 50 | +0.20 | 0.858 | 1.000 | 0.562 | +0.17, +0.12 |  | **no evidence** | 0 (lenient 0.5) |
| Dollar index (DXY) | Timing | 7.88 | 50 | +0.31 | 0.861 | 1.000 | 0.938 | +0.20, +0.76 |  | **no evidence** | 0 (lenient 0.5) |
| Expected RBI repo change ~6m | Timing | 17.50 | 50 | +0.46 | 0.870 | 1.000 | 1.000 | -0.12, +0.06 |  | **no evidence** | 0 (lenient 0.5) |
| Manufacturing PMI | Timing | 4.50 | 50 | +0.30 | 0.871 | 1.000 | 1.000 | -0.03, +0.40 |  | **no evidence** | 0 (lenient 0.5) |
| India fwd-PE premium to MSCI EM | Valuation | 6.75 | 50 | +0.39 | 0.894 | 1.000 | 0.875 | +0.27, +0.32 |  | **no evidence** | 0 (lenient 0.5) |
| India CPI YoY | Timing | 5.91 | 50 | +0.50 | 0.929 | 1.000 | 1.000 | +0.08, +0.67 |  | **no evidence** | 0 (lenient 0.5) |
| Brent crude | Timing | 6.75 | 50 | +0.43 | 0.940 | 1.000 | 1.000 | +0.02, +0.58 |  | **no evidence** | 0 (lenient 0.5) |
| 12-m forward PE | Valuation | 13.12 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| EPS revisions 3-m (FY+1) | Timing | 13.12 | 5 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| % Nifty 500 above 200-DMA | Timing | 10.50 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Midcap 150 PE / Nifty PE | Timing | 6.75 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Shiller CAPE | Valuation | 5.62 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| System liquidity (LAF % NDTL) | Timing | 5.06 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Primary issuance, 3 m | Timing | 4.22 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| MTF book YoY | Timing | 4.22 | 12 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Promoter holding chg, 4 qtrs | Filter | 2.81 | 24 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Bank Nifty / Nifty 3-m rel. | Timing | 2.81 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
| Nifty put-call ratio (OI) | Timing | 1.88 | 0 |  |  |  |  |  |  | **untested** | 1 (lenient 1) |
