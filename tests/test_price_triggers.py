"""Price triggers (scripts/price_triggers.py): the price where a reading would change band if only its price moved."""
import csv, math, os
import pytest
import price_triggers as pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_crossing_on_a_smooth_score():
    f = lambda p: 50 + 40 * math.log(p / 100)          # richer as the price rises; 58 at the run price
    p0 = 100 * math.exp(8 / 40)
    down, up = pt.crossing(f, p0, 'Hold', -1), pt.crossing(f, p0, 'Hold', +1)
    assert down['band'] == 'Accumulate' and abs(f(down['price']) - 50) < 0.05
    assert up['band'] == 'Trim' and abs(f(up['price']) - 65) < 0.05
    assert down['move_pct'] < 0 < up['move_pct']


def test_no_crossing_inside_the_search():
    assert pt.crossing(lambda p: 25.0, 100.0, 'Buy', -1) is None
    assert pt.crossing(lambda p: 25.0, 100.0, 'Buy', +1) is None


def test_nearest_crossing_when_score_turns():
    # score rises then falls with price: the first crossing upward is reported, not a later one
    f = lambda p: 60 + 10 * math.sin((p - 100) / 10)
    up = pt.crossing(f, 100.0, 'Hold', +1)
    assert up and up['band'] == 'Trim' and up['move_pct'] < 15


@pytest.fixture(scope='module')
def real():
    return pt.triggers()


def test_triggers_reproduce_published_scores(real):
    logs = {'GOLD': 'gold-score-log.csv', 'NIFTY50': 'nifty-score-log.csv', 'BTC': 'btc-score-log.csv'}
    assert set(pt.READINGS) <= set(real)
    for rid, f in logs.items():
        last = list(csv.DictReader(open(os.path.join(ROOT, 'models', f))))[-1]
        assert real[rid]['month'] == last['month'] and abs(real[rid]['score'] - float(last['oscillator'])) < 0.06, rid


def test_trigger_prices_change_the_band(real):
    import os as _os
    cwd = _os.getcwd(); _os.chdir(pt.M)
    try:
        for rid, t in real.items():
            f = pt.Scorer(rid)
            for side in ('down', 'up'):
                x = t[side]
                if x:
                    assert pt.band(f(x['price'])) == x['band'] != t['band'], (rid, side)
                    assert pt.band(f(x['price'] * (1 - 0.002 * (1 if side == 'up' else -1)))) == t['band'], (rid, side)
    finally:
        _os.chdir(cwd)
