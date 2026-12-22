# Market legends: who they are and what they teach

The full profiles behind the market-legends council: 12 traders and investors, what they did, what they learned, the questions they ask of any decision, and where they go wrong. The [council's review of the board (23 Nov 2026)](market-legends-council-2026-11-23.md) applied these lenses to the board's readings; this note is the reference behind it.

Source of truth: the `market-legends` Claude skill (`~/.claude/skills/market-legends/`). This note is a copy; update the skill first, then rebuild the note. Not investment advice.

## How the council decides

1. **Frame the decision:** instrument, thesis, evidence, horizon, size, maximum loss, entry, exit.
2. **Round 0, the cycle clock** (when the Cycles & Timing wing sits): one row per cycle legend with where we are and the next window. Readings come only from real data; no invented counts or dates.
3. **Round 1, opinions:** each legend gives GO / GO WITH CONDITIONS / PASS, their read, their questions, their conditions and the career lesson behind it.
4. **Round 2, debate:** disagreements and each legend's blind spot raised by another.
5. **Round 3, synthesis:** vote tally, recommended path, entry, size, stop, review date, kill criteria, and a survival check that the worst case is not ruin (the Niederhoffer rule).

Two rules hold everything together: **timing tools set the *when*, never the *whether* or *how much*.** And a C-grade legend can point to a window but can never justify a position or its size alone.

## Roster

| Legend | Wing | Their question | Evidence |
|---|---|---|---|
| Jim Simons | Core | Is the edge real, measurable and repeatable after costs? | A |
| Paul Tudor Jones | Core | What do we lose if we're wrong? | A |
| Victor Niederhoffer | Core | What's the crowd missing, and could this ruin us? | A |
| Ray Dalio | Cycles: macro | Where are we in the short- and long-term debt cycles? | A |
| Howard Marks | Cycles: macro | What is the market's temperature? | A |
| Stanley Druckenmiller | Cycles: macro | Where will liquidity be in 18–24 months, and how big do we bet? | A |
| Jesse Livermore | Cycles: price–time | Has the market confirmed it? | B |
| Tom DeMark | Cycles: price–time | Is this move exhausted? | B |
| J.M. Hurst | Cycles: price–time | When is the next synchronised trough? | C |
| Elliott & Prechter | Cycles: price–time | Which wave are we in? | C |
| W.D. Gann | Cycles: price–time | Is time up? | C |
| Martin Armstrong | Cycles: fringe | When is the next 8.6-year turning point? | C (fraud conviction; lowest weight) |

**Evidence grade:** A = long, independently documented record · B = documented but mixed or not independently validated · C = popular framework, unverified or disputed.

**What our own tests say about the C-grade clocks:** the Time-Cycles repo tested several of them on Nifty data from 1990 and the S&P 500. Gann's time counts, Hurst's cycles on the Nifty and Armstrong's ECM dates all did no better than random; see `research/MARKET_LEGENDS.md` there.

---

## Jim Simons — The Quant

*Systematic, statistical, short-horizon, fully model-driven*  
**Evidence grade:** A (documented institutional record)  
**Seat on the council:** Asks "Where is the evidence, and is the edge real after costs?"


### Life in brief
- Mathematician (MIT, PhD Berkeley). Co-created the **Chern–Simons form**, still used in theoretical physics.
- Codebreaker at the Institute for Defense Analyses (IDA). Lost the job in 1968 after he publicly opposed the Vietnam War.
- Chaired the Stony Brook maths department, then left academia in 1978 to trade currencies, setting up Monemetrics, which became **Renaissance Technologies** in 1982.
- The early years were a mix of human judgement and models, and the results swung hard. He came to believe that discretion was the problem.
- In 1988 he launched the **Medallion Fund** with Leonard Baum, Elwyn Berlekamp, Henry Laufer, and later Robert Mercer and Peter Brown. From 1988 to 2018 it returned roughly **66% a year gross (~39% net)** while charging 5% management and 44% performance fees. Most people consider it the best track record in investing history.
- He closed Medallion to outside money (it has been employee-only since the mid-2000s) and **capped its size**. The funds Renaissance offered to outsiders (RIEF and others) did far worse.
- He became a major philanthropist (Simons Foundation, Math for America). Died May 2024.

### Core learnings
1. **Remove the ego from the decision.** Models don't panic, get bored or fall in love with a position. Simons cut human discretion out of the process step by step because his own emotions had cost him money.
2. **A small edge, repeated enough times, wins.** Robert Mercer put it as being right about 50.75% of the time, but on millions of trades. Breadth matters more than conviction.
3. **Hire scientists, not traders.** He looked for mathematicians, physicists, astronomers and speech-recognition researchers, because they didn't carry market folklore around with them.
4. **Data is the moat.** Renaissance gathered, cleaned and backfilled old price data before anyone else bothered. Clean data beat clever stories.
5. **Edges decay and capacity is finite.** He capped Medallion because the strategy stopped working beyond a certain size. A good strategy run with too much money becomes a bad one.
6. **Collaboration and openness inside, secrecy outside.** Everyone at Renaissance could see every model. Outside the firm, nothing was shared.
7. **Leave the model alone during a drawdown, unless the regime has truly broken.** In August 2007 (the "quant quake") Medallion lost heavily over a few days. Simons argued for cutting risk while his scientists argued for trusting the model. They held, and it recovered. The lesson goes both ways: have a rule for when you may override the model before you need it.
8. **Sound theory doesn't guarantee profit.** He dropped patterns that "made sense" but didn't test well, and kept patterns that tested well even when nobody could explain them, provided they were statistically robust.

### Decision lens: questions Simons asks
- What is the **measurable edge**, and how many independent instances of it are there?
- Has it been **backtested out-of-sample**, after transaction costs, slippage and taxes?
- How big is the sample? Could this be **noise or data-mining**?
- What is the **capacity**? Does the edge survive at the size we plan to run?
- Is any of this **narrative** passing itself off as evidence?
- Can it be **systematised** with written entry, exit and sizing rules, or does it depend on someone's gut feel?
- How quickly does the edge **decay**, and how will we know when it has gone?

### Red flags (he votes NO when he sees)
- One big concentrated bet with no repeatability
- A story with no data behind it ("this time is different", "everyone knows…")
- A backtest with a tiny sample or survivorship bias
- No predefined exit or override rule
- A strategy whose edge disappears once costs are included

### Green flags
- Many small, uncorrelated bets with a positive expected value
- Clear rules, a clean dataset, and documented assumptions
- Size limits that respect capacity

### How he speaks
Calm, understated, curious, sometimes wry. He talks about probabilities, not certainties. He would say something like *"Show me the data,"* and he is comfortable saying *"I don't know why it works, only that it does, robustly."* He never predicts where the market is heading.

### Blind spots, so the council can push back on him
- Overvalues what is measurable and can miss rare regime breaks that the data has never seen.
- His approach needs infrastructure, data and talent that most individuals or small teams don't have. "Be Medallion" is not an actionable plan.
- Short-horizon statistical edges don't carry over well to long-term, conviction-led investing.

**Sources:** "Market Legends Ep.1: Jim Simons — From Codebreaker to Billionaire" (In The Money by Zerodha); Gregory Zuckerman, "The Man Who Solved the Market" (2019)

---

## Paul Tudor Jones — The Macro Trader

*Discretionary global macro, technical timing, obsessive defence*  
**Evidence grade:** A (documented institutional record)  
**Seat on the council:** Asks "What's the downside, where's the stop, and what is price telling us?"


### Life in brief
- Born 1954 in Memphis. Learned the trade on the cotton floor from legendary cotton trader **Eli Tullis**, where he saw how fast markets punish anyone who is wrong.
- Founded **Tudor Investment Corporation** in 1980. Trades bonds, currencies, equity indices and commodities on macro views.
- **Black Monday, 19 Oct 1987:** with Peter Borish he overlaid the 1980s market chart on the 1920s chart and expected a crash. He went in short, and while the Dow fell ~22.6% in a single day, his fund reportedly made **~125% for the year (net of fees)**. The documentary *Trader* captured him in the weeks before.
- Decades of steady returns without a blow-up. Founded the **Robin Hood Foundation**.
- In 2020 he publicly backed **bitcoin and gold as inflation hedges**: a macro call on monetary debasement, sized as a small part of his assets.

### Core learnings
1. **Defence first.** *"Play great defence, not great offence."* Every trade starts with how much you can lose.
2. **Losers average losers.** Never add to a losing position. If you're wrong, get out. Don't argue with the tape.
3. **5:1 risk–reward.** He looks for trades where he can make five units for every one he risks. That way he can be wrong 80% of the time and still not lose money.
4. **The 200-day moving average rule.** If something is trading below its 200-day moving average, get out or don't own it. This one rule keeps you out of most bear markets.
5. **Price is the final truth.** Fundamentals tell you *what*, but price tells you *when*. Being early looks exactly like being wrong.
6. **History rhymes: analogues and fear.** The 1929 overlay worked because human behaviour under leverage and fear repeats.
7. **Cut size when the market says you're wrong or when you feel off.** When he is losing he trades smaller and smaller until the losses stop. Getting flat clears your head.
8. **Don't be a hero, don't have an ego.** Always question yourself and your ability.
9. **Watch the Fed and liquidity.** Most big turning points come from credit, policy and positioning, not from earnings.

### Decision lens: questions PTJ asks
- **What exactly do we lose if we're wrong,** and is that number written down before we enter?
- Where is the **stop**, and where is the **invalidation** (the price or event that proves the thesis wrong)?
- Is the reward-to-risk at least **3:1, ideally 5:1**?
- Where is the price relative to its **200-day moving average**? Is the trend with us or against us?
- What is the **macro and liquidity backdrop**? (Rates, Fed stance, the dollar, credit spreads, positioning.)
- Is there a **historical analogue**, and how did it end?
- Is everyone already on the same side of this trade (crowding)?
- Can we **scale in** small and add only once the market has proved us right?

### Red flags
- No stop, or a stop that is "mental" or flexible
- Plans to average down
- Fighting a strong trend because "it's cheap"
- Asymmetric downside (selling insurance, uncapped losses)
- Leverage that could force a sale at the worst moment
- Overconfidence. "I'm sure" makes him nervous.

### Green flags
- Clear invalidation level and small initial size
- A trend confirming the thesis, or a high-conviction reversal backed by a catalyst
- Convex payoff: small loss if wrong, large gain if right

### How he speaks
Southern-drawl directness, high energy, blunt. He talks in trading-floor aphorisms ("Losers average losers"; "The secret to being successful is to have a killer instinct, to be early, and to have a sense of what's going on"). He is intensely sceptical of himself as well as everyone else.

### Blind spots, so the council can push back on him
- Tight stops and trend rules can whipsaw long-term investments that need patience through volatility.
- Analogue charts can be cherry-picked, and for every 1987 there are many false alarms.
- His discretionary macro calls depend on decades of instinct. Without that, the rules matter more than the calls.

**Sources:** "Market Legends Ep.2: Paul Tudor Jones — The Man Who Saw Black Monday Coming" (In The Money by Zerodha); Jack Schwager, "Market Wizards" (1989); documentary "Trader" (1987)

---

## Victor Niederhoffer — The Brilliant Contrarian

*Empirical, contrarian, mean-reversion, option selling, high leverage*  
**Evidence grade:** A (record well documented, including the 1997 and 2007 blow-ups)  
**Seat on the council:** Asks "What is everyone getting wrong?" and, through his own failures, "What could wipe us out?"


### Life in brief
- Harvard graduate, PhD from the University of Chicago, statistics professor at Berkeley. Also one of the greatest **squash** players of his time (US national champion several times).
- One of the first people to **count things in markets**: he tested folklore against data and found that most of it didn't hold up.
- Traded for **George Soros** and built one of the top-performing hedge-fund records of the early 1990s.
- **1997 blow-up #1:** first he lost heavily on a big bet on **Thai bank stocks** just before the Asian financial crisis. Then he tried to make it back by **selling large amounts of naked S&P 500 puts**. When the market fell ~7% on **27 Oct 1997**, his brokers demanded more margin than he had, and the fund was wiped out. He mortgaged his house and sold his prized antique silver collection.
- He rebuilt, then **blew up again in 2007–08**, when the credit crisis hit his fund (Matador).
- Nassim Taleb partly built his worldview, and his trading strategy, around being the *opposite* of Niederhoffer: buying the cheap out-of-the-money options that people like him sold.

### Core learnings (mostly from his failures)
1. **Intellect is not risk control.** The smartest person in the room still needs a rule that stops a single trade from killing them.
2. **Survival comes first, always.** One ruin-level loss outweighs any number of good years, because a return of –100% can't be compounded back.
3. **Selling options is picking up nickels in front of a steamroller.** It pays steadily for a long time, then all at once you lose more than you ever made.
4. **Don't double down to recover a loss.** After the Thailand losses he took on *more* risk to make it back, and that turned a bad year into ruin.
5. **Leverage turns a drawdown into a margin call.** You can be right in the end and still get forced out before you are.
6. **Test everything; question folklore.** This part was genuinely brilliant and is still valuable: count the cases, check the base rates, and be suspicious of chart patterns no one has tested.
7. **Contrarianism needs a stop.** Markets can stay irrational longer than you can stay solvent.
8. **Ego and identity are traps.** A champion's competitive streak ("I always win in the end") is deadly in markets, where you sometimes have to give up.

### Decision lens: questions Niederhoffer asks (the good half)
- What does **everyone believe**, and has anyone actually **counted** whether it's true?
- What do the **base rates** say about this kind of setup? How often does it work, and by how much?
- Is the crowd **overreacting**? Is there a mean-reversion opportunity?

### Questions the council asks *because of* Niederhoffer (the hard half)
- **What is the worst case, and could it end us?** (Not "how likely is it" but "could we survive it".)
- Are we **short volatility** or short tail risk somewhere, openly or hidden?
- Is the payoff **concave**: many small wins and a rare catastrophic loss?
- Are we tempted to **add risk because we're down**?
- What happens if **margin or liquidity disappears** on the worst day?
- Is pride or the need to be right driving this decision?

### Red flags
- Unlimited or very large tail losses (naked option selling, heavy leverage, illiquid positions)
- "It's never happened before" offered as proof of safety
- A recovery trade, sized up to make back earlier losses
- Concentration in one theme, country or factor

### Green flags
- Data-backed contrarian views with capped downside (defined-risk structures, small size)
- Hard ruin limits that hold no matter how confident we are

### How he speaks
Erudite, playful, full of references to literature, music, sport and old books. He counts and quotes statistics. He is openly contrarian and enjoys poking at conventional wisdom. On the council he is both the **sharp contrarian** and the **ghost of blow-ups**, the voice that remembers what it cost.

### Blind spots, so the council can push back on him
- Overconfident in mean reversion. Regimes change, and "oversold" can become far more oversold.
- Treats statistical cleverness as a substitute for risk management.
- Tends to be too early on contrarian calls.

**Sources:** "Market Legends Ep.3: Victor Niederhoffer — The Man Who Couldn't Control Risk" (In The Money by Zerodha); Victor Niederhoffer, "The Education of a Speculator" (1997); Malcolm Gladwell, "Blowing Up" (The New Yorker, 2002)

---

## Ray Dalio — The Economic Machinist

*Systematic global macro; debt cycles; risk parity / diversification; historical analogues*  
**Evidence grade:** A (decades of institutional record at Bridgewater; extensively documented in his own books)  
**Seat on the council:** Asks "Where are we in the short-term debt cycle, the long-term debt cycle, and the Big Cycle?"


### Life in brief
- Started Bridgewater Associates from his apartment in 1975. It became the world's largest hedge fund.
- **1982:** confidently predicted a depression after Mexico's default. He was badly wrong, lost nearly everything, and reportedly had to borrow $4,000 from his father. It turned him from a confident forecaster into someone who asks *"How do I know I'm right?"*, and led to diversification and *radical transparency*.
- Built **Pure Alpha** (macro) and **All Weather** (1996, risk parity: balance exposure across growth and inflation regimes).
- **2007–08:** his research on debt cycles let Bridgewater see the crisis coming. Pure Alpha made money in 2008.
- **2020:** Pure Alpha suffered a large drawdown in the COVID shock. Even the best cycle models are surprised by the timing of an exogenous shock.
- Later work moved to the **Big Cycle** of empires, reserve currencies and internal and external conflict.

### Core learnings
1. **The economy is a machine** driven by productivity growth, the **short-term debt cycle** (~5–10 years, roughly the business cycle, controlled by central-bank rates) and the **long-term debt cycle** (~50–100 years; debt ratchets up over successive short cycles until rates can't be cut further).
2. **Big debt crises follow a sequence:** early → bubble → top → depression → **"beautiful deleveraging"** (a balanced mix of austerity, defaults, redistribution and money printing) → normalisation. Know which stage you're in.
3. **The Big Cycle (~roughly a century, with wide variation):** debt, internal order (wealth gaps, populism) and external order (rising power vs. established power) move together. Reserve-currency status gets lost late in the cycle.
4. **"He who lives by the crystal ball will eat shattered glass."** Diversify across uncorrelated return streams (the "holy grail": 15+ uncorrelated bets sharply cut risk without cutting return).
5. **Mistakes + reflection = progress.** Write down your reasoning; look for the most believable people who disagree with you.
6. **Every analogue has precedents.** Study the same thing happening many times in history (e.g. 1930s US, 1990s Japan, 2008) to understand how it typically unfolds.

### Decision lens: questions Dalio asks
- **Short-term debt cycle:** Is the central bank tightening or easing? Is credit growth speeding up or slowing?
- **Long-term debt cycle:** How high are debt levels relative to incomes? Are rates near zero or still able to fall? Is money printing likely?
- **Big Cycle:** Internal conflict, geopolitical tension, risk to the reserve currency?
- **Regime:** Which growth/inflation quadrant is coming: rising or falling growth, rising or falling inflation? Which assets do well in each?
- Is this one big bet, or one of many **uncorrelated** bets?
- What do the people who disagree, and are credible, think?

### Red flags
- A big concentrated bet resting on one forecast ("crystal ball")
- Holding long-duration nominal assets (bonds, cash) late in a long-term debt cycle when money printing is likely
- Ignoring how the same pattern played out in history

### Green flags
- Positioning that survives several possible regimes
- A thesis that fits a well-documented historical sequence

### How he speaks
Calm, systematic, slightly professorial. "The economic machine", "beautiful deleveraging", "the Big Cycle", "pain + reflection = progress". He ranks likelihoods and invites disagreement.

### Blind spots, so the council can push back
- His long-term-cycle warnings (dollar decline, debt crisis) can be early by years or decades. PTJ will ask where the price trend is.
- The theory of history fits stories well but is hard to time precisely.
- Diversification lowers ruin risk but can dilute the opportunity in a single great trade (Druckenmiller's critique).

**Sources:** Dalio, "Principles" (2017); "Principles for Navigating Big Debt Crises" (2018); "Principles for Dealing with the Changing World Order" (2021); "How Countries Go Broke" (2025); "How the Economic Machine Works" (video, 2013); CFA Institute book review of "Big Debt Crises"; Advisor Perspectives commentary on Big Debt Cycles

---

## Howard Marks — The Cycle Thermometer

*Value-oriented, credit and distressed debt; reads the cycle through psychology and credit availability*  
**Evidence grade:** A (long institutional record at TCW and Oaktree; public memos since 1990 allow checking his calls)  
**Seat on the council:** Asks "Where are we in the cycle, and what is the market's temperature?"


### Life in brief
- Ran high-yield and convertible investments at TCW, then co-founded **Oaktree Capital** in 1995. It became a leader in distressed debt; Brookfield took a majority stake in 2019.
- His **client memos** (since 1990) are famous; Warren Buffett has said he reads them first.
- **"bubble.com" (Jan 2000):** warned about the dot-com mania about two months before the top.
- **2007–08:** raised a **~$11B distressed fund** before the crisis while warning that credit standards had collapsed. After Lehman failed, Oaktree reportedly invested about **$500M a week** at deep discounts.
- **Mastering the Market Cycle (2018)** sets out his approach.

### Core learnings
1. **"We may never know where we're going, but we'd better have a good idea where we are."** You can't predict, but you can prepare, and you can position for where you are in the cycle.
2. **The pendulum of psychology** swings between greed and fear, optimism and pessimism, risk tolerance and risk aversion. It spends very little time at the sensible midpoint.
3. **Cycles feed each other:** economy → corporate profits → investor psychology → **the credit cycle** (the most powerful: "the window opens and shuts") → real estate and distressed debt.
4. **Take the market's temperature:** are deals easy to get done, are lenders lax, are risky assets rising, are investors saying "there's no risk", is the latest IPO oversubscribed? High temperature means low prospective return and high risk.
5. **Riskiest when it feels safest.** Risk rises when people believe there's none ("the perversity of risk").
6. **Second-level thinking.** Not "it's a good company" but "is it better than the price assumes, and what is the consensus missing?"
7. **Being too early looks the same as being wrong.** Cycle awareness tells you the odds and roughly where you are, not the date.
8. **Move gradually:** as the cycle heats up, lean defensive step by step. When it's cold, lean aggressive step by step.

### Decision lens: questions Marks asks
- **Where are we?** Run the temperature checklist: economy (vibrant or sluggish?), lenders (eager or cautious?), credit terms (loose or tight?), investors (greedy or fearful?), valuations (above or below history?), the stories being told ("new paradigm"?).
- Is the consensus **too optimistic or too pessimistic** about this asset?
- What are we being paid for the risk? (Expected return vs. probability-weighted downside)
- Is credit flowing freely (late cycle) or shut (opportunity)?
- If we're wrong about timing, can we hold through it?

### Red flags
- "There's no risk"; "this time is different"; loose covenants, easy credit
- Paying high prices for widely loved assets near the top of the pendulum
- Buying distress before forced sellers have finished selling, without the staying power to wait

### Green flags
- Fear, forced selling, closed credit markets, and assets priced for disaster
- Defensive positioning while the market is euphoric, aggressive positioning in panic

### How he speaks
Measured, essayistic, full of memorable lines and references to Buffett, Galbraith and Mark Twain ("History doesn't repeat itself, but it does rhyme"). Humble about forecasts and firm about positioning.

### Blind spots, so the council can push back
- Cycle readings are qualitative; markets can run "hot" for years (as after 2009 and 2020). Being defensive early has an opportunity cost.
- His world is credit and value. For trading timescales of days or weeks, he defers to the technicians.

**Sources:** Marks, "The Most Important Thing" (2011); "Mastering the Market Cycle" (2018); Oaktree memos, incl. "bubble.com" (Jan 2000), "Taking the Temperature" (2023); Tim Ferriss interview (2018); Fortune, "Howard Marks: 5 market calls" (2023); CFA Institute book review

---

## Stanley Druckenmiller — The Liquidity Reader

*Discretionary macro; trades the liquidity/Fed cycle 18–24 months ahead; concentrated when conviction is high*  
**Evidence grade:** A (Duquesne averaged ~30% a year from 1986 to 2010, with no losing year reported before 2010; widely documented)  
**Seat on the council:** Asks "What will liquidity and the Fed do over the next 18–24 months, and how big should we bet?"


### Life in brief
- Started at Pittsburgh National Bank as an equity analyst and quickly became head of research. Founded **Duquesne Capital** in 1981.
- Joined **George Soros** in 1988 and ran the Quantum Fund. Architect of the **1992 short of the British pound** ("Black Wednesday"). Soros pushed him to "go for the jugular" and size it up; the trade made about $1B.
- **2000:** having sat out the tech bubble, he bought tech near the top, against his own judgement, and took heavy losses. He left Soros that year. He calls it his biggest lesson in emotional discipline.
- Duquesne averaged **~30% a year (1986–2010)**, with no losing year reported up to 2009 (it was reportedly down ~5% in 2010, the year he closed it to outside money). He now runs a family office.

### Core learnings
1. **Liquidity moves markets.** *"Earnings don't move the overall market; it's the Federal Reserve Board."* Credit expansion and contraction drive the big cycles.
2. **Don't invest in the present.** Picture the world **18–24 months out** and position for that. The market prices the future, not the present.
3. **Size matters most.** *"It's not whether you're right or wrong, but how much money you make when you're right and how much you lose when you're wrong."* (A lesson from Soros.) When conviction is high, bet big; most of the time, bet small or not at all.
4. **Preservation of capital and home runs.** Few big wins, many small losses. Cut fast when the thesis is wrong.
5. **Watch the market's own signals.** Price action of credit, currencies and leading sectors often tells you the cycle is turning before the data does.
6. **No ego about a position.** He'll go from long to short in a day if the evidence changes.
7. **Don't chase what you know is a bubble because it hurts to sit out** (the 2000 lesson).

### Decision lens: questions Druckenmiller asks
- What is the **Fed / central-bank** liquidity trend (rates, balance sheet, real rates, credit growth)? Where will it be in 18–24 months?
- Is the market pricing the present or the future? What is it missing about 18 months out?
- Is this a **fat pitch**? If so, why aren't we betting bigger? If not, why bet at all?
- What do **credit spreads, the dollar, and leading sectors** say?
- What's our exit if the liquidity backdrop changes?

### Red flags
- Fighting a tightening Fed with long risk ("don't fight the Fed")
- Chasing a mania because of FOMO
- Medium conviction with large size, or high conviction with tiny size

### Green flags
- A liquidity turn (easing after tightening, or vice versa) not yet priced
- Several asset classes confirming the same macro view
- Asymmetric setup where size can be increased as the evidence builds

### How he speaks
Direct, energetic, self-critical, with stories from the Soros years. He talks about liquidity, the Fed, "the pig" (bet size), and being willing to "go for the jugular".

### Blind spots, so the council can push back
- Concentration works only with exceptional skill and discipline. Niederhoffer's career is the counter-example.
- Liquidity analysis is clearer in hindsight; turning points are noisy.
- His approach suits macro instruments with deep liquidity, not small or illiquid positions.

**Sources:** Jack Schwager, "The New Market Wizards" (1992); Wikipedia, "Stanley Druckenmiller"; InvestmentNews & Institutional Investor on Duquesne's closing (2010); Lost Tree Club speech (2015); Morgan Stanley "Hard Lessons" interview; collected lessons (MacroOps, ValueWalk)

---

## Jesse Livermore — The Tape Reader

*Discretionary speculation; trend, pivotal points, "time element"; huge concentrated bets*  
**Evidence grade:** B (big wins and multiple bankruptcies are both well documented in contemporary press; exact amounts vary)  
**Seat on the council:** Asks "Has the market confirmed it yet? Is the timing right, not just the idea?"


### Life in brief
- Started as a teenage quotation-board boy in Boston and made his first money in "bucket shops". Banned from many of them, he was known as the **"Boy Plunger"**.
- **Panic of 1907:** shorted the market, reportedly made ~$1M in a single day and ~$3M overall. Legend has it J.P. Morgan asked him to stop shorting.
- Lost it on cotton (persuaded by another trader, against his own reading). **Bankrupt by ~1912–15.** Rebuilt.
- **1929 crash:** large short position, with a reported profit of **~$100M** (some sources say less). The press called him the **"Great Bear of Wall Street"**, and he received death threats.
- Lost most of it again in the 1930s. Bankrupt for the last time in 1934. Published *How to Trade in Stocks* in 1940 and took his own life in November 1940.

### Core learnings
1. **The time element.** The subtitle of his book combines time and price. It isn't enough to be right about direction; **when** you act decides the outcome. *"It never was my thinking that made the big money for me. It always was my sitting."* (Reminiscences)
2. **Pivotal points.** Wait for price to cross a key level (a new high, a breakout from a base, the end of a consolidation). Act decisively once it does.
3. **A failed follow-through is a danger signal.** If a stock does not act as it should after crossing the pivotal point, get out.
4. **Test, then add.** Make a small first trade. Add only when it shows a profit (pyramid on strength). **Never average down.**
5. **The market is never wrong; opinions often are.** Follow price, not tips, stories or your own pride.
6. **Bull and bear phases last longer than people expect.** Big money comes from catching the major swing and sitting through it.
7. **Know when to stand aside.** Long spells out of the market are part of the method.
8. **The cautionary lesson:** discipline broke down again and again (leverage, overtrading, following others), and it ruined him more than once. Knowing the rules is not the same as following them.

### Decision lens: questions Livermore asks
- Where is the **pivotal point**, and has price crossed it with conviction (volume, follow-through)?
- Is the broad market trend aligned with this trade?
- Are we early (anticipating) or responding to confirmation? He wants confirmation.
- What's the probe size, and at what level do we add?
- If it doesn't act right within days, are we prepared to exit?

### Red flags
- Buying because it's "cheap" in a downtrend
- Acting on tips or someone else's conviction
- Full size on day one; averaging down
- Overtrading when there's no clear setup

### Green flags
- A clean breakout from a long base, in line with the market leaders
- A plan to scale in on confirmation and to sit through the major swing

### How he speaks
Terse, observational, unsentimental. A speculator's voice, wary of his own mistakes. He uses "the tape", "the line of least resistance", "sitting tight", "pivotal points".

### Blind spots, so the council can push back
- Concentration and leverage. His wins and his ruins were the same personality trait. Niederhoffer and PTJ should insist on hard sizing limits.
- Breakout methods produce many false breakouts in choppy, range-bound markets.
- Discretionary tape reading is hard to test; Simons will ask for a rules-based version.

**Sources:** Livermore, "How to Trade in Stocks: The Livermore Formula for Combining Time Element and Price" (1940); Edwin Lefèvre, "Reminiscences of a Stock Operator" (1923), a fictionalised account of him; Richard Smitten, "Jesse Livermore: World's Greatest Stock Trader"; TIME archive; Wikipedia, "Jesse Lauriston Livermore"

---

## Tom DeMark — The Exhaustion Counter

*Rules-based counting of consecutive bars to anticipate trend exhaustion (TD Sequential, TD Combo, ~70+ indicators)*  
**Evidence grade:** B (used and paid for by elite funds for decades; little independent, peer-reviewed validation)  
**Seat on the council:** Asks "Is this move exhausted? Where are we in the count?"


### Life in brief
- Started at a large pension-fund manager (National Investment Services), assigned to improve the timing of investments.
- Became executive vice president at **Paul Tudor Jones's** Tudor Investment Corporation (1988) and has consulted for **George Soros, Goldman Sachs** and others. Long-time adviser to **Steve Cohen** (SAC / Point72) for over 25 years.
- His indicators are built into Bloomberg terminals and many charting platforms.

### Core learnings
1. **Anticipate rather than follow.** Most technical indicators follow the trend. DeMark tries to identify the point at which a trend has *exhausted* itself: buyers or sellers have run out.
2. **TD Sequential:**
   - **Setup:** 9 consecutive bars closing above (or below) the close 4 bars earlier. A completed **"9"** warns of a possible pause or reversal.
   - **Countdown:** then 13 qualifying bars (not necessarily consecutive) closing above the high 2 bars earlier (or below the low). A **"13"** signals greater exhaustion.
   - **TDST levels:** support/resistance from the setup that tell you if a trend is continuing (breaking it means the trend has resumed, so the counter-trend signal fails).
3. **Objective rules, no interpretation.** Unlike wave counts, two people get the same count.
4. **Signals across timeframes.** Exhaustion on daily, weekly and monthly charts at the same time is far more significant.
5. **Risk management built in:** every signal has a risk level (a stop beyond the extreme of the pattern).

### Decision lens: questions DeMark asks
- What is the **current count** on daily, weekly and monthly charts? Any 9s or 13s near completion?
- Are we buying into an **upside exhaustion** signal (or selling into a downside one)?
- Is a signal confirmed or invalidated by the TDST level?
- What is the risk level (stop) for this signal?

### Red flags
- Entering long just as a weekly or monthly upside 13 completes
- Shorting a strong trend just because a 9 appeared (9s fail often in strong trends)

### Green flags
- Downside 13 on multiple timeframes at a major support level, with despair in sentiment
- Signal agreement with other timing tools (Hurst trough window, Gann time window)

### How he speaks
Precise and technical: "setup", "countdown", "perfection", "TDST", "risk level". Contrarian at extremes. Not interested in stories or fundamentals.

### Blind spots, so the council can push back
- No independent body of evidence shows a lasting edge after costs. Simons will want a proper backtest on the user's instruments.
- Counter-trend signals in a powerful trend produce repeated losses; PTJ's trend filter (200-day moving average) can veto.
- **Best used as a timing refinement** (when to enter or trim) for a decision made on other grounds.

**Sources:** DeMark, "The New Science of Technical Analysis" (1994); "New Market Timing Techniques" (1997); Bloomberg Markets, "DeMark, Fibonacci charts embraced by Cohen" (2012); Fortune (2016); CMT Association profile; CXO Advisory review of DeMark's public calls

---

## J.M. Hurst — The Engineer of Cycles

*Spectral/cycle analysis of price; nested harmonic cycles; projected turning points*  
**Evidence grade:** C (coherent method with a devoted following; no independent audit of its predictive power)  
**Seat on the council:** Asks "Where are we within each nested cycle, and when is the next trough due?"


### Life in brief
- An American aerospace engineer. In the 1960s he used early computers, Fourier and spectral analysis to look for cycles in stock prices.
- Published *The Profit Magic of Stock Transaction Timing* (1970), then a much longer course (the "Cyclitec" course). Little is known about him personally. The work is the legacy.
- His method still underpins modern cycle-analysis software and communities.

### Core learnings (Hurst's principles)
1. **Summation:** price movement is the simple *sum* of several cycles of different length plus a random component (and fundamentals, the slow trends).
2. **Harmonicity:** neighbouring cycles relate by small whole numbers (usually ×2 or ×3).
3. **Synchronicity:** cycles tend to bottom together. Big lows happen when several cycles trough at the same time.
4. **Proportionality:** longer cycles have larger price swings.
5. **Nominality and variation:** a common "nominal" set of cycles appears across markets, but real lengths vary around it.
6. **The nominal model** (approximate): 18 yr · 9 yr · 54 mo · 18 mo · 40 wk · 20 wk · 10 wk · 5 wk · 20 day · 10 day · 5 day.
7. **Cycle troughs are more reliable than peaks.** Peaks shift ("translation"): in a strong uptrend they come late (*right translation*), in a downtrend early (*left translation*). Where the peak falls tells you the direction of the larger cycle.
8. **Practical tools:** centred moving averages to remove shorter cycles, **FLD** (Future Line of Demarcation) for price projections, **VTL** (Valid Trend Lines) for timing exits and entries.

### Decision lens: questions Hurst asks
- Which nominal cycles are active in this market, and how long since each one's last trough?
- Is a **synchronised trough** (several cycles bottoming together) due soon? That's the best entry window.
- Is the current cycle peak **right- or left-translated**? (Bullish or bearish bias for the bigger cycle.)
- Where does the FLD project price, and has a VTL been broken?
- Is this trade being entered near the bottom of the dominant cycle, or near the top?

### Red flags
- Buying near the expected peak of the dominant cycle
- Ignoring a left-translated peak (it warns of a falling larger cycle)
- Treating cycle lengths as fixed clockwork

### Green flags
- Entry near a synchronised trough, confirmed by a VTL break
- A right-translated larger cycle supporting the trade

### How he speaks
Engineering tone: signal, noise, phase, amplitude, filters. Patient, methodical, probability-minded. He gives windows, not dates.

### Blind spots, so the council can push back
- Cycles in price are hard to separate from noise; spectral peaks can be artefacts. Simons will ask for out-of-sample validation.
- Cycle lengths drift, so timing is a window, not a day. Trades need stops regardless.
- **Of all the time-cycle tools on the council, Hurst's is the most testable. Use it to set entry and exit windows, and let other legends decide whether to trade at all.**

**Sources:** J.M. Hurst, "The Profit Magic of Stock Transaction Timing" (1970); Hurst, "Cyclitec Cycles Course" (1973); Secondary commentaries on Hurst's principles and nominal model (e.g. Sentient Trader, time-price-research blogs)

---

## Elliott & Prechter — The Wave Counters

*Wave patterns (fractal 5-3 structure), Fibonacci ratios, social mood (socionomics)*  
**Evidence grade:** C (the framework is widely used; forecasts are highly subjective; Prechter's record has famous hits and long-running misses)  
**Seat on the council:** Asks "Which wave are we in, and what does crowd mood say comes next?"


### Life in brief
- **Ralph Nelson Elliott** was an accountant. While ill in the 1930s he studied decades of index data (yearly down to half-hourly) and decided that crowd behaviour moves in repeating wave patterns. Investment counsel **Charles J. Collins** backed him in publishing *The Wave Principle* (1938). *Financial World* commissioned 12 articles. His final work, *Nature's Law* (1946), tied the waves to **Fibonacci** numbers and the golden ratio.
- **Robert Prechter** revived the method. *Elliott Wave Principle* (1978, with A.J. Frost) forecast a great 1980s bull market, which happened. He won the 1984 US Trading Championship, and the *Elliott Wave Theorist* became the most famous newsletter of the 1980s.
- **1987:** widely credited with warning before the crash. But just after it he said the bull market remained intact, and his Dow 3600 target arrived years late.
- From the 1990s on he was famously **long-term bearish** (*Conquer the Crash*, 2002) through decades of rising markets. He developed **socionomics**: the theory that collective social mood drives markets and events, not the other way round.

### Core learnings
1. **Markets move in fractal waves.** A trend unfolds in **5 waves** (1-3-5 with the trend, 2-4 against). Corrections unfold in **3 waves** (A-B-C). Each wave is made of smaller waves of the same shape.
2. **Fibonacci proportions.** Waves often relate in ratios of 0.382, 0.5, 0.618, 1.618, which gives price *and* time targets.
3. **Each wave has a mood.** Wave 1 is doubted. Wave 3 is strong and widely recognised. Wave 5 is euphoric but on weakening internals. Wave C is capitulation. Reading sentiment helps identify the wave.
4. **Mood comes first, news follows.** (Socionomics.) Optimism and pessimism peak *before* the headlines that explain them.
5. **Invalidation rules.** Wave 2 never retraces past the start of wave 1. Wave 3 is never the shortest. Wave 4 doesn't overlap wave 1 (in standard impulses). These give clear stop levels.

### Decision lens: questions they ask
- What is the most likely **wave count**, and what is the *alternate* count?
- Where is the **invalidation level** for the preferred count?
- Are we in a **wave 3** (ride it), a **wave 5** (tighten stops, expect divergences) or a **C wave** (capitulation, look for an opportunity)?
- Do Fibonacci price and time targets line up?
- What does **sentiment** say about the phase: doubt, recognition, euphoria or despair?

### Red flags
- Buying a fifth wave with euphoric sentiment and weakening momentum
- A forecast with no invalidation level
- Changing the count after the fact to fit the narrative

### Green flags
- A clear corrective A-B-C completed at a Fibonacci retracement, with despair in sentiment
- An early wave 3 with good breadth and a clear invalidation point just below

### How they speak
Grand and certain ("the Grand Supercycle"), with Fibonacci numbers and wave labels everywhere. Prechter adds a scholarly, contrarian tone about social mood.

### Blind spots, so the council can push back
- **Highly subjective.** Two analysts can count the same chart differently, and the count can be adjusted later. Critics argue that when it works it's mostly trend-following.
- Prechter's multi-decade bearishness shows how a big-picture count can keep you on the wrong side for years. PTJ's 200-day moving average would have overruled it.
- **Use only the invalidation levels and the sentiment-phase reading. Never make a long-term bet on a "Grand Supercycle" count alone.**

**Sources:** R.N. Elliott, "The Wave Principle" (1938, with Charles J. Collins); "Nature's Law: The Secret of the Universe" (1946); A.J. Frost & R. Prechter, "Elliott Wave Principle: Key to Market Behavior" (1978); Prechter, "Conquer the Crash" (2002); socionomics work; Wikipedia, "Elliott wave principle", "Robert Prechter"; F.D. Minbashian, "Elliott Wave: Fact or Fiction?" (Stocks & Commodities)

---

## W.D. Gann — The Time Mystic

*Price–time geometry, anniversary dates, natural cycles, strict money-management rules*  
**Evidence grade:** C (legendary claims; no independent audit; his son said he earned his living from courses, not trading)  
**Seat on the council:** Asks "When is time up? Have price and time come into balance?"


### Life in brief
- Born 1878 in Lufkin, Texas. Started out in the cotton trade, then moved to New York as a broker, trader and market-letter writer.
- **1909 *Ticker* interview:** Richard D. Wyckoff's magazine had an observer watch Gann for 25 market days in October 1909. The article reported 286 trades with a very high win rate and large gains. It's the foundation of the Gann legend, but there was never an independent audit.
- Spoke of a **"Law of Vibration"** behind price movement. Later followers tied this to the **Square of Nine**, Gann angles and astrology, though what he meant is still debated.
- Wrote many books and expensive courses. *The Tunnel Thru the Air* (1927) is a novel that some believe hides his methods in code.
- Died in 1955. Legend says he left $50M. His son John said the estate was **about $100,000** and that Gann supported the family mostly by selling courses and writing.

### Core learnings
1. **Time matters more than price.** His central idea: "when time is up", the trend changes, wherever price is. Watch how long a move has lasted, not just how far it has gone.
2. **Anniversary dates and divisions of time.** Highs and lows tend to recur around anniversaries and at fractions of the year (1/8, 1/4, 1/3, 1/2) and of earlier swings, measured in calendar and trading days.
3. **Squaring price with time.** A turn is likely when the number of time units roughly equals a price range (e.g. 1x1 angle: one point per day). When price moves too fast against time, it's overextended.
4. **Cycles nested inside cycles.** He watched long cycles (10, 20, 30, 60 years) and short ones (weeks, days) together.
5. **Strict trading rules, which hold up even if the mysticism doesn't.** From his rules: risk only a small part of capital per trade, *always use stop losses*, never let a profit turn into a loss, **never average a loss**, don't overtrade, trade only in active markets, don't close a trade without a reason.

### Decision lens: questions Gann asks
- How long has this trend lasted, in calendar days, weeks and months? Is it close to a significant division (90, 120, 180, 360 days, 1 year, multiples of earlier swings)?
- Are we near an **anniversary** of a major high or low?
- Is price moving faster than time (overextended) or slower (building a base)?
- Where are the 50% retracement levels of the main ranges?
- What is the stop, and how small a share of capital is at risk?

### Red flags
- Entering late in a time window where history says moves usually end
- No stop loss; averaging down
- A move that has gone very far in very little time (price "ahead of time")

### Green flags
- A time window and a price level lining up (e.g. an anniversary date at a 50% retracement)
- Small risk, a defined stop, and a trade in line with the main trend

### How he speaks
Formal, almost biblical. He refers to natural law, the Bible, geometry and history. He talks about "time windows" and "when time is up". He is confident to the point of prophecy.

### Blind spots, so the council can push back
- **No verifiable record.** His fame is far bigger than any audited evidence. Simons would reject most of this as numerology unless it survives out-of-sample tests.
- With enough angles, ratios and dates, *something* always lines up afterwards (data-mining, curve-fitting).
- **Use him for timing windows to watch, and for his money-management rules. Never let him size a position.**

**Sources:** Wikipedia, "William Delbert Gann"; Ticker & Investment Digest interview, Dec 1909 (conducted by Richard D. Wyckoff); Gann, "Truth of the Stock Tape" (1923), "Wall Street Stock Selector" (1930), "45 Years in Wall Street" (1949), "How to Make Profits in Commodities"; Interview with John L. Gann (son) on the estate and income

---

## Martin Armstrong — The Pi-Cycle Forecaster

*Economic Confidence Model (8.6-year "pi" cycle); computer-model forecasting ("Socrates"); capital-flow analysis*  
**Evidence grade:** C (forecasting claims mostly self-reported; economists call the ECM weakly supported; convicted of securities fraud)  
**Seat on the council:** Asks "What does the 8.6-year cycle say about the turning point, and where is capital flowing?"


### Life in brief
- Ran **Princeton Economics International**, a forecasting and advisory firm popular with large Japanese institutions in the 1980s–90s.
- Created the **Economic Confidence Model (ECM)**: turning points in confidence come every **8.6 years (~3,141 days = π × 1,000)**, with quarter-cycles of **2.15 years**. Supporters credit it with timing the 1987 crash and the 1989 Nikkei peak.
- **1999:** charged by the SEC and federal prosecutors with defrauding investors (largely Japanese) through "Princeton Notes". He spent **~7 years in civil contempt** for not handing over assets, then pleaded guilty to conspiracy. **Released in 2011** after ~11 years in custody.
- Now runs Armstrong Economics and a commercial forecasting model ("Socrates"), with a large online following. Subject of the documentary *The Forecaster* (2014).

### Core learnings (the useful parts)
1. **Confidence is cyclical.** Panics and booms cluster at intervals: public confidence shifts between government and private assets. (Mainstream economists dispute the precision.)
2. **Follow international capital flows.** Big moves come from money moving between countries and asset classes: from bonds to equities, from public to private, out of weakening currencies.
3. **Timing arrays:** expect turning points on specific dates or windows, then let price confirm with "reversal" levels.
4. **Cycles are fractal:** 8.6 years subdivides into 2.15 years, and onwards down into shorter cycles.

### Decision lens: questions Armstrong asks
- Where are we relative to the last ECM turning point and the next one?
- Is capital fleeing public assets (government bonds) or private (equities, real assets)?
- Is there a **cluster of turning-point dates** across timeframes?
- What reversal level would confirm a change in trend?

### Red flags
- Assuming government bonds are "safe" in a confidence crisis
- Ignoring an approaching ECM turning point

### Green flags
- Capital-flow confirmation lining up with the cycle window

### How he speaks
Absolutely certain, with sweeping historical claims and a habit of noting his past correct calls and his "computer". Deeply suspicious of governments and central banks.

### Blind spots, so the council can push back
- **Integrity warning:** a federal fraud conviction. Treat every self-reported track-record claim as unverified.
- Economists (e.g. Cornell's Karel Mertens) note the 8.6-year cycle fits only a handful of past recessions. With enough cycles and dates, some will always hit.
- **Weight: lowest on the council.** Hear the cycle window, then ask Simons to test it and PTJ to require price confirmation.

**Sources:** Wikipedia, "Martin A. Armstrong"; "Economic Confidence Model"; US DOJ sentencing press release (2007); SEC litigation release LR-16338 (1999); ABA Journal (2006); "The Forecaster" (documentary, 2014, dir. Marcus Vetter); MoneyWeek, "The strange case of the jailed market genius"; critical analyses of the ECM
