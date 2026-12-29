# Board backlog: triage log

Every actionable idea from the knowledge notes, and what was decided for the Entry/Exit Board. Rules are in the [knowledge README](README.md#how-ideas-are-triaged). Newest week first.

**Open candidates:** 15 · **Built:** 6 (1 flag, 3 scored, 2 display), plus 5 lab tools (display only, #74–#77, #79) · **Checked against data:** 4, plus 10 lab tests

**Next to build, in order:**
1. #17b, thematic NFOs by theme. Needs scheme-level launch data.
2. #11, sector growth vs nominal GDP. Needs sector revenue aggregates.

Everything else is blocked on data.

## Board upgrades

Not new signals: trust, readability, evidence and usefulness. Ten upgrades in four pull requests; anything that would move a live score ships behind a switch or as a shadow report first.

| # | Upgrade | Status | Where | Live-score effect |
|---|---|---|---|---|
| A1 | Tests: golden scores per engine, band edges, provisional scores, ledger grader; CI on push and PR | **Built (PR A)** | `tests/`, `.github/workflows/tests.yml` | None |
| A2 | Provenance: a source (URL, publisher) and rule per input column, retrieval dates, second sources; audit stops publishing on an unsourced input | **Built (PR A)** | `models/provenance/`, `scripts/audit_provenance.py`, `scripts/check_signals.py` | None (adds a `source` column to the altcoin, asset-class, fixed-income and real-asset score logs) |
| A3 | Official feeds in place of hand research | **Built behind a switch (PR A)** | `scripts/fetch_official.py`, `models/official/`, `models/official_inputs.py`, `research/official-feeds/shadow.md` | None while off. Shadow: Nifty 50 Dec-2026 52.8 → 51.8 (Hold either way); mean move 1.4 points; band changes in 3 of 62 months |

**A3 feed by feed.**
- Automated: Nifty 50 P/E, P/B and dividend yield (NSE Indices, already fetched daily; now second-sourced and switchable), Midcap 150 ÷ Nifty P/E (**Nifty #16 feed, unblocked**), FPI equity and debt flows (NSDL monthly report since 2014; **#39 half-unblocked**: FII history for the split-sample test), equity MF net inflow (AMFI monthly report), RBI repo, SDF, MSF, 91-day T-bill and USD/INR reference rate (RBI home page, daily snapshot from 29 Dec 2026), breadth proxy (share of ~500 Nifty 500 stocks above their 150-day EMA, weekly for 2 years: **Nifty #9 proxy**, not the model's "% above 200-DMA").
- Not automated, and why: **SIP stoppage ratio (#38)**: AMFI shows SIP registrations and closures only on its script-rendered site and in PDFs; no machine-readable file was found. **DII flows (#39 other half)**: NSE's provisional FII/DII data is served only by an API that refuses scripts (redirects); not worked around. **IPO counts / primary issuance (Nifty #32)**: SEBI and RBI publish them in bulletin PDFs only; no free monthly file. **Global liquidity (#32 in the Bravos batch)**: needs four central banks' M2 each month; unchanged. These stay hand-researched, with their source in the provenance ledger.

## Built

| Idea | Built on | What shipped | Result |
|---|---|---|---|
| Nifty P/B splice (#37) | 2026-12-06 | `models/nifty_oscillator.py` #23 anchors 2.2 → 4.2 changed to 2.35 → 3.87: the 10th–90th percentile of NSE month-end P/B 2005–2026, with pre-Sep-2023 standalone values scaled by 3.46 ÷ 4.40. Stored P/B inputs start in mid-2026 (consolidated already), so no input history changed. | Nov 2026: indicator 38 → 40, Valuation 47.1 → 47.2, oscillator unchanged at 51.3 (Hold). Jun–Oct 2026 move by 0.1 or less. |
| Nifty-to-gold ratio (#28) | 2026-12-05 | `scripts/fetch_nifty_gold.py`, started daily from `fetch_prices.py`, writes `data/nifty_gold.json`: Nifty 50 TRI ÷ gold in INR at each month-end since 2005 (NSE TRI file, chained with ^NSEI after its last month; Yahoo gold and USD/INR), its past-only percentile, 12-month change and a tercile back-test. Shown as "Nifty vs gold" in the Nifty 50, Nifty 50 (global lens) and gold panels with a percentile sparkline. **Display only, no score change.** | Top third (Nifty rich vs gold) → Nifty behind gold by a median 6%, 5% and 1% over 1, 3 and 5 years; bottom third → ahead by 15%, 39% and 47%. Today: 23rd percentile (Nifty cheap vs gold). Next step if wanted: a modest weight in the asset-class model after review. |
| Peak-earnings guard (#19) | 2026-11-22 | `sector_oscillator.py` adds `peak_earnings_guard()` for the deep-cyclical family (PSU Bank, Auto, Metal, Energy, Realty). It is on when (a) 5-yr EPS CAGR ≥ 20% and outruns price CAGR by ≥ 10 pp/yr, (b) for Energy only, Brent is in the top fifth of its 5-yr range, or (c) for PSU Bank, GNPA ≤ 3%. While on, the P/E-based valuation indicators may not score as cheap (floored at 50); P/B is untouched; the reason appears as a flag in the item's panel. **Changes scores.** | The planned margin-history version was not possible: no free sector margin or EPS history, and auto mode blocked NSE's internal P/E endpoint, which was not worked around. So it uses proxies the model already has. Back-check (`scripts/research/peak_earnings_guard_test.py`): Energy after Brent in its top fifth returned a median −1% over 12 m vs +14% otherwise (11 months, 2021–22); **Metal vs copper failed** (+17% vs +14%), so Metal has no commodity trigger. The EPS trigger follows the literature and is untested. Effect today: Realty 42.6 → 45.8 (still Accumulate); Auto guarded but nothing capped. |
| Distance from high (#20) | 2026-11-22 | `scripts/fetch_parabolic.py` also computes, from the same 10-year daily closes, the fall from the 10-year high, time since that high, how unusual today's fall is (share of days since 2016 that were further below the high), the worst fall and its date, and the longest stretch below a high. Shown as "Distance from high" in the panel of all 97 assets with daily data. **Display only, no score change.** | First reading (20 Nov 2026): IT −32% (1.9 years since its Dec 2024 high; only 6% of days since 2016 were deeper) next to a sector score of 27.9; FMCG −27% (4%); silver −64%, its deepest point since 2016; PSU Bank at a new high after a −73% fall in 2020. |
| Thematic-fund froth (#17) | 2026-11-22 | `scripts/fetch_amfi_thematic.py` reads AMFI's monthly report (open-ended equity section; "Sectoral/Thematic", split into "Sectoral" and "Thematic" in 2025) and keeps `models/amfi-thematic-monthly.csv` (Apr 2019 onward, 91 months). Runs daily from `fetch_prices.py`, standard library only, and downloads only new months. The sectors model scores it as **S4** (Sector cycle bucket, weight 5.1): the mean own-history percentile of 3-month inflow ÷ equity AUM, share of equity inflows, and 6-month rise in scheme count. Applies to the five size indices plus CPSE, Defence and Infra. On the board: a panel section on those indices, an alert at 80+, and a history chart on the Alerts tab. **Changes scores.** | Back-check (`scripts/research/amfi_froth_test.py`): after months in the top third of thematic buying, the Nifty 500 returned a median +4–5% over 12 months, against +15–28% after the bottom third; the Jul–Aug 2024 peak was followed by −12% to −16% over 6 months. One cycle with overlapping windows, so the weight is kept modest. Today's reading is 24 (low), which moved 8 indices down 0.1–3.6 points: Smallcap 250 Trim → Hold, Midcap Select Hold → Accumulate. |
| Parabolic move (70%+ above the 150-day EMA) | 2026-11-22 | `scripts/fetch_parabolic.py`, run daily by the refresh Action (started from `fetch_prices.py`), writes `data/parabolic.json`. 97 assets: gold, silver, Brent, copper, Bitcoin, Nifty 50, 13 Nifty sector indices, the Nifty 50 stocks, 19 global indices, 7 listed REITs and InvITs. Shown in each item's panel and on the Alerts tab, with a back-test card. **Does not change any score.** | Back-test on ~10 years of daily prices: 12 episodes in 7 assets (mostly Bitcoin and Indian stocks in 2020–21; never an equity index). Prices were usually *higher* afterwards: median +16% after 3 months, +60% after 6, +80% after 12; lower in 17%, 25% and 36% of cases. Silver in January 2026 was the clean hit (−38% in 6 months). Verdict: a late-stage volatility warning, not a sell signal, so it stays a flag. Revisit if it is ever combined with a valuation score above 65. |

No Yahoo history for Nifty Private Bank, Midcap 150, Smallcap 250, Midcap Select, CPSE and Defence, the factor indices, CSI 300, MOEX, Tadawul and WIG20, so these have no flag yet.

## Research batch, 2026-12-13: [Board lab: ten ideas tested before they were built](board-lab-research-2026-12.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 74 | **Forecast ledger:** freeze each month's headline readings with a stated chance and grade them when the horizon passes | **Built (Lab, display only), 2026-12-13** | `scripts/build_lab.py` → `data/forecast-ledger.json` (append-only) and the Lab tab | Walk-forward on NSE indices: band odds did not beat the base rate (Brier skill −1% to −4%), but the ranking held at the extremes (Strong buy beat the Nifty 83% of the time, Trim 49%). So the stated chances stay close to the base rate and the grade is about ranking. 12-month grades start Dec 2027. |
| 75 | **Historical twins:** the five most similar past index-months and what followed | **Built (Lab, display only, labelled "not a forecast")** | Lab tab and the panel of the 10 NSE indices | No forecasting skill once a look-ahead bug was fixed (information coefficient ≈ 0). When the twins agree, the error is smaller (8.8% vs 12.8% over 3 yrs), so the spread is shown as uncertainty. |
| 76 | **Price ladder:** the price at which each band line is crossed, all other inputs fixed; plus the provisional-score fix | **Built (display), 2026-12-13** | `scripts/build_lab.py` (re-uses `provisional_scores.py`); panel of gold, Nifty 50, Bitcoin, silver, Brent, copper | All six scores rise steadily with price. Fix: the provisional scorer now scales the Nifty's hand-entered forward P/E, P/B and earnings yield (`i06`, `i23`, `i34`) with price, as `cmd_sens` already did (provisional Nifty 52.9 → 53.4). |
| 77 | **3-year outcome range** per reading | **Built (display)** | Panel of items with a return history | Pooled band history covered only 66–72% of outcomes in its "80%" range; a block bootstrap 92%. The average of the two covered 85% / 55% with no tuning, so that is what is shown. |
| 78 | **Size rotation: lean on the relative price ratio, not the relative valuation gap** | **Checked against data: candidate** | `scripts/size_rotation.py` pillar weights | 2010–26: small-vs-large price-ratio percentile correlated −0.75 with the next 3 yrs; the valuation gap +0.49 (wrong sign). Mid-vs-large −0.40 vs +0.14. Few independent episodes (gap half-life 12–19 months), so show before changing weights. |
| 79 | **Path-risk flag on cheap readings:** earnings down 10%+ in 12 months, or 40%+ below the high | **Built (display only)** | Panel of the NSE indices; stocks use their own EPS history and distance from high | Among cheap months these flags lifted the chance of a 3-yr loss to 19–22% (vs about 5%) and the interim fall to −16% to −21%; price weakness alone (below trend, down 20%, de-rating) did *not* mark traps. Advice is "stage it", not "avoid". |

## Week of 2026-12-12: [Contra investing: Lalit Kumar Rathi and related videos](upsurge-contra-investing.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 69 | **"Lake of returns" (Shankar Sharma):** trailing 5-yr return near 2× the long-run average (≥ 21–28%/yr) means lighten; near 0–7%/yr means buy | **Checked against data: already covered, not added** | — | Holds on its own (after a 5-yr CAGR of 21–28%/yr the next 3 years returned a median 9.5%/yr against 22.8% after 0–7%), but absolute 5-yr return = C16 (live: 5-yr return minus Nifty 50) + the Nifty's own 5-yr return; the two correlate 0.90. In a two-variable fit on NSE TRIs 2010–26 (`scripts/research/lake_vs_c16_test.py`), the Nifty leg adds nothing to forward 3-yr returns *vs the Nifty* (β +0.02; +0.02 and +0.04 in each half), so for over/underweighting sectors C16 already carries it. The Nifty leg does predict *absolute* returns (β −0.20), but that is market timing, which the Nifty 50 model holds as #29 (Nifty 3-yr CAGR). Side finding: C16 itself is weak and unstable (β +0.08 for 2010–15 starts, −0.33 for 2016–23), so its low weight (4.5) is right. |
| 70 | **Market-cap extremes (S Naren):** a sector worth less than one large company, or one company worth more than a whole sector (DLF > pharma 2007, Sun + Lupin > metals 2015) | **Board: candidate (display only)** | Sector drawer, next to distance from high | Needs total market cap per sector index (NSE index factsheets). A 5-year signal only, by his own account; not for global tech. |
| 71 | Valuation + cycle (how others behave: new funds, PMSes, IPOs) + sentiment (flows), ignore the trigger; composite of P/E, P/B, market cap/GDP and earnings yield; size share of top 100 vs 101–250 vs 251+; "don't fight liquidity" | **Already covered** | Every Valuation bucket; S4 thematic froth and IPO issuance; size rotation and #64; C4 macro import | No change. |
| 72 | CONTRA checklist (context, overreaction, normalisation, triggers, risk, asymmetry); debt filters (D/E < 0.2; net debt/EBITDA ≤ 3.5, ROCE ≈ 15%); sell in tranches; avoid IPOs; promoter buying and buybacks; real-estate rule (home-loan rate − rental yield ≤ 4 pp) | **Knowledge only** | — | Stock-level process, useful when reading the stocks model's Buy list. The real-estate rule could inform the property model later; its inputs exist there. |
| 73 | "The small-cap index never goes 24–25 months without a 20% fall" (Kumar Saurabh) | **Checked against data: not adopted** | — | Smallcap 250 TRI month-end: 59 of 235 rolling 25-month windows had no 20% fall; Dec 2020–Feb 2025 never closed 20% below its high (2022: −17.5% month-end). |

## Week of 2026-12-12: [Contra and value entry and exit points](contra-value-entry-exit-2026-12.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 68 | **Choose each sector's valuation yardstick by back-test, not by family:** FMCG and Realty valuation did not predict 3-year relative returns (Realty inverted); Pharma P/B and Auto P/B at the 80th percentile were followed by −17 pp/yr vs the Nifty; Bank works on P/B, not P/E. Extended 2026-12-12: cheap Media was a trap (−13.5 pp/yr); PSU Bank worked only in its cheapest fifth and only with price confirmation; the Sep-2023 P/B switch moves Auto from the 32nd to the 60th percentile, so sector P/B inputs should be spliced | **Checked against data: candidate** | Sectors model C1/C3 weights per index (lower for FMCG and Realty; a rich-side exit emphasis for Pharma and Auto) | NSE 2010–26 sector TRIs, own 10-yr percentiles (`scripts/research/contra_entry_exit_test.py`). One or two cycles per sector and two series breaks, so any weight change is shown before it goes live. |

## Week of 2026-12-06: [ET Money channel study](et-money-channel.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 63 | **Speed of rerating:** a fast 12-month rise in P/E marks a bubble, more than the level | **Checked against data: candidate (Nifty 50 only, flag)** | A third leg in the Nifty 50 euphoria rule (today: Osc ≥ 66, Nifty ÷ 200-DMA ≥ 1.12, breadth ≥ 80): P/E up ≥ 25% in 12 months | Nifty 50, 2005–26: the fastest fifth of P/E rises was followed by 8.8% a year over 3 years against 12.4% for the middle; among rich months a fast rise gave +4.5% over 12 months against +11.4% for a slow one. Not consistent for Midcap 150 or Smallcap 250. It overlaps with price momentum (#4), so it should be a veto leg, not a scored input. Blocker: needs the breadth feed (#9) for the rule to be complete. |
| 64 | **Small-cap share of Nifty 500 market cap** (7% normal → 9.5%) and the small-cap P/E premium to large caps as froth | **Already covered (partly)** | Nifty #16 midcap ÷ Nifty P/E (feed missing), size rotation, sectors euphoria vetoes | The share is mostly a price ratio, like the small ÷ large ratio. Filling the #16 feed covers the valuation side. |
| 65 | Lump sums on 5–15% dips on top of a SIP added nothing (13.77% against 13.78%) | **Knowledge (supports the board's design)** | — | Drawdown-timed buying doesn't help; the board times lump sums by valuation and leaves SIPs alone. |
| 66 | Value P/B against its rolling 5-year average; judge the premium relative to its usual premium | **Already covered** | Sectors C3, factors C18 (own 5-yr median); Nifty P/B splice (#37) | No change. |
| 67 | Balanced advantage fund net equity (54–58% in 2026), elections, time correction, factor-fund tracking gap, 70:30 and 80:20 drawdown tables | **Knowledge only** | — | Fund factsheet data and allocation or behaviour points. BAF net equity could later be shown as a reference, not scored. |

## Week of 2026-12-06: [In The Money by Zerodha channel study](in-the-money-zerodha-channel.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 58 | Daily FII and DII flows show no edge over 15 years; DII ownership has passed FII ownership | **Adds evidence to #39** | Nifty #10 (3-m FII flow, W 9.0) | Their test used a one-week horizon, ours uses 3 months, so #39's split-sample test is still needed before cutting the weight. The evidence now leans towards down-weighting. |
| 59 | New 52-week closing highs: 1-yr median +16.6%, 5-yr +78.4%, 65–78% positive (Nifty 750, 2016–26) | **Already covered (stocks roadmap v1.2)** | Stocks model, a momentum measure next to the falling-knife leg | Indian evidence for the planned measure. It conflicts with the contrarian sector C8 only at the index level, where our own test applies. |
| 60 | Dual momentum (Nifty vs gold vs cash) as a timing tool | **Already covered / knowledge** | Our trend-rule test (#47); Nifty-to-gold display (#28) | Cuts drawdowns, not returns; their test window had no crash. |
| 61 | IPO wave counts (104 mainboard IPOs in 2025), listing-day gains, winner's curse | **Already covered** | Nifty #32 primary issuance (feed missing), sectors IPO and SME froth | Annual counts are useful for building #32's history. |
| 62 | Index inclusion and exclusion trades, sub-sector seasonality, overnight drift, bear-market definitions, regimes, Fibonacci, index construction | **Knowledge only** | — | Trading-horizon effects or concepts; outside the board's 5-year entry/exit job. |

## Week of 2026-12-06: [Hedge Fund Explained channel study](hedge-fund-explained-channel.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 54 | A very low forward P/E means the market expects earnings to fall; check whether the feared decline is real | **Already covered** | Peak-earnings guard (#19), Nifty falling-knife veto (EPS revisions ≤ −3%) | No change. |
| 55 | Watch the growth *rate* (and new contracts), not record sales: the BlackBerry and SaaS cases | **Already covered (candidate #3)** | Stocks model exit-side indicator | More support for #3; still blocked on quarterly revenue history per stock. |
| 56 | Money rotating from a hot sector into defensives (US chips → Walmart, Costco, Coca-Cola; 2000 → Berkshire) | **Knowledge only** | — | One US episode and one analogy. Could later be tested in India as "defensive sector relative strength after a sector's parabolic flag fires". |
| 57 | Investor return gap ("the chase" and "the flinch"), Buffett's method, value-trap vs bargain checks, follow receivables and vendor financing | **Already covered / knowledge** | Thematic-fund froth (#17) | Behaviour and stock-research points. |

## Week of 2026-12-06: [WeekendInvesting (Alok Jain) channel study](weekendinvesting-alok-jain-channel.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 47 | **Two-rule trend filter** (12-m return above cash, price above 12-m average) as an exit or de-risk signal for equity indices | **Checked against data: model unchanged** | — | NSE TRIs 2006–2026: drawdowns cut by about 40–45%, but the Nifty 50 lost 2.5 pp a year and Midcap 150 3.6 pp. Months below the 12-m average were followed by *higher* Nifty 50 12-m returns (16.9% against 11.3%), which supports the contrarian reading in #4 and C8 for holds of up to 5 years. |
| 48 | **Small-cap drawdown flag:** Smallcap 250 below its 12-m average and behind cash over 12 months | **Board: candidate (display only)** | Smallcap 250 drawer and the size-rotation panel, next to the parabolic and drawdown checks | The only index where the rule kept return (+0.6 pp) and nearly halved the worst fall (−73% → −39%). Blocker: 48 switches in 20 years and 79 months in cash, so check it after tax before showing it; it should never move a score. |
| 49 | Small-cap ÷ large-cap ratio at a 5-year high read as "tilt to small caps" | **Already covered (opposite reading)** | `scripts/size_rotation.py`, sectors C8 | Our momentum test (#10) found the contrarian reading right over 12–36 months. |
| 50 | Momentum is the best factor in India (24.9% a year, 2016–26) | **Already covered / knowledge** | Factors model (momentum indices scored for valuation) | The board times entries; it doesn't run a momentum strategy. |
| 51 | Sensex ÷ gold 40-year channel; 80:20 equity–gold with yearly rebalance | **Already covered** | Nifty-to-gold ratio display (#28), Nifty #40, gold model | Same signal with a longer history (Sensex from 1990). Could extend #28's history before 2005 later. |
| 52 | Copper weakness as an early warning for equities | **Already covered / knowledge** | Commodities CV2 (copper ÷ gold), ST10 global PMI | Anecdotal for India; no new input. |
| 53 | Nine red days in a row; days between new highs; SIP odds by horizon; positive-expectancy maths; exit-rule width | **Knowledge only** | — | Tiny samples (7 streaks) or behaviour and strategy-design points. Days since the high is already in the #20 display. |

## Week of 2026-12-06: [Yadnya and Parimal Ade channel study](yadnya-parimal-ade-channels.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 37 | **Splice the Nifty P/B series** across NSE's Sep-2023 standalone → consolidated switch | **Built, 2026-12-06** (approved) | See Built | P/B fell 21% in Sep 2023 while the TRI rose 2%. On raw history today's 3.11 is at the 17th percentile; on the spliced series it is at the 62nd. The current 2.2 → 4.2 anchors score it about 45, leaning cheap by roughly 10–15 points. Effect on the oscillator is under 1 point (W 5.1). |
| 38 | **SIP stoppage ratio** (SIP closures ÷ new registrations) as a contrarian capitulation gauge | **Board: candidate** | Nifty 50 Timing bucket, next to #24 (equity MF net inflows); also the size indices | Retail giving up (ratio above 100%) is a sentiment extreme that #24's rupee inflows don't show. AMFI publishes it monthly (free), and `fetch_amfi_thematic.py` already reads the AMFI report. Blocker: build a history back to about 2016 and test it against 12-month Nifty and Smallcap 250 returns. |
| 39 | **DII buying now absorbs FII selling** (₹19.2L cr DII vs −₹10L cr FII over 36 months) | **Board: candidate** | Nifty 50 #10: test whether the 3-month FII flow still predicts returns since 2021, and whether net institutional flow (FII + DII) or FII flow ÷ DII flow works better | If FII flow has lost its signal, #10 (W 9.0) is over-weighted (Zerodha's 15-year test found no edge in daily flows: see #58). Blocker: monthly DII flow history (NSE provisional data) and a split-sample test before and after 2021. |
| 40 | Earnings upgrades vs downgrades, earnings breadth | **Already covered** | Nifty #7 (3-m EPS revisions), falling-knife veto | No change. |
| 41 | "Real correction" = price + time + valuation (EPS growth while price is flat) | **Already covered** | Own-history P/E in the Valuation buckets; #20 drawdown and years-below display | A flat index with rising EPS already shows up as a lower P/E percentile. |
| 42 | RBI hike cycles hurt only when earnings are weak | **Already covered / knowledge** | Nifty #3 (expected repo change), #26 EPS growth | Five episodes are too few for an interaction rule. |
| 43 | Stagger lump sums by valuation (9–12 months for large caps, 18–24 for mid and small) | **Already covered** | Model action text ("Enter in 3 tranches…"), the fixed-income stagger veto | The board already turns scores into tranche advice. |
| 44 | Cyclical P/E trap at peak earnings (NALCO) | **Already covered** | Sectors peak-earnings guard (#19) | Same idea, at stock level. |
| 45 | US CAPE above 40 and US market cap to GDP of 233% | **Already covered** | Global indices G5 (CAPE z) | No change. |
| 46 | Rebalance bands (5 pp), yearly review, take the year's target return at highs; gold at 10–15%; factors take turns; behaviour rules | **Knowledge only** | — | Allocation and behaviour rules, not entry/exit signals. The 5-pp band is a useful default for the factors model's planned "Rebalance and SIP engine". |

## Week of 2026-12-05: [Bravos Research channel study](bravos-research-channel.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 28 | **Nifty-to-gold ratio** (INR version of Dow-to-gold) against its own history | **Built (display only), 2026-12-05** | See Built | Weighting it into the asset-class model is left open: about two cycles of history. |
| 29 | **Change in US HY spread** (3–6 month widening), not just its level | **Board: candidate** | Nifty 50 i18 and the global-indices T3 block: add a rate-of-change input next to the level | The level (6.0 → 2.5%) is already scored; the channel's point is that credit *moves first*. FRED series is free and daily. Blocker: back-test widening episodes against Nifty and global indices; check it adds to the level and to DXY. |
| 30 | **PMI direction for duration** (falling PMI → long bonds rally) | **Board: candidate** | Fixed-income model, Timing bucket for long G-secs and gilt funds | The fixed-income model has no growth input today; India manufacturing PMI is already collected for Nifty i28, so no new source. Blocker: test 3- and 6-month PMI change against 10-yr G-sec yield changes since 2012. |
| 31 | **Narrow rally:** index near a high while under 35–40% of members are above their 50-day average | **Board: candidate** | Nifty 50 and sector euphoria vetoes, as a flag next to the parabolic check | The vetoes catch broad euphoria (≥80–85% above 200-DMA), not a narrow top. Blocker: Nifty #9 breadth feed is still missing; needs member-level daily prices (the stocks model has the Nifty 50 names). |
| 32 | Global liquidity (US + China + euro area + Japan M2 in USD) instead of US M2, and a gold-vs-liquidity divergence flag | **Already covered (partly) / knowledge** | Gold model #10 (gold per $1T US M2), #15 US M2 YoY | US M2 is a fair proxy; a four-bloc series needs several central-bank sources each month (fails test 4 for now). |
| 33 | Big equity bottoms need HY spread near 10% and rising unemployment | **Already covered** | Nifty i18 cheap anchor 6.0% | A 10% anchor would rarely fire for India; the existing scale is kept. |
| 34 | Bitcoin long-term vs short-term holder supply | **Already covered (roadmap)** | BTC model roadmap item 2 (STH cost basis) | Blocked on a free on-chain history source, as before. |
| 35 | Small-cap turn from under- to outperformance as a buy signal | **Already covered** | Sectors model C8 (contrarian relative strength) and size rotation | Our momentum test (#10) found the contrarian reading right for India. |
| 36 | Bank lending standards, corporate yield curve, hyperscaler CDS, dollar breakout, "monetary reset" | **Knowledge only** | — | US-specific series with no Indian equivalent, already scored elsewhere (DXY), or narrative. |

## Research batch, 2026-11-22: desk research on sector investing

Notes:
- [What the research says](sector-rotation-research-evidence.md)
- [Sector froth signals](sector-froth-signals.md)
- [Valuing cyclical sectors](valuing-cyclical-sectors.md)
- [India sector facts 2016–2026](india-sector-facts-2016-2026.md)
- [Playbook](sector-investing-playbook.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 17 | **Sectoral/thematic fund flows and NFO collections** as froth (market-wide), and **thematic NFOs by theme** (sector-level) | **Built (market-wide part), 2026-11-22**; theme-level part open as #17b | Nifty 50 model and size indices: a froth input next to the existing small/mid MF inflow indicator. Sectors model: an NFO-cluster input in the Sector cycle bucket for the matching theme (defence, PSU, infra, healthcare, consumption). | Strongest evidence of the batch: thematic ETFs lost about 30% risk-adjusted over five years after launch (Ben-David et al.), sector funds have the widest investor-return gap (Morningstar), and India's June 2024 record was followed by −16% three-year category returns. Data is free monthly from AMFI (PDF and Excel). Replaces item 2's missing data source at the theme level. To do: parse the AMFI monthly Excel, build a history back to 2019, and set percentile anchors. |
| 18 | **RBI policy direction** (easing vs tightening) tilts cyclicals vs defensives | **Board: candidate** | Sectors model, Sector cycle bucket for the deep-cyclical and defensive families | One US study (1973–2005) found 2–5% a year. Blocker: check first whether C4 (Nifty 50 Timing import) already carries the rate signal, and test on Indian sector data since 2016 (only about 3 easing and tightening phases, so weak evidence). |
| 19 | **Peak-margin guard for cyclicals:** a low P/E on top-decile margins is not cheap | **Built, 2026-11-22** (with proxies; see Built) | Sectors model, deep-cyclical family: cap C1/C12's "cheap" contribution when operating margin is in the top decile of its 10-year range | Directly prevents the classic cyclical trap (graphite electrodes 2018, metals at commodity peaks). Blocker: needs a 10-year operating-margin history per sector index. |
| 20 | **Drawdown from high and years below it,** shown in each sector's panel | **Built, 2026-11-22** (display only; all 97 assets with daily data) | Sector drawer, next to the parabolic check | Gives context for Buy readings on beaten-down sectors (IT −32%, FMCG −27% today). Uses the daily history the parabolic check already downloads. No score change. |
| 21 | Long-term industry reversal (3–5 years) | **Already covered** | C8 and C16, contrarian | Supported by UK, US and our India data. No change. |
| 22 | Value cyclicals on P/B or normalised earnings | **Already covered** | C1 uses P/B for banks, PSU banks, metal, energy, realty; C12, C15 | No change. |
| 23 | Credit cycle (credit growth, GNPA) drives bank stocks | **Already covered** | Banking module (design §5.2) | The 2018 NPA peak and 2022 PSU Bank surge line up with it. |
| 24 | Business-cycle phase rotation | **Knowledge only** | — | About 2% a year with perfect foresight; nil after costs and timing errors. |
| 25 | Momentum crashes after market falls | **Knowledge only** | — | Matters only if a momentum overlay is ever added. |
| 26 | Nifty 50 concentration in financials (33–38%) | **Knowledge only** | — | An allocation point, not entry/exit timing. |
| 27 | Returns on capital by industry persist for decades | **Already covered** | Own-history anchors per index | Explains why each sector is scored against its own range. |

## Week of 2026-11-22, second batch: three sector-rotation videos

Notes: [Flat markets are not dead markets](flat-markets-are-not-dead-markets.md) (WeekendInvesting) · [Identifying winning sectors](identifying-winning-sectors.md) (ET Money) · [Sector rotation through the economic cycle](sector-rotation-economic-cycle-schwab.md) (Charles Schwab)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 10 | **Follow sector strength (momentum):** all three videos say to rotate into the sectors that are leading | **Checked against data: model unchanged** | Sectors model C8 (6-month relative strength vs Nifty 50), scored as contrarian | Tested on 13 Nifty sector indices, Nov 2016 to Nov 2026 (`scripts/research/sector_momentum_test.py`). Ranking by 6-month strength, the top third beat the bottom third by only −0.2 to +1.0 pp over the next 1–6 months (no real momentum), and *trailed* by 4.0 pp over the next 12 months. Ranking by 12-month strength, the top third trailed by 6.5 pp over 12 months and 7.3 pp over 36. For a holding period of up to 5 years, the contrarian reading in C8 is right. Caveat: overlapping windows and 13 indices, so it is indicative only. |
| 11 | **Sector growth as a multiple of nominal GDP growth:** above GDP is a tailwind; 5–6 times GDP is growth borrowed from the future | **Board: candidate** | Sectors model, as a Sector cycle or Filter input next to C14 (TTM EPS growth) | Adds a scale that works across sectors and links to the earnings-led bubble idea from the first note. Blocker: needs quarterly aggregate revenue per sector index; the stocks model covers only 50 names today. |
| 12 | Sector P/B premium to Nifty 500 against its own median | **Already covered** | Sectors model C3 (relative P/E vs Nifty 50, z-score vs 10-year mean) | Same idea on a different metric. Possible later refinement: use P/B for financials, as C1 already does. |
| 13 | Business-cycle phase decides which sectors lead (financials and cyclicals early, defensives late) | **Already covered / knowledge** | C4 imports the Nifty 50 model's Timing bucket; family weights already treat defensives differently | The neat US sequence does not hold well in India (autos and pharma led one flat phase and lagged the next). No separate phase model. |
| 14 | Defensives win long flat phases | **Knowledge only** | — | Only two past flat phases (2008–14, 2018–21); too few for a rule. |
| 15 | Earnings beats against estimates | **Knowledge only** | — | Needs paid consensus-estimate data (fails test 4). |
| 16 | Sunrise themes, policy cycles, seasonality (ACs, hotels, fertilisers) | **Knowledge only** | — | Stock and theme ideas outside the board's indices. |

## Week of 2026-11-22: [Sector rotation: 7 Indian bull runs](sector-rotation-7-indian-bull-runs.md)

| # | Idea | Decision | Where it would go | Why / blocker |
|---|---|---|---|---|
| 1 | **Parabolic move:** price more than 70% above its 150-day EMA marks euphoria | **Built as a flag** (2026-11-22) | See "Built" above | The back-test showed it is not a reliable sell signal on its own, so it does not move scores. |
| 2 | **Issuance froth:** a cluster of IPOs and QIPs in one sector signals a peak | **Board: candidate** | Sectors model, Sector cycle bucket, extending the existing "IPO + SME issuance" indicator (design §5.1, size indices only) to the thematic and cyclical families | Fits the capital-cycle logic. Blocker: no free monthly source that counts issues by sector; NSE and Prime Database lists would need manual tagging each month. |
| 3 | **Rate of change of growth:** when revenue growth keeps slowing (for example 50–60% down to 15–20%), a richly valued stock de-rates | **Board: candidate** | Nifty 200 stocks model, as an exit-side indicator (2–4 quarter change in revenue growth), weighted more when the stock's P/E is high against its own history | Directly an exit signal. Blocker: needs 4–6 quarters of revenue per stock in the inputs file; today the model holds one snapshot. |
| 4 | **Cycle length** (long, medium or short) decides how long to stay with a sector | **Board: candidate** | A per-index field in `nifty-sectors-config.json`, shown in the drawer and used to stretch or shorten the "Trim into rallies" advice | Changes how long to hold, which the board doesn't express today. Blocker: needs a rule for which sector gets which length that isn't pure opinion. |
| 5 | Breadth: 90–95% of stocks above their 200-day average signals market euphoria | **Already covered** | Sectors model euphoria veto (% of members above 200-DMA ≥85% plus index ÷ 200-DMA ≥1.15) | No change. The video's 90–95% market-wide reading is consistent with the existing threshold. |
| 6 | Sector P/E against its own long-term range | **Already covered** | Valuation bucket of the sectors and Nifty 50 models (own-history percentiles) | No change. |
| 7 | Relative strength score above 75 to spot new leaders | **Knowledge only** | — | A stock-screening tool for finding themes beyond the board's 20 indices. The sectors model already has a Relative output for the indices it scores. |
| 8 | Capital-cycle stages for specific industries (hotels, transformers, cables, paints, solar, smart meters) | **Knowledge only** | — | Industry calls outside the board's indices, and they are the presenter's opinion. Useful context for stock research. |
| 9 | Valuation-led vs earnings-led bubbles; the seven bull runs and their leaders | **Knowledge only** | — | Frameworks and history. Worth re-reading when a sector score sits at an extreme. |
