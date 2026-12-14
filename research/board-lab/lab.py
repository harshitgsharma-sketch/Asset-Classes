"""Shared loaders and helpers for the board-lab research scripts.

Everything here is point-in-time: a score for month t uses only data up to t.
Data: models/nse-history/nse_sector_data.csv (NSE month-end TRI, P/E, P/B, dividend yield,
2005-2026) and data/nifty_gold.json (Nifty 50 TRI / gold in INR, 2005-2026).
"""
import os, json, math
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NSE = os.path.join(ROOT, 'models', 'nse-history', 'nse_sector_data.csv')

# index key: (valuation series, TRI series, yardstick, label)
# Yardsticks follow the sectors model (P/B for banks and cyclicals, P/E elsewhere); Nifty 50 blends both.
INDICES = {
    'NIFTY50':  ('pe_large',   'tri_large',  'blend', 'Nifty 50'),
    'MIDCAP':   ('pe_mid100',  'tri_mid',    'pb',    'Midcap 150 (Midcap 100 valuation)'),
    'SMALLCAP': ('pe_small100','tri_small',  'pb',    'Smallcap 250 (Smallcap 100 valuation)'),
    'BANK':     ('pe_bank',    'tri_bank',   'pb',    'Nifty Bank'),
    'IT':       ('pe_it',      'tri_it',     'pe',    'Nifty IT'),
    'FMCG':     ('pe_fmcg',    'tri_fmcg',   'pe',    'Nifty FMCG'),
    'PHARMA':   ('pe_pharma',  'tri_pharma', 'pe',    'Nifty Pharma'),
    'METAL':    ('pe_metal',   'tri_metal',  'pb',    'Nifty Metal'),
    'REALTY':   ('pe_realty',  'tri_realty', 'pb',    'Nifty Realty'),
    'AUTO':     ('pe_auto',    'tri_auto',   'pb',    'Nifty Auto'),
}
BANDS = [('Strong buy', 0, 20), ('Buy', 20, 35), ('Accumulate', 35, 50), ('Hold', 50, 65), ('Trim', 65, 80), ('Exit', 80, 101)]


def band(s):
    if s is None or (isinstance(s, float) and math.isnan(s)):
        return None
    for b, lo, hi in BANDS:
        if s <= hi:
            return b
    return 'Exit'


def load_nse():
    """Wide monthly frame: columns '<series>_v1/_v2/_v3', index = month period."""
    d = pd.read_csv(NSE)
    d['month'] = pd.to_datetime(d['date']).dt.to_period('M')
    d = d.drop_duplicates(['series', 'month'], keep='last')
    out = {}
    for s, g in d.groupby('series'):
        g = g.set_index('month').sort_index()
        for v in ('v1', 'v2', 'v3'):
            x = pd.to_numeric(g[v], errors='coerce')
            if x.notna().any():
                out[f'{s}_{v}'] = x
    w = pd.DataFrame(out).sort_index()
    return w


def pit_pct(x, window=120, min_n=60):
    """Point-in-time percentile (0-100) of each value within its trailing window (inclusive)."""
    vals = x.values
    out = np.full(len(vals), np.nan)
    for i in range(len(vals)):
        if np.isnan(vals[i]):
            continue
        lo = max(0, i - window + 1)
        h = vals[lo:i + 1]
        h = h[~np.isnan(h)]
        if len(h) < min_n:
            continue
        out[i] = (np.sum(h < vals[i]) + 0.5 * np.sum(h == vals[i])) / len(h) * 100
    return pd.Series(out, index=x.index)


BREAK = pd.Period('2023-09', 'M')  # NSE moved index P/B from standalone to consolidated book value


def splice_pb(pb, tri):
    """Scale pre-Sep-2023 P/B by the part of the Aug->Sep 2023 jump that the price move does not explain.
    Applied only when that unexplained jump exceeds 5% (Nifty 50, IT, FMCG, Auto, Pharma; not Mid, Metal)."""
    a, b = BREAK - 1, BREAK
    if a not in pb.index or b not in pb.index or pd.isna(pb[a]) or pd.isna(pb[b]):
        return pb
    f = (pb[b] / pb[a]) / (tri[b] / tri[a])
    if abs(f - 1) <= 0.05:
        return pb
    out = pb.copy()
    out[out.index < BREAK] *= f
    return out


def panel(min_n=60):
    """Long panel, one row per index-month: valuation score (1-100), yardsticks, returns, state features."""
    w = load_nse()
    nifty_tri = w['tri_large_v1']
    rows = []
    for key, (vs, ts, yard, label) in INDICES.items():
        if f'{ts}_v1' not in w or f'{vs}_v1' not in w:
            continue
        tri = w[f'{ts}_v1']
        pe = w[f'{vs}_v1'].where(lambda s: (s > 0) & (s < 80))  # loss-year P/E is meaningless
        pb = splice_pb(w[f'{vs}_v2'], tri)
        dy = w.get(f'{vs}_v3')
        pe_p, pb_p = pit_pct(pe, min_n=min_n), pit_pct(pb, min_n=min_n)
        dy_p = pit_pct(dy, min_n=min_n) if dy is not None else pd.Series(np.nan, index=w.index)
        if yard == 'pe':
            val = pe_p
        elif yard == 'pb':
            val = pb_p
        else:
            val = pd.concat([pe_p, pb_p], axis=1).mean(axis=1, skipna=False)
        val = val.clip(1, 100)
        f = pd.DataFrame({'key': key, 'label': label, 'tri': tri, 'pe': pe, 'pb': pb,
                          'dy': dy if dy is not None else np.nan,
                          'val': val, 'pe_pct': pe_p, 'pb_pct': pb_p, 'dy_pct': dy_p})
        f['nifty_tri'] = nifty_tri
        # state features (all trailing)
        f['mom12'] = tri / tri.shift(12) - 1
        f['mom36'] = (tri / tri.shift(36)) ** (1 / 3) - 1
        f['ma10_gap'] = tri / tri.rolling(10).mean() - 1
        hi = tri.cummax()
        f['dd'] = tri / hi - 1
        f['rs12'] = (tri / tri.shift(12)) / (nifty_tri / nifty_tri.shift(12)) - 1
        eps = tri / pe  # earnings proxy (TRI / P/E; includes reinvested dividends, so a slight upward drift)
        f['eps_g12'] = eps / eps.shift(12) - 1
        f['pe_chg12'] = pe / pe.shift(12) - 1
        # forward returns (absolute, annualised for >12m) and relative to Nifty 50
        for h in (12, 36, 60):
            fwd = tri.shift(-h) / tri
            nf = nifty_tri.shift(-h) / nifty_tri
            yrs = h / 12
            f[f'fwd{h}'] = fwd ** (1 / yrs) - 1 if h > 12 else fwd - 1
            f[f'rel{h}'] = (fwd / nf) ** (1 / yrs) - 1 if h > 12 else fwd / nf - 1
            f[f'cum{h}'] = fwd - 1
        # worst point over the next 36 months (for downside / loss probabilities)
        fut_min = pd.Series([tri.iloc[i + 1:i + 37].min() if i + 36 < len(tri) else np.nan for i in range(len(tri))], index=tri.index)
        f['mdd36'] = fut_min / tri - 1
        rows.append(f.reset_index().rename(columns={'index': 'month'}))
    p = pd.concat(rows, ignore_index=True)
    p['band'] = p['val'].map(band)
    return p


def gold_inr():
    """Monthly gold price in INR (index units), from the Nifty-to-gold ratio file: gold = Nifty TRI / ratio."""
    d = json.load(open(os.path.join(ROOT, 'data', 'nifty_gold.json')))
    h = pd.DataFrame(d['history'], columns=['month', 'ratio', 'pct'][:len(d['history'][0])])
    h['month'] = pd.PeriodIndex(h['month'], freq='M')
    h = h.set_index('month')
    w = load_nse()
    h['nifty_tri'] = w['tri_large_v1']
    h['gold'] = h['nifty_tri'] / h['ratio']
    return h


def save(name, obj):
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w') as fh:
        json.dump(obj, fh, indent=1, default=lambda x: None if (isinstance(x, float) and math.isnan(x)) else (x.item() if hasattr(x, 'item') else str(x)))
    return out


def r(x, d=3):
    try:
        x = float(x)
        return None if math.isnan(x) else round(x, d)
    except Exception:
        return None
