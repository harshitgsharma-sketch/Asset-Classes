"""Golden tests: each engine on frozen inputs must reproduce the recorded scores for 3 known months.

A failure means a code change moved a score. If that was intended, review the change, then
re-record with `python3 tests/make_golden.py` and say so in the PR (before/after table).
"""
import json, math, os
import pandas as pd
import pytest
import engine_harness as H

GOLD = json.load(open(H.GOLDEN))


def same(a, b):
    if a is None or b is None:
        return a is None and b is None
    try:
        fa, fb = float(a), float(b)
    except (TypeError, ValueError):
        return str(a) == str(b)
    if math.isnan(fa) or math.isnan(fb):
        return math.isnan(fa) and math.isnan(fb)
    return abs(fa - fb) <= 1e-6 * max(1.0, abs(fa))


@pytest.mark.parametrize('log', sorted(GOLD))
def test_engine_reproduces_golden_scores(frozen_models, log):
    g = GOLD[log]
    df = pd.read_csv(os.path.join(frozen_models, log), dtype={'month': str})
    keys = g['keys']
    got = {tuple(str(r[k]) for k in keys): r for r in df.to_dict('records')}
    assert g['rows'], f'no golden rows for {log}'
    bad = []
    for want in g['rows']:
        k = tuple(str(want[c]) for c in keys)
        assert k in got, f'{log}: row {k} missing'
        have = got[k]
        for c, v in want.items():
            hv = have.get(c)
            hv = None if (isinstance(hv, float) and math.isnan(hv)) else hv
            if not same(v, hv):
                bad.append(f'{k} {c}: golden {v!r} now {hv!r}')
    assert not bad, f'{log} ({g["engine"]}_oscillator.py) moved:\n  ' + '\n  '.join(bad[:20])


def test_golden_covers_every_engine():
    assert {v['engine'] for v in GOLD.values()} == set(H.ORDER)
    for log, v in GOLD.items():
        assert len({r['month'] for r in v['rows']}) >= min(2, len(v['rows'])), log
