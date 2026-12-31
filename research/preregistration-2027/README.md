# Pre-registration: the 2027 live test

Frozen on **2026-12-31**, after commit `781d4930585c`. Combined SHA-256 of every rule and hypothesis below:

`0a30bf70d1b3bfb6ba93c80f695eb6fb766cdb72d6d8908d4361955f377280fd`

Scores before November 2026 were rebuilt with rules written knowing what happened, so they cannot prove anything. 2027 is the first full year scored at the time. This page fixes, before it starts, **what the board claims, how each claim will be measured, and what counts as a pass or a fail**. The commit that added it is the timestamp. Built by [`scripts/preregister.py`](../../scripts/preregister.py); the monthly [scoreboard](scoreboard.md) tracks it against doing nothing.

## The claims

### H1. Scores rank what follows

Across the headline readings frozen in each 2027 monthly cohort of data/forecast-ledger.json, a lower score comes before a higher 12-month return.

- **Measure:** Rank correlation between frozen score and 12-month return, per cohort (12 cohorts, Jan-Dec 2027), over all readings and separately over the Indian sector and size indices (one currency, one market).
- **Pass:** Median cohort rank correlation -0.10 or lower, and negative in at least 8 of the 12 cohorts.
- **Fail:** Median cohort rank correlation 0 or higher.
- **Graded:** Jan-Dec 2028, as each cohort turns 12 months old.

### H2. The ends of the scale beat the other end

Readings frozen at 35 or below (Strong buy, Buy) do better over the next 12 months than readings frozen above 65 (Trim, Exit).

- **Measure:** Median 12-month return of readings at 35 or below minus that of readings above 65, per 2027 cohort; and both against the median of all readings in the cohort (holding everything equally: the do-nothing).
- **Pass:** The gap is positive in at least 8 of the 12 cohorts, and the pooled median gap is positive.
- **Fail:** The pooled median gap is zero or negative.
- **Graded:** Jan-Dec 2028.

### H3. Following the bands beats doing nothing, after costs and tax

The paper portfolio (scripts/paper_portfolio.py: Nifty 50, gold and debt sleeves sized by the bands, Rs 10,000 a month from Jan 2027) ends ahead of a 70:30 equity:debt mix rebalanced each April, with the same money on the same dates.

- **Measure:** After-tax XIRR and worst fall (time-weighted), Jan 2027 to Dec 2029. Also shown: a Nifty 50 SIP and an 80:20 equity:gold mix.
- **Pass:** After-tax XIRR at or above the 70:30 mix and a smaller worst fall.
- **Fail:** After-tax XIRR more than 1 point a year below the 70:30 mix.
- **Graded:** Shown monthly; judged after Dec 2029 (36 months).

### H4. Stated odds are better than the base rate

The chance of a 10% fall within 12 months that the board states for each band (p_fall10_12m in the ledger) is better calibrated than one flat base rate.

- **Measure:** Brier score of the stated odds against the Brier score of the cohort's own base rate, 2027 cohorts pooled.
- **Pass:** Stated-odds Brier score lower than the base-rate Brier score.
- **Fail:** Higher or equal.
- **Graded:** Jan-Dec 2028.

### H5. The challenger contest

research/challengers/ledger.csv: a walk-forward challenger replaces its live engine only if it ranks the next 12 months better than live in both halves of 24 ledger months.

- **Measure:** Rank correlation of ledger scores with the following 12-month return, challenger against live, per reading.
- **Pass:** Better in both halves: proposed for promotion (owner decides).
- **Fail:** Otherwise the live engine stays.
- **Graded:** From Dec 2028 (24 months of ledger, 12 of them graded) onward.

A pass is a pass on these terms only. With 12 monthly cohorts that overlap in time, a single year holds only a few independent outcomes: a pass is encouraging, not proof, and a fail is a strong warning.

## What may not happen

- Changing an anchor, weight, band line or engine rule without an amendment row naming the file, the date and the reason.
- Dropping, re-ordering or re-wording a hypothesis, or moving its pass or fail line.
- Editing a frozen ledger entry (forecast ledger, paper portfolio live record, challenger ledger): all three are append-only.
- Re-running 2027 with amended rules and reporting that instead of the frozen record. Amended rules are scored in shadow next to it.

## What may happen, in the open

- A rule may change, with a dated row in [AMENDMENTS.md](AMENDMENTS.md) naming each file and the reason. The test suite fails on any rule change without a row, and the scoreboard counts amendments.
- New inputs, models and research may be added in shadow at any time. They are not part of this test.
- Prices, inputs and the monthly runs carry on as usual: data is not a rule.

## Frozen files and functions

| File or function | SHA-256 (first 16) |
|---|---|
| `models/altcoin_oscillator.py` | `ecb4e825298e5ea0` |
| `models/asset-classes-config.json` | `63cab6920bec0995` |
| `models/asset_class_oscillator.py` | `96381562d6b3b430` |
| `models/btc_oscillator.py` | `843ca3a026e96fff` |
| `models/carry-config.json` | `849e7155a7fc983a` |
| `models/carry_oscillator.py` | `da80c0143b1969da` |
| `models/commodities-config.json` | `11fea5a786f392f5` |
| `models/commodities_oscillator.py` | `0fa3d15939c8d60c` |
| `models/factor_oscillator.py` | `0620e097c80119ff` |
| `models/fixed-income-config.json` | `9825a218c3c6c77d` |
| `models/fixed_income_oscillator.py` | `ca3abdab79a4e410` |
| `models/global-indices-config.json` | `e4154112be07ca62` |
| `models/global_oscillator.py` | `aca8dfaebe4910b2` |
| `models/gold_oscillator.py` | `fd148e2b0e1bf9e5` |
| `models/nifty-factors-config.json` | `797eb139318c80bc` |
| `models/nifty-sectors-config.json` | `7aa18be6b4a07f72` |
| `models/nifty500-stocks-config.json` | `987984beb0248a33` |
| `models/nifty_oscillator.py` | `26bd12094e6aab71` |
| `models/official_inputs.py` | `85db69a2f7213ada` |
| `models/real-assets-config.json` | `1bb3ce94185f191d` |
| `models/real_assets_oscillator.py` | `0cd8a725b9b0e1ce` |
| `models/sector_oscillator.py` | `86ffb46fa42475f3` |
| `models/stock_oscillator.py` | `0706661259c42d36` |
| `scripts/build_lab.py::ledger` | `f16d64596585c4fd` |
| `scripts/build_lab.py::price_now` | `e9569416e290c6f7` |
| `scripts/build_lab.py::stated_odds` | `0488504c76cf7afb` |
| `scripts/paper_portfolio.py` | `76198d9e34645076` |
| `scripts/research/challengers.py` | `f1e22769e6ff72c1` |
| `scripts/scoreboard.py` | `d3dc14836f3e00d0` |

Check today's files against this list: `python3 scripts/preregister.py check`.
