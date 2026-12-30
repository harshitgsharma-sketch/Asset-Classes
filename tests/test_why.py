"""Why it moved (scripts/why_moved.py): pulls sum to score - 50, and the split adds up to the change."""
import json, os
import pandas as pd
import pytest
import why_moved as wm


@pytest.mark.parametrize('log,pre,key,col', wm.LOGS)
def test_pulls_sum_to_score_minus_50(frozen_models, log, pre, key, col):
    d = pd.read_csv(os.path.join(frozen_models, log))
    assert 'pulls' in d, f'{log} has no pulls column'
    s = d.pulls.map(lambda x: sum(json.loads(x).values()))
    err = (d[col] - 50 - s).abs()
    assert err.max() < 0.6, (log, err.max())       # drivers rounded to whole points in some engines


def test_explain_adds_up(frozen_models):
    ex = wm.explain(frozen_models)
    assert {'GOLD', 'NIFTY50', 'BTC', 'CMD_NATGAS', 'SEC_IT'} <= set(ex)
    for k, w in ex.items():
        assert abs(sum(t['delta'] for t in w['top']) + w['other'] - w['change']) < 0.11, k
        assert len(w['top']) <= 3
        assert [abs(t['delta']) for t in w['top']] == sorted((abs(t['delta']) for t in w['top']), reverse=True)


def test_decompose_marks_new_inputs():
    e = wm.decompose({'a': 1.0, 'b': -2.0}, {'a': 3.0, 'c': 0.5}, 49.0, 52.5)
    assert e['change'] == 3.5
    assert sorted((t['name'], t['delta'], t['note']) for t in e['top']) == [('a', 2.0, ''), ('b', 2.0, 'input dropped'), ('c', 0.5, 'new input')]
    assert e['top'][-1]['name'] == 'c' and wm.text(e).endswith('c +0.5')
