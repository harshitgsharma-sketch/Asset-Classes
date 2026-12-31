# 6. Can we trust it?

*The Entry/Exit Board story, chapter 6 of 9.*

**How do we know it isn't just guessing?**

We don't know for sure yet, and the board is honest about that ([chapter 8](08-what-we-dont-know.md)). What it does have is a set of habits that catch its own mistakes.

| Habit | What it does | Where it lives |
|---|---|---|
| **Every number has a source** | Every input has a recorded source: a website, a publisher and a date. If a scored input has none, the board refuses to publish. Where a second source exists (RBI, NSE, AMFI, NSDL), disagreements are listed. | `models/provenance/`, `research/provenance/audit.md` |
| **Answer-key tests** | Frozen inputs with known correct scores for all 13 engines. If a code change moves a score by accident, the tests fail. | `tests/` |
| **Write guesses down** | Every month the headline readings are frozen in a **forecast ledger** that can't be edited afterwards, then graded 12 and 36 months later. | `data/forecast-ledger.json` |
| **Put each clue on trial** | The **model court** checks whether each clue actually predicted the returns that followed, using methods that guard against luck. | `research/model-court/` |
| **Check the bands themselves** | Where on the 1–100 scale did the history actually show an edge? | `research/bands/` |
| **Play with toy money** | A **paper portfolio** follows the Nifty 50 and gold bands with real fund costs and Indian tax, against three simple benchmarks. | `research/paper-portfolio/` |
| **Grade the experts** | Dated buy or sell views from YouTube channels and writers are graded at 6, 12 and 36 months. | `research/creators/` |

One more rule: **tests run on the side first**. New ideas are run in **shadow**, which means they're calculated and shown but don't change any live score until they've earned it. Nothing moves a live score silently.

> **Remember:** the board is built to catch its own mistakes, and it shows you the results, good or bad.

---

[← Keeping it fresh](05-keeping-it-fresh.md) · [All chapters](README.md) · [Glossary](../glossary.md) · [Where the ideas come from →](07-where-ideas-come-from.md)
