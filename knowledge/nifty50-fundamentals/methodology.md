# Nifty 50 fundamentals study: method

> A research study, not investment advice. Every figure names its source and date. Where two sources disagree, both are shown.

## Why this study exists

The [Nifty 500 stock screener](../../models/nifty500-stocks-model-design.md) gives each stock one number from 11 indicators. It does not say *why* a stock is cheap or rich, whether the business is improving, or what growth today's price assumes. This study adds that, for the 15 largest Nifty 50 stocks by free-float weight (together roughly 60% of the index).

## The funnel

| Stage | What | Output |
|---|---|---|
| 0. Universe | Nifty 50 list (NSE), ranked by approximate free-float market cap | [top-15 selection](summary.md#universe) |
| 1. Wide numbers pass | 12 years of P&L, balance sheet, cash flow and ratios for all 50 stocks, about 30 indicators each | [`data/indicators-2026-12-30.csv`](data/indicators-2026-12-30.csv) |
| 2. Peer tables | The same indicators side by side within each sector, plus sector-specific KPIs | [peer tables](peer-tables.md) |
| 3. Deep-dives | One page per stock, same template | `stocks/<TICKER>.md` |
| 4. Synthesis | Quality vs price grid, what each price assumes, what to watch | [summary](summary.md) |

## Breadth: sources, cross-checked

No figure rests on one source when a second is available.

| Layer | Primary | Cross-check |
|---|---|---|
| Financial statements (12 yrs) | Screener.in consolidated pages (compiled from exchange filings) | Company annual reports and investor presentations; the repo's Yahoo Finance fetch (`models/nifty500-stocks-inputs-monthly.csv`) |
| Index list, industry | niftyindices.com `ind_nifty50list.csv` | NSE factsheet (top-10 weights) |
| Shareholding, pledges | Screener.in shareholding table (from NSE/BSE filings) | NSE shareholding filings, news |
| Bank KPIs (NIM, GNPA, CASA, CAR, credit cost) | Quarterly results and investor presentations | RBI Financial Stability Report (system benchmark), news coverage of results |
| Sector KPIs (IT deal wins, telecom ARPU, FMCG volume, auto volumes) | Company results and earnings calls | Industry bodies (NASSCOM, TRAI, SIAM), news |
| Consensus and analyst view | Published broker target and rating summaries in the press | More than one house where reported |
| Governance and risks | Annual reports, auditor remarks, credit ratings (CRISIL, ICRA, CARE) | Regulatory actions (SEBI, RBI), news |
| Macro anchors (10-yr G-sec, Nifty PE) | `models/nifty-inputs-monthly.csv` (repo) | RBI, NSE |
| Our own model | `models/nifty500-stocks-score-log.csv` (Dec-2026) | Compared with this study's verdict, and differences explained |

## Depth: indicator families

Each stock is read through eight families. A conclusion needs agreement across families, not a single number.

1. **Growth.** Sales, operating profit and EPS CAGR over 3, 5 and 10 years; consistency (years of decline).
2. **Profitability and returns.** Operating margin and its range; ROE; ROCE; incremental ROCE (change in operating profit over change in capital employed, 5 yrs).
3. **Cash quality.** Cumulative operating cash flow ÷ cumulative net profit (10 yrs); free cash flow (CFO + investing CF, a proxy); capex intensity.
4. **Balance sheet.** Debt ÷ equity; interest cover; working-capital days and their trend; for lenders, capital adequacy and asset quality.
5. **Capital allocation.** Dividend payout; retained earnings converted into market value; acquisitions; equity dilution (share count change).
6. **Ownership and governance.** Promoter holding and its trend; pledges; FII vs DII trend; auditor and related-party notes; regulatory history.
7. **Valuation, several ways.** PE vs own 10-yr median PE; PB (lenders); EV/EBITDA; earnings yield vs 10-yr G-sec; dividend yield; PE ÷ growth; **reverse DCF** (the 10-yr earnings growth the current price implies at a 12% cost of equity and a 15× exit multiple).
8. **Momentum and sentiment.** 1- and 3-yr price return vs Nifty 50; analyst consensus and its direction; the repo screener's score.

Sector-specific KPIs replace the general ones where those mislead: lenders are judged on NIM, GNPA/NNPA, credit cost, CASA, CAR, ROA and P/B against ROE rather than debt or EV/EBITDA; IT on constant-currency growth, deal wins and attrition; telecom on ARPU and subscriber share; FMCG on volume vs price growth; autos on volumes and market share; conglomerates on a sum of the parts.

## Horizontal and vertical

- **Vertical (one company through time):** 12 years of history, so every indicator is read against the company's own range, through at least one full credit or commodity cycle.
- **Horizontal (across companies):** every indicator is ranked inside its sector (the peer tables) and across the 15. Where a sector has no Nifty 50 peer, the nearest listed peers are named.

## Reverse DCF (used in every deep-dive)

Price = PV of next 10 years of EPS (growing at g, payout as recent average) + PV of year-10 EPS × 15. Cost of equity 12% (10-yr G-sec ~6.6–7.2% plus an equity risk premium of about 5%). The g that solves the equation is the growth the market is pricing in. It is compared with the company's own 10-yr EPS CAGR and with consensus. For lenders the same is done on book value growth at the current P/B.

## Known limits

- Screener.in figures are consolidated and restated by the source. Single quarters can differ from company presentations because of one-offs.
- Free-float weights are approximated as market cap × (100% − promoter holding). NSE's investable weight factors also exclude some strategic holders, so ranks near #15 may differ from the official index.
- Consensus figures come from press reports of broker notes and date quickly.
- There is no back-test of the study's verdicts. It is a reading of the evidence, dated 30-Dec-2026.
