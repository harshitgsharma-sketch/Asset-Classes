"""scripts/provisional_scores.py: at the run's own prices it must reproduce the official score exactly,
and a higher price must never make a reading look cheaper."""
import importlib, json, os, sys
import pandas as pd
import pytest


@pytest.fixture(scope='module')
def ps(frozen_models):
    import provisional_scores
    mod = importlib.reload(provisional_scores)
    sys.path.insert(0, frozen_models)
    cwd = os.getcwd(); os.chdir(frozen_models)
    mod.M = frozen_models
    yield mod
    os.chdir(cwd)


JOBS = [('gold_oscillator', 'GOLD', {'gold_usd': 'gold_usd', 'silver_usd': 'silver_usd', 'brent_usd': 'brent_usd', 'usdinr': 'usdinr'}, 'gold-score-log.csv'),
        ('nifty_oscillator', 'NIFTY50', {'nifty': 'nifty', 'gold_usd': 'gold_usd', 'usdinr': 'usdinr', 'brent_usd': 'brent_usd'}, 'nifty-score-log.csv'),
        ('btc_oscillator', 'BTC', {'btc_usd': 'btc_usd', 'usdinr': 'usdinr'}, 'btc-score-log.csv')]


def run_prices(mod_name, pm):
    mod = importlib.import_module(mod_name)
    raw = pd.read_csv(mod.INPUTS, dtype={'month': str})
    last = raw[raw[mod.COLS].notna().sum(axis=1) >= 1].iloc[-1]
    return {k: float(last[c]) for c, k in pm.items() if pd.notna(last.get(c))}


@pytest.mark.parametrize('name,item,pm,log', JOBS)
def test_run_prices_reproduce_official(ps, frozen_models, name, item, pm, log):
    live = run_prices(name, pm)
    _, v = ps.gold_like(name, item, pm, live)
    official = pd.read_csv(os.path.join(frozen_models, log)).oscillator.iloc[-1]
    assert v['score'] == v['official_recomputed'] == round(float(official), 1)


@pytest.mark.parametrize('name,item,pm,log', JOBS)
def test_higher_price_never_cheaper(ps, name, item, pm, log):
    live = run_prices(name, pm)
    key = list(pm.values())[0]
    scores = []
    for f in (0.8, 0.9, 1.0, 1.1, 1.25):
        lv = dict(live); lv[key] = live[key] * f
        scores.append(ps.gold_like(name, item, pm, lv)[1]['score'])
    assert scores == sorted(scores), scores


def test_commodities_run_prices_reproduce_official(ps, frozen_models):
    raw = pd.read_csv(os.path.join(frozen_models, 'commodities-inputs-monthly.csv'), dtype={'month': str}).iloc[-1]
    live = {c: float(raw[c]) for c in ('silver_usd', 'gold_usd', 'brent_usd', 'copper_usd_t', 'usdinr')}
    out = ps.commodities(live)
    log = pd.read_csv(os.path.join(frozen_models, 'commodities-score-log.csv'), dtype={'month': str})
    assert set(out) == {'CMD_SILVER', 'CMD_BRENT', 'CMD_COPPER'}
    for k, v in out.items():
        assert v['score'] == v['official_recomputed']
        last = log[log.commodity == k[4:]].iloc[-1]
        assert v['score'] == round(float(last.oscillator), 1)


def test_nifty_price_ratios_move_with_price(ps):
    """Forward P/E and P/B scale with the price; dividend yield inversely (backlog #76 fix)."""
    assert ps.PRICE_RATIOS['nifty_oscillator'] == ('nifty', {'i06': 1, 'i23': 1, 'i34': -1})
