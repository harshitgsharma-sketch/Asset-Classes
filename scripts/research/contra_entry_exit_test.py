"""Contra/value entry & exit test for Nifty sector indices.

For each sector with both valuation (P/E, P/B) and TRI history in
models/nse-history/nse_sector_data.csv:
  * valuation percentile = rank of this month's P/B (cyclicals) or P/E (others)
    within the trailing 10 years (min 5 years of history), point-in-time.
  * forward 12m and 36m TRI return minus Nifty 50 TRI (relative, pp/yr for 36m).
  * buckets: <=20th pct (deep value), 20-40, 40-60, 60-80, >=80 (rich).
  * price-confirmation variant: deep-value months where TRI is above its own
    10-month average (PTJ's "don't buy below the trend") vs below it.
Indices with valuation history but no TRI in the NSE file (PSU Bank, Financial
Services, Private Bank, Media) use Yahoo Finance monthly *price* closes against
the Nifty 50 price index instead ("yf:" entries), so dividends are left out.
Usage: python3 scripts/research/contra_entry_exit_test.py
"""
import csv, collections, statistics, sys, json, urllib.request, urllib.parse, datetime

SRC = "models/nse-history/nse_sector_data.csv"
SECTORS = {  # key: (pe series, tri series, metric)
    "IT": ("pe_it", "tri_it", "pe"),
    "FMCG": ("pe_fmcg", "tri_fmcg", "pe"),
    "Pharma": ("pe_pharma", "tri_pharma", "pe"),
    "Bank": ("pe_bank", "tri_bank", "pb"),
    "Metal": ("pe_metal", "tri_metal", "pb"),
    "Realty": ("pe_realty", "tri_realty", "pb"),
    "Auto": ("pe_auto", "tri_auto", "pb"),
    "Midcap": ("pe_mid100", "tri_mid", "pb"),
    "Smallcap": ("pe_small100", "tri_small", "pb"),
    # price-only (Yahoo) for indices with no TRI in the NSE file
    "PSU Bank": ("pe_psubank", "yf:^CNXPSUBANK", "pb"),
    "Fin Services": ("pe_finsvc", "yf:NIFTY_FIN_SERVICE.NS", "pb"),
    "Private Bank": ("pe_pvtbank", "yf:NIFTY_PVT_BANK.NS", "pb"),
    "Media": ("pe_media", "yf:^CNXMEDIA", "pb"),
    # robustness variants: other yardsticks for the same index
    "IT (P/B)": ("pe_it", "tri_it", "pb"),
    "IT (div yield)": ("pe_it", "tri_it", "dy"),
    "FMCG (P/B)": ("pe_fmcg", "tri_fmcg", "pb"),
    "FMCG (div yield)": ("pe_fmcg", "tri_fmcg", "dy"),
    "Pharma (P/B)": ("pe_pharma", "tri_pharma", "pb"),
    "Bank (P/E)": ("pe_bank", "tri_bank", "pe"),
    "Metal (div yield)": ("pe_metal", "tri_metal", "dy"),
}
BUCKETS = [(0, 20), (20, 40), (40, 60), (60, 80), (80, 101)]

def load():
    s = collections.defaultdict(dict)
    for r in csv.DictReader(open(SRC)):
        m = r["date"][:7]
        s[r["series"]][m] = r
    return s

_YF = {}
def yahoo_monthly(sym):
    """Month-end closes keyed YYYY-MM (Yahoo chart API, standard library only)."""
    if sym not in _YF:
        u = ("https://query1.finance.yahoo.com/v8/finance/chart/"
             + urllib.parse.quote(sym) + "?range=max&interval=1mo")
        r = json.load(urllib.request.urlopen(urllib.request.Request(
            u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]
        c = r["indicators"]["quote"][0]["close"]
        _YF[sym] = {datetime.datetime.utcfromtimestamp(t).strftime("%Y-%m"): v
                    for t, v in zip(r["timestamp"], c) if v}
    return _YF[sym]

def f(x):
    try:
        return float(x)
    except Exception:
        return None

def main():
    s = load()
    nifty_tri = {m: f(r["v1"]) for m, r in s["tri_large"].items()}
    out = {}
    for name, (pes, tris, metric) in SECTORS.items():
        if tris.startswith("yf:"):
            nifty = yahoo_monthly("^NSEI")
            tri = yahoo_monthly(tris[3:])
        else:
            nifty = nifty_tri
            tri = {m: f(r["v1"]) for m, r in s[tris].items() if f(r["v1"])}
        months = sorted(nifty)
        val = {}
        for m, r in s[pes].items():
            v = f({"pb": r["v2"], "pe": r["v1"], "dy": r["v3"]}[metric])
            if v is None or (metric == "pe" and (v <= 0 or v > 80)):
                continue
            val[m] = v
        ms = [m for m in months if m in val and m in tri]
        rows = []
        for i, m in enumerate(ms):
            hist = [val[x] for x in ms[max(0, i - 120):i + 1]]
            if len(hist) < 60:
                continue
            pct = 100 * sum(1 for h in hist if h < val[m]) / (len(hist) - 1 or 1)
            if metric == "dy":  # high yield = cheap, so flip to "percentile of richness"
                pct = 100 - pct
            idx = months.index(m)
            def fwd(k):
                if idx + k >= len(months):
                    return None
                m2 = months[idx + k]
                if m2 not in tri:
                    return None
                sec = tri[m2] / tri[m]
                nif = nifty[m2] / nifty[m]
                return (sec ** (12 / k) - nif ** (12 / k)) * 100, (sec ** (12 / k) - 1) * 100
            past = [tri[x] for x in ms[max(0, i - 9):i + 1]]
            above = tri[m] > sum(past) / len(past) if len(past) == 10 else None
            rows.append(dict(m=m, v=val[m], pct=pct, f12=fwd(12), f36=fwd(36), above=above))
        res = {"metric": metric, "n": len(rows), "from": rows[0]["m"] if rows else None, "buckets": {}}
        for lo, hi in BUCKETS:
            b = [r for r in rows if lo <= r["pct"] < hi]
            def agg(key, j):
                xs = [r[key][j] for r in b if r[key]]
                return (round(statistics.median(xs), 1), len(xs), round(100 * sum(x > 0 for x in xs) / len(xs))) if xs else None
            res["buckets"][f"{lo}-{min(hi,100)}"] = {"rel12": agg("f12", 0), "rel36": agg("f36", 0), "abs36": agg("f36", 1)}
        # price confirmation inside deep value (<=30th pct)
        conf = {}
        for lab, cond in (("above_10m_avg", True), ("below_10m_avg", False)):
            b = [r for r in rows if r["pct"] < 30 and r["above"] is cond]
            xs = [r["f12"][0] for r in b if r["f12"]]
            ys = [r["f36"][0] for r in b if r["f36"]]
            conf[lab] = {"n": len(b), "rel12": round(statistics.median(xs), 1) if xs else None,
                         "rel36": round(statistics.median(ys), 1) if ys else None}
        res["confirm"] = conf
        last = rows[-1]
        hist = [val[x] for x in ms[-121:]]
        qs = statistics.quantiles(hist, n=10)
        res["now"] = {"month": last["m"], "value": last["v"], "pct": round(last["pct"]),
                      "p10": round(qs[0], 2), "p20": round(qs[1], 2), "p30": round(qs[2], 2), "p50": round(statistics.median(hist), 2),
                      "p70": round(qs[6], 2), "p80": round(qs[7], 2), "p90": round(qs[8], 2),
                      "above_10m_avg": last["above"]}
        out[name] = res
    json.dump(out, sys.stdout, indent=1)

if __name__ == "__main__":
    main()
