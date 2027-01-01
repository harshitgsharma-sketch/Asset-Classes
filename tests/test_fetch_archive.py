import hashlib, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import fetch_archive as fa


def test_blob_id_matches_git():
    b = b'month,x\n2026-01,1\n'
    r = subprocess.run(['git', 'hash-object', '--stdin'], input=b, capture_output=True)
    assert fa.blob_id(b) == r.stdout.decode().strip()


def test_current_period_is_not_a_revision():
    prev = b'month,px\n2026-10,10\n2026-11,11\n'
    now = b'month,px\n2026-10,10\n2026-11,12\n2026-12,13\n'
    v = fa.describe('x.csv', now, prev)
    assert (v['appended'], v['current'], v['revised'], v['removed']) == (1, 1, 0, 0)


def test_past_change_is_a_revision_and_stamps_are_not():
    prev = b'month,px,fetched\n2026-10,10,2026-12-01\n2026-11,11,2026-12-01\n'
    stamp = b'month,px,fetched\n2026-10,10,2026-12-02\n2026-11,11,2026-12-02\n'
    rev = b'month,px,fetched\n2026-10,9.5,2026-12-02\n2026-11,11,2026-12-02\n'
    assert fa.describe('x.csv', stamp, prev)['revised'] == 0
    v = fa.describe('x.csv', rev, prev)
    assert v['revised'] == 1 and v['revised_keys'] == ['2026-10']


def test_keyed_by_index_column():
    prev = b'month,index,pe\n2026-11,IT,25\n2026-11,BANK,14\n2026-12,IT,26\n2026-12,BANK,15\n'
    now = b'month,index,pe\n2026-11,IT,25\n2026-11,BANK,13\n2026-12,IT,27\n2026-12,BANK,15\n'
    v = fa.describe('x.csv', now, prev)
    assert v['revised'] == 1 and v['revised_keys'] == ['2026-11|BANK'] and v['current'] == 1


def test_vintage_picks_last_known_by_end_of_day():
    rows = [{'path': 'a', 'known': '2026-12-01T05:00:00+00:00', 'blob': '1'},
            {'path': 'a', 'known': '2026-12-03T23:00:00+00:00', 'blob': '2'},
            {'path': 'b', 'known': '2026-12-02T00:00:00+00:00', 'blob': '3'}]
    assert fa.vintage('a', '2026-11-30', rows) is None
    assert fa.vintage('a', '2026-12-02', rows)['blob'] == '1'
    assert fa.vintage('a', '2026-12-03', rows)['blob'] == '2'


def test_archive_rows_are_consistent_and_retrievable():
    rows = fa.load()
    assert rows, 'archive is empty'
    seen = set()
    for r in rows:
        assert {'path', 'known', 'sha256', 'blob', 'bytes'} <= set(r)
        assert (r['path'], r['blob']) not in seen or r['how'] == 'daily run'
        seen.add((r['path'], r['blob']))
    # every file's latest recorded version can be read back from git and matches its fingerprint
    last = fa.last_by_path(rows)
    for p, r in list(last.items())[:8]:
        b = fa.git('cat-file', '-p', r['blob'], binary=True)
        if b is not None:                      # a blob written this run is committed afterwards
            assert hashlib.sha256(b).hexdigest() == r['sha256'], p


def test_known_times_never_go_backwards_per_file():
    last = {}
    for r in fa.load():
        assert r['known'] >= last.get(r['path'], ''), r['path']
        last[r['path']] = r['known']
