# Model court: Altcoins

Ethereum, XRP, BNB and Solana from `models/crypto-prices-monthly.csv` (2015-2026, each from its listing), pooled: the statistic is the average across the four coins. The Bitcoin filter input starts 2021-11.

Tests: rank correlation of each input's score with the next 12- and 36-month return (averaged; the model expects it to be negative), against 1,000 IAAFT surrogates; Holm within this model (8 tested inputs); halves; walk-forward cheap-minus-rich next-12-month median return. Method and thresholds: `scripts/research/model_court.py`. Not investment advice.

**Verdicts:** suggestive 4, earns 2, no evidence 1, wrong way 1.
**Share of live weight by verdict:** suggestive 61%, wrong way 17%, earns 14%, no evidence 8%.

| Input | Bucket | Weight | Months | rho | p | Holm p | Shift p | Halves | Cheap / rich next 12 m | Verdict | Shadow weight |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 12-month change (%) (ETH, XRP, BNB, SOL pooled) | Timing | 4.50 | 319 | -0.41 | 0.002 | 0.012 | 0.042 | -0.54, -0.09 | +16% / -33% | **earns** | 1 (lenient 1) |
| Distance from all-time high (%) (ETH, XRP, BNB, SOL pooled) | Timing | 6.75 | 367 | -0.36 | 0.002 | 0.012 | 0.028 | -0.45, -0.69 | +92% / -34% | **earns** | 1 (lenient 1) |
| Price percentile in its own history (ETH, XRP, BNB, SOL pooled) | Valuation | 11.25 | 275 | -0.58 | <0.001 | 0.008 | 0.077 | -0.65, -0.48 | +53% / -36% | **suggestive** | 0.5 (lenient 0.5) |
| Price vs its 4-year average (%) (ETH, XRP, BNB, SOL pooled) | Valuation | 12.00 | 275 | -0.60 | <0.001 | 0.008 | 0.077 | -0.74, -0.36 | +57% / -39% | **suggestive** | 0.5 (lenient 0.5) |
| Price / 10-month average (~200-DMA) (ETH, XRP, BNB, SOL pooled) | Timing | 20.00 | 331 | -0.28 | 0.034 | 0.102 | 0.037 | -0.35, -0.09 | -4% / -35% | **suggestive** | 0.5 (lenient 0.5) |
| Monthly RSI(14) (ETH, XRP, BNB, SOL pooled) | Timing | 6.00 | 311 | -0.21 | 0.079 | 0.158 | 0.318 | -0.23, -0.26 | +21% / -19% | **suggestive** | 0.5 (lenient 0.5) |
| Bitcoin model Filter bucket (macro, liquidity) (ETH, XRP, BNB, SOL pooled) | Filter | 14.00 | 204 | +0.51 | 1.000 | 1.000 | 1.000 | +0.51, +0.16 | -43% / -19% | **wrong way** | 0 (lenient 0) |
| Price in BTC: percentile in its own history (ETH, XRP, BNB, SOL pooled) | Valuation | 6.75 | 275 | -0.41 | 0.003 | 0.012 | 0.077 | -0.63, +0.06 | +15% / -24% | **no evidence** | 0 (lenient 0.5) |
