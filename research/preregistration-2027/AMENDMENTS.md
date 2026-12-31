# Amendments to the 2027 pre-registration

Every change to a frozen rule file after the freeze gets a row: the date, each file in backticks, and why. Rows are never edited or removed. `python3 scripts/preregister.py check` and the test suite fail on a rule change with no row.

| Date | Files | Why | Effect on live scores |
|---|---|---|---|
| 2026-12-31 | `scripts/research/challengers.py` | The challenger ledger now runs daily in the refresh Action, so it writes a month's rows only from the 5th (after the monthly model run on the 3rd), the same rule the forecast ledger uses. Before this it wrote whenever run by hand. Walk-forward rule, thresholds and promotion rule unchanged. | None: challengers are shadow only |
