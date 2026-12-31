# Scoreboard: the 2027 live test against doing nothing

Updated 2026-12-31. The claims and their pass/fail lines were fixed before 2027 began: [pre-registration](README.md). Built by [`scripts/scoreboard.py`](../../scripts/scoreboard.py) from append-only records only. **Interim numbers are not grades.**

**Rules:** 1 changed, each with an amendment · amendments logged: 1

## Verdicts so far

| Claim | Status |
|---|---|
| H1 | waiting: 0 of 12 cohorts graded (first due Jan 2028) |
| H2 | waiting: 0 of 12 cohorts graded (first due Jan 2028) |
| H4 | waiting: 0 of 12 cohorts graded (first due Jan 2028) |
| H3 | waiting: the paper portfolio starts with the January 2027 scores |
| H5 | contest from Dec 2028 (24 ledger months) |

## H3. Following the bands vs doing nothing (paper portfolio, ₹10,000 a month)

Starts with the January 2027 scores. Nothing to show yet.

## H1, H2, H4. Each month's frozen readings vs holding them all equally

Cohorts from `data/forecast-ledger.json`. Cheap = frozen at 35 or below; rich = above 65; all = every reading in the cohort held equally (doing nothing). Returns are 12-month once graded, else to today (interim). Rank correlation: negative means lower scores did better, as the board claims.

| Cohort | Part of the test? | Readings | Status | Rank corr. (all) | Rank corr. (Indian sectors) | Cheap median | Rich median | All median (do nothing) | Cheap minus rich |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12 | no, dry run | 54 | interim | +0.27 | +0.33 | +2.0% (12) | +3.5% (9) | +0.5% | -1.6% |

Cohorts before 2027 are shown as a dry run of the scoreboard itself; they are not part of the test.

## H5. Challenger contest

`research/challengers/ledger.csv`: 14 rows, 14 readings, months 2026-11, 2026-12. Graded from December 2028.
