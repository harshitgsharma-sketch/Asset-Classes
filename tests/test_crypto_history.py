import datetime, io, json, os, sys
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import fetch_crypto_history as fc


def ts(d):
    return int(datetime.datetime(*map(int, d.split('-')), tzinfo=datetime.timezone.utc).timestamp())


def test_month_end_is_the_last_daily_close_of_the_utc_month():
    days = ['2026-11-29', '2026-11-30', '2026-12-01', '2026-12-06']
    out = fc.month_ends([ts(d) for d in days], [1654.65, 1663.07, 1661.65, 1431.0])
    assert out == {'2026-11': 1663.07, '2026-12': 1431.0}


def fake(granularity, n=40):
    start = ts('2023-01-01')
    body = {'chart': {'result': [{'meta': {'dataGranularity': granularity},
                                  'timestamp': [start + k * 86400 * 31 for k in range(n)],
                                  'indicators': {'quote': [{'close': [100.0 + k for k in range(n)]}]}}]}}

    class R(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): pass
    return lambda *a, **k: R(json.dumps(body).encode())


def test_weekly_answer_is_refused(monkeypatch):
    monkeypatch.setattr(fc.urllib.request, 'urlopen', fake('1wk'))
    monkeypatch.setattr(fc.time, 'sleep', lambda s: None)
    with pytest.raises(ValueError, match='got 1wk'):
        fc.monthly('ETH-USD')


def test_daily_answer_is_used(monkeypatch):
    monkeypatch.setattr(fc.urllib.request, 'urlopen', fake('1d'))
    assert len(fc.monthly('ETH-USD')) >= 24


def test_published_november_2026_matches_the_daily_close():
    import csv
    r = {x['month']: x for x in csv.DictReader(open(os.path.join(ROOT, 'models', 'crypto-prices-monthly.csv')))}
    assert abs(float(r['2026-11']['eth_usd']) - 1663.07) < 0.01      # the 30 Nov daily close, not 6 Dec's 1,431
