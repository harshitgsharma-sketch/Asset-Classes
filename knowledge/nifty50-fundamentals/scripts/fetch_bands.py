import os, re, sys, time, urllib.request
raw, out = sys.argv[1], sys.argv[2]
Q = {"PE": "Price+to+Earning-Median+PE-EPS", "PB": "Price+to+book+value-Median+PBV-Book+value", "EV": "EV+Multiple-Median+EV+Multiple-EBITDA"}
UA = {"User-Agent": "Mozilla/5.0 (Macintosh) research-script"}
for f in sorted(os.listdir(raw)):
    if not f.endswith(".html"): continue
    t = f[:-5]
    m = re.search(r'data-company-id="(\d+)"', open(os.path.join(raw, f), errors="ignore").read())
    if not m: print("noid", t, flush=True); continue
    for k, q in Q.items():
        p = os.path.join(out, f"{t}_{k}.json")
        if os.path.exists(p) and os.path.getsize(p) > 200: continue
        url = f"https://www.screener.in/api/company/{m.group(1)}/chart/?q={q}&days=3650&consolidated=true"
        for a in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                    open(p, "wb").write(r.read()); break
            except Exception as e:
                print("retry", t, k, e, flush=True); time.sleep(45)
        time.sleep(6)
    print("done", t, flush=True)
