"""Provenance audit (scripts/audit_provenance.py) and the official-feed parsers (scripts/fetch_official.py)."""
import csv, datetime, importlib, os, shutil
import pytest

import audit_provenance as ap
import fetch_official as fo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_repo_inputs_are_all_sourced():
    res = ap.audit(write_report=False)
    assert res['fails'] == [], res['fails']
    assert sum(c['values'] for c in res['cover']) > 1000


def test_ledger_names_known_sources_with_urls():
    S = {r['source_id']: r for r in csv.DictReader(open(os.path.join(ROOT, 'models', 'provenance', 'sources.csv')))}
    for r in csv.DictReader(open(os.path.join(ROOT, 'models', 'provenance', 'ledger.csv'))):
        assert r['source_id'] in S, r
        assert not r['second_source_id'] or r['second_source_id'] in S, r
    for s in S.values():
        assert s['kind'] == 'estimate' or s['url'], s


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    """A copy of models/ the audit can be pointed at."""
    m = tmp_path / 'models'
    shutil.copytree(os.path.join(ROOT, 'models'), m, ignore=shutil.ignore_patterns('*.png', 'nse-history', 'bse-history'))
    shutil.copytree(os.path.join(ROOT, 'models', 'nse-history'), m / 'nse-history')
    monkeypatch.setattr(ap, 'M', str(m)); monkeypatch.setattr(ap, 'PROV', str(m / 'provenance'))
    monkeypatch.setattr(ap, 'OFF', str(m / 'official')); monkeypatch.setattr(ap, 'NSE', str(m / 'nse-history'))
    return m


def add_column(path, col, val):
    rows = list(csv.DictReader(open(path)))
    last = max(r['month'] for r in rows)
    for r in rows:
        r[col] = val if r['month'] == last else ''
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)


def test_unsourced_new_input_fails(sandbox):
    add_column(sandbox / 'nifty-inputs-monthly.csv', 'i99_new', '1.5')
    res = ap.audit(write_report=False)
    assert any('i99_new' in f and 'no source' in f for f in res['fails'])


def test_blank_new_column_is_not_a_scored_input(sandbox):
    add_column(sandbox / 'nifty-inputs-monthly.csv', 'i99_new', '')
    assert ap.audit(write_report=False)['fails'] == []


def test_score_log_without_source_fails(sandbox):
    p = sandbox / 'gold-score-log.csv'
    rows = list(csv.DictReader(open(p)))
    rows[-1]['source'] = ''
    with open(p, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    assert any('gold-score-log.csv' in f for f in ap.audit(write_report=False)['fails'])


def test_second_source_disagreement_warns(sandbox):
    p = sandbox / 'nifty-inputs-monthly.csv'
    rows = list(csv.DictReader(open(p)))
    rows[-1]['i23'] = '4.50'          # NSE P/B is about 3.1
    with open(p, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    res = ap.audit(write_report=False)
    assert res['fails'] == []
    assert any('`i23`' in w and 'nse_pb' in w for w in res['warns'])


@pytest.mark.parametrize('text,want', [
    ('live run 26-Dec-2026 (month in progress; 24-Dec close)', datetime.date(2026, 12, 26)),
    ('Yahoo Finance via yfinance, close 02-Dec-26; annual n/a', datetime.date(2026, 12, 2)),
    ('reconstructed (approx.)', None),
    ('price Screener 20-Nov-2026; NAV at 30-Sep-2026', datetime.date(2026, 11, 20)),
])
def test_retrieval_date(text, want):
    assert ap.retrieval_date(text, today=datetime.date(2026, 12, 29)) == want


def test_retrieval_date_ignores_future():
    assert ap.retrieval_date('due 15-Jan-2027, read 10-Dec-2026', today=datetime.date(2026, 12, 29)) == datetime.date(2026, 12, 10)


RBI_TEXT = ('Current Rates Policy Repo Rate : 6.00% Standing Deposit Facility Rate : 5.75% Marginal Standing Facility Rate : 6.25% '
            'Bank Rate : 6.25% Fixed Reverse Repo Rate : 3.35% Reserve Ratios CRR : 3.00% SLR : 18.00% Exchange Rates '
            'INR / 1 USD : 93.6424 INR / 1 GBP : 119.6325 91 day T-bills : 6.1077%* 182 day T-bills : -%* '
            '* cut-off at the last auction # as on December 28, 2026')


def test_parse_rbi():
    r = fo.parse_rbi(RBI_TEXT)
    assert (r['repo'], r['sdf'], r['msf'], r['tbill91'], r['crr'], r['usdinr_ref'], r['as_on']) == \
        ('6.00', '5.75', '6.25', '6.1077', '3.00', '93.6424', '2026-12-28')


def page(body):
    return f'<html><body><div>Monthly FPI Net Investments (Calendar Year - {body}</div></body></html>'


def test_parse_fpi_layouts():
    y, rs = fo.parse_fpi(page('2016) Currency: INR USD Calendar Year INR Crores Equity Debt Total January -11127 2313 -8814 '
                              'February -5522 -8194 -13716 Total - 2016 20563 -43644 -23081'), 'x')
    assert y == 2016 and rs[0] == {'month': '2016-01', 'equity_cr': -11127, 'debt_cr': 2313, 'total_cr': -8814, 'partial': '', 'fetched': 'x'}
    _, rs = fo.parse_fpi(page('2020) INR Crores Equity Debt Debt-VRR Hybrid Total January 12123 -11648 529 -46 957'), 'x')
    assert rs[0]['debt_cr'] == -11648 + 529 and rs[0]['total_cr'] == 957
    _, rs = fo.parse_fpi(page('2026) INR Crores Equity Debt Hybrid Mutual Funds AIFs Total Equity Debt-General Limit Debt-VRR '
                              'Debt-FAR Hybrid Equity Debt Hybrid Solution Oriented Other AIF '
                              'November 156489 4745 -3921 7623 -84 614 23 -3 0 78 -9 165555 '
                              'December ** 32887 1584 -1193 -4196 83 1473 -9 -6 0 144 0 30767'), 'x')
    assert rs[0]['equity_cr'] == 156489 and rs[0]['debt_cr'] == 4745 - 3921 + 7623 and rs[0]['partial'] == ''
    assert rs[1]['month'] == '2026-12' and rs[1]['partial'] == 'yes' and rs[1]['total_cr'] == 30767


def test_official_flag_is_off_and_a_no_op(frozen_inputs):
    import json, sys
    flags = json.load(open(os.path.join(ROOT, 'models', 'official', 'official-feeds.json')))
    assert flags['nifty']['enabled'] is False
    sys.path.insert(0, os.path.join(ROOT, 'models'))
    import official_inputs, pandas as pd
    importlib.reload(official_inputs)
    df = pd.read_csv(os.path.join(ROOT, 'models', 'nifty-inputs-monthly.csv'), dtype={'month': str})
    assert official_inputs.apply_nifty(df) is df
    forced = official_inputs.apply_nifty(df, force=True)
    assert forced['i16'].notna().sum() > df['i16'].notna().sum()     # fills the missing Midcap/Nifty P/E feed
