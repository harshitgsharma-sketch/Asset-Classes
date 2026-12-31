"""Compute the wide indicator set from parsed Screener JSON.
Usage: python3 -I indicators.py parsed.json n50.csv out.csv
"""
import csv, json, sys

d = json.load(open(sys.argv[1]))
ind = {r["Symbol"]: r["Industry"] for r in csv.DictReader(open(sys.argv[2]))}
LENDERS = {"HDFCBANK", "ICICIBANK", "SBIN", "AXISBANK", "KOTAKBANK", "BAJFINANCE", "SHRIRAMFIN", "JIOFIN",
           "BAJAJFINSV"}
INSURERS = {"HDFCLIFE", "SBILIFE"}


def row(sec, *names):
    s = sec.get("rows", {}) if sec else {}
    for n in names:
        if n in s:
            return s[n]
    return None


def annual(v):
    """drop TTM column, return (cols, idx-map)"""
    return v


def cagr(a, b, n):
    if a is None or b is None or a <= 0 or b <= 0 or n <= 0:
        return None
    return ((b / a) ** (1 / n) - 1) * 100


def med(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2


def pct(x):
    try:
        return float(str(x).replace("%", ""))
    except Exception:
        return None


out = []
for t, v in d.items():
    pl = v.get("profit-loss")
    if not pl:
        continue
    cols = pl["cols"]
    ann = [i for i, c in enumerate(cols) if c.startswith("Mar") or c.startswith("Dec") or c.startswith("Jun") or c.startswith("Sep")]
    sales = row(pl, "Sales", "Revenue")
    op = row(pl, "Operating Profit", "Financing Profit")
    opm = row(pl, "OPM %", "Financing Margin %")
    np_ = row(pl, "Net Profit")
    eps = row(pl, "EPS in Rs")
    pay = row(pl, "Dividend Payout %")
    ia = [i for i in ann if cols[i] != "TTM"]
    last = ia[-1]

    def g(series, n):
        if not series or len(ia) <= n:
            return None
        return cagr(series[ia[-1 - n]], series[last], n)

    r = {"ticker": t, "industry": ind.get(t, ""), "type": "lender" if t in LENDERS else "insurer" if t in INSURERS else "nonfin",
         "mcap_cr": v["mcap"], "price": v["price"], "pe": v["pe"], "pb": round(v["price"] / v["bv"], 2) if v["price"] and v["bv"] else None,
         "div_yield": v["dy"], "roe_now": v["roe"], "roce_now": v["roce"], "last_fy": cols[last], "years": len(ia)}
    for n in (3, 5, 10):
        r[f"sales_cagr_{n}"] = g(sales, n)
        r[f"eps_cagr_{n}"] = g(eps, n)
    r["op_cagr_5"] = g(op, 5)
    if opm:
        vals = [opm[i] for i in ia if opm[i] is not None]
        r["opm_last"] = vals[-1] if vals else None
        r["opm_10y_med"] = med(vals[-10:])
        r["opm_10y_min"] = min(vals[-10:]) if vals else None
        r["opm_10y_max"] = max(vals[-10:]) if vals else None
    if eps:
        e = [eps[i] for i in ia[-10:]]
        r["eps_down_years_10"] = sum(1 for a, b in zip(e, e[1:]) if a is not None and b is not None and b < a)
    if pay:
        r["payout_5y_avg"] = sum(pay[i] or 0 for i in ia[-5:]) / 5
    # balance sheet
    bs = v.get("balance-sheet")
    if bs:
        bcols = bs["cols"]
        eqc, res, borr = row(bs, "Equity Capital"), row(bs, "Reserves"), row(bs, "Borrowings", "Borrowing")
        ta = row(bs, "Total Assets")
        cwip = row(bs, "CWIP")
        j = len(bcols) - 1
        nw = (eqc[j] or 0) + (res[j] or 0) if eqc and res else None
        r["networth_cr"] = nw
        r["debt_equity"] = round(borr[j] / nw, 2) if borr and nw else None
        if ta and nw:
            r["assets_to_equity"] = round(ta[j] / nw, 1)
        if cwip and ta:
            r["cwip_pct_assets"] = round((cwip[j] or 0) / ta[j] * 100, 1)
        # share count change (dilution): equity capital 10y (face value changes distort; flag only)
        # incremental ROCE proxy over 5 yrs
        if op and borr and eqc and res and len(bcols) >= 6:
            ce = [(eqc[k] or 0) + (res[k] or 0) + (borr[k] or 0) for k in range(len(bcols))]
            # align: take last annual BS (could be half-year col); use index of matching FY
            fy = cols[last]
            if fy in bcols:
                k = bcols.index(fy)
                if k >= 5:
                    dce = ce[k] - ce[k - 5]
                    dop = (op[last] or 0) - (op[ia[-6]] or 0) if len(ia) >= 6 else None
                    if dce and dop is not None and dce > 0 and r["type"] == "nonfin":
                        r["incr_roce_5y"] = round(dop / dce * 100, 1)
                if r["type"] == "lender" and ta and k >= 0 and np_:
                    r["roa_last"] = round(np_[last] / ((ta[k] + ta[k - 1]) / 2) * 100, 2) if k >= 1 else None
    # cash flow quality
    cf = v.get("cash-flow")
    if cf and np_:
        cfo, cfi = row(cf, "Cash from Operating Activity"), row(cf, "Cash from Investing Activity")
        ccols = cf["cols"]
        common = [c for c in ccols if c in cols][-10:]
        s_cfo = sum(cfo[ccols.index(c)] or 0 for c in common)
        s_np = sum(np_[cols.index(c)] or 0 for c in common)
        s_cfi = sum(cfi[ccols.index(c)] or 0 for c in common)
        if r["type"] == "nonfin":
            r["cfo_to_pat_10y"] = round(s_cfo / s_np, 2) if s_np > 0 else None
            r["fcf_to_pat_10y"] = round((s_cfo + s_cfi) / s_np, 2) if s_np > 0 else None
    # ratios
    rt = v.get("ratios")
    if rt:
        for lab, key in [("ROCE %", "roce"), ("ROE %", "roe"), ("Debtor Days", "debtor_days"), ("Working Capital Days", "wc_days"),
                         ("Cash Conversion Cycle", "ccc")]:
            s = row(rt, lab)
            if s:
                vals = [x for x in s if x is not None]
                if vals:
                    r[f"{key}_last"] = vals[-1]
                    r[f"{key}_10y_med"] = med(vals[-10:])
                    if key == "wc_days" and len(vals) >= 6:
                        r["wc_days_5y_ago"] = vals[-6]
    # ranges
    rg = v.get("ranges", {})
    for k, lab in [("Stock Price CAGR", "px"), ("Compounded Profit Growth", "profit_g"), ("Return on Equity", "roe_r")]:
        for per, short in [("10 Years", "10"), ("5 Years", "5"), ("3 Years", "3"), ("1 Year", "1"), ("TTM", "ttm"), ("Last Year", "ly")]:
            if per in rg.get(k, {}):
                r[f"{lab}_{short}"] = pct(rg[k][per])
    # shareholding trend
    sh = v.get("shareholding_2") or v.get("shareholding")
    shq = v.get("shareholding")
    if sh:
        for lab, key in [("Promoters", "prom"), ("FIIs", "fii"), ("DIIs", "dii")]:
            s = row(sh, lab)
            if s:
                vals = [x for x in s if x is not None]
                r[f"{key}_now"] = vals[-1]
                if shq and row(shq, lab):
                    q = [x for x in row(shq, lab) if x is not None]
                    r[f"{key}_chg_3y"] = round(q[-1] - q[0], 2) if len(q) > 1 else None
    # quarterly momentum
    q = v.get("quarters")
    if q:
        qs, qn = row(q, "Sales", "Revenue"), row(q, "Net Profit")
        if qs and len(qs) >= 5 and qs[-5]:
            r["q_sales_yoy"] = round((qs[-1] / qs[-5] - 1) * 100, 1)
        if qn and len(qn) >= 5 and qn[-5] and qn[-5] > 0:
            r["q_profit_yoy"] = round((qn[-1] / qn[-5] - 1) * 100, 1)
        r["last_quarter"] = q["cols"][-1]
        g_npa = row(q, "Gross NPA %")
        if g_npa:
            r["gnpa"], r["nnpa"] = g_npa[-1], (row(q, "Net NPA %") or [None])[-1]
    # PE history proxy: price/EPS needs price history; leave for deep-dive (Screener PE chart)
    # earnings yield vs gsec
    if v["pe"]:
        r["earnings_yield"] = round(100 / v["pe"], 2)
    # reverse DCF: growth g such that price = PV(10y EPS, payout) + PV(EPS10 * 15), ke 12%
    ttm_eps = eps[-1] if eps and cols[-1] == "TTM" else (eps[last] if eps else None)
    payout = (r.get("payout_5y_avg") or 30) / 100
    if ttm_eps and ttm_eps > 0 and v["price"]:
        def val(gr):
            pv, e = 0, ttm_eps
            for yr in range(1, 11):
                e *= 1 + gr
                pv += e * payout / 1.12 ** yr
            return pv + e * 15 / 1.12 ** 10
        lo, hi = -0.2, 0.6
        for _ in range(60):
            mid = (lo + hi) / 2
            if val(mid) < v["price"]:
                lo = mid
            else:
                hi = mid
        r["implied_eps_g_10y"] = round(mid * 100, 1)
    for k, x in list(r.items()):
        if isinstance(x, float):
            r[k] = round(x, 2)
    out.append(r)

keys = []
for r in out:
    for k in r:
        if k not in keys:
            keys.append(k)
w = csv.DictWriter(open(sys.argv[3], "w", newline=""), fieldnames=keys)
w.writeheader()
w.writerows(out)
print(len(out), "rows,", len(keys), "columns")
