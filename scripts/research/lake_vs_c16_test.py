"""Backlog #69: does Shankar Sharma's absolute 5-yr return rule add anything to the sectors
model's C16 (5-yr return minus Nifty 50, contrarian) and C19 (5-yr re-rating)?

Absolute 5-yr CAGR = C16 + Nifty 50's own 5-yr CAGR, so the only new information is the market leg.
Checks, on NSE month-end TRIs 2005-2026 (overlapping months; counts not independent):
  1. correlation of absolute vs relative 5-yr return;
  2. within C16 terciles, forward returns for absolute 5-yr >= 21%/yr vs below;
  3. two-variable OLS of forward 3-yr return (absolute and vs Nifty) on C16 and the Nifty leg;
  4. the same split for 2005-2015 and 2016-2026 starts.
Usage: python3 scripts/research/lake_vs_c16_test.py
"""
import csv, collections, statistics

s = collections.defaultdict(dict)
for r in csv.DictReader(open("models/nse-history/nse_sector_data.csv")):
    if r["series"].startswith("tri_") and r["v1"]:
        s[r["series"]][r["date"][:7]] = float(r["v1"])
N = s["tri_large"]; months = sorted(N)
cagr = lambda a, b, y: ((b / a) ** (1 / y) - 1) * 100

rows = []
for ser, d in s.items():
    if ser == "tri_large":
        continue
    for i, m in enumerate(months):
        if i < 60 or m not in d or months[i - 60] not in d:
            continue
        a5 = cagr(d[months[i - 60]], d[m], 5); n5 = cagr(N[months[i - 60]], N[m], 5)
        f3 = f3n = None
        if i + 36 < len(months) and months[i + 36] in d:
            f3 = cagr(d[m], d[months[i + 36]], 3); f3n = f3 - cagr(N[m], N[months[i + 36]], 3)
        rows.append(dict(ser=ser, m=m, a5=a5, c16=a5 - n5, n5=n5, f3=f3, f3rel=f3n))
done = [r for r in rows if r["f3"] is not None]

def corr(x, y):
    mx, my = statistics.mean(x), statistics.mean(y)
    sx = sum((a - mx) ** 2 for a in x) ** .5; sy = sum((b - my) ** 2 for b in y) ** .5
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)

def ols2(y, x1, x2):  # y = b0 + b1 x1 + b2 x2, standardised betas
    z = lambda v: [(a - statistics.mean(v)) / statistics.pstdev(v) for a in v]
    y, x1, x2 = z(y), z(x1), z(x2)
    s11 = sum(a * a for a in x1); s22 = sum(a * a for a in x2); s12 = sum(a * b for a, b in zip(x1, x2))
    s1y = sum(a * b for a, b in zip(x1, y)); s2y = sum(a * b for a, b in zip(x2, y))
    det = s11 * s22 - s12 ** 2
    return round((s22 * s1y - s12 * s2y) / det, 2), round((s11 * s2y - s12 * s1y) / det, 2)

print(f"1. corr(absolute 5y, C16 relative 5y) = {corr([r['a5'] for r in rows], [r['c16'] for r in rows]):.2f}  (n={len(rows)})")
print(f"   corr(C16, fwd 3y vs Nifty) = {corr([r['c16'] for r in done], [r['f3rel'] for r in done]):.2f};"
      f" corr(abs 5y, fwd 3y vs Nifty) = {corr([r['a5'] for r in done], [r['f3rel'] for r in done]):.2f}")
print(f"   corr(C16, fwd 3y abs) = {corr([r['c16'] for r in done], [r['f3'] for r in done]):.2f};"
      f" corr(abs 5y, fwd 3y abs) = {corr([r['a5'] for r in done], [r['f3'] for r in done]):.2f}")

def split(sub, label):
    t = sorted(r["c16"] for r in sub); q1, q2 = t[len(t) // 3], t[2 * len(t) // 3]
    print(f"\n2. {label}: C16 tercile cut-offs {q1:.1f} / {q2:.1f} pp")
    for lo, hi, name in ((-999, q1, "low C16 (cheap)"), (q1, q2, "mid C16"), (q2, 999, "high C16 (rich)")):
        b = [r for r in sub if lo <= r["c16"] < hi]
        for lab, cond in (("abs 5y >= 21%", lambda r: r["a5"] >= 21), ("abs 5y < 21%", lambda r: r["a5"] < 21)):
            x = [r for r in b if cond(r)]
            if x:
                print(f"   {name:16} {lab:13} n{len(x):4}  fwd3y abs {statistics.median([r['f3'] for r in x]):5.1f}%"
                      f"  vs Nifty {statistics.median([r['f3rel'] for r in x]):5.1f} pp")
    for tgt in ("f3", "f3rel"):
        b1, b2 = ols2([r[tgt] for r in sub], [r["c16"] for r in sub], [r["n5"] for r in sub])
        print(f"   OLS {('fwd 3y abs' if tgt=='f3' else 'fwd 3y vs Nifty'):16}: beta C16 {b1:+}  beta Nifty-5y leg {b2:+}")

split(done, "all start months")
split([r for r in done if r["m"] < "2016-01"], "starts 2010-2015")
split([r for r in done if r["m"] >= "2016-01"], "starts 2016-2023")
