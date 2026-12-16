"""src/x/safari: bedtime checks at the browser lock and before AppleScript,
the page JavaScript runner."""
from datetime import datetime
from types import SimpleNamespace

import pytest

from src.guards import active_hours as hours
from tests.helpers import TORONTO, clock


def test_browser_wait_rechecks_bedtime(monkeypatch):
    from src.x.safari import _AwakeSafariLock
    clock(monkeypatch, datetime(2026, 9, 20, 23, 29, tzinfo=TORONTO))
    browser = _AwakeSafariLock()
    released = []

    class SlowLock:
        def acquire(self):
            clock(monkeypatch, datetime(2026, 9, 20, 23, 30, tzinfo=TORONTO))

        def release(self):
            released.append(True)

    browser._lock = SlowLock()
    with pytest.raises(hours.OutsideActiveHours):
        with browser:
            pytest.fail("Browser action ran after bedtime")
    assert released == [True]


def test_submit_checks_bedtime_before_applescript(monkeypatch):
    from src.x import safari
    # Use the real helper (the suite normally prevents Safari calls).
    import importlib
    from unittest.mock import patch
    with patch("subprocess.run") as run:
        safari = importlib.reload(safari)
        clock(monkeypatch, datetime(2026, 9, 21, 0, 0, tzinfo=TORONTO))
        with pytest.raises(hours.OutsideActiveHours):
            safari._run_applescript("submission")
        run.assert_not_called()


def _fake_osascript(monkeypatch, run):
    import subprocess
    from src.x import safari
    monkeypatch.setattr(safari, "require_active", lambda: None)
    monkeypatch.setattr(safari, "subprocess", SimpleNamespace(
        run=run, SubprocessError=subprocess.SubprocessError,
        TimeoutExpired=subprocess.TimeoutExpired))


@pytest.mark.parametrize("host, path, dialog, height, expected", [
    ("x.com", "/home", False, 1000, 850),
    ("twitter.com", "/search", False, 600, 510),
    ("x.com", "/home/", False, 800, 680),
    ("elsewhere.test", "/home", False, 1000, 0),
    ("x.com", "/compose/post", False, 1000, 0),
    ("x.com", "/home", True, 1000, 0),
    ("x.com", "/home", False, 0, 0),
])
def test_timeline_scroll_advances_overlapping_viewport_only_on_timeline(monkeypatch, host, path, dialog,
                                                                       height, expected):
    import json
    import shutil
    import subprocess
    from src.x import safari
    if not shutil.which("node"):
        pytest.skip("node is needed to run the page script")
    scripts = []
    monkeypatch.setattr(safari, "_run_js", lambda script, *a, **k: scripts.append(script) or "SCROLLED")
    monkeypatch.setattr(safari.time, "sleep", lambda *_: None)
    assert safari._scroll_timeline()
    harness = f"""
    const location = {{hostname: {json.dumps(host)}, pathname: {json.dumps(path)}}};
    const page = {{scrollTop: 500, clientHeight: {height}}};
    const window = {{innerHeight: {height}}};
    const document = {{scrollingElement: page, querySelector: () => {str(dialog).lower()}}};
    const result = {scripts[0]};
    console.log(JSON.stringify([result, page.scrollTop - 500]));
    """
    output = subprocess.run(["node", "-e", harness], capture_output=True, text=True, check=True)
    assert json.loads(output.stdout) == ["SCROLLED" if expected else "UNAVAILABLE", expected]


@pytest.mark.parametrize("answer, expected", [("SCROLLED", True), ("STALLED", True), ("", False),
                                              ("UNAVAILABLE", False)])
def test_timeline_scroll_failure_does_not_send_keys_elsewhere(monkeypatch, answer, expected):
    from src.x import safari
    monkeypatch.setattr(safari, "_run_js", lambda *a, **k: answer)
    monkeypatch.setattr(safari, "_scroll_page", lambda: pytest.fail("unsafe keyboard fallback"))
    monkeypatch.setattr(safari.time, "sleep", lambda *_: None)
    assert safari._scroll_timeline() is expected


@pytest.mark.parametrize("outcome, expected", [
    (SimpleNamespace(returncode=0, stdout="CLICKED\n", stderr=""), "CLICKED"),
    (SimpleNamespace(returncode=1, stdout="", stderr="execution error"), ""),
    ("timeout", ""),
])
def test_run_js_returns_the_page_answer_and_removes_its_temp_file(monkeypatch, unwalled, outcome, expected):
    """_run_js reads the JS back as UTF-8, returns osascript's stdout, "" on a
    failed or timed-out run, and never leaves its temp file behind."""
    import os
    import subprocess
    seen = {}

    def run(argv, **kwargs):
        script = argv[-1]
        seen["path"] = script.split('POSIX file "')[1].split('"')[0]
        seen["utf8"] = "\u00abclass utf8\u00bb" in script
        with open(seen["path"], encoding="utf-8") as f:
            seen["js"] = f.read()
        if outcome == "timeout":
            raise subprocess.TimeoutExpired(argv, kwargs.get("timeout"))
        return outcome

    _fake_osascript(monkeypatch, run)
    assert unwalled["_run_js"]("return 'é';") == expected
    assert seen["js"] == "return 'é';" and seen["utf8"]
    assert not os.path.exists(seen["path"])


def test_run_applescript_counts_a_timeout_as_a_failed_attempt(monkeypatch, unwalled):
    """A wedged Safari must not hang the caller: past timeout_s the run fails."""
    import subprocess
    from src.x import safari

    seen = []

    def run(argv, **kwargs):
        seen.append(kwargs.get("timeout"))
        raise subprocess.TimeoutExpired(argv, kwargs.get("timeout"))

    monkeypatch.setattr(safari, "require_active", lambda: None)
    monkeypatch.setattr(safari.subprocess, "run", run)
    assert unwalled["_run_applescript"]("return 1", timeout_s=20) is False
    assert seen == [20]


def test_run_js_confines_source_reads_to_the_requested_tab(monkeypatch, unwalled):
    scripts = []

    def run(argv, **kwargs):
        scripts.append(argv[-1])
        return SimpleNamespace(returncode=0, stdout="source result\n", stderr="")

    _fake_osascript(monkeypatch, run)
    assert unwalled["_run_js"]("document.title", target_url="https://source.test/video/123/") == "source result"
    [script] = scripts
    assert 'sourceURL is "https://source.test/video/123/"' in script
    assert 'sourceURL starts with "https://source.test/video/123/?"' in script
    assert 'sourceURL starts with "https://source.test/video/123/"' not in script
    assert "do JavaScript jsCode in sourceTab" in script
    assert 'activeURL is "https://source.test/video/123/"' in script
    assert script.index("set activeURL to URL of activeSource") < script.index("do JavaScript jsCode in activeSource")
    assert script.index("do JavaScript jsCode in activeSource") < script.index("repeat with sourceWindow")
    assert "do JavaScript jsCode in current tab of front window" not in script
    assert 'error "Requested source tab is not open"' in script


@pytest.mark.parametrize("target", [
    "http://source.test/video/123", "https://user:secret@source.test/video/123",
    "https://source.test/video/123?token=private", "https://source.test/video/123#fragment",
    "https://source.test/video/123\n", "file:///tmp/video",
])
def test_run_js_refuses_unsafe_target_before_running_applescript(monkeypatch, unwalled, target):
    def unexpected(*args, **kwargs):
        pytest.fail("Unsafe target reached AppleScript")

    _fake_osascript(monkeypatch, unexpected)
    with pytest.raises(ValueError, match="plain HTTPS"):
        unwalled["_run_js"]("document.title", target_url=target)


def test_open_url_targets_safari_not_the_default_browser(monkeypatch, unwalled):
    """`webbrowser.open` followed the default browser: with Firefox as the
    default, pages opened in Firefox while `_run_js` read Safari's front tab.
    open_url names Safari and escapes the URL for the AppleScript literal."""
    from src.x import safari

    scripts = []
    monkeypatch.setattr(safari, "_run_applescript", lambda script, **k: scripts.append(script) or True)
    assert unwalled["open_url"]('https://x.com/search?q=%22AI%22&x="y"') is True
    [script] = scripts
    assert 'tell application "Safari"' in script
    assert "activate" in script
    assert 'open location "https://x.com/search?q=%22AI%22&x=\\"y\\""' in script


@pytest.mark.parametrize("primitive, bound, args, failed", [
    ("open_url", "OPEN_TIMEOUT_S", ("https://x.com/home",), False),
    ("close_front_tab", "CLOSE_TIMEOUT_S", (), None),
    ("_scroll_page", "SCROLL_TIMEOUT_S", (), None),
    ("_paste_text", "KEYSTROKE_TIMEOUT_S", ("hello",), False),
    ("_navigate_to_first_tweet", "KEYSTROKE_TIMEOUT_S", (), None),
])
def test_a_wedged_osascript_gives_the_safari_lock_back(monkeypatch, unwalled, primitive, bound,
                                                       args, failed):
    """#251: open_url, the tab close, the scroll, the paste and the tab
    walk had no timeout, so a wedged osascript held the Safari lock. Past
    its bound the child is killed, the primitive returns and the lock is
    free. A `sleep` child stands in for the wedged osascript."""
    import subprocess
    import threading
    import time
    from src.x import safari

    real_run = subprocess.run
    monkeypatch.setattr(safari, "require_active", lambda: None)
    monkeypatch.setattr(safari, bound, 0.3)
    monkeypatch.setattr(safari.subprocess, "run",
                        lambda argv, **k: real_run(["sleep", "30"], **k))
    monkeypatch.setattr(safari, "_run_applescript", unwalled["_run_applescript"])
    monkeypatch.setattr(safari, "open_url", unwalled["open_url"])
    monkeypatch.setattr(safari, "_paste_text", unwalled["_paste_text"])
    monkeypatch.setattr(safari.time, "sleep", lambda *_: None)

    started = time.monotonic()
    with safari._safari_lock:
        result = getattr(safari, primitive)(*args)
    assert time.monotonic() - started < 5
    assert result is failed

    free = []

    def take_and_give_back():
        if safari._safari_lock._lock.acquire(timeout=1):
            free.append(True)
            safari._safari_lock._lock.release()
    other = threading.Thread(target=take_and_give_back)
    other.start()
    other.join()
    assert free == [True]


def test_close_front_tab_closes_only_a_page_the_caller_names(monkeypatch):
    """2026-12-09, 17:16 to 17:36: a page X's budget refused opened nothing, and the caller's cleanup closed the current
    tab whatever it showed: redothat's tab mid-remake, the coach's grok.com tab (Safari was left with one tab)."""
    from src.x import safari
    scripts = []
    monkeypatch.setattr(safari, "_run_applescript", lambda script, timeout_s=0: scripts.append(script) or True)
    safari.close_front_tab()
    assert 'repeat with p in {"https://x.com/", "https://twitter.com/", "https://mobile.x.com/", "https://mobile.twitter.com/"}' in scripts[0]
    assert "if allowed and (count of tabs) > 1 then" in scripts[0]
    assert scripts[0].index("if allowed and (count of tabs) > 1 then") < scripts[0].index("close current tab")
    safari.close_front_tab(only=safari.origin("https://www.instagram.com/reel/abc/"))
    assert 'repeat with p in {"https://www.instagram.com/"}' in scripts[1]
    safari.close_front_tab(only=safari.origin("not a url"))
    assert len(scripts) == 2                                  # nothing named: nothing closed


def test_closing_the_front_tab_never_leaves_a_hidden_read_current(monkeypatch):
    """2026-12-09, 22:07 to 22:14: with no other X tab open the reader stayed the current tab and was lost three times."""
    from src.x import safari
    scripts = []
    monkeypatch.setattr(safari, "_run_applescript", lambda script, timeout_s=0: scripts.append(script) or True)
    monkeypatch.setattr(safari, "_READER", {"url": "https://x.com/a/status/1", "uses": 3, "born": 0.0})
    safari.close_front_tab()
    script = scripts[0]
    assert '"https://x.com/a/status/1"' in script.split("set inflight to")[1].split("\n")[0]
    assert "if not moved then" in script and script.index("if not moved then") > script.index('starts with "https://x.com/"')


def test_the_front_tab_cleanup_never_closes_a_hidden_read(monkeypatch):
    """2026-12-09, 23:10 and 23:15: a page that closed itself left the reader current, and the cleanup closed it
    (Safari then held no X tab at all)."""
    from src.x import safari
    scripts = []
    monkeypatch.setattr(safari, "_run_applescript", lambda script, timeout_s=0: scripts.append(script) or True)
    monkeypatch.setattr(safari, "_READER", {"url": "https://x.com/a/status/1", "uses": 3, "born": 0.0})
    safari.close_front_tab()
    script = scripts[0]
    guard = script.index("if inflight contains here then set allowed to false")
    assert script.index('set inflight to {"https://x.com/a/status/1"}') < guard < script.index("close current tab")


def test_spare_x_tabs_leave_the_front_tab_the_reader_home_and_other_sites():
    """2026-12-15: close some leftover X tabs, never the coach, ChatGPT, Telegram, home, the reader or the front tab.
    A reader at status/1 must not keep status/10."""
    from src.x import safari

    tabs = [
        (1, "https://grok.com/", False),
        (2, "https://chatgpt.com/", False),
        (3, "https://web.telegram.org/a/", False),
        (4, "https://x.com/home", False),
        (5, "https://grok.com/bot/abc", False),
        (6, "https://x.com/someone/status/1", False),
        (7, "https://x.com/someone/status/10", False),
        (8, "https://x.com/a/status/2", True),
        (9, "https://x.com/b/status/3", False),
        (10, "https://x.com/c/status/4?s=20", False),
    ]
    assert safari.spare_x_indexes(tabs, ["https://x.com/someone/status/1"]) == [10, 9, 7]
    many = [(i, f"https://x.com/u/status/{i}", False) for i in range(1, 12)]
    assert safari.spare_x_indexes(many) == [8, 7, 6, 5, 4, 3, 2, 1]


def test_close_spare_x_tabs_closes_only_the_leftovers(monkeypatch):
    from src.x import safari

    scripts = []
    monkeypatch.setattr(safari, "require_active", lambda: None)
    monkeypatch.setattr(safari, "_front_tabs", lambda: [
        (1, "https://grok.com/", False),
        (2, "https://x.com/home", False),
        (3, "https://x.com/old/status/9", False),
        (4, "https://x.com/new/status/8", True),
    ])
    monkeypatch.setattr(safari, "_run_applescript", lambda script, **k: scripts.append(script) or True)
    monkeypatch.setattr(safari, "_READER", {"url": "", "uses": 0, "born": 0.0})
    with safari._in_flight_lock:
        safari._in_flight.clear()
    assert safari.close_spare_x_tabs() == 1
    assert "close tab 3" in scripts[0]
    assert "close tab 1" not in scripts[0]
    assert "close tab 2" not in scripts[0]
    assert "close tab 4" not in scripts[0]
    scripts.clear()
    monkeypatch.setattr(safari, "_front_tabs", lambda: [
        (1, "https://chatgpt.com/", False),
        (2, "https://x.com/home", True),
    ])
    assert safari.close_spare_x_tabs() == 0
    assert scripts == []
