"""Browser tests for the site: a real Chromium (Playwright) against the repo served over HTTP.
Skipped when Playwright is not installed, so the plain pytest run does not need a browser.

    pip install playwright pytest-playwright && python -m playwright install chromium
    python -m pytest tests/browser -q
"""
import functools, http.server, os, socketserver, threading
import pytest

try:
    import playwright  # noqa: F401
except ImportError:          # no browser here (the main pytest job): leave these tests out
    collect_ignore_glob = ['test_*.py']
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@pytest.fixture(scope='session')
def site():
    """The repo folder served on a free local port (private/ is not linked from the site and never read)."""
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{srv.server_address[1]}/'
    srv.shutdown()


@pytest.fixture
def board(page, site):
    """The board loaded, with console errors and page errors collected. Outside calls (live prices) are blocked so
    the tests do not depend on the network."""
    errors = []
    page.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    page.on('console', lambda m: m.type == 'error' and errors.append(f'console: {m.text}'))
    page.route(lambda u: not u.startswith(site), lambda r: r.abort())
    page.goto(site)
    page.wait_for_selector('html[data-ready="1"]')
    page.wait_for_selector('#view .tabhead')
    page.errors = errors
    return page
