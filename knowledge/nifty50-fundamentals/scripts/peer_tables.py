"""Build sector peer tables (markdown) from ind.csv. Usage: python3 -I peer_tables.py ind.csv out.md"""
import csv, sys
from collections import defaultdict

rows = list(csv.DictReader(open(sys.argv[1])))
TOP = "HDFCBANK ICICIBANK RELIANCE BHARTIARTL LT SBIN INFY AXISBANK KOTAKBANK M&M ITC ETERNAL BAJFINANCE TCS SUNPHARMA".split()
GROUP = {
    "Banks": ["HDFCBANK", "ICICIBANK", "SBIN", "AXISBANK", "KOTAKBANK"],
    "NBFCs and financial holdcos": ["BAJFINANCE", "SHRIRAMFIN", "BAJAJFINSV", "JIOFIN", "BSE"],
    "Insurers": ["HDFCLIFE"],
    "IT services": ["TCS", "INFY", "HCLTECH", "TECHM", "WIPRO"],
    "Energy and telecom": ["RELIANCE", "BHARTIARTL", "ONGC", "COALINDIA", "NTPC", "POWERGRID"],
    "Consumer staples and discretionary": ["ITC", "HINDUNILVR", "NESTLEIND", "TATACONSUM", "TITAN", "ASIANPAINT", "TRENT", "ETERNAL"],
    "Autos": ["M&M", "MARUTI", "BAJAJ-AUTO", "EICHERMOT", "TMPV"],
    "Pharma and hospitals": ["SUNPHARMA", "CIPLA", "DRREDDY", "APOLLOHOSP", "MAXHEALTH"],
    "Capital goods, construction, materials": ["LT", "BEL", "ULTRACEMCO", "GRASIM", "ADANIPORTS", "INDIGO"],
    "Metals": ["TATASTEEL", "JSWSTEEL", "HINDALCO", "ADANIENT"],
}
by = {r["ticker"]: r for r in rows}


def f(x, nd=1, suf=""):
    if x in (None, ""):
        return "–"
    v = float(x)
    return f"{v:,.{nd}f}{suf}"


NONFIN_COLS = [("Mcap ₹k cr", lambda r: f(float(r["mcap_cr"]) / 1000, 0)), ("PE", lambda r: f(r["pe"])),
               ("PB", lambda r: f(r["pb"])), ("Div yld %", lambda r: f(r["div_yield"])),
               ("Sales CAGR 5y/10y %", lambda r: f"{f(r['sales_cagr_5'],0)} / {f(r['sales_cagr_10'],0)}"),
               ("EPS CAGR 5y/10y %", lambda r: f"{f(r['eps_cagr_5'],0)} / {f(r['eps_cagr_10'],0)}"),
               ("OPM now (10y range) %", lambda r: f"{f(r.get('opm_last'),0)} ({f(r.get('opm_10y_min'),0)}–{f(r.get('opm_10y_max'),0)})"),
               ("ROCE now / 10y med %", lambda r: f"{f(r.get('roce_last'),0)} / {f(r.get('roce_10y_med'),0)}"),
               ("ROE 5y %", lambda r: f(r.get("roe_r_5"), 0)),
               ("CFO/PAT 10y", lambda r: f(r.get("cfo_to_pat_10y"), 2)), ("FCF/PAT 10y", lambda r: f(r.get("fcf_to_pat_10y"), 2)),
               ("D/E", lambda r: f(r.get("debt_equity"), 2)),
               ("Promoter % (3y chg)", lambda r: f"{f(r.get('prom_now'),1)} ({f(r.get('prom_chg_3y'),1)})" if r.get("prom_now") else "0"),
               ("Implied EPS g %", lambda r: f(r.get("implied_eps_g_10y"))),
               ("Price 1y/3y %", lambda r: f"{f(r.get('px_1'),0)} / {f(r.get('px_3'),0)}")]
LEND_COLS = [("Mcap ₹k cr", lambda r: f(float(r["mcap_cr"]) / 1000, 0)), ("PE", lambda r: f(r["pe"])),
             ("PB", lambda r: f(r["pb"])), ("ROE now / 10y med %", lambda r: f"{f(r.get('roe_last'),0)} / {f(r.get('roe_10y_med'),0)}"),
             ("ROA %", lambda r: f(r.get("roa_last"), 2)), ("PB ÷ (ROE/12)", lambda r: f(float(r["pb"]) / (float(r["roe_r_5"]) / 12), 2) if r.get("pb") and r.get("roe_r_5") else "–"),
             ("Assets/Equity", lambda r: f(r.get("assets_to_equity"), 1)),
             ("Revenue CAGR 5y/10y %", lambda r: f"{f(r['sales_cagr_5'],0)} / {f(r['sales_cagr_10'],0)}"),
             ("EPS CAGR 5y/10y %", lambda r: f"{f(r['eps_cagr_5'],0)} / {f(r['eps_cagr_10'],0)}"),
             ("Profit TTM %", lambda r: f(r.get("profit_g_ttm"), 0)),
             ("FII % (3y chg)", lambda r: f"{f(r.get('fii_now'),1)} ({f(r.get('fii_chg_3y'),1)})"),
             ("Implied EPS g %", lambda r: f(r.get("implied_eps_g_10y"))),
             ("Price 1y/3y %", lambda r: f"{f(r.get('px_1'),0)} / {f(r.get('px_3'),0)}")]

out = ["# Nifty 50 peer tables", "",
       "> Data: Screener.in consolidated pages, downloaded 30-Dec-2026 (prices at that day's close or the latest available; financials to FY Mar-2026, TTM to Sep-2026 quarter). Computed by this study. **Bold** = one of the 15 studied in depth. Not investment advice.",
       "",
       "How to read: CAGR = compound annual growth. OPM = operating margin. ROCE = return on capital employed. CFO/PAT = operating cash flow ÷ net profit, summed over 10 years (above 1 means profits turn into cash). FCF/PAT uses operating plus investing cash flow, so heavy capex or acquisitions pull it down. Implied EPS g = the 10-year EPS growth the current price needs at a 12% cost of equity and a 15× exit PE (see [method](methodology.md#reverse-dcf-used-in-every-deep-dive)). For lenders, PB ÷ (ROE/12) above 1 means paying more than book for each point of ROE above a 12% cost of equity.",
       ""]
for g, ticks in GROUP.items():
    lend = g.startswith("Banks") or g.startswith("NBFC")
    cols = LEND_COLS if lend else NONFIN_COLS
    out += [f"## {g}", "", "| Stock | " + " | ".join(c[0] for c in cols) + " |", "|---|" + "---|" * len(cols)]
    for t in ticks:
        r = by.get(t)
        if not r:
            continue
        name = f"**{t}**" if t in TOP else t
        cells = []
        for _, fn in cols:
            try:
                cells.append(fn(r))
            except Exception:
                cells.append("–")
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    out.append("")
open(sys.argv[2], "w").write("\n".join(out))
print("ok")
