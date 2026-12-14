# Board lab: ten ideas tested before they were built

- **Source:** our own tests on NSE month-end data, 2005–2026, plus published research on finfluencers and social-media sentiment
- **Added:** 2026-12-13
- **Tags:** calibration, back-test, analogs, outcome ranges, value traps, tax, claims, contradictions
- **Code:** `research/board-lab/` (`lab.py` builds the panel; `h1`–`h10` are the tests; results in `research/board-lab/results/`)

Ten ways to extend the board were proposed on 2026-12-12. Each one was turned into a hypothesis and tested on our own data before anything was built. What was built, and how, follows from these results. Several hypotheses failed, and the builds are designed around those failures.

## The test ground

The board's own score histories are short: five years, mostly reconstructed, and only one or two months scored live. So the tests use a stand-in: a **valuation proxy** for 10 NSE indices (Nifty 50, Midcap, Smallcap, Bank, IT, FMCG, Pharma, Metal, Realty, Auto). It is the point-in-time percentile of each index's yardstick within its trailing 10 years (minimum 5), on the 1–100 scale. The yardstick is P/B for banks, cyclicals, mid and small caps, P/E for IT, FMCG and Pharma, and both for the Nifty 50. Forward returns are NSE total-return indices. About 2,600 index-months from 2009–2016 onwards, depending on the index.

Two data fixes came out of this:
- **P/B splice.** NSE moved index P/B from standalone to consolidated book in Sep 2023. P/B fell 15–25% that month for Nifty 50, IT, FMCG, Auto and Pharma while prices barely moved. Earlier values are scaled by the jump that prices do not explain (applied only when it exceeds 5%). This is the same correction as backlog #37, generalised.
- **A look-ahead bug, caught and fixed.** An early version of the analog test reported a forecast correlation of 0.76. The cause: the code computing *forward* 12-month relative returns wrote into the column used for the *trailing* 12-month relative return. Once fixed, the result collapsed to zero (see H2). Every test here was re-run after the fix.

**Read every number below with this caveat:** the proxy is one valuation yardstick, not the board's multi-indicator scores; windows overlap, so 2,600 index-months hold roughly 60–80 independent 3-year episodes; and 2010–2026 was a decade of rising Indian valuations.

## Results at a glance

| # | Idea | Hypothesis | Result | What was built |
|---|---|---|---|---|
| 1 | Forecast ledger | A band can be turned into a calibrated probability | **Failed for odds, held for ranking** | A ledger that records odds kept near the base rate and grades the board on ranking |
| 2 | Historical twins | The most similar past months forecast the next 1–3 years | **Failed** (skill ≈ 0) | Twins shown as context and as a measure of uncertainty, labelled "not a forecast" |
| 3 | Reverse oscillator | Each price-driven score rises steadily with its own price | **Held** (6 of 6) | A price ladder: the price at which each band line is crossed |
| 4 | Outcome ranges | The spread of past outcomes in a band gives an honest range | **Partly**: pooled ranges too narrow; a blend works | 3-year range from a blend of band history and the asset's own returns |
| 5 | Creator consensus | Finfluencer consensus is a contrarian signal | **Untestable here**; literature: contrarian at extremes, short horizons | A stance log and a crowding gauge with no effect on scores |
| 6 | Source scorecard | Some channels are reliably right | **Too early**: 12 of 73 claims judged; no source has more than 2 | A claims atlas with verdicts and a "test next" queue |
| 7 | Value-trap meter | Beaten-down cheap indices are traps | **Failed for price flags; falling earnings and deep drawdowns mark path risk** | A path-risk flag that says "stage it", not "avoid" |
| 8 | Tax-aware action | Selling on rich readings pays after tax | **Failed** (−2.8 pp/yr after tax for full exits); a third is close to neutral | A break-even calculator per holding that leans towards partial trims |
| 9 | Time machine | Replaying the board teaches the right lessons | **Held, with clear exceptions** | A month slider with "what happened next" |
| 10 | Contradictions | When two readings disagree, one side wins | **Price ratios beat valuation gaps**; today they agree | A pair monitor with each pair's track record |

## H1 · Forecast ledger: odds don't survive, ranking does

**Test.** Walk-forward from 2013: at each month, use only outcomes already known to estimate the chance of three events for each band, then score the next month's forecasts. Models: base rate only; band frequency shrunk towards the base rate; logistic regression on the score (with and without momentum). (`h1_calibration.py`, `h1b_ranking.py`)

| Event | Base rate | Brier skill vs base rate (band model) | Strong buy, observed | Trim, observed |
|---|---|---|---|---|
| Beats the Nifty 50 over 3 yrs (sectors and size) | 60% | −2% | 83% | 49% |
| Beats 7%/yr over 3 yrs | 81% | −4% | 100% | 68% |
| Falls 10%+ within 12 months | 14% | −1% | 7% | 14% |

- Probabilities estimated from past bands were **no better than the base rate** out of sample. Every model, every event. Skill was slightly positive in 2013–17 and negative in 2018–23: the odds drift between regimes.
- The ranking is real but weak. The score's AUC was 0.54–0.58 (0.5 is a coin toss). The extremes separate; the middle bands do not.
- Pairwise, "the cheaper index beats the richer one over 3 years" (pairs at least 30 points apart) was right 52% of the time on average. It swung from 29% (2010 starts) to 83% (2017 starts).

**Design consequence.** The ledger records each month's headline readings with a stated chance that stays close to the base rate (band evidence, heavily shrunk). It is graded on two things: the Brier score against the base rate, and whether cheaper readings beat richer ones. It is the only way to learn how much the *real* multi-indicator scores add over this proxy. It needs about three years of entries before the 3-year grades mean anything, so 12-month grades come first.

## H2 · Historical twins: no forecasting skill

**Test.** For each index-month, find the 15 nearest past index-months (outcome already known) on up to 10 standardised features: valuation, P/E, P/B and dividend-yield percentiles, 12- and 36-month returns, drawdown, gap to the 10-month average, 12-month return vs Nifty, 12-month earnings growth. Searched across all indices (pooled) or the same index only. (`h2_twins.py`)

- Information coefficient (rank correlation with what happened, per month): −0.09 to +0.05 for 3-year returns; −0.18 to +0.04 for 1-year. Every variant lost to the plain past average on squared error (−10% to −120%).
- Same-index twins were worse than pooled ones: an index's own history is too short and too trending.
- One thing held: **when the twins agree, the error is smaller.** For 3-year returns on price features, the error was 8.8% when the twins' spread was below the median and 12.8% when it was above.

**Design consequence.** Twins are shown as history ("the five most similar months, and what followed"), with the spread between them as a measure of uncertainty and a fixed line saying they did not forecast better than the average in testing.

## H3 · Reverse oscillator: monotonic, with a fix

**Test.** Hold every input at the last run, move only the asset's own price from 0.3× to 3×, and re-score with the model's own function. (`h3_reverse.py`)

| Item | Score at run | Rises steadily with price | Reachable from price alone |
|---|---|---|---|
| Gold | 52 | yes | 34–68 |
| Nifty 50 | 51 | yes | 30–75 (35–70 before the fix below) |
| Bitcoin | 27 | yes | 21–75 |
| Silver | 35 | yes | 26–83 |
| Brent | 57 | yes | 19–90 |
| Copper | 61 | yes | 34–73 |

- **Fix shipped:** the provisional scorer left the Nifty's hand-entered forward P/E, P/B and earnings yield (`i06`, `i23`, `i34`) unchanged when the price moved, although they move one-for-one with it. It now scales them, as the model's own sensitivity command already did. Today's provisional Nifty reading moves from 52.9 to 53.4.
- Bands outside the reachable range (Strong buy for gold, Exit for the Nifty) need a change in the hand-researched inputs, not just a price move. The ladder shows them as "not reachable on price alone".
- USD/INR moves silver about 0.7 points per 10%; gold moves the Nifty less than 0.1 points per 10%.

## H4 · Outcome ranges: blend two methods

**Test.** Walk-forward 3-year cumulative-return ranges, three ways, checking how often the outcome fell inside. (`h4_fans.py`, `h4b_fixes.py`)

| Method | Inside the "80%" range | Inside the "50%" range | Stated chance of a loss (observed 12%) |
|---|---|---|---|
| All past index-months | 72% | 48% | 13% |
| Same band, pooled | 66% | 39% | 14% |
| Bootstrap of the index's own monthly returns (12-m blocks) | 92% | 64% | 23% |
| **Average of band and bootstrap ranges** | **85%** | **55%** | 19% |
| Band range stretched 1.4× | 80% | — | — |

- History alone is overconfident; the bootstrap is too cautious. The average is close and needs no tuning (the 1.4× stretch was fitted on the same data, so it was not used).
- What the board now shows by band (all indices, full sample):

| Band | 3-yr median | 3-yr 10th–90th pct | Chance of a 3-yr loss | 5-yr chance of a loss |
|---|---|---|---|---|
| Strong buy | +79% | +28% to +131% | 6% | 0% |
| Buy | +53% | +19% to +113% | 4% | 2% |
| Accumulate | +51% | +3% to +121% | 9% | 0% |
| Hold | +50% | −3% to +108% | 11% | 1% |
| Trim | +44% | −14% to +104% | 21% | 3% |
| Exit | +51% | −2% to +112% | 11% | 3% |

Exit looks better than Trim because several indices re-rated for years (FMCG, Midcap). It is the same lesson as H1: the extremes inform, the levels drift.

## H5 · Creator consensus: build the instrument, no score effect

There is no history of what creators said, so this cannot be back-tested from our notes yet. Published evidence:
- [Kakhbod, Kazempour, Livdan and Schürhoff, "Finfluencers" (SFI 23-30)](https://sfi.ch/en/publications/n-23-30-finfluencers): about 28% of finfluencers were skilled, about 55% "antiskilled" (following them lost about 2.3% a month), and the antiskilled were more popular and chased momentum. A contrarian strategy earned about 1.2% a month out of sample.
- Studies of StockTwits and Twitter sentiment ([Digital Finance 2023](https://link.springer.com/article/10.1007/s42521-023-00102-z); [Alpha Architect summary](https://alphaarchitect.com/2018/08/27/fintwit-might-matter-for-momentum-and-mean-reversion-in-stock-prices/)) find mostly same-day co-movement, with reversals after extremes at horizons of days to weeks.

None of this is about 5-year entry and exit, so the gauge records stances from the weekly notes, shows agreement per asset, and changes no score. It is worth a test once a year of stances exists (against AMFI froth and later returns).

## H6 · Claims atlas: too early to rank sources

Parsing all 73 backlog ideas (`h6_claims.py`): 31 were already on the board (42%), 17 were knowledge only, 12 are candidates, and **12 were tested against data**. Judged on whether the creator's claim itself held (not whether it was useful): 6 held, 3 held in part, 3 failed, a 62% truth rate. No source has more than 2 judged claims, so ranking them would be noise.

**One pattern is worth keeping:** every failed claim, and one of the partial ones, was a momentum-chasing rule (follow leading sectors #10; parabolic moves as sell signals #1; trend filters #47 in part). That fits the finfluencer evidence above. Verdicts live in `knowledge/claim-verdicts.json` and are reviewed by hand.

## H7 · Value traps: price weakness is not the trap

Among cheap index-months (score ≤ 35), median 3-year return vs Nifty and chance of a 3-year loss, with and without each flag (`h7_traps.py`):

| Flag | n with | vs Nifty, with / without | Chance of a loss, with | Median worst point in 3 yrs |
|---|---|---|---|---|
| Below its 10-month average | 183 | +3.8% / +3.3% | 4% | −7% |
| Down 20%+ in 12 months | 64 | +3.9% / +3.5% | 3% | −12% |
| P/E down 20%+ in 12 months | 99 | +4.4% / +2.7% | 0% | −5% |
| Flat for 3 years | 140 | +4.5% / +2.2% | 9% | −10% |
| **Earnings down 10%+ in 12 months** | 63 | **−0.9% / +4.3%** | **22%** | **−16%** |
| **40%+ below its high** | 80 | **+0.7% / +4.1%** | **19%** | **−21%** |

- Cheap and beaten down was not a trap: contrarian buying held up. It contradicts waiting for price confirmation, at least at index level.
- Falling earnings and deep drawdowns marked **path risk**: a higher chance of a loss and a deeper interim fall. The median end result was only modestly worse. Both flags reversed sign after 2016, and falling earnings occurred in only 4 indices.

**Design consequence.** A "path risk" note on cheap readings when earnings are falling or the asset is 40%+ below its high: stage the entry, don't skip it.

## H8 · Tax: exiting on rich readings did not pay

Each index from its first scored month to Nov 2026 (`h8_tax.py`). *Switch* = sell everything at score ≥ 80 into debt (7% pre-tax, taxed at 30% on redemption), buy back at ≤ 50. *Trim* = sell a third instead. Equity gains taxed at 12.5% (20% within a year).

| | Median gap vs holding, pre-tax | After tax (large portfolio) | After tax (₹10 lakh, ₹1.25 lakh exemption used) |
|---|---|---|---|
| Switch (all out) | −1.75 pp/yr | −2.80 pp/yr | −2.78 pp/yr |
| Trim a third | −0.22 pp/yr | −0.56 pp/yr | −0.45 pp/yr |

Only Nifty Bank gained from switching (+2.1 pp/yr after tax). Metal and Realty lost 7–9 pp/yr: rich readings there were followed by more gains. Tax adds about a point a year of drag to full exits.

**Design consequence.** A per-holding check in My portfolio: given the gain so far and the horizon, how much would the asset have to lag debt for selling to come out ahead after tax? Readings at Trim or Exit point to selling a third rather than everything.

## H9 · Time machine: the replay and its lessons

Valuation proxy at well-known turning points, and the next 12 months (`h9_moments.py`):

| Month | What the proxy said | Next 12 months | Lesson |
|---|---|---|---|
| Jan 2018 (small-cap peak) | Everything rich (Nifty 93, Mid 95, Small 92) | Small −28%, Mid −14%, Metal −26% | Right |
| Mar 2020 (Covid low) | Everything cheap (Nifty 15, Bank 3, Auto 1) | +70% to +150% | Right |
| Oct 2021 | Rich (Mid 100, Small 97, IT 98); Pharma 8 | Flat; IT −15%; Pharma −4% | Half right; cheap Pharma was a value trap |
| Jun 2022 (low) | Mid 85, Small 86 (rich) | +34%, +32% | Wrong: rich can stay rich in a re-rating |
| Sep 2024 (peak) | Mid 100, FMCG 100, IT 94; Bank 24 | Mid −5%, FMCG −15%, IT −18%, Bank +4% | Right |

The board's own score logs start in Nov 2021 (gold, Nifty, Bitcoin, commodities). Before that the replay uses the proxy and says so.

## H10 · Contradictions: trust the price ratio

When two readings that should agree diverge by 30+ points, which was right about the next 3 years (`h10_contradictions.py`)?

| Pair | Correlation with the 3-yr outcome: valuation gap / price ratio | Months in disagreement | Right in disagreement: valuation / price ratio | Half-life of the gap |
|---|---|---|---|---|
| Nifty vs gold | −0.37 / **−0.68** | 65 | 52% / 48% | 14 months |
| Midcap vs Nifty | +0.14 / **−0.40** | 60 | 62% / 38% | 12 months |
| Smallcap vs Nifty | +0.49 (wrong sign) / **−0.75** | 29 | 0% / 100% | 19 months |

- Relative valuation between size bands did not mean-revert over 2010–26; relative price did. That is a candidate for the size-rotation model (backlog #78).
- **Today the pairs agree:** the Nifty is cheap against gold on both readings (valuation 30, ratio 24th percentile; gold at its 88th price percentile). Midcap (73 / 93) and Smallcap (79 / 83) are rich on both.

## Backlog entries added

#74–#79, in [board-backlog.md](board-backlog.md).
