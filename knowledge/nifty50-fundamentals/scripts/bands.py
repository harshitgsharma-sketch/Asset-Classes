"""Valuation bands from Screener chart JSON. Usage: python3 -I bands.py raw_pe_dir [TICKER...]"""
import json, os, sys

d = sys.argv[1]
ticks = sys.argv[2:] or sorted({f.split("_")[0] for f in os.listdir(d) if "_" in f})


def pct_rank(vals, x):
    return sum(1 for v in vals if v <= x) / len(vals) * 100


for t in ticks:
    line = [t]
    for k, metric in [("PE", "Price to Earning"), ("PB", "Price to book value"), ("EV", "EV Multiple")]:
        p = os.path.join(d, f"{t}_{k}.json")
        if not os.path.exists(p):
            line.append(f"{k}: n/a")
            continue
        try:
            js = json.load(open(p))
        except Exception:
            line.append(f"{k}: bad")
            continue
        ser = None
        for ds in js.get("datasets", []):
            if ds.get("metric") == metric:
                ser = [(a, b) for a, b in ds["values"] if b not in (None, 0)]
        if not ser:
            line.append(f"{k}: none")
            continue
        vals = [b for _, b in ser]
        cur = vals[-1]
        s = sorted(vals)
        n = len(s)
        q = lambda p: s[min(n - 1, int(p * n))]
        vals5 = [b for a, b in ser if a >= str(int(ser[-1][0][:4]) - 5) + ser[-1][0][4:]]
        line.append(f"{k}: now {cur:g} (as of {ser[-1][0]}) | 10y min {s[0]:g} p25 {q(.25):g} med {q(.5):g} p75 {q(.75):g} max {s[-1]:g} | pct-rank {pct_rank(vals, cur):.0f} | 5y med {sorted(vals5)[len(vals5)//2]:g} | from {ser[0][0]}")
    print("\n  ".join(line))
