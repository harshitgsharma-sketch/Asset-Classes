# Top-Coin Entry/Exit Oscillator (Ethereum, XRP, BNB, Solana) — Design (v1, indicative, 24-Nov-2026)

## Model card

*The same six questions for every engine. Words are explained in the [glossary](../docs/glossary.md); trust stages are in the [model index](asset-mgmt-index.md#how-much-to-trust-each-engine).*

| | |
|---|---|
| **The question it answers** | Are the largest coins after Bitcoin cheap or expensive right now? |
| **What it scores** | Ethereum, XRP, BNB and Solana (stablecoins excluded). |
| **Clues it uses** | 8 clues, all from price, plus the Bitcoin model's macro Filter: Valuation 45% · Timing 35% · Filter 20% (the Bitcoin model's split). |
| **How much to trust it** | 🟡 **Partly tested.** History rebuilt from month-end closes. In the [model court](../research/model-court/altcoins.md), 3 of 8 clues earned their place and 4 were suggestive. |
| **Today's reading** | Crypto tab · `models/altcoin-score-log.csv` |
| **Watch out for** | No on-chain or flow data yet: these are price-and-cycle readings, not full models. The same crypto tax and the 5% cap on all crypto apply as for Bitcoin. |

---

## 1. Engine

Same engine as the other models:
- Per-clue score = clamp(1 + 99 × (x − cheap) / (rich − cheap), 1, 100); high means rich or a headwind.
- Weight W = Impact × Severity × Reliability × Stability. Blank inputs are skipped and weights re-normalised inside each bucket; a bucket resting on one live clue moves only half-way from 50.
- **Oscillator = 0.45 Valuation + 0.35 Timing + 0.20 Filter.**
- **Staging rule (as for Bitcoin):** Filter ≥ 70 while the oscillator ≤ 35 → "BUY - STAGED (macro filter high)".

## 2. Clues

| Id | Clue | Bucket | Cheap → 1 | Rich → 100 |
|---|---|---|---|---|
| V1 | Price percentile in its own history | Valuation | 5 | 95 |
| V2 | Price vs its 4-year average (%) | Valuation | −50 | +150 |
| V3 | Price in BTC: percentile in its own history | Valuation | 5 | 95 |
| T1 | Price / 10-month average (~200-DMA) | Timing | 0.6 | 1.6 |
| T2 | Monthly RSI(14) | Timing | 30 | 85 |
| T3 | 12-month change (%) | Timing | −60 | +200 |
| T4 | Distance from all-time high (%) | Timing | −85 | 0 |
| F1 | Bitcoin model's Filter bucket (macro, liquidity) | Filter | 1 | 100 |

The weights and anchors live in `models/altcoin_oscillator.py` (the `IND` table), which is the source of truth.

## 3. Data and run

- Prices: `models/crypto-prices-monthly.csv`, month-end USD closes from `scripts/fetch_crypto_history.py` (daily).
- Filter: imported from `models/btc-score-log.csv`, so run the Bitcoin model first.
- Run: `python3 altcoin_oscillator.py all` (from `models/`). Output: `models/altcoin-score-log.csv`.
- For a query, follow the [Bitcoin run procedure](btc-run-procedure.md); there is no separate procedure yet.

Not investment advice.
