"""Score ranges (enhancement #2): how much would a reading move if its judgment calls were set a little differently?

Every score on the board rests on two kinds of judgment: each input's cheap and rich anchors (where it scores 1 and
100) and the weights that combine the inputs. Neither is fitted; chapter 8 of the story says so. This script puts a
range on each published score by re-drawing both, many times, inside modest bounds:

  Anchors   each input's cheap and rich anchor moves independently by up to 10% of the cheap-to-rich span
            (uniform). An input scored s sits at u = (s - 1) / 99 of the span, so its new score is
            1 + 99 (u - a) / (1 + b - a), clipped to 1-100, for anchor shifts a (cheap) and b (rich).
  Weights   each input's weight and each bucket's weight is multiplied by a factor between 1/1.5 and 1.5
            (log-uniform), then renormalised, so inputs keep their buckets and buckets keep summing to the same share.

It works from the `parts` column every engine writes next to `pulls`: for each input its bucket, effective weight
(share of the score) and 1-100 score. The linear part of a score is 50 + sum(weight x (score - 50)); a draw's score
is the published score plus the change in that linear part, so vetoes, thin-bucket shrinkage and other non-linear
steps stay as the engine applied them.

Limits, stated in the report: inputs already pinned at 1 or 100 are treated as sitting at the edge (their true
distance past it is unknown), so ranges there are a little too narrow; a range says nothing about whether the inputs
themselves are right. Display only: it never changes a score.

    python3 scripts/score_ranges.py      -> research/score-ranges/README.md and ranges.json
    import score_ranges; score_ranges.ranges()   -> {item id: {...}}   (used by build_signals.py)
"""
import csv, json, math, os, sys, zlib
from datetime import date
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, 'models')
OUT = os.path.join(ROOT, 'research', 'score-ranges')
N = 1000
ANCHOR = 0.10            # anchors move by up to 10% of the cheap-to-rich span
WEIGHT = 1.5             # weights scaled by a factor in [1/1.5, 1.5]
LO, HI = 10, 90          # the range shown: 8 draws in 10 fall inside it
FIRM = 67                # below this share of draws in the published band, the reading is borderline
# score log -> (item id prefix, key column or None, published score column, reader-facing family)
LOGS = [('gold-score-log.csv', 'GOLD', None, 'oscillator', 'Gold'),
        ('nifty-score-log.csv', 'NIFTY50', None, 'oscillator', 'Nifty 50'),
        ('btc-score-log.csv', 'BTC', None, 'oscillator', 'Bitcoin'),
        ('altcoin-score-log.csv', 'CRY_', 'coin', 'oscillator', 'Altcoins'),
        ('commodities-score-log.csv', 'CMD_', 'commodity', 'oscillator', 'Commodities'),
        ('nifty-sectors-score-log.csv', 'SEC_', 'index', 'absolute', 'Sectors and size'),
        ('nifty-factors-score-log.csv', 'FAC_', 'index', 'absolute', 'Factors'),
        ('global-indices-score-log.csv', 'GLB_', 'index', 'five_yr', 'Global indices'),
        ('fixed-income-score-log.csv', 'FI_', 'instrument', 'oscillator', 'Fixed income'),
        ('carry-score-log.csv', 'CRY_', 'strategy', 'oscillator', 'Carry'),
        ('real-assets-score-log.csv', 'RE_', 'key', 'oscillator', 'Real assets'),
        ('asset-classes-score-log.csv', 'AC_', 'asset', 'valuation_score', 'Asset classes'),
        ('nifty500-stocks-score-log.csv', 'STK_', 'ticker', 'score', 'Stocks')]
BANDS = ((20, 'Strong buy'), (35, 'Buy'), (50, 'Accumulate'), (65, 'Hold'), (80, 'Trim'), (101, 'Exit'))


def band(x):
    return next(n for c, n in BANDS if x <= c)


def latest(models_dir=M):
    """(id, family, month, score, parts) for the latest month of every reading that has parts."""
    for f, pre, key, col, fam in LOGS:
        p = os.path.join(models_dir, f)
        if not os.path.exists(p):
            continue
        rows = list(csv.DictReader(open(p, encoding='utf-8')))
        if not rows or 'parts' not in rows[0]:
            continue
        last = {}
        for r in rows:
            if r.get('parts') and r.get(col) not in ('', None) and r[col] != 'nan':
                k = r[key] if key else ''
                if k not in last or r['month'] > last[k]['month']:
                    last[k] = r
        for k, r in last.items():
            try:
                parts = json.loads(r['parts'])
                score = float(r[col])
            except (ValueError, TypeError):
                continue
            if parts and not math.isnan(score):
                yield (pre + k if key else pre), fam, r['month'], score, parts


def draw(score, parts, rng, n=N, anchors=True, weights=True):
    """n alternative scores for one reading."""
    names = list(parts)
    bk = np.array([parts[x][0] for x in names])
    e = np.array([float(parts[x][1]) for x in names])
    s = np.array([float(parts[x][2]) for x in names])
    base = 50 + float((e * (s - 50)).sum())
    if anchors:
        u = (s - 1) / 99
        a = rng.uniform(-ANCHOR, ANCHOR, (n, len(s)))
        b = rng.uniform(-ANCHOR, ANCHOR, (n, len(s)))
        s2 = np.clip(1 + 99 * (u - a) / (1 + b - a), 1, 100)
    else:
        s2 = np.broadcast_to(s, (n, len(s)))
    if weights:
        L = math.log(WEIGHT)
        m = np.exp(rng.uniform(-L, L, (n, len(s))))
        e2 = np.zeros((n, len(s)))
        ub = list(dict.fromkeys(bk))
        Eb = {b_: e[bk == b_].sum() for b_ in ub}
        Mb = {b_: np.exp(rng.uniform(-L, L, n)) for b_ in ub}
        live = [b_ for b_ in ub if Eb[b_] > 0]
        tot = sum(Eb[b_] for b_ in live)
        den = sum(Eb[b_] * Mb[b_] for b_ in live) if live else None
        for b_ in live:
            j = bk == b_
            q = e[j] * m[:, j] / (e[j] * m[:, j]).sum(axis=1, keepdims=True)
            e2[:, j] = q * (Eb[b_] * Mb[b_] / den * tot)[:, None]
    else:
        e2 = np.broadcast_to(e, (n, len(s)))
    lin = 50 + (e2 * (s2 - 50)).sum(axis=1)
    return np.clip(score + lin - base, 1, 100)


def summarise(score, x):
    lo, hi = (float(np.percentile(x, q)) for q in (LO, HI))
    b = band(score)
    same = int(round(100 * float(np.mean([band(v) == b for v in x]))))
    return {'lo': round(lo, 1), 'hi': round(hi, 1), 'width': round(hi - lo, 1),
            'same_band_pct': same,
            'bands': sorted({band(lo), band(hi)}, key=[n for _, n in BANDS].index),
            'borderline': same < FIRM}


def ranges(models_dir=M, n=N):
    out = {}
    for rid, fam, month, score, parts in latest(models_dir):
        rng = np.random.default_rng(zlib.crc32(rid.encode()))
        r = summarise(score, draw(score, parts, rng, n))
        r.update({'family': fam, 'month': month, 'score': round(score, 1), 'band': band(score), 'inputs': len(parts),
                  'width_anchors': summarise(score, draw(score, parts, rng, n, weights=False))['width'],
                  'width_weights': summarise(score, draw(score, parts, rng, n, anchors=False))['width']})
        out[rid] = r
    return out


def report(rs):
    by = {}
    for rid, r in rs.items():
        by.setdefault(r['family'], []).append((rid, r))
    L = ['# Score ranges (shadow)', '',
         f'Enhancement #2. Each score\'s **range if the judgment calls were set a little differently**: every input\'s '
         f'cheap and rich anchors moved by up to {int(ANCHOR * 100)}% of their span, and every input and bucket weight '
         f'scaled by up to {WEIGHT}x either way, {N:,} times. The range is the middle {HI - LO}% of those scores. '
         'Method and limits: [`scripts/score_ranges.py`](../../scripts/score_ranges.py). **Display only: no score changes.**', '',
         f'Latest months, built {date.today().isoformat()}.', '',
         '## By model', '',
         '| Model | Readings | Median range width | Widest | Borderline (under 2 in 3 draws keep the band) | Mostly anchors or weights? |',
         '|---|---|---|---|---|---|']
    for fam, xs in by.items():
        w = [r['width'] for _, r in xs]
        wid = max(xs, key=lambda t: t[1]['width'])
        a = float(np.median([r['width_anchors'] for _, r in xs])); ww = float(np.median([r['width_weights'] for _, r in xs]))
        L.append(f"| {fam} | {len(xs)} | {np.median(w):.1f} pts | {wid[0]} {wid[1]['width']:.1f} | "
                 f"{sum(r['borderline'] for _, r in xs)} of {len(xs)} | "
                 f"{'anchors' if a > 1.25 * ww else 'weights' if ww > 1.25 * a else 'both'} ({a:.1f} vs {ww:.1f}) |")
    head = [(k, r) for k, r in rs.items() if not k.startswith('STK_')]
    L += ['', '## Headline readings', '',
          'Stocks are left out of this table (about 500); they are in `ranges.json`.', '',
          '| Reading | Month | Score | Range | Same band in | Band(s) across the range |', '|---|---|---|---|---|---|']
    for k, r in sorted(head, key=lambda t: (t[1]['family'], t[0])):
        L.append(f"| {k} | {r['month']} | {r['score']} {r['band']} | {r['lo']}–{r['hi']} | {r['same_band_pct']}% of draws | "
                 f"{' / '.join(r['bands'])}{' **(borderline)**' if r['borderline'] else ''} |")
    nb = sum(r['borderline'] for _, r in head)
    L += ['', '## Reading it', '',
          f'- {nb} of {len(head)} headline readings are borderline: in more than 1 draw in 3, modest changes to the '
          'judgment calls put them in a neighbouring band. Treat their band as "between", not as a firm call.',
          '- A range that crosses a band line but keeps the band in 2 of 3 draws or more is not called borderline: '
          'most readings sit within a few points of some line.',
          '- A narrow range means the score is robust to the anchors and weights, **not** that it is right: the inputs '
          'themselves can still mislead (see the [model court](../model-court/README.md)).',
          '- Inputs already at 1 or 100 are treated as sitting on the edge, so ranges for readings with many pinned '
          'inputs are a little too narrow.',
          '- Ranges cover the linear part of each score. Vetoes, euphoria rules and thin-bucket shrinkage stay as the '
          'engine applied them.', '']
    return '\n'.join(L)


def main():
    rs = ranges()
    os.makedirs(OUT, exist_ok=True)
    json.dump({'about': 'Score ranges (enhancement #2): P10-P90 of each latest score under anchor and weight jitter. '
                        'Display only.', 'draws': N, 'anchor_jitter': ANCHOR, 'weight_factor': WEIGHT,
               'percentiles': [LO, HI], 'ranges': rs},
              open(os.path.join(OUT, 'ranges.json'), 'w'), indent=1)
    open(os.path.join(OUT, 'README.md'), 'w').write(report(rs))
    print(f'{len(rs)} readings; borderline {sum(r["borderline"] for r in rs.values())}', file=sys.stderr)


if __name__ == '__main__':
    main()
