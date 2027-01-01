# research/

Back-tests, experiments and reports. **Nothing here changes a live score** unless it's explicitly adopted, and adoptions are logged in the [board backlog](../knowledge/board-backlog.md). For why the board tests itself, read [chapter 6 of the story](../docs/story/06-can-we-trust-it.md).

| Folder | The question | Status |
|---|---|---|
| [`preregistration-2027/`](preregistration-2027/README.md) | What exactly does the board claim for 2027, and does it beat doing nothing? | Rules frozen 31 Dec 2026 (SHA-256); monthly [scoreboard](preregistration-2027/scoreboard.md) |
| [`model-court/`](model-court/README.md) | Did each clue actually predict what followed? | Shadow: proposes weights, changes nothing |
| [`bands/`](bands/README.md) | Where on the 1–100 scale does history show an edge? | Shadow: shown in each reading's panel |
| [`fetch-archive/`](fetch-archive/README.md) | What did each input file say on a given day, and which sources rewrote their past? | Daily index of every version (bytes stay in git); point-in-time reads for back-tests |
| [`price-audit/`](price-audit/README.md) | Does every price history the engines read agree with a second, independent source, month by month? | Daily check; flags for review, never blocks the build |
| [`score-ranges/`](score-ranges/README.md) | How much would each score move if its cheap/rich lines and weights were set a little differently? | Shadow: shown in each reading's panel, refreshed daily |
| [`backtest/`](backtest/README.md) | Do all 13 engines pass the same walk-forward back-test, and which cannot be tested yet? | Report card, refreshed daily; in-sample for the 5 testable engines |
| [`challengers/`](challengers/README.md) | Would a slimmer engine, kept only on clues with a record, rank what followed better? | Shadow: back-test, panel line and a forward contest ledger |
| [`alerts/`](alerts/replay.md) | Would the new alert rule have sent fewer false alarms? | One-off study (adopted) |
| [`provenance/`](provenance/audit.md) | Does every input have a source, and do second sources agree? | Live: rewritten on every refresh |
| [`official-feeds/`](official-feeds/shadow.md) | What if official feeds replaced hand research for the Nifty 50? | Shadow: switch is off |
| [`paper-portfolio/`](paper-portfolio/README.md) | Would following the bands have paid, after costs and tax? | Report: live record from January 2027 |
| [`independent-bets/`](independent-bets/README.md) | How many independent bets does the board hold? Which shocks flip bands? | Report |
| [`creators/`](creators/README.md) | How did YouTube and writer calls turn out? | Report: updated daily |
| [`india-economy/`](india-economy/README.md) | How strong is the Indian economy, quarter by quarter? | Report: separate 0–100 scale |
| [`sector-valuation-window/`](sector-valuation-window/README.md) | Should sector valuations use 5 years or the whole history? | One-off study |
| `market-cap-rotation/` | Does a large/mid/small rotation rule work? | Study behind the live "Market cap" view |
| `board-lab/` | Ten Lab ideas, tested before they were built | Study behind the Lab tab |
| `safe-haven/` | Do gold and G-secs protect a portfolio in crashes? | One-off study |

Scripts for the one-off studies are in [`scripts/research/`](../scripts/research/).
