"""Run every oscillator on a frozen copy of models/ (tests/fixtures/models-*.tar.gz).

The fixture holds the top-level CSV and JSON files of models/ as they were when the golden
scores were recorded (inputs, configs and the score logs some engines read from each other).
Engines run in the order of scripts/run_models.sh, each in the fixture directory, exactly as
the daily Action runs them.
"""
import os, shutil, subprocess, sys, tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(ROOT, 'tests', 'fixtures', 'models-2026-12-29.tar.gz')
GOLDEN = os.path.join(ROOT, 'tests', 'golden', 'engine_scores.json')
ORDER = ['gold', 'nifty', 'sector', 'global', 'asset_class', 'commodities', 'btc', 'altcoin',
         'fixed_income', 'carry', 'factor', 'stock', 'real_assets']
# score log -> key columns (besides month) and which engine writes it
LOGS = {
    'gold-score-log.csv': ([], 'gold'), 'nifty-score-log.csv': ([], 'nifty'), 'btc-score-log.csv': ([], 'btc'),
    'altcoin-score-log.csv': (['coin'], 'altcoin'), 'commodities-score-log.csv': (['commodity'], 'commodities'),
    'nifty-sectors-score-log.csv': (['index'], 'sector'), 'global-indices-score-log.csv': (['index'], 'global'),
    'asset-classes-score-log.csv': (['asset'], 'asset_class'), 'fixed-income-score-log.csv': (['instrument'], 'fixed_income'),
    'carry-score-log.csv': (['strategy'], 'carry'), 'nifty-factors-score-log.csv': (['index'], 'factor'),
    'nifty500-stocks-score-log.csv': (['ticker'], 'stock'), 'real-assets-score-log.csv': (['key'], 'real_assets'),
}
STOCKS = ['RELIANCE', 'HDFCBANK', 'INFY', 'TCS', 'ITC']   # a few Nifty 50 names; the stock log has ~500 per month


def make_fixture(src_models, dest):
    with tarfile.open(dest, 'w:gz') as t:
        for f in sorted(os.listdir(src_models)):
            p = os.path.join(src_models, f)
            if os.path.isfile(p) and f.endswith(('.csv', '.json', '.py')):
                t.add(p, arcname=f)


def unpack(tmp):
    with tarfile.open(FIXTURE) as t:
        t.extractall(tmp)
    # engines come from the working tree (the code under test), data from the fixture
    for f in os.listdir(os.path.join(ROOT, 'models')):
        if f.endswith('_oscillator.py'):
            shutil.copy(os.path.join(ROOT, 'models', f), os.path.join(tmp, f))
    return tmp


def run_all(tmp):
    env = dict(os.environ, MPLBACKEND='Agg')
    for e in ORDER:
        r = subprocess.run([sys.executable, '-I', f'{e}_oscillator.py', 'all'], cwd=tmp, env=env,
                           capture_output=True, text=True, timeout=600)
        if r.returncode:
            raise RuntimeError(f'{e}_oscillator.py failed:\n{r.stderr[-2000:]}')
