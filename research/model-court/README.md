# Model court: summary

Board upgrade C6. Every input with enough history, tested the Time-Cycles way (walk-forward, noise models that keep each input's slow rhythm, Holm correction). Report cards per model are in this folder; the shadow weights are in `shadow-weights.json`. **The live board is unchanged**: the shadow scores below are for review only. Not investment advice.

| Model | Inputs | Tested | Earns | Suggestive | No evidence | Wrong way | Untested |
|---|---|---|---|---|---|---|---|
| [Gold](gold.md) | 30 | 18 | 0 | 0 | 16 | 2 | 12 |
| [Nifty 50](nifty.md) | 40 | 29 | 1 | 2 | 25 | 1 | 11 |
| [Bitcoin](btc.md) | 15 | 8 | 3 | 0 | 4 | 1 | 7 |
| [Commodities](commodities.md) | 75 | 44 | 2 | 10 | 31 | 1 | 31 |
| [Altcoins](altcoins.md) | 8 | 8 | 3 | 4 | 0 | 1 | 0 |
| [NSE sector and size panel (proxy for sectors, factors, asset classes)](nse-panel.md) | 6 | 6 | 2 | 1 | 3 | 0 | 0 |

Models whose inputs have only two months of history in the repo, so no input can be tested yet: fixed-income (`models/fixed-income-inputs-monthly.csv`), real-assets (`models/real-assets-inputs-monthly.csv`), carry (`models/carry-inputs-monthly.csv`), asset-classes (`models/asset-classes-inputs-monthly.csv`), global (`models/global-indices-inputs-monthly.csv`), stocks (`models/nifty500-stocks-inputs-monthly.csv`), sectors (`models/nifty-sectors-inputs-monthly.csv`), factors (`models/nifty-factors-inputs-monthly.csv`). Their valuation and momentum inputs are judged indirectly through the NSE panel.

## Inputs with some evidence (earns or suggestive)

- **Distance from ATH** (Nifty 50): suggestive, rho -0.32, Holm p 0.312, cheap +10% vs rich +7% next 12 m
- **Nifty price-to-book (NSE 2005-2026, TRI)** (Nifty 50): suggestive, rho -0.36, Holm p 0.084, cheap +19% vs rich +8% next 12 m
- **Nifty dividend yield (NSE 2005-2026, TRI)** (Nifty 50): earns, rho -0.57, Holm p 0.029, cheap +40% vs rich +8% next 12 m
- **Distance from ATH** (Bitcoin): earns, rho -0.67, Holm p 0.008, cheap +54% vs rich -20% next 12 m
- **Halving-cycle phase heat** (Bitcoin): earns, rho -0.57, Holm p 0.045, cheap +113% vs rich -29% next 12 m
- **Monthly RSI(14)** (Bitcoin): earns, rho -0.65, Holm p 0.018, cheap +69% vs rich +4% next 12 m
- **Aluminium: Price vs its 10-year average (nominal, %)** (Commodities): suggestive, rho -0.40, Holm p 1.000, cheap +6% vs rich -7% next 12 m
- **Aluminium: Price / 200-week MA (46-month proxy)** (Commodities): suggestive, rho -0.33, Holm p 1.000, cheap +7% vs rich -11% next 12 m
- **Zinc: Price percentile in its own 10-year record (nominal)** (Commodities): suggestive, rho -0.46, Holm p 0.342, cheap +12% vs rich -9% next 12 m
- **Zinc: Price vs its 10-year average (nominal, %)** (Commodities): suggestive, rho -0.61, Holm p 0.120, cheap +12% vs rich -17% next 12 m
- **Zinc: Monthly RSI(14)** (Commodities): suggestive, rho -0.32, Holm p 1.000, cheap +24% vs rich +20% next 12 m
- **Zinc: Price / 200-week MA (46-month proxy)** (Commodities): suggestive, rho -0.40, Holm p 1.000, cheap +16% vs rich -16% next 12 m
- **Natgas: Price percentile in its own 10-year record (nominal)** (Commodities): earns, rho -0.51, Holm p 0.044, cheap +9% vs rich -26% next 12 m
- **Natgas: Price vs its 10-year average (nominal, %)** (Commodities): earns, rho -0.46, Holm p 0.044, cheap +11% vs rich -40% next 12 m
- **Natgas: Price / 200-day MA (10-month proxy)** (Commodities): suggestive, rho -0.25, Holm p 0.683, cheap +6% vs rich -19% next 12 m
- **Natgas: Monthly RSI(14)** (Commodities): suggestive, rho -0.30, Holm p 0.874, cheap +9% vs rich -25% next 12 m
- **Natgas: Price / 200-week MA (46-month proxy)** (Commodities): suggestive, rho -0.37, Holm p 0.370, cheap +14% vs rich -38% next 12 m
- **Natgas: 12-m price change (%)** (Commodities): suggestive, rho -0.36, Holm p 0.156, cheap +13% vs rich -10% next 12 m
- **Price percentile in its own history (ETH, XRP, BNB, SOL pooled)** (Altcoins): suggestive, rho -0.58, Holm p 0.008, cheap +80% vs rich -33% next 12 m
- **Price vs its 4-year average (%) (ETH, XRP, BNB, SOL pooled)** (Altcoins): suggestive, rho -0.62, Holm p 0.008, cheap +81% vs rich -40% next 12 m
- **Price in BTC: percentile in its own history (ETH, XRP, BNB, SOL pooled)** (Altcoins): suggestive, rho -0.45, Holm p 0.008, cheap +30% vs rich -23% next 12 m
- **Price / 10-month average (~200-DMA) (ETH, XRP, BNB, SOL pooled)** (Altcoins): earns, rho -0.30, Holm p 0.045, cheap +12% vs rich -31% next 12 m
- **Monthly RSI(14) (ETH, XRP, BNB, SOL pooled)** (Altcoins): suggestive, rho -0.26, Holm p 0.100, cheap +35% vs rich -32% next 12 m
- **12-month change (%) (ETH, XRP, BNB, SOL pooled)** (Altcoins): earns, rho -0.43, Holm p 0.020, cheap +28% vs rich -26% next 12 m
- **Distance from all-time high (%) (ETH, XRP, BNB, SOL pooled)** (Altcoins): earns, rho -0.33, Holm p 0.040, cheap +93% vs rich -34% next 12 m
- **Valuation score (P/E or P/B percentile, as the sectors model) (9 NSE indices vs Nifty 50)** (NSE sector and size panel (proxy for sectors, factors, asset classes)): suggestive, rho -0.14, Holm p 0.258, cheap +3% vs rich +2% next 12 m
- **P/E percentile in own 10 years (9 NSE indices vs Nifty 50)** (NSE sector and size panel (proxy for sectors, factors, asset classes)): earns, rho -0.20, Holm p 0.040, cheap +6% vs rich +3% next 12 m
- **Dividend-yield percentile (low yield = rich) (9 NSE indices vs Nifty 50)** (NSE sector and size panel (proxy for sectors, factors, asset classes)): earns, rho -0.25, Holm p 0.012, cheap +3% vs rich +1% next 12 m

## Inputs that pointed the wrong way

- **US 10-yr real yield (TIPS)** (Gold): rho +0.63 (the model expects negative), p 0.005
- **Dollar index (DXY)** (Gold): rho +0.54 (the model expects negative), p 0.027
- **FII ownership (Nifty 500)** (Nifty 50): rho +0.53 (the model expects negative), p 0.009
- **Dollar index (DXY)** (Bitcoin): rho +0.57 (the model expects negative), p 0.006
- **Silver: US 10-yr real yield (TIPS) [= gold i01]** (Commodities): rho +0.58 (the model expects negative), p 0.014
- **Bitcoin model Filter bucket (macro, liquidity) (ETH, XRP, BNB, SOL pooled)** (Altcoins): rho +0.47 (the model expects negative), p <0.001

## Shadow scores: live vs court-weighted (latest month)

Strict: inputs with no evidence get weight 0; lenient: half weight. Untested inputs keep their weight. "Months in another band" counts months, over the reading's scored history, where the shadow band differs. A strict shadow with few months means that, once unproven inputs are dropped, the reading rests only on inputs that started recently.

| Reading | Month | Live | Strict shadow | Lenient shadow | Months in another band (strict / lenient) | Mean move (strict) |
|---|---|---|---|---|---|---|
| Gold | 2026-12 | 51.1 Hold | 52.1 Hold | 47.3 Accumulate | 1 of 2 / 16 of 108 | 4.6 |
| Nifty 50 | 2026-12 | 52.8 Hold | 49.7 Accumulate | 53.2 Hold | 98 of 108 / 4 of 108 | 26.4 |
| Bitcoin | 2026-12 | 27.0 Buy | 24.8 Buy | 28.0 Buy | 47 of 108 / 14 of 108 | 6.7 |
| Silver | 2026-12 | 36.9 Accumulate | 23.3 Buy | 29.5 Buy | 31 of 53 / 9 of 62 | 9.1 |
| Brent | 2026-12 | 57.5 Hold | 60.2 Hold | 57.8 Hold | 19 of 50 / 5 of 50 | 5.7 |
| Copper | 2026-12 | 55.1 Hold | 55.1 Hold | 55.1 Hold | 0 of 2 / 0 of 2 | 0.0 |
| Aluminium | 2026-12 | 41.2 Accumulate | 41.1 Accumulate | 41.2 Accumulate | 26 of 62 / 0 of 62 | 6.6 |
| Zinc | 2026-11 | 62.1 Hold | 57.1 Hold | 60.5 Hold | 23 of 61 / 0 of 61 | 5.1 |
| Ironore | 2026-12 | 22.2 Buy | 36.8 Accumulate | 21.7 Buy | 3 of 3 / 0 of 62 | 13.8 |
| Natgas | 2026-12 | 34.6 Buy | 31.3 Buy | 33.9 Buy | 8 of 62 / 0 of 62 | 3.2 |
| Ethereum | 2026-12 | 31.0 Buy | 22.2 Buy | 22.2 Buy | 13 of 62 / 13 of 62 | 3.8 |
| XRP | 2026-12 | 29.9 Buy | 20.6 Buy | 20.6 Buy | 21 of 62 / 21 of 62 | 4.9 |
| BNB | 2026-12 | 41.4 Accumulate | 35.2 Accumulate | 35.2 Accumulate | 8 of 62 / 8 of 62 | 3.3 |
| Solana | 2026-12 | 29.7 Buy | 20.4 Buy | 20.4 Buy | 15 of 58 / 15 of 58 | 5.5 |

## Reading the verdicts

- Eight or nine years of monthly data with 12- and 36-month outcomes hold few independent episodes. Holm across every input of a model is strict by design; "no evidence" mostly means the repo's history cannot tell yet.
- The court tests ranking (does a richer score come before lower returns?), not the cheap/rich bounds. Rank tests ignore the bounds except where scores pile up at 1 or 100.
- The shadow scores are a proposal. Switching any weight live is the owner's call, after review.
