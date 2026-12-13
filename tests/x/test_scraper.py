"""src/x/scraper: profile-visit allowlist and blank-page restarts."""
import pytest


@pytest.fixture
def feed_browser(monkeypatch, settings_override):
    from types import SimpleNamespace
    from src.x import scraper, safari
    settings_override(FEED_SCROLL_PASSES=20)
    trace = SimpleNamespace(opened=[], closed=[], scrolls=[], tabs=[], pages=[])
    monkeypatch.setattr(safari, "open_url", lambda url: trace.opened.append(url) or True)
    monkeypatch.setattr(safari, "close_front_tab", lambda **k: trace.closed.append(True))
    monkeypatch.setattr(safari, "_scroll_page", lambda: trace.scrolls.append(True))
    monkeypatch.setattr(safari, "_scroll_timeline", lambda: trace.scrolls.append(True) or True)
    monkeypatch.setattr(scraper.time, "sleep", lambda *_: None)
    monkeypatch.setattr(scraper, "_feed_tab", lambda labels, click:
                        trace.tabs.append((labels, click)) or "SELECTED")
    monkeypatch.setattr(scraper, "_scrape_tweets_from_page",
                        lambda *a: trace.pages.pop(0) if trace.pages else [])
    return trace


def _post(number, host="x.com"):
    return {"url": f"https://{host}/builder/status/{2063500000000000000 + number}",
            "text": f"SI post {number}"}


def test_notifications_keep_only_exact_watched_status_links(feed_browser, monkeypatch):
    import json
    from src.x import scraper, safari
    links = ["https://x.com/elonmusk/status/123", "https://twitter.com/elonmusk/status/123",
             "https://x.com/elonmusk/status/124", "https://x.com/other/status/125",
             "https://example.com/elonmusk/status/126", "https://x.com/elonmusk", None]
    monkeypatch.setattr(safari, "_run_js", lambda *a, **k: json.dumps(links))
    assert scraper.scrape_priority_notifications(["elonmusk"]) == [
        "https://x.com/elonmusk/status/124", "https://x.com/elonmusk/status/123"]
    assert feed_browser.opened == ["https://x.com/notifications"] and feed_browser.closed == [True]


@pytest.mark.parametrize("raw", ["not json", "{}", "null"])
def test_unavailable_notifications_never_invent_posts(feed_browser, monkeypatch, raw):
    from src.x import scraper, safari
    monkeypatch.setattr(safari, "_run_js", lambda *a, **k: raw)
    assert scraper.scrape_priority_notifications(["elonmusk"]) == []
    assert feed_browser.closed == [True]


@pytest.mark.parametrize("name, label", [("scrape_home_feed", "for you"),
                                         ("scrape_following_feed", "following")])
def test_deep_feeds_select_the_right_tab_and_keep_each_viewport(feed_browser, name, label):
    from src.x import scraper
    feed_browser.pages = [[_post(i), _post(i + 1)] for i in range(20)]
    feed_browser.pages.append([_post(20, "twitter.com"), _post(21)])
    posts = getattr(scraper, name)(160)
    assert [p["text"] for p in posts] == [f"SI post {i}" for i in range(22)]
    assert len(feed_browser.scrolls) == 20
    assert [click for labels, click in feed_browser.tabs if labels[0] == label] == [True, False]
    assert feed_browser.closed == [True]


def test_feed_stops_at_candidate_budget_without_extra_scrolls(feed_browser):
    from src.x import scraper
    feed_browser.pages = [[_post(1), _post(2)], [_post(3)], [_post(4)]]
    assert len(scraper.scrape_home_feed(3)) == 3
    assert len(feed_browser.scrolls) == 1


@pytest.mark.parametrize("ready_viewport", [1, 2])
def test_home_feed_stops_before_next_scroll_when_accumulated_sources_are_ready(feed_browser, ready_viewport):
    from src.x import scraper
    feed_browser.pages = [[{**_post(1), "likes": 5 if ready_viewport == 1 else 0}, _post(2)],
                          [_post(2, "twitter.com"), {**_post(3), "likes": 5}], [_post(4)]]
    checked = []

    def ready(posts):
        checked.append([post["url"] for post in posts])
        return any(post.get("likes", 0) >= 5 for post in posts)

    result = scraper.scrape_home_feed(20, stop_when=ready)
    expected = [_post(n)["url"] for n in range(1, ready_viewport + 2)]
    assert [post["url"] for post in result] == expected
    assert checked[-1] == expected and len(checked) == ready_viewport
    assert len(feed_browser.scrolls) == ready_viewport - 1
    assert len(feed_browser.pages) == 3 - ready_viewport
    assert feed_browser.tabs == [(("for you", "pour vous"), True),
                                 (("for you", "pour vous"), False)]
    assert feed_browser.closed == [True]


@pytest.mark.parametrize("callback", [None, False])
def test_home_feed_without_a_ready_source_keeps_its_scroll_bound(feed_browser, settings_override, callback):
    from src.x import scraper
    settings_override(FEED_SCROLL_PASSES=2)
    feed_browser.pages = [[_post(1)], [_post(2)], [_post(3)], [_post(4)]]
    checked = []

    def not_ready(posts):
        checked.append(len(posts))
        return False

    result = scraper.scrape_home_feed(20, stop_when=None if callback is None else not_ready)
    assert result == [_post(1), _post(2), _post(3)]
    assert checked == ([] if callback is None else [1, 2, 3])
    assert len(feed_browser.scrolls) == 2 and feed_browser.pages == [[_post(4)]]
    assert feed_browser.closed == [True]


def test_early_stop_predicate_never_receives_more_than_the_candidate_budget(feed_browser):
    from src.x import scraper
    feed_browser.pages = [[_post(1), _post(2)], [_post(3), _post(4)], [_post(5)]]
    checked = []
    result = scraper.scrape_home_feed(3, stop_when=lambda posts: checked.append(len(posts)) or False)
    assert result == [_post(1), _post(2), _post(3)]
    assert checked == [2, 3] and len(feed_browser.scrolls) == 1
    assert feed_browser.closed == [True]


@pytest.mark.parametrize("answers", [("NO_TAB",), ("NOT_SELECTED",),
                                     ("CLICKED", "NOT_SELECTED"), ("SELECTED", "NOT_SELECTED")])
def test_unverified_for_you_tab_never_calls_source_readiness(feed_browser, monkeypatch, answers):
    from src.x import scraper
    answers = iter(answers)
    monkeypatch.setattr(scraper, "_feed_tab", lambda *a, **k: next(answers))
    feed_browser.pages = [[_post(1)]]
    assert scraper.scrape_home_feed(20, stop_when=lambda _: pytest.fail("evaluated an unverified feed")) == []
    assert feed_browser.pages == [[_post(1)]] and feed_browser.scrolls == []
    assert feed_browser.closed == [True]


def test_source_readiness_exception_propagates_and_closes_feed(feed_browser):
    from src.x import scraper
    feed_browser.pages = [[_post(1)], [_post(2)]]

    def fail(_):
        raise RuntimeError("readiness failed")

    with pytest.raises(RuntimeError, match="readiness failed"):
        scraper.scrape_home_feed(20, stop_when=fail)
    assert feed_browser.scrolls == [] and feed_browser.closed == [True]


def test_empty_feed_budget_does_not_open_browser_or_call_readiness(feed_browser):
    from src.x import scraper
    assert scraper.scrape_home_feed(0, stop_when=lambda _: pytest.fail("evaluated an empty budget")) == []
    assert feed_browser.opened == feed_browser.closed == feed_browser.scrolls == []


@pytest.mark.parametrize("name", ["scrape_home_feed", "scrape_following_feed", "scrape_profile_tweets"])
@pytest.mark.parametrize("limit", [None, 1200])
def test_readers_honor_requested_context_without_extra_page_reads(feed_browser, monkeypatch, settings_override, name, limit):
    from src.x import scraper
    settings_override(PROFILE_VISIT_ALLOWLIST="builder")
    parent = "The model works locally. " * 20 + "Qualification: results are from a simulation."
    reads = []

    def page(label, max_tweets=10, text_limit=200):
        reads.append((max_tweets, text_limit))
        return [{**_post(1), "text": parent[:text_limit]}]

    monkeypatch.setattr(scraper, "_scrape_tweets_from_page", page)
    args = ("builder",) if name == "scrape_profile_tweets" else ()
    options = {} if limit is None else {"text_limit": limit}
    result = getattr(scraper, name)(*args, max_tweets=1, **options)

    expected_limit = 200 if limit is None else limit
    assert result[0]["text"] == parent[:expected_limit]
    assert reads == [(1, expected_limit)]
    assert len(feed_browser.opened) == len(feed_browser.closed) == 1
    assert len(feed_browser.scrolls) == (1 if name == "scrape_profile_tweets" else 0)


def test_feed_stops_after_three_duplicate_or_empty_viewports(feed_browser):
    from src.x import scraper
    feed_browser.pages = [[_post(1)], [_post(1, "twitter.com")], [], [_post(1)], [_post(2)]]
    assert scraper.scrape_home_feed(160) == [_post(1)]
    assert len(feed_browser.scrolls) == 3


@pytest.mark.parametrize("answers", [("NO_TAB",), ("NOT_SELECTED",), ("CLICKED", "NOT_SELECTED")])
def test_wrong_or_missing_feed_tab_never_reads_posts(feed_browser, monkeypatch, answers):
    from src.x import scraper
    answers = iter(answers)
    monkeypatch.setattr(scraper, "_feed_tab", lambda *a, **k: next(answers))
    monkeypatch.setattr(scraper, "_scrape_tweets_from_page",
                        lambda *a: pytest.fail("read an unverified feed"))
    assert scraper.scrape_following_feed(160) == []
    assert feed_browser.closed == [True]


def test_feed_exception_closes_tab_and_releases_lock(feed_browser, monkeypatch):
    from src.x import scraper
    def fail(*args):
        raise RuntimeError("scrape failed")
    monkeypatch.setattr(scraper, "_scrape_tweets_from_page", fail)
    with pytest.raises(RuntimeError, match="scrape failed"):
        scraper.scrape_home_feed(160)
    assert feed_browser.closed == [True]


def test_search_collects_first_and_later_viewports_without_losing_posts(feed_browser):
    from src.x import scraper
    feed_browser.pages = [[_post(1), _post(2)], [_post(2), _post(3)], [_post(4)]]
    assert [p["text"] for p in scraper.scrape_x_search("SI art", max_tweets=4)] == [f"SI post {i}" for i in range(1, 5)]
    assert len(feed_browser.scrolls) == 2 and feed_browser.closed == [True]


@pytest.mark.parametrize("selected, click, expected, clicks", [
    (False, True, "CLICKED", 1), (False, False, "NOT_SELECTED", 0),
    (True, True, "SELECTED", 0), (True, False, "SELECTED", 0),
])
def test_feed_tab_script_checks_selection_before_clicking(monkeypatch, selected, click, expected, clicks):
    import json
    import shutil
    import subprocess
    from src.x import scraper, safari
    if not shutil.which("node"):
        pytest.skip("node is needed to run the page script")
    captured = []
    monkeypatch.setattr(safari, "_run_js", lambda script, *a, **k: captured.append(script))
    scraper._feed_tab(("for you", "pour vous"), click=click)
    script = f"""
    let clicks = 0;
    const tab = {{textContent: '  For You  ',
      getAttribute: () => {json.dumps(str(selected).lower())}, click: () => clicks++}};
    const document = {{querySelectorAll: () => [tab]}};
    const result = {captured[0]};
    console.log(JSON.stringify([result, clicks]));
    """
    result = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    assert json.loads(result.stdout) == [expected, clicks]


def test_profile_visits_blocked_outside_allowlist(monkeypatch, settings_override):
    """Operator mandate 2026-06-07 PM: NO profile visits for discovery —
    scrape surfaces are @TheBTCTherapist + Home (For You/Following) + search.
    A non-allowlisted profile must return [] BEFORE any Safari work, and the
    allowlist must be read at call time (side-effect-gate rule)."""
    from src.x import safari, scraper, twitter_client as tc
    from src.core import account
    from src.core.config import BOT_HANDLE

    default = ",".join(account.current().network.profile_visits)
    assert default == ""
    settings_override(PROFILE_VISIT_ALLOWLIST=default)  # whatever .env says
    monkeypatch.setattr(
        safari, "open_url",
        lambda *a, **k: pytest.fail("Safari was opened for a blocked profile"))
    assert scraper.scrape_profile_tweets("unusual_whales") == []
    assert scraper.scrape_profile_tweets("karpathy") == []
    tc.visit_profile_and_like("unusual_whales")  # must not open Safari either

    # Allowlist semantics (pure check, no Safari), on the Account's list
    # pinned above: the two reply-everything friends (operator 2026-06-07).
    assert scraper._profile_visit_allowed(BOT_HANDLE)
    assert scraper._profile_visit_allowed(f"{BOT_HANDLE}/with_replies")
    assert not scraper._profile_visit_allowed("TheBTCTherapist")
    assert not scraper._profile_visit_allowed("@thebtctherapist")
    assert not scraper._profile_visit_allowed("Graphseo")
    assert not scraper._profile_visit_allowed("zerohedge")
    assert not scraper._profile_visit_allowed("")

    # Read at CALL time: a later override reaches the next check.
    settings_override(PROFILE_VISIT_ALLOWLIST="Builder")
    assert not scraper._profile_visit_allowed("graphseo")
    assert scraper._profile_visit_allowed("builder")


def test_blank_page_storm_post_restart_grace_and_label_diversity(monkeypatch):
    """2026-07-19: 7 reactive Safari restarts in 2.2h. Two structural causes:
    (1) scrapes queued behind a hygiene restart hit the cold Safari, blank,
    and re-trip the threshold — a self-perpetuating ~15-min loop. Blanks
    within the post-restart grace window must not count. (2) one page
    legitimately empty in a loop (e.g. a quiet Following tab) is NOT a
    wedged Safari — a true wedge blanks EVERY page, so the restart needs
    >=2 distinct labels among the consecutive blanks."""
    import time as _time
    from src.x import scraper
    from src.x import safari_hygiene as sh

    restarts = []
    monkeypatch.setattr(sh, "restart_safari", lambda reason="": restarts.append(reason) or True)

    # (1) grace: blanks right after a restart don't count
    scraper._reset_blank_page_count()
    monkeypatch.setattr(sh, "_last_run_ts", lambda: _time.time())
    for _ in range(5):
        scraper._record_blank_page(label="search 'x'")
    assert restarts == [], "blanks during post-restart grace must not restart Safari"

    # (2) out of grace: same-label loop holds, diverse labels restart
    monkeypatch.setattr(sh, "_last_run_ts", lambda: _time.time() - 3600)
    scraper._reset_blank_page_count()
    for _ in range(4):
        scraper._record_blank_page(label="following feed")
    assert restarts == [], "single-page empty loop is not a wedge — no restart"
    scraper._reset_blank_page_count()
    scraper._record_blank_page(label="following feed")
    scraper._record_blank_page(label="status page")   # 2026-12-09: an empty search is X's limit, never counted
    scraper._record_blank_page(label="@TheAIShrink")
    assert restarts == ["black_screen_recovery"], "diverse-label blanks = wedge = restart"
    scraper._reset_blank_page_count()

