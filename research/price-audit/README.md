# Price audit

Every Yahoo, World Bank and hand-rebuilt price history the engines read, checked month by month against a second, independent source. Written by `scripts/audit_prices.py`; updated 2027-01-01. Started after the altcoin month-ends turned out to be up to six days late (Yahoo had sent weekly bars).

**24 of 26 series agree** with their second source; 2 WARN, 0 FAIL, 0 could not be checked. Across input files, 11 of 11 shared columns agree.

Verdict: OK if no more than 5% of months are outside the tolerance, WARN up to 20%, FAIL beyond. The tolerance allows for the second source's own quirks (futures vs spot, USDT vs USD, time of the close).

## Against a second source

| Series | File | Primary | Second source | Months | Tolerance | Outside | Median gap | Verdict | Worst months (primary vs second) |
|---|---|---|---|---:|---:|---:|---:|---|---|
| BTC month-end | `crypto-prices-monthly.csv` | Yahoo daily | Binance BTCUSDT | 113 (2017-08 to 2026-12) | 1.5% | 2 | 0.1% | **OK** | 2017-11 10233.6 vs 9838.96 (+4.0%); 2017-12 14156.4 vs 13716.4 (+3.2%) |
| ETH month-end | `crypto-prices-monthly.csv` | Yahoo daily | Binance ETHUSDT | 110 (2017-11 to 2026-12) | 1.5% | 2 | 0.1% | **OK** | 2017-11 447.114 vs 427.43 (+4.6%); 2017-12 756.733 vs 733.98 (+3.1%) |
| XRP month-end | `crypto-prices-monthly.csv` | Yahoo daily | Binance XRPUSDT | 104 (2018-05 to 2026-12) | 1.5% | 1 | 0.1% | **OK** | 2026-12 0.756919 vs 0.7398 (+2.3%) |
| BNB month-end | `crypto-prices-monthly.csv` | Yahoo daily | Binance BNBUSDT | 110 (2017-11 to 2026-12) | 1.5% | 2 | 0.1% | **OK** | 2017-11 1.99697 vs 1.95 (+2.4%); 2020-02 19.5841 vs 19.23 (+1.8%) |
| SOL month-end | `crypto-prices-monthly.csv` | Yahoo daily | Binance SOLUSDT | 77 (2020-08 to 2026-12) | 1.5% | 0 | 0.1% | **OK** |  |
| Aluminium monthly average | `commodity-prices-monthly.csv` | World Bank | IMF PALUM | 306 (2000-01 to 2025-06) | 3.0% | 0 | 0.1% | **OK** |  |
| Zinc monthly average | `commodity-prices-monthly.csv` | World Bank | IMF PZINC | 306 (2000-01 to 2025-06) | 3.0% | 0 | 0.0% | **OK** |  |
| Ironore monthly average | `commodity-prices-monthly.csv` | World Bank | IMF PIORECR | 198 (2009-01 to 2025-06) | 3.0% | 17 | 0.4% | **WARN** | 2021-09 124.5 vs 113.719 (+9.5%); 2021-10 122.9 vs 114.476 (+7.4%); 2021-11 96.2 vs 90.1316 (+6.7%) |
| Natgas monthly average | `commodity-prices-monthly.csv` | World Bank | IMF PNGASUS | 306 (2000-01 to 2025-06) | 10.0% | 19 | 0.6% | **WARN** | 2021-02 5.07 vs 2.917 (+73.8%); 2024-11 2.1 vs 2.99238 (-29.8%); 2018-01 3.86 vs 3.15174 (+22.5%) |
| gold_usd (gold) | `gold-inputs-monthly.csv` | hand-rebuilt | Yahoo GC=F daily | 107 (2018-01 to 2026-11) | 2.0% | 1 | 0.3% | **OK** | 2026-11 3875 vs 3665.8 (+5.7%) |
| silver_usd (gold) | `gold-inputs-monthly.csv` | hand-rebuilt | Yahoo SI=F daily | 61 (2021-11 to 2026-11) | 3.0% | 3 | 0.2% | **OK** | 2026-10 55 vs 49.097 (+12.0%); 2026-11 47.1 vs 42.918 (+9.7%); 2024-05 31.3 vs 30.297 (+3.3%) |
| brent_usd (gold) | `gold-inputs-monthly.csv` | hand-rebuilt | Yahoo BZ=F daily | 61 (2021-11 to 2026-11) | 3.0% | 2 | 0.0% | **OK** | 2026-03 97.1 vs 118.35 (-18.0%); 2026-01 66.3 vs 70.69 (-6.2%) |
| usdinr (gold) | `gold-inputs-monthly.csv` | hand-rebuilt | Yahoo INR=X daily | 61 (2021-11 to 2026-11) | 1.0% | 1 | 0.1% | **OK** | 2023-12 83.2 vs 82.302 (+1.1%) |
| gold_usd (nifty) | `nifty-inputs-monthly.csv` | hand-rebuilt | Yahoo GC=F daily | 60 (2021-11 to 2026-10) | 2.0% | 0 | 0.5% | **OK** |  |
| brent_usd (nifty) | `nifty-inputs-monthly.csv` | hand-rebuilt | Yahoo BZ=F daily | 60 (2021-11 to 2026-10) | 3.0% | 2 | 0.0% | **OK** | 2026-03 97.1 vs 118.35 (-18.0%); 2026-01 66.3 vs 70.69 (-6.2%) |
| dxy (nifty) | `nifty-inputs-monthly.csv` | hand-rebuilt | Yahoo DX-Y.NYB daily | 60 (2021-11 to 2026-10) | 1.0% | 2 | 0.0% | **OK** | 2026-02 96 vs 97.61 (-1.7%); 2026-05 100.2 vs 98.91 (+1.3%) |
| usdinr (nifty) | `nifty-inputs-monthly.csv` | hand-rebuilt | Yahoo INR=X daily | 60 (2021-11 to 2026-10) | 1.0% | 1 | 0.1% | **OK** | 2023-12 83.2 vs 82.302 (+1.1%) |
| usdinr (btc) | `btc-inputs-monthly.csv` | hand-rebuilt | Yahoo INR=X daily | 60 (2021-11 to 2026-10) | 1.0% | 1 | 0.1% | **OK** | 2023-12 83.2 vs 82.302 (+1.1%) |
| btc_usd (btc) | `btc-inputs-monthly.csv` | hand-rebuilt | Yahoo BTC-USD daily | 106 (2018-01 to 2026-10) | 2.0% | 0 | 0.0% | **OK** |  |
| gold_usd (commodities) | `commodities-inputs-monthly.csv` | hand-rebuilt | Yahoo GC=F daily | 60 (2021-11 to 2026-10) | 2.0% | 0 | 0.5% | **OK** |  |
| silver_usd (commodities) | `commodities-inputs-monthly.csv` | hand-rebuilt | Yahoo SI=F daily | 60 (2021-11 to 2026-10) | 3.0% | 2 | 0.2% | **OK** | 2026-10 55 vs 49.097 (+12.0%); 2024-05 31.3 vs 30.297 (+3.3%) |
| brent_usd (commodities) | `commodities-inputs-monthly.csv` | hand-rebuilt | Yahoo BZ=F daily | 60 (2021-11 to 2026-10) | 3.0% | 2 | 0.0% | **OK** | 2026-03 97.1 vs 118.35 (-18.0%); 2026-01 66.3 vs 70.69 (-6.2%) |
| copper_usd_t (commodities) | `commodities-inputs-monthly.csv` | hand-rebuilt | Yahoo HG=F daily | 1 (2025-12 to 2025-12) | 3.0% | 0 | 1.2% | **OK** |  |
| dxy (commodities) | `commodities-inputs-monthly.csv` | hand-rebuilt | Yahoo DX-Y.NYB daily | 60 (2021-11 to 2026-10) | 1.0% | 2 | 0.0% | **OK** | 2026-02 96 vs 97.61 (-1.7%); 2026-05 100.2 vs 98.91 (+1.3%) |
| usdinr (commodities) | `commodities-inputs-monthly.csv` | hand-rebuilt | Yahoo INR=X daily | 60 (2021-11 to 2026-10) | 1.0% | 1 | 0.1% | **OK** | 2023-12 83.2 vs 82.302 (+1.1%) |
| nifty (nifty) | `nifty-inputs-monthly.csv` | hand-rebuilt | NSE Indices month-end (repo) | 106 (2018-01 to 2026-10) | 0.5% | 2 | 0.0% | **OK** | 2026-06 24121 vs 23865.8 (+1.1%); 2020-01 12080 vs 11962.1 (+1.0%) |

Notes: **BTC month-end**: USDT vs USD; the month in progress is left out. **ETH month-end**: USDT vs USD; the month in progress is left out. **XRP month-end**: USDT vs USD; the month in progress is left out. **BNB month-end**: USDT vs USD; the month in progress is left out. **SOL month-end**: USDT vs USD; the month in progress is left out. **Aluminium monthly average**: both monthly averages; the latest (Yahoo) month is left out. **Zinc monthly average**: both monthly averages; the latest (Yahoo) month is left out. **Ironore monthly average**: both monthly averages; the latest (Yahoo) month is left out; from 2009: before it the IMF series is the annual contract price, the World Bank's China spot. Since 2009 the gaps are 3-10%, bunched in late 2021 and 2024-25 with no level shift: reviewed 1 Jan 2027 as two slightly different assessments, not a data error. **Natgas monthly average**: both monthly averages; the latest (Yahoo) month is left out; both Henry Hub; they part when spot and futures do (Feb 2021 +74%), hence 10%; reviewed 1 Jan 2027, not a data error. **gold_usd (gold)**: futures front month vs spot. **silver_usd (gold)**: futures front month vs spot. **brent_usd (gold)**: futures front month vs spot. **gold_usd (nifty)**: futures front month vs spot. **brent_usd (nifty)**: futures front month vs spot. **gold_usd (commodities)**: futures front month vs spot. **silver_usd (commodities)**: futures front month vs spot. **brent_usd (commodities)**: futures front month vs spot. **copper_usd_t (commodities)**: futures front month vs spot.

## The same column across input files

| Column | Months | Outside 0.1% | Verdict | Worst months |
|---|---:|---:|---|---|
| brent_usd: nifty vs gold | 62 | 0 | **OK** |  |
| brent_usd: commodities vs gold | 62 | 0 | **OK** |  |
| cpi_index: commodities vs gold | 62 | 0 | **OK** |  |
| dxy: commodities vs nifty | 62 | 0 | **OK** |  |
| gold_usd: nifty vs gold | 62 | 0 | **OK** |  |
| gold_usd: commodities vs gold | 62 | 0 | **OK** |  |
| m2_tn: btc vs gold | 62 | 0 | **OK** |  |
| silver_usd: commodities vs gold | 62 | 1 | **OK** | 2026-11 42 vs 47.1 |
| usdinr: nifty vs gold | 62 | 0 | **OK** |  |
| usdinr: btc vs gold | 62 | 0 | **OK** |  |
| usdinr: commodities vs gold | 62 | 0 | **OK** |  |

Not covered (no free second source reachable by script): LBMA gold and silver fixes and EIA Brent (both refuse scripts), Stooq (asks for JavaScript), FRED (times out here). The IMF mirror on DBnomics ends in mid-2025, so the World Bank series are checked up to then.
