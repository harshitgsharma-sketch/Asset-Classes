# Universa and Mark Spitznagel: Bernoulli, the volatility tax and safe havens

- **Source:** Desk research on [Universa Investments](https://en.wikipedia.org/wiki/Universa_Investments) (Mark Spitznagel, founder and CIO; Nassim Taleb, adviser), Spitznagel's paper [The Volatility Tax](https://operators.macro-ops.com/wp-content/uploads/2019/01/Universa_Mark-Spitznagel_Volatility-Tax.pdf), his book *Safe Haven* ([Wiley excerpt](https://catalogimages.wiley.com/images/db/pdf/9781394214853.excerpt.pdf)), and press coverage (listed at the end). Plus our own back-test on NSE, gold and FRED data, 2005–2026.
- **Added:** 2026-12-30
- **Tags:** tail risk, safe haven, volatility tax, geometric return, gold, G-secs, covered calls, position sizing
- **Relevant models here:** asset-class model (expected returns), gold model, Nifty-to-gold ratio (#28), carry model (covered calls), BTC position cap. Related: [Market legends](market-legends.md) (the Taleb vs Niederhoffer story).

> Universa's return figures are its own or come from press reports; they are not audited here. Our back-test is pre-tax, has no costs, and covers four Nifty crashes. Educational only, not investment advice.

## Who they are

Universa Investments is a Miami fund founded in January 2007 by Mark Spitznagel, with Nassim Taleb as adviser. It is a **tail-risk hedging** ("black swan") fund: it buys far out-of-the-money index puts and similar options that lose a little in most months and pay off hugely in a crash.

The firm calls the mathematician **Daniel Bernoulli** (1700–1782) its "house saint". In Bernoulli's merchant example, a shipowner insures a cargo even though the premium looks expensive on average. Losing one ship ends every future voyage, so what counts is the growth of his wealth over many voyages, not the expected profit of a single one.

## The ideas

1. **Investors earn the compounded (geometric) return, not the average.** Compounded return ≈ average return − ½ × variance. Spitznagel calls the gap the **volatility tax**: a hidden fee charged by the market's swings. A −50% year needs +100% to get back to even.
2. **The goal of risk mitigation is to raise compounding.** Cutting volatility is not enough on its own. Judge a hedge only by what it does to the whole portfolio's CAGR over time.
3. **Three kinds of safe haven.**
   - **Store of value** (cash): it is never down, but it barely pays in a crash, so it costs return.
   - **"Alpha" haven** (in practice bonds, gold): it tends to hold up or gain in crashes, but by a modest and unreliable amount. In this note we call these *diversifiers*.
   - **Insurance**: a small position that pays explosively in a crash. Only insurance can cost little and still raise CAGR.
4. **Small sleeve, more risk elsewhere.** The idea is to put a small slice in insurance and keep the rest fully in stocks, not to hold a large, low-returning bond allocation.
5. **Don't sell the steamroller.** Selling options (naked puts, and economically also covered calls) collects small premiums and keeps the full crash. That is the opposite of Universa's trade, and Niederhoffer's 1997 blow-up is the classic case.

## Claims and pushback

- **The 3.3% claim:** the WSJ reported that 3.3% in Universa plus 96.7% in the S&P 500 compounded at 12.3% a year over the 10 years to Feb 2018.
- **The 2020 claim:** Universa reported a gain of about 3,600% in March 2020. Critics pointed out that this was a return on "required invested capital", not on the client allocation. Aaron Brown (Bloomberg) called it legitimate "but with an asterisk".
- **CalPERS:** the California state pension fund hired Universa in 2017 and ended the mandate in early 2020, just before the crash. It said it had found cheaper alternatives.
- **Hard to copy:** the results depend on specialist option trading. Retail investors in India can't easily buy far out-of-the-money Nifty puts cheaply, keep rolling them for years, and stay disciplined.

## Our back-test: which Indian safe haven actually helped? (2005–2026)

**Question:** using Spitznagel's test, did adding gold, a 10-year G-sec or cash to a Nifty 50 holding raise its **compounded** return? And did any of them do it through crash payoff rather than by simply outperforming?

**Method:**
- **Period and data:** Feb 2005 to Nov 2026, monthly, INR, pre-tax, no costs. Nifty 50 TRI; gold in INR from `data/nifty_gold.json`; 10-year G-sec total return modelled from the yield (duration 7, convexity 60; IMF and OECD yields from FRED); cash at the call-money rate.
- **Portfolios:** mixes are rebalanced each January.
- **Gold at cash return:** a "handicapped gold" series keeps gold's month-to-month moves but cuts its average return to cash's. This separates *crash timing* from *gold simply doing well*.
- **Code:** `research/safe-haven/safe_haven_backtest.py`. Results are in `research/safe-haven/results/`.

**What each asset did in the four Nifty crashes deeper than 15% (month-end, peak to trough):**

| Crash | Nifty | Gold | Gold at cash return | 10y G-sec | Cash |
|---|---|---|---|---|---|
| Dec 2007 → Nov 2008 | −54.7% | +24.3% | +15.1% | +14.3% | +5.6% |
| Dec 2010 → Dec 2011 | −23.8% | +30.3% | +19.9% | +4.1% | +6.2% |
| Feb 2015 → Feb 2016 | −20.6% | +13.3% | +4.1% | +8.2% | +8.5% |
| Dec 2019 → Mar 2020 | −29.1% | +10.1% | +7.8% | +2.8% | +1.4% |

Gold rose in all four crashes, and it rose the most in the two worst. G-secs rose in all four, though by less. That is a good diversifier record.

**Mixes (CAGR, Feb 2005 to Nov 2026):**

| Mix | CAGR | vs 100% Nifty | Max drawdown | Beat Nifty in rolling 5-year windows |
|---|---|---|---|---|
| Nifty 100 | 13.6% | — | −54.7% | — |
| Nifty 90 / gold 10 | 14.2% | +0.63 pp | −46.8% | 56% |
| Nifty 80 / gold 20 | 14.7% | +1.09 pp | −40.4% | 53% |
| Nifty 90 / gold-at-cash-return 10 | 13.2% | −0.33 pp | −47.7% | 30% |
| Nifty 90 / G-sec 10 | 13.5% | −0.09 pp | −47.8% | 38% |
| Nifty 80 / G-sec 20 | 13.2% | −0.33 pp | −40.9% | 37% |
| Nifty 90 / cash 10 | 13.2% | −0.34 pp | −48.7% | 26% |
| Nifty 80 / gold 10 / G-sec 10 | 14.0% | +0.40 pp | −40.2% | 43% |

**What it says:**

1. **No Indian safe haven raised Nifty's CAGR through crash payoff alone.** Gold at cash return did almost exactly what cash did (−0.33 vs −0.34 pp at a 10% weight). Its crash gains were real, but too small and too rare to pay for its lower return in normal years. In Spitznagel's terms, gold and G-secs are *diversifiers*, not *insurance*.
2. **Gold raised CAGR here because gold outperformed.** INR gold compounded at 14.3% against the Nifty's 13.6%, helped by rupee depreciation and the 2024–26 gold rally. In a period when gold earns less than equities, the same mix would cost return, as the handicapped series shows. So gold's place in a portfolio rests on **gold's own expected return**, which is exactly what the gold oscillator and the Nifty-to-gold ratio (#28) already measure.
3. **Even the winning mix beat Nifty in only about half of 5-year windows.** The benefit shows up over full cycles that include a crash, not reliably over any 5 years.
4. **Every mix cut drawdowns a lot**, for example −55% to −40% with 20% in gold or G-secs. That is worth having for behaviour (staying invested) and for any planned withdrawals, even when CAGR doesn't rise. Spitznagel's rule just asks us to be honest about which of these two we are buying.
5. **Among the non-gold havens, G-secs cost the least** (−0.09 pp at 10%). Their return beats cash and they rally when rates are cut in a crash.

**Volatility tax by asset (average yearly return minus CAGR, same period):**

| Asset | Average yearly return | CAGR | Volatility tax |
|---|---|---|---|
| Nifty 50 | 16.0% | 13.6% | 2.4 pp |
| Midcap 150 | 20.9% | 17.0% | 4.0 pp |
| Smallcap 250 | 20.4% | 15.6% | 4.8 pp |
| Gold (INR) | 16.0% | 14.3% | 1.7 pp |
| 10y G-sec | 7.7% | 7.5% | 0.2 pp |

Smallcaps had a higher *average* yearly return than midcaps but a lower CAGR. That is the volatility tax in action. Any expected return on the board that is an average, not a compounded figure, overstates the volatile assets.

## What we take from it

| Idea | Outcome | Backlog |
|---|---|---|
| Show compounded expected return (after the volatility tax) next to each asset's expected return | Board: candidate | #80 |
| Judge diversifiers by portfolio CAGR; gold's role rests on its own expected return | Checked against data: already covered | #81 |
| Covered calls keep the whole crash: show a historical stress line in the carry model | Built 2026-12-30 (display only) | #82 |
| Buy tail insurance (far out-of-the-money Nifty puts) | Knowledge only | #83 |
| Size positions so that no single loss ends the game | Already covered | #84 |

## Sources

- [Wikipedia: Universa Investments](https://en.wikipedia.org/wiki/Universa_Investments)
- [finews: Universa Investments eyes Swiss expansion (Bernoulli as "house saint")](https://www.finews.com/news/english-news/68964-universa-investments-hedge-fund-tail-hedging-black-swan-brandon-yarckin-mark-spitznagel-nassim-nicholas-taleb)
- [Universa: The Volatility Tax (Spitznagel)](https://operators.macro-ops.com/wp-content/uploads/2019/01/Universa_Mark-Spitznagel_Volatility-Tax.pdf)
- [Safe Haven, Wiley excerpt](https://catalogimages.wiley.com/images/db/pdf/9781394214853.excerpt.pdf)
- [BNN Bloomberg: why one firm's 3,612% return is drawing the ire of hedge funds](https://www.bnnbloomberg.ca/why-one-firm-s-3-612-return-is-drawing-the-ire-of-hedge-funds-1.1903852)
- [Bloomberg Opinion (Aaron Brown): Universa's black swan return is legit, but with an asterisk](https://www.bloomberg.com/opinion/articles/2023-04-06/universa-s-3-126-black-swan-return-is-legit-but-with-an-asterisk)
- [Spitznagel interview: what people get wrong about risk mitigation](https://www.aol.com/investor-returned-4-000-q1-204157224.html)
- Data: NSE Nifty 50 / Midcap 150 / Smallcap 250 TRI (`models/nse-history/`), `data/nifty_gold.json`, FRED series INTGSBINM193N, INDIRLTLT01STM, IRSTCI01INM156N.
