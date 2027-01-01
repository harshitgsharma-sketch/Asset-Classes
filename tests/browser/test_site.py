"""The site in a real browser: every tab renders, the side panel works by mouse and keyboard, band names are
written out, the page fits a phone, and a missing data file says so instead of a blank page."""
import re
import pytest

pytest.importorskip('playwright')

TABS = ['snapshot', 'economy', 'india', 'global', 'commod', 'crypto', 'fixed', 'realestate', 'knowledge', 'notes',
        'portfolio', 'health', 'snapshot/trends']
# live-price calls are blocked in the tests; a failed outside fetch is expected, nothing else is
IGNORE = re.compile(r'net::ERR_FAILED|ERR_BLOCKED|Failed to load resource')


def errors(page):
    return [e for e in page.errors if not IGNORE.search(e)]


def test_scripts_load_in_parallel_and_in_order(board):
    names = board.evaluate("performance.getEntriesByType('resource').map(r=>r.name.split('/').pop().split('?')[0])")
    for f in ['signals.json', '1-core.js', '9-router.js', 'lab.js', 'playbook.js']:
        assert f in names
    order = board.evaluate("[...document.querySelectorAll('body>script')].map(s=>(s.textContent.match(/\\/\\/# sourceURL=(\\S+)\\s*$/)||[])[1]).filter(Boolean)")
    assert order[:9] == [f'js/{i}-{n}.js' for i, n in enumerate(
        ['core', 'trends-notes', 'drawer', 'tabs', 'snapshot', 'views', 'panel', 'portfolio', 'router'], 1)]
    assert order[9:] == ['lab.js', 'playbook.js']


@pytest.mark.parametrize('tab', TABS)
def test_every_tab_renders_without_errors(board, tab):
    board.evaluate(f"location.hash='#{tab}'")
    board.wait_for_function("document.getElementById('view').innerText.length>300")
    if tab == 'knowledge':
        board.wait_for_timeout(300)
    assert not errors(board), errors(board)
    assert board.locator('#view h1, #view h2').count() >= 1


def test_nav_marks_the_current_tab(board):
    board.click('#nav a[href="#crypto"]')
    board.wait_for_function("document.querySelector('#view h1')?.textContent.trim()==='Crypto'")
    assert board.locator('#nav a.on').get_attribute('href') == '#crypto'
    assert board.locator('#view h1').inner_text().strip() == 'Crypto'


def test_panel_opens_shows_sections_and_closes_with_escape(board):
    board.evaluate("location.hash='#india'")
    board.wait_for_selector('#view .vlink, #view .row[data-id]')
    opener = board.locator('#view .vlink, #view .row[data-id]').first
    opener.click()
    dr = board.locator('#drawer.open')
    dr.wait_for()
    heads = board.evaluate("[...document.querySelectorAll('#drawer h4')].map(h=>h.textContent.trim())")
    assert 'Back-test' in heads and len(heads) >= 4, heads
    assert board.evaluate("document.activeElement.closest('#drawer')!==null"), 'focus moves into the panel'
    board.keyboard.press('Escape')
    board.wait_for_selector('#drawer:not(.open)')
    assert not errors(board), errors(board)


def test_panel_opens_from_the_keyboard(board):
    row = board.locator('#view [data-id][tabindex="0"]').first
    row.wait_for()
    row.focus()
    board.keyboard.press('Enter')
    board.wait_for_selector('#drawer.open')
    board.keyboard.press('Escape')
    board.wait_for_selector('#drawer:not(.open)')


def test_band_names_are_written_not_only_coloured(board):
    bands = {'Strong buy', 'Buy', 'Accumulate', 'Hold', 'Trim', 'Exit'}
    text = board.locator('#view').inner_text() + board.locator('header').inner_text()
    assert len([b for b in bands if b in text]) >= 3


def test_toggle_buttons_report_their_state(board):
    t = board.locator('button[aria-pressed]').first
    before = t.get_attribute('aria-pressed')
    t.click()
    assert t.get_attribute('aria-pressed') != before


def test_fits_a_phone(page, site):
    page.set_viewport_size({'width': 360, 'height': 800})  # a common Android width
    page.route(lambda u: not u.startswith(site), lambda r: r.abort())
    page.goto(site)
    page.wait_for_selector('#view .tabhead')
    for tab in TABS:
        page.evaluate(f"location.hash='#{tab}'")
        page.wait_for_timeout(300)
        over = page.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
        assert over <= 1, f'{tab} is {over}px wider than a phone'


def test_missing_data_file_says_so(page, site):
    page.route('**/data/signals.json*', lambda r: r.fulfill(status=404, body='gone'))
    page.route(lambda u: not u.startswith(site), lambda r: r.abort())
    page.goto(site)
    page.wait_for_selector('#view .loading:has-text("Could not load")')
    assert '404' in page.locator('#view').inner_text()
