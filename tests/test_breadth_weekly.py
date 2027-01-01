import csv, datetime, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import fetch_official as fo


def test_week_label_is_the_friday_of_the_iso_week():
    assert fo.week_label('2026-12-28') == '2027-01-01'     # Monday
    assert fo.week_label('2027-01-01') == '2027-01-01'     # Friday
    assert fo.week_label('2027-01-03') == '2027-01-01'     # Sunday


def run_breadth(tmp_path, items, old_rows=None):
    (tmp_path / 'data').mkdir(exist_ok=True)
    (tmp_path / 'out').mkdir(exist_ok=True)
    json.dump({'items': items}, open(tmp_path / 'data' / 'parabolic.json', 'w'))
    path = tmp_path / 'out' / 'breadth-weekly.csv'
    if old_rows:
        with open(path, 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['week', 'stocks', 'pct_above_ema150']); w.writerows(old_rows)
    r0, o0 = fo.ROOT, fo.OUT
    fo.ROOT, fo.OUT = str(tmp_path), str(tmp_path / 'out')
    try:
        fo.breadth()
    finally:
        fo.ROOT, fo.OUT = r0, o0
    return list(csv.DictReader(open(path)))


def test_stale_stocks_and_drifted_days_fall_in_the_same_week(tmp_path):
    items = {}
    for n in range(300):
        # most stocks sampled on Friday, some a day behind (Thursday): still one week, all stocks counted
        day = '2026-12-24' if n % 3 else '2026-12-23'
        items[f'STK_{n}'] = {'gap_weekly_2y': [[day, 0.05 if n < 150 else -0.05], ['2026-12-31', 0.01]]}
    rows = run_breadth(tmp_path, items, old_rows=[['2026-12-22', 275, 40.0], ['2026-12-18', 280, 41.0]])
    weeks = [r['week'] for r in rows]
    assert weeks == ['2026-12-18', '2026-12-25', '2027-01-01']      # the off-label 22 Dec row is dropped
    assert rows[1]['stocks'] == '300' and rows[1]['pct_above_ema150'] == '50.0'


def test_thin_weeks_are_not_written(tmp_path):
    items = {f'STK_{n}': {'gap_weekly_2y': [['2026-12-31', 0.01]] + ([['2026-12-24', 0.02]] if n < 220 else [])}
             for n in range(400)}
    rows = run_breadth(tmp_path, items)
    assert [r['week'] for r in rows] == ['2027-01-01']              # 220 of 400 stocks is under 80%


def test_published_file_is_one_row_per_week():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'models', 'official', 'breadth-weekly.csv'))))
    assert all(datetime.date.fromisoformat(r['week']).weekday() == 4 for r in rows)
    assert len({r['week'] for r in rows}) == len(rows)
