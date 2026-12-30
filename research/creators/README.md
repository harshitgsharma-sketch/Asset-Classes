# Creator report cards

Board upgrade D10. Every dated stance in `knowledge/creator-stances.csv`, graded 6, 12 and 36 months after the video against prices (`scripts/grade_creators.py`, which explains the yardsticks). Calls dated only to the year are listed but not graded. Small samples: a report card with fewer than 10 graded calls is a log, not a verdict. Not investment advice.

| Channel | Calls | Graded (call × horizon) | Right | Hit rate | Avg. excess in the call's direction | Pending (call × horizon) | Not gradeable (call × horizon) |
|---|---|---|---|---|---|---|---|
| ET Money | 8 | 11 | 2 | 18% | -8.8 pp | 10 | 3 |
| Bravos Research | 5 | 0 | 0 | — | — | 6 | 9 |
| WeekendInvesting | 3 | 0 | 0 | — | — | 6 | 3 |
| Yadnya | 3 | 0 | 0 | — | — | 0 | 9 |
| Investing With Upsurge | 2 | 0 | 0 | — | — | 6 | 0 |

## Every call

| Id | Date | Channel | Reading | Stance | 6 m | 12 m | 36 m | Claim |
|---|---|---|---|---|---|---|---|---|
| CS-0001 | 2022 | Bravos Research | GLB_SP500 | -1 | year only | year only | year only | Major S&P 500 lows came with HY spreads near 10%; a 4-5% spread is not a bottom |
| CS-0002 | 2023 | Bravos Research | GLB_SP500 | -1 | year only | year only | year only | Credit leads stocks: widening spreads warn before equities fall |
| CS-0003 | 2023 | Bravos Research | GLB_SP500 | -1* | year only | year only | year only | Index highs on weak breadth seen only in 1999-2000 |
| CS-0004 | 2024-06 | ET Money | NIFTY50 | 0 | ✘ -4.3% | ✔ +1.0% | due 2027-06 | Nifty P/E 23.3 against a 10-year median of 23.4: fairly valued |
| CS-0005 | 2024-06 | ET Money | SEC_MIDCAP150 | -1 | ✘ +2.8% | ✔ -1.4% | due 2027-06 | Midcap 150 P/E 42 against a 5-year median of 27 (+56%): expensive |
| CS-0006 | 2024 | ET Money | SEC_SMALLCAP250 | -1 | year only | year only | year only | Smallcap 250 P/E at a 177% premium to large caps against a usual 6%; small-cap froth |
| CS-0007 | 2025-05 | ET Money | SEC_IT | +1 | ✘ -5.2% | ✘ -16.4% | due 2028-05 | IT P/B premium of 93.2% against a 104.3% median: cheap |
| CS-0008 | 2025-05 | ET Money | SEC_PHARMA | -1 | ✘ +1.1% | ✘ +18.2% | due 2028-05 | Pharma P/B premium to the Nifty 500 of 36.6% against an 18.8% median: expensive |
| CS-0009 | 2026-01 | ET Money | NIFTY50 | 0 | ✘ -6.2% | due 2027-01 | due 2029-01 | Large caps the least expensive segment (premium up to 38%) |
| CS-0010 | 2026-01 | ET Money | SEC_MIDCAP150 | -1 | ✘ +11.1% | due 2027-01 | due 2029-01 | Midcaps the richest segment: P/B premium to median 26-78% |
| CS-0011 | 2026-01 | ET Money | SEC_SMALLCAP250 | -1 | ✘ +17.0% | due 2027-01 | due 2029-01 | Small-cap froth markers: P/E 177% premium to large caps against a usual 6% |
| CS-0012 | 2026 | WeekendInvesting | NIFTY50 | +1* | year only | year only | year only | Every long wait for a new Nifty high was followed by a strong rally |
| CS-0013 | 2026 | Yadnya | GLB_SP500 | 0 | year only | year only | year only | CAPE ~41 but forward P/E ~20 vs a 19 average; the risk is an earnings miss, not the multiple |
| CS-0014 | 2026 | Yadnya | NIFTY50 | 0 | year only | year only | year only | The low P/B is partly a series break and bank book growth: not as cheap as it looks |
| CS-0015 | 2026 | Yadnya | SEC_METAL | -1* | year only | year only | year only | Low P/E at peak earnings is a trap in metals (aluminium far above the cost curve) |
| CS-0016 | 2026-07 | Investing With Upsurge | SEC_IT | -1 | due 2027-01 | due 2027-07 | due 2029-07 | AI deflation cut terminal values; leading IT names are value traps heading to single-digit P/Es |
| CS-0017 | 2026-11 | WeekendInvesting | CMD_COPPER | -1 | due 2027-05 | due 2027-11 | due 2029-11 | Copper weakening since Aug 2026 with a bearish divergence; a red flag to watch |
| CS-0018 | 2026-11 | WeekendInvesting | GLB_SP500 | -1* | due 2027-05 | due 2027-11 | due 2029-11 | Copper read as a warning for the AI trade and global risk |
| CS-0019 | 2026-11 | Investing With Upsurge | SEC_IT | +2 | due 2027-05 | due 2027-11 | due 2029-11 | IT named as today's sector-wide temporary hit: a contra buy in tranches |
| CS-0020 | 2026-12 | Bravos Research | GLB_SP500 | -1 | due 2027-06 | due 2027-12 | due 2029-12 | Widening high-yield spreads and record hyperscaler CDS warn before US equities fall |
| CS-0021 | 2026-12 | Bravos Research | US_TREASURY | +1* | due 2027-06 | due 2027-12 | due 2029-12 | Long Treasuries rally when PMI rolls over and central banks ease |

\* inferred from the video rather than stated outright. Excess: see the yardsticks in the script; for a bearish call a negative excess is right.

## Merging into a cross-repository ledger

`ledger_id` is stable and repository-qualified as `asset-classes:<ledger_id>`. Field mapping to a generic claims ledger: `date`/`date_precision` → when, `channel`/`speaker` → source, `video`/`url` → document, `item`/`item_kind` → subject, `stance` (−2…+2) → direction, `confidence` → stated or inferred, `horizon_months` → horizon, `evidence` → claim text, `source_note` → where it was logged. Grades live apart in `research/creators/grades.csv`, keyed by `ledger_id` and `horizon_months`, so the stance log stays append-only.
