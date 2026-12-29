# Independent bets and shock test

Board upgrade D9. Method: `scripts/research/independent_bets.py`. Report only; no score changes. Not investment advice.

## How many independent bets?

13 readings have 24+ months of score history (2022-12 to 2026-11, monthly score changes). Their changes behave like **6.5 independent bets**. Groups that move together (average correlation of monthly score changes 0.5 or more):

- Bitcoin, Ethereum, Solana, BNB, XRP
- Gold, Silver
- Aluminium, Zinc
- Nifty 50
- Brent
- Ironore
- Natgas

The other readings have two months of history, too short to measure. For them the shared inputs below are the better guide: models that read the same input are partly one bet on it.

| Shared input | Models that read it |
|---|---|
| USD/INR | Gold, Nifty 50, Bitcoin, Commodities, Global, Asset classes (6) |
| US 10-year / real yield | Gold, Nifty 50, Bitcoin, Commodities, Fixed income, Real assets, Asset classes (7) |
| Brent crude | Gold, Nifty 50, Commodities, Global, Fixed income (5) |
| Dollar index (DXY) | Gold, Nifty 50, Bitcoin, Commodities, Global (5) |
| RBI repo / policy path | Nifty 50, Global, Fixed income, Carry, Real assets, Asset classes (6) |
| India G-sec yield | Nifty 50, Stocks, Fixed income, Real assets, Asset classes (5) |
| US high-yield spread | Nifty 50, Fixed income (2) |
| PMI | Nifty 50, Commodities, Global (3) |
| Money supply (M2) | Gold, Bitcoin, Sectors (3) |
| India CPI | Nifty 50, Global, Fixed income (3) |

## Shock test: which bands flip

Latest month, one input moved at a time, all thirteen engines re-run; other inputs fixed (no second-order effects).

| Shock | Readings that move | Band changes | Biggest moves |
|---|---|---|---|
| USD/INR +10% | 4 | 0 | Gold (INR) 52.3→57.1; Silver (INR) 29.1→31.9; Silver 36.9→37.5; Nifty 50 52.8→52.7 |
| USD/INR -10% | 4 | 1 | Gold (INR) 52.3→47.6; Silver (INR) 29.1→26.3; Silver 36.9→36.2; Nifty 50 52.8→52.9 |
| Repo +50 bp | 11 | 3 | Short-term debt (1-yr AAA / CDs) 15.1→25.7; Short-term debt (1-yr AAA / CDs) 30.2→37.1; Long G-secs (10-yr gilt / constant-maturity fund) 47.4→54.2; Arbitrage fund (cash-futures carry) 47.2→50.0 |
| Repo -50 bp | 10 | 1 | Long G-secs (10-yr gilt / constant-maturity fund) 47.4→40.6; Medium G-sec (5-yr gilt / target-maturity fund) 53.6→48.3; Long G-sec (10-yr gilt / constant-maturity fund) 57.9→52.9; Arbitrage fund (cash-futures carry) 47.2→44.3 |
| Brent +30% | 9 | 1 | Brent 57.5→84.0; Bank FD, 5-yr (large bank) 60.0→60.9; Long G-sec (10-yr gilt / constant-maturity fund) 57.9→58.8; Medium G-sec (5-yr gilt / target-maturity fund) 53.6→54.5 |
| Brent -30% | 10 | 1 | Brent 57.5→29.7; Medium G-sec (5-yr gilt / target-maturity fund) 53.6→52.3; Bank FD, 5-yr (large bank) 60.0→58.7; Long G-sec (10-yr gilt / constant-maturity fund) 57.9→56.6 |

**USD/INR -10%: band changes**

- Gold (INR) (Asset classes): Hold (52.3) → Accumulate (47.6)

**Repo +50 bp: band changes**

- Short-term debt (1-yr AAA / CDs) (Fixed income): Buy (30.2) → Accumulate (37.1)
- Long G-secs (10-yr gilt / constant-maturity fund) (Asset classes): Accumulate (47.4) → Hold (54.2)
- Short-term debt (1-yr AAA / CDs) (Asset classes): Strong buy (15.1) → Buy (25.7)

**Repo -50 bp: band changes**

- Medium G-sec (5-yr gilt / target-maturity fund) (Fixed income): Hold (53.6) → Accumulate (48.3)

**Brent +30%: band changes**

- Brent (Commodities): Hold (57.5) → Exit (84.0)

**Brent -30%: band changes**

- Brent (Commodities): Hold (57.5) → Buy (29.7)

**Columns shocked** (latest row of each inputs file):

- USD/INR +10%: `asset-classes-inputs-monthly.csv:usdinr`, `btc-inputs-monthly.csv:usdinr`, `commodities-inputs-monthly.csv:usdinr`, `gold-inputs-monthly.csv:usdinr`, `nifty-inputs-monthly.csv:usdinr`
- USD/INR -10%: `asset-classes-inputs-monthly.csv:usdinr`, `btc-inputs-monthly.csv:usdinr`, `commodities-inputs-monthly.csv:usdinr`, `gold-inputs-monthly.csv:usdinr`, `nifty-inputs-monthly.csv:usdinr`
- Repo +50 bp: `asset-classes-inputs-monthly.csv:repo`, `asset-classes-inputs-monthly.csv:repo_exp1y`, `carry-inputs-monthly.csv:repo`, `carry-inputs-monthly.csv:repo_exp1y`, `fixed-income-inputs-monthly.csv:repo`, `fixed-income-inputs-monthly.csv:repo_chg_6m`, `fixed-income-inputs-monthly.csv:repo_exp1y`, `global-indices-inputs-monthly.csv:repo_india`, `nifty-inputs-monthly.csv:i03`, `nifty-inputs-monthly.csv:repo`, `real-assets-inputs-monthly.csv:repo`, `real-assets-inputs-monthly.csv:repo_exp1y`
- Repo -50 bp: `asset-classes-inputs-monthly.csv:repo`, `asset-classes-inputs-monthly.csv:repo_exp1y`, `carry-inputs-monthly.csv:repo`, `carry-inputs-monthly.csv:repo_exp1y`, `fixed-income-inputs-monthly.csv:repo`, `fixed-income-inputs-monthly.csv:repo_chg_6m`, `fixed-income-inputs-monthly.csv:repo_exp1y`, `global-indices-inputs-monthly.csv:repo_india`, `nifty-inputs-monthly.csv:i03`, `nifty-inputs-monthly.csv:repo`, `real-assets-inputs-monthly.csv:repo`, `real-assets-inputs-monthly.csv:repo_exp1y`
- Brent +30%: `commodities-inputs-monthly.csv:brent_usd`, `fixed-income-inputs-monthly.csv:brent`, `global-indices-inputs-monthly.csv:brent`, `gold-inputs-monthly.csv:brent_usd`, `nifty-inputs-monthly.csv:brent_usd`
- Brent -30%: `commodities-inputs-monthly.csv:brent_usd`, `fixed-income-inputs-monthly.csv:brent`, `global-indices-inputs-monthly.csv:brent`, `gold-inputs-monthly.csv:brent_usd`, `nifty-inputs-monthly.csv:brent_usd`

Readings not listed under a shock do not read that input, or read it through a ratio that the shock leaves unchanged (for example a price already quoted in rupees).
