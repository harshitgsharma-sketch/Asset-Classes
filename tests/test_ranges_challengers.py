"""Score ranges (scripts/score_ranges.py) and challenger engines (scripts/research/challengers.py)."""
import csv, json, os, sys
import numpy as np
import pandas as pd
import pytest
import score_ranges as sr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'research'))
import challengers as ch  # noqa: E402


# ------------------------------------------------------------------ parts and ranges
@pytest.mark.parametrize('log,pre,key,col,fam', sr.LOGS)
def test_parts_rebuild_the_score(frozen_models, log, pre, key, col, fam):
    d = pd.read_csv(os.path.join(frozen_models, log))
    assert 'parts' in d, f'{log} has no parts column'
    d = d[d.parts.notna() & d[col].notna()]
    lin = d.parts.map(lambda x: 50 + sum(e * (s - 50) for _, e, s in json.loads(x).values()))
    err = (d[col] - lin).abs()
    # asset classes: own_model and blends sit outside the valuation score; rounding of driver scores elsewhere
    assert err.max() < 0.6, (log, err.max())


def test_parts_match_pulls(frozen_models):
    d = pd.read_csv(os.path.join(frozen_models, 'gold-score-log.csv'))
    for p, q in zip(d.parts, d.pulls):
        p, q = json.loads(p), json.loads(q)
        assert set(p) == set(q)
        for k in p:
            assert abs(p[k][1] * (p[k][2] - 50) - q[k]) < 0.011


def test_no_jitter_returns_the_score():
    parts = {'a': ['V', 0.3, 80.0], 'b': ['V', 0.2, 30.0], 'c': ['T', 0.5, 55.0]}
    x = sr.draw(61.2, parts, np.random.default_rng(1), n=50, anchors=False, weights=False)
    assert np.allclose(x, 61.2)


def test_jitter_is_bounded_and_deterministic():
    parts = {'a': ['V', 0.3, 80.0], 'b': ['V', 0.2, 30.0], 'c': ['T', 0.5, 55.0]}
    x1 = sr.draw(57.0, parts, np.random.default_rng(7), n=2000)
    x2 = sr.draw(57.0, parts, np.random.default_rng(7), n=2000)
    assert np.array_equal(x1, x2)
    assert 1 <= x1.min() and x1.max() <= 100
    # anchors move at most 10% of the span (about 11 points at the far end), weights at most 1.5x: no wild draws
    assert np.abs(x1 - 57.0).max() < 25
    r = sr.summarise(57.0, x1)
    assert r['lo'] <= 57.0 <= r['hi'] and r['borderline'] == (r['same_band_pct'] < sr.FIRM)


def test_weights_keep_bucket_shares_when_one_bucket():
    # one bucket, all inputs at the same score: weights cannot move it
    parts = {'a': ['V', 0.5, 70.0], 'b': ['V', 0.5, 70.0]}
    x = sr.draw(70.0, parts, np.random.default_rng(3), n=200, anchors=False)
    assert np.allclose(x, 70.0)


def test_ranges_cover_the_board(frozen_models):
    rs = sr.ranges(frozen_models, n=200)
    assert {'GOLD', 'NIFTY50', 'BTC', 'CMD_NATGAS', 'SEC_IT', 'CRY_ETH'} <= set(rs)
    for k, r in rs.items():
        assert r['lo'] <= r['hi'], k


# ------------------------------------------------------------------ challengers
def test_mult_rule():
    assert ch.mult(np.nan) == 1.0 and ch.mult(-0.3) == 1.0 and ch.mult(-0.10) == 1.0
    assert ch.mult(0.0) == 0.5 and ch.mult(0.10) == 0.0 and ch.mult(0.5) == 0.0


def _synthetic(T=120, seed=0):
    rng = np.random.default_rng(seed)
    months = [str(p) for p in pd.period_range('2010-01', periods=T, freq='M')]
    s = rng.uniform(1, 100, T)
    f = -0.004 * s + rng.normal(0, 0.1, T)
    f[-12:] = np.nan
    return {'id': 'X', 'name': 'X', 'model': 'x', 'months': months, 'f12': f, 'min_live': 1, 'thin': None,
            'bucket_w': {'V': 1.0}, 'inputs': [('i1', 'input', 'V', 1.0, s)]}


def test_walk_forward_uses_no_future_outcomes():
    r = _synthetic()
    base = ch.wf_rhos([r])[0]['i1']
    t = 80
    r2 = dict(r, f12=r['f12'].copy())
    r2['f12'][t - 11:] = -r2['f12'][t - 11:]          # change every outcome not yet known at month t
    again = ch.wf_rhos([r2])[0]['i1']
    assert np.allclose(base[:t + 1], again[:t + 1], equal_nan=True)
    assert np.isnan(base[:ch.MIN_KNOWN + 11]).all()     # needs 36 known outcomes first
    assert base[-1] < -0.3                              # the synthetic input does rank returns


def test_ledger_is_append_only(tmp_path, monkeypatch):
    monkeypatch.setattr(ch, 'OUT', str(tmp_path))
    monkeypatch.setattr(ch, 'published', lambda model: {('', '2026-12'): 50.0})
    res = [{'id': 'GOLD', 'name': 'Gold', 'model': 'gold', 'month': '2026-12',
            'latest': {'live': 48.0, 'walk_forward': 44.0, 'court_strict': None}}]
    import datetime
    assert ch.ledger(res, datetime.date(2027, 1, 4)) == 0     # before the monthly model run is in: nothing frozen
    assert ch.ledger(res, datetime.date(2027, 1, 5)) == 1
    res[0]['latest']['walk_forward'] = 10.0            # a later run must not rewrite the month
    assert ch.ledger(res, datetime.date(2027, 1, 6)) == 0
    rows = list(csv.DictReader(open(tmp_path / 'ledger.csv')))
    assert len(rows) == 1 and float(rows[0]['walk_forward']) == 46.0 and rows[0]['court_strict'] == ''
