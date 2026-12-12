"""Two creator claims from the Investing With Upsurge contra study, checked on NSE month-end TRIs.

1. Shankar Sharma's "lake of returns": when the trailing 5-year return is about 2x the long-run
   average, lighten up; when it is about zero, buy. Sorted by trailing 5-yr CAGR (past-only
   thresholds are not needed: buckets are fixed CAGR bands), forward 3-yr and 5-yr CAGR.
2. Kumar Saurabh: the small-cap index has never gone 24-25 months without a fall of at least 20%.
   Longest stretch between month-end drawdowns of >=20% from the running high (month-end data
   understates intramonth falls, so this is a conservative check).
Usage: python3 scripts/research/lake_of_returns_test.py
"""
import csv, collections, statistics

SRC = "models/nse-history/nse_sector_data.csv"
s = collections.defaultdict(dict)
for r in csv.DictReader(open(SRC)):
    if r["series"].startswith("tri_") and r["v1"]:
        s[r["series"]][r["date"][:7]] = float(r["v1"])

BANDS = [(-99, 0), (0, 7), (7, 14), (14, 21), (21, 28), (28, 999)]
print("== 1. Trailing 5-yr CAGR band -> forward CAGR (median, n, % positive)")
pool = collections.defaultdict(lambda: {"f3": [], "f5": []})
for ser in sorted(s):
    d = s[ser]; ms = sorted(d)
    rows = []
    for i in range(60, len(ms)):
        t5 = ((d[ms[i]] / d[ms[i - 60]]) ** (1 / 5) - 1) * 100
        f3 = ((d[ms[i + 36]] / d[ms[i]]) ** (1 / 3) - 1) * 100 if i + 36 < len(ms) else None
        f5 = ((d[ms[i + 60]] / d[ms[i]]) ** (1 / 5) - 1) * 100 if i + 60 < len(ms) else None
        rows.append((t5, f3, f5))
    line = [ser]
    for lo, hi in BANDS:
        b = [r for r in rows if lo <= r[0] < hi]
        f3 = [r[1] for r in b if r[1] is not None]
        f5 = [r[2] for r in b if r[2] is not None]
        pool[(lo, hi)]["f3"] += f3; pool[(lo, hi)]["f5"] += f5
        line.append(f"{lo}..{hi}: n{len(b)} f3 {round(statistics.median(f3),1) if f3 else '-'} f5 {round(statistics.median(f5),1) if f5 else '-'}")
    print(" | ".join(line))
    if ser in ("tri_large", "tri_mid", "tri_small"):
        pass
print("\nPooled across all TRIs (overlapping months, not independent):")
for k, v in pool.items():
    f3, f5 = v["f3"], v["f5"]
    print(f"  trailing 5y {k[0]}..{k[1]}%: f3 median {round(statistics.median(f3),1) if f3 else '-'} (n{len(f3)}, {round(100*sum(x>0 for x in f3)/len(f3)) if f3 else '-'}% >0) | f5 median {round(statistics.median(f5),1) if f5 else '-'} (n{len(f5)})")
print("\nCurrent trailing 5-yr CAGR:")
for ser in sorted(s):
    d = s[ser]; ms = sorted(d)
    print(f"  {ser}: {((d[ms[-1]]/d[ms[-61]])**(1/5)-1)*100:.1f}% (to {ms[-1]})")

print("\n== 2. Smallcap 250 TRI: stretches without a >=20% month-end drawdown")
for ser in ("tri_small", "tri_mid", "tri_large"):
    d = s[ser]; ms = sorted(d); hi = 0; last_hit = None; inside = False; gaps = []
    start = ms[0]
    for m in ms:
        hi = max(hi, d[m]); dd = d[m] / hi - 1
        if dd <= -0.20 and not inside:
            gaps.append((start, m)); inside = True
        if dd > -0.20 and inside:
            inside = False; start = m  # new clock starts when it recovers above -20%
    gaps.append((start, ms[-1] + " (ongoing)"))
    def months(a, b):
        b = b[:7]; return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])
    print(ser, [(a, b, months(a, b)) for a, b in gaps])
