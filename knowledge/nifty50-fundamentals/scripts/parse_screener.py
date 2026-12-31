"""Parse saved Screener.in company pages into one JSON per ticker.
Usage: python3 -I parse_screener.py <raw_dir> <out_json>
"""
import json, os, re, sys
from html.parser import HTMLParser


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.section = None
        self.tables = []  # (section, class, rows)
        self.cur = None
        self.row = None
        self.cell = None
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "section" and a.get("id"):
            self.section = a["id"]
        if tag == "table":
            self.cur = (self.section, a.get("class", ""), [])
        elif tag == "tr" and self.cur is not None:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip())
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.cur[2].append(self.row)
            self.row = None
        elif tag == "table" and self.cur is not None:
            self.tables.append(self.cur)
            self.cur = None

    def handle_data(self, d):
        if self.cell is not None:
            self.cell.append(d)


def num(s):
    s = s.replace(",", "").replace("%", "").replace("₹", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def parse(path):
    h = open(path, encoding="utf-8", errors="ignore").read()
    out = {}
    i = h.find('id="top-ratios"')
    txt = re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", h[i:i + 4000]))
    for k, pat in [("mcap", r"Market Cap ₹ ([\d,\.]+) Cr"), ("price", r"Current Price ₹ ([\d,\.]+)"),
                   ("pe", r"Stock P/E ([\d,\.]+)"), ("bv", r"Book Value ₹ ([\d,\.\-]+)"),
                   ("dy", r"Dividend Yield ([\d\.]+) %"), ("roce", r"ROCE ([\d\.\-]+) %"),
                   ("roe", r"ROE ([\d\.\-]+) %"), ("hilo", r"High / Low ₹ ([\d,\.]+ / [\d,\.]+)")]:
        m = re.search(pat, txt)
        out[k] = (m.group(1) if k == "hilo" else num(m.group(1))) if m else None
    m = re.search(r"<title>(.*?)</title>", h, re.S)
    out["title"] = m.group(1).strip() if m else ""
    p = Tables()
    p.feed(h)
    for sec, cls, rows in p.tables:
        if not rows:
            continue
        if "ranges-table" in cls:
            out.setdefault("ranges", {})[rows[0][0]] = {r[0].rstrip(":"): r[1] for r in rows[1:] if len(r) > 1}
            continue
        if sec in ("quarters", "profit-loss", "balance-sheet", "cash-flow", "ratios", "shareholding") and "data-table" in cls:
            key = sec if sec not in out else sec + "_2"
            hdr = rows[0][1:]
            body = {}
            for r in rows[1:]:
                if len(r) < 2:
                    continue
                lab = r[0].replace("+", "").strip()
                body[lab] = [num(x) for x in r[1:]]
            out[key] = {"cols": hdr, "rows": body}
        if sec == "peers" and "data-table" in cls:
            out["peers"] = rows
    return out


raw, dst = sys.argv[1], sys.argv[2]
res = {}
for f in sorted(os.listdir(raw)):
    if f.endswith(".html"):
        res[f[:-5]] = parse(os.path.join(raw, f))
json.dump(res, open(dst, "w"), indent=0)
print(len(res), "parsed")
