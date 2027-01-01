#!/usr/bin/env python3
"""Checks what a visitor can do and build.py cannot see: search, the one-minute tour, a project's Live tab.
It serves this folder itself and drives a hidden Chrome. Standard library only.

    python3 tools/check_site.py             every check
    python3 tools/check_site.py search      one group: rules, search, tour or live

Needs Google Chrome. Set CHROME to its path when it is not in /Applications.
"""
import base64, copy, functools, http.server, json, os, re, shutil, socket, struct, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
KEYS = {"Enter": 13, "Escape": 27, "ArrowDown": 40, "ArrowUp": 38, "ArrowRight": 39, " ": 32, "/": 191, "k": 75}
SEEN = "(el => !!el && getComputedStyle(el).display !== 'none' && getComputedStyle(el).visibility !== 'hidden' && el.getBoundingClientRect().width > 0)"
LIVE = next(p for p in SITE["projects"] if build.live_links(p))                    # a project that runs on this host
AWAY = [p for p in SITE["projects"] if not build.live_links(p)]                    # projects that do not


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Tab:
    """One hidden Chrome tab, spoken to over the DevTools protocol."""

    def __init__(self, base):
        self.base, self.errors, self.n, self.buf, self.fixed = base, [], 0, b"", None
        port, self.dir = free_port(), tempfile.mkdtemp()
        self.chrome = subprocess.Popen(
            [CHROME, "--headless=new", "--hide-scrollbars", f"--remote-debugging-port={port}", f"--user-data-dir={self.dir}", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list"))
                break
            except Exception:
                time.sleep(.1)
        url = next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"]
        host, path = url[5:].split("/", 1)
        self.s = socket.create_connection((host.split(":")[0], int(host.split(":")[1])))
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.send(f"GET /{path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        while b"\r\n\r\n" not in self.buf:
            self.buf += self.s.recv(4096)
        self.buf = self.buf.split(b"\r\n\r\n", 1)[1]
        for domain in ("Runtime", "Page"):
            self.send(f"{domain}.enable")

    def _take(self, n):
        while len(self.buf) < n:
            more = self.s.recv(1 << 20)
            if not more:
                raise EOFError
            self.buf += more
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _message(self):
        data = b""
        while True:
            b0, b1 = self._take(2)
            size = b1 & 127
            if size == 126:
                size = struct.unpack(">H", self._take(2))[0]
            elif size == 127:
                size = struct.unpack(">Q", self._take(8))[0]
            data += self._take(size)
            if b0 & 0x80:
                return json.loads(data)

    def send(self, method, **params):
        self.n += 1
        body = json.dumps({"id": self.n, "method": method, "params": params}).encode()
        size, mask = len(body), os.urandom(4)
        head = bytes([0x81]) + (bytes([0x80 | size]) if size < 126 else bytes([0x80 | 126]) + struct.pack(">H", size) if size < 65536 else bytes([0x80 | 127]) + struct.pack(">Q", size))
        self.s.send(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(body)))
        while True:
            m = self._message()
            if m.get("method") == "Runtime.exceptionThrown":
                d = m["params"]["exceptionDetails"]
                self.errors.append(d.get("exception", {}).get("description", d.get("text")))
            if m.get("id") == self.n:
                return m.get("result", m.get("error"))

    def open(self, path, phone=False, scripts=True, size=(1440, 900), layout=None):
        w, h = (390, 844) if phone else size
        if self.fixed:
            self.send("Page.removeScriptToEvaluateOnNewDocument", identifier=self.fixed)
            self.fixed = None
        if layout is not None:          # the home page draws one of its layouts at random: this makes it the one asked for
            self.fixed = self.send("Page.addScriptToEvaluateOnNewDocument", source=f"Math.random = () => {layout / len(build.LAYOUTS['d']) + .01}")["identifier"]
        self.send("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=phone)
        self.send("Emulation.setTouchEmulationEnabled", enabled=phone)
        self.send("Emulation.setScriptExecutionDisabled", value=not scripts)
        self.errors.clear()
        self.send("Page.navigate", url=self.base + path)
        self.until("document.readyState === 'complete'", "the page to load")

    def js(self, expr):
        r = self.send("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            raise AssertionError(f"could not run: {expr[:90]} ({r['exceptionDetails'].get('exception', {}).get('description', '')[:120]})")
        return r.get("result", {}).get("value")

    def until(self, expr, what, secs=10):
        end = time.time() + secs
        while time.time() < end:
            if self.js(expr):
                return
            time.sleep(.1)
        raise AssertionError(f"waited {secs} s for {what}")

    def key(self, name, meta=False):
        more = {"key": name, "code": name, "windowsVirtualKeyCode": KEYS[name], "modifiers": 4 if meta else 0}
        self.send("Input.dispatchKeyEvent", type="rawKeyDown", **more)
        self.send("Input.dispatchKeyEvent", type="keyUp", **more)

    def type(self, text):
        self.send("Input.insertText", text=text)

    def click(self, sel):
        if not self.js(f"(el => {{ if (!el) return false; el.focus(); el.click(); return true; }})(document.querySelector({json.dumps(sel)}))"):
            raise AssertionError(f"nothing to press at {sel}")

    def html(self, path):
        return urllib.request.urlopen(self.base + path).read().decode()

    def close(self):
        self.chrome.kill()
        shutil.rmtree(self.dir, ignore_errors=True)


def same(got, want, what):
    if got != want:
        raise AssertionError(f"{what}: expected {want!r}, got {got!r}")


# ---------- the rules of site.json (build.py --check) ----------

def rules_site_json_passes(t):
    """site.json keeps every rule."""
    same(build.check(SITE), [], "problems")


def rules_a_tour_stop_must_be_on_the_home_page(t):
    """A tour stop that names nothing on the home page is refused."""
    assert SITE.get("tour"), "site.json has no tour"
    site = copy.deepcopy(SITE)
    site["tour"][1]["at"] = "no-such-thing"
    assert any("no-such-thing" in line for line in build.check(site)), "no problem was reported"


def rules_a_tour_stop_is_not_in_the_bottom_row(t):
    """A tour stop in the bottom row of the home page, where the caption stands, is refused."""
    assert SITE.get("tour"), "site.json has no tour"
    site, low = copy.deepcopy(SITE), build.desk_items(SITE)[3]
    site["tour"][1]["at"] = low.get("slug", low.get("id"))
    assert any("bottom row" in line for line in build.check(site)), "no problem was reported"


# ---------- search ----------

FIND_ON = "document.querySelector('#find') && document.querySelector('#find').open"
OPTIONS = "[...document.querySelectorAll('#find [role=option]')].map(o => o.querySelector('.find__name').textContent)"


def search_has_a_button_on_every_page(t):
    """Every page has a Search button in its top bar."""
    for path in ("/", "/about/", "/work/", "/contact/", f"/work/{LIVE['slug']}/"):
        t.open(path)
        assert t.js(f"[...document.querySelectorAll('.bar [data-find]')].some({SEEN})"), f"none to be seen on {path}"


def search_has_a_button_on_a_phone(t):
    """On a phone, where the chips are away, the Search button stands in the menu bar."""
    t.open("/", phone=True)
    assert t.js(f"[...document.querySelectorAll('.bar [data-find]')].some({SEEN})"), "none to be seen"


def search_opens_with_the_keyboard(t):
    """The / key and Command-K both open the search, with the caret in its box."""
    for press in (lambda: t.key("/"), lambda: t.key("k", meta=True)):
        t.open("/about/")
        press()
        t.until(FIND_ON, "the search to open", 3)
        assert t.js("document.activeElement === document.querySelector('#find input')"), "the caret is not in the box"


def search_finds_a_project_by_its_tool(t):
    """Typing a tool finds the projects built with it, and the tool itself."""
    t.open("/")
    t.key("/")
    t.until(FIND_ON, "the search to open", 3)
    t.type("flutter")
    t.until(f"{OPTIONS}.includes('Flutter')", "the results for flutter", 5)
    assert "Month Plan" in t.js(OPTIONS), f"Month Plan is not among {t.js(OPTIONS)}"


def search_enter_opens_the_project_in_place(t):
    """Enter on a project opens its page without loading the site again."""
    t.open("/about/")
    t.js("window.__same = 1")
    t.key("/")
    t.until(FIND_ON, "the search to open", 3)
    t.type("kalyx")
    t.until(f"{OPTIONS}[0] === 'Kalyx'", "Kalyx as the first result", 5)
    t.key("Enter")
    t.until("location.pathname === '/work/kalyx/'", "the Kalyx page", 5)
    same(t.js("window.__same"), 1, "the page was loaded afresh, the mark left before")
    assert not t.js(FIND_ON), "the search is still open"


def search_a_tool_lists_what_was_built_with_it(t):
    """Enter on a tool lists only the projects built with it."""
    t.open("/")
    t.key("/")
    t.until(FIND_ON, "the search to open", 3)
    t.type("laravel")
    t.until(f"{OPTIONS}.includes('Laravel')", "the results for laravel", 5)
    for _ in range(t.js(OPTIONS).index("Laravel")):
        t.key("ArrowDown")
    t.key("Enter")
    t.until("!!document.querySelector('#find .find__tool:not([hidden])')", "the Built with Laravel mark", 3)
    same(t.js(OPTIONS), ["Kalyx"], "the list")


def search_says_so_when_nothing_matches(t):
    """A word that matches nothing gets a line that says so and names the word."""
    t.open("/")
    t.key("/")
    t.until(FIND_ON, "the search to open", 3)
    t.type("zzzz")
    t.until("(line => !!line && line.textContent.includes('zzzz'))(document.querySelector('#find .find__none'))", "a line that names the word", 5)
    same(t.js(OPTIONS), [], "the results")


def search_escape_closes_it(t):
    """Escape closes the search and gives the keyboard back to the button that opened it."""
    t.open("/")
    t.click(".bar .chip[data-find]")
    t.until(FIND_ON, "the search to open", 3)
    t.key("Escape")
    t.until(f"!({FIND_ON})", "the search to close", 3)
    assert t.js("document.activeElement.matches('[data-find]')"), "the keyboard did not return to the button"


def search_is_away_without_scripts(t):
    """With scripts off, the buttons that need them are not shown, and the Live tab is a plain link."""
    t.open("/", scripts=False)
    assert not t.js(f"[...document.querySelectorAll('[data-find], [data-tour]')].some({SEEN})"), "a button that cannot work is shown on the home page"
    t.open(f"/work/{LIVE['slug']}/", scripts=False)
    assert not t.js(f"[...document.querySelectorAll('button[data-live]')].some({SEEN})"), "the Try it here button is shown"
    assert t.js(f"({SEEN})(document.querySelector('a.win__tab--live'))"), "the Live tab is not shown"


# ---------- the one-minute tour ----------

TOUR_ON = "!!document.querySelector('.tour.is-on')"
HITS = "((a, b) => !!a && !!b && a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top)"


def start_tour(t, **how):
    t.open("/", **how)
    t.until(f"({SEEN})(document.querySelector('[data-tour]'))", "the tour button, after the opening", 15)
    t.click("[data-tour]")
    t.until(TOUR_ON, "the tour to start", 3)


def walk(t, **how):
    """Start the tour and go through every stop, looking at what is on the screen at each."""
    assert SITE.get("tour"), "site.json has no tour"
    start_tour(t, **how)
    slugs, folders = {p["slug"]: p for p in SITE["projects"]}, {s["id"] for s in SITE["series"]}
    box = "(sel => (el => el && el.getBoundingClientRect())(document.querySelector(sel)))"
    for stop in SITE["tour"]:
        t.until(f"document.querySelector('.tour p').textContent === {json.dumps(stop['say'])}", f"the words of the stop at {stop['at']}", 6)
        t.until("!!document.querySelector('.is-toured')", "the pointer to arrive", 4)
        if stop["at"] in slugs:
            t.until(f"(c => !!c && c.classList.contains('is-on') && c.querySelector('.peek__top span').textContent === {json.dumps(slugs[stop['at']]['title'])})(document.querySelector('.peek'))", f"the preview card of {stop['at']}", 4)
        if stop["at"] in folders:
            t.until(f"!!document.querySelector('.fwin.is-on[data-folder={stop['at']}]')", f"the window of the folder {stop['at']}", 4)
        time.sleep(.5)
        for what, sel in (("the thing itself", ".is-toured"), ("its preview card", ".peek.is-on"), ("the folder window", ".fwin.is-on")):
            assert not t.js(f"{HITS}({box}('.tour'), {box}({json.dumps(sel)}))"), f"at {stop['at']}, the caption covers {what}"
        t.click("[data-tour-do=next]")
    t.until(f"!({TOUR_ON})", "the tour to end after its last stop", 4)
    assert not t.js("!!document.querySelector('.fwin.is-on, .is-touring, .is-toured')"), "the tour left something behind"
    same(t.errors, [], "errors on the page")


def tour_walks_every_stop(t):
    """The tour says each line of site.json in turn, shows the thing it is about, and never covers it."""
    walk(t)


def tour_fits_a_short_window(t):
    """On a short laptop window the caption still covers nothing the tour shows, in each of the home layouts."""
    for n in range(len(build.LAYOUTS["d"])):
        try:
            walk(t, size=(1180, 700), layout=n)
        except AssertionError as why:
            raise AssertionError(f"home layout {n}: {why}")


def tour_escape_ends_it(t):
    """Escape ends the tour at once and closes what it had opened."""
    assert SITE.get("tour"), "site.json has no tour"
    start_tour(t)
    folder = next(n for n, stop in enumerate(SITE["tour"]) if stop["at"] in {s["id"] for s in SITE["series"]})
    for _ in range(folder):
        t.click("[data-tour-do=next]")
    t.until("!!document.querySelector('.fwin.is-on')", "a folder window", 6)
    t.key("Escape")
    t.until(f"!({TOUR_ON}) && !document.querySelector('.fwin.is-on, .is-touring')", "the tour and its window to go", 3)


def tour_ends_when_the_visitor_leaves_home(t):
    """Going to another page ends the tour."""
    start_tour(t)
    t.click(".menu__link[href='/about/']")
    t.until("location.pathname === '/about/' && !document.querySelector('.tour.is-on, .tour__hand.is-on')", "the About page, with no tour on it", 6)


def tour_is_not_offered_on_a_phone(t):
    """On a phone the icons fill the sky and leave no room for the caption, so there is no tour button."""
    t.open("/", phone=True)
    t.until("!document.querySelector('.files .item.is-tucked')", "the opening to end", 15)
    assert not t.js(f"({SEEN})(document.querySelector('[data-tour]'))"), "the button is shown"


# ---------- a project's Live tab ----------

def live_tab_is_a_plain_link(t):
    """A project that runs on this site has a Live tab, written as a link to it."""
    url = build.live_links(LIVE)[0]["url"]
    page = t.html(f"/work/{LIVE['slug']}/")
    assert re.search(rf'<a class="win__tab win__tab--live" href="{re.escape(url)}"', page), "no such link in the page"


def live_tab_only_for_projects_on_this_site(t):
    """A project that runs elsewhere, or has no link, has no Live tab: another site may refuse to be framed."""
    assert AWAY, "every project runs on this site: nothing to check"
    for p in AWAY:
        assert "win__tab--live" not in t.html(f"/work/{p['slug']}/"), f"{p['slug']} has one"


def live_shows_the_project_in_its_window(t):
    """Pressing Live loads the project in the window, which takes the whole frame and shows the project's address."""
    url = build.live_links(LIVE)[0]["url"]
    t.open(f"/work/{LIVE['slug']}/")
    t.click("a.win__tab--live")
    t.until("!!document.querySelector('.win.is-live iframe')", "the project in the window", 3)
    same(t.js("document.querySelector('.win iframe').src"), url, "what the window loads")
    same(t.js("document.querySelector('.win__url span').textContent"), url.removeprefix("https://").rstrip("/"), "the address bar")
    assert t.js("document.querySelector('.page').classList.contains('is-wide')"), "the window did not take the whole frame"
    assert t.js("(f => f.width > 1200 && f.height > 600)(document.querySelector('.win iframe').getBoundingClientRect())"), "the project is shown small"


def live_leaves_nothing_running(t):
    """Another tab ends it: the project is unloaded, and the address and the window's size come back."""
    t.open(f"/work/{LIVE['slug']}/")
    base = t.js("document.querySelector('.win__url').dataset.base")
    t.click("a.win__tab--live")
    t.until("!!document.querySelector('.win.is-live iframe')", "the project in the window", 3)
    t.click(".win__tab[data-go]")
    t.until("!document.querySelector('.win.is-live')", "the window to leave Live", 3)
    assert not t.js("!!document.querySelector('iframe')"), "the project is still loaded"
    same(t.js("document.querySelector('.win__url span').textContent"), base, "the address bar")
    assert not t.js("document.querySelector('.page').classList.contains('is-wide')"), "the window kept the whole frame"


def live_has_a_phone_size(t):
    """The phone button shows the project at a phone's width."""
    t.open(f"/work/{LIVE['slug']}/")
    t.click("a.win__tab--live")
    t.until("!!document.querySelector('.win.is-live iframe')", "the project in the window", 3)
    t.click(".win [data-size=phone]")
    t.until("Math.round(document.querySelector('.win iframe').getBoundingClientRect().width) === 390", "a 390 px wide project", 3)


def live_opens_from_the_button_too(t):
    """The Try it here button beside the project's name does the same as the tab."""
    t.open(f"/work/{LIVE['slug']}/")
    t.click(".case-head button[data-live]")
    t.until("!!document.querySelector('.win.is-live iframe')", "the project in the window", 3)


def live_on_a_phone(t):
    """On a phone the project fills the window, and the size buttons are away."""
    t.open(f"/work/{LIVE['slug']}/", phone=True)
    t.click("a.win__tab--live")
    t.until("!!document.querySelector('.win.is-live iframe')", "the project in the window", 3)
    assert t.js("(w => w > 300 && w <= 390)(document.querySelector('.win iframe').getBoundingClientRect().width)"), "the project is not as wide as the window"
    assert not t.js(f"[...document.querySelectorAll('.win [data-size]')].some({SEEN})"), "the size buttons are shown"
    same(t.errors, [], "errors on the page")


def main():
    want = sys.argv[1:] or ["rules", "search", "tour", "live"]
    checks = [(name, fn) for name, fn in globals().items() if callable(fn) and name.split("_")[0] in want and "_" in name and fn.__doc__ and name.split("_")[0] in ("rules", "search", "tour", "live")]
    http.server.ThreadingHTTPServer.request_queue_size = 64
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    tab, failed = Tab(f"http://127.0.0.1:{server.server_address[1]}"), 0
    try:
        for name, fn in checks:
            try:
                fn(tab)
                print(f"[PASS] {fn.__doc__}")
            except (AssertionError, KeyError, IndexError, StopIteration) as why:
                failed += 1
                print(f"[FAIL] {fn.__doc__}\n       {name}: {why}")
    finally:
        tab.close()
        server.shutdown()
    print(f"\n{len(checks) - failed} of {len(checks)} checks pass")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
