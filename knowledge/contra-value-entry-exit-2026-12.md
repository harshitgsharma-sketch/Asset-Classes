# Contra and value investing: entry and exit points by sector, December 2026

- **Source:** Synthesis of every contrarian or value note in this folder, plus a back-test on NSE month-end sector P/E, P/B, dividend yield and total-return indices (`scripts/research/contra_entry_exit_test.py`, data in `models/nse-history/nse_sector_data.csv`). Index closes for 23 Nov and 11 Dec 2026 from Yahoo Finance. Stock readings from the board's stock model (`data/signals.json`, 12 Dec 2026).
- **Added:** 2026-12-12
- **Tags:** research, contrarian, value, entry, exit, sectors, back-test
- **Relevant models here:** Nifty sectors oscillator (Valuation bucket, C8/C16 contrarian relative strength, peak-earnings guard); stocks model; parabolic flag.

> Research, not investment advice. Thresholds come from one or two cycles per sector, the months overlap, and NSE changed its P/E basis in Apr 2021 and its P/B basis in Sep 2023. Treat every level below as a zone to recheck each month, not a target.

## 1. What the sources say

| Source | Contrarian or value point | Weight |
|---|---|---|
| [Sector rotation research](sector-rotation-research-evidence.md) | Over 3–5 years, past-losing industries beat past winners (UK, US). Our India test: 12-month leaders trailed laggards by 6.5 pp the next year and 7.3 pp over 3 years. | Strong |
| [India sector facts](india-sector-facts-2016-2026.md) | Last year's best four sectors beat the Nifty again only 47% of the time, the worst four 56%. IT (−32%) and FMCG (−27%) are furthest below their highs. Size any sector for a 60–70% fall. | Strong (our data) |
| [Valuing cyclicals](valuing-cyclical-sectors.md) | For cyclicals a low P/E often marks the top (Lynch). Use P/B or normalised earnings; watch the capital cycle (supply). | Strong |
| [Sector froth](sector-froth-signals.md) | Fund launches, IPO waves and capex booms cluster near tops: the exit side of contrarian investing. | Strong |
| [Market legends council](market-legends-council-2026-11-23.md) | Niederhoffer: the hated (IT, FMCG, China) beat the loved over 3–5 years. Tudor Jones: don't buy below the 200-day; wait for price to turn. Marks: add to cold assets in instalments. | Opinion, board numbers |
| [Watchlist analysis](watchlist-analysis-2026-11.md) | Infosys and ITC are the cheap, high-quality names; cyclicals on the short-term list may be cheap only on peak earnings. | Board model |
| [Yadnya and Parimal Ade](yadnya-parimal-ade-channels.md) | NALCO looked cheap on super-cycle earnings; low bank P/B can come from book growth, not a fall in price. | Case studies |
| [ET Money](et-money-channel.md) | Prefer P/B, CAPE and dividend yield to trailing P/E. Fast re-rating marks bubbles (checked: modest for the Nifty 50). | Checked |
| [Hedge Fund Explained](hedge-fund-explained-channel.md) | A low P/E is the market forecasting a decline; the question is whether the feared decline is real (value trap vs bargain). | Framework |
| [Identifying winning sectors](identifying-winning-sectors.md) | Buy laggards as a value bet; compare each sector's premium to its own median. | Framework |
| [Flat markets](flat-markets-are-not-dead-markets.md), [WeekendInvesting](weekendinvesting-alok-jain-channel.md), [Zerodha](in-the-money-zerodha-channel.md) | The momentum side. Our tests found no usable sector momentum in India 2016–26; trend rules cut drawdowns, not returns. | Counterweight |
| [Sector playbook](sector-investing-playbook.md) | Buy sectors cheap against their own history; lean against 1–3 year leadership. | Synthesis |

**Agreement:** buy what is cheap against its own history and unloved; stage entries; size for deep falls. **Disagreement:** whether to wait for price to turn (Tudor Jones) or buy into weakness (Niederhoffer). The back-test below settles this sector by sector.

## 2. The test

For each sector index, every month from about 2010: where the valuation stood in its own trailing 10 years (percentile, point in time, at least 5 years of history), then the sector's total return over the next 12 and 36 months minus the Nifty 50 TRI. P/B for cyclicals and financials, P/E for IT, FMCG and Pharma, with the other yardsticks as checks.

### Forward return vs Nifty 50, by valuation percentile (36 months, pp a year; share of months positive)

| Sector (yardstick) | ≤20th (cheap) | 20–40 | 40–60 | 60–80 | ≥80 (rich) | Verdict |
|---|---|---|---|---|---|---|
| IT (P/E) | **+7.9 (100%)** | +2.3 | +4.3 | −3.5 | −4.1 (16%) | Works both ways |
| IT (P/B) | **+9.1 (100%)** | +6.6 | −2.8 | −4.1 | −5.4 (3%) | Works both ways |
| Bank (P/B) | **+6.6 (100%)** | +5.8 (100%) | +2.6 | −0.9 | −4.4 (20%) | Works both ways |
| Bank (P/E) | +1.6 | +2.1 | +1.4 | +3.6 | −4.1 | Weak: use P/B |
| Metal (P/B) | **+23.2 (100%)** | +19.8 | +9.5 | +3.9 | +5.2 | Strong entry signal, weak exit |
| Auto (P/B) | +5.8 | +9.5 | +13.8 | **−17.5 (21%)** | **−17.2 (0%)** | Exit signal strong |
| Pharma (P/E) | +5.2 (88%) | +1.5 | +8.0 | −8.6 | 0.0 | Mixed |
| Pharma (P/B) | +0.8 | +10.6 | +1.5 | −4.4 | **−17.2 (0%, n=14)** | Exit signal strong |
| Midcap 100 (P/B) | +10.2 (100%) | +1.5 | +6.2 | +5.7 | +8.8 | Cheap helps; rich didn't hurt |
| FMCG (P/E, P/B, yield) | no history / +2.5 | −2.8 | +3.9 | +1.6 | +0.4 | **Valuation did not predict** |
| Realty (P/B) | −4.5 (30%) | 0.0 | −9.0 | −6.1 | **+12.5** | **Inverted: cheap was a trap** |

Full 12-month and absolute figures are in the script output. Smallcap (P/B from 2016) has too few cheap months to judge.

### Should you wait for price to turn? (cheapest 30% of months, 12-month relative return)

| Sector | Price above its 10-month average | Below it | Reading |
|---|---|---|---|
| IT | **+19.2** (n=22) | **−9.7** (n=37) | Wait for confirmation |
| Bank | +6.6 | +16.2 | Buying weakness was fine |
| Metal | +57.0 (n=4) | +23.8 | Both fine; tiny sample |
| Pharma | +10.4 | +18.2 | Buying weakness was fine |
| Auto | −4.5 | +4.8 | Buying weakness was fine |

So Tudor Jones is right for IT (a de-rating sector where cheap got cheaper), and Niederhoffer is right for banks and cyclicals at a valuation low.

## 3. The rules this supports

**Entry (per sector, on the yardstick that worked above):**
1. Valuation at or below the **30th percentile** of its own 10 years.
2. Cyclicals (Metal, Auto, Energy, PSU Bank, Realty): the board's peak-earnings guard is off, and P/B, not P/E, is cheap.
3. IT only: price above its 10-month average or 150-day EMA.
4. Buy in thirds: one third at the 30th percentile, one at the 20th (or 3 months later), one at the 10th (or 6 months later).
5. Size each sector for a 60–70% fall and a 3–5 year wait.

**Exit:**
1. Trim a third at the **70th percentile**, a third at the 80th, the rest at the 90th; or when the board's score passes 65; or when the parabolic flag fires (50%+ above the 150-day EMA).
2. Prefer **thesis stops** to tight price stops: sector falls of 40–70% were normal in 2016–26, so a 15% stop whipsaws. Write the thesis break down at entry (IT: revenue growth negative for two more quarters; banks: GNPA turning up; metals: prices falling while capacity is added).

**Don't use valuation alone for FMCG or Realty.** FMCG is a defensive to hold, not a re-rating bet; Realty moved with the cycle and sentiment, not P/B.

## 4. Where the sectors stand now (11 Dec 2026)

Levels translate the valuation thresholds into index points, **assuming earnings and book value stay where they were on 23 Nov**. Earnings grow, so the levels drift up over time: recompute each month.

| Priority | Sector | Index (11 Dec) | Valuation now (pct of own 10 yrs) | Entry zones (thirds) | Trim zones (thirds) | Board score | Call |
|---|---|---|---|---|---|---|---|
| 1 | **Nifty IT** | 34,192 | P/E ~20.8 (~30th); P/B ~5.95 | 33,900 (p30) · 32,150 (p20) · 28,450 (p10) | 45,600 (p70) · 49,200 (p80) · 54,900 (p90) | 27.9 Buy | **Entry zone, confirmation present** (9.6% above the 150-EMA). First third now-ish; add on dips toward 32,150. Caveat: cheap against the post-2021 range, at the top of the pre-Covid 15–20× range; AI de-rating may be structural. |
| 2 | **Nifty Bank / Fin Services** | 64,553 | P/B ~1.94 (~10th) | already below p20 (72,200) | 96,500 (p70) · 99,200 (p80) · 104,500 (p90) | 44.2 Accumulate | **Value with momentum**, not a hated trade: index at its high, but book has grown faster than price. Accumulate; no need to wait for a dip. |
| 3 | **Nifty FMCG** | 49,150 | P/B ~8.2, below its 10-yr low (p10 8.9) | — | — | 38.2 Accumulate | Cheapest in 10+ years, but valuation never predicted FMCG returns. Accumulate slowly as a defensive; judge on volume growth, not multiples. |
| 4 | Nifty Auto | 28,700 | P/B ~4.48 (~30th) | 28,200 (p30) · 26,200 (p20) · 22,900 (p10) | 34,100 (p70) · 37,300 (p80) | 53.5 Hold | Fair. Hold; the trim zone matters most here (rich Auto lost 17 pp/yr). |
| 5 | Oil & Gas / Energy | 36,702 (Energy) | Oil & Gas P/B 1.39 (~6th) | — | — | 50.1 Hold | Cheap on book, but no TRI to test and Brent ($82.7) near the top of its range: a possible peak-earnings trap. Small, stock-level only. |
| — | Nifty Metal | 11,642 | P/B ~2.47 (~78th) | 6,800 (p30) · 6,200 (p20) | 12,150 (p80) · 13,000 (p90) | 64.1 Hold | **Not value now.** The best entry signal in the test, but it needs a ~40% lower index. Wait. |
| — | **Nifty Pharma** | 30,224 | P/E ~48.6 (above p90); P/B 89th | re-entry ≈ 20,400 (P/E p30) | **in the trim zone now** | 72.7 Trim | **Exit side.** Rich Pharma P/B was followed by −17 pp/yr vs Nifty (n=14). Trim in thirds. |
| — | Midcap / Smallcap | — | P/B 73rd–84th | — | — | 48.6 / 63.3 | Not value; the crowded trade. |
| — | Realty | 947 | P/B ~4.1 (78th) | — | — | 45.8 Accumulate | Valuation not predictive; leave to the board's other inputs. |

## 5. Stocks inside the favoured sectors

Board stock model, 12 Dec 2026 (1 cheap → 100 rich; ≤35 Buy). Same rules: cheap against the sector and own history, quality high, price confirmation where the sector needs it.

| Stock | Score | P/E vs sector | Price setup | Reading |
|---|---|---|---|---|
| Infosys | 29.4 Buy | 14.1 vs 18.8 | −39% from high, 5.6% above 150-EMA | Contrarian quality; confirmation present. Thirds. Exit at score ≥65 or P/E back near the sector median. |
| TCS | 30.6 Buy | 15.7 vs 18.8 | −41%, 10% above EMA | Same as Infosys; highest ROE (49%). |
| Wipro | 36.7 Accumulate | 14.6 vs 18.8 | −45%, above EMA | Cheaper, weaker quality (ROE 15%). Smaller. |
| ITC | 36.5 Accumulate | 19.9 vs 33.4 | −40%, 4% above EMA | The FMCG value name; ROE 33%. EPS includes a demerger one-off. |
| Colgate | 39.4 Accumulate | 35.1 vs 33.4 | −55%, 9% below EMA | Quality, deep drawdown, still falling: wait for a recross of the EMA. |
| HDFC Bank | 42.8 Accumulate | 16.3 vs 17.4 | −16%, above EMA | Lagging bank in a cheap sector. |
| SBI | 32.7 Buy | 12.6 vs 8.4 (PSU bank) | −8%, above EMA | Cheap on the model, but PSU Bank P/B is not cheap (75th pct). |
| Axis Bank | 36.7 Accumulate | 14.6 vs 17.4 | near high | Value with momentum. |
| DCB Bank | 31.8 Buy | 9.2 vs 17.4 | above EMA | Cheap, middling quality: small. |
| ONGC, IOC, Coal India | 24–28 Buy | 4–7 vs 13.2 | below or near EMA | Commodity-linked: low P/E may be peak earnings. Small, staged. BPCL is vetoed (falling knife). |
| NALCO, NMDC | 12 / 24 | 7.8 / 8.1 vs 14.5 | 11–13% below EMA | Metal sector is rich on P/B: classic Lynch trap risk. Wait for a recross. |
| Amara Raja | 43.4 Accumulate | 17.1 vs 31.2 | −58%, 11% below EMA | Wait. |
| Sun Pharma and pharma names | — | — | — | Sector in the trim zone: trim rather than add. |

## 6. Caveats

- **Few cycles.** 10-year windows contain one or two cycles per sector; months overlap, so n overstates the evidence. Metal's cheap buckets are 7–15 months.
- **Series breaks.** NSE moved P/E to consolidated earnings in Apr 2021 and P/B in Sep 2023 (IT P/B fell 19% on the switch, Nifty 50 21%, Bank 4%). Both make today look cheaper against older months. IT is cheap on every window from 2021 on, but only middling against 2005–2026 as a whole.
- **Price indices only for the levels.** The back-test uses TRIs; the index levels in section 4 are price indices.
- **Structural breaks.** IT (AI and services demand) and FMCG (quick commerce, new competitors) may have lower normal multiples from here. The test cannot see that.
- **No tested Oil & Gas, PSU Bank, Fin Services or Pvt Bank TRIs** in the NSE file yet.

## What this means for the board

Triaged in the [board backlog](board-backlog.md) as #68:
- **Board candidate:** choose each sector's valuation yardstick by back-test, not by family: FMCG and Realty valuation was not predictive; Pharma and Auto at the 80th percentile were strong exit signals; Bank on P/B, not P/E. Needs the sectors model's C1 weights reviewed and shown before anything changes.
- **Knowledge only:** the staging and price-confirmation rules (IT needs confirmation; banks and cyclicals don't), which match the board's existing staging advice.

## Sources

- Our test: `scripts/research/contra_entry_exit_test.py` on `models/nse-history/nse_sector_data.csv` (NSE month-end P/E, P/B, dividend yield, TRI, 2005–Nov 2026).
- Index closes: Yahoo Finance (23 Nov and 11 Dec 2026). Stock readings: `data/signals.json`.
- Notes linked in section 1.
