"""Replay the band alerts over every committed data/signals.json: old rule (any band change between two
commits) vs the new rule in scripts/band_alerts.py (hysteresis, minimum days, extremes immediate, weekly digest).
  python3 scripts/research/alert_replay.py [--since 2026-11-25]   -> research/alerts/replay.md
"""
import datetime, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import band_alerts as ba  # noqa: E402


def commits(since):
    out = subprocess.run(['git', 'log', '--reverse', f'--since={since}', '--format=%H %ct', '--', 'data/signals.json'],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\n')
    for line in filter(None, out):
        h, t = line.split()
        dt = datetime.datetime.fromtimestamp(int(t), datetime.timezone(datetime.timedelta(hours=5, minutes=30)))
        yield h, dt


def load(h):
    raw = subprocess.run(['git', 'show', f'{h}:data/signals.json'], cwd=ROOT, capture_output=True, text=True).stdout
    try:
        return json.loads(raw)
    except Exception:
        return None


def old_changes(old, new):
    o = {i['id']: i for i in old.get('items', [])}
    n = 0
    names = []
    for i in new.get('items', []):
        if not ba.headline(i) or i.get('score') is None:
            continue
        p = o.get(i['id'])
        if p and p.get('score') is not None and p.get('band') != i.get('band'):
            n += 1; names.append(i['name'])
    return n, names


def main():
    since = sys.argv[sys.argv.index('--since') + 1] if '--since' in sys.argv else '2026-11-25'
    prev, state = None, {}
    old_posts, old_lines, new_posts, rows = 0, 0, [], []
    flips = {}
    for h, dt in commits(since):
        s = load(h)
        if not s:
            continue
        if prev is not None:
            n, names = old_changes(prev, s)
            if n:
                old_posts += 1; old_lines += n
                for x in names:
                    flips[x] = flips.get(x, 0) + 1
            first = not state.get('items')
            state, msgs = ba.run(s, state, dt.date())
            if first:
                msgs = []; state.setdefault('last_digest', dt.date().isoformat())
            for title, lines, kind in msgs:
                fp = ba.fingerprint(title, '\n'.join(lines))
                if fp in state.setdefault('posted', {}):
                    continue
                state['posted'][fp] = dt.date().isoformat()
                new_posts.append((dt.date().isoformat(), kind, title, lines))
            rows.append((dt.strftime('%Y-%m-%d %H:%M'), n, sum(1 for m in msgs)))
        else:
            ba.run(s, state, dt.date()); state.setdefault('last_digest', dt.date().isoformat())
        prev = s
    L = ['# Band alerts: old rule vs new rule, replayed', '',
         f'Every commit of `data/signals.json` since {since} ({len(rows) + 1} builds), replayed through both rules '
         '(`scripts/research/alert_replay.py`). Old: any band change between two builds opened an issue. New: '
         f'{ba.HYST:g}-point hysteresis, {ba.MIN_DAYS} separate days in the new band, Strong buy and Exit immediately, the rest in a Monday digest.', '',
         f'- **Old rule:** {old_posts} issues carrying {old_lines} band-change lines.',
         f'- **New rule:** {len(new_posts)} issues ({sum(k == "extreme" for _, k, _, _ in new_posts)} immediate, {sum(k == "digest" for _, k, _, _ in new_posts)} weekly digests).', '',
         '## Readings that changed band most often under the old rule', '', '| Reading | Old alerts |', '|---|---|']
    L += [f'| {k} | {v} |' for k, v in sorted(flips.items(), key=lambda t: -t[1])[:12]]
    L += ['', '## What the new rule would have sent', '']
    for d, k, t, lines in new_posts:
        L += [f'**{d} · {t}**', ''] + [f'- {x}' for x in lines[:25]] + ([f'- …and {len(lines) - 25} more'] if len(lines) > 25 else []) + ['']
    if not new_posts:
        L.append('Nothing.')
    os.makedirs(os.path.join(ROOT, 'research', 'alerts'), exist_ok=True)
    open(os.path.join(ROOT, 'research', 'alerts', 'replay.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L[:12]))


if __name__ == '__main__':
    main()
