# Bands from evidence (shadow)

Board upgrade C7. Where on the 1-100 scale does the history in this repo show an edge? Method: `scripts/research/band_evidence.py`. **The live bands are unchanged**; this is a proposal for review. Not investment advice.

## Proposal

- **board**: cheap-end edge at or below **35**, rich-end edge above **65**; between them: no edge.
- **board, strict court weights**: cheap-end edge at or below **35**, rich-end edge above **65**; between them: no edge.
- **nse**: cheap-end edge at or below **35**, rich-end edge above **none found**; between them: no edge.

**Caution on the "board" family.** Its scores are rebuilt with today's weights and cheap/rich bounds, which were set in 2026 knowing much of this history, and its months are dominated by crypto and commodities, whose swings are large. Its edge is therefore overstated. The "nse" family (valuation only, 2005-2026, ten indices) is the cleaner test: it supports an edge at the cheap end (score 35 or below) and only a weak, not-quite-significant one at the rich end, which matches the lab's #74 finding and the Time-Cycles result that valuation is what survives. The safest reading of all three: act at the cheap end, be wary at the rich end, and treat the middle (about 35-65) as no edge.

Read: "board" uses the 14 readings whose scores can be rebuilt from repo inputs (gold, Nifty 50, Bitcoin 2018-2026; seven commodities; four altcoins). "Strict court weights" is the same readings scored with the C6 shadow weights. "nse" is ten NSE indices 2005-2026 scored on valuation only.

A proposed display, if the owner adopts it: keep the six band names for continuity, but mark only the evidenced tails as actionable and label the middle "no edge" (for example "Hold · no edge"). Until then the board shows the history line below in each reading's panel, marked as shadow.

## Cut-off tests: board

Mean next-12-month return beyond the cut-off, above (cheap side) or below (rich side) the reading's own average, annualised; noise model: each score circularly shifted against its returns (2,000 draws); Holm across the 12 cut-offs.

| Side | Cut-off | Months | Excess return | p | Holm p |
|---|---|---|---|---|---|
| low | score ≤ 10 | 13 | +25.4% | 0.265 | 0.284 |
| low | score ≤ 15 | 19 | +31.6% | 0.142 | 0.284 |
| low | score ≤ 20 | 27 | +38.7% | 0.044 | 0.132 |
| low | score ≤ 25 | 57 | +37.5% | 0.002 | 0.012 |
| low | score ≤ 30 | 91 | +42.8% | <0.001 | 0.005 |
| low | score ≤ 35 | 137 | +38.5% | <0.001 | 0.005 |
| high | score > 65 | 130 | -45.6% | <0.001 | 0.005 |
| high | score > 70 | 95 | -50.2% | <0.001 | 0.005 |
| high | score > 75 | 66 | -51.4% | <0.001 | 0.005 |
| high | score > 80 | 42 | -60.8% | <0.001 | 0.005 |
| high | score > 85 | 22 | -62.5% | 0.015 | 0.060 |
| high | score > 90 | 8 | -18.2% |  |  |

## Cut-off tests: board, strict court weights

Mean next-12-month return beyond the cut-off, above (cheap side) or below (rich side) the reading's own average, annualised; noise model: each score circularly shifted against its returns (2,000 draws); Holm across the 12 cut-offs.

| Side | Cut-off | Months | Excess return | p | Holm p |
|---|---|---|---|---|---|
| low | score ≤ 10 | 14 | +47.8% | 0.110 | 0.110 |
| low | score ≤ 15 | 19 | +64.5% | 0.029 | 0.058 |
| low | score ≤ 20 | 34 | +58.3% | 0.011 | 0.033 |
| low | score ≤ 25 | 52 | +65.2% | <0.001 | 0.006 |
| low | score ≤ 30 | 80 | +54.7% | <0.001 | 0.006 |
| low | score ≤ 35 | 111 | +55.0% | <0.001 | 0.006 |
| high | score > 65 | 219 | -28.8% | <0.001 | 0.006 |
| high | score > 70 | 192 | -28.8% | <0.001 | 0.006 |
| high | score > 75 | 150 | -31.6% | <0.001 | 0.006 |
| high | score > 80 | 110 | -32.3% | <0.001 | 0.006 |
| high | score > 85 | 85 | -29.5% | <0.001 | 0.006 |
| high | score > 90 | 62 | -25.1% | 0.002 | 0.008 |

## Cut-off tests: nse

Mean next-12-month return beyond the cut-off, above (cheap side) or below (rich side) the reading's own average, annualised; noise model: each score circularly shifted against its returns (2,000 draws); Holm across the 12 cut-offs.

| Side | Cut-off | Months | Excess return | p | Holm p |
|---|---|---|---|---|---|
| low | score ≤ 10 | 75 | +24.2% | <0.001 | 0.006 |
| low | score ≤ 15 | 135 | +18.3% | <0.001 | 0.006 |
| low | score ≤ 20 | 188 | +13.9% | <0.001 | 0.006 |
| low | score ≤ 25 | 248 | +12.1% | <0.001 | 0.006 |
| low | score ≤ 30 | 308 | +10.4% | <0.001 | 0.006 |
| low | score ≤ 35 | 349 | +9.4% | 0.001 | 0.010 |
| high | score > 65 | 884 | -3.4% | 0.008 | 0.051 |
| high | score > 70 | 805 | -3.3% | 0.011 | 0.055 |
| high | score > 75 | 721 | -3.5% | 0.015 | 0.055 |
| high | score > 80 | 627 | -3.7% | 0.018 | 0.055 |
| high | score > 85 | 513 | -4.8% | 0.013 | 0.055 |
| high | score > 90 | 396 | -5.4% | 0.034 | 0.055 |

## Current bands, what followed: board

All months: up after 12 months 59% of the time.

| Band | Months | Up after 12 m | Excess return vs own average |
|---|---|---|---|
| Strong buy | 27 | 78% | +38.7% |
| Buy | 110 | 86% | +38.5% |
| Accumulate | 281 | 65% | +7.6% |
| Hold | 223 | 56% | -7.1% |
| Trim | 88 | 30% | -28.0% |
| Exit | 42 | 19% | -37.8% |

## Current bands, what followed: board, strict court weights

All months: up after 12 months 59% of the time.

| Band | Months | Up after 12 m | Excess return vs own average |
|---|---|---|---|
| Strong buy | 34 | 79% | +58.3% |
| Buy | 77 | 82% | +53.6% |
| Accumulate | 161 | 69% | +10.4% |
| Hold | 125 | 49% | -7.1% |
| Trim | 109 | 42% | -20.2% |
| Exit | 110 | 48% | -24.4% |

## Current bands, what followed: nse

All months: up after 12 months 71% of the time.

| Band | Months | Up after 12 m | Excess return vs own average |
|---|---|---|---|
| Strong buy | 188 | 84% | +13.9% |
| Buy | 161 | 74% | +4.4% |
| Accumulate | 194 | 77% | +0.6% |
| Hold | 220 | 72% | -1.5% |
| Trim | 257 | 72% | -2.4% |
| Exit | 627 | 67% | -3.6% |

## Each reading today: what followed similar scores

Months in the reading's own rebuilt history with a score within 7.5 points of today's, and the next 12 months. Fewer than 6 such months: not shown.

| Reading | Score | Zone (proposal) | Similar months | Up after 12 m | Median 12 m | All months: up / median |
|---|---|---|---|---|---|---|
| Gold | 51.1 | no edge | 39 (10 episodes) | 85% | +26% | 76% / +16% |
| Nifty 50 | 52.8 | no edge | 50 (10 episodes) | 68% | +9% | 74% / +9% |
| Bitcoin | 27.0 | cheap end: edge | 22 (6 episodes) | 95% | +65% | 64% / +38% |
| Silver | 36.9 | no edge | 36 (6 episodes) | 86% | +20% | 86% / +22% |
| Brent | 57.5 | no edge | 10 (3 episodes) | 0% | -14% | 37% / -5% |
| Copper | 55.1 | no edge | 0 |  |  |  |
| Aluminium | 41.2 | no edge | 18 (4 episodes) | 61% | +9% | 60% / +9% |
| Zinc | 62.1 | no edge | 9 (5 episodes) | 56% | +1% | 55% / +3% |
| Ironore | 22.2 | cheap end: edge | 6 (4 episodes) | 83% | +16% | 36% / -5% |
| Natgas | 34.6 | cheap end: edge | 10 (6 episodes) | 50% | +9% | 36% / -12% |
| Ethereum | 31.0 | cheap end: edge | 4 |  |  | 54% / +7% |
| XRP | 29.9 | cheap end: edge | 17 (4 episodes) | 94% | +82% | 52% / +5% |
| BNB | 41.4 | no edge | 8 (3 episodes) | 100% | +132% | 56% / +8% |
| Solana | 29.7 | cheap end: edge | 16 (1 episode) | 69% | +423% | 48% / -2% |

Caveats: 2018-2026 holds one or two cycles per asset, the 12-month windows overlap, and similar scores cluster in the same episodes (the episode count says how many separate stretches). Treat as context.
