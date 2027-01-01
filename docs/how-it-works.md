# How the board works

The engine room behind the [Entry/Exit Board](../README.md): schedules, scripts, checks and where every file lives. If you're new, start with the [README](../README.md) and the [glossary](glossary.md).

Every model scores 1 (cheap, buy) to 100 (rich, sell): ≤20 Strong buy · 21–35 Buy · 36–50 Accumulate · 51–65 Hold · 66–80 Trim · >80 Exit.

Not investment advice. Cheap/rich anchors are judgment-based. The only back-test is an in-sample band check on the 13 readings with a 5-year score history (Snapshot tab, "Does the scale work?"); those scores were reconstructed after the fact, so it is a sanity check, not proof.

## The flow in one picture

```mermaid
flowchart LR
  S["Public sources<br/>NSE, RBI, AMFI, Yahoo, World Bank"] --> M["Monthly check-up<br/>researched inputs"]
  S --> D["Daily run, 07:00 IST<br/>latest prices"]
  M --> E["13 engines<br/>models/*_oscillator.py"]
  D --> E
  E --> C{"Sanity check<br/>sources, 1-100, dates"}
  C -- passes --> J["data/signals.json"]
  C -- fails --> X["Nothing published"]
  J --> B["The board website"]
  J --> A["Band alerts"]
  J --> N["Monthly summary note"]
```

A worked example of one reading, from its clues to its advice, is in [chapter 3 of the story](story/03-the-clues.md#follow-one-reading-nifty-it).

## How it stays current

| When | What happens | Where |
|---|---|---|
| Every page open or refresh | The page loads `data/signals.json` (no cache), recomputes every section in the browser, checks each model's input age against its refresh cadence, and pulls live Bitcoin and USD/INR prices to show drift since the last scoring run | `index.html`, `app.js` |
| Daily, 07:00 IST | GitHub Action re-runs all 13 oscillators, fetches gold, silver, Brent, copper, Bitcoin, USD/INR and Nifty prices, re-scores the price-driven models at those prices (provisional), refreshes the mutual fund list, rebuilds `data/signals.json`, runs a sanity check (`scripts/check_signals.py`: stops without publishing if readings vanish, a score leaves 1–100 or an inputs date goes backwards), sends band-change alerts, writes the monthly summary note, commits if anything changed | `.github/workflows/refresh.yml` |
| Monthly (3rd) | The Claude model run refreshes the inputs that need research (P/Es, CAPE, PMIs, RBI rates, REIT NAVs, housing) and commits them to `models/`; the push triggers the Action | `models/*-inputs-monthly.csv` |

**Official vs provisional scores.** The official score is set on the monthly run. Every day, `scripts/provisional_scores.py` takes each model's current month of inputs, swaps in the latest prices, moves the price-driven indicators by as much as the price moves them, and scores the row with the model's own scoring function; hand-researched inputs stay as they were. It covers gold, the Nifty 50, Bitcoin, silver, Brent and copper (`data/provisional.json`), is shown as "At today's prices", and never replaces the official score. At the run's own prices it reproduces each official score exactly.

**Alerts and the monthly note.** `scripts/band_alerts.py` keeps the confirmed band of each headline reading in `data/alert-state.json`. A reading changes band only once its score is 3 points past the line and has stayed there on 3 separate days, so a 19.8 → 20.2 wobble or a daily flip sends nothing. A move into Strong buy or Exit opens a GitHub issue labelled `band-alert` at once (GitHub emails the repo owner about new issues); every other confirmed change, and any parabolic flag that turns on, goes into one weekly digest on Mondays. The same message is never posted twice, and a new issue closes the older open issue of the same kind. Each change says what moved it: the three inputs whose change × weight moved the score most (`scripts/why_moved.py`; the same lines are in each reading's panel). `scripts/research/alert_replay.py` replays the old and new rules over the git history. When the Gold & Nifty 50 model run moves to a new month, `scripts/monthly_summary.py` writes `knowledge/monthly-summary-YYYY-MM.md` (shown in the Knowledge tab) and sends it the same way. For Telegram too, add two repository secrets, `TELEGRAM_BOT_TOKEN` (from @BotFather) and `TELEGRAM_CHAT_ID`.

**Keeping it honest: tests, sources and official feeds.**
- *Tests*: `python3 -m pytest` (workflow `.github/workflows/tests.yml`, on every push and pull request; separate from the daily refresh). Golden scores for all 13 engines on frozen inputs (`tests/fixtures/`, 3 months per score log in `tests/golden/engine_scores.json`), band edges, provisional scores and the forecast-ledger grader. When a score change is intended, re-record with `python3 tests/make_golden.py` and show the before/after in the PR.
- *Provenance*: every input column has a source (URL, publisher, kind) in `models/provenance/sources.csv` and a rule in `models/provenance/ledger.csv` (with a second source where one exists). `scripts/audit_provenance.py` runs inside the sanity check: publishing stops if a scored input in the latest month has no source, or a score log's latest reading has no source text. Retrieval dates come from each row's source text; second-source disagreements (Nifty P/E, P/B and dividend yield vs NSE Indices, sector P/Es vs NSE, FII flows vs NSDL, MF flows vs AMFI, repo, T-bill and USD/INR vs RBI) are listed as warnings in `research/provenance/audit.md`.
- *Official feeds*: `scripts/fetch_official.py` (daily) keeps RBI's current rates, NSDL's monthly FPI flows (since 2014), NSE index valuation and a breadth proxy in `models/official/`. They second-source the hand inputs today; using them in the Nifty 50 score is behind a switch (`models/official/official-feeds.json`, off) until the shadow comparison in `research/official-feeds/shadow.md` is approved.

**Testing each clue: the model court and evidence bands** (*shadow*: calculated and shown, but no live score changes). `scripts/research/model_court.py` tests every input that has enough history in the repo against what followed (rank correlation with the next 12- and 36-month return, noise models that keep each input's slow rhythm, Holm correction per model, a walk-forward cheap-vs-rich rule) and writes a report card per model to `research/model-court/` with proposed shadow weights. `scripts/research/band_evidence.py` asks where on the 1-100 scale the history shows an edge and writes `research/bands/`; each reading's panel shows a "History at similar scores (shadow)" line. Neither changes a live score or band.

**Practice portfolio, shared risks and grading the experts** (reports only). `scripts/paper_portfolio.py` follows the Nifty 50 and gold bands with the cheapest direct-plan funds (expense ratios from AMFI via `scripts/fetch_ter.py`, run monthly by hand), Indian tax and three benchmarks; the back-test and an append-only live record from January 2027 are in `research/paper-portfolio/`. `scripts/research/independent_bets.py` measures how many independent bets the board holds and which bands a USD/INR, repo or Brent shock would flip (`research/independent-bets/`; a "Shared risk" line in each reading's panel). `scripts/grade_creators.py` grades the dated stances in `knowledge/creator-stances.csv` at 6, 12 and 36 months (`research/creators/`). The daily Action runs the creator grades and the live portfolio step.

**Indian economy (Snapshot).** Ten macro indicators (GDP, inflation, industrial output, core industries, bank credit, exports, GST, FX reserves, the rupee, the 10-year yield) and ten micro ones (e-way bills, both PMIs, power, fuel, port and air cargo, urban and rural vehicle sales, air passengers), each scored 0–100 where 100 = strong, averaged into a macro, a micro and an overall score by quarter. It is a separate scale from the valuation bands and not a buy or sell signal. Values are hand-researched, mostly from the Finance Ministry's Monthly Economic Review, one sourced row per indicator and quarter in `knowledge/india-economy-quarterly.csv`; `scripts/india_economy.py` scores them and writes `research/india-economy/README.md`.

**Testing the scale** (Snapshot tab):
- *Does the scale work?* An in-sample band check on the 13 readings with a 5-year score history (reconstructed, so a sanity check only).
- *Live track record*: only months scored at the time (`source` not "reconstructed" in the score logs), with the price change since. The honest test; it needs a year to say anything.
- *Price-only check* for the sectors and global models (`scripts/proxy_backtest.py`, run from `fetch_parabolic.py` on its 10-year daily closes): the price-based indicators of each model with the model's own anchors and weights. Not a test of the full models.

**Market mood** (Snapshot): the mean of the Nifty 50 valuation score, AMFI thematic-fund froth and the share of rich minus cheap readings, monthly since 2021.

**What changed.** `scripts/build_signals.py` keeps one score snapshot per model run in `data/score-snapshots.json` (last 24 runs per model), and each item gets a `prev` score: from the previous stored run, or from the monthly score history where one exists.

**My portfolio** (`#portfolio`): holdings, weights and staged-entry plans are kept in the viewer's browser only (`localStorage`), never sent anywhere; Export and Import move them between devices as a JSON file. Mutual funds and ETFs come from AMFI's daily NAV file (`scripts/fetch_funds.py` → `data/funds.json`) and are scored as the index their name or SEBI category points to. The site is installable (`manifest.webmanifest`, `sw.js`: network first, last good copy offline). `?all=1` in the URL opens with Hold, Trim and Exit shown.

Daily prices do **not** change official scores: the price-driven indicators inside each model's inputs are set on the monthly run. The page shows how far prices have moved since then, the provisional score, and flags moves of 5% or more.

## Layout

- `index.html`, `js/1-core.js` … `js/9-router.js`, `lab.js`, `playbook.js`: the site (GitHub Pages, deploy from branch `main`, folder `/`).
- `data/signals.json`: every reading, freshness metadata and prices, built by `scripts/build_signals.py`.
- `data/prices.json`: latest prices from `scripts/fetch_prices.py`.
- `models/amfi-thematic-monthly.csv`: AMFI sectoral/thematic fund flows since Apr 2019 from `scripts/fetch_amfi_thematic.py` (daily, only new months). Scored by the sectors model as S4, thematic-fund froth.
- `data/benchmark.json`: month-end levels of a Nifty 50 index fund (TRI), gold in INR and a modelled 10-yr gilt fund since 2005, from `scripts/build_benchmark.py` (run at the end of `build_signals.py`). Public index data only; the local household dashboard embeds it for its "your return vs a do-nothing mix" card.
- `data/parabolic.json`: daily parabolic-move check (gap above the 150-day EMA, plus a back-test) from `scripts/fetch_parabolic.py`. Shown as a flag; it never changes a score.
- Indian equities tab: three views. **Market cap**: Nifty 50, size indices, the large/mid/small rotation model with its 2008–2026 back-test (`scripts/size_rotation.py` → `data/size_rotation.json`, from the NSE history in `models/nse-history/`; research in `research/market-cap-rotation/`), and factors. **Sectors**: heat map, table and the stock-by-stock check. **Stocks**: a sector × setup heat map of value opportunities (short-term drawdown, long-term drawdown, consolidation, multi-year base), a 5-year deep-value table (price flat for 5+ years while EPS grew) and the screener. The setups come from `price_setup()` in `scripts/fetch_parabolic.py` (thresholds in `SETUP_RULE`), run daily on the same 10-year Yahoo history; display only, they never change a score.
- `models/stock-watchlist.csv`: stocks the owner tracks. They are always shown on the Stocks view, and the ones outside the Nifty 500 are fetched and scored too (`scripts/fetch_stock_fundamentals.py`, `scripts/fetch_parabolic.py`).
- `models/commodity-prices-monthly.csv`: World Bank monthly prices (plus the current month from Yahoo) for aluminium, zinc, iron ore and natural gas, from `scripts/fetch_commodity_history.py` (daily). The commodities engine scores those four from this file.
- `models/crypto-prices-monthly.csv` and `models/altcoin_oscillator.py`: Ethereum, XRP, BNB and Solana month-end closes (`scripts/fetch_crypto_history.py`, daily) and an indicative price-and-cycle model for them, with the Bitcoin model's macro filter. Output `models/altcoin-score-log.csv`.
- **Playbook** (`#playbook`, `playbook.js`): the enter/exit levels from `knowledge/contra-value-entry-exit-2026-12.md`, kept by hand in `knowledge/sector-playbook.json` (recompute monthly), checked daily against index closes by `scripts/build_lab.py`: which buy, trim or sell thirds are due, the next level, trend confirmation, the stocks inside those sectors, and a card on the Snapshot. Display only.
- **Lab** (`#lab`, `lab.js`, `data/lab.json` from `scripts/build_lab.py`, run at the end of `build_signals.py`): ten tools tested before they were built (research in `research/board-lab/`, write-up in `knowledge/board-lab-research-2026-12.md`). A forecast ledger (`data/forecast-ledger.json`, append-only: every headline reading frozen once a month from the 5th, graded at 12 and 36 months), a time machine, historical twins, 3-year outcome ranges, a price ladder (the price at which each band line is crossed), a contradiction monitor, a creator-consensus gauge (`knowledge/creator-stances.csv`), a claims atlas (verdicts in `knowledge/claim-verdicts.json`), a path-risk flag on cheap readings and a tax check in My portfolio. **Display only: none of it changes a score.**
- `knowledge/`: notes from videos, articles and books, shown in the site's Knowledge tab (index in `knowledge/index.json`). A launchd job on the owner's Mac runs `scripts/weekly_knowledge_push.sh` every Sunday at 19:00 to commit knowledge changes and push local commits.
- `models/`: the 13 engines, their inputs, configs, score logs and playbooks. Run all with `bash scripts/run_models.sh`.

## Run locally

```
pip install pandas numpy matplotlib
bash scripts/run_models.sh && python3 scripts/build_signals.py
python3 -m http.server 8000   # then open http://localhost:8000
```
