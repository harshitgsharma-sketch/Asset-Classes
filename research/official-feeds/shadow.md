# Official feeds: shadow comparison (Nifty 50)

Board upgrade A3. **Nothing live has changed**: `models/official/official-feeds.json` has `"enabled": false`. This page shows what the Nifty 50 oscillator would have been with official feeds in place of the hand-researched inputs. Re-run with `python3 scripts/official_shadow.py`. Not investment advice.

## Summary

- Months scored: 62 (2021-11 to 2026-12); live months: 2026-11, 2026-12.
- Mean absolute change 1.38 points, largest 4.29 (2023-07).
- Band changes in 3 of 62 months: 2024-07 TRIM→HOLD, 2025-04 ACCUMULATE→HOLD, 2026-02 ACCUMULATE→HOLD.
- Latest month 2026-12: 52.8 (HOLD) → 51.8 (HOLD).

## Each feed on its own, latest month

| Input | Hand value | Official value | Oscillator change |
|---|---|---|---|
| EPS TTM (sets i02 P/E) | 1228.00 | 1227.80 | -0.11 |
| #23 P/B | 3.16 | 3.10 | -0.09 |
| #34 dividend yield | 1.33 | 1.35 | -0.03 |
| #16 Midcap 150 P/E ÷ Nifty P/E | — | 1.34 | -0.30 |
| FII net flow, month (sets #10) | 22.00 | 22.00 | +0.00 |
| Equity MF net inflow (sets #24) | 6.93 | 6.93 | +0.24 |
| #9 breadth (proxy) | — | 44.20 | -0.67 |

## Hand value vs official value, live months

| Month | Input | Hand | Official | Difference |
|---|---|---|---|---|
| 2026-11 | EPS TTM (sets i02 P/E) | 1223.00 | 1229.87 | +0.6% |
| 2026-11 | #23 P/B | 2.95 | 3.08 | +4.4% |
| 2026-11 | #34 dividend yield | 1.35 | 1.40 | +3.7% |
| 2026-11 | #16 Midcap 150 P/E ÷ Nifty P/E | — | 1.38 | filled |
| 2026-11 | FII net flow, month (sets #10) | 84.30 | 84.30 | +0.0% |
| 2026-11 | Equity MF net inflow (sets #24) | 27.00 | 32.99 | +22.2% |
| 2026-11 | #9 breadth (proxy) | — | 49.80 | filled |
| 2026-12 | EPS TTM (sets i02 P/E) | 1228.00 | 1227.80 | -0.0% |
| 2026-12 | #23 P/B | 3.16 | 3.10 | -1.9% |
| 2026-12 | #34 dividend yield | 1.33 | 1.35 | +1.5% |
| 2026-12 | #16 Midcap 150 P/E ÷ Nifty P/E | — | 1.34 | filled |
| 2026-12 | FII net flow, month (sets #10) | 22.00 | 22.00 | +0.0% |
| 2026-12 | Equity MF net inflow (sets #24) | 6.93 | 6.93 | +0.0% |
| 2026-12 | #9 breadth (proxy) | — | 44.20 | filled |

## Oscillator by month, last 24

| Month | Hand | Official | Change | Band (hand → official) |
|---|---|---|---|---|
| 2025-01 | 52.7 | 53.2 | +0.5 | HOLD |
| 2025-02 | 47.1 | 46.2 | -0.9 | ACCUMULATE |
| 2025-03 | 48.5 | 49.9 | +1.4 | ACCUMULATE |
| 2025-04 | 48.0 | 50.5 | +2.5 | ACCUMULATE → HOLD |
| 2025-05 | 51.4 | 55.1 | +3.8 | HOLD |
| 2025-06 | 54.4 | 58.0 | +3.7 | HOLD |
| 2025-07 | 52.2 | 53.6 | +1.5 | HOLD |
| 2025-08 | 51.0 | 51.7 | +0.7 | HOLD |
| 2025-09 | 50.8 | 52.6 | +1.8 | HOLD |
| 2025-10 | 53.8 | 55.9 | +2.1 | HOLD |
| 2025-11 | 55.4 | 56.5 | +1.1 | HOLD |
| 2025-12 | 56.0 | 57.0 | +1.0 | HOLD |
| 2026-01 | 51.3 | 51.9 | +0.6 | HOLD |
| 2026-02 | 49.6 | 51.9 | +2.3 | ACCUMULATE → HOLD |
| 2026-03 | 40.6 | 41.3 | +0.7 | ACCUMULATE |
| 2026-04 | 48.0 | 49.8 | +1.8 | ACCUMULATE |
| 2026-05 | 46.4 | 47.0 | +0.6 | ACCUMULATE |
| 2026-06 | 47.2 | 46.9 | -0.3 | ACCUMULATE |
| 2026-07 | 48.9 | 48.0 | -0.9 | ACCUMULATE |
| 2026-08 | 48.4 | 48.1 | -0.3 | ACCUMULATE |
| 2026-09 | 44.3 | 44.9 | +0.6 | ACCUMULATE |
| 2026-10 | 45.0 | 45.0 | +0.0 | ACCUMULATE |
| 2026-11 | 51.4 | 50.8 | -0.5 | HOLD |
| 2026-12 | 52.8 | 51.8 | -0.9 | HOLD |

## How to switch on

After review, set `"enabled": true` in `models/official/official-feeds.json` (optionally trim `fields`), re-record the golden tests (`python3 tests/make_golden.py`) and note the change in the backlog. The provisional scorer uses the same switch.

