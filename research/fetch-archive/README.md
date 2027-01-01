# Fetch archive

Every version of every downloaded or hand-researched input file, with the day it was known. Written by `scripts/fetch_archive.py` on every daily run, before the commit; the bytes stay in git, and each row keeps the git blob id and SHA-256 to get them back and prove they are unchanged.

**Why it matters.** Sources revise their history. A back-test run on today's files uses numbers that nobody had at the time. With this index, any file can be read as it stood on a given day:

```
python3 -I scripts/fetch_archive.py --as-of models/commodity-prices-monthly.csv 2026-11-15
```

"Revised" counts past rows (same date and key) whose values differ from the version before: history changed after the fact. Updates to the latest period of the version before (a month still filling in, a "latest" snapshot) are expected and counted apart as `current`, not as revisions. Versions before the daily recording began are rebuilt from git history (known = commit time). `vintages-YYYY.jsonl` is append-only.

281 versions of 37 files, 2026-11-22 to 2027-01-01.

| File | Versions | First known | Last change | Rows now | Past rows revised | Last revision |
|---|---:|---|---|---:|---:|---|
| `data/funds.json` | 14 | 2026-11-27 | 2026-12-31 |  | 0 | - |
| `data/prices.json` | 76 | 2026-11-22 | 2027-01-01 |  | 0 | - |
| `models/asset-classes-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 2 | 0 | - |
| `models/bse-history/sensex_monthly.csv` | 2 | 2026-12-26 | 2027-01-01 | 573 | 0 | - |
| `models/bse-history/sensex_weekly.csv` | 1 | 2026-12-26 | 2026-12-26 | 2468 | 0 | - |
| `models/btc-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 108 | 0 | - |
| `models/carry-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 2 | 0 | - |
| `models/commodities-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 62 | 0 | - |
| `models/commodity-prices-monthly.csv` | 48 | 2026-11-24 | 2027-01-01 | 324 | 0 | - |
| `models/crypto-prices-monthly.csv` | 66 | 2026-11-24 | 2027-01-01 | 149 | 6 | 2026-12-08 (2026-11) |
| `models/fixed-income-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 2 | 0 | - |
| `models/global-indices-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 50 | 0 | - |
| `models/gold-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 108 | 0 | - |
| `models/nifty-factors-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 22 | 0 | - |
| `models/nifty-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 108 | 0 | - |
| `models/nifty-sectors-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 42 | 0 | - |
| `models/nifty500-stocks-inputs-monthly.csv` | 5 | 2026-11-22 | 2026-12-26 | 1007 | 0 | - |
| `models/nse-history/board_indices_latest.csv` | 5 | 2026-12-26 | 2027-01-01 | 21 | 0 | - |
| `models/nse-history/board_indices_monthly.csv` | 2 | 2026-12-26 | 2027-01-01 | 6108 | 0 | - |
| `models/nse-history/board_indices_weekly.csv` | 1 | 2026-12-26 | 2026-12-26 | 26543 | 0 | - |
| `models/nse-history/nifty50_monthly.csv` | 2 | 2026-12-26 | 2027-01-01 | 438 | 0 | - |
| `models/nse-history/nifty50_weekly.csv` | 1 | 2026-12-26 | 2026-12-26 | 1899 | 0 | - |
| `models/nse-history/nse_sector_data.csv` | 1 | 2026-11-23 | 2026-11-23 | 6187 | 0 | - |
| `models/nse-history/pe_large.csv` | 1 | 2026-11-23 | 2026-11-23 | 263 | 0 | - |
| `models/nse-history/pe_mid.csv` | 1 | 2026-11-23 | 2026-11-23 | 257 | 0 | - |
| `models/nse-history/pe_small.csv` | 1 | 2026-11-23 | 2026-11-23 | 189 | 0 | - |
| `models/nse-history/size_monthly.csv` | 3 | 2026-12-26 | 2027-01-01 | 662 | 0 | - |
| `models/nse-history/size_weekly.csv` | 2 | 2026-12-26 | 2026-12-26 | 2875 | 0 | - |
| `models/nse-history/tri_large.csv` | 1 | 2026-11-23 | 2026-11-23 | 263 | 0 | - |
| `models/nse-history/tri_mid.csv` | 1 | 2026-11-23 | 2026-11-23 | 260 | 0 | - |
| `models/nse-history/tri_small.csv` | 1 | 2026-11-23 | 2026-11-23 | 260 | 0 | - |
| `models/official/breadth-weekly.csv` | 12 | 2026-12-30 | 2027-01-01 | 107 | 200 | 2027-01-01 (2026-11-27, 2026-12-04) |
| `models/official/nsdl-fpi-monthly.csv` | 5 | 2026-12-30 | 2027-01-01 | 168 | 0 | - |
| `models/official/nse-valuation-monthly.csv` | 2 | 2026-12-30 | 2027-01-01 | 264 | 0 | - |
| `models/official/official-feeds.json` | 1 | 2026-12-30 | 2026-12-30 |  | 0 | - |
| `models/official/rbi-rates-daily.csv` | 4 | 2026-12-30 | 2026-12-31 | 3 | 0 | - |
| `models/real-assets-inputs-monthly.csv` | 2 | 2026-11-22 | 2026-12-26 | 26 | 0 | - |
