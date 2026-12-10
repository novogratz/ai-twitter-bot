"""2026-12-07: a Reply's exact-source read and a one-screen X search run in a hidden tab of their own.

Read live that day: X draws a status page and a Latest search in a hidden Safari tab (document.visibilityState
"hidden") in about two seconds, while the bot keeps working in the front tab. Such a read takes no turn of the front
tab; one that finds nothing there is done in the front tab as before."""
import json

import pytest

from src.x import repost_page, safari, scraper, twitter_client

STATUS = "https://x.com/builder/status/2130000000000000001"


@pytest.fixture
def tabs(monkeypatch, settings_override):
    settings_override(X_BACKGROUND_READS=True)
    events = []
    monkeypatch.setattr(safari, "open_background_tab", lambda url: events.append(("open", url)) or True)
    monkeypatch.setattr(safari, "close_background_tab", lambda url: events.append(("close", url)) or True)
    monkeypatch.setattr(safari, "_in_flight", set())
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    monkeypatch.setattr(scraper.time, "sleep", lambda s: None)
    return events


class Locked:
    def __enter__(self):
        raise AssertionError("took the front tab")

    def __exit__(self, *a):
        return False


def test_only_an_x_page_opens_in_a_background_tab():
    for url in ("https://example.com/a", "javascript:alert(1)", 'https://x.com/a" & quit', ""):
        with pytest.raises(ValueError):
            safari.run_js_in_tab("1", url)


def test_a_source_is_read_in_its_own_tab_without_the_front_tab(tabs, monkeypatch):
    monkeypatch.setattr(safari, "_safari_lock", Locked())
    reads = []
    monkeypatch.setattr(safari, "run_js_in_tab", lambda js, prefix, timeout_s=15: reads.append(prefix) or json.dumps(
        {"url": STATUS, "text": "A new model", "likes": 9}))
    page = twitter_client.read_reply_source(STATUS)
    assert page["text"] == "A new model" and reads == [STATUS]
    assert tabs == [("open", STATUS), ("close", STATUS)]


def test_a_source_the_hidden_tab_cannot_read_goes_to_the_front_tab(tabs, monkeypatch):
    monkeypatch.setattr(safari, "run_js_in_tab", lambda *a, **k: "__no_tab__")
    front = []
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: front.append(url) or True)
    monkeypatch.setattr(safari, "close_front_tab", lambda **k: None)
    monkeypatch.setattr(repost_page, "read", lambda url, mode="read", tab="": {} if tab else {"url": url, "text": "ok"})
    assert twitter_client.read_reply_source(STATUS) == {"url": STATUS, "text": "ok"}
    assert front == [STATUS] and tabs[-1] == ("close", STATUS)


def test_the_switch_off_keeps_every_read_in_the_front_tab(tabs, settings_override, monkeypatch):
    settings_override(X_BACKGROUND_READS=False)
    monkeypatch.setattr(safari, "open_background_tab", lambda url: pytest.fail("opened a background tab"))
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: True)
    monkeypatch.setattr(safari, "close_front_tab", lambda **k: None)
    monkeypatch.setattr(repost_page, "read", lambda url, mode="read", tab="": {"url": url, "text": "ok"})
    assert twitter_client.read_reply_source(STATUS)["text"] == "ok"


def test_a_one_screen_search_runs_in_its_own_tab_and_never_counts_a_blank_page(tabs, monkeypatch):
    monkeypatch.setattr(safari, "_safari_lock", Locked())
    answers = iter(["NO_ARTICLES", "NO_ARTICLES", json.dumps([{"u": STATUS, "t": "hello", "a": "Builder"}])])
    monkeypatch.setattr(safari, "run_js_in_tab", lambda js, prefix, timeout_s=15: next(answers))
    monkeypatch.setattr(scraper, "_record_blank_page", lambda **k: pytest.fail("counted a blank page"))
    tweets = scraper.scrape_x_search("from:builder -filter:replies", tab="live", scroll_passes=0)
    assert [t["url"] for t in tweets] == [STATUS]
    assert tabs[0][0] == "open" and tabs[0][1].startswith("https://x.com/search?q=from%3Abuilder") and tabs[-1][0] == "close"


def test_a_search_the_hidden_tab_never_draws_goes_to_the_front_tab(tabs, monkeypatch):
    monkeypatch.setattr(safari, "run_js_in_tab", lambda *a, **k: "NO_ARTICLES")
    monkeypatch.setattr(scraper, "_record_blank_page", lambda **k: pytest.fail("counted a blank page"))
    front = []
    monkeypatch.setattr(safari, "open_url", lambda url: front.append(url) or False)
    assert scraper.scrape_x_search("from:builder", tab="live", scroll_passes=0) == []
    assert front and tabs[-1][0] == "close"


def test_a_deeper_search_stays_in_the_front_tab(tabs, monkeypatch):
    monkeypatch.setattr(safari, "open_background_tab", lambda url: pytest.fail("opened a background tab"))
    monkeypatch.setattr(safari, "open_url", lambda url: False)
    assert scraper.scrape_x_search("AI agents", tab="top", scroll_passes=2) == []


def test_two_hidden_pages_at_most_and_one_per_address(tabs, monkeypatch):
    with safari.background_tab(STATUS) as first:
        with safari.background_tab(STATUS) as same:
            assert first and not same
    assert tabs == [("open", STATUS), ("close", STATUS)] and not safari._in_flight


def test_a_profile_is_read_in_its_own_tab_until_x_draws_it(monkeypatch, settings_override):
    """2026-12-09: the follower read waited a fixed 3 s in the front tab and read once; 71 posts that morning were
    dropped as "author follower count unavailable". It is read in a hidden tab until X draws the profile."""
    import json as _json
    from contextlib import contextmanager
    from src.x import profile_evidence, safari as _safari
    settings_override(X_BACKGROUND_READS=True)
    opened = []

    @contextmanager
    def tab(url):
        opened.append(url)
        yield True
    answers = iter(["{}", "{}", _json.dumps({"handle": "emollick", "followers": "312.4K", "bio": "AI prof"})])
    monkeypatch.setattr(_safari, "background_tab", tab)
    monkeypatch.setattr(_safari, "run_js_in_tab", lambda js, url, timeout_s=15: next(answers))
    monkeypatch.setattr(_safari, "open_url", lambda *a, **k: pytest.fail("the front tab is not used"))
    monkeypatch.setattr(profile_evidence.time, "sleep", lambda s: None)
    row = profile_evidence.read("EMollick")
    assert opened == ["https://x.com/emollick"]
    assert row["followers"] == 312400 and row["handle"] == "emollick"


def test_closing_the_current_tab_never_leaves_a_hidden_read_s_tab_current(monkeypatch):
    """2026-12-09: closing the coach's X page made Safari select its left neighbour, a hidden read's tab, which then
    could not be closed as the current tab (51 tabs left refreshing X in the background on December 8 and 9)."""
    sent = []
    monkeypatch.setattr(safari, "_run_applescript", lambda script, **k: sent.append(script) or True)
    url = "https://x.com/luksiu78/status/2130731656503840864"
    with safari._in_flight_lock:
        safari._in_flight.add(url)
    try:
        safari.close_front_tab()
    finally:
        with safari._in_flight_lock:
            safari._in_flight.discard(url)
    script = sent[-1]
    assert "close current tab" in script and f'"{url}"' in script and "set current tab to t" in script


def test_a_hidden_read_s_tab_made_current_is_still_closed(monkeypatch):
    """The read's own tab, made current by Safari, is closed after another X tab of the bot becomes current."""
    sent = []
    monkeypatch.setattr(safari, "_applescript_output", lambda script, timeout_s=15: sent.append(script) or "closed")
    assert safari.close_background_tab("https://x.com/luksiu78/status/2130731656503840864")
    assert "if true then" in sent[-1] and "close c" in sent[-1]
    assert safari.close_background_tab("https://redothat.ai/generation?id=x")
    assert "if false then" in sent[-1]


OTHER = "https://x.com/maker/status/2130000000000000002"


@pytest.fixture
def reader(tabs, monkeypatch, settings_override):
    """2026-12-09, 18:30: one kept hidden tab moves from post to post inside X's app, taking none of X's app loads."""
    settings_override(X_READER_TAB=True)
    monkeypatch.setattr(safari, "_READER", {"url": "", "uses": 0, "born": 0.0})
    monkeypatch.setattr(safari.time, "sleep", lambda s: None)
    page = {"href": ""}
    moves = []

    def js(script, prefix, timeout_s, skip_current=True):
        assert skip_current
        if not page["href"] or not page["href"].startswith(prefix):
            return "__no_tab__"
        if "pushState" in script:
            path = json.loads(script.split("history.pushState({}, '', ")[1].split(");")[0])
            moves.append(path)
            page["href"] = "https://x.com" + path
            return '"moved"'
        return json.dumps([page["href"], 0])
    monkeypatch.setattr(safari, "_js_in_first_tab", js)

    def opened(url):
        tabs.append(("open", url))
        page["href"] = url
        return True
    monkeypatch.setattr(safari, "open_background_tab", opened)
    monkeypatch.setattr(safari, "_applescript_output", lambda script, timeout_s=15: "current 1: 1=https://x.com/home")
    return moves


def test_the_reader_opens_once_then_moves_inside_x_s_app(reader, tabs):
    with safari.background_tab(STATUS) as first:
        assert first
    with safari.background_tab(OTHER) as second:
        assert second
    with safari.background_tab("https://x.com/emollick") as profile:
        assert profile
    assert tabs == [("open", STATUS)]                     # one X app load for three reads, nothing closed
    assert reader == ["/maker/status/2130000000000000002", "/emollick"]
    assert safari._READER["url"] == "https://x.com/emollick" and safari._READER["uses"] == 2


def test_a_search_never_uses_the_reader(reader, tabs):
    search = "https://x.com/search?q=from%3Aelonmusk&f=live"
    with safari.background_tab(STATUS):
        pass
    with safari.background_tab(search) as opened:
        assert opened
    assert tabs == [("open", STATUS), ("open", search), ("close", search)] and reader == []


def test_a_reader_that_is_gone_is_replaced(reader, tabs, monkeypatch):
    with safari.background_tab(STATUS):
        pass
    monkeypatch.setitem(safari._READER, "url", "https://x.com/gone/status/1")   # Safari restarted meanwhile
    with safari.background_tab(OTHER) as opened:
        assert opened
    assert tabs == [("open", STATUS), ("close", "https://x.com/gone/status/1"), ("open", OTHER)]


def test_a_reader_safari_shows_as_the_current_tab_is_stepped_off_and_kept(reader, tabs, monkeypatch):
    """2026-12-10, 01:35: Safari showed the reader as the current tab, the only X tab left; the move skips the
    current tab and found none, so the reader was closed and opened again (one X app load)."""
    with safari.background_tab(STATUS):
        pass
    current = {"tab": STATUS}
    finder = safari._js_in_first_tab

    def js(script, prefix, timeout_s, skip_current=True):
        if current["tab"].startswith(prefix):
            return "__no_tab__"
        return finder(script, prefix, timeout_s, skip_current)
    monkeypatch.setattr(safari, "_js_in_first_tab", js)
    asked = []

    def step_off_script(script, timeout_s=15):
        asked.append(script)
        if "set current tab to t" in script:
            current["tab"] = "https://grok.com/bot/x"
            return "moved"
        return "current 1: 1=https://x.com/home"
    monkeypatch.setattr(safari, "_applescript_output", step_off_script)
    with safari.background_tab(OTHER) as opened:
        assert opened
    assert tabs == [("open", STATUS)]                     # kept: no close, no second X app load
    assert reader == ["/maker/status/2130000000000000002"] and current["tab"] == "https://grok.com/bot/x"
    assert f'if (URL of current tab) is not "{STATUS}" then return "none"' in asked[0]


def test_an_old_reader_is_replaced(reader, tabs, monkeypatch):
    with safari.background_tab(STATUS):
        pass
    monkeypatch.setitem(safari._READER, "uses", safari.READER_USES)
    with safari.background_tab(OTHER):
        pass
    assert tabs == [("open", STATUS), ("close", STATUS), ("open", OTHER)]


def test_the_reader_switch_off_opens_a_tab_per_read(tabs, settings_override, monkeypatch):
    settings_override(X_READER_TAB=False)
    with safari.background_tab(STATUS):
        pass
    with safari.background_tab(OTHER):
        pass
    assert tabs == [("open", STATUS), ("close", STATUS), ("open", OTHER), ("close", OTHER)]


def test_reserved_x_pages_never_use_the_reader():
    for url in ("https://x.com/home", "https://x.com/search", "https://x.com/i", "https://x.com/settings"):
        assert not safari._for_reader(url)
    assert safari._for_reader(STATUS) and safari._for_reader("https://x.com/emollick")


def test_a_read_waits_for_a_busy_reader_instead_of_opening_a_tab(reader, tabs, monkeypatch):
    """2026-12-09, 19:17: reads that found the reader busy each opened a tab of their own (one X app load each)."""
    import threading
    with safari.background_tab(STATUS):
        pass
    done = []

    def second():
        with safari.background_tab(OTHER) as opened:
            done.append(opened)
    with safari.background_tab("https://x.com/emollick"):
        worker = threading.Thread(target=second)
        worker.start()
        worker.join(0.3)
        assert not done                                   # waiting for the reader, no tab of its own
    worker.join(5)
    assert done == [True] and tabs == [("open", STATUS)]


def test_a_read_of_the_page_the_reader_shows_needs_no_move(reader, tabs):
    """2026-12-09, 20:40: a move to the same post redrew nothing, and the reader was closed and opened again."""
    with safari.background_tab(STATUS):
        pass
    with safari.background_tab(STATUS) as again:
        assert again
    assert tabs == [("open", STATUS)] and reader == [] and safari._READER["uses"] == 1


COMMENT = "https://x.com/fan/status/2130000000000000009"


@pytest.fixture
def hidden_tab(monkeypatch, settings_override):
    from contextlib import contextmanager
    settings_override(X_BACKGROUND_READS=True)
    opened = []

    @contextmanager
    def tab(url):
        opened.append(url)
        yield True
    monkeypatch.setattr(safari, "background_tab", tab)
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    monkeypatch.setattr(twitter_client.safari, "_safari_lock", Locked())
    return opened


def test_a_comment_is_checked_in_the_hidden_tab(hidden_tab, monkeypatch):
    """2026-12-09: the comment pass took 16 to 18 of X's 100 app loads every ten minutes in the front tab."""
    page = {"url": COMMENT, "text": "Love this", "parent_text": "Our clip",
            "parent_url": "https://x.com/thesimaximalist/status/2130000000000000001", "clicked": False}
    monkeypatch.setattr(safari, "run_js_in_tab", lambda js, prefix, timeout_s=15: json.dumps(page))
    assert twitter_client.read_comment(COMMENT)["text"] == "Love this" and hidden_tab == [COMMENT]


def test_a_comment_the_hidden_tab_refuses_is_not_opened_again(hidden_tab, monkeypatch):
    monkeypatch.setattr(safari, "run_js_in_tab", lambda js, prefix, timeout_s=15: json.dumps({"refused": "parent_not_ours"}))
    assert twitter_client.read_comment(COMMENT) == {}


def test_a_comment_the_hidden_tab_cannot_read_goes_to_the_front_tab(hidden_tab, monkeypatch):
    monkeypatch.setattr(safari, "run_js_in_tab", lambda *a, **k: "__no_tab__")
    monkeypatch.setattr(twitter_client.safari, "_safari_lock", __import__("threading").RLock())
    front = []
    monkeypatch.setattr(safari, "open_url", lambda url: front.append(url) or False)
    monkeypatch.setattr(safari, "close_front_tab", lambda **k: None)
    assert twitter_client.read_comment(COMMENT) == {} and front == [COMMENT]
