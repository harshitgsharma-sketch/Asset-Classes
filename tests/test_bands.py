"""Band edges: every engine and the board use the same lines (<=20, <=35, <=50, <=65, <=80)."""
import ast, importlib, os, sys
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINES = ['gold', 'nifty', 'sector', 'global', 'commodities', 'btc', 'altcoin', 'fixed_income',
           'carry', 'factor', 'stock', 'real_assets']
EDGES = [(1, 0), (20, 0), (20.01, 1), (35, 1), (35.01, 2), (50, 2), (50.01, 3), (65, 3), (65.01, 4),
         (80, 4), (80.01, 5), (100, 5)]
BOARD = ['Strong buy', 'Buy', 'Accumulate', 'Hold', 'Trim', 'Exit']


def board_band():
    """band() from scripts/build_signals.py, without running the script."""
    src = open(os.path.join(ROOT, 'scripts', 'build_signals.py')).read()
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == 'band')
    ns = {'math': __import__('math')}
    exec(compile(ast.Module([fn], []), 'build_signals.band', 'exec'), ns)
    return ns['band']


@pytest.fixture(scope='module')
def engines(frozen_inputs):
    sys.path.insert(0, frozen_inputs)
    cwd = os.getcwd(); os.chdir(frozen_inputs)
    try:
        yield {e: importlib.import_module(f'{e}_oscillator') for e in ENGINES}
    finally:
        os.chdir(cwd)


@pytest.mark.parametrize('x,i', EDGES)
def test_board_band_edges(x, i):
    assert board_band()(x) == BOARD[i]


def test_board_band_blank():
    b = board_band()
    assert b(None) is None and b(float('nan')) is None


@pytest.mark.parametrize('engine', ENGINES)
@pytest.mark.parametrize('x,i', EDGES)
def test_engine_band_edges_match_board(engines, engine, x, i):
    label = engines[engine].band(x)
    # engines say "ACCUMULATE SLOWLY" for gold and Bitcoin; the board shows "Accumulate"
    assert label.split()[0].lower() == BOARD[i].split()[0].lower(), (engine, x, label)


def test_board_bands_the_rounded_score():
    """The board rounds to 1 decimal before banding: 20.04 shows as 20.0, Strong buy, while the
    engine's own signal for 20.04 says BUY. Known, documented; alerts use the board's band."""
    b = board_band()
    assert b(round(20.04, 1)) == 'Strong buy'
    assert b(20.06) == 'Buy'
