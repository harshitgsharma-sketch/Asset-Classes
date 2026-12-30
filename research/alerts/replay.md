# Band alerts: old rule vs new rule, replayed

Every commit of `data/signals.json` since 2026-11-25 (56 builds), replayed through both rules (`scripts/research/alert_replay.py`). Old: any band change between two builds opened an issue. New: 3-point hysteresis, 3 separate days in the new band, Strong buy and Exit immediately, the rest in a Monday digest.

- **Old rule:** 24 issues carrying 105 band-change lines.
- **New rule:** 2 issues (0 immediate, 2 weekly digests).

## Readings that changed band most often under the old rule

| Reading | Old alerts |
|---|---|
| Solana | 6 |
| XRP | 4 |
| Natural gas | 4 |
| Ethereum | 4 |
| BNB | 4 |
| Nifty India Consumption | 4 |
| Nifty Private Bank | 4 |
| Nifty Alpha Low-Volatility 30 | 4 |
| Nifty Alpha 50 | 4 |
| Nifty Midcap150 Momentum 50 | 4 |
| KOSPI | 4 |
| CAC 40 | 4 |

## What the new rule would have sent

**2026-12-07 · Board weekly: 2 band change(s), 0 flag(s) (week to 2026-12-07)**

- 2026-12-03 Natural gas: Hold (50.8) -> Accumulate (38.1)
- 2026-12-05 Aluminium: Accumulate (51.4) -> Hold (54.2)

**2026-12-28 · Board weekly: 13 band change(s), 0 flag(s) (week to 2026-12-28)**

- 2026-12-28 Nifty Private Bank: Accumulate (48.4) -> Hold (53.8)
- 2026-12-28 Nifty Alpha 50: Hold (50.7) -> Accumulate (46.4)
- 2026-12-28 Nifty Midcap150 Momentum 50: Hold (55.2) -> Accumulate (46.7)
- 2026-12-28 JSW Steel: Hold (50.2) -> Accumulate (35.1)
- 2026-12-28 HDFC Bank: Accumulate (42.8) -> Hold (56.9)
- 2026-12-28 Trent: Hold (63.1) -> Trim (71.2)
- 2026-12-28 S&P/BMV IPC: Buy (33.6) -> Accumulate (42.6)
- 2026-12-28 WIG20: Trim (68.1) -> Hold (52.3)
- 2026-12-28 Nifty 50 (global 5-yr lens): Accumulate (47.1) -> Hold (58.4)
- 2026-12-28 Nikkei 225: Trim (67.5) -> Hold (60.5)
- 2026-12-28 Aluminium: Hold (54.2) -> Accumulate (44.1)
- 2026-12-28 Medium G-sec (5-yr gilt / target-maturity fund): Accumulate (44.6) -> Hold (53.6)
- 2026-12-28 Long G-sec (10-yr gilt / constant-maturity fund): Accumulate (48.1) -> Hold (57.9)

