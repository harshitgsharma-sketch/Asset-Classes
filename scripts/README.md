# scripts/

The machinery that fetches data, builds the site's files, sends alerts and checks everything. Most of it runs in the daily GitHub Action (`.github/workflows/refresh.yml`). For the full schedule, see [how it works](../docs/how-it-works.md).

## Run the models and build the site
| Script | What it does |
|---|---|
| `run_models.sh` | Re-runs all 13 engines in `models/`, in run order |
| `build_signals.py` | Builds `data/signals.json`, the file the site reads, then runs the benchmark and Lab builders |
| `provisional_scores.py` | "At today's prices" scores between monthly runs |
| `build_lab.py` | The Lab tab, the forecast ledger and the sector playbook check |
| `build_benchmark.py` | The do-nothing benchmark series |
| `why_moved.py` | Splits each score change into the clues that caused it |
| `preregister.py` | Froze the 2027 rules (SHA-256 manifest) and checks them: `check` fails on a rule change with no row in `research/preregistration-2027/AMENDMENTS.md` |
| `scoreboard.py` | Monthly scoreboard for the 2027 test: the board's frozen calls and paper portfolio against doing nothing (daily, in the refresh Action) |
| `fetch_archive.py` | One dated, fingerprinted row (SHA-256 + git blob id) per new version of every fetched or hand-researched input; counts past rows revised after the fact; `--as-of FILE DATE` reads a file as it stood that day → `research/fetch-archive/` (daily, before the commit) |
| `audit_prices.py` | Every Yahoo, World Bank and hand-rebuilt price history against a second source month by month (Binance, IMF via DBnomics, Yahoo daily, NSE history) plus shared columns across input files → `research/price-audit/` (daily; never blocks) |
| `price_triggers.py` | The price at which gold, the Nifty 50, Bitcoin, silver, Brent and copper would change band if only their own price moved → `data/triggers.json` (daily) |
| `score_ranges.py` | A range on each score if its anchors and weights were set a little differently (from each engine's `parts` column); called by `build_signals.py`, or run alone for `research/score-ranges/` |

## Check before publishing
| Script | What it does |
|---|---|
| `check_signals.py` | Stops publishing if readings vanish, a score leaves 1–100 or a date goes backwards |
| `audit_provenance.py` | Stops publishing if a scored input has no source |

## Tell people
| Script | What it does |
|---|---|
| `band_alerts.py` | Band-change alerts (3 points past the line, 3 separate days), as GitHub issues and a weekly digest |
| `monthly_summary.py` | Writes the one-page monthly summary in `knowledge/` |
| `weekly_knowledge_push.sh` | Sunday job on the owner's Mac: commits knowledge notes and pushes local commits |

## Fetch data
| Script | What it fetches |
|---|---|
| `fetch_prices.py` | Latest prices the page compares against |
| `fetch_parabolic.py` | 10-year daily closes: parabolic check and price setups |
| `fetch_official.py` | Official feeds (RBI rates, NSDL flows, NSE valuation) that second-source hand research |
| `fetch_stock_fundamentals.py` | Nifty 500 stock inputs from Yahoo Finance |
| `fetch_funds.py` | Every mutual fund and ETF from AMFI |
| `fetch_ter.py` | Fund expense ratios (run monthly by hand) |
| `fetch_amfi_thematic.py` | Thematic-fund flows (froth) from AMFI |
| `fetch_commodity_history.py` | Monthly commodity prices (World Bank, Yahoo) |
| `fetch_crypto_history.py` | Month-end crypto closes |
| `fetch_index_history.py`, `fetch_board_indices_history.py`, `fetch_nse_index_archive.py` | Long NSE index histories |
| `fetch_nifty_gold.py` | The Nifty-to-gold ratio |

## Reports and research (no live score changes)
| Script | What it does |
|---|---|
| `paper_portfolio.py` | Follows the bands with real funds, costs and tax |
| `grade_creators.py` | Grades YouTube and writer calls at 6, 12 and 36 months |
| `india_economy.py` | The Indian economy health scores (a separate 0–100 scale) |
| `size_rotation.py` | Large/mid/small rotation reading and back-test |
| `proxy_backtest.py` | Price-only back-test for sectors and global markets |
| `nse_sector_report.py` | Sector valuation and return report from NSE data |
| `official_shadow.py`, `sector_shadow.py` | Shadow runs that compare alternatives with the live scores |
| `research/` | One-off tests and studies; results go to [`research/`](../research/README.md) |
