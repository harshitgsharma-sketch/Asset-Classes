#!/usr/bin/env python3
"""
Fetch archive: every version of every downloaded or hand-researched input file, dated, fingerprinted, and
retrievable as it stood on any day.

Why: the fetch scripts overwrite their files, and sources revise history (index levels, World Bank monthly prices,
official series). A back-test on today's files quietly uses numbers nobody had at the time. Git already keeps the
bytes of every committed version, so this keeps no second copy: it keeps the index that git lacks, one row per
version with the day it was known, its SHA-256, its git blob id (to get the bytes back), its size, and, for CSVs,
how many rows were appended, revised or removed against the version before. A revised past row is the signal that
matters: history changed after the fact.

Files: research/fetch-archive/vintages-YYYY.jsonl (append-only, one JSON object per file version)
       research/fetch-archive/README.md           (what is archived, and the revisions so far)

Usage:
  python3 -I scripts/fetch_archive.py              record today's versions (daily, after the fetches, before commit)
  python3 -I scripts/fetch_archive.py --backfill   one-off: rebuild the index from git history (needs full history)
  python3 -I scripts/fetch_archive.py --as-of models/commodity-prices-monthly.csv 2026-11-15 > old.csv

In Python: fetch_archive.as_of(path, '2026-11-15') -> bytes of the version known at the end of that day (UTC).
"""
import csv, glob, hashlib, io, json, os, subprocess, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'research', 'fetch-archive')

# What is archived: files written by the fetch scripts, and the hand-researched monthly inputs.
WATCH = [
    'data/prices.json', 'data/funds.json',
    'models/commodity-prices-monthly.csv', 'models/crypto-prices-monthly.csv',
    'models/nse-history/*.csv', 'models/bse-history/*.csv', 'models/official/*',
    'models/*-inputs-monthly.csv',
]
KEYS = {'index', 'id', 'series', 'ticker', 'name', 'scheme', 'kind', 'code', 'key', 'symbol', 'period', 'indicator'}
SAMPLE = 5
# Bookkeeping columns: a new stamp here is not a change to the data.
META = {'fetched', 'fetched_at', 'retrieved', 'updated', 'updated_at', 'as_of', 'asof', 'source', 'note', 'notes', 'url'}


def watched():
    out = set()
    for g in WATCH:
        out.update(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, g)) if os.path.isfile(p))
    return sorted(out)


def blob_id(b):
    """Git's object id for these bytes (what `git hash-object` prints)."""
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()


def git(*a, binary=False):
    r = subprocess.run(['git', '-C', ROOT] + list(a), capture_output=True)
    if r.returncode:
        return None
    return r.stdout if binary else r.stdout.decode()


def parse_csv(b):
    """(header, {key: row}) or (header, None) when rows have no unique key."""
    try:
        rows = list(csv.reader(io.StringIO(b.decode('utf-8-sig'))))
    except Exception:
        return None, None
    if not rows:
        return [], {}
    h, body = rows[0], [r for r in rows[1:] if any(c.strip() for c in r)]
    kc = [0] + [j for j, c in enumerate(h[:5]) if j and c.strip().lower() in KEYS]
    d = {}
    for r in body:
        k = tuple(r[j] if j < len(r) else '' for j in kc)
        if k in d:
            return h, None
        d[k] = r
    return h, d


def describe(path, b, prev=None):
    """Row for one version; against the previous version's bytes when given."""
    v = {'path': path, 'sha256': hashlib.sha256(b).hexdigest(), 'blob': blob_id(b), 'bytes': len(b)}
    if not path.endswith('.csv'):
        return v
    h, d = parse_csv(b)
    if d is None:
        v['rows'] = max(0, b.count(b'\n') - 1)
        return v
    v['rows'] = len(d)
    if d:
        v['last_key'] = '|'.join(max(d))
    if prev is None:
        return v
    ph, pd_ = parse_csv(prev)
    if pd_ is None or ph != h:
        v['note'] = 'columns changed' if pd_ is not None else 'previous version had no unique key'
        return v
    # The previous version's latest period (e.g. this month, still filling in) is expected to change: counted
    # apart as `current`. Only changes to periods before it are revisions of history.
    cur = max(k[0] for k in pd_) if pd_ else None
    keep = [j for j, c in enumerate(h) if c.strip().lower() not in META]
    val = lambda r: [r[j] if j < len(r) else '' for j in keep]
    chg = [k for k in d if k in pd_ and val(d[k]) != val(pd_[k])]
    rev = sorted(k for k in chg if k[0] != cur)
    v.update(appended=sum(1 for k in d if k not in pd_), current=len(chg) - len(rev), revised=len(rev),
             removed=sum(1 for k in pd_ if k not in d))
    if rev:
        v['revised_keys'] = ['|'.join(k) for k in rev[-SAMPLE:]]
    return v


def load():
    rows = []
    for f in sorted(glob.glob(os.path.join(OUT, 'vintages-*.jsonl'))):
        rows += [json.loads(l) for l in open(f) if l.strip()]
    return sorted(rows, key=lambda r: (r['known'], r['path']))


def append(rows):
    os.makedirs(OUT, exist_ok=True)
    by = {}
    for r in rows:
        by.setdefault(r['known'][:4], []).append(r)
    for y, rs in by.items():
        with open(os.path.join(OUT, f'vintages-{y}.jsonl'), 'a') as f:
            for r in rs:
                f.write(json.dumps(r, separators=(',', ':'), sort_keys=True) + '\n')


def last_by_path(rows):
    out = {}
    for r in rows:
        out[r['path']] = r
    return out


def prev_bytes(path, last):
    """Bytes of the last recorded version: from its blob, else from HEAD."""
    if last:
        b = git('cat-file', '-p', last['blob'], binary=True)
        if b is not None:
            return b
    return git('show', f'HEAD:{path}', binary=True)


def record(now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    rows = load()
    last = last_by_path(rows)
    new = []
    for p in watched():
        b = open(os.path.join(ROOT, p), 'rb').read()
        L = last.get(p)
        if L and L['blob'] == blob_id(b):
            continue
        pb = prev_bytes(p, L)
        v = describe(p, b, pb if pb is not None and blob_id(pb) != blob_id(b) else None)
        v['known'] = now
        v['how'] = 'daily run'
        new.append(v)
    append(new)
    return new


def backfill():
    """Rebuild the index from git history: each committed version, known from its commit time."""
    if (git('rev-parse', '--is-shallow-repository') or '').strip() == 'true':
        sys.exit('backfill needs full history (this checkout is shallow)')
    have = {(r['path'], r['blob']) for r in load()}
    new = []
    for p in watched():
        log = git('log', '--reverse', '--format=%H %cI', '--', p) or ''
        prev = None
        for line in log.split('\n'):
            if not line.strip():
                continue
            c, t = line.split()
            b = git('show', f'{c}:{p}', binary=True)
            if b is None:                       # deleted in this commit
                prev = None
                continue
            if prev is not None and blob_id(prev) == blob_id(b):
                continue
            if (p, blob_id(b)) not in have:
                v = describe(p, b, prev)
                v['known'] = datetime.datetime.fromisoformat(t.replace('Z', '+00:00')).astimezone(datetime.timezone.utc).isoformat()
                v['how'] = 'backfill from git'
                v['commit'] = c[:12]
                new.append(v)
                have.add((p, blob_id(b)))
            prev = b
    append(sorted(new, key=lambda r: (r['known'], r['path'])))
    return new


def vintage(path, when, rows=None):
    """The archive row for `path` as known at the end of day `when` (YYYY-MM-DD, UTC), or None."""
    cut = when if 'T' in when else when + 'T23:59:59+00:00'
    best = None
    for r in rows if rows is not None else load():
        if r['path'] == path and r['known'] <= cut:
            best = r
    return best


def as_of(path, when):
    v = vintage(path, when)
    if not v:
        return None
    b = git('cat-file', '-p', v['blob'], binary=True)
    if b is None or hashlib.sha256(b).hexdigest() != v['sha256']:
        raise RuntimeError(f'{path} @ {when}: blob {v["blob"]} missing or altered')
    return b


def readme(rows):
    by = {}
    for r in rows:
        by.setdefault(r['path'], []).append(r)
    L = ['# Fetch archive', '',
         'Every version of every downloaded or hand-researched input file, with the day it was known. Written by '
         '`scripts/fetch_archive.py` on every daily run, before the commit; the bytes stay in git, and each row keeps '
         'the git blob id and SHA-256 to get them back and prove they are unchanged.', '',
         '**Why it matters.** Sources revise their history. A back-test run on today\'s files uses numbers that '
         'nobody had at the time. With this index, any file can be read as it stood on a given day:', '',
         '```', 'python3 -I scripts/fetch_archive.py --as-of models/commodity-prices-monthly.csv 2026-11-15', '```', '',
         '"Revised" counts past rows (same date and key) whose values differ from the version before: history '
         'changed after the fact. Updates to the latest period of the version before (a month still filling in, '
         'a "latest" snapshot) are expected and counted apart as `current`, not as revisions. Versions before the daily recording began are rebuilt from git history '
         '(known = commit time). `vintages-YYYY.jsonl` is append-only.', '',
         f'{len(rows)} versions of {len(by)} files, {rows[0]["known"][:10] if rows else "-"} to '
         f'{rows[-1]["known"][:10] if rows else "-"}.', '',
         '| File | Versions | First known | Last change | Rows now | Past rows revised | Last revision |',
         '|---|---:|---|---|---:|---:|---|']
    for p in sorted(by):
        rs = by[p]
        rv = [r for r in rs if r.get('revised')]
        L.append(f"| `{p}` | {len(rs)} | {rs[0]['known'][:10]} | {rs[-1]['known'][:10]} | {rs[-1].get('rows', '')} | "
                 f"{sum(r['revised'] for r in rv)} | {rv[-1]['known'][:10] + ' (' + ', '.join(rv[-1].get('revised_keys', [])[:2]) + ')' if rv else '-'} |")
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'README.md'), 'w').write('\n'.join(L) + '\n')


def main(a):
    if a[:1] == ['--as-of']:
        b = as_of(a[1], a[2])
        if b is None:
            sys.exit(f'no version of {a[1]} known by {a[2]}')
        sys.stdout.buffer.write(b)
        return
    new = backfill() if a[:1] == ['--backfill'] else record()
    rows = load()
    readme(rows)
    rv = [r for r in new if r.get('revised')]
    print(f'fetch archive: {len(new)} new versions ({len(rv)} with revised past rows); {len(rows)} in all')
    for r in rv[:10]:
        print(f"  revised {r['revised']:4} rows in {r['path']} (e.g. {', '.join(r.get('revised_keys', [])[:2])})")


if __name__ == '__main__':
    main(sys.argv[1:])
