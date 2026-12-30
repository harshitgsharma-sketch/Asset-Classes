# Model court: Altcoins

Ethereum, XRP, BNB and Solana from `models/crypto-prices-monthly.csv` (2015-2026, each from its listing), pooled: the statistic is the average across the four coins. The Bitcoin filter input starts 2021-11.

Tests: rank correlation of each input's score with the next 12- and 36-month return (averaged; the model expects it to be negative), against 1,000 IAAFT surrogates; Holm within this model (8 tested inputs); halves; walk-forward cheap-minus-rich next-12-month median return. Method and thresholds: `scripts/research/model_court.py`. Not investment advice.

**Verdicts:** suggestive 4, earns 3, wrong way 1.
**Share of live weight by verdict:** suggestive 44%, earns 38%, wrong way 17%.

| Input | Bucket | Weight | Months | rho | p | Holm p | Shift p | Halves | Cheap / rich next 12 m | Verdict | Shadow weight |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 12-month change (%) (ETH, XRP, BNB, SOL pooled) | Timing | 4.50 | 315 | -0.43 | 0.004 | 0.020 | 0.043 | -0.56, -0.14 | +28% / -26% | **earns** | 1 (lenient 1) |
| Distance from all-time high (%) (ETH, XRP, BNB, SOL pooled) | Timing | 6.75 | 363 | -0.33 | 0.010 | 0.040 | 0.029 | -0.41, -0.71 | +93% / -34% | **earns** | 1 (lenient 1) |
| Price / 10-month average (~200-DMA) (ETH, XRP, BNB, SOL pooled) | Timing | 20.00 | 327 | -0.30 | 0.015 | 0.045 | 0.038 | -0.38, -0.14 | +12% / -31% | **earns** | 1 (lenient 1) |
| Price percentile in its own history (ETH, XRP, BNB, SOL pooled) | Valuation | 11.25 | 271 | -0.58 | <0.001 | 0.008 | 0.083 | -0.65, -0.72 | +80% / -33% | **suggestive** | 0.5 (lenient 0.5) |
| Price vs its 4-year average (%) (ETH, XRP, BNB, SOL pooled) | Valuation | 12.00 | 271 | -0.62 | <0.001 | 0.008 | 0.083 | -0.75, -0.69 | +81% / -40% | **suggestive** | 0.5 (lenient 0.5) |
| Price in BTC: percentile in its own history (ETH, XRP, BNB, SOL pooled) | Valuation | 6.75 | 271 | -0.45 | <0.001 | 0.008 | 0.083 | -0.65, -0.17 | +30% / -23% | **suggestive** | 0.5 (lenient 0.5) |
| Monthly RSI(14) (ETH, XRP, BNB, SOL pooled) | Timing | 6.00 | 307 | -0.26 | 0.050 | 0.100 | 0.286 | -0.29, -0.42 | +35% / -32% | **suggestive** | 0.5 (lenient 0.5) |
| Bitcoin model Filter bucket (macro, liquidity) (ETH, XRP, BNB, SOL pooled) | Filter | 14.00 | 200 | +0.47 | 1.000 | 1.000 | 1.000 | +0.50, +0.06 | -44% / -22% | **wrong way** | 0 (lenient 0) |
