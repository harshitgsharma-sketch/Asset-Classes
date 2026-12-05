# Bravos Research: macro signals for stocks, gold, bonds and Bitcoin (channel study)

- **Source:** [Bravos Research (YouTube)](https://www.youtube.com/@bravosresearch), formerly *Game of Trades*. About 750 public videos, 2019–2026, English; none members-only.
- **Added:** 2026-12-05
- **Tags:** credit spreads, liquidity, yield curve, PMI, breadth, Dow-to-gold ratio, Bitcoin on-chain, channel study
- **Relevant models here:** Nifty 50 (i12 DXY, i18 US HY spread, i28 PMI, #9 breadth), gold (M2, yield curve), fixed income (Timing bucket), BTC (MVRV, roadmap: STH cost basis), asset-class model (equity vs gold).

> Built from English auto-captions of 11 videos chosen as the channel's method videos (oldest 2019, newest Dec 2026), out of a title scan of all 750. Figures are the presenters', not checked, except the Nifty-to-gold test below. Educational only, not investment advice. The channel sells a paid trading service and strategy calls, and most videos pitch it; titles since 2022 lean heavily towards crash and "reset" stories.

## How the channel works

Every video makes one macro chart the hero and reads the market through it. The same handful of indicators come back again and again:

| Indicator | The claim | Videos |
|---|---|---|
| **Credit markets lead stocks** | Lenders have capped upside, so they react to risk first. The order is always credit → stocks → jobs. Widening high-yield spreads and rising CDS (Oracle's at a 2009 high in 2026) warn before equities fall. | *The Bubble's Final Phase Has Begun* (2026), *Credit Markets are Flashing the Same Warning…* (2023) |
| **Big bottoms need real stress** | Every major S&P 500 low (2002, 2008, 2020) came with the US HY spread near or above 10% and unemployment rising fast. A 4–5% spread is not a bottom. | *No SP500 Bottom Has Occurred Without THIS Signal* (2022) |
| **Global liquidity drives gold** | Gold has the highest correlation to global money supply (about 0.6, vs 0.45 for the S&P 500, 0.15 for Treasuries), with a beta of about 1.6. Gold falling while liquidity rises happened only in 2013, at the end of gold's bull market. | *China Just Triggered A 3 Month Countdown For Gold* (Dec 2026) |
| **Corporate yield curve → profits, 18 months later** | A falling corporate curve (tighter conditions) has preceded lower profits by 12–18 months (late 1990s, mid-2000s, 2022). Shifted forward, it implied profits hold up to about mid-2027. | *This Time Is NOT Different* (2026) |
| **PMI and Treasuries** | Long Treasuries rally when the business cycle (PMI) rolls over and lag while it expands; central-bank easing leads PMI. | *An Opportunity Like This Won't Come Again* (Dec 2026) |
| **Dow-to-gold ratio** | Long secular channel; tops in 1929, 1966, 1999 were followed by 10–15 years of stocks lagging gold. | *Without Exception, THIS Triggers Major FAILURES on the Stock Market to Gold Ratio* (2022) |
| **Breadth** | Below 35% of stocks above their 50-day average marks corrections and bottoms. An index at new highs with breadth that weak happened only in 1999–2000 (it lasted 4–5 months). | *Extreme Stock Market Concentration…* (2023) |
| **Small caps turning** | Small caps switching from heavy underperformance to outperformance came at the end of recessions (1991, 2009, 2020) and in May 1999; each time stocks were higher months later. | *This Flawless Signal Triggered in Nov 2008 and June 1999* (2024) |
| **Crash checklist** | Bank lending standards tightening, a dollar breakout with gold falling, and no single signal on its own. | *How to Predict a Stock Market Crash* (2021) |
| **Bitcoin: smart vs dumb money** | The ratio of long-term to short-term holder supply is high before big rallies and low at tops (2017, 2021). Bitcoin also tracks bond yields. | *THIS Is the Ultimate Trigger of Bitcoin Bear Markets* (2021) |
| **Precious metals and "resets"** | Gold and silver roughly tripling (silver $22 → $74 in 2024–25) came a few years before past monetary resets. | *When Silver Triples, the System Resets* (2025) |

## What we checked: Nifty-to-gold ratio (an INR version of Dow-to-gold)

Nifty 50 total return index ÷ gold in INR, month-end, Jan 2005 to Dec 2026 (264 months; NSE TRI, Yahoo gold and USD/INR daily closes). Each month is placed in its **own past-only** percentile (at least 5 years of history), then we look at how the Nifty did against gold afterwards.

| Ratio percentile | Next 12 months | Next 3 years | Next 5 years |
|---|---|---|---|
| Bottom third (Nifty cheap vs gold) | +15% (Nifty ahead 62% of the time) | +39% (76%) | +47% (96%) |
| Middle third | +16% (60%) | +25% (88%) | +26% (79%) |
| Top third (Nifty rich vs gold) | −6% (38%) | −5% (43%) | −1% (45%) |

Figures are median log-return gaps, Nifty TRI minus gold INR. **Today (Dec 2026):** the ratio is at the 23rd percentile of its past: the Nifty is cheap against gold, though less so than in March 2026 (5th). Peak Oct 2007, trough Nov 2011.

The signal is in the **rich** side: when the Nifty was expensive against gold it lagged gold over every horizon; when it was cheap or middling it led, more so over 3–5 years than over one. A first quick test on gappy monthly data overstated the 12-month edge (+33%); these are the corrected figures.

**Caveat:** about two full cycles and overlapping windows. Strong direction, weak sample.

**Built (display only), 2026-12-05:** `scripts/fetch_nifty_gold.py` recomputes this daily (`data/nifty_gold.json`), and the Nifty 50 and gold panels show it under "Nifty vs gold". It does not change any score.

## What it means for the board

Most of the channel's indicators are already on the board (US HY spread, DXY, M2, US yield curve, PMI, MVRV, the breadth part of the euphoria vetoes). Four ideas are new or only partly covered; they are logged in the [board backlog](board-backlog.md) as #28–#31. The rest stays here as background: they are US-specific (bank lending standards, corporate curve, hyperscaler CDS), or narrative (monetary "resets").
