"""2027 pre-registration (scripts/preregister.py) and scoreboard (scripts/scoreboard.py)."""
import json, os
import pytest
import preregister as pr
import scoreboard as sb


def test_frozen_rules_unchanged_or_amended():
    """Fails when a frozen rule file changes with no dated row in research/preregistration-2027/AMENDMENTS.md."""
    r = pr.check()
    assert not r['hypotheses_changed'], 'hypotheses edited after the freeze'
    assert not r['unexplained'], ('rule files changed without an amendment row in '
                                  'research/preregistration-2027/AMENDMENTS.md: ' + ', '.join(r['unexplained']))


def test_manifest_is_self_consistent():
    m = json.load(open(pr.MANIFEST))
    assert m['combined_sha256'] == pr.combined(m['files'], m['hypotheses'])
    assert len(m['files']) >= 29 and all(v != 'missing' for v in m['files'].values())
    assert [h['id'] for h in m['hypotheses']] == ['H1', 'H2', 'H3', 'H4', 'H5']


def test_check_flags_an_unamended_change(tmp_path, monkeypatch):
    m = json.load(open(pr.MANIFEST))
    k = 'models/gold_oscillator.py'
    m['files'][k] = '0' * 64                       # pretend gold's engine was different at the freeze
    monkeypatch.setattr(pr, 'AMEND', str(tmp_path / 'none.md'))
    assert k in pr.check(m)['unexplained']
    (tmp_path / 'a.md').write_text('| 2027-02-01 | `models/gold_oscillator.py` | fix | none |\n')
    monkeypatch.setattr(pr, 'AMEND', str(tmp_path / 'a.md'))
    r = pr.check(m)
    assert k in r['changed'] and k not in r['unexplained']


def _cohort(month, scores_rets, graded=True):
    return {'month': month, 'frozen': month + '-05', 'entries': [
        dict(id=f'SEC_{i}', name=str(i), model='sectors', score=s, band='x', price=100.0,
             **({'ret12': r, 'p_fall10_12m': 0.1} if graded else {})) for i, (s, r) in enumerate(scores_rets)]}


def test_cohorts_and_verdicts_pass_when_cheap_wins():
    good = [(10 + 8 * i, 0.30 - 0.05 * i) for i in range(10)]          # cheaper -> better
    led = {'cohorts': [_cohort(f'2027-{m:02d}', good) for m in range(1, 13)]}
    cs = sb.cohorts(led, {})
    assert all(c['graded'] and c['in_test'] and c['rank_corr'] < -0.9 and c['gap'] > 0 for c in cs)
    v = sb.verdicts(cs, None, '2028-12-31')
    assert v['H1'].startswith('PASS') and v['H2'].startswith('PASS') and v['H3'].startswith('waiting')


def test_verdicts_fail_when_rich_wins_and_wait_when_ungraded():
    bad = [(10 + 8 * i, -0.30 + 0.05 * i) for i in range(10)]
    cs = sb.cohorts({'cohorts': [_cohort(f'2027-{m:02d}', bad) for m in range(1, 13)]}, {})
    v = sb.verdicts(cs, None, '2028-12-31')
    assert v['H1'].startswith('FAIL') and v['H2'].startswith('FAIL')
    cs = sb.cohorts({'cohorts': [_cohort('2027-01', bad, graded=False)]}, {'SEC_0': (110.0, '2027-06-30')})
    assert cs[0]['graded'] is False and cs[0]['n'] == 1          # only priced readings count while interim
    assert sb.verdicts(cs, None, '2027-06-30')['H1'].startswith('waiting')


def test_portfolio_compares_same_months(tmp_path, monkeypatch):
    import paper_portfolio as pp
    monkeypatch.setattr(pp, 'LIVE', str(tmp_path / 'live.csv'))
    monkeypatch.setattr(pp, 'STATE', str(tmp_path / 'state.json'))
    monkeypatch.setattr(pp, 'LIVE_FROM', '2025-01')
    pp.live()
    p = sb.portfolio()
    assert p and p['months'] >= 12
    for k in ('70_30', 'nifty_sip', '80_20_gold'):
        assert p[k]['months'] == p['months'] and p[k]['invested'] == p['board']['invested']
    assert 'judged after Dec 2029' in sb.verdicts([], p, '2026-12-31')['H3']
