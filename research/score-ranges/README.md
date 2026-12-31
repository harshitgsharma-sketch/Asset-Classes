# Score ranges (shadow)

Enhancement #2. Each score's **range if the judgment calls were set a little differently**: every input's cheap and rich anchors moved by up to 10% of their span, and every input and bucket weight scaled by up to 1.5x either way, 1,000 times. The range is the middle 80% of those scores. Method and limits: [`scripts/score_ranges.py`](../../scripts/score_ranges.py). **Display only: no score changes.**

Latest months, built 2026-12-31.

## By model

| Model | Readings | Median range width | Widest | Borderline (under 2 in 3 draws keep the band) | Mostly anchors or weights? |
|---|---|---|---|---|---|
| Gold | 1 | 5.3 pts | GOLD 5.3 | 0 of 1 | weights (3.0 vs 4.3) |
| Nifty 50 | 1 | 5.1 pts | NIFTY50 5.1 | 0 of 1 | weights (2.4 vs 4.6) |
| Bitcoin | 1 | 9.8 pts | BTC 9.8 | 0 of 1 | weights (3.2 vs 9.4) |
| Altcoins | 4 | 7.5 pts | CRY_BNB 8.5 | 0 of 4 | weights (4.3 vs 6.5) |
| Commodities | 7 | 5.8 pts | CMD_ALUMINIUM 9.6 | 0 of 7 | both (4.3 vs 3.9) |
| Sectors and size | 20 | 6.4 pts | SEC_PHARMA 10.0 | 3 of 20 | weights (3.5 vs 5.6) |
| Factors | 10 | 6.2 pts | FAC_MIDMOM50 7.3 | 1 of 10 | weights (3.6 vs 5.0) |
| Global indices | 24 | 6.5 pts | GLB_KOSPI 16.2 | 6 of 24 | anchors (5.2 vs 3.9) |
| Fixed income | 7 | 6.1 pts | FI_SHORT_1Y 11.0 | 0 of 7 | both (4.0 vs 4.6) |
| Carry | 2 | 7.3 pts | CRY_COVERED_CALL 8.4 | 0 of 2 | both (5.6 vs 4.6) |
| Real assets | 12 | 8.6 pts | RE_MINDSPACE 10.6 | 4 of 12 | weights (4.9 vs 7.1) |
| Asset classes | 15 | 8.3 pts | AC_US_TREASURY 11.1 | 4 of 15 | anchors (7.5 vs 3.0) |
| Stocks | 501 | 9.4 pts | STK_ICICIAMC 19.1 | 115 of 501 | weights (4.0 vs 8.7) |

## Headline readings

Stocks are left out of this table (about 500); they are in `ranges.json`.

| Reading | Month | Score | Range | Same band in | Band(s) across the range |
|---|---|---|---|---|---|
| CRY_BNB | 2026-12 | 41.9 Accumulate | 37.8–46.3 | 98% of draws | Accumulate |
| CRY_ETH | 2026-12 | 33.2 Buy | 29.9–36.4 | 76% of draws | Buy / Accumulate |
| CRY_SOL | 2026-12 | 29.6 Buy | 26.4–33.1 | 98% of draws | Buy |
| CRY_XRP | 2026-12 | 29.9 Buy | 26.2–34.7 | 92% of draws | Buy |
| AC_CASH | 2026-12 | 50.1 Hold | 45.7–54.0 | 51% of draws | Accumulate / Hold **(borderline)** |
| AC_CORP_AAA | 2026-12 | 50.4 Hold | 46.5–54.3 | 53% of draws | Accumulate / Hold **(borderline)** |
| AC_CREDIT_AA | 2026-12 | 47.1 Accumulate | 43.1–51.0 | 84% of draws | Accumulate / Hold |
| AC_GLOBAL_EQ | 2026-12 | 63.9 Hold | 59.1–68.7 | 60% of draws | Hold / Trim **(borderline)** |
| AC_GOLD | 2026-12 | 52.3 Hold | 48.1–56.9 | 77% of draws | Accumulate / Hold |
| AC_GSEC_LONG | 2026-12 | 47.4 Accumulate | 43.9–50.7 | 85% of draws | Accumulate / Hold |
| AC_MIDCAP | 2026-12 | 51.8 Hold | 47.7–56.0 | 70% of draws | Accumulate / Hold |
| AC_NIFTY50 | 2026-12 | 54.8 Hold | 50.7–58.9 | 94% of draws | Hold |
| AC_REIT | 2026-12 | 86.6 Exit | 82.0–92.0 | 97% of draws | Exit |
| AC_RESI_RE | 2026-12 | 44.9 Accumulate | 41.5–48.3 | 97% of draws | Accumulate |
| AC_SHORT_DEBT | 2026-12 | 15.1 Strong buy | 11.6–20.4 | 88% of draws | Strong buy / Buy |
| AC_SILVER | 2026-12 | 29.1 Buy | 24.6–33.5 | 96% of draws | Buy |
| AC_SMALLCAP | 2026-12 | 69.5 Trim | 65.7–73.2 | 94% of draws | Trim |
| AC_US_EQ | 2026-12 | 67.9 Trim | 64.2–71.8 | 84% of draws | Hold / Trim |
| AC_US_TREASURY | 2026-12 | 18.9 Strong buy | 15.4–26.4 | 48% of draws | Strong buy / Buy **(borderline)** |
| BTC | 2026-12 | 27.0 Buy | 23.0–32.9 | 97% of draws | Buy |
| CRY_ARBITRAGE | 2026-12 | 47.2 Accumulate | 44.3–50.6 | 86% of draws | Accumulate / Hold |
| CRY_COVERED_CALL | 2026-12 | 63.2 Hold | 59.2–67.6 | 69% of draws | Hold / Trim |
| CMD_ALUMINIUM | 2026-12 | 40.1 Accumulate | 35.4–45.0 | 91% of draws | Accumulate |
| CMD_BRENT | 2026-12 | 57.5 Hold | 54.2–60.2 | 100% of draws | Hold |
| CMD_COPPER | 2026-12 | 55.1 Hold | 52.2–57.7 | 100% of draws | Hold |
| CMD_IRONORE | 2026-12 | 21.7 Buy | 19.3–24.6 | 80% of draws | Strong buy / Buy |
| CMD_NATGAS | 2026-12 | 33.5 Buy | 30.7–36.0 | 78% of draws | Buy / Accumulate |
| CMD_SILVER | 2026-12 | 36.9 Accumulate | 34.2–40.0 | 83% of draws | Buy / Accumulate |
| CMD_ZINC | 2026-11 | 62.1 Hold | 57.2–66.2 | 83% of draws | Hold / Trim |
| FAC_ALPHA50 | 2026-12 | 46.4 Accumulate | 43.2–49.7 | 92% of draws | Accumulate |
| FAC_ALPHALV30 | 2026-12 | 33.5 Buy | 30.3–36.8 | 71% of draws | Buy / Accumulate |
| FAC_EQWT50 | 2026-12 | 59.3 Hold | 56.5–62.4 | 99% of draws | Hold |
| FAC_LOWVOL30 | 2026-12 | 43.5 Accumulate | 40.7–46.8 | 100% of draws | Accumulate |
| FAC_MIDMOM50 | 2026-12 | 46.7 Accumulate | 43.1–50.3 | 89% of draws | Accumulate / Hold |
| FAC_MIDQUAL50 | 2026-12 | 39.8 Accumulate | 36.9–42.9 | 98% of draws | Accumulate |
| FAC_MOM30 | 2026-12 | 50.7 Hold | 47.7–53.2 | 60% of draws | Accumulate / Hold **(borderline)** |
| FAC_QUAL30 | 2026-12 | 37.2 Accumulate | 34.3–40.1 | 83% of draws | Buy / Accumulate |
| FAC_VALUE20 | 2026-12 | 41.6 Accumulate | 38.0–45.2 | 99% of draws | Accumulate |
| FAC_VALUE50 | 2026-12 | 55.9 Hold | 52.6–59.5 | 99% of draws | Hold |
| FI_BANK_FD_5Y | 2026-12 | 60.0 Hold | 57.0–62.6 | 100% of draws | Hold |
| FI_CORP_AAA_5Y | 2026-12 | 58.2 Hold | 55.1–61.1 | 100% of draws | Hold |
| FI_CREDIT_AA_3Y | 2026-12 | 56.5 Hold | 53.1–59.7 | 100% of draws | Hold |
| FI_FRSB | 2026-12 | 29.9 Buy | 27.2–33.0 | 99% of draws | Buy |
| FI_GSEC_10Y | 2026-12 | 57.9 Hold | 54.7–60.8 | 100% of draws | Hold |
| FI_GSEC_5Y | 2026-12 | 53.6 Hold | 49.5–57.1 | 86% of draws | Accumulate / Hold |
| FI_SHORT_1Y | 2026-12 | 30.2 Buy | 25.6–36.6 | 82% of draws | Buy / Accumulate |
| GLB_ACWI | 2026-12 | 57.1 Hold | 52.4–61.8 | 97% of draws | Hold |
| GLB_AEX | 2026-12 | 54.6 Hold | 52.0–57.1 | 100% of draws | Hold |
| GLB_ASX200 | 2026-12 | 61.5 Hold | 57.9–65.5 | 86% of draws | Hold / Trim |
| GLB_BIST100 | 2026-12 | 64.0 Hold | 60.7–67.9 | 61% of draws | Hold / Trim **(borderline)** |
| GLB_CAC40 | 2026-12 | 43.3 Accumulate | 39.8–46.9 | 100% of draws | Accumulate |
| GLB_CSI300 | 2026-12 | 44.4 Accumulate | 42.0–47.1 | 100% of draws | Accumulate |
| GLB_DAX | 2026-12 | 71.0 Trim | 68.3–74.0 | 100% of draws | Trim |
| GLB_FTSE100 | 2026-12 | 63.6 Hold | 59.8–67.4 | 68% of draws | Hold / Trim |
| GLB_FTSEMIB | 2026-12 | 66.8 Trim | 64.2–69.9 | 79% of draws | Hold / Trim |
| GLB_HSCEI | 2026-12 | 31.5 Buy | 27.8–34.8 | 91% of draws | Buy |
| GLB_IBEX35 | 2026-12 | 66.1 Trim | 63.2–69.2 | 64% of draws | Hold / Trim **(borderline)** |
| GLB_IBOV | 2026-12 | 35.5 Accumulate | 31.4–39.3 | 54% of draws | Buy / Accumulate **(borderline)** |
| GLB_IPC | 2026-12 | 42.6 Accumulate | 39.8–45.0 | 100% of draws | Accumulate |
| GLB_JCI | 2026-12 | 29.3 Buy | 27.7–33.6 | 97% of draws | Buy |
| GLB_KOSPI | 2026-12 | 52.8 Hold | 44.3–60.5 | 62% of draws | Accumulate / Hold **(borderline)** |
| GLB_MOEX | 2026-12 | 30.0 Buy | 27.2–33.5 | 98% of draws | Buy |
| GLB_NDX | 2026-12 | 55.4 Hold | 52.0–59.2 | 97% of draws | Hold |
| GLB_NIFTY50 | 2026-12 | 58.4 Hold | 55.8–61.3 | 100% of draws | Hold |
| GLB_NIKKEI | 2026-12 | 60.5 Hold | 57.9–63.0 | 100% of draws | Hold |
| GLB_RUT | 2026-12 | 36.3 Accumulate | 32.5–39.9 | 66% of draws | Buy / Accumulate **(borderline)** |
| GLB_SP500 | 2026-12 | 58.1 Hold | 54.9–61.6 | 99% of draws | Hold |
| GLB_TASI | 2026-12 | 40.2 Accumulate | 37.1–43.3 | 100% of draws | Accumulate |
| GLB_TSX | 2026-12 | 81.9 Exit | 77.5–84.7 | 64% of draws | Trim / Exit **(borderline)** |
| GLB_WIG20 | 2026-12 | 52.3 Hold | 49.6–54.9 | 87% of draws | Accumulate / Hold |
| GOLD | 2026-12 | 51.1 Hold | 48.3–53.6 | 69% of draws | Accumulate / Hold |
| NIFTY50 | 2026-12 | 52.8 Hold | 50.0–55.2 | 90% of draws | Hold |
| RE_BAGMANE | 2026-12 | 70.7 Trim | 65.3–75.3 | 91% of draws | Trim |
| RE_BIRET | 2026-12 | 40.3 Accumulate | 36.9–43.9 | 97% of draws | Accumulate |
| RE_CAPINVIT | 2026-12 | 57.4 Hold | 53.0–61.8 | 98% of draws | Hold |
| RE_EMBASSY | 2026-12 | 45.0 Accumulate | 41.3–49.5 | 92% of draws | Accumulate |
| RE_INDIGRID | 2026-12 | 64.5 Hold | 61.0–67.8 | 60% of draws | Hold / Trim **(borderline)** |
| RE_IRBINVIT | 2026-12 | 50.5 Hold | 45.8–56.2 | 62% of draws | Accumulate / Hold **(borderline)** |
| RE_KRT | 2026-12 | 54.1 Hold | 49.5–58.3 | 86% of draws | Accumulate / Hold |
| RE_MINDSPACE | 2026-12 | 63.1 Hold | 56.8–67.4 | 74% of draws | Hold / Trim |
| RE_NXST | 2026-12 | 49.0 Accumulate | 44.1–53.7 | 65% of draws | Accumulate / Hold **(borderline)** |
| RE_PGINVIT | 2026-12 | 49.8 Accumulate | 45.8–54.2 | 49% of draws | Accumulate / Hold **(borderline)** |
| RE_PS_PLATINA | 2026-12 | 46.0 Accumulate | 43.3–49.5 | 94% of draws | Accumulate |
| RE_PS_TITANIA | 2026-12 | 41.5 Accumulate | 37.6–45.6 | 98% of draws | Accumulate |
| SEC_AUTO | 2026-12 | 57.6 Hold | 54.3–60.8 | 100% of draws | Hold |
| SEC_BANK | 2026-12 | 46.6 Accumulate | 42.5–50.3 | 87% of draws | Accumulate / Hold |
| SEC_CONSUMPTION | 2026-12 | 51.3 Hold | 48.6–53.8 | 73% of draws | Accumulate / Hold |
| SEC_CPSE | 2026-12 | 53.5 Hold | 50.4–56.2 | 93% of draws | Hold |
| SEC_DEFENCE | 2026-12 | 56.5 Hold | 51.4–60.9 | 95% of draws | Hold |
| SEC_ENERGY | 2026-12 | 53.8 Hold | 50.3–57.6 | 91% of draws | Hold |
| SEC_FINSERV | 2026-12 | 48.2 Accumulate | 43.9–51.7 | 76% of draws | Accumulate / Hold |
| SEC_FMCG | 2026-12 | 41.4 Accumulate | 37.6–44.5 | 99% of draws | Accumulate |
| SEC_INFRA | 2026-12 | 50.6 Hold | 47.8–53.2 | 60% of draws | Accumulate / Hold **(borderline)** |
| SEC_IT | 2026-12 | 27.1 Buy | 23.9–30.3 | 100% of draws | Buy |
| SEC_METAL | 2026-12 | 57.8 Hold | 53.6–61.6 | 99% of draws | Hold |
| SEC_MIDCAP150 | 2026-12 | 49.0 Accumulate | 46.1–51.5 | 68% of draws | Accumulate / Hold |
| SEC_MIDSELECT | 2026-12 | 49.6 Accumulate | 46.5–52.7 | 56% of draws | Accumulate / Hold **(borderline)** |
| SEC_NEXT50 | 2026-12 | 39.8 Accumulate | 36.2–43.4 | 97% of draws | Accumulate |
| SEC_NIFTY500 | 2026-12 | 53.5 Hold | 51.4–55.7 | 98% of draws | Hold |
| SEC_PHARMA | 2026-12 | 77.8 Trim | 71.1–81.0 | 82% of draws | Trim / Exit |
| SEC_PSUBANK | 2026-12 | 59.7 Hold | 56.4–62.5 | 99% of draws | Hold |
| SEC_PVTBANK | 2026-12 | 53.8 Hold | 50.1–57.1 | 91% of draws | Hold |
| SEC_REALTY | 2026-12 | 45.6 Accumulate | 42.9–48.5 | 98% of draws | Accumulate |
| SEC_SMALLCAP250 | 2026-12 | 65.0 Hold | 62.7–67.3 | 48% of draws | Hold / Trim **(borderline)** |

## Reading it

- 18 of 104 headline readings are borderline: in more than 1 draw in 3, modest changes to the judgment calls put them in a neighbouring band. Treat their band as "between", not as a firm call.
- A range that crosses a band line but keeps the band in 2 of 3 draws or more is not called borderline: most readings sit within a few points of some line.
- A narrow range means the score is robust to the anchors and weights, **not** that it is right: the inputs themselves can still mislead (see the [model court](../model-court/README.md)).
- Inputs already at 1 or 100 are treated as sitting on the edge, so ranges for readings with many pinned inputs are a little too narrow.
- Ranges cover the linear part of each score. Vetoes, euphoria rules and thin-bucket shrinkage stay as the engine applied them.
