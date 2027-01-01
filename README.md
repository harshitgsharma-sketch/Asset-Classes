# Entry/Exit Board

> **Part 3 of 6 · [Is it actually true?](https://github.com/harshitgsharma-sketch)**, a series that tests popular beliefs with public data. ← [Time-Cycles](https://github.com/harshitgsharma-sketch/Time-Cycles) · [Automobiles](https://github.com/harshitgsharma-sketch/Automobiles) →

**Is it a good time to buy, or a good time to sell?**

Mangoes are expensive in March and cheap in June, and most investments have seasons like that too. The hard part is that nobody puts up a sign saying "on sale". This board tries to be that sign.

It gives about 600 investments a score from **1 to 100**, like a price thermometer. They include Indian and world shares, gold, oil, Bitcoin, bonds and homes. About 140 are headline readings on the board; the rest are Indian stocks in its stock screener.

| Score | Band | What it suggests |
|---|---|---|
| 🟢 1–20 | Strong buy | Very cheap: add, ideally in stages |
| 🟢 21–35 | Buy | Cheap: add |
| 🟡 36–50 | Accumulate | A bit cheap: add a little at a time |
| ⚪ 51–65 | Hold | Fair: keep what you have |
| 🟠 66–80 | Trim | Pricey: sell a small part |
| 🔴 81–100 | Exit | Very pricey: take money out |

Each score is built from many public clues, grouped into three questions:
1. **Is it on sale?** Is the price high compared with what it earns, or what it's been worth before?
2. **Which way is the crowd running?** Are prices, interest rates and money flows helping or hurting?
3. **Is the weather safe?** Are there warning signs in the wider economy?

The clues are checked carefully once a month and peeked at every day.

**👉 [See the live board](https://harshitgsharma-sketch.github.io/Asset-Classes/)** · **[Start here: the story in 9 short chapters](docs/story/README.md)** · [This month in one page](knowledge/README.md#board-reviews-and-summaries) · [Glossary](docs/glossary.md) · [How it works](docs/how-it-works.md)

## Can you trust it?

Not blindly, and the board says so itself.
- **Every number has a source.** If one doesn't, the board refuses to publish.
- **It writes its guesses down.** Each month's readings are frozen and graded 1 and 3 years later.
- **Each clue is put on trial.** Clues that failed to predict what happened next are flagged.
- **Its 2027 test was fixed in advance.** On 31 Dec 2026 the rules were frozen with a hash, and five claims were written down with their pass and fail lines. A [monthly scoreboard](research/preregistration-2027/scoreboard.md) compares the board with doing nothing. [The pre-registration](research/preregistration-2027/README.md)
- **But it is young.** The "cheap" and "pricey" lines are informed judgment. Score history before Nov 2026 was rebuilt after the fact. Several models are marked *indicative*: they have a short history and no back-test yet.

*Not investment advice.*

## What's in this repo

| Folder | What lives there |
|---|---|
| `index.html`, `js/` (nine ordered scripts), `lab.js`, `playbook.js` | The website (GitHub Pages, from `main`); browser tests in `tests/browser/` |
| `models/` | The 13 scoring engines, their monthly inputs, score logs and design docs. Start with [the model index](models/asset-mgmt-index.md). |
| `data/` | What the site reads: every reading, prices and freshness, rebuilt daily |
| `scripts/` | Fetching prices, building the site's data, alerts and checks |
| `knowledge/` | Notes from videos, articles and books, and the rules for which ideas get into the board ([start here](knowledge/README.md)) |
| `research/` | Back-tests and experiments. Most are shadow only and don't change a score. |
| `tests/` | Checks that scores don't change by accident |
| `docs/` | The [story](docs/story/README.md), the [glossary](docs/glossary.md), [how it works](docs/how-it-works.md) and the [readability review](docs/readability-review.md) |

To run it yourself, see [Run locally](docs/how-it-works.md#run-locally).
