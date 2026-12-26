# Sector valuation: 5-year window vs whole history

Question: should the sector model read P/E and P/B against the last 5 years (the board today) or against each index's whole history (the shadow scorer, `scripts/sector_shadow.py`)?

Test: `scripts/research/sector_valuation_window_test.py` (run 26 Dec 2026). Each month-end, the model's **Valuation bucket** was scored both ways with the live engine on NSE data, using only earlier months. 19 indices, 2001–2026, 3,082 index-months. Each score was compared with the index's next 1-year and 3-year total return, and with its return in excess of the Nifty 50. High score = expensive, so a working score has a negative correlation. Rows are in `results.csv`.

Only the Valuation bucket can be tested: the sector-cycle, timing and filter inputs exist only for recent months.

## Results

| Rank correlation with forward return (more negative = better) | 5-year | Whole history |
|---|---|---|
| Each index over time, 1-yr return (median index) | **-0.28** | -0.24 |
| Each index over time, 3-yr return | -0.24 | **-0.29** |
| Each index over time, 3-yr excess vs Nifty | -0.21 | **-0.28** |
| Across indices each month, 1-yr excess vs Nifty | +0.08 (wrong way) | **-0.02** |
| Across indices each month, 3-yr excess vs Nifty | +0.01 | **-0.11** |

Cheap (score ≤35) minus rich (≥66), mean excess return vs Nifty:

| Period | 1-yr, 5-year | 1-yr, whole | 3-yr, 5-year | 3-yr, whole |
|---|---|---|---|---|
| 2001–2015 | +8.7 pp | +7.7 pp | +9.7 pp | +11.0 pp |
| 2016–2026 | +4.3 pp | **+10.8 pp** | +25.5 pp | **+39.5 pp** |

## Reading

- Both versions work for timing an index against itself; 5 years is slightly better over 1 year, whole history over 3 years.
- For choosing **between** sectors (the board's relative call), the 5-year read had no edge (rank correlation about zero or the wrong sign). Whole history had some (-0.11 over 3 years) and was much better after 2016, when the two windows diverged (-0.22 vs -0.09).
- The gap after 2016 fits the shadow run's finding: the last five years were an expensive period, so a 5-year window keeps resetting what "cheap" means.
- Weak spots: Smallcap 250, Midcap 150, Private Bank and CPSE have only 32–57 testable months, and their correlations are the wrong sign either way. Pharma (-0.29 vs +0.14), Infra and Realty change sign between the two versions.

## Caveats

- Monthly observations with 12- and 36-month returns overlap heavily, so effective sample sizes are far smaller than the counts; treat differences under ~0.1 as noise.
- Before 2010 fewer than 10 indices have valuation history, so the cross-section is thin in 2001–2015.
- NSE data, not indexpe.in, so the "5-year" column approximates the live board rather than reproducing it.
