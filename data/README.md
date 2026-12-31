# data/

What the website reads. Everything here is **generated**: don't edit it by hand. The daily refresh rebuilds it, and a sanity check (`scripts/check_signals.py`) runs before anything is published.

| File | What it holds | Written by |
|---|---|---|
| `signals.json` | Every reading (about 600), with scores, bands, flags, "why it moved", freshness and prices. **The main file.** | `scripts/build_signals.py` |
| `prices.json` | Latest prices for gold, silver, Brent, copper, Bitcoin, USD/INR and the Nifty | `scripts/fetch_prices.py` |
| `provisional.json` | "At today's prices" scores between monthly runs | `scripts/provisional_scores.py` |
| `score-snapshots.json` | One score snapshot per model run (last 24 per model), for "what changed" | `scripts/build_signals.py` |
| `alert-state.json` | The confirmed band of each headline reading, for band alerts | `scripts/band_alerts.py` |
| `forecast-ledger.json` | Append-only: headline readings frozen monthly, graded at 12 and 36 months | `scripts/build_lab.py` |
| `lab.json` | The Lab tab's tools (twins, time machine, price ladder and more) | `scripts/build_lab.py` |
| `parabolic.json` | Parabolic-move check and price setups, from 10-year daily closes | `scripts/fetch_parabolic.py` |
| `proxy_backtest.json` | Price-only back-test for the sectors and global models | `scripts/proxy_backtest.py` |
| `size_rotation.json` | Large/mid/small rotation reading and back-test | `scripts/size_rotation.py` |
| `nifty_gold.json` | The Nifty-to-gold ratio | `scripts/fetch_nifty_gold.py` |
| `benchmark.json` | Do-nothing benchmark series (Nifty 50, gold, gilt fund) | `scripts/build_benchmark.py` |
| `funds.json` | Every Indian mutual fund and ETF, mapped to the reading that best describes it | `scripts/fetch_funds.py` |

New here? Start with the [README](../README.md) and the [story](../docs/story/README.md).
