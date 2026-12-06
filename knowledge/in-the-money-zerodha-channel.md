# In The Money by Zerodha: backtests on Indian markets (channel study)

- **Source:** [In The Money by Zerodha (YouTube)](https://www.youtube.com/@InTheMoneybyZerodha), Zerodha's trading-education channel, hosted mainly by Sandeep Rao. 208 long-form videos (Sep 2025 – Dec 2026), plus about 190 shorts; English. No members-only videos.
- **Added:** 2026-12-06
- **Tags:** backtests, FII/DII flows, dual momentum, trend following, 52-week high, index rebalancing, IPOs, seasonality, channel study
- **Relevant models here:** Nifty 50 (#10 FII flow, #32 primary issuance), gold and commodities (trend behaviour), stocks model (roadmap: 52-week-high momentum), asset-class model (Nifty + gold), backlog #39 and #47.

> Built from the transcripts of 16 videos chosen from a title scan of all 208. The catalogue is roughly: weekly market metrics (about 50), options and intraday trading backtests (about 50), trader podcasts (Antonacci, Carver, Clenow, Radge, Schwager, Basso and others), and research and indicator explainers. Figures are the channel's own backtests, not checked here. Educational only, not investment advice. Unlike most finance channels, it sells nothing directly (it is part of Zerodha) and states its caveats.

## What makes the channel different

Each claim is a backtest on Indian data, with the method stated: the universe (often the *historical* Nifty 750 to avoid survivorship bias), the period, cool-down rules, and both median and mean. It regularly ends with "there's no edge here". That makes it the most useful of the channels studied so far for checking ideas, rather than for generating them.

## Key learnings

### Flows, momentum and trend

| Finding | Detail | Video |
|---|---|---|
| **Daily FII and DII flows give no trading edge** | 15 years and about 3,000 trading days of cash-market FPI and DII net flows. Returns in the week after big-flow weeks show "no actionable pattern". There is a structural shift, though: DIIs have been net buyers on more days than FPIs every year since 2015, and DII ownership (17.62%) passed FII ownership (17.22%) for the first time. FII selling of about ₹1 lakh crore was absorbed by SIP and insurance money. | *Can You Trade Using FPI/FII & DII Data? The Truth* (2025) |
| **Dual momentum: a timing tool, not alpha** | Antonacci's rule: once a month, pick the stronger equity asset by 12-month return, but hold it only if it beat T-bills; otherwise hold bonds. Over his 40-year US test this cut the worst drawdown by about two-thirds. The channel's Nifty + gold version against Nifty 200 Momentum 30: the momentum index led on returns, and gold did most of the work in the dual-momentum portfolio. The test window had no equity crash like 2008 or 2020, which is exactly what the rule is built for. | *Dual Momentum: When to Buy and When to Stay Out* (2026) |
| **Nifty + gold trend following** | Long-only trend systems (Supertrend on hourly charts) on Nifty and gold had a correlation of about 0.04, so they were almost independent. Diversification comes from uncorrelated assets, not from more stocks (Markowitz). | *Trend Following in India — Part 3: Nifty + Gold* (2025) |
| **Momentum is a set of decisions** | Universe, liquidity filter, look-back, ranking, rebalance frequency and tax all change the result. Selling within a year triggers 20% short-term gains tax, so high turnover can eat the edge. | *Why Do Winners Keep Winning? Momentum Part 1* (2026) |
| **New 52-week closing highs** | Nifty 750 (historical constituents), Jan 2016 – Sep 2026, weekly closes, a 52-week cool-down per stock. Median return after a new high: 1 month +1.1%, 3 months +3.7%, 1 year +16.6%, 5 years +78.4%. Share positive: 54.8% at 1 month, 65.5% at 1 year, 77.7% at 5 years. Means are much higher than medians, so a few big winners drive the averages. | *What Happens After a Stock Hits a 52-Week High?* (2026) |
| **Commodity trends are one-sided** | 11 years of MCX futures: gold trends mostly on the long side (shorts lost money), silver and copper on both sides, crude has a long bias, natural gas only on the short side. "Is it trending?" means little without saying which direction. | *Do Commodity Futures Trend or Mean Revert? (11-Year Study)* (2026) |

### Events and calendar effects

| Finding | Detail | Video |
|---|---|---|
| **Nifty 50 inclusions and exclusions** | Inclusions: the 2-week window won 78.8% of the time, mean +2.2%, median +3.1%. Exclusions: the 2-week window won 81.8% but averaged about zero, because the losers lose up to −56%. 12 months after an exclusion: mean +15%, median −3%, range −72% to +272%. 14 of 33 included stocks also appear among exclusions (42%), a revolving door. | *What Happens After a Stock Exits the NIFTY 50?*; *The NIFTY 50 Inclusion Trade* (2026) |
| **IPOs since 2020** | About 400 mainboard IPOs: 14 in 2020, 64 in 2021, 90 in 2024, a record 104 in 2025. 286 listed above the issue price (about 7 in 10). Some later fell 70–99%, a few rose over 3,000%. The winner's curse (Rock, 1986): full allotment usually means the issue wasn't in demand. Suggestion: wait a quarter or two after listing. | *What If You Applied for Every IPO Since 2020?* (2026) |
| **Seasonality by sub-sector** | 80 equal-weight sub-sector indices, 2021–26, kept only where a month won at least 80% of the time. The stronger months clustered in Jun, Jul, Sep and Dec. Only 5 years of data. | *Indian Stocks Have a Seasonal Pattern* (2026) |
| **Overnight drift** | Most of the Nifty's and HDFC Bank's returns came from the overnight gap. Since about 2010 the intraday session has drifted slightly negative, especially after pre-open auctions moved price discovery to the open. | *The Overnight Drift* (2025) |

### Concepts

- **What counts as a bear market:** the 20% rule isn't in Dow Theory. Hamilton's 1929 call was a confirmation of lower lows across two averages, not a percentage. All definitions describe the past and need months of data after a turn; none of them predicts.
- **Market regimes have three pillars:** macro (rates, growth), flows and liquidity (including EM-wide flows), and currency (the Nifty in dollar terms). A regime has to *persist*; a one-day VIX spike is not a regime change.
- **Indicators:** Fibonacci levels have no evidence behind them ("the desire to believe it works is the real problem"). Bollinger Bands and RSI are often misused.
- **Index construction:** indices are weighted by free-float market cap, so Reliance moving 1% matters more than a small cap moving 10%. The Nifty 100 is weighted on its own, not 50:50 Nifty 50 and Next 50.

## What it means for the board

- **#39 (does DII buying weaken the FII-flow signal?):** the channel's 15-year test found no edge in daily FII or DII flows at a one-week horizon. The board uses 3-month FII flow (#10, W 9.0) on a longer horizon, so the question is still open, but the evidence now leans towards down-weighting #10. Logged as #58.
- **Trend rules and dual momentum** reduce drawdowns, not returns. That matches our own test (#47), so the board's contrarian reading stays.
- **52-week-high momentum** is already on the stocks-model roadmap (v1.2: "a 200-DMA / 52-week-high momentum measure"). This is Indian evidence for it, logged as #59.

The rest stays here. Logged in the [board backlog](board-backlog.md) as #58–#62.
