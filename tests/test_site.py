"""The site is safe to publish and works in a real browser.

Static checks always run. The browser checks open the site in headless Chrome,
and are skipped when Chrome isn't installed.
"""

import functools
import json
import re
import shutil
import subprocess
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from tests.helpers import SITE

INDEX = SITE / "index.html"
HTML = INDEX.read_text(encoding="utf-8")

CHROME_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("google-chrome-stable") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]
CHROME = next((p for p in CHROME_PATHS if p and Path(p).exists()), None)


# ---------- static checks ----------


def test_local_assets_exist():
    refs = re.findall(r'(?:src|href)="(assets/[^"?#]+)', HTML)
    assert refs, "index.html references no local assets"
    missing = [r for r in refs if not (SITE / r).is_file()]
    assert not missing, missing


def test_content_security_policy():
    csp = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', HTML)
    assert csp, "missing Content-Security-Policy"
    policy = csp.group(1)
    assert "default-src 'none'" in policy
    assert "script-src 'self'" in policy
    assert "unsafe-inline" not in policy and "unsafe-eval" not in policy


def test_no_inline_scripts_styles_or_handlers():
    assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", HTML), "inline <script> found"
    assert "<style" not in HTML, "inline <style> found"
    assert not re.search(r"\sstyle=", HTML), "inline style attribute found"
    assert not re.search(r"\son[a-z]+=", HTML), "inline event handler found"


def test_external_links_are_isolated():
    for tag in re.findall(r"<a\b[^>]*>", HTML):
        if 'target="_blank"' in tag:
            assert 'rel="noopener noreferrer"' in tag, tag


def test_only_https_external_resources():
    for url in re.findall(r'(?:src|href)="(https?://[^"]+)', HTML):
        assert url.startswith("https://"), url


def test_app_escapes_data_before_rendering():
    app = (SITE / "assets" / "js" / "app.js").read_text(encoding="utf-8")
    for expr in ("esc(item.title)", "esc(item.why)", "esc(step.summary)", "esc(chapter.summary)", "esc(q.quote)"):
        assert expr in app, f"{expr} missing: data must be escaped before it reaches the page"


# ---------- browser checks ----------

PROBE = r"""
(function () {
  var started = Date.now();
  var scrolled = false;
  var timer = setInterval(function () {
    var q = function (s) { return document.querySelectorAll(s); };
    var step = document.getElementById('step-3');
    if (step && !scrolled) {
      step.scrollIntoView({ behavior: 'instant', block: 'start' });
      scrolled = true;
      return;
    }
    var visible = document.querySelector('.table-wrap').classList.contains('in');
    if (!(scrolled && visible) && Date.now() - started < 4000) return;
    clearInterval(timer);
    var d = document.documentElement;
    var bad = 0;
    q('a[href^="#"]').forEach(function (a) {
      var id = a.getAttribute('href').slice(1);
      if (id && !document.getElementById(id)) bad++;
    });
    var out = document.createElement('pre');
    out.id = 'probe';
    out.textContent = JSON.stringify({
      steps: q('tr.week').length,
      chapters: q('tr.chapter').length,
      items: q('#planBody a.item').length,
      night: q('#nightList a.item').length,
      quotes: q('.flip').length,
      status: q('#planBody .status').length,
      brokenAnchors: bad,
      pathVisible: visible,
      overflow: d.scrollWidth - d.clientWidth
    });
    document.body.appendChild(out);
  }, 150);
})();
"""


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    if CHROME is None:
        pytest.skip("Google Chrome or Chromium not installed")
    root = tmp_path_factory.mktemp("site")
    shutil.copytree(SITE, root, dirs_exist_ok=True)
    page = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', "", HTML)
    page = page.replace("</body>", '<script src="probe.js"></script>\n</body>')
    (root / "index.html").write_text(page, encoding="utf-8")
    (root / "probe.js").write_text(PROBE, encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_QuietHandler, directory=str(root)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}/index.html"
    httpd.shutdown()


def _probe(url, width):
    dom = subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--window-size={width},900",
            "--virtual-time-budget=8000",
            "--dump-dom",
            url,
        ],
        capture_output=True,
        text=True,
        timeout=60,
    ).stdout
    match = re.search(r'<pre id="probe">(.*?)</pre>', dom, re.S)
    assert match, "the page did not finish loading"
    return json.loads(match.group(1).replace("&quot;", '"'))


@pytest.mark.parametrize("width", [1400, 390], ids=["desktop", "phone"])
def test_page_renders(server, path_data, all_items, width):
    result = _probe(server, width)
    steps = sum(len(c["steps"]) for c in path_data["chapters"])
    assert result["status"] == 0, "the path failed to load"
    assert result["chapters"] == len(path_data["chapters"])
    assert result["steps"] == steps
    assert result["items"] + result["night"] == len(all_items)
    assert result["quotes"] == len(path_data["quotes"])
    assert result["brokenAnchors"] == 0
    assert result["pathVisible"], "the path table stays invisible when scrolled into view"
    assert result["overflow"] <= 0, f"sideways scrolling at {width}px"
