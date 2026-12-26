# NSE index history (month-end)

Official NSE Indices data, taken from the Historical Data report on niftyindices.com with the `nse-index-data` Claude skill. One value per month: the last trading day.

| File | Series | Columns |
|---|---|---|
| `tri_large.csv`, `tri_mid.csv`, `tri_small.csv` | Total Return Index: Nifty 50, Midcap 150, Smallcap 250 (Apr 2005 →) | Date, TRI |
| `pe_large.csv` | Nifty 50 valuation (Jan 2005 →) | Date, P/E, P/B |
| `pe_mid.csv` | **Nifty Midcap 100** valuation (Jul 2005 →): proxy, because Midcap 150 valuation starts only Apr 2016 | Date, P/E, P/B |
| `pe_small.csv` | **Nifty Smallcap 100** valuation (Mar 2011 →): proxy, because Smallcap 250 valuation starts only Apr 2016 | Date, P/E, P/B |
| `nse_sector_data.csv` | Long format, 28 series: `pe_<x>` (v1 P/E, v2 P/B, v3 div yield) and `tri_<x>` (v1 TRI) for the indices above plus Bank, Auto, FMCG, IT, Pharma, Healthcare, Metal, Realty, Financial Services, PSU Bank, Private Bank, Media, Oil & Gas, Consumer Durables | series, date, v1, v2, v3 |
| `size_monthly.csv`, `size_weekly.csv` | Month-end and week-end (Friday, or the last trading day before it) **price index** (not TRI) for the 5 size indices: `large` Nifty 50, `next50` Nifty Next 50, `mid` Midcap 150, `small` Smallcap 250, `micro` Microcap 250. From NSE's daily archive `ind_close_all_DDMMYYYY.csv` (2013 →; Midcap 150 / Smallcap 250 from Apr 2016, Microcap 250 from 2021). Filled by `scripts/fetch_nse_index_archive.py`, run daily by the refresh workflow. Not read by any model yet. `period` is YYYY-MM (monthly) or the week's Friday (weekly); `date` is the actual trading day. | period, date, index, close, pe, pb, div_yield |
| `board_indices_monthly.csv`, `board_indices_weekly.csv`, `board_indices_latest.csv` | The **21 indices the sector board scores**, each since its first day: price, total return index, P/E P/B dividend yield (valuation usually starts later than price; e.g. Nifty IT 1997, Bank 2003, Midcap 150 2016). `index` = keys of `nifty-sectors-config.json`. From niftyindices.com, one request per index and series; the valuation series uses NSE's short names for 7 indices (e.g. `NIFTY SMLCAP 250`). Filled by `scripts/fetch_board_indices_history.py`, run daily. Read only by the shadow scorer `scripts/sector_shadow.py` (→ `models/nifty-sectors-shadow-log.csv`). NSE's P/E switched to consolidated earnings on 1 Apr 2021 and P/B to consolidated book in the week of 29 Sep 2023; the files hold the raw values, the shadow scorer chain-links them. | period, date, index, close, tri, pe, pb, div_yield |
| `nifty50_monthly.csv`, `nifty50_weekly.csv` | **Nifty 50 since inception**, month-end and week-end: price close from 3 Jul 1990, total return index from 30 Jun 1999, P/E P/B dividend yield from 1 Jan 1999. From niftyindices.com Historical Data (`/BackPage/` endpoints, one request per year). Filled by `scripts/fetch_index_history.py`, run daily. Not read by any model yet. | period, date, close, tri, pe, pb, div_yield |

In the first six files the date is stored as the 28th of the month. `nse_sector_data.csv` has the real trading dates.

**Known gaps (Nov 2026):**
- TRI not yet fetched for Financial Services, PSU Bank, Private Bank, Media, Oil & Gas and Consumer Durables. NSE throttled requests partway through.
- Index P/E is unusable when constituents post losses (Smallcap 100 2014–2020, Midcap 100 2020–21, Auto 2020–21, Bank 2018–19). Use P/B, and treat P/E above 80 as missing.

Checks: `python3 scripts/nse_sector_report.py models/nse-history/nse_sector_data.csv`. The market-cap rotation backtest that uses these files is in `research/market-cap-rotation/`.
