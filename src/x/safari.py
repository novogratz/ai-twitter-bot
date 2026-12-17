"""Safari and AppleScript primitives shared by the X reading and write
modules: the Safari lock, AppleScript runs, page opening, paste, tab and
keyboard moves.

Other modules call the walled primitives (`_run_applescript`, `_run_js`,
`_paste_text`, `open_url`) through the module (`safari.open_url(...)`),
never through a `from` import, so the test walls patched here reach them."""
import contextlib
import json
import os
import re
import subprocess
import tempfile
import threading
import time
from ..core.config import RETRY_DELAY_SECONDS
from ..core.logger import log
from ..core.work_priority import PriorityLock, Usage
from ..guards.active_hours import require_active

# Global lock: only one bot can use Safari at a time.
# Without this, the reply bot and engage bot type over each other. Reentrancy is
# intentional: blank-page recovery can be triggered from inside a scrape that
# already owns the lock, and it must restart Safari before releasing control.
class _AwakeSafariLock:
    def __init__(self):
        # Every ten minutes, each job's share of Safari's time (2026-12-05: Replies starved).
        self._lock = PriorityLock(check=lambda: require_active(), usage=Usage("SAFARI", report=log.info))

    def __enter__(self):
        require_active()
        self._lock.acquire()
        try:
            require_active()  # queued work may acquire the browser after bedtime
        except BaseException:
            self._lock.release()
            raise
        return self

    def __exit__(self, *exc):
        self._lock.release()


_safari_lock = _AwakeSafariLock()

# Bounds on the osascript runs made under the Safari lock: past them the
# child is killed and the run fails, so a wedged Safari cannot hold the lock.
OPEN_TIMEOUT_S = 20
CLOSE_TIMEOUT_S = 10
SCROLL_TIMEOUT_S = 15
ACTIVATE_TIMEOUT_S = 10
KEYSTROKE_TIMEOUT_S = 10


def _run_applescript(script: str, retries: int = 1,
                     timeout_s: float | None = None) -> bool:
    """Run an AppleScript command with optional retries. Returns True on success.
    With `timeout_s`, a run that outlasts it counts as a failed attempt."""
    for attempt in range(retries):
        require_active()
        try:
            require_active()
            subprocess.run(["osascript", "-e", script], check=True,
                           capture_output=True, text=True, timeout=timeout_s)
            return True
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            if attempt < retries - 1:
                log.warning(f"AppleScript failed (attempt {attempt + 1}/{retries}), retrying...")
                time.sleep(RETRY_DELAY_SECONDS)
    return False


def _run_js(js: str, timeout_s: int = 15, *, log_prefix: str = "",
            activate: bool = False, raise_timeout: bool = False,
            target_url: str | None = None, target_prefix: str | None = None) -> str:
    """Run `js` in Safari's front tab and return its result, "" when the
    osascript call fails. The script goes through a temp file, so `js` needs
    no AppleScript escaping. `log_prefix` tags the failure line with the
    caller's prefix, `activate` brings Safari to the front first, and
    `raise_timeout` lets `subprocess.TimeoutExpired` reach a caller that
    retries. `target_url` confines execution to an already-open source page,
    even when the operator selects another tab; a missing page fails closed.
    `target_prefix` (an HTTPS origin) runs it in the first tab of any window
    whose address starts with it, never the front tab unless it is that one,
    and answers "__no_tab__" when none is open (2026-12-06: ChatGPT draws the
    studio's stills in its own tab while the bot keeps the front one)."""
    require_active()
    target = "do JavaScript jsCode in current tab of front window"
    if target_prefix is not None:
        if not re.fullmatch(r"https://[a-z0-9.-]+/?", target_prefix):
            raise ValueError("target_prefix must be a plain HTTPS origin")
        origin = _escape_for_applescript(target_prefix)
        target = f'''repeat with sourceWindow in windows
            repeat with sourceTab in tabs of sourceWindow
                if URL of sourceTab starts with "{origin}" then return do JavaScript jsCode in sourceTab
            end repeat
        end repeat
        return "__no_tab__"'''
    if target_url is not None:
        from urllib.parse import urlsplit
        parsed = urlsplit(target_url)
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
                or parsed.query or parsed.fragment or any(ord(c) < 33 for c in target_url)):
            raise ValueError("target tab requires a plain HTTPS page URL")
        expected = _escape_for_applescript(target_url.rstrip("/"))
        # Downloads must keep reading their source tab while the operator uses
        # another tab. Missing targets fail; never fall back to the front tab.
        target = f'''if (count of windows) > 0 then
            set activeSource to current tab of front window
            set activeURL to URL of activeSource
            if activeURL is "{expected}" or activeURL is "{expected}/" or activeURL starts with "{expected}?" or activeURL starts with "{expected}/?" then
                return do JavaScript jsCode in activeSource
            end if
        end if
        repeat with sourceWindow in windows
            repeat with sourceTab in tabs of sourceWindow
                set sourceURL to URL of sourceTab
                if sourceURL is "{expected}" or sourceURL is "{expected}/" or sourceURL starts with "{expected}?" or sourceURL starts with "{expected}/?" then
                    return do JavaScript jsCode in sourceTab
                end if
            end repeat
        end repeat
        error "Requested source tab is not open"'''
    prefix = f"{log_prefix} " if log_prefix else ""
    activate_line = 'tell application "Safari" to activate' if activate else ""
    path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".js",
                                         delete=False) as tmp:
            path = tmp.name
            tmp.write(js)
        res = subprocess.run(["osascript", "-e", f'''
        {activate_line}
        set jsCode to (read POSIX file "{path}" as «class utf8»)
        tell application "Safari"
            {target}
        end tell
        '''], capture_output=True, text=True, timeout=timeout_s)
        if res.returncode != 0:
            log.info(f"{prefix}Page JavaScript failed (osascript exit {res.returncode}): "
                     f"{(res.stderr or '').strip()[:300]}")
            return ""
        return (res.stdout or "").strip()
    except subprocess.TimeoutExpired as e:
        if raise_timeout:
            raise
        log.info(f"{prefix}Page JavaScript failed: {e!r}")
        return ""
    except (OSError, subprocess.SubprocessError) as e:
        log.info(f"{prefix}Page JavaScript failed: {e!r}")
        return ""
    finally:
        if path:
            try:
                os.unlink(path)
            except OSError:
                pass


def _escape_for_applescript(text: str) -> str:
    """Escape special characters for AppleScript string literals."""
    return text.replace("\\", "\\\\").replace('"', '\\"')


def open_url(url: str) -> bool:
    """Open `url` in Safari and bring Safari to the front. Returns True when
    the AppleScript ran, False when it failed or outlasted OPEN_TIMEOUT_S:
    then no page is ours, and nothing may be typed or clicked.

    Every page the bot reads or writes opens here, never through
    `webbrowser.open`: that one follows the default browser, so on a Mac
    where Firefox is the default the page opened in Firefox while `_run_js`
    and the keystrokes went to Safari's front tab.
    An x.com page waits when X's app-load budget is spent (2026-12-09, `page_loads`)."""
    from . import page_loads
    if not page_loads.take(url, "front tab"):
        return False
    return _run_applescript(f'''
    tell application "Safari"
        activate
        open location "{_escape_for_applescript(url)}"
    end tell
    ''', timeout_s=OPEN_TIMEOUT_S)


def close_extra_tabs(prefix: str) -> bool:
    """Keep the first tab whose address starts with `prefix` and close every other one (2026-12-16: four copies of
    the coach's page, each at 70% of a core, starved every X page)."""
    if not re.fullmatch(r"https://[A-Za-z0-9._~/?=&%-]+", prefix or ""):
        return False
    return _run_applescript(f'''
    tell application "Safari"
        set seen to false
        repeat with w in windows
            set keep to 0
            set n to count of tabs of w
            repeat with i from 1 to n
                try
                    if seen is false and (URL of tab i of w) starts with "{prefix}" then
                        set seen to true
                        set keep to i
                    end if
                end try
            end repeat
            repeat with i from n to 1 by -1
                try
                    if i is not keep and (URL of tab i of w) starts with "{prefix}" then close tab i of w
                end try
            end repeat
        end repeat
    end tell
    ''', timeout_s=20)


def open_background_tab(url: str) -> bool:
    """Add a tab at the end of the front window without making it the current one: the bot's front tab
    stays where it is (verified live, 2026-12-06). An x.com page waits when X's app-load budget is spent."""
    from . import page_loads
    if not page_loads.take(url, "hidden tab"):
        return False
    return _run_applescript(f'''
    tell application "Safari"
        if (count of windows) > 0 then
            tell front window to make new tab at end of tabs with properties {{URL:"{_escape_for_applescript(url)}"}}
        end if
    end tell
    ''', timeout_s=OPEN_TIMEOUT_S)


# 2026-12-07: X renders a status page and a Latest search in a hidden tab (both read live in two seconds while the
# bot kept the front tab, `document.visibilityState` "hidden"), so such a read needs no turn of the front tab.
_X_PAGE = re.compile(r"https://x\.com/[A-Za-z0-9._~/?=&%-]+")
_BACKGROUND = threading.BoundedSemaphore(2)   # hidden X pages open at once; each one costs memory
_in_flight: set = set()
_in_flight_lock = threading.Lock()

# 2026-12-09, 18:30: X answers this account 100 app loads a quarter of an hour (`page_loads`), and every hidden read
# opened a tab of its own, one load each. Read live in a hidden tab: X's app, once loaded, goes to another post or
# profile inside the same tab (history.pushState and a popstate event) in about 0.9 s, asking only that page's own
# data (TweetDetail) and never the app load (account/settings.json); the full text read as before. One hidden tab, the
# reader, is kept and moved that way from post to post; a search still opens a tab of its own (its results must be
# fresh, the watched author's every 90 seconds).
_READER = {"url": "", "uses": 0, "born": 0.0}
_reader_lock = threading.Lock()
READER_USES = 150             # moves before the reader is closed and a new one opened (memory)
READER_SECONDS = 1800
# 2026-12-09, 19:17: a read that found the reader busy opened a tab of its own, one app load each, and with X's budget
# at 84 of 85 four sources in one second came back "full source unavailable". A read takes 1 to 3 s in the reader:
# the next one waits for it.
READER_WAIT_SECONDS = 15
_RESERVED = {"home", "search", "explore", "notifications", "messages", "i", "settings", "compose", "intent", "login",
             "logout", "signup", "tos", "privacy", "hashtag", "share", "account"}
_READER_PAGE = re.compile(r"https://x\.com/([A-Za-z0-9_]{1,15})(?:/status/\d+)?")
_READER_GO = r"""(() => { document.querySelectorAll('article, [data-testid="UserName"]').forEach(e => e.setAttribute('data-bot-old', '1'));
  history.pushState({}, '', __PATH__); window.dispatchEvent(new PopStateEvent('popstate', {state: {}}));
  return JSON.stringify('moved'); })()"""
_READER_STATE = r"""(() => JSON.stringify([location.href, document.querySelectorAll('[data-bot-old]').length]))()"""


def _for_reader(url: str) -> bool:
    match = _READER_PAGE.fullmatch(url or "")
    return bool(match) and match.group(1).lower() not in _RESERVED


def _step_off(url: str) -> bool:
    """When the front window's current tab is the hidden tab at `url`, make another tab current (an X tab of the
    bot's that is not a hidden read first, else any other tab); True when it did."""
    with _in_flight_lock:
        hidden = sorted(_in_flight | {url})
    keep = "{" + ", ".join(f'"{_escape_for_applescript(u)}"' for u in hidden) + "}"
    return _applescript_output(f'''tell application "Safari"
  if (count of windows) = 0 then return "none"
  tell front window
    if (URL of current tab) is not "{_escape_for_applescript(url)}" then return "none"
    set inflight to {keep}
    repeat with t in tabs
      set v to URL of t
      if v starts with "https://x.com/" and not (inflight contains v) then
        set current tab to t
        return "moved"
      end if
    end repeat
    repeat with t in tabs
      set v to URL of t
      if not (inflight contains v) then
        set current tab to t
        return "moved"
      end if
    end repeat
  end tell
end tell
return "none"''', timeout_s=8) == "moved"


def _reader_go(url: str) -> bool:
    """Move the reader to `url` inside X's app; True once it shows `url` and nothing of the page before."""
    here = _READER["url"]
    if not here or _READER["uses"] >= READER_USES or time.time() - _READER["born"] > READER_SECONDS:
        return False
    if here == url:
        # 2026-12-09, 20:40: a move to the page the reader already shows changes no route, so X redraws nothing and the
        # previous page's marked articles stay: the reader was closed and opened again (one X app load) for the same
        # post. It already shows that page.
        try:
            href, _ = json.loads(_js_in_first_tab(_READER_STATE, url, 8, skip_current=True))
        except (TypeError, ValueError):
            return False
        if href != url:
            return False
        _READER["uses"] += 1
        return True
    go = _READER_GO.replace("__PATH__", json.dumps(url[len("https://x.com"):]))
    moved = _js_in_first_tab(go, here, 10, skip_current=True)
    if moved == "__no_tab__" and _step_off(here):
        # 2026-12-10, 01:35: Safari showed the reader as the current tab, the only X tab left (a front page closed
        # around it); it is still the reader, only no longer current.
        moved = _js_in_first_tab(go, here, 10, skip_current=True)
    if moved != '"moved"':
        # 2026-12-09, 22:32 to 22:37: the reader was gone four times, each right after a Reply or a comment answer
        # was sent; Safari's tabs at that moment tell what took it.
        tabs = _applescript_output('''tell application "Safari"
  if (count of windows) = 0 then return "no window"
  set out to "current " & (index of current tab of front window) & ":"
  repeat with t in (tabs of front window)
    set out to out & " " & (index of t) & "=" & (URL of t)
  end repeat
  return out
end tell''', timeout_s=8)
        log.info("[SAFARI] Reader at %s did not move (%s); tabs: %s", here[:80], str(moved)[:40], tabs[:600])
        return False
    _READER["url"] = url
    seen = None
    for _ in range(16):
        time.sleep(0.5)
        try:
            href, old = json.loads(_js_in_first_tab(_READER_STATE, url, 8, skip_current=True))
        except (TypeError, ValueError):
            continue
        seen = (href, old)
        if href == url and not old:
            _READER["uses"] += 1
            return True
    log.info("[SAFARI] Reader move from %s to %s did not finish (seen: %s).", here[:80], url[:80], seen)
    return False


def _reader_open(url: str) -> bool:
    """Open a new reader at `url` (one X app load). At the watched author's share of X's budget (2026-12-09, 20:24:
    the reader had to be opened again at 76 of 85 loads, Reply work was refused from 75, and every source read for
    a minute came back "full source unavailable"): this one load saves one for each read that follows."""
    from ..core import work_priority
    with work_priority.scope(work_priority.WATCH):
        opened = open_background_tab(url)
    if not opened:
        return False
    log.info("[SAFARI] Reader tab opened at %s.", url[:80])
    _READER.update(url=url, uses=0, born=time.time())
    return True


def _drop_reader() -> None:
    if _READER["url"]:
        age = time.time() - _READER["born"]
        log.info("[SAFARI] Reader tab closed after %d moves and %d min%s.", _READER["uses"], age // 60,
                 " (renewed)" if _READER["uses"] >= READER_USES or age > READER_SECONDS else "")
        close_background_tab(_READER["url"])
    _READER.update(url="", uses=0, born=0.0)


@contextlib.contextmanager
def background_tab(url: str):
    """Open the x.com page `url` in a tab of its own at the end of the front window, never the current tab, and
    close it after; yields False when it could not be opened (two at once at most, one per address)."""
    if not _X_PAGE.fullmatch(url or ""):
        yield False
        return
    from ..core import settings
    if _for_reader(url) and settings.get("X_READER_TAB") and _reader_lock.acquire(timeout=READER_WAIT_SECONDS):
        try:
            require_active()
            ready = _reader_go(url)
            if not ready:
                _drop_reader()
                ready = _reader_open(url)
            if ready:
                yield True
                return
        finally:
            _reader_lock.release()
    if not _BACKGROUND.acquire(timeout=20):
        yield False
        return
    with _in_flight_lock:
        busy = url in _in_flight
        _in_flight.add(url)
    opened = False
    try:
        if not busy:
            require_active()
            opened = open_background_tab(url)
        yield opened
    finally:
        if opened and not close_background_tab(url):
            log.warning("[SAFARI] A background tab for %s could not be closed.", url)
        if not busy:
            with _in_flight_lock:
                _in_flight.discard(url)
        _BACKGROUND.release()


def run_js_in_tab(js: str, prefix: str, timeout_s: int = 15) -> str:
    """Run `js` in the first tab whose address starts with `prefix` (an x.com page, query included), never the
    current tab of the front window; "__no_tab__" when there is none, "" when osascript fails."""
    require_active()
    if not _X_PAGE.fullmatch(prefix or ""):
        raise ValueError("a background read takes an x.com page address")
    return _js_in_first_tab(js, prefix, timeout_s, skip_current=True)


_COACH_PAGE = re.compile(r"https://grok\.com/bot/[A-Za-z0-9-]+/?")


def run_js_in_coach_page(js: str, page: str, timeout_s: int = 30) -> str:
    """Run `js` in the first tab showing the coach's grok.com page `page`, the current tab included (2026-12-09: the
    Operator keeps it open and wants its own Like and Reply buttons pressed); "__no_tab__" when no tab shows it."""
    require_active()
    if not _COACH_PAGE.fullmatch(page or ""):
        raise ValueError("the coach page is a grok.com/bot/<id> address")
    return _js_in_first_tab(js, page.rstrip("/"), timeout_s, skip_current=False)


def _js_in_first_tab(js: str, prefix: str, timeout_s: int, *, skip_current: bool) -> str:
    skip = "and not (wid = front_w and (index of t) = front_i)" if skip_current else ""
    path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".js", delete=False) as tmp:
            path = tmp.name
            tmp.write(js)
        done = subprocess.run(["osascript", "-e", f'''set jsCode to (read POSIX file "{path}" as «class utf8»)
tell application "Safari"
  if (count of windows) = 0 then return "__no_tab__"
  set front_w to id of front window
  set front_i to index of current tab of front window
  repeat with w in windows
    set wid to id of w
    repeat with t in (tabs of w)
      if (URL of t starts with "{_escape_for_applescript(prefix)}") {skip} then
        return do JavaScript jsCode in t
      end if
    end repeat
  end repeat
  return "__no_tab__"
end tell'''], capture_output=True, text=True, timeout=timeout_s)
        return (done.stdout or "").strip() if done.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""
    finally:
        if path:
            try:
                os.unlink(path)
            except OSError:
                pass


def close_background_tab(prefix: str) -> bool:
    """Close the first tab whose address starts with `prefix` (an HTTPS origin and path), never the current tab
    of the front window: the page the bot reads and writes stays."""
    if not re.fullmatch(r"https://[a-z0-9.-]+(/[A-Za-z0-9._~/?=&%-]*)?", prefix or ""):
        return False
    # 2026-12-09: a hidden X read's tab that Safari made current (after the tab to its right was closed) is still the
    # read's own tab: another X tab of the bot becomes current, and the hidden one is closed.
    hidden_x = "true" if _X_PAGE.fullmatch(prefix) else "false"
    return _applescript_output(f'''tell application "Safari"
  if (count of windows) = 0 then return "none"
  set front_w to id of front window
  set front_i to index of current tab of front window
  repeat with w in windows
    set wid to id of w
    repeat with t in (tabs of w)
      if (URL of t starts with "{prefix}") and not (wid = front_w and (index of t) = front_i) then
        close t
        return "closed"
      end if
    end repeat
  end repeat
  if {hidden_x} then
    tell front window
      set c to current tab
      if (URL of c starts with "{prefix}") then
        repeat with t in tabs
          set v to URL of t
          if v starts with "https://x.com/" and not (v starts with "{prefix}") then
            set current tab to t
            close c
            return "closed"
          end if
        end repeat
      end if
    end tell
  end if
end tell
return "none"''') == "closed"


def _applescript_output(script: str, timeout_s: float = 15) -> str:
    """Run an AppleScript and return what it answers, "" on failure."""
    try:
        done = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


_MEMORY_DIALOG = """tell application "System Events"
  tell process "loginwindow"
    repeat with w in windows
      try
        if ((value of every static text of w) as text) contains "run out of application memory" then
          click (first button of w whose description is "close button")
          return "closed"
        end if
      end try
    end repeat
  end tell
end tell
return "none"
"""


def close_memory_dialog() -> bool:
    """Close macOS's "Your system has run out of application memory" window when it is open; True when it was.

    2026-12-06, 07:48-09:05: after a short memory squeeze macOS opened that window (loginwindow's Force Quit
    list) and it kept the keyboard for over an hour: every Cmd+V and Cmd+Return of the bot went to it while
    Safari stayed the frontmost app, and nineteen Replies went out empty and unconfirmed. Only its close
    button is clicked: it quits, relaunches and resumes nothing."""
    return _applescript_output(_MEMORY_DIALOG) == "closed"


def _paste_text(text: str) -> bool:
    """Copy text to clipboard and paste it. Handles accented characters correctly.
    Returns True when the AppleScript ran."""
    escaped = _escape_for_applescript(text)
    script = f'''
    set the clipboard to "{escaped}"
    delay 0.3
    tell application "System Events"
        keystroke "v" using command down
    end tell
    '''
    return _run_applescript(script, timeout_s=KEYSTROKE_TIMEOUT_S)


def _navigate_to_first_tweet():
    """Use Tab+Enter to navigate to the first tweet on a profile/page."""
    script = '''
    tell application "System Events"
        keystroke tab
        delay 0.2
        keystroke tab
        delay 0.2
        keystroke tab
        delay 0.2
        keystroke return
    end tell
    '''
    _run_applescript(script, timeout_s=KEYSTROKE_TIMEOUT_S)


X_TABS = ("https://x.com/", "https://twitter.com/", "https://mobile.x.com/", "https://mobile.twitter.com/")


def origin(url: str) -> str:
    """"https://host/" of `url`, for `close_front_tab(only=...)`; "" when it has none."""
    match = re.match(r"(https://[^/?#]+)", url or "")
    return match.group(1) + "/" if match else ""


# 2026-12-15: Benoit, "close some of the safari tabs from time to time." A pass closes a few
# leftover X tabs. The tab in front, the hidden reader, a read still in flight, one home tab,
# and every tab that is not X (the coach, ChatGPT, Telegram, the Operator's own) stay.
SPARE_X_TABS_PER_PASS = 8


def _same_kept_page(url: str, keep: str) -> bool:
    """True when `url` is `keep`, ignoring a query or fragment Safari added. A shorter status id does not match a longer one."""
    base = keep.split("?", 1)[0].split("#", 1)[0]
    return url == keep or url == base or url.startswith(base + "?") or url.startswith(base + "#")


def _is_x_tab(url: str) -> bool:
    return any((url or "").startswith(prefix) for prefix in X_TABS)


def _is_home_tab(url: str) -> bool:
    return (url or "").split("?", 1)[0].rstrip("/") in {
        "https://x.com/home", "https://twitter.com/home",
        "https://mobile.x.com/home", "https://mobile.twitter.com/home"}


def spare_x_indexes(tabs, keep_urls=(), limit=SPARE_X_TABS_PER_PASS) -> list[int]:
    """Indexes of leftover X tabs to close, highest first so closing one leaves the others valid.

    `tabs` is `(index, url, current)`. Never the current tab, a kept address, the one home tab,
    or a tab that is not X. At most `limit` of the oldest leftovers."""
    kept = tuple(url for url in keep_urls if url)
    home_kept = False
    spare = []
    for index, url, current in tabs:
        if current or not _is_x_tab(url):
            continue
        if any(_same_kept_page(url, keep) for keep in kept):
            continue
        if _is_home_tab(url) and not home_kept:
            home_kept = True
            continue
        spare.append(index)
    return sorted(spare[:limit], reverse=True)


def _front_tabs() -> list[tuple[int, str, bool]]:
    """`(index, url, current)` for the front window; [] when Safari has no window."""
    raw = _applescript_output('''tell application "Safari"
  if (count of windows) = 0 then return ""
  set cur to index of current tab of front window
  set sep to tab
  set out to ""
  repeat with t in tabs of front window
    set mark to "0"
    if (index of t) = cur then set mark to "1"
    set out to out & (index of t) & sep & (URL of t) & sep & mark & linefeed
  end repeat
  return out
end tell''', timeout_s=CLOSE_TIMEOUT_S)
    tabs = []
    for line in (raw or "").splitlines():
        index, sep, rest = line.partition("\t")
        url, sep, mark = rest.partition("\t")
        if not sep:
            continue
        try:
            tabs.append((int(index), url, mark == "1"))
        except ValueError:
            continue
    return tabs


def close_spare_x_tabs(limit: int = SPARE_X_TABS_PER_PASS) -> int:
    """Close a few leftover X tabs in the front window. Returns how many closed.

    Waits for the Safari lock, so it never closes the tab a Reply or a read is using.
    Quiet when there is nothing spare."""
    with _safari_lock:
        with _in_flight_lock:
            keep = set(_in_flight)
            if _READER["url"]:
                keep.add(_READER["url"])
        indexes = spare_x_indexes(_front_tabs(), keep, limit)
        if not indexes:
            return 0
        closes = "\n".join(f"            close tab {index}" for index in indexes)
        if not _run_applescript(f'''tell application "Safari"
    if (count of windows) > 0 then
        tell front window
{closes}
        end tell
    end if
end tell''', timeout_s=CLOSE_TIMEOUT_S):
            return 0
    log.info("[SAFARI] Closed %d spare X tab(s). The coach, ChatGPT, Telegram and the front tab stay.", len(indexes))
    return len(indexes)


def close_front_tab(only=X_TABS):
    """Close the frontmost Safari tab to save memory, only when it shows a page under one of `only` (X by default).

    2026-12-09, 17:16 to 17:36: when X's page budget refused a page (14:13), nothing opened, and the caller's cleanup
    still closed the current tab, whatever it showed: redothat's tab in the middle of a remake (three remakes got no
    answer from it), the coach's grok.com tab, the Operator's own tabs (Safari was left with one tab).

    2026-12-09: a hidden read's tab sits at the end of the window, and the coach's buttons open their X page after it.
    Closing that page made Safari select its left neighbour, the hidden tab, which then could not be closed as the
    current tab and stayed open, refreshing X in the background (51 such tabs on December 8 and 9, the Operator's
    "x background refresh" bug). When the tab Safari selects is a hidden read still in flight, the bot's own X tab
    nearest the start of the window becomes the current one instead. 2026-12-09, 22:07 to 22:14: with no other X tab
    open, the reader (a hidden read kept between reads) stayed the current tab and was lost three times in seven
    minutes ("did not move (__no_tab__)"): any other tab becomes current then. 2026-12-09, 23:10 and 23:15: the reader
    was still closed, Safari then holding no X tab at all: a page that closes itself (the coach's X pages) left the
    reader current, and this closed the current X tab. A hidden read is never closed here; it only stops being current."""
    with _in_flight_lock:
        hidden = sorted(_in_flight | ({_READER["url"]} - {""}))
    keep = "{" + ", ".join(f'"{_escape_for_applescript(url)}"' for url in hidden) + "}"
    prefixes = tuple(p for p in ((only,) if isinstance(only, str) else tuple(only or ())) if p)
    if not prefixes:
        return
    allowed_list = "{" + ", ".join(f'"{_escape_for_applescript(p)}"' for p in prefixes) + "}"
    script = f'''
    tell application "Safari"
        if (count of windows) > 0 then
            tell front window
                set allowed to false
                set inflight to {keep}
                set here to URL of current tab
                repeat with p in {allowed_list}
                    if here starts with (p as text) then set allowed to true
                end repeat
                if inflight contains here then set allowed to false
                if allowed and (count of tabs) > 1 then
                    close current tab
                end if
                if (count of tabs) > 0 then
                    set u to URL of current tab
                    if inflight contains u then
                        set moved to false
                        repeat with t in tabs
                            set v to URL of t
                            if v starts with "https://x.com/" and not (inflight contains v) then
                                set current tab to t
                                set moved to true
                                exit repeat
                            end if
                        end repeat
                        if not moved then
                            repeat with t in tabs
                                set v to URL of t
                                if not (inflight contains v) then
                                    set current tab to t
                                    exit repeat
                                end if
                            end repeat
                        end if
                    end if
                end if
            end tell
        end if
    end tell
    '''
    if _run_applescript(script, timeout_s=CLOSE_TIMEOUT_S):
        log.debug("Tab closed.")


def _scroll_page():
    """Scroll down the page to load more content."""
    _run_applescript('''
    tell application "System Events"
        repeat 5 times
            key code 125
            delay 0.4
        end repeat
    end tell
    ''', timeout_s=SCROLL_TIMEOUT_S)
    time.sleep(2)


def _scroll_timeline() -> bool:
    """Advance a feed/search by an overlapping viewport, independent of keyboard focus."""
    result = _run_js(r"""
    (() => {
        if (!['x.com', 'www.x.com', 'twitter.com', 'www.twitter.com'].includes(location.hostname)
            || !['/home', '/search'].includes(location.pathname.replace(/\/$/, ''))
            || document.querySelector('[role="dialog"]')) return 'UNAVAILABLE';
        const page = document.scrollingElement || document.documentElement;
        const height = window.innerHeight || (page && page.clientHeight);
        if (!page || !Number.isFinite(height) || height <= 0) return 'UNAVAILABLE';
        const before = page.scrollTop;
        page.scrollTop = before + Math.max(1, Math.floor(height * 0.85));
        return page.scrollTop > before ? 'SCROLLED' : 'STALLED';
    })()
    """, SCROLL_TIMEOUT_S, log_prefix="[SCRAPE]")
    if result not in {"SCROLLED", "STALLED"}:
        return False
    time.sleep(2)  # allow the next virtualized viewport to render
    return True
