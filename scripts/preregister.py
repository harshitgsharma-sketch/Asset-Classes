"""Pre-registration for 2027 (enhancement #1): freeze the board's rules before the live test starts, so they cannot
quietly change to fit what happens.

Scores before November 2026 were rebuilt with rules written knowing the history. 2027 is the first full year scored
at the time. This script writes, once, a manifest of every file and function that decides a score, a band, a paper
trade or a grade, each with its SHA-256, plus the hypotheses and the pass/fail lines they will be judged by. The
commit that adds the manifest, pushed to GitHub on 31 December 2026, is the public timestamp.

After the freeze the rules may still change, but only in the open: every changed rule file must be named in a dated
row of AMENDMENTS.md, with the reason. `check` lists what changed; the test suite fails if a change has no amendment
row, and the monthly scoreboard says how many amendments there have been.

    python3 scripts/preregister.py freeze   write research/preregistration-2027/manifest.json and README.md (refuses if
                                            a manifest exists)
    python3 scripts/preregister.py check    compare today's files with the manifest; exit 1 on an unexplained change
Standard library only.
"""
import ast, datetime, glob, hashlib, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'research', 'preregistration-2027')
MANIFEST = os.path.join(OUT, 'manifest.json')
AMEND = os.path.join(OUT, 'AMENDMENTS.md')

# Whole files that decide scores, bands, paper trades or grades
RULE_GLOBS = ['models/*_oscillator.py', 'models/official_inputs.py', 'models/*-config.json',
              'scripts/paper_portfolio.py', 'scripts/scoreboard.py', 'scripts/research/challengers.py']
# Single functions inside larger display scripts (the rest of those files is presentation)
RULE_FUNCS = [('scripts/build_lab.py', 'ledger'), ('scripts/build_lab.py', 'price_now'), ('scripts/build_lab.py', 'stated_odds')]

HYPOTHESES = [
    {'id': 'H1', 'name': 'Scores rank what follows',
     'claim': 'Across the headline readings frozen in each 2027 monthly cohort of data/forecast-ledger.json, a lower score '
              'comes before a higher 12-month return.',
     'measure': 'Rank correlation between frozen score and 12-month return, per cohort (12 cohorts, Jan-Dec 2027), '
                'over all readings and separately over the Indian sector and size indices (one currency, one market).',
     'pass': 'Median cohort rank correlation -0.10 or lower, and negative in at least 8 of the 12 cohorts.',
     'fail': 'Median cohort rank correlation 0 or higher.',
     'graded': 'Jan-Dec 2028, as each cohort turns 12 months old.'},
    {'id': 'H2', 'name': 'The ends of the scale beat the other end',
     'claim': 'Readings frozen at 35 or below (Strong buy, Buy) do better over the next 12 months than readings frozen above '
              '65 (Trim, Exit).',
     'measure': 'Median 12-month return of readings at 35 or below minus that of readings above 65, per 2027 cohort; and '
                'both against the median of all readings in the cohort (holding everything equally: the do-nothing).',
     'pass': 'The gap is positive in at least 8 of the 12 cohorts, and the pooled median gap is positive.',
     'fail': 'The pooled median gap is zero or negative.',
     'graded': 'Jan-Dec 2028.'},
    {'id': 'H3', 'name': 'Following the bands beats doing nothing, after costs and tax',
     'claim': 'The paper portfolio (scripts/paper_portfolio.py: Nifty 50, gold and debt sleeves sized by the bands, '
              'Rs 10,000 a month from Jan 2027) ends ahead of a 70:30 equity:debt mix rebalanced each April, with the '
              'same money on the same dates.',
     'measure': 'After-tax XIRR and worst fall (time-weighted), Jan 2027 to Dec 2029. Also shown: a Nifty 50 SIP and an '
                '80:20 equity:gold mix.',
     'pass': 'After-tax XIRR at or above the 70:30 mix and a smaller worst fall.',
     'fail': 'After-tax XIRR more than 1 point a year below the 70:30 mix.',
     'graded': 'Shown monthly; judged after Dec 2029 (36 months).'},
    {'id': 'H4', 'name': 'Stated odds are better than the base rate',
     'claim': 'The chance of a 10% fall within 12 months that the board states for each band (p_fall10_12m in the ledger) '
              'is better calibrated than one flat base rate.',
     'measure': 'Brier score of the stated odds against the Brier score of the cohort\'s own base rate, 2027 cohorts pooled.',
     'pass': 'Stated-odds Brier score lower than the base-rate Brier score.',
     'fail': 'Higher or equal.',
     'graded': 'Jan-Dec 2028.'},
    {'id': 'H5', 'name': 'The challenger contest',
     'claim': 'research/challengers/ledger.csv: a walk-forward challenger replaces its live engine only if it ranks the '
              'next 12 months better than live in both halves of 24 ledger months.',
     'measure': 'Rank correlation of ledger scores with the following 12-month return, challenger against live, per reading.',
     'pass': 'Better in both halves: proposed for promotion (owner decides).',
     'fail': 'Otherwise the live engine stays.',
     'graded': 'From Dec 2028 (24 months of ledger, 12 of them graded) onward.'},
]
NOT_ALLOWED = [
    'Changing an anchor, weight, band line or engine rule without an amendment row naming the file, the date and the reason.',
    'Dropping, re-ordering or re-wording a hypothesis, or moving its pass or fail line.',
    'Editing a frozen ledger entry (forecast ledger, paper portfolio live record, challenger ledger): all three are append-only.',
    'Re-running 2027 with amended rules and reporting that instead of the frozen record. Amended rules are scored in shadow next to it.',
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def func_source(path, name):
    src = open(os.path.join(ROOT, path), encoding='utf-8').read()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return ast.get_source_segment(src, node)
    return None


def current():
    """{label: sha256} for every rule file and function as they are now."""
    out = {}
    for g in RULE_GLOBS:
        for p in sorted(glob.glob(os.path.join(ROOT, g))):
            out[os.path.relpath(p, ROOT)] = sha(open(p, 'rb').read())
    for path, name in RULE_FUNCS:
        s = func_source(path, name)
        out[f'{path}::{name}'] = sha(s.encode()) if s is not None else 'missing'
    return out


def combined(files, hyps):
    lines = '\n'.join(f'{k}:{v}' for k, v in sorted(files.items()))
    return sha((lines + '\n' + json.dumps(hyps, sort_keys=True)).encode())


def amended():
    """Paths named in amendment rows (backticked), with the earliest date each was amended."""
    out = {}
    if not os.path.exists(AMEND):
        return out
    for line in open(AMEND, encoding='utf-8'):
        m = re.match(r'\|\s*(\d{4}-\d{2}-\d{2})\s*\|', line)
        if m:
            for p in re.findall(r'`([^`]+)`', line):
                out.setdefault(p, m.group(1))
    return out


def check(manifest=None):
    """{'changed': [...], 'added': [...], 'removed': [...], 'unexplained': [...], 'hypotheses_changed': bool}"""
    m = manifest or json.load(open(MANIFEST))
    now = current()
    was = m['files']
    changed = sorted(k for k in now if k in was and now[k] != was[k])
    added = sorted(k for k in now if k not in was)
    removed = sorted(k for k in was if k not in now)
    am = amended()
    unexplained = [k for k in changed + added + removed if k not in am]
    hyp = combined({}, m['hypotheses']) != combined({}, HYPOTHESES)
    return {'changed': changed, 'added': added, 'removed': removed, 'unexplained': unexplained,
            'hypotheses_changed': hyp, 'amendments': len(am)}


def head():
    try:
        return subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip() or None
    except OSError:
        return None


def readme(m):
    L = ['# Pre-registration: the 2027 live test', '',
         f"Frozen on **{m['frozen']}**, after commit `{(m['after_commit'] or '?')[:12]}`. Combined SHA-256 of every rule "
         f"and hypothesis below:", '', f"`{m['combined_sha256']}`", '',
         'Scores before November 2026 were rebuilt with rules written knowing what happened, so they cannot prove '
         'anything. 2027 is the first full year scored at the time. This page fixes, before it starts, **what the board '
         'claims, how each claim will be measured, and what counts as a pass or a fail**. The commit that added it is '
         'the timestamp. Built by [`scripts/preregister.py`](../../scripts/preregister.py); the monthly '
         '[scoreboard](scoreboard.md) tracks it against doing nothing.', '',
         '## The claims', '']
    for h in m['hypotheses']:
        L += [f"### {h['id']}. {h['name']}", '', h['claim'], '',
              f"- **Measure:** {h['measure']}", f"- **Pass:** {h['pass']}", f"- **Fail:** {h['fail']}",
              f"- **Graded:** {h['graded']}", '']
    L += ['A pass is a pass on these terms only. With 12 monthly cohorts that overlap in time, a single year holds only a '
          'few independent outcomes: a pass is encouraging, not proof, and a fail is a strong warning.', '',
          '## What may not happen', ''] + [f'- {x}' for x in NOT_ALLOWED] + [
          '', '## What may happen, in the open', '',
          '- A rule may change, with a dated row in [AMENDMENTS.md](AMENDMENTS.md) naming each file and the reason. '
          'The test suite fails on any rule change without a row, and the scoreboard counts amendments.',
          '- New inputs, models and research may be added in shadow at any time. They are not part of this test.',
          '- Prices, inputs and the monthly runs carry on as usual: data is not a rule.', '',
          '## Frozen files and functions', '',
          '| File or function | SHA-256 (first 16) |', '|---|---|']
    L += [f'| `{k}` | `{v[:16]}` |' for k, v in sorted(m['files'].items())]
    L += ['', 'Check today\'s files against this list: `python3 scripts/preregister.py check`.', '']
    return '\n'.join(L)


def freeze():
    if os.path.exists(MANIFEST):
        sys.exit('manifest.json exists: the rules are already frozen. Amend in AMENDMENTS.md instead.')
    os.makedirs(OUT, exist_ok=True)
    files = current()
    m = {'about': 'Pre-registration of the 2027 live test (enhancement #1). Written once; never edit.',
         'frozen': datetime.date.today().isoformat(), 'after_commit': head(), 'files': files,
         'hypotheses': HYPOTHESES, 'not_allowed': NOT_ALLOWED, 'combined_sha256': combined(files, HYPOTHESES)}
    json.dump(m, open(MANIFEST, 'w'), indent=1)
    open(os.path.join(OUT, 'README.md'), 'w').write(readme(m))
    if not os.path.exists(AMEND):
        open(AMEND, 'w').write(
            '# Amendments to the 2027 pre-registration\n\n'
            'Every change to a frozen rule file after the freeze gets a row: the date, each file in backticks, and why. '
            'Rows are never edited or removed. `python3 scripts/preregister.py check` and the test suite fail on a rule '
            'change with no row.\n\n'
            '| Date | Files | Why | Effect on live scores |\n|---|---|---|---|\n')
    print(f"frozen {len(files)} rules; combined {m['combined_sha256']}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if cmd == 'freeze':
        freeze()
        return
    r = check()
    print(json.dumps(r, indent=1))
    if r['unexplained'] or r['hypotheses_changed']:
        sys.exit(1)


if __name__ == '__main__':
    main()
