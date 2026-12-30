"""Indian economy: 10 macro and 10 micro indicators, a 0-100 health score per indicator, per view and overall,
and how it has moved quarter by quarter.

This is NOT a valuation reading and does not use the board's band scale: here 100 = strong economy, 0 = weak.
Each indicator is scored on a straight line between a "weak" and a "strong" anchor (below), clipped to 0-100.
The anchors are judgment calls set from India's own record of the last decade, written down here so they can
be argued with. A view's score is the mean of the indicators that have a value that quarter; the overall score
is the mean of the two views. A quarter still in progress uses the months published so far.

Data: knowledge/india-economy-quarterly.csv (hand-researched, one row per indicator and quarter, with source
and URL; most values come from the Finance Ministry's Monthly Economic Review). Updated by hand each month.

  python3 scripts/india_economy.py      # prints the table and writes research/india-economy/README.md
build_signals.py imports build() and puts the result in data/signals.json under "economy".
"""
import csv, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'knowledge', 'india-economy-quarterly.csv')
OUT = os.path.join(ROOT, 'research', 'india-economy')

# id: (view, name, unit, weak, strong, what it tells you). weak -> 0, strong -> 100. 'target' scores distance from 4%.
IND = {
    # ---- macro: the economy as a whole
    'gdp':      ('macro', 'Real GDP growth', '% YoY', 5.5, 8.5, 'Output of the whole economy, after inflation.'),
    'cpi':      ('macro', 'CPI inflation', '% YoY', 'target', None, 'Best at the RBI\'s 4% target; too low or too high both score worse.'),
    'iip':      ('macro', 'Industrial production (IIP)', '% YoY', 0, 8, 'Factory, mining and power output.'),
    'core':     ('macro', 'Core industries', '% YoY', 0, 8, 'Coal, steel, cement, power, refinery products and four others.'),
    'credit':   ('macro', 'Bank credit growth', '% YoY', 6, 16, 'Lending by banks. Above ~20% can also mean overheating.'),
    'exports':  ('macro', 'Merchandise exports', '% YoY', -10, 20, 'Goods sold abroad, in dollars.'),
    'gst':      ('macro', 'GST collections', '% YoY', 0, 15, 'Tax on spending: a read on consumption and compliance.'),
    'fxcover':  ('macro', 'FX reserves, months of imports', 'months', 7, 12, 'Buffer against a rupee or oil shock.'),
    'inr':      ('macro', 'Rupee vs US dollar over the quarter', '% (+ = weaker)', 4, -2, 'A falling rupee raises import costs.'),
    'gsec':     ('macro', '10-year government bond yield', '%', 7.5, 6.0, 'The economy\'s base borrowing cost.'),
    # ---- micro: activity on the ground (the Finance Ministry's high-frequency indicators)
    'eway':     ('micro', 'E-way bills', '% YoY', 0, 20, 'Goods moved between and within states.'),
    'pmim':     ('micro', 'Manufacturing PMI', 'index', 50, 60, 'Purchasing managers\' survey; 50 = no change.'),
    'pmis':     ('micro', 'Services PMI', 'index', 50, 60, 'The same survey for services firms.'),
    'power':    ('micro', 'Electricity demand', '% YoY', -2, 10, 'Weather moves it too.'),
    'fuel':     ('micro', 'Petrol and diesel use', '% YoY', -2, 8, 'Freight and personal travel.'),
    'port':     ('micro', 'Port cargo', '% YoY', 0, 12, 'Trade volumes at major ports.'),
    'aircargo': ('micro', 'Air cargo', '% YoY', 0, 12, 'High-value trade.'),
    'autourban':('micro', 'Vehicle sales, urban', '% YoY', 0, 20, 'FADA retail registrations.'),
    'autorural':('micro', 'Vehicle sales, rural', '% YoY', 0, 20, 'FADA retail registrations.'),
    'airpax':   ('micro', 'Air passengers', '% YoY', -5, 10, 'Discretionary travel.'),
}


def qlabel(q):   # FY27Q1 -> Q1 FY27 (Apr-Jun 2026)
    fy, n = int(q[2:4]), int(q[-1])
    y = 2000 + fy - (1 if n < 4 else 0)
    return f"Q{n} FY{fy:02d} ({['Apr–Jun', 'Jul–Sep', 'Oct–Dec', 'Jan–Mar'][n - 1]} {y})"


def score(k, v):
    _, _, _, weak, strong, _ = IND[k]
    if weak == 'target':
        s = 100 - 25 * abs(v - 4)
    else:
        s = 100 * (v - weak) / (strong - weak)
    return round(max(0.0, min(100.0, s)), 1)


def word(s):
    return 'strong' if s >= 70 else 'firm' if s >= 55 else 'mixed' if s >= 40 else 'soft' if s >= 25 else 'weak'


def load(path=DATA):
    vals = {}
    for r in csv.DictReader(open(path, encoding='utf-8')):
        if r['indicator'] not in IND:
            raise ValueError(f"unknown indicator {r['indicator']!r} in {path}")
        if not r['source']:
            raise ValueError(f"{r['indicator']} {r['quarter']}: no source")
        vals[(r['indicator'], r['quarter'])] = dict(value=float(r['value']), source=r['source'], url=r['url'], note=r['note'])
    return vals


def build(root=ROOT, path=None):
    vals = load(path or os.path.join(root, 'knowledge', 'india-economy-quarterly.csv'))
    quarters = sorted({q for _, q in vals})
    inds = []
    for k, (view, name, unit, weak, strong, why) in IND.items():
        series = []
        for q in quarters:
            x = vals.get((k, q))
            series.append(None if x is None else dict(q=q, value=x['value'], score=score(k, x['value']),
                                                      source=x['source'], url=x['url'], note=x['note']))
        inds.append(dict(id=k, view=view, name=name, unit=unit, why=why, series=series,
                         scale='4% target' if weak == 'target' else f'{weak} → 0, {strong} → 100'))
    trend = []
    for j, q in enumerate(quarters):
        row = {'q': q, 'label': qlabel(q)}
        for view in ('macro', 'micro'):
            s = [i['series'][j]['score'] for i in inds if i['view'] == view and i['series'][j]]
            row[view] = round(sum(s) / len(s), 1) if s else None
            row[view + '_n'] = len(s)
        row['overall'] = round((row['macro'] + row['micro']) / 2, 1) if row['macro'] is not None and row['micro'] is not None else None
        trend.append(row)
    # like-for-like move into each quarter: only indicators with a reading in both quarters, so a quarter still in
    # progress (fewer readings) is not flattered or punished by what has not been published yet
    for j in range(1, len(trend)):
        mv = {}
        for view in ('macro', 'micro'):
            pairs = [(i['series'][j - 1]['score'], i['series'][j]['score']) for i in inds
                     if i['view'] == view and i['series'][j] and i['series'][j - 1]]
            mv[view] = (sum(b for _, b in pairs) - sum(a for a, _ in pairs)) / len(pairs) if pairs else None
        trend[j]['move'] = round((mv['macro'] + mv['micro']) / 2, 1) if None not in mv.values() else None
        trend[j]['move_macro'], trend[j]['move_micro'] = [None if mv[v] is None else round(mv[v], 1) for v in ('macro', 'micro')]
    now = trend[-1]
    return dict(quarters=quarters, labels=[qlabel(q) for q in quarters], indicators=inds, trend=trend,
                now=dict(now, word=word(now['overall']), change=now.get('move')),
                in_progress=True, note='100 = strong, 0 = weak. Not the board\'s valuation scale. The latest quarter uses the months published so far.')


def report(e):
    L = ['# Indian economy: macro and micro health score', '',
         'Generated by `scripts/india_economy.py` from `knowledge/india-economy-quarterly.csv`. '
         '**100 = strong economy, 0 = weak.** This is not the board\'s valuation scale and it is not a buy or sell signal. Not investment advice.', '',
         '## Score by quarter', '', '| Quarter | Overall | Move, like for like | Macro | Micro |', '|---|---|---|---|---|']
    for t in e['trend']:
        mv = '' if t.get('move') is None else f"{t['move']:+.0f}"
        L.append(f"| {t['label']} | **{t['overall']:.0f}** ({word(t['overall'])}) | {mv} | {t['macro']:.0f} ({t['macro_n']} of 10) | {t['micro']:.0f} ({t['micro_n']} of 10) |")
    n = e['now']
    L += ['', f"The latest quarter is in progress: {n['macro_n']} macro and {n['micro_n']} micro indicators have a reading so far, mostly October alone. "
          f"Like for like (only indicators read in both quarters) it is {n['move']:+.0f} points on the quarter before (macro {n['move_macro']:+.0f}, micro {n['move_micro']:+.0f}). "
          'Treat it as provisional: the festive season fell in October in 2025 and in November in 2026, which distorts single-month comparisons, '
          'and ICRA\'s business activity monitor reported that growth slowed in November.', '']
    for view, title in (('macro', 'Macro: the economy as a whole'), ('micro', 'Micro: activity on the ground')):
        L += [f'## {title}', '', '| Indicator | Scale | ' + ' | '.join(l.split(' (')[0] for l in e['labels']) + ' |', '|---|---|' + '---|' * len(e['labels'])]
        for i in (i for i in e['indicators'] if i['view'] == view):
            cells = [('—' if s is None else f"{s['value']:g} → {s['score']:.0f}") for s in i['series']]
            L.append(f"| {i['name']} ({i['unit']}) | {i['scale']} | " + ' | '.join(cells) + ' |')
        L.append('')
    L += ['Each cell: value → score. "—" = not published yet.', '', '## How it is scored', '',
          'Each indicator is scored on a straight line between a weak anchor (0) and a strong anchor (100), clipped. '
          'CPI inflation scores 100 at the RBI\'s 4% target and loses 25 points per point away from it. The anchors are judgment calls '
          'from India\'s record of the last decade, kept in `scripts/india_economy.py`. A view\'s score is the plain mean of the indicators '
          'that have a reading; the overall score is the mean of macro and micro. No weights were fitted, and the score has no tested link to market returns.', '',
          '## Sources', '',
          'Most values: the Finance Ministry\'s (DEA) Monthly Economic Review; its October 2026 edition has the quarterly high-frequency table. '
          'Market prices (rupee, 10-year yield) and two approximate credit readings come from the board\'s own input log. '
          'Rows marked "check" in `knowledge/india-economy-quarterly.csv` (Oct–Dec 2025 exports and GST) were not in a review the board downloaded and should be confirmed. '
          'Every row carries its source and URL.', '']
    return '\n'.join(L)


if __name__ == '__main__':
    e = build()
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'README.md'), 'w').write(report(e) + '\n')
    for t in e['trend']:
        print(f"{t['label']:28s} overall {t['overall']:5.1f}  macro {t['macro']:5.1f} ({t['macro_n']})  micro {t['micro']:5.1f} ({t['micro_n']})")
