"""Official feeds in place of hand research, behind a flag (board upgrade A3).

models/official/official-feeds.json {"nifty": {"enabled": false, ...}} decides whether the Nifty 50 engine
uses these values. Off by default: switch on only after the shadow comparison
(research/official-feeds/shadow.md, scripts/official_shadow.py) has been reviewed.

For each Nifty input row the official value is taken at the row's retrieval date (the latest date in its
source text; month-end for reconstructed rows):
  eps_ttm      Nifty / NSE trailing P/E           (so i02 is NSE's P/E)          NSE Indices
  i23          NSE P/B                                                            NSE Indices
  i34          NSE dividend yield                                                 NSE Indices
  i16          Midcap 150 P/E / Nifty 50 P/E      (was blank: feed missing)       NSE Indices
  fii_net_kcr  NSDL FPI equity net investment, finished months, Rs '000 cr        NSDL
  mf_net_kcr   AMFI equity net inflow, latest month published by then, Rs '000 cr AMFI
  i09          share of ~500 Nifty 500 stocks above their 150-day EMA (proxy for   Yahoo closes
               "% above 200-DMA"; was blank: feed missing); 2 years of history only
"""
import csv, datetime, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OFF = os.path.join(HERE, 'official')
NSE = os.path.join(HERE, 'nse-history')
FLAGS = os.path.join(OFF, 'official-feeds.json')
MON = {m: i for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], 1)}
NIFTY_FIELDS = ('eps_ttm', 'i23', 'i34', 'i16', 'fii_net_kcr', 'mf_net_kcr', 'i09')


def flags():
    try:
        return json.load(open(FLAGS))
    except Exception:
        return {}


def enabled(model):
    return bool(flags().get(model, {}).get('enabled'))


def _rows(p):
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _date(text, month):
    best = None
    for dd, mm, yy in re.findall(r'(\d{1,2})[- ]([A-Za-z]{3})[a-z]*[- ](\d{4}|\d{2})\b', str(text or '')):
        if mm.lower() in MON:
            try:
                d = datetime.date(int(yy) + (2000 if len(yy) == 2 else 0), MON[mm.lower()], int(dd))
            except ValueError:
                continue
            best = d if best is None or d > best else best
    y, m = map(int, month.split('-'))
    month_end = datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)
    return min(best, month_end) if best else month_end


def _at(series, d, max_days=10):
    hit = None
    for ds, v in series:
        if ds <= d.isoformat():
            hit = (ds, v)
        else:
            break
    return hit[1] if hit and (d - datetime.date.fromisoformat(hit[0])).days <= max_days else None


class Feeds:
    def __init__(self):
        n50 = sorted(_rows(os.path.join(NSE, 'nifty50_weekly.csv')) + _rows(os.path.join(NSE, 'nifty50_monthly.csv')), key=lambda r: r['date'])
        self.pe = [(r['date'], _f(r['pe'])) for r in n50 if _f(r.get('pe'))]
        self.pb = [(r['date'], _f(r['pb'])) for r in n50 if _f(r.get('pb'))]
        self.dy = [(r['date'], _f(r['div_yield'])) for r in n50 if _f(r.get('div_yield'))]
        mid = sorted((r['date'], _f(r['pe'])) for f in ('board_indices_weekly.csv', 'board_indices_monthly.csv', 'board_indices_latest.csv')
                     for r in _rows(os.path.join(NSE, f)) if r['index'] == 'MIDCAP150' and _f(r.get('pe')))
        self.mid = mid
        self.fpi = {r['month']: r for r in _rows(os.path.join(OFF, 'nsdl-fpi-monthly.csv'))}
        self.amfi = {r['month']: _f(r['eq_net_cr']) for r in _rows(os.path.join(HERE, 'amfi-thematic-monthly.csv'))}
        self.breadth = sorted((r['week'], _f(r['pct_above_ema150'])) for r in _rows(os.path.join(OFF, 'breadth-weekly.csv')))

    def nifty_row(self, month, source, nifty):
        d = _date(source, month)
        y, m = map(int, month.split('-'))
        month_end = datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)
        out = {}
        pe = _at(self.pe, d)
        if pe and nifty:
            out['eps_ttm'] = round(nifty / pe, 2)
        for k, s in (('i23', self.pb), ('i34', self.dy)):
            v = _at(s, d)
            if v is not None:
                out[k] = v
        mid = _at(self.mid, d)
        if mid and pe:
            out['i16'] = round(mid / pe, 3)
        f = self.fpi.get(month)
        if f and not f.get('partial') and d >= month_end - datetime.timedelta(days=3):
            out['fii_net_kcr'] = round(_f(f['equity_cr']) / 1000, 2)
        use = month if d >= month_end + datetime.timedelta(days=12) else f'{y - (m == 1)}-{(m - 2) % 12 + 1:02d}'
        if self.amfi.get(use) is not None:
            out['mf_net_kcr'] = round(self.amfi[use] / 1000, 2)
        b = _at(self.breadth, d, max_days=8)
        if b is not None:
            out['i09'] = b
        return out


def apply_nifty(df, force=False, fields=NIFTY_FIELDS):
    """Return df with official values swapped in where available (a copy); unchanged unless enabled or forced."""
    if not (force or enabled('nifty')):
        return df
    fields = fields if force else flags().get('nifty', {}).get('fields', fields)
    F = Feeds()
    df = df.copy()
    for i, r in df.iterrows():
        o = F.nifty_row(str(r['month']), r.get('source'), _f(r.get('nifty')))
        for k, v in o.items():
            if k in fields and k in df.columns:
                df.at[i, k] = v
    return df
