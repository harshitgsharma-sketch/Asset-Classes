# Making the Entry/Exit Board easy to understand: a storytelling review

*Review date: 31 Dec 2026. Scope: the public repo (README, `models/`, `knowledge/`, `research/`, `scripts/`, the site). `private/` was not reviewed.*

> **Status (31 Dec 2026):** done: 11 (site card), 12 (trust stages in the [model index](../models/asset-mgmt-index.md#how-much-to-trust-each-engine)), 15 (plain opening line in the monthly summary), 1 (README), 2–4 (dead paths, counts, model index), 5 ([glossary](glossary.md)), 6 ([the story](story/README.md)), 7 (plain labels in [how it works](how-it-works.md)), 8 (READMEs for `data/`, `scripts/`, `research/`), 9 (flow diagram), 10 (Nifty IT worked example in [chapter 3](story/03-the-clues.md)). Done too: 13 (a model card at the top of every engine's design doc). Still open: 14 (folder regrouping, deliberately deferred: the daily workflow references these paths).

---

## 1. The short verdict

The repo has a great story, but it is told backwards.

A reader today meets the **machinery first**: 12 (actually 13) oscillators, GitHub Actions, provisional scores, provenance ledgers, model courts and "group A/C/D upgrades". The **question** the project answers, and the **answer** it gives this month, are buried or missing. Everything is accurate, honest and carefully caveated. It is written for the person who built it, not for someone meeting it for the first time.

The fix is not to write less. It is to **reorder** so that a reader goes *question → idea → how it works → can I trust it → what it says today*, and to move the engine-room detail one click deeper.

---

## 2. What a newcomer meets today

I read the repo the way a stranger would: README first, then whatever it points to.

| # | Where | What happens to the reader | Why it hurts |
|---|---|---|---|
| 1 | README, line 3 | "A one-page dashboard over 12 entry/exit oscillators for an INR investor with a holding period of 5 years or less." | Four undefined terms in the first sentence: *entry/exit*, *oscillator*, *INR investor*, *holding period*. A 10-year-old (and most adults) stops here. |
| 2 | README, first section | The first heading is "How it stays current": cron times, JSON files, a sanity-check script. | The reader learns *when it updates* before learning *what it is*. |
| 3 | README, middle | "Trust checks (board upgrades, group A)", "Model court and evidence bands (group C; shadow only)", "group D". | Labels from the backlog. Nobody outside knows what group A is, or what "shadow" means. |
| 4 | Counts | README says **12** oscillators; `models/` has **13** engine files; the site shows **599** readings; the model index lists **6** models. | Mismatched numbers make careful readers distrust everything else. |
| 5 | `models/asset-mgmt-index.md` ("read first") | Points to `claude/gold-run-procedure.md` and similar. That folder doesn't exist. | **79 dead path references across 20 docs.** The "read first" page leads nowhere. |
| 6 | `models/` | 126 files in one flat folder: engines, inputs, logs, charts, configs and design docs for every asset, mixed together. | No way to see "one model = one story" at a glance. |
| 7 | `research/` (13 folders), `scripts/` (33 files), `data/` (13 files) | No README in `research/`, `scripts/` or `data/`. | The reader can't tell which parts are live, which are experiments, and which only feed the site. |
| 8 | Vocabulary | *anchors, bands, buckets, veto, provisional, shadow, coverage, BEER, CAPE, TRI, REER, parabolic, path-risk*: none is defined in one place. | There's no glossary. Every doc assumes you have read every other doc. |
| 9 | The site | Opens on a dense Snapshot with a 1–100 legend. No "how to read this board" moment. | The best page (a ranked list of what's cheap and what's expensive) needs one sentence of setup. |

### What already works (keep it)

- **The monthly summary** (`knowledge/monthly-summary-2026-12.md`) is the clearest thing in the repo: an "In one line" summary, then Add/Trim/Neutral, then what changed and *why*. It is already a story. Lead with it.
- **The knowledge triage** (`knowledge/README.md`): four plain tests for whether an idea gets onto the board. It's the best explanation of the project's discipline. Promote it.
- **Honesty is everywhere.** "Not investment advice", "reconstructed, so a sanity check only", "indicative, no back-test". This is the project's strongest trait. Turn it into a chapter of its own ("What we don't know yet") instead of scattering it through the README.
- **One scale for everything** (1 = cheap, 100 = rich, six bands) is a gift for storytelling. A child can understand a thermometer.

---

## 3. The story we should tell

A good explainer lets the reader reach the conclusion on their own. Here is the sequence. Each chapter answers one question and sets up the next one.

### Chapter 1: The question
**"When should I buy, and when should I sell?"**

> Mangoes cost a lot in March and very little in June. If you love mangoes, you buy more in June. Investments are like that too: gold, shares, houses and bonds all have "seasons" when they are cheap and seasons when they are expensive. The hard part is that nobody puts up a sign saying "on sale".

*Reader takeaway:* buying cheap and selling dear is the whole game, and the hard part is telling which is which.

### Chapter 2: The thermometer
**"What if every investment had a price thermometer?"**

> This board gives every investment a number from 1 to 100.
> **1 means "on sale"**, so it's a good time to buy. **100 means "very expensive"**, so it's a good time to sell some.
> In between there are six colour zones: Strong buy, Buy, Accumulate, Hold, Trim, Exit.

*Reader takeaway:* one number, one scale, the same for gold, Bitcoin or a Mumbai flat. This is the board's central idea. Show the colour bar here, before anything else.

### Chapter 3: How the thermometer reads the temperature
**"How do you get one number from a messy world?"**

> A doctor doesn't use one test. They check your temperature, your pulse and your breathing, and some tests count more than others. The board does the same. For each investment it looks at many clues and asks three questions:
> 1. **Is it on sale?** (Valuation: is the price high compared with what it earns or has been worth before?)
> 2. **Which way is the crowd running?** (Timing: are prices, interest rates and money flows helping or hurting?)
> 3. **Is the weather safe?** (Filter: are there warning signs, like a falling knife or a frenzy?)
> Each clue gets a score, important clues count more, and they add up to the one number.

*Reader takeaway:* the number isn't magic. It's a weighted average of clues you could check yourself. (Link here to one model's design doc, for example Nifty 50's 40 clues, as the "open the hood" door.)

### Chapter 4: The map
**"What does the board measure?"**

> Seven rooms: Indian shares, world markets, commodities (gold, oil, metals), crypto, bonds and savings, real estate, plus a snapshot room that sums them all up. About 600 readings in all, from the whole Nifty 50 down to single companies.

*Reader takeaway:* the map of the site, in the order of its tabs. This is where the 13 engines belong: as a table of "which engine fills which room", not as the README's opening line.

### Chapter 5: Keeping it fresh
**"How does it stay up to date?"**

> Once a month there's a careful check-up: someone researches the slow clues (company earnings, interest rates, house prices) and the board sets the **official** score.
> Every morning there's a quick peek: today's prices are plugged in for a **"today's prices"** score. The quick peek never overwrites the official one.
> If something jumps into "Strong buy" or "Exit" and stays there for 3 days, the board sends an alert. Small wobbles are ignored.

*Reader takeaway:* monthly report card versus daily quiz. Today's "How it stays current" section is the reference material for this chapter.

### Chapter 6: Can we trust it?
**"How do we know it isn't just guessing?"**

> Four habits keep it honest:
> - **Every clue has a source.** If a number has no source, the board refuses to publish.
> - **Tests.** If a code change moves a score by accident, the tests catch it.
> - **Write predictions down and check them later.** Every month the board freezes its readings in a ledger and grades itself after 1 and 3 years.
> - **Put each clue on trial.** The "model court" checks whether each clue actually predicted what happened next.

*Reader takeaway:* the board is built to catch its own mistakes. Provenance, golden tests, the forecast ledger and the model court all belong here, under plain names. Retire "group A/C/D".

### Chapter 7: Where the ideas come from
**"Who taught the board what to look for?"**

> Every week a video, article or book becomes a note. Each idea in it must pass four tests before it can change a score: Can we measure it? Does it help decide buy or sell? Is it new? Can we build it simply? Most ideas stay as notes, and that's fine.

*Reader takeaway:* the Knowledge folder is the board's school. The four tests show it doesn't just follow whatever YouTube says.

### Chapter 8: What we don't know yet
**"Where could it be wrong?"**

> - The "cheap" and "rich" lines are informed judgment, not proven facts.
> - Most history before Nov 2026 was rebuilt afterwards, so it's a sanity check, not proof.
> - Several engines (sectors, global, asset classes, real assets) are new, with about one month of scores and no back-test. They're marked *indicative*.
> - The real test is the live track record, which needs a year or more.

*Reader takeaway:* a confident tool that's honest about its limits. Put all the caveats in this one chapter and link to it everywhere else.

### Chapter 9: What it says today (the conclusion)
**"So what should I notice right now?"**

> December 2026: the market mood is 34/100, which is *fearful*. The cheapest things include iron ore, Bitcoin, Indian IT shares and short-term debt. The most expensive include US shares and Indian small caps. Even for cheap things, the board often says *buy in stages*, not all at once.

*Reader takeaway, the conclusion the reader reaches on their own:*
> **Buy more of what's on sale, slowly. Trim what's expensive. Never trust a single clue. Write your guesses down and check them later.**

This chapter should be generated each month from the monthly summary, so the story always ends on today's answer.

---

## 4. Suggestions, in priority order

### Must do (fixes that remove confusion)

1. **Rewrite the top of the README as a 30-second story.** *(Done; the old body is now [how it works](how-it-works.md).)* Keep it to six lines: the question, the thermometer, the colour bands, a link to the live board, a link to this month's summary and a "Start here" link. Move everything from "How it stays current" down into a new `docs/how-it-works.md`. (There's a draft below.)
2. **Fix the dead `claude/` paths.** 79 references across 20 docs point to a folder that doesn't exist; they should point to `models/`. This is a find-and-replace job, but check `asset-mgmt-index.md` by hand, because it's the "read first" page.
3. **Use one set of counts everywhere.** Engines (13), rooms (7 tabs), readings (~600). Say them once in the README and let the site compute the live reading count.
4. **Bring the model index up to date.** `models/asset-mgmt-index.md` lists 6 models. Add Bitcoin, altcoins, commodities, fixed income, carry, factors and stocks, so it really is the map.
5. **Add `docs/glossary.md`.** *(Done: [glossary](glossary.md).)* About 30 terms, each with a one-line plain meaning and a kid version where it helps. For example: *Oscillator: a score that swings between cheap and expensive, like a pendulum.* *Anchor: the price we call "very cheap" or "very expensive" for one clue.* *Provisional: today's-prices estimate, not official.* *Shadow: tested on the side, doesn't change scores yet.*

### Should do (makes the story flow)

6. **Create `docs/story/` with the nine chapters above**, one short page each, with "next chapter" links at the bottom of every page. The README's "Start here" points to chapter 1.
7. **Replace internal labels with plain names.** "Board upgrades, group A" becomes "Keeping it honest". "Group C" becomes "Testing each clue". "Group D" becomes "Practice portfolio and grading the experts". Say what "shadow" means the first time it appears.
8. **Add a five-line README to each of `data/`, `scripts/` and `research/`.** Each should say what lives there, whether it's live, experimental or feeds the site, and where to start. For `research/`, add a table with one row per folder and a status of *live / shadow / one-off study*.
9. **Draw one picture.** Public sources go to the monthly and daily runs, then to the 13 engines, then to `signals.json`, then to the board, and then out to alerts and the monthly summary. Put it in chapter 5 and in `docs/how-it-works.md`. A Mermaid diagram renders on GitHub with no extra tools.
10. **Walk through one worked example end to end.** Follow Nifty IT (27.1, Buy) through its clues, their weights, the three buckets, the score, the band and the advice ("Strongest buy: add + overweight"). One concrete journey teaches more than ten pages of method.

### Nice to have (polish)

11. **Add a "How to read this board" card on the site**, shown on the first visit and dismissible, with three lines: the thermometer, the colours, and "start with the cheapest and most expensive lists".
12. **Add a trust ladder badge on every model**, for example: 🟢 back-tested · 🟡 indicative (judgment anchors, short history) · ⚪ shadow / experimental. Show it on the site and at the top of each design doc, so Chapter 8's caveats travel with each reading.
13. **Give every model one "model card" page** with the same headings: *What question does it answer? What clues does it use? How much can you trust it? What does it say now?* This could be the first section of each `*-model-design.md`.
14. **Group the files in `models/` by model.** For example, `models/gold/` would hold the engine, inputs, log, design and procedure. This is a bigger change because scripts and the workflow reference these paths, so do it last and only if the flat folder keeps causing confusion.
15. **Open each monthly summary with a story line.** Add one plain sentence before "In one line", for example: "This month most things are fairly priced; the market feels nervous, which is often when bargains appear."

---

## 5. Proposed reading path

```
README.md                  30-second story + "Start here"
  └─ docs/story/01-the-question.md
       → 02-the-thermometer → 03-the-clues → 04-the-map
       → 05-keeping-it-fresh → 06-can-we-trust-it
       → 07-where-ideas-come-from → 08-what-we-dont-know
       → 09-what-it-says-today   (links to the latest monthly summary)
  └─ docs/glossary.md        (linked from every page)
  └─ docs/how-it-works.md    (today's README body: schedules, scripts, checks)
  └─ models/asset-mgmt-index.md   (the full engine map, for builders)
```

There are three kinds of reader, and each gets a door:
- **Curious reader (or a 10-year-old):** README, then chapters 1–4 and 9.
- **Investor who wants to trust it:** add chapters 5–8 and the glossary.
- **Builder:** `how-it-works.md`, the model index and the design docs.

---

## 6. Draft README opener (ready to use)

> # Entry/Exit Board
>
> **Is it a good time to buy, or a good time to sell?**
> This board gives about 600 investments (Indian and world shares, gold, oil, Bitcoin, bonds and homes) a score from **1 to 100**, like a price thermometer.
>
> 🟢 **1–35: on sale**, a good time to buy (slowly) · ⚪ **36–65: fair**, hold · 🔴 **66–100: pricey**, a good time to trim
>
> Each score is built from many public clues (is it cheap compared with its earnings? which way are rates and money moving? are there warning signs?), checked monthly and peeked at daily.
>
> **👉 [See the live board](https://harshitgsharma-sketch.github.io/Asset-Classes/) · [This month in one page](../knowledge/monthly-summary-2026-12.md) · [Start here: the story in 9 short chapters](story/01-the-question.md)**
>
> *Not investment advice. The "cheap" and "pricey" lines are informed judgment, and the board grades itself in public so you can see how often it's right.*

---

## 7. Suggested order of work

1. Fix the dead paths and the counts (suggestions 2–4). It's quick and removes the trust problems.
2. Write the glossary (5), because the chapters rely on it.
3. Rewrite the README opener and move the old body into `docs/how-it-works.md` (1).
4. Write the nine chapters (6), reusing text from the README, the knowledge README and the latest monthly summary.
5. Add the picture and the worked example (9, 10).
6. Polish the site and the model cards (11–13).
