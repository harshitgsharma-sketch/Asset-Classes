"""Group D: paper portfolio (tax, FIFO, append-only live record), creator grading, independent bets."""
import csv, datetime, json, os, shutil, sys
import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'research'))
import paper_portfolio as pp
import grade_creators as gc
import independent_bets as ib

TER0 = {'equity': 0.0, 'gold': 0.0, 'debt': 0.0}


def test_equity_tax_short_long_and_exemption():
    b = pp.Book(TER0)
    b.buy('equity', 1_000_000, '2020-01')
    b.nav['equity'] = 150.0                                   # +50%
    cash = b.sell('equity', 300_000, '2020-06')               # 6 months: STCG 20% on the 100k gain
    assert cash == pytest.approx(300_000 - 0.20 * 100_000)
    cash = b.sell('equity', 300_000, '2021-06')               # 17 months: LTCG 12.5% above 1.25 lakh (gain 100k: no tax)
    assert cash == pytest.approx(300_000)
    cash = b.sell('equity', 300_000, '2021-07')               # same FY: 200k total LT gain, 75k taxable
    assert cash == pytest.approx(300_000 - 0.125 * 75_000)


def test_debt_and_gold_at_slab_and_fifo():
    b = pp.Book(TER0)
    b.buy('debt', 100_000, '2020-01')
    b.nav['debt'] = 110.0
    b.buy('debt', 110_000, '2021-01')
    b.nav['debt'] = 121.0
    cash = b.sell('debt', 121_000, '2022-01')                 # FIFO: the first lot, gain 21k at 31.2%
    assert cash == pytest.approx(121_000 - pp.SLAB * 21_000)
    assert len(b.lots['debt']) == 1 and b.lots['debt'][0][0] == '2021-01'


def test_liquidation_does_not_touch_the_book():
    b = pp.Book(TER0)
    b.buy('gold', 100_000, '2020-01')
    b.nav['gold'] = 200.0
    v = b.liquidate_value('2021-01')
    assert v == pytest.approx(200_000 - pp.SLAB * 100_000) and b.value() == pytest.approx(200_000)


def test_targets_and_tranches():
    b = pp.Book(TER0)
    pp.step(b, '2020-01', {'equity': 0.8, 'gold': 0.1, 'debt': 0.1}, 100_000)
    assert b.value('equity') == pytest.approx(80_000)
    pp.step(b, '2020-02', {'equity': 0.3, 'gold': 0.1, 'debt': 0.6}, 0)   # Exit: only a third of the way per month
    assert 60_000 < b.value('equity') < 80_000


def test_xirr():
    flows = [(f'2020-{m:02d}', -1000.0) for m in range(1, 13)]
    assert pp.xirr(flows, '2020-12', 12_000) == pytest.approx(0, abs=0.2)
    assert pp.xirr([('2020-01', -100.0)], '2021-01', 110) == pytest.approx(10, abs=0.2)


def test_live_is_append_only(tmp_path, monkeypatch):
    monkeypatch.setattr(pp, 'OUT', str(tmp_path))
    monkeypatch.setattr(pp, 'LIVE', str(tmp_path / 'live.csv'))
    monkeypatch.setattr(pp, 'STATE', str(tmp_path / 'state.json'))
    monkeypatch.setattr(pp, 'LIVE_FROM', '2026-09')                # pretend live started earlier, to have rows
    monkeypatch.setattr(pp, 'fund_picks', lambda: ({k: {'ter': 0.1} for k in TER0}, None))
    n1 = pp.live()
    rows1 = open(tmp_path / 'live.csv').read()
    assert n1 >= 2
    assert pp.live() == 0 and open(tmp_path / 'live.csv').read() == rows1   # second run: nothing new, nothing rewritten
    st = json.load(open(tmp_path / 'state.json'))
    assert pp.Book.from_json(st['book']).value() > 0


def test_creator_grading_rules():
    board = {'NIFTY50': {'2024-01': 100, '2024-07': 110, '2025-01': 100}, 'IT': {'2024-01': 100, '2024-07': 120, '2025-01': 90}}
    rows = [{'ledger_id': 'X1', 'channel': 'A', 'item': 'SEC_IT', 'date': '2024-01-15', 'date_precision': 'month', 'stance': '1'},
            {'ledger_id': 'X2', 'channel': 'A', 'item': 'NIFTY50', 'date': '2024-01-15', 'date_precision': 'month', 'stance': '0'},
            {'ledger_id': 'X3', 'channel': 'B', 'item': 'NIFTY50', 'date': '2024-01-01', 'date_precision': 'year', 'stance': '-1'}]
    g = {(x['ledger_id'], x['horizon_months']): x for x in gc.grade(rows, board, {}, {}, datetime.date(2025, 3, 1))}
    assert g[('X1', 6)]['correct'] == 1 and g[('X1', 6)]['excess_pct'] == pytest.approx(10.0)   # IT +20% vs Nifty +10%
    assert g[('X1', 12)]['correct'] == 0                                                         # IT -10% vs Nifty 0%
    assert g[('X2', 6)]['correct'] == 0          # Nifty +10% in 6 m minus 3.25% cash: outside the neutral 2.5-pt band
    assert g[('X1', 36)]['status'] == 'pending'
    assert g[('X3', 6)]['status'].startswith('not graded')


def test_stances_file_schema():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'knowledge', 'creator-stances.csv'), encoding='utf-8')))
    ids = [r['ledger_id'] for r in rows]
    assert len(ids) == len(set(ids)) and all(i.startswith('CS-') for i in ids)
    for r in rows:
        assert r['date_precision'] in ('day', 'month', 'year') and -2 <= int(r['stance']) <= 2
        assert r['confidence'] in ('stated', 'inferred') and r['source_note']
        assert {'date', 'channel', 'video', 'item', 'stance', 'confidence', 'evidence'} <= set(r)   # build_lab.consensus reads these


def test_effective_bets():
    assert ib.n_eff(np.eye(5)) == pytest.approx(5)
    assert ib.n_eff(np.ones((5, 5))) == pytest.approx(1)
    c = np.array([[1, .9, 0], [.9, 1, 0], [0, 0, 1.]])
    assert ib.clusters(c, ['a', 'b', 'c']) == [['a', 'b'], ['c']]


def test_shock_touches_only_the_latest_row(tmp_path):
    for f in ('nifty-inputs-monthly.csv', 'fixed-income-inputs-monthly.csv'):
        shutil.copy(os.path.join(ROOT, 'models', f), tmp_path)
    before = {f: list(csv.DictReader(open(tmp_path / f))) for f in os.listdir(tmp_path)}
    touched = ib.shock_inputs(str(tmp_path), 'repo', 0.5)
    after = {f: list(csv.DictReader(open(tmp_path / f))) for f in os.listdir(tmp_path)}
    assert 'nifty-inputs-monthly.csv:repo' in touched and 'fixed-income-inputs-monthly.csv:repo_chg_6m' in touched
    n0, n1 = before['nifty-inputs-monthly.csv'], after['nifty-inputs-monthly.csv']
    assert float(n1[-1]['repo']) == pytest.approx(float(n0[-1]['repo']) + 0.5)
    assert n1[-2]['repo'] == n0[-2]['repo']
