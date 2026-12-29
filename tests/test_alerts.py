"""Band alerts (scripts/band_alerts.py): hysteresis, minimum days, extremes immediate, weekly digest, dedupe."""
import datetime
import pytest
import band_alerts as ba

D = lambda d: datetime.date(2027, 1, d)   # 4 Jan 2027 is a Monday


def sig(**scores):
    return {'items': [{'id': k, 'name': k, 'model': 'crypto', 'score': v, 'band': ba.band(v)} for k, v in scores.items()]}


def step(state, day, **scores):
    return ba.run(sig(**scores), state, D(day))


@pytest.mark.parametrize('score,confirmed,want', [
    (20.2, 'Strong buy', 'Strong buy'),   # Solana 19.8 -> 20.2: inside the margin
    (23.1, 'Strong buy', 'Buy'), (66.0, 'Hold', 'Hold'), (68.1, 'Hold', 'Trim'), (82.0, 'Hold', 'Trim'),
    (83.5, 'Hold', 'Exit'), (17.0, 'Buy', 'Strong buy'), (17.5, 'Buy', 'Buy'), (47.0, 'Hold', 'Accumulate'),
])
def test_hysteresis(score, confirmed, want):
    assert ba.held_band(score, confirmed) == want


def test_first_run_sets_state_and_sends_nothing():
    st, out = step({}, 5, SOL=19.8)
    assert out == [] and st['items']['SOL']['band'] == 'Strong buy'


def test_small_crossing_never_alerts():
    st, _ = step({}, 5, SOL=19.8)
    for d in range(6, 20):
        st, out = step(st, d, SOL=20.2)
        assert not any('SOL' in ' '.join(l) for _, l, _ in out)
    assert st['items']['SOL']['band'] == 'Strong buy'


def test_daily_flip_never_confirms():
    st, _ = step({}, 5, NG=50.8)
    for d in range(6, 20):
        st, out = step(st, d, NG=(38.0 if d % 2 else 52.0))
    assert st['items']['NG']['band'] == 'Hold' and not [e for e in st['events'] if e['kind'] == 'band']


def test_needs_three_separate_days():
    st, _ = step({}, 5, X=50.8)
    st, _ = step(st, 6, X=40.0)
    st, _ = step(st, 6, X=40.0)        # second run the same day does not count
    assert st['items']['X']['band'] == 'Hold'
    st, _ = step(st, 7, X=40.0)
    assert st['items']['X']['band'] == 'Hold'
    st, _ = step(st, 8, X=40.0)
    assert st['items']['X']['band'] == 'Accumulate'
    assert [e['to'] for e in st['events']] == ['Accumulate']


def test_extremes_go_out_immediately_others_wait_for_the_digest():
    st, _ = step({}, 1, A=55.0, B=70.0)
    st, out = step(st, 2, A=55.0, B=84.0)        # Exit: immediate
    assert len(out) == 1 and out[0][2] == 'extreme' and 'B: Trim (70.0) -> Exit (84.0)' in out[0][1][0]
    for d in (2, 3):
        st, out = step(st, d, A=40.0, B=84.0)
        assert out == []
    st, out = step(st, 4, A=40.0, B=84.0)        # Monday: digest with A only (B went out already)
    assert [k for _, _, k in out] == ['digest'] and len(out[0][1]) == 1 and 'A: Hold' in out[0][1][0]
    st, out = step(st, 5, A=40.0, B=84.0)
    assert out == []                              # digest once a week


def test_dedupe_by_fingerprint():
    state = {'posted': {}}
    t, lines = 'Board: x', ['a']
    fp = ba.fingerprint(t, '\n'.join(lines))
    state['posted'][fp] = '2027-01-01'
    ba.send(state, t, lines, 'extreme', D(2))   # no token: would print only; must return before
    assert state['posted'] == {fp: '2027-01-01'}


def test_board_band_matches():
    assert [ba.band(x) for x in (20, 20.01, 35, 50, 65, 80, 80.1)] == ['Strong buy', 'Buy', 'Buy', 'Accumulate', 'Hold', 'Trim', 'Exit']
