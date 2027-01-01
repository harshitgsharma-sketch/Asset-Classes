# Model court: NSE sector and size panel (proxy for sectors, factors, asset classes)

Ten NSE indices 2005-2026 (`models/nse-history/nse_sector_data.csv`, via `research/board-lab/lab.py`); outcome: return relative to the Nifty 50, pooled across nine indices. These stand in for the valuation and momentum inputs of the sectors, factors and asset-class models, whose own input files hold two months. No live weights are proposed from this panel; it says whether the inputs those models lean on rank future relative returns at all.

Tests: rank correlation of each input's score with the next 12- and 36-month return (averaged; the model expects it to be negative), against 1,000 IAAFT surrogates; Holm within this model (6 tested inputs); halves; walk-forward cheap-minus-rich next-12-month median return. Method and thresholds: `scripts/research/model_court.py`. Not investment advice.

**Verdicts:** no evidence 3, earns 2, suggestive 1.

| Input | Bucket | Weight | Months | rho | p | Holm p | Shift p | Halves | Cheap / rich next 12 m | Verdict | Shadow weight |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Dividend-yield percentile (low yield = rich) (9 NSE indices vs Nifty 50) | Valuation |  | 1452 | -0.25 | 0.002 | 0.012 | 0.013 | -0.40, -0.24 | +3% / +1% | **earns** | 1 (lenient 1) |
| P/E percentile in own 10 years (9 NSE indices vs Nifty 50) | Valuation |  | 1385 | -0.20 | 0.010 | 0.040 | 0.018 | -0.26, -0.22 | +6% / +3% | **earns** | 1 (lenient 1) |
| Valuation score (P/E or P/B percentile, as the sectors model) (9 NSE indices vs Nifty 50) | Valuation |  | 1455 | -0.14 | 0.064 | 0.192 | 0.388 | -0.34, -0.33 | +3% / +2% | **suggestive** | 0.5 (lenient 0.5) |
| 12-month momentum (high = rich, as the board scores it) (9 NSE indices vs Nifty 50) | Timing |  | 2122 | -0.14 | 0.004 | 0.020 | 0.038 | -0.27, -0.14 | +2% / +2% | **no evidence** | 0 (lenient 0.5) |
| P/B percentile in own 10 years (9 NSE indices vs Nifty 50) | Valuation |  | 1455 | -0.14 | 0.077 | 0.192 | 0.013 | -0.34, -0.35 | +2% / +2% | **no evidence** | 0 (lenient 0.5) |
| Price vs 10-month average (9 NSE indices vs Nifty 50) | Timing |  | 2149 | -0.06 | 0.142 | 0.192 | 0.389 | -0.14, -0.06 | +2% / +6% | **no evidence** | 0 (lenient 0.5) |
