"""Indian economy view: scoring, sources, quarter trend and the like-for-like move."""
import csv, os, sys
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import india_economy as ie


def test_ten_macro_ten_micro():
    views = [v[0] for v in ie.IND.values()]
    assert views.count('macro') == 10 and views.count('micro') == 10


def test_scores_clip_and_invert():
    assert ie.score('gdp', 8.5) == 100 and ie.score('gdp', 4) == 0 and ie.score('gdp', 7) == 50
    assert ie.score('gsec', 6.0) == 100 and ie.score('gsec', 7.5) == 0          # lower yield = stronger
    assert ie.score('inr', -2) == 100 and ie.score('inr', 4) == 0               # weaker rupee = lower score
    assert ie.score('cpi', 4) == 100 and ie.score('cpi', 2) == ie.score('cpi', 6) == 50


def test_every_row_is_sourced_and_known():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'knowledge', 'india-economy-quarterly.csv'), encoding='utf-8')))
    assert rows and all(r['indicator'] in ie.IND and r['source'] and r['url'] for r in rows)
    assert len({(r['indicator'], r['quarter']) for r in rows}) == len(rows)


def test_build_trend_and_like_for_like(tmp_path):
    p = tmp_path / 'e.csv'
    with open(p, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['indicator', 'quarter', 'value', 'source', 'url', 'note'])
        for k in ie.IND:
            w.writerow([k, 'FY27Q1', 0 if k != 'cpi' else 4, 's', 'u', ''])
        w.writerow(['gdp', 'FY27Q2', 8.5, 's', 'u', ''])        # one macro and one micro reading in the new quarter
        w.writerow(['eway', 'FY27Q2', 20, 's', 'u', ''])
    e = ie.build(path=str(p))
    t = e['trend']
    assert [x['q'] for x in t] == ['FY27Q1', 'FY27Q2'] and t[1]['macro_n'] == 1 and t[1]['micro_n'] == 1
    assert t[1]['macro'] == 100 and t[1]['micro'] == 100
    gdp0 = ie.score('gdp', 0)
    assert t[1]['move_macro'] == pytest.approx(100 - gdp0) and t[1]['move_micro'] == pytest.approx(100 - ie.score('eway', 0))
    assert e['now']['label'].startswith('Q2 FY27')


def test_quarter_labels():
    assert ie.qlabel('FY27Q1') == 'Q1 FY27 (Apr–Jun 2026)' and ie.qlabel('FY26Q4') == 'Q4 FY26 (Jan–Mar 2026)'
