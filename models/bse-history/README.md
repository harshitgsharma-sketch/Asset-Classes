# BSE index history

| File | Series | Columns |
|---|---|---|
| `sensex_monthly.csv`, `sensex_weekly.csv` | **Sensex since inception**, month-end and week-end: price close from 3 Apr 1979, P/E P/B dividend yield from Jan 1991 (blank before). Price index only: BSE's archive has no Sensex total-return series. | period, date, close, pe, pb, div_yield |

`period` is YYYY-MM (monthly) or that week's Friday (weekly); `date` is the actual last trading day. Until the late 1990s BSE also traded on some Saturdays, so a week's `date` can be the Saturday after its Friday label.

**Where it comes from**
- History to 24 Dec 2026: BSE's own Index Archive page (bseindia.com/indices/indexarchivedata), saved once on 26 Dec 2026. BSE's history API refuses scripts, so it can't be re-pulled automatically. The rows were checked against a checksum computed on BSE's page (2,755 period-end days, exact match).
- New periods: `scripts/fetch_index_history.py` reads BSE's daily snapshot `downloads/allindices/allindices_DDMMYYYY.csv` for each new month-end and week-end (the refresh workflow runs it daily). Those snapshot files go back only to about Dec 2024.

Not read by any model yet.
