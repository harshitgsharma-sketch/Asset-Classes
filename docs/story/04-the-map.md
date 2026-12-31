# 4. The map

*The Entry/Exit Board story, chapter 4 of 9.*

**What does the board measure?**

About 600 readings, arranged in rooms. About 140 of them are headline readings, which the top of the page counts; the rest are Indian stocks in the screener on the Indian equities tab. Each room is a tab on the [live board](https://harshitgsharma-sketch.github.io/Asset-Classes/).

| Room (tab) | What's inside | Readings |
|---|---|---|
| **Snapshot** | The summary: the cheapest and priciest readings, what changed, the market mood, the Indian economy, and tests of the scale | n/a |
| **Indian equities** | The Nifty 50, 20 sector and size indices, 10 factor indices, about 500 stocks | ~530 |
| **International** | 23 stock markets around the world, plus a world index | 24 |
| **Commodities** | Gold, silver, Brent oil, copper, aluminium, zinc, iron ore, natural gas | 8 |
| **Crypto** | Bitcoin, Ethereum, XRP, BNB, Solana | 5 |
| **Fixed income** | Seven kinds of bonds and deposits, from cash to long government bonds, plus low-risk "carry" ideas | 9 |
| **Real estate** | 12 listed property and infrastructure trusts (REITs and InvITs), housing in 9 cities, and a rent-vs-buy calculator | 21 |

Behind the rooms are **13 engines**, one for each family of investments. Each engine is a Python program in [`models/`](../../models/asset-mgmt-index.md) with its own clues, weights and design notes. They all use the same 1–100 scale and the same six bands, which is what makes the rooms comparable. The model index also says [how much to trust each engine](../../models/asset-mgmt-index.md#how-much-to-trust-each-engine).

One engine, **asset classes**, sits above the others. It borrows their valuation readings to answer the big question: *if I have new money today, is it better in Indian shares, world shares, gold, bonds or property?*

> **Remember:** seven rooms, 13 engines, one scale. Start with the Snapshot, then open the room you care about.

---

[← The clues](03-the-clues.md) · [All chapters](README.md) · [Glossary](../glossary.md) · [Keeping it fresh →](05-keeping-it-fresh.md)
