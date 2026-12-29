"""Model court and band evidence (scripts/research/model_court.py, band_evidence.py): the statistics behave."""
import json, os, sys
import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts', 'research'))
import model_court as mc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_holm_matches_definition():
    adj = mc.holm([0.01, 0.04, 0.03, 0.5])
    assert np.allclose(adj, [0.04, 0.09, 0.09, 0.5])


def test_iaaft_keeps_values():
    x = np.cumsum(np.random.default_rng(1).normal(size=120))
    y = mc.iaaft(x, np.random.default_rng(2))
    assert np.allclose(np.sort(x), np.sort(y)) and not np.allclose(x, y)


def _case(signal, price):
    return {'model': 't', 'key': 'x', 'name': 'x', 'bucket': 'Valuation', 'weight': 1.0,
            'pairs': [(np.asarray(signal, float), mc.fwd(price))]}


def test_court_finds_a_real_valuation_signal_and_not_noise(monkeypatch):
    monkeypatch.setattr(mc, 'N_SUR', 200)
    rng = np.random.default_rng(5)
    n = 400
    val = np.zeros(n)
    for t in range(1, n):                       # slow mean-reverting valuation
        val[t] = 0.95 * val[t - 1] + rng.normal(0, 0.05)
    price = np.exp(np.cumsum(-0.1 * val + rng.normal(0, 0.03, n)))   # rich -> lower later returns
    real = mc.judge(_case(50 + 300 * val, price))
    noise = mc.judge(_case(50 + 300 * np.roll(val, 150)[::-1], price))
    assert real['rho'] < -0.2 and real['p'] < 0.05 and real['wf']['edge'] > 0
    assert noise['p'] > 0.05 or noise['p_wrong'] < 0.05


def test_short_history_is_untested():
    c = mc.judge(_case(np.r_[np.full(80, np.nan), np.arange(20.0)], np.linspace(1, 2, 100)))
    c['p_holm'] = None
    assert mc.verdict(c) == 'untested' and mc.MULT['untested'] == 1.0


def test_verdict_rules():
    base = {'p': 0.001, 'p_wrong': 0.999, 'p_holm': 0.01, 'p_shift': 0.01, 'half1': -0.3, 'half2': -0.2, 'wf': {'edge': 5}}
    assert mc.verdict(base) == 'earns'
    assert mc.verdict({**base, 'half2': 0.1}) == 'no evidence'
    assert mc.verdict({**base, 'p_holm': 0.2}) == 'suggestive'
    assert mc.verdict({**base, 'p': 0.5, 'p_holm': 1, 'p_wrong': 0.01}) == 'wrong way'


def test_bucket_osc_renormalises_and_shrinks():
    bw = {'Valuation': 0.5, 'Timing': 0.5}
    assert mc.bucket_osc([('Valuation', 1, 20), ('Timing', 0, 90)], bw) == 20
    assert mc.bucket_osc([('Valuation', 1, 20), ('Timing', 1, 80)], bw, thin=0.5) == pytest.approx(50)


def test_committed_reports_are_consistent():
    r = json.load(open(os.path.join(ROOT, 'research', 'model-court', 'results.json')))
    for c in r['cases']:
        assert c['verdict'] in mc.MULT
        if c['verdict'] == 'earns':
            assert c['p_holm'] < 0.05
    w = json.load(open(os.path.join(ROOT, 'research', 'model-court', 'shadow-weights.json')))
    assert set(w['models']) == {'gold', 'nifty', 'btc', 'commodities', 'altcoins'}
    o = json.load(open(os.path.join(ROOT, 'research', 'bands', 'odds.json')))
    assert {'GOLD', 'NIFTY50', 'BTC'} <= set(o['odds'])
    for v in o['odds'].values():
        assert v['zone'] in ('cheap end: edge', 'rich end: edge', 'no edge')
