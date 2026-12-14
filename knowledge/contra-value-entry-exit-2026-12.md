# Contra and value investing: entry and exit points by sector, December 2026

- **Source:** Synthesis of every contrarian or value note in this folder, plus a back-test on NSE month-end sector P/E, P/B, dividend yield and total-return indices (`scripts/research/contra_entry_exit_test.py`, data in `models/nse-history/nse_sector_data.csv`). Index closes for 23 Nov and 11 Dec 2026 from Yahoo Finance. Stock readings from the board's stock model (`data/signals.json`, 12 Dec 2026).
- **Added:** 2026-12-12 (all-index section and P/B splice added the same day)
- **Tags:** research, contrarian, value, entry, exit, sectors, back-test
- **Relevant models here:** Nifty sectors oscillator (Valuation bucket, C8/C16 contrarian relative strength, peak-earnings guard); stocks model; parabolic flag.

> Research, not investment advice. Thresholds come from one or two cycles per sector, the months overlap, and NSE changed its P/E basis in Apr 2021 and its P/B basis in Sep 2023. Treat every level below as a zone to recheck each month, not a target.

## Summary: what to enter and exit (11 Dec 2026)

Ranked on valuation against each index's own 10 years, giving more weight to sectors where the back-test (section 2) found that valuation predicted returns. Detail for every index is in section 7.

### At a glance: enter and exit in one table

The market-cap rows use slices that don't overlap: Nifty 50 (the 1st–50th largest companies), Next 50 (51st–100th), Midcap 150 (101st–250th), Smallcap 250 (251st–500th), Microcap 250 (501st–750th). Only four are rated, so the table shows two to enter and two to exit, and Microcap is left out. The sector rows do overlap: Financial Services and Nifty 50 both hold the big banks.

| Action | Rank | Index | Type | Valuation now (own 10-yr percentile) | Levels (index, 11 Dec 2026) | Call |
|---|---|---|---|---|---|---|
| **Enter** | 1 | Nifty Bank | Sector | P/B 12th | 64,553 now; trim 92,400 / 95,200 / 98,800 | Accumulate |
| **Enter** | 2 | Nifty IT | Sector | P/E 32nd, dividend yield 96th | 34,192 now; add near 33,900 / 32,150 / 28,450 while above trend; trim from 45,600 | Buy in thirds |
| **Enter** | 3 | Nifty Financial Services | Sector | P/B 8th | — | Small; overlaps Bank |
| **Enter** | 1 | Nifty Next 50 | Market cap (51–100) | P/E 2nd | — | Cheapest slice; earnings ahead of price |
| **Enter** | 2 | Nifty 50 | Market cap (1–50) | P/E 18th | — | Enter or hold |
| **Exit** | 1 | Nifty Pharma | Sector | P/E and P/B 92nd | 30,224 now; re-enter near 20,400 | Trim |
| **Exit** | 2 | Nifty Metal | Sector | P/B 78th | 11,642 now; re-enter near 6,800 | Trim / wait |
| **Exit** | 3 | Nifty PSU Bank | Sector | P/B 76th | — | Trim |
| **Exit** | 1 | Nifty Smallcap 250 | Market cap (251–500) | P/E 53rd, P/B 67th; price ahead of earnings | — | Trim |
| **Exit** | 2 | Nifty Midcap 150 | Market cap (101–250) | P/E 30th, P/B 69th | — | Hold, don't add |

### Sectors: top three to enter

| Rank | Index | Why | How |
|---|---|---|---|
| 1 | **Nifty Bank** | P/B at the 12th percentile (adjusted for the 2023 switch), even at an all-time high, because book grew faster than price. Bought this cheap, it beat the Nifty by 6.6 pp/yr over 3 years in every month tested. | Accumulate now. Trim at 92,400 / 95,200 / 98,800. |
| 2 | **Nifty IT** | P/E at the 32nd percentile, dividend yield at the 96th. Bought this cheap, it beat the Nifty by 7.9 pp/yr. | Thirds near 33,900 / 32,150 / 28,450, only while price is above its trend line (it is now). Trim from 45,600. |
| 3 | **Nifty Financial Services** | P/B at the 8th percentile, the cheapest of the three; the back-test signal was weaker here. | Smaller position; overlaps heavily with Bank. |

### Sectors: bottom three to exit

| Rank | Index | Why |
|---|---|---|
| 1 | **Nifty Pharma** | P/E and P/B at the 92nd percentile. Bought this rich, it trailed the Nifty by 17 pp/yr over 3 years. |
| 2 | **Nifty Metal** | P/B at the 78th percentile; price up 15.5% a year on flat earnings. |
| 3 | **Nifty PSU Bank** | P/B at the 76th percentile; it only paid when bought in its cheapest fifth. |

Next in line: Nifty Auto (60th percentile); trim above about 29,400.

### Market-cap slices (non-overlapping), cheapest first

Tracked as five mutually exclusive slices: Nifty 50, Next 50, Midcap 150, Smallcap 250 and Microcap 250.

| Rank | Index | P/E | P/E pct | P/B | P/B pct | 5-yr EPS / price growth | Call |
|---|---|---|---|---|---|---|---|
| 1 | **Nifty Next 50** | 17.8 | **2** | 3.54 | 22 (raw, flattered) | 17.4% / 11.4% | **Enter.** Cheapest slice; earnings well ahead of price. |
| 2 | **Nifty 50** | 21.1 | 18 | 3.18 | 48 (adjusted) | 11.1% / 8.2% | **Enter or hold.** Fair to slightly cheap. |
| 3 | Nifty Midcap 150 | 28.3 | 30 | 4.00 | 69 | 16.2% / 14.2% | **Hold, don't add.** Rich on book; Midcap paid +10 pp/yr only when bought cheap. |
| 4 | **Nifty Smallcap 250** | 32.7 | 53 | 3.49 | 67 | 11.7% / 13.0% | **Trim.** Price has outrun earnings. |
| — | Nifty Microcap 250 | 24.6 | n/a | 2.99 | n/a | 28.6% / 19.1% | **Not rated:** valuation data starts 2021. P/E below its short median (29.0), P/B slightly above (2.8). Small only. |

Large-cap P/B percentiles are flattered by NSE's Sep 2023 switch (Nifty 50: 11th raw, 48th adjusted), so large caps are ranked on P/E; mid and small-cap P/B was barely affected. The board's size model agrees: underweight mid and small caps.

### Exit targets for the entries: five sectors and two market-cap slices

Each target is the index level at which valuation would reach the 70th, 80th and 90th percentile of its own history. Sell a third at each. Levels use earnings and book value as of 11 Dec 2026 (indexpe.in daily data); as earnings grow, the levels rise, so recompute monthly.

| Index | Now | Yardstick | Trim ⅓ (70th) | Trim ⅓ (80th) | Trim ⅓ (90th) | Exit early if |
|---|---|---|---|---|---|---|
| Nifty Bank | 64,553 | P/B, 10 yrs, spliced | 92,400 (+43%) | 95,200 (+47%) | 98,800 (+53%) | Bad loans rise again, or board score > 65 |
| Nifty IT | 34,192 | P/E, 10 yrs | 45,600 (+33%) | 49,200 (+44%) | 54,900 (+61%) | Index falls back below its 10-month average (the entry needed it above) |
| Nifty Financial Services | 28,920 | P/B, 10 yrs, spliced | 35,800 (+24%) | 37,200 (+29%) | 38,500 (+33%) | Same as Bank |
| Nifty Private Bank | 31,933 | P/B, 10 yrs, spliced (39th percentile spliced; 21st raw) | 38,000 (+19%) | 39,700 (+24%) | 41,400 (+30%) | Same as Bank |
| Nifty India Consumption | 12,435 | P/E, **5 yrs only** (longer history not public) | 13,200 (+6%) | 14,050 (+13%) | 14,900 (+20%) | First trim is close; 10-yr median P/E 44.1 ≈ 13,650 |
| **Nifty Next 50** (51st–100th) | 73,612 | P/E, 5 yrs (consolidated basis throughout) | 102,000 (+39%) | 105,400 (+43%) | 108,600 (+48%) | Earnings fall: the entry case is earnings growth (17%/yr over 5 yrs) outrunning price |
| **Nifty 50** (1st–50th) | 25,922 | P/E, 5 yrs (consolidated basis throughout) | 27,550 (+6%) | 27,900 (+8%) | 28,400 (+10%) | Nifty 50 model score > 65 |

Bank and IT targets match section 4. Financial Services, Private Bank and Consumption were computed the same way on 12 Dec 2026. Checked by reproducing Bank from the NSE file, which gave 91,300 / 95,100 / 97,600, within 1–2% of section 4. Private Bank's 10-year P/E range is stretched by loss-hit years (its P/E-based levels came out at 49,600–66,400), so P/B is used. After the 2023 splice it is only fair value, not cheap, so the upside is small.

**Market-cap slices:** only two slices are entries. Midcap 150 is "hold, don't add" and Smallcap 250 is "trim", so there is no third. The slices use P/E over 5 years so the whole window is on NSE's consolidated basis (from Apr 2021). The 10-year range mixes in standalone P/Es from the 2020–21 earnings dip, which would put Nifty 50 targets at 32,300 / 33,500 / 36,000, too high to trust. The Nifty 50's P/E has stayed in a narrow 20–23 band for 5 years, so its targets sit close. From here its returns have to come from earnings growth, not re-rating: hold it as the core rather than expecting a quick exit. Next 50 has the most room of any entry, because its P/E fell from about 26 to 18 while earnings grew.

### Sell levels and buy-back levels for the three sector exits

Same method run in reverse. **Sell** levels are the 70th, 80th and 90th percentile of the sector's own 10-year price-to-book (spliced for NSE's 2023 change). Any level already passed means that third is due now. **Buy-back** levels are the 30th, 20th and 10th percentile. Price-to-book is the yardstick the back-test supported for all three. Book values as of 11 Dec 2026; recompute monthly.

| Index | Now (11 Dec) | P/B percentile | Sell ⅓ (70th) | Sell ⅓ (80th) | Sell ⅓ (90th) | What to do now | Buy back ⅓ at (30th / 20th / 10th) |
|---|---|---|---|---|---|---|---|
| Nifty Pharma | 30,225 | 98th | 25,000 ✓ passed | 26,700 ✓ passed | 28,200 ✓ passed | **Exit fully.** Above every sell level | 18,800 (−38%) / 17,700 (−41%) / 15,900 (−47%) |
| Nifty PSU Bank | 9,849 | 88th | 8,800 ✓ passed | 9,400 ✓ passed | 9,900 (+1%) | **Sell two-thirds now**, last third at 9,900 | 6,500 (−34%) / 5,700 (−42%) / 5,300 (−47%) |
| Nifty Metal | 11,642 | 77th | 11,000 ✓ passed | 12,100 (+4%) | 13,000 (+12%) | **Sell a third now**, the rest at 12,100 and 13,000 | 6,400 (−45%) / 5,800 (−50%) / 4,800 (−59%) |

- **Sell the remainder early** if Metal or PSU Bank closes a month below its 10-month average. For cyclicals, a turn in price is often the first sign earnings have peaked.
- **Pharma on P/E** says much the same: 92nd percentile, sell levels 23,700 / 26,500 / 29,700, all passed. Its P/E buy-back zone (20,400 / 19,700 / 18,700) is a little higher than the P/B one; section 4's 20,400 is the P/E figure.
- **Metal and PSU Bank look cheap on P/E** (38th and 45th percentile), because P/E flatters cyclicals near peak earnings. That's why P/B is used for them.
- Buy-back levels sit 34–59% below today. Sectors fell that far at some point in 2016–26, but they may not get there again; re-enter in thirds only if they do.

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
| PSU Bank (P/B, price only) | **+19.5** (67%) | −16.9 | −20.0 | −23.4 | +15.0 (n=8) | Only the cheapest fifth worked |
| Fin Services (P/B, price only) | +0.5 (n=4) | +3.4 | +2.2 | +2.3 | −1.7 (38%) | Weak; rich end mildly negative |
| Media (P/B, price only) | **−13.5 (0%)** | — | — | — | −27.2 | Structural decline: cheap was a trap |

Full 12-month and absolute figures are in the script output. PSU Bank, Fin Services and Media have no TRI in the NSE file, so they use Yahoo price indices against the Nifty 50 price index (dividends left out); Private Bank has too little overlapping history to judge. Smallcap (P/B from 2016) has too few cheap months to judge.

### Should you wait for price to turn? (cheapest 30% of months, 12-month relative return)

| Sector | Price above its 10-month average | Below it | Reading |
|---|---|---|---|
| IT | **+19.2** (n=22) | **−9.7** (n=37) | Wait for confirmation |
| Bank | +6.6 | +16.2 | Buying weakness was fine |
| Metal | +57.0 (n=4) | +23.8 | Both fine; tiny sample |
| Pharma | +10.4 | +18.2 | Buying weakness was fine |
| PSU Bank | **+20.6** | +2.6 | Wait for confirmation |
| Media | +6.5 | −24.9 | Wait (and mostly avoid) |
| Auto | −4.5 | +4.8 | Buying weakness was fine |

So Tudor Jones is right for IT and PSU Bank (sectors where cheap got cheaper), and Niederhoffer is right for banks and cyclicals at a valuation low.

## 3. The rules this supports

**Entry (per sector, on the yardstick that worked above):**
1. Valuation at or below the **30th percentile** of its own 10 years.
2. Cyclicals (Metal, Auto, Energy, PSU Bank, Realty): the board's peak-earnings guard is off, and P/B, not P/E, is cheap.
3. IT and PSU Bank: price above its 10-month average or 150-day EMA.
4. Buy in thirds: one third at the 30th percentile, one at the 20th (or 3 months later), one at the 10th (or 6 months later).
5. Size each sector for a 60–70% fall and a 3–5 year wait.

**Exit:**
1. Trim a third at the **70th percentile**, a third at the 80th, the rest at the 90th; or when the board's score passes 65; or when the parabolic flag fires (50%+ above the 150-day EMA).
2. Prefer **thesis stops** to tight price stops: sector falls of 40–70% were normal in 2016–26, so a 15% stop whipsaws. Write the thesis break down at entry (IT: revenue growth negative for two more quarters; banks: GNPA turning up; metals: prices falling while capacity is added).

**Don't use valuation alone for FMCG or Realty.** FMCG is a defensive to hold, not a re-rating bet; Realty moved with the cycle and sentiment, not P/B.

## 4. Where the sectors stand now (11 Dec 2026)

Levels translate the valuation thresholds into index points (P/B levels on the spliced history, see section 7), **assuming earnings and book value stay where they were on 23 Nov**. Earnings grow, so the levels drift up over time: recompute each month.

| Priority | Sector | Index (11 Dec) | Valuation now (pct of own 10 yrs) | Entry zones (thirds) | Trim zones (thirds) | Board score | Call |
|---|---|---|---|---|---|---|---|
| 1 | **Nifty IT** | 34,192 | P/E ~20.8 (~30th); P/B ~5.95 | 33,900 (p30) · 32,150 (p20) · 28,450 (p10) | 45,600 (p70) · 49,200 (p80) · 54,900 (p90) | 27.9 Buy | **Entry zone, confirmation present** (9.6% above the 150-EMA). First third now-ish; add on dips toward 32,150. Caveat: cheap against the post-2021 range, at the top of the pre-Covid 15–20× range; AI de-rating may be structural. |
| 2 | **Nifty Bank / Fin Services** | 64,553 | P/B ~1.94 (~12th, spliced) | already below p20 (72,400) | 92,400 (p70) · 95,200 (p80) · 98,800 (p90) | 44.2 Accumulate | **Value with momentum**, not a hated trade: index at its high, but book has grown faster than price. Accumulate; no need to wait for a dip. |
| 3 | **Nifty FMCG** | 49,150 | P/B ~8.2, below its 10-yr low (p10 8.9) | — | — | 38.2 Accumulate | Cheapest in 10+ years, but valuation never predicted FMCG returns. Accumulate slowly as a defensive; judge on volume growth, not multiples. |
| 4 | Nifty Auto | 28,700 | P/B ~4.48 (~60th once the 2023 P/B switch is spliced; 32nd raw) | 22,100 (p30) · 20,100 (p20) · 17,300 (p10) | 29,400 (p70) · 30,650 (p80) · 33,100 (p90) | 53.5 Hold | **Fair, close to the trim zone.** Rich Auto lost 17 pp/yr, so start trimming above ~29,400. |
| 5 | Oil & Gas / Energy | 36,702 (Energy) | Oil & Gas P/B 1.39 (~6th) | — | — | 50.1 Hold | Cheap on book, but no TRI to test and Brent ($82.7) near the top of its range: a possible peak-earnings trap. Small, stock-level only. |
| — | Nifty Metal | 11,642 | P/B ~2.47 (~78th) | 6,400 (p30) · 5,900 (p20) | 11,000 (p70) · 12,150 (p80) · 13,000 (p90) | 64.1 Hold | **Not value now.** The best entry signal in the test, but it needs a ~40% lower index. Wait. |
| — | **Nifty Pharma** | 30,224 | P/E ~48.6 (above p90); P/B 92nd spliced (p90 ≈ 28,100) | re-entry ≈ 20,400 (P/E p30) | **in the trim zone now** | 72.7 Trim | **Exit side.** Rich Pharma P/B was followed by −17 pp/yr vs Nifty (n=14). Trim in thirds. |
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
- **No TRIs for Oil & Gas, PSU Bank, Fin Services or Pvt Bank** in the NSE file yet; the last three are tested on price only.
- **The 2023 P/B switch matters a lot for some indices** (section 7): Nifty 50 P/B is 8th percentile raw but 48th spliced, Auto 32nd → 60th. The first version of this note used raw P/B for Auto; corrected the same day.

## 7. Every sector and market-cap index, 11 Dec 2026

Current P/E, P/B and dividend-yield percentiles against each index's own 10 years (daily data from [indexpe.in](https://indexpe.in), 11 Dec 2026). "P/B spliced" rescales pre-Sep-2023 values by the size of NSE's switch for that index (our NSE file), so it is the fairer number where shown. Yield percentile: high = cheap. "5-yr EPS / price" is compound growth a year; EPS well ahead of price means the multiple has compressed.

**Reading:** the yardstick the back-test supports for that index (P/E for IT, P/B for the financial, cyclical and size indices); for untested indices the average of P/E and P/B (P/B alone for cyclicals). ≤30 value zone · 30–45 leaning cheap · 45–60 fair · 60–75 leaning rich · ≥75 trim zone.

### Market-cap indices

| Index | P/E | P/E pct | P/B | P/B pct (raw) | P/B spliced | Yield pct | 5-yr EPS / price | Reading |
|---|---|---|---|---|---|---|---|---|
| Nifty Next 50 | 17.8 | **2** | 3.54 | 22* | — | 61 | 17.4% / 11.4% | **Cheapest broad index.** Value zone on P/E even allowing for the 2021 switch |
| Nifty 100 | 20.5 | 8 | 3.24 | 11* | — | 68 | 12.2% / 8.5% | Leaning cheap |
| Nifty 200 | 21.6 | 10 | 3.36 | 22* | — | 60 | 12.5% / 9.5% | Leaning cheap |
| Nifty 500 | 22.6 | 16 | 3.39 | 34* | — | 58 | 12.5% / 9.8% | Leaning cheap |
| Nifty 50 | 21.1 | 18 | 3.18 | 11 | **48** | 71 | 11.1% / 8.2% | Fair to slightly cheap (33) |
| Nifty MidSmallcap 400 | 29.7 | 28 | 3.81 | 68 | — | 44 | 14.7% / 13.8% | Leaning rich on book |
| Nifty Midcap 150 | 28.3 | 30 | 4.00 | 69 | — | 52 | 16.2% / 14.2% | Leaning rich on book |
| Nifty Midcap 50 | 30.6 | 38 | 3.92 | 75 | — | 38 | 14.8% / 15.8% | Leaning rich |
| Nifty Midcap 100 | 28.0 | 33 | 3.97 | 75 | **73** | 34 | 16.0% / 14.9% | Leaning rich. Tested: cheap Midcap paid +10 pp/yr; we are far from it |
| Nifty Smallcap 250 | 32.7 | 53 | 3.49 | 67 | — | 31 | 11.7% / 13.0% | Leaning rich |
| Nifty Smallcap 100 | 35.4 | 65 | 3.87 | 79 | **79** | 9 | 9.5% / 12.0% | **Trim zone**: price has outrun earnings |
| Nifty Smallcap 50 | 33.7 | 67 | 4.02 | 94 | — | 16 | 13.2% / 13.4% | **Trim zone** |

\* Raw P/B for broad large-cap indices is flattered by the Sep 2023 switch (Nifty 50: 11th raw → 48th spliced). Read them on P/E, which has its own smaller flattering from the Apr 2021 consolidated switch. Under 10 years of history, so not rated: LargeMidcap 250, Midcap Select, Microcap 250, Total Market, Nifty 50 Equal Weight.

**The size picture is clear:** large caps (especially the Next 50) are cheap to fair, midcaps lean rich, and small caps are in the trim zone. That matches the board's size model (underweight mid and small) and the council's "lean out of small caps".

### Sector indices with 10 years of history

| Index | P/E | P/E pct | P/B | P/B pct (raw) | P/B spliced | Yield pct | 5-yr EPS / price | Back-test | Reading |
|---|---|---|---|---|---|---|---|---|---|
| Nifty Financial Services | 17.0 | 17 | 2.67 | 7 | **8** | 73 | 17.5% / 9.7% | weak | **Value zone**, but the signal was weak here |
| Nifty Bank | 14.3 | 11 | 1.94 | 11 | **12** | 86 | 22.8% / 11.7% | works | **Value zone** |
| Nifty Private Bank | 18.3 | 35 | 2.29 | 21 | — | 55 | 19.1% / 11.0% | too short | Value zone on book |
| Nifty Commodities | 13.4 | 20 | 1.90 | 27 | — | 30 | 3.3% / 10.3% | untested | Value zone on book, but cyclical: earnings barely grew while price rose |
| Nifty Media | 38.0 | 29 | 1.78 | 20 | — | 70 | 44.1% / 3.3% | trap | **Avoid:** cheap Media lost 13.5 pp/yr |
| Nifty IT | 20.9 | **32** | 5.97 | 44 | 45 | **96** | 10.5% / −1.0% | works | **Leaning cheap / entry zone** on P/E and yield |
| Nifty India Consumption | 40.2 | 30 | 7.46 | 54 | — | 72 | 16.1% / 11.8% | untested | Leaning cheap |
| Nifty MNC | 34.9 | 43 | 7.19 | 42 | — | 28 | 19.4% / 10.0% | untested | Leaning cheap |
| Nifty Energy | 13.2 | 34 | 2.01 | 49 | — | 49 | 5.7% / 9.4% | untested | Fair (cyclical: book) |
| Nifty PSE | 9.9 | 41 | 1.68 | 52 | — | 33 | 8.3% / 19.4% | untested | Fair |
| Nifty CPSE | 11.0 | 53 | 1.80 | 53 | — | 24 | 11.0% / 22.2% | untested | Fair; price has run ahead of earnings |
| Nifty Infrastructure | 21.7 | 36 | 2.78 | 53 | — | 34 | 9.0% / 13.0% | untested | Fair |
| Nifty Services Sector | 22.6 | 49 | 3.96 | 61 | — | 98 | 10.8% / 6.6% | untested | Fair |
| Nifty Auto | 31.3 | 51 | 4.48 | 34 | **60** | 44 | 38.4% / 21.0% | works (exit) | Fair, near the trim zone |
| Nifty PSU Bank | 8.4 | 46 | 1.36 | 90 | **76** | 73 | 35.6% / 28.6% | works (cheap end) | **Trim zone** on book |
| Nifty Metal | 13.8 | 37 | 2.48 | 74 | **78** | 6 | 0.4% / 15.5% | works (entry) | **Trim zone**: price up 15.5%/yr on flat earnings |
| Nifty Pharma | 48.6 | 92 | 5.69 | 95 | **92** | 14 | 7.8% / 17.6% | works (exit) | **Trim zone** |
| Nifty FMCG | 34.5 | 8 | 8.16 | 3 | 3 | 94 | 8.7% / 5.2% | not predictive | Cheapest on record; defensive hold, no re-rating bet |
| Nifty Realty | 39.8 | 24 | 4.13 | 76 | 79 | 66 | 24.7% / 12.8% | inverted | Valuation not useful here |

### Newer sector and thematic indices (under 10 years of valuation history)

Too little history for a percentile that means anything; indexpe.in's own label is shown for reference only. Oil & Gas (P/E 9.8, P/B 1.39, data from 2020) is the cheapest on book against its own 6 years, and the Healthcare index (P/E 49.7) is as stretched as Pharma. The rest (Capital Goods, Capital Markets, Cement, Chemicals, Consumer Durables, Consumer Services, Core Housing, Defence, Digital, EV, Fin Services ex-Bank, Hospitals, Housing, Housing Finance, Insurance, Internet, Manufacturing, Mobility, NBFC, Non-Cyclical Consumer, Power, Railways PSU, Retail, Rural, Telecom, Tourism, Transportation & Logistics) are best judged through their constituents in the stocks model. Defence (P/E 59.7 against a 48 median since 2022) and Capital Markets lean rich; Power, NBFC, Housing Finance and Telecom sit below their short medians.

### What the full sweep adds

- **Value zone today:** Nifty Next 50, Bank, Financial Services, Private Bank, and IT (on P/E and yield). FMCG is cheapest of all but valuation hasn't paid there.
- **Trim zone today:** Pharma (and Healthcare), Metal, PSU Bank, Smallcap 100 and Smallcap 50; Auto is close.
- **Avoid on valuation alone:** Media and Realty (cheap was a trap), Commodities (cheap book on flat earnings).

## What this means for the board

The enter/exit levels, stock readings and rules from this note are on the board's **Playbook** page, checked daily against index closes. They live in [`sector-playbook.json`](sector-playbook.json): when the levels are recomputed each month, update that file too.


Triaged in the [board backlog](board-backlog.md) as #68:
- **Board candidate:** choose each sector's valuation yardstick by back-test, not by family: FMCG and Realty valuation was not predictive; Pharma and Auto at the 80th percentile were strong exit signals; Bank on P/B, not P/E. Needs the sectors model's C1 weights reviewed and shown before anything changes.
- **Knowledge only:** the staging and price-confirmation rules (IT needs confirmation; banks and cyclicals don't), which match the board's existing staging advice.

## Sources

- Our test: `scripts/research/contra_entry_exit_test.py` on `models/nse-history/nse_sector_data.csv` (NSE month-end P/E, P/B, dividend yield, TRI, 2005–Nov 2026).
- Index closes: Yahoo Finance (23 Nov and 11 Dec 2026; monthly price history for PSU Bank, Fin Services, Private Bank and Media). Stock readings: `data/signals.json`.
- All-index percentiles: [indexpe.in](https://indexpe.in) index pages, 11 Dec 2026 (65 indices).
- Notes linked in section 1.
