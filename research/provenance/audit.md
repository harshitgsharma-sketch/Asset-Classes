# Provenance audit (2026-12-29)

Written by `scripts/audit_provenance.py` on every refresh. Sources: `models/provenance/sources.csv`; one rule per input column: `models/provenance/ledger.csv`. A FAIL stops publishing.

**0 fail(s), 5 warning(s).** 10683 latest-month input values in 15 files; 51 of 55 second-source comparisons agree.

## Latest month by file

| File | Month | Rows | Values | Unsourced | Retrieved | Rows carried |
|---|---|---|---|---|---|---|
| amfi-thematic-monthly.csv | 2026-10 | 1 | 9 | 0 | — | 0 |
| asset-classes-inputs-monthly.csv | 2026-12 | 1 | 43 | 0 | 2026-12-26 | 1 |
| btc-inputs-monthly.csv | 2026-12 | 1 | 14 | 0 | 2026-12-26 | 0 |
| carry-inputs-monthly.csv | 2026-12 | 1 | 14 | 0 | 2026-12-26 | 1 |
| commodities-inputs-monthly.csv | 2026-12 | 1 | 19 | 0 | 2026-12-26 | 1 |
| commodity-prices-monthly.csv | 2026-12 | 1 | 3 | 0 | — | 0 |
| crypto-prices-monthly.csv | 2026-12 | 1 | 5 | 0 | — | 0 |
| fixed-income-inputs-monthly.csv | 2026-12 | 1 | 26 | 0 | 2026-12-26 | 1 |
| global-indices-inputs-monthly.csv | 2026-12 | 25 | 321 | 0 | 2026-12-26 | 24 |
| gold-inputs-monthly.csv | 2026-12 | 1 | 30 | 0 | 2026-12-26 | 1 |
| nifty-factors-inputs-monthly.csv | 2026-12 | 11 | 110 | 0 | 2026-12-24 | 11 |
| nifty-inputs-monthly.csv | 2026-12 | 1 | 29 | 0 | 2026-12-26 | 1 |
| nifty-sectors-inputs-monthly.csv | 2026-12 | 21 | 238 | 0 | 2026-12-24 | 12 |
| nifty500-stocks-inputs-monthly.csv | 2026-12 | 504 | 9737 | 0 | 2026-12-03 | 502 |
| real-assets-inputs-monthly.csv | 2026-12 | 13 | 85 | 0 | 2026-11-20 | 12 |

## Ledger rules by source kind

secondary: 152, official: 105, derived: 39, estimate: 15, industry: 12, academic: 1, exchange: 1

99 of 325 rules name a second source; 18 are cross-checked automatically.

## Second-source comparisons

| File | Month | Key | Input | Check | Value | Official | Official at | Retrieved | Agree |
|---|---|---|---|---|---|---|---|---|---|
| asset-classes-inputs-monthly.csv | 2026-11 |  | mid150_pe | nse_board_pe | 27.76 | 28.21 | 2026-11-20 | 2026-11-21 | yes |
| asset-classes-inputs-monthly.csv | 2026-11 |  | small250_pe | nse_board_pe | 31.91 | 32.14 | 2026-11-20 | 2026-11-21 | yes |
| asset-classes-inputs-monthly.csv | 2026-12 |  | mid150_pe | nse_board_pe | 27.68 | 27.68 | 2026-12-24 | 2026-12-26 | yes |
| asset-classes-inputs-monthly.csv | 2026-12 |  | small250_pe | nse_board_pe | 32.27 | 32.27 | 2026-12-24 | 2026-12-26 | yes |
| carry-inputs-monthly.csv | 2026-11 |  | nifty_div_yield | nse_dy | 1.2 | 1.32 | 2026-11-20 | 2026-11-21 | **no** |
| carry-inputs-monthly.csv | 2026-12 |  | nifty_div_yield | nse_dy | 1.33 | 1.35 | 2026-12-24 | 2026-12-26 | yes |
| nifty-inputs-monthly.csv | 2026-11 |  | eps_ttm | nse_pe | 20.605 | 20.49 | 2026-11-13 | 2026-11-19 | yes |
| nifty-inputs-monthly.csv | 2026-11 |  | i23 | nse_pb | 2.95 | 3.08 | 2026-11-13 | 2026-11-19 | **no** |
| nifty-inputs-monthly.csv | 2026-11 |  | i34 | nse_dy | 1.35 | 1.4 | 2026-11-13 | 2026-11-19 | yes |
| nifty-inputs-monthly.csv | 2026-11 |  | mf_net_kcr | amfi_equity | 27.0 | 32.994 | 2026-10 | 2026-11-19 | **no** |
| nifty-inputs-monthly.csv | 2026-12 |  | eps_ttm | nse_pe | 20.587 | 20.59 | 2026-12-24 | 2026-12-26 | yes |
| nifty-inputs-monthly.csv | 2026-12 |  | i23 | nse_pb | 3.16 | 3.1 | 2026-12-24 | 2026-12-26 | yes |
| nifty-inputs-monthly.csv | 2026-12 |  | i34 | nse_dy | 1.33 | 1.35 | 2026-12-24 | 2026-12-26 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | AUTO | pe | nse_board_pe | 31.22 | 30.99 | 2026-11-13 | 2026-11-19 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | BANK | pe | nse_board_pe | 13.94 | 13.49 | 2026-11-13 | 2026-11-19 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | CONSUMPTION | pe | nse_board_pe | 38.8 | 38.71 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | CPSE | pe | nse_board_pe | 10.9 | 11.06 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | DEFENCE | pe | nse_board_pe | 53.78 | 56.0 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | ENERGY | pe | nse_board_pe | 13.24 | 13.45 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | FINSERV | pe | nse_board_pe | 16.65 | 16.39 | 2026-11-13 | 2026-11-19 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | FMCG | pe | nse_board_pe | 33.37 | 32.85 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | INFRA | pe | nse_board_pe | 22.24 | 21.87 | 2026-11-13 | 2026-11-19 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | IT | pe | nse_board_pe | 18.79 | 19.41 | 2026-11-13 | 2026-11-19 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | METAL | pe | nse_board_pe | 14.46 | 14.96 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | MIDCAP150 | pe | nse_board_pe | 27.76 | 28.17 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | MIDSELECT | pe | nse_board_pe | 28.34 | 28.64 | 2026-11-13 | 2026-11-19 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | NEXT50 | pe | nse_board_pe | 17.39 | 17.67 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | NIFTY50 | pe | nse_board_pe | 20.78 | 20.49 | 2026-11-13 | 2026-11-19 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | NIFTY500 | pe | nse_board_pe | 22.32 | 22.19 | 2026-11-13 | 2026-11-19 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | PHARMA | pe | nse_board_pe | 45.36 | 45.79 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | PSUBANK | pe | nse_board_pe | 8.36 | 7.93 | 2026-11-13 | 2026-11-19 | **no** |
| nifty-sectors-inputs-monthly.csv | 2026-11 | PVTBANK | pe | nse_board_pe | 17.38 | 17.18 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | REALTY | pe | nse_board_pe | 38.59 | 38.7 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-11 | SMALLCAP250 | pe | nse_board_pe | 31.91 | 32.55 | 2026-11-13 | 2026-11-18 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | AUTO | pe | nse_board_pe | 30.48 | 30.48 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | BANK | pe | nse_board_pe | 13.92 | 13.92 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | CONSUMPTION | pe | nse_board_pe | 39.23 | 39.23 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | CPSE | pe | nse_board_pe | 10.93 | 10.93 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | DEFENCE | pe | nse_board_pe | 59.69 | 59.69 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | ENERGY | pe | nse_board_pe | 12.92 | 12.92 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | FINSERV | pe | nse_board_pe | 16.64 | 16.64 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | FMCG | pe | nse_board_pe | 33.41 | 33.41 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | INFRA | pe | nse_board_pe | 21.07 | 21.07 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | IT | pe | nse_board_pe | 19.28 | 19.28 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | METAL | pe | nse_board_pe | 13.5 | 13.5 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | MIDCAP150 | pe | nse_board_pe | 27.68 | 27.68 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | MIDSELECT | pe | nse_board_pe | 28.39 | 28.39 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | NEXT50 | pe | nse_board_pe | 17.35 | 17.35 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | NIFTY50 | pe | nse_board_pe | 20.59 | 20.59 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | NIFTY500 | pe | nse_board_pe | 22.1 | 22.1 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | PHARMA | pe | nse_board_pe | 50.63 | 50.63 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | PSUBANK | pe | nse_board_pe | 7.91 | 7.91 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | PVTBANK | pe | nse_board_pe | 17.92 | 17.92 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | REALTY | pe | nse_board_pe | 38.47 | 38.47 | 2026-12-24 | 2026-12-24 | yes |
| nifty-sectors-inputs-monthly.csv | 2026-12 | SMALLCAP250 | pe | nse_board_pe | 32.27 | 32.27 | 2026-12-24 | 2026-12-24 | yes |

## Warnings

- carry-inputs-monthly.csv 2026-11  `nifty_div_yield`: 1.2 vs nse_dy 1.32 (2026-11-20), beyond tolerance 0.1
- nifty-inputs-monthly.csv 2026-11  `mf_net_kcr`: 27 vs amfi_equity 33 (2026-10), beyond tolerance 0.15
- nifty-inputs-monthly.csv 2026-11  `i23`: 2.95 vs nse_pb 3.08 (2026-11-13), beyond tolerance 0.03
- nifty-sectors-inputs-monthly.csv 2026-11 PSUBANK `pe`: 8.36 vs nse_board_pe 7.93 (2026-11-13), beyond tolerance 0.04
- real-assets-inputs-monthly.csv 2026-12: 2 of 13 row(s) have no retrieval date in their source text

## Sources

| Id | Name | Publisher | Kind | URL | Automated |
|---|---|---|---|---|---|
| nse_indices | NSE Indices historical data (price, TRI, P/E, P/B, dividend yield) | NSE Indices Ltd | official | https://www.niftyindices.com/reports/historical-data | yes |
| nse_archive | NSE daily index close file (ind_close_all) | NSE | official | https://nsearchives.nseindia.com/content/indices/ | yes |
| nse_factsheet | NSE index factsheets (returns) | NSE Indices Ltd | official | https://www.niftyindices.com/reports/index-factsheet | no |
| nse_vix | India VIX | NSE | official | https://www.nseindia.com/reports-indices-historical-vix | no |
| nse_options | Nifty option chain (ATM implied volatility) | NSE | official | https://www.nseindia.com/option-chain | no |
| nse_mtf | Margin trading facility book | NSE | official | https://www.nseindia.com/all-reports | no |
| nse_filings | Exchange board outcomes and investor presentations (REIT/InvIT DPU and NAV) | NSE/BSE filings | official | https://www.nseindia.com/companies-listing/corporate-filings-announcements | no |
| indexpe | indexpe.in (relays NSE index P/E and P/B) | indexpe.in | secondary | https://indexpe.in | no |
| yahoo | Yahoo Finance closes | Yahoo | secondary | https://finance.yahoo.com | yes |
| yfinance | Yahoo Finance fundamentals via yfinance | Yahoo | secondary | https://finance.yahoo.com | yes |
| screener | Screener.in quotes and financials | Screener.in | secondary | https://www.screener.in | no |
| rbi | RBI current rates (repo, SDF, MSF, T-bill cut-off, CRR, reference rate) | Reserve Bank of India | official | https://www.rbi.org.in/ | yes |
| rbi_bulletin | RBI Bulletin / DBIE (REER, credit and deposit growth, liquidity, housing price index) | Reserve Bank of India | official | https://www.rbi.org.in/Scripts/BS_ViewBulletin.aspx | no |
| rbi_mpc | RBI monetary policy statements and surveys | Reserve Bank of India | official | https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx | no |
| gsec_market | 10-yr G-sec yield (market quote) | CCIL / Trading Economics / 5paisa | secondary | https://www.ccilindia.com/web/ccil/tenor-wise-yields | no |
| debt_tracker | Corporate bond and G-sec curve tracker | AMC daily fixed-income trackers | secondary | https://mutualfund.adityabirlacapital.com | no |
| bank_fd | Bank deposit rates (SBI and small finance banks) | Issuing banks | official | https://sbi.co.in/web/interest-rates/deposit-rates/retail-domestic-term-deposits | no |
| small_savings | Small savings and floating-rate bond rates | Ministry of Finance / RBI | official | https://dea.gov.in/ | no |
| mospi | CPI and GDP releases | MoSPI | official | https://www.mospi.gov.in/ | no |
| cga | Union fiscal deficit (monthly accounts) | Controller General of Accounts | official | https://cga.nic.in/ | no |
| budget | Union budget capex and defence allocations | Ministry of Finance | official | https://www.indiabudget.gov.in/ | no |
| amfi | AMFI monthly report (equity net inflow by category) | AMFI | official | https://portal.amfiindia.com/spages/amnov2026repo.xls | yes |
| nsdl_fpi | NSDL FPI monthly net investment (equity and debt) | NSDL | official | https://www.fpi.nsdl.co.in/web/Reports/Yearwise.aspx?RptType=6 | yes |
| nsdl_fpi_share | FPI ownership share of listed market cap | NSDL / NSE market pulse | official | https://www.nseindia.com/research/market-pulse | no |
| hsbc_pmi | HSBC India PMI (S&P Global) | S&P Global | industry | https://www.pmi.spglobal.com/Public/Release/PressReleases | no |
| jpm_pmi | J.P. Morgan Global Manufacturing PMI (S&P Global) | S&P Global | industry | https://www.pmi.spglobal.com/Public/Release/PressReleases | no |
| global_pmi | National manufacturing PMIs | S&P Global / ISM / NBS | industry | https://www.pmi.spglobal.com/Public/Release/PressReleases | no |
| fred | FRED (US yields, TIPS, CPI-U, M2, HY OAS, DXY proxies) | Federal Reserve Bank of St. Louis | official | https://fred.stlouisfed.org/ | no |
| fed | Federal Reserve policy statements | Federal Reserve | official | https://www.federalreserve.gov/monetarypolicy.htm | no |
| fed_futures | Fed path implied by futures and prediction markets | CME FedWatch / Kalshi | secondary | https://www.cmegroup.com/markets/interest-rates/cme-fedwatch-tool.html | no |
| nyfed_acm | ACM 10-yr term premium | Federal Reserve Bank of New York | official | https://www.newyorkfed.org/research/data_indicators/term-premia-tabs | no |
| cftc | Commitments of Traders | CFTC | official | https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm | no |
| wgc | World Gold Council (central-bank buying, ETF flows, reserves) | World Gold Council | industry | https://www.gold.org/goldhub/data | no |
| gold_mining | Gold industry all-in sustaining cost | World Gold Council / Metals Focus | industry | https://www.gold.org/goldhub/research | no |
| sge_premium | China physical gold premium (SGE vs London) | SGE via MeltValue | secondary | https://www.sge.com.cn/ | no |
| gpr | Geopolitical Risk Index | Caldara and Iacoviello | academic | https://www.matteoiacoviello.com/gpr.htm | no |
| cboe | CBOE volatility indices (GVZ) | Cboe | exchange | https://www.cboe.com/us/indices/dashboard/gvz/ | no |
| silver_inst | Silver market balance | Silver Institute / Metals Focus | industry | https://www.silverinstitute.org/ | no |
| icsg | Refined copper balance | International Copper Study Group | industry | https://icsg.org/ | no |
| eia | Short-Term Energy Outlook (oil inventory change) | US EIA | official | https://www.eia.gov/outlooks/steo/ | no |
| world_bank | World Bank commodity prices (Pink Sheet) | World Bank | official | https://www.worldbank.org/en/research/commodity-markets | yes |
| glassnode | Bitcoin realized price / MVRV | Glassnode via CryptoBriefing / BGeometrics | secondary | https://studio.glassnode.com/ | no |
| crypto_derivs | Perpetual funding rates | Exchanges (Binance) via aggregators | secondary | https://www.coinglass.com/FundingRate | no |
| etf_flows | US spot Bitcoin ETF flows | Farside / The Block | secondary | https://farside.co.uk/btc/ | no |
| fear_greed | Crypto Fear & Greed Index | alternative.me | secondary | https://alternative.me/crypto/fear-and-greed-index/ | no |
| defillama | Stablecoin supply | DefiLlama | secondary | https://defillama.com/stablecoins | no |
| factset | S&P 500 forward P/E | FactSet Earnings Insight | secondary | https://www.factset.com/earningsinsight | no |
| worldperatio | Index P/E and z-scores | worldperatio.com | secondary | https://worldperatio.com/ | no |
| global_macro | National policy rates, CPI, PMIs and FX for the global indices | Central banks and statistics offices via Trading Economics | secondary | https://tradingeconomics.com/ | no |
| mf_factsheets | Liquid and arbitrage fund yields, TER and returns | AMC factsheets / AMFI NAVs | secondary | https://www.amfiindia.com/net-asset-value | no |
| sector_data | Sector activity data (auto volumes, IT revenue, FMCG volume, pharma market, housing sales, monsoon) | SIAM / company results / IQVIA / PropEquity / IMD | secondary | https://www.siamindia.com/statistics.aspx | no |
| housing | Housing prices, rents and loan rates | RBI HPI / NHB RESIDEX / bank rate cards | official | https://residex.nhbonline.org.in/ | no |
| cpse_data | Promoter holding and corporate profit aggregates | NSE / CMIE summaries | secondary | https://www.nseindia.com/ | no |
| consensus | Street consensus estimates (forward P/E, EPS revisions) | Broker consensus via news | secondary | https://www.bloomberg.com/ | no |
| model_log | Another board model's score log in this repo | This repo | derived | models/ | yes |
| derived | Computed from other inputs in this file | This repo | derived | models/ | yes |
| estimate | Owner's judgment estimate | Board owner | estimate |  | no |
