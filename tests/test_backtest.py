import json, os, sys
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'research'))
import backtest as bt


def synthetic(n=120, good=True, seed=1):
    """Price with a slow cycle; a score that is high before falls (good) or random (not good)."""
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    lp = 0.02 * np.sin(2 * np.pi * t / 48) * 20 + rng.normal(0, 0.01, n).cumsum()
    p = np.exp(lp)
    if good:
        y = np.r_[lp[12:] - lp[:-12], np.zeros(12)]
        score = 50 - 45 * np.tanh(y / y[:-12].std())          # cheap (low) before gains
    else:
        score = rng.uniform(1, 100, n)
    months = [bt.add_months('2010-01', k) for k in range(n)]
    return pd.DataFrame({'month': months, 'score': score, 'price': p})


def test_add_months():
    assert bt.add_months('2026-11', 12) == '2027-11'
    assert bt.add_months('2026-11', 59) == '2031-10'


def test_good_score_gets_negative_ic_and_a_grade():
    rng = np.random.default_rng(0)
    rows, s = bt.evaluate({'A': ('A', synthetic(good=True, seed=1)), 'B': ('B', synthetic(good=True, seed=2))}, rng)
    assert s['ic'] < -0.5 and s['p'] < 0.05 and s['gap'] > 0
    assert s['grade'] in ('Evidence', 'Some evidence')


def test_random_score_is_not_evidence():
    rng = np.random.default_rng(0)
    rows, s = bt.evaluate({'A': ('A', synthetic(good=False, seed=3))}, rng)
    assert s['grade'] in ('No evidence', 'Wrong way') or s['p'] >= 0.05


def test_short_history_is_untested():
    rng = np.random.default_rng(0)
    rows, s = bt.evaluate({'A': ('A', synthetic(n=40))}, rng)
    assert s['grade'] == 'Untested'


def test_timing_uses_each_months_own_score():
    # all-cash scores -> zero return whatever the price does; all-in -> buy and hold
    df = synthetic(n=60)
    cash = bt.timing(df.assign(score=99.0))
    full = bt.timing(df.assign(score=1.0))
    assert cash['cagr'] == 0.0 and cash['avg_exposure'] == 0.0
    assert full['cagr'] == full['cagr_hold'] == full['cagr_const']


def test_positions_follow_the_bands():
    assert [bt.position(s) for s in (10, 30, 40, 60, 70, 90)] == [1.0, 1.0, 0.75, 0.5, 0.25, 0.0]


def test_report_covers_all_13_engines():
    d = json.load(open(os.path.join(ROOT, 'research', 'backtest', 'results.json')))
    assert [c['engine'] for c in d['cards']] == [e[0] for e in bt.ENGINES] and len(d['cards']) == 13
    for c in d['cards']:
        g = c['summary']['grade']
        assert g in ('Evidence', 'Some evidence', 'No evidence', 'Wrong way', 'Untested')
        if g == 'Untested' and c['log_from']:
            assert c['testable_from'] == bt.add_months(c['log_from'], 12 + bt.MIN_N - 1)
