"""Independent bets and shock test (board upgrade D9). Display and report only; no score changes.

1. How many independent bets does the board hold?
   - Readings with 24+ months of score history (gold, Nifty 50, Bitcoin, seven commodities, four altcoins) are grouped
     by how their monthly score changes move together. Effective number of bets = (sum of eigenvalues)^2 / sum of
     squared eigenvalues of the correlation matrix (1 when everything moves as one, N when nothing is related).
   - Every model is mapped to the shared macro inputs it reads (USD/INR, US 10-year, Brent, DXY, repo, G-sec, US
     high-yield spread, PMI, M2, CPI), from its input-file columns and indicator names: readings that share an input
     are one bet on that input, whatever their scores did so far.
2. Shock test: USD/INR +/-10%, RBI repo +/-50 bp, Brent +/-30%. All thirteen engines are re-run in a sandbox copy of
   models/ with the latest input row shocked, and every headline reading whose band would change is listed. Only the
   input itself moves (no second-order effects: a repo cut does not also move G-sec yields here). This extends the
   single-price ladder (scripts/build_lab.py) and `nifty_oscillator.py sens` to the shared macro inputs.

    python3 scripts/research/independent_bets.py   -> research/independent-bets/README.md, results.json
"""
import json, os, re, shutil, subprocess, sys, tempfile
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS = os.path.join(ROOT, 'models')
OUT = os.path.join(ROOT, 'research', 'independent-bets')
ORDER = ['gold', 'nifty', 'sector', 'global', 'asset_class', 'commodities', 'btc', 'altcoin', 'fixed_income', 'carry',
         'factor', 'stock', 'real_assets']
# score log -> (id prefix, key column, score column, model label)
LOGS = [('gold-score-log.csv', 'GOLD', None, 'oscillator', 'Gold'), ('nifty-score-log.csv', 'NIFTY50', None, 'oscillator', 'Nifty 50'),
        ('btc-score-log.csv', 'BTC', None, 'oscillator', 'Bitcoin'), ('altcoin-score-log.csv', 'CRY_', 'coin', 'oscillator', 'Altcoins'),
        ('commodities-score-log.csv', 'CMD_', 'commodity', 'oscillator', 'Commodities'),
        ('nifty-sectors-score-log.csv', 'SEC_', 'index', 'absolute', 'Sectors'),
        ('nifty-factors-score-log.csv', 'FAC_', 'index', 'absolute', 'Factors'),
        ('global-indices-score-log.csv', 'GLB_', 'index', 'five_yr', 'Global'),
        ('nifty500-stocks-score-log.csv', 'STK_', 'ticker', 'score', 'Stocks'),
        ('fixed-income-score-log.csv', 'FI_', 'instrument', 'oscillator', 'Fixed income'),
        ('carry-score-log.csv', 'CRY_', 'strategy', 'oscillator', 'Carry'),
        ('real-assets-score-log.csv', 'RE_', 'key', 'oscillator', 'Real assets'),
        ('asset-classes-score-log.csv', 'AC_', 'asset', 'valuation_score', 'Asset classes')]
SHARED = {  # shared input: regex over input-file columns and indicator names (case-insensitive)
    'USD/INR': r'usd ?/?inr|usdinr|fx_inr|rupee|inr_reer|reer',
    'US 10-year / real yield': r'us ?10|us10y|tips|real yield|treasury',
    'Brent crude': r'brent|crude|\boil\b',
    'Dollar index (DXY)': r'dxy|dollar index',
    'RBI repo / policy path': r'repo',
    'India G-sec yield': r'gsec|g-sec',
    'US high-yield spread': r'high-yield|hy oas|us_hy|hy_oas',
    'PMI': r'pmi',
    'Money supply (M2)': r'\bm2\b|m2_',
    'India CPI': r'india cpi|cpi_india|india_cpi',
}
SHOCKS = [('USD/INR +10%', 'usdinr', 1.10), ('USD/INR -10%', 'usdinr', 0.90),
          ('Repo +50 bp', 'repo', 0.50), ('Repo -50 bp', 'repo', -0.50),
          ('Brent +30%', 'brent', 1.30), ('Brent -30%', 'brent', 0.70)]


def band(x):
    if x is None or pd.isna(x):
        return None
    return ('Strong buy' if x <= 20 else 'Buy' if x <= 35 else 'Accumulate' if x <= 50
            else 'Hold' if x <= 65 else 'Trim' if x <= 80 else 'Exit')


# ------------------------------------------------------------------ 1 · correlation and shared inputs
def histories(models_dir=MODELS):
    out = {}
    for log, pre, key, col, _ in LOGS[:5]:
        d = pd.read_csv(os.path.join(models_dir, log), dtype={'month': str})
        if key is None:
            out[pre] = d.set_index('month')[col]
        else:
            for k, g in d.groupby(key):
                out[pre + str(k).upper()] = g.set_index('month')[col]
    return pd.DataFrame(out).sort_index()


def n_eff(corr):
    lam = np.clip(np.linalg.eigvalsh(corr), 0, None)
    return float(lam.sum() ** 2 / (lam ** 2).sum())


def clusters(corr, names, thr=0.5):
    """Average-linkage grouping: merge the two groups with the highest average correlation while it is >= thr."""
    groups = [[i] for i in range(len(names))]
    while True:
        best, bi, bj = -2, None, None
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                c = np.mean([corr[a, b] for a in groups[i] for b in groups[j]])
                if c > best:
                    best, bi, bj = c, i, j
        if bi is None or best < thr:
            break
        groups[bi] += groups.pop(bj)
    return [[names[i] for i in g] for g in sorted(groups, key=len, reverse=True)]


def shared_inputs():
    """Model -> set of shared inputs it reads, from its input-file header and its indicator names."""
    files = {'Gold': ['gold-inputs-monthly.csv', 'gold_oscillator.py'], 'Nifty 50': ['nifty-inputs-monthly.csv', 'nifty_oscillator.py'],
             'Bitcoin': ['btc-inputs-monthly.csv', 'btc_oscillator.py'], 'Altcoins': ['altcoin_oscillator.py'],
             'Commodities': ['commodities-inputs-monthly.csv', 'commodities-config.json'],
             'Sectors': ['nifty-sectors-inputs-monthly.csv', 'nifty-sectors-config.json'],
             'Factors': ['nifty-factors-inputs-monthly.csv', 'nifty-factors-config.json'],
             'Global': ['global-indices-inputs-monthly.csv', 'global-indices-config.json'],
             'Stocks': ['nifty500-stocks-inputs-monthly.csv', 'nifty500-stocks-config.json'],
             'Fixed income': ['fixed-income-inputs-monthly.csv', 'fixed-income-config.json'],
             'Carry': ['carry-inputs-monthly.csv', 'carry-config.json'],
             'Real assets': ['real-assets-inputs-monthly.csv', 'real-assets-config.json'],
             'Asset classes': ['asset-classes-inputs-monthly.csv', 'asset-classes-config.json']}
    out = {}
    for model, fs in files.items():
        text = ''
        for f in fs:
            p = os.path.join(MODELS, f)
            if not os.path.exists(p):
                continue
            if f.endswith('.csv'):
                text += ' ' + open(p).readline()
            elif f.endswith('.json'):
                text += ' ' + ' '.join(re.findall(r'"(?:name|derive|key|col)"\s*:\s*"([^"]+)"', open(p).read()))
            else:
                text += ' ' + ' '.join(re.findall(r'\(\s*"([^"]+)"\s*,\s*"(?:Valuation|Timing|Filter)"', open(p).read()))
                text += ' ' + ' '.join(re.findall(r'\("[A-Z0-9]+",\s*"([^"]+)"', open(p).read()))
        out[model] = sorted(k for k, rx in SHARED.items() if re.search(rx, text, re.I))
    return out


# ------------------------------------------------------------------ 2 · shocks
def sandbox():
    tmp = tempfile.mkdtemp(prefix='shock-')
    for f in os.listdir(MODELS):
        p = os.path.join(MODELS, f)
        if os.path.isfile(p) and f.endswith(('.csv', '.json', '.py')):
            shutil.copy2(p, tmp)
    return tmp


def shock_inputs(d, kind, x):
    """Shock the latest row of every inputs file in sandbox d. Returns the columns touched."""
    touched = []
    for f in sorted(os.listdir(d)):
        if not f.endswith('-inputs-monthly.csv'):
            continue
        p = os.path.join(d, f)
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        if df.empty:
            continue
        last = df['month'].max()
        rows = df.index[df['month'] == last]
        for c in df.columns:
            lc = c.lower()
            if kind == 'usdinr' and lc == 'usdinr':
                op = lambda v: v * x
            elif kind == 'brent' and lc in ('brent_usd', 'brent'):
                op = lambda v: v * x
            elif kind == 'repo' and lc in ('repo', 'repo_exp1y', 'repo_india', 'repo_chg_6m'):
                op = (lambda v: v + x * 100) if lc == 'repo_chg_6m' else (lambda v: v + x)
            elif kind == 'repo' and f == 'nifty-inputs-monthly.csv' and c == 'i03':
                op = lambda v: v + x * 100          # expected repo change, bp
            elif kind == 'brent' and f == 'nifty-inputs-monthly.csv' and c == 'i13':
                op = lambda v: v * x
            else:
                continue
            for r in rows:
                v = pd.to_numeric(df.at[r, c], errors='coerce')
                if not pd.isna(v):
                    df.at[r, c] = repr(round(float(op(v)), 6))
                    touched.append(f'{f}:{c}')
        df.to_csv(p, index=False)
    return sorted(set(touched))


def run_engines(d):
    env = dict(os.environ, MPLBACKEND='Agg')
    for e in ORDER:
        r = subprocess.run([sys.executable, '-I', f'{e}_oscillator.py', 'all'], cwd=d, env=env,
                           capture_output=True, text=True, timeout=900)
        if r.returncode:
            raise RuntimeError(f'{e}: {r.stderr[-1500:]}')


def latest_scores(d):
    """{id: (model, name, score)} from each reading's own latest row."""
    out = {}
    for log, pre, key, col, model in LOGS:
        df = pd.read_csv(os.path.join(d, log), dtype={'month': str}).sort_values('month')
        if key is None:
            out[pre] = (model, model, float(df[col].iloc[-1]))
            continue
        for k, g in df.groupby(key):
            r = g.iloc[-1]
            name = r['name'] if isinstance(r.get('name'), str) else str(k).replace('_', ' ').title()
            out[pre + str(k).upper()] = (model, name, float(r[col]) if not pd.isna(r[col]) else np.nan)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    H = histories()
    ch = H.diff().dropna(how='all')
    ok = [c for c in ch if ch[c].notna().sum() >= 24]
    C = ch[ok].dropna()
    corr = C.corr().values
    ne = n_eff(corr)
    groups = clusters(corr, ok)
    shared = shared_inputs()
    # shocks
    base_dir = sandbox()
    run_engines(base_dir)
    base = latest_scores(base_dir)
    res = {}
    for label, kind, x in SHOCKS:
        d = sandbox()
        touched = shock_inputs(d, kind, x)
        run_engines(d)
        s = latest_scores(d)
        moves = []
        for k, (model, name, v0) in base.items():
            v1 = s.get(k, (None, None, np.nan))[2]
            if pd.isna(v0) or pd.isna(v1):
                continue
            if abs(v1 - v0) >= 0.05:
                moves.append({'id': k, 'model': model, 'name': name, 'base': round(v0, 1), 'shocked': round(v1, 1),
                              'from': band(v0), 'to': band(v1)})
        res[label] = {'touched': touched, 'moved': len(moves), 'flips': [m for m in moves if m['from'] != m['to']],
                      'moves': sorted(moves, key=lambda m: -abs(m['shocked'] - m['base']))}
        shutil.rmtree(d, ignore_errors=True)
        print(f"{label}: {len(moves)} readings move, {len(res[label]['flips'])} change band", file=sys.stderr)
    shutil.rmtree(base_dir, ignore_errors=True)
    # per-reading summary for the panel
    per = {}
    for label, r in res.items():
        for m in r['moves']:
            per.setdefault(m['id'], []).append({'shock': label, 'score': m['shocked'], 'band': m['to'], 'from': m['base'],
                                                'flip': m['from'] != m['to']})
    json.dump({'about': 'Independent bets and shock test (board upgrade D9). Report only; no score changes.',
               'months': [C.index.min(), C.index.max()], 'readings': ok, 'n_eff': round(ne, 1), 'groups': groups,
               'corr': {a: {b: round(float(corr[i, j]), 2) for j, b in enumerate(ok)} for i, a in enumerate(ok)},
               'shared_inputs': shared, 'shocks': res, 'per_reading': per},
              open(os.path.join(OUT, 'results.json'), 'w'), indent=1)
    # report
    names = {k: v[1] for k, v in base.items()}
    names.update({'GOLD': 'Gold', 'NIFTY50': 'Nifty 50', 'BTC': 'Bitcoin'})
    L = ['# Independent bets and shock test', '',
         'Board upgrade D9. Method: `scripts/research/independent_bets.py`. Report only; no score changes. Not investment advice.', '',
         '## How many independent bets?', '',
         f'{len(ok)} readings have 24+ months of score history ({C.index.min()} to {C.index.max()}, monthly score changes). '
         f'Their changes behave like **{ne:.1f} independent bets**. Groups that move together (average correlation of '
         'monthly score changes 0.5 or more):', '']
    for g in groups:
        L.append('- ' + ', '.join(names.get(x, x) for x in g))
    L += ['', 'The other readings have two months of history, too short to measure. For them the shared inputs below '
          'are the better guide: models that read the same input are partly one bet on it.', '',
          '| Shared input | Models that read it |', '|---|---|']
    for k in SHARED:
        ms = [m for m, v in shared.items() if k in v]
        if ms:
            L.append(f"| {k} | {', '.join(ms)} ({len(ms)}) |")
    L += ['', '## Shock test: which bands flip', '',
          'Latest month, one input moved at a time, all thirteen engines re-run; other inputs fixed (no second-order effects).', '',
          '| Shock | Readings that move | Band changes | Biggest moves |', '|---|---|---|---|']
    for label, r in res.items():
        big = '; '.join(f"{m['name']} {m['base']}→{m['shocked']}" for m in r['moves'][:4])
        L.append(f"| {label} | {r['moved']} | {len(r['flips'])} | {big} |")
    for label, r in res.items():
        if r['flips']:
            L += ['', f'**{label}: band changes**', '']
            L += [f"- {m['name']} ({m['model']}): {m['from']} ({m['base']}) → {m['to']} ({m['shocked']})" for m in r['flips']]
    L += ['', '**Columns shocked** (latest row of each inputs file):', '']
    for label, r in res.items():
        L.append(f"- {label}: " + (', '.join(f'`{t}`' for t in r['touched']) or 'none'))
    L += ['', 'Readings not listed under a shock do not read that input, or read it through a ratio that the shock leaves '
          'unchanged (for example a price already quoted in rupees).', '']
    open(os.path.join(OUT, 'README.md'), 'w').write('\n'.join(L))
    print('\n'.join(L[:24]))


if __name__ == '__main__':
    main()
