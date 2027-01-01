import io, json, os, sys
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import audit_prices as ap


def test_compare_verdicts_and_worst():
    b = {f'2020-{m:02d}': 100.0 for m in range(1, 13)} | {f'2021-{m:02d}': 100.0 for m in range(1, 9)}
    a = dict(b)
    assert ap.compare(a, b, 0.01)['verdict'] == 'OK'
    a['2020-03'] = 105.0                                   # 1 of 20 outside: 5% -> OK
    assert ap.compare(a, b, 0.01)['verdict'] == 'OK'
    a['2020-04'] = 90.0; a['2020-05'] = 103.0              # 3 of 20: WARN
    r = ap.compare(a, b, 0.01)
    assert r['verdict'] == 'WARN' and r['worst'][0]['month'] == '2020-04'
    for m in range(6, 12):
        a[f'2020-{m:02d}'] = 120.0
    assert ap.compare(a, b, 0.01)['verdict'] == 'FAIL'
    assert ap.compare({'1999-01': 1.0}, b, 0.01)['verdict'] == 'NO OVERLAP'


def test_in_progress_rows_are_left_out():
    rows = [{'month': '2026-11', 'source': 'month-end', 'x': '10'}, {'month': '2026-12', 'source': 'live run (month in progress)', 'x': '11'}]
    assert ap.column(rows, 'x', True) == {'2026-11': 10.0}


def test_yahoo_weekly_answer_is_refused(monkeypatch):
    body = {'chart': {'result': [{'meta': {'dataGranularity': '1wk'}, 'timestamp': [0], 'indicators': {'quote': [{'close': [1.0]}]}}]}}
    monkeypatch.setattr(ap, 'get_json', lambda url, tries=3: body)
    with pytest.raises(ValueError, match='1wk'):
        ap.yahoo_month_ends('ETH-USD')


def test_report_is_present_and_complete():
    d = json.load(open(os.path.join(ROOT, 'research', 'price-audit', 'results.json')))
    assert len(d['series']) >= 20 and d['cross_file']
    assert all(r['verdict'] in ('OK', 'WARN', 'FAIL', 'NO OVERLAP', 'SECOND SOURCE FAILED') for r in d['series'] + d['cross_file'])
