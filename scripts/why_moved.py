"""Why it moved (board upgrade B4): split each reading's month-over-month score change into indicator contributions.

Every engine writes a `pulls` column in its score log: for each indicator, effective weight x (indicator score - 50).
The pulls sum to (score - 50), so the change between the last two months is exactly the sum of the changes in pull
(change x weight), plus a small remainder from rounding, inputs that appeared or disappeared, and thin-bucket shrinkage.

explain() returns {item id: {"from", "to", "prev", "score", "change", "top": [{"name", "delta"}...], "other"}} for every
reading with two months of pulls. Display only: it never changes a score. Standard library only.
"""
import csv, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, 'models')
# score log -> (item id prefix, key column or None, score column)
LOGS = [('gold-score-log.csv', 'GOLD', None, 'oscillator'), ('nifty-score-log.csv', 'NIFTY50', None, 'oscillator'),
        ('btc-score-log.csv', 'BTC', None, 'oscillator'), ('altcoin-score-log.csv', 'CRY_', 'coin', 'oscillator'),
        ('commodities-score-log.csv', 'CMD_', 'commodity', 'oscillator'), ('nifty-sectors-score-log.csv', 'SEC_', 'index', 'absolute'),
        ('nifty-factors-score-log.csv', 'FAC_', 'index', 'absolute'), ('global-indices-score-log.csv', 'GLB_', 'index', 'five_yr'),
        ('nifty500-stocks-score-log.csv', 'STK_', 'ticker', 'score'), ('fixed-income-score-log.csv', 'FI_', 'instrument', 'oscillator'),
        ('carry-score-log.csv', 'CRY_', 'strategy', 'oscillator'), ('real-assets-score-log.csv', 'RE_', 'key', 'oscillator')]


def decompose(prev_pulls, pulls, prev, score, n=3):
    keys = set(prev_pulls) | set(pulls)
    d = {k: pulls.get(k, 0.0) - prev_pulls.get(k, 0.0) for k in keys}
    top = sorted((x for x in d.items() if abs(x[1]) >= 0.05), key=lambda x: -abs(x[1]))[:n]
    change = score - prev
    return {'change': round(change, 1), 'top': [{'name': k, 'delta': round(v, 1),
                                                   'note': 'new input' if k not in prev_pulls else 'input dropped' if k not in pulls else ''}
                                                  for k, v in top],
            'other': round(change - sum(v for _, v in top), 1)}


def explain(models_dir=M):
    out = {}
    for f, pre, key, col in LOGS:
        p = os.path.join(models_dir, f)
        if not os.path.exists(p):
            continue
        rows = list(csv.DictReader(open(p, encoding='utf-8')))
        if not rows or 'pulls' not in rows[0]:
            continue
        by = {}
        for r in rows:
            by.setdefault(r[key] if key else '', []).append(r)
        for k, rs in by.items():
            rs = sorted((r for r in rs if r.get('pulls') and r.get(col) not in ('', None)), key=lambda r: r['month'])
            if len(rs) < 2:
                continue
            a, b = rs[-2], rs[-1]
            try:
                e = decompose(json.loads(a['pulls']), json.loads(b['pulls']), float(a[col]), float(b[col]))
            except (ValueError, TypeError):
                continue
            out[pre + k if key else pre] = dict(e, **{'from': a['month'], 'to': b['month'], 'prev': float(a[col]), 'score': float(b[col])})
    return out


def text(w, n=3):
    """'P/E +2.1, FII flow -1.0, VIX +0.6' for alerts and notes."""
    if not w or not w.get('top'):
        return ''
    return ', '.join(f"{t['name']} {t['delta']:+.1f}" for t in w['top'][:n])


if __name__ == '__main__':
    ex = explain()
    print(len(ex), 'readings explained')
    for k in ('GOLD', 'NIFTY50', 'BTC', 'CMD_NATGAS', 'CRY_SOL'):
        if k in ex:
            print(k, ex[k]['from'], '->', ex[k]['to'], ex[k]['change'], '|', text(ex[k]), '| other', ex[k]['other'])
