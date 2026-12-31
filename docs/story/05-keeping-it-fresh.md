# 5. Keeping it fresh

*The Entry/Exit Board story, chapter 5 of 9.*

**How does it stay up to date?**

Some clues change every second, like prices. Others change once a month or once a quarter, like company profits, interest rates and house prices. So the board has two rhythms.

| Rhythm | What happens | What it produces |
|---|---|---|
| **Monthly check-up** (3rd of each month) | The slow clues are researched and updated, and every engine is re-run | The **official** score |
| **Daily peek** (07:00 IST) | Today's prices are fetched and plugged into the month's inputs | An **"At today's prices"** score, which never replaces the official one |

Think of the official score as your report card, and the daily one as a surprise quiz: a useful hint, but not the grade.

```mermaid
flowchart LR
  S["Public sources<br/>NSE, RBI, AMFI, Yahoo, World Bank"] --> M["Monthly check-up<br/>researched inputs"]
  S --> D["Daily run, 07:00 IST<br/>latest prices"]
  M --> E["13 engines<br/>models/*_oscillator.py"]
  D --> E
  E --> C{"Sanity check<br/>sources, 1-100, dates"}
  C -- passes --> J["data/signals.json"]
  C -- fails --> X["Nothing published"]
  J --> B["The board website"]
  J --> A["Band alerts"]
  J --> N["Monthly summary note"]
```

**Alerts that don't cry wolf.** When a reading moves into a new band, the board can send a message. A score that wobbles from 19.8 to 20.2 shouldn't set off an alarm, though. So a change only counts once the score is **3 points past the line and has stayed there on 3 separate days**. A move into Strong buy or Exit is sent at once; every other change goes into a weekly digest.

**Every change says why.** Each alert and each reading lists the three clues that moved it most, so you can see whether a score changed because of the price or because of something else.

**Before publishing, a sanity check.** If readings vanish, a score leaves 1–100 or a date goes backwards, the daily run stops and publishes nothing.

> **Remember:** an official score once a month, a peek every day, and an alarm only when a change is real.

---

[← The map](04-the-map.md) · [All chapters](README.md) · [Glossary](../glossary.md) · [Can we trust it? →](06-can-we-trust-it.md)
