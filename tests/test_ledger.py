"""Forecast-ledger grader in scripts/build_lab.py: freeze once a month from the 5th, grade at 12 and
36 months with that day's price, never touch a graded or frozen entry again (append-only)."""
import datetime, importlib, json
import pytest

import build_lab


@pytest.fixture
def bl(tmp_path, monkeypatch):
    m = importlib.reload(build_lab)
    monkeypatch.setattr(m, 'LEDGER', str(tmp_path / 'ledger.json'))
    monkeypatch.setattr(m, 'stated_odds', lambda: {'beat7_3y': {'base': 0.5, 'Buy': 0.6}, 'fall10_12m': {'base': 0.2, 'Buy': 0.15}})
    return m


def sig(score=30.0, band='Buy'):
    return {'built_at': 'x', 'items': [
        {'id': 'NIFTY50', 'name': 'Nifty 50', 'model': 'core', 'score': score, 'band': band},
        {'id': 'SEC_IT', 'name': 'Nifty IT', 'model': 'sectors', 'score': 70.0, 'band': 'Trim'},
        {'id': 'STK_X', 'name': 'X', 'model': 'stocks', 'score': 10.0, 'band': 'Strong buy'},   # not a ledger model
        {'id': 'GOLD', 'name': 'Gold', 'model': 'core', 'score': None, 'band': None}]}         # unscored: skipped


def para(nifty, it, day):
    return {'items': {'NIFTY50': {'close': nifty, 'asof': day}, 'SEC_IT': {'close': it, 'asof': day}}}


def at(m, monkeypatch, y, mo, d):
    monkeypatch.setattr(m, 'TODAY', datetime.date(y, mo, d))


def test_no_freeze_before_the_5th(bl, monkeypatch):
    at(bl, monkeypatch, 2027, 1, 4)
    bl.ledger(sig(), para(100, 50, '2027-01-04'))
    assert json.load(open(bl.LEDGER))['cohorts'] == []


def test_freeze_once_a_month(bl, monkeypatch):
    at(bl, monkeypatch, 2027, 1, 5)
    bl.ledger(sig(), para(100, 50, '2027-01-05'))
    at(bl, monkeypatch, 2027, 1, 20)
    bl.ledger(sig(score=60.0, band='Hold'), para(110, 55, '2027-01-20'))
    L = json.load(open(bl.LEDGER))
    assert [c['month'] for c in L['cohorts']] == ['2027-01']
    e = {x['id']: x for x in L['cohorts'][0]['entries']}
    assert set(e) == {'NIFTY50', 'SEC_IT'}
    assert e['NIFTY50']['score'] == 30.0 and e['NIFTY50']['price'] == 100      # frozen, not overwritten on the 20th
    assert e['NIFTY50']['p_beat7_3y'] == 0.6 and e['SEC_IT']['p_beat7_3y'] == 0.5   # band odds, else base rate


def test_grade_at_12_months_and_only_once(bl, monkeypatch):
    at(bl, monkeypatch, 2027, 1, 5)
    bl.ledger(sig(), para(100, 50, '2027-01-05'))
    at(bl, monkeypatch, 2028, 1, 4)                       # a day early: not graded
    bl.ledger(sig(), para(120, 40, '2028-01-04'))
    c = json.load(open(bl.LEDGER))['cohorts'][0]
    assert all('ret12' not in e for e in c['entries'])
    at(bl, monkeypatch, 2028, 1, 5)
    bl.ledger(sig(), para(125, 40, '2028-01-05'))
    at(bl, monkeypatch, 2028, 1, 6)                       # later price must not regrade
    bl.ledger(sig(), para(200, 10, '2028-01-06'))
    L = json.load(open(bl.LEDGER))
    first = {x['id']: x for x in L['cohorts'][0]['entries']}
    assert first['NIFTY50']['ret12'] == 0.25 and first['NIFTY50']['ret12_date'] == '2028-01-05'
    assert first['SEC_IT']['ret12'] == -0.2
    assert all('ret36' not in e for e in first.values())
    assert [c['month'] for c in L['cohorts']] == ['2027-01', '2028-01']   # the new month froze its own cohort


def test_existing_entries_are_never_rewritten(bl, monkeypatch):
    at(bl, monkeypatch, 2027, 1, 5)
    bl.ledger(sig(), para(100, 50, '2027-01-05'))
    before = json.load(open(bl.LEDGER))['cohorts'][0]
    at(bl, monkeypatch, 2027, 2, 5)
    bl.ledger(sig(score=80.0, band='Trim'), para(90, 45, '2027-02-05'))
    after = json.load(open(bl.LEDGER))['cohorts'][0]
    assert before == after


def test_summary_ranks_once_enough_are_graded(bl, monkeypatch):
    items = [{'id': f'SEC_{i}', 'name': str(i), 'model': 'sectors', 'score': float(10 * i), 'band': 'Buy'} for i in range(1, 10)]
    p0 = {'items': {f'SEC_{i}': {'close': 100.0, 'asof': '2027-01-05'} for i in range(1, 10)}}
    at(bl, monkeypatch, 2027, 1, 5)
    bl.ledger({'built_at': 'x', 'items': items}, p0)
    p1 = {'items': {f'SEC_{i}': {'close': 100.0 * (1.2 - 0.03 * i), 'asof': '2028-01-05'} for i in range(1, 10)}}  # cheaper did better
    at(bl, monkeypatch, 2028, 1, 5)
    out = bl.ledger({'built_at': 'x', 'items': items}, p1)
    row = out['cohorts'][0]
    assert row['graded12'] == 9 and row['rank_corr12'] == -1.0 and row['cheap_minus_rich12'] > 0
