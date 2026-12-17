"""X answers this account 100 app loads (account/settings.json) a quarter of an hour; past it every X page stays on
X's black splash (read live, 2026-12-09, 14:01: 429, limit 100, remaining 0)."""
import pytest

from src.core import work_priority
from src.x import page_loads, safari, safari_hygiene, search_budget


@pytest.fixture
def clock(monkeypatch, settings_override):
    settings_override(X_PAGE_LOADS_PER_15_MIN=85)
    now = {"t": 1_800_000_000.0}
    monkeypatch.setattr(page_loads.time, "time", lambda: now["t"])
    return now


def test_routine_reply_and_watch_pages_keep_their_reserves(clock):
    for i in range(55):
        assert page_loads.take("https://x.com/home", f"routine {i}")
    assert not page_loads.take("https://x.com/home", "routine 56")
    with search_budget.for_replies():
        for i in range(20):
            assert page_loads.take("https://x.com/a/status/1", f"reply {i}")
        assert not page_loads.take("https://x.com/a/status/1", "reply 21")
    with work_priority.scope(work_priority.WATCH):
        for i in range(10):
            assert page_loads.take("https://x.com/elonmusk", f"watch {i}")
        assert not page_loads.take("https://x.com/elonmusk", "watch 11")
    assert page_loads.take("https://grok.com/imagine", "other sites pass")
    clock["t"] += 901
    assert page_loads.used() == 0


def test_a_restart_keeps_the_count(clock):
    for i in range(30):
        page_loads.take("https://x.com/home")
    page_loads.reset()
    assert page_loads.used() == 30


def test_no_x_page_opens_past_the_budget(clock, monkeypatch):
    from tests.conftest import _UNWALLED
    opened = []
    monkeypatch.setattr(safari, "open_url", _UNWALLED["open_url"])
    monkeypatch.setattr(safari, "_run_applescript", lambda script, **k: opened.append(script) or True)
    for i in range(55):
        page_loads.take("https://x.com/home")
    assert safari.open_url("https://x.com/home") is False
    assert safari.open_background_tab("https://x.com/a/status/1") is False
    assert safari.open_url("https://grok.com/imagine") is True
    assert len(opened) == 1


def test_safari_is_not_restarted_while_x_s_budget_is_spent(clock, monkeypatch):
    for i in range(55):
        page_loads.take("https://x.com/home")
    monkeypatch.setattr(safari_hygiene, "_quit_safari", lambda: pytest.fail("Safari must not be restarted"))
    monkeypatch.setattr(safari_hygiene, "require_active", lambda: None)
    assert safari_hygiene.restart_safari(reason="black_screen_recovery") is False


def test_the_loads_are_reported_by_job_every_ten_minutes(clock, caplog):
    import logging
    with work_priority.job("coach"):
        page_loads.take("https://x.com/a/status/1")
    clock["t"] += 601
    with caplog.at_level(logging.INFO):
        page_loads.take("https://x.com/home")
    assert any("X page loads in the last 10 min: " in r.getMessage() and "coach 1" in r.getMessage() for r in caplog.records)



def test_only_the_coach_opens_pages_while_its_backlog_runs(clock, monkeypatch):
    """2026-12-16: the coach's backlog first after a start, then every loop again."""
    waiting = {"on": True}
    monkeypatch.setitem(page_loads._catching_up, "ask", lambda: waiting["on"])
    for job, allowed in (("coach", True), ("manual_replies", True), ("feed_sweep", False), ("priority_watch", False)):
        with work_priority.job(job):
            assert page_loads.take("https://x.com/home", job) is allowed
    waiting["on"] = False
    with work_priority.job("priority_watch"):
        assert page_loads.take("https://x.com/elonmusk", "watch") is True


def test_pages_that_never_draw_past_x_window_mean_a_wedged_safari(clock, monkeypatch, settings_override):
    """2026-12-16, 02:39-08:11: failed loads kept the budget "spent", so Safari was never restarted."""
    from src.x import safari_hygiene
    now = {"t": 1_000_000.0}
    monkeypatch.setattr(page_loads.time, "time", lambda: now["t"])
    with work_priority.scope(work_priority.WATCH):
        for _ in range(70):
            page_loads.take("https://x.com/home")
            now["t"] += 10
    assert page_loads.spent() and not page_loads.dead()      # under X's window: it may still be X's own limit
    with work_priority.scope(work_priority.WATCH):
        for _ in range(60):
            page_loads.take("https://x.com/home")
            now["t"] += 10
    assert page_loads.spent() and page_loads.dead()
    page_loads.drew()
    assert not page_loads.dead()
    asked = []
    monkeypatch.setattr(safari_hygiene, "restart_safari", lambda reason="": asked.append(reason))
    monkeypatch.setattr(safari_hygiene.safari, "close_spare_x_tabs", lambda: asked.append("tabs"))
    monkeypatch.setattr(page_loads, "dead", lambda: True)
    safari_hygiene.run_tab_care()
    monkeypatch.setattr(page_loads, "dead", lambda: False)
    # 2026-12-16, 21:20: four copies of the coach's page starved every X page; all but one are closed.
    monkeypatch.setattr(safari_hygiene.safari, "close_extra_tabs", lambda prefix: asked.append(prefix))
    settings_override(COACH_CHAT_URL="https://grok.com/bot/abc/")
    safari_hygiene.run_tab_care()
    assert asked == ["no X page drawn", "tabs", "https://grok.com/bot/abc"]


def test_seconds_until_room_counts_the_oldest_loads_leaving_the_window(clock):
    with work_priority.scope(work_priority.WATCH):
        for i in range(76):
            assert page_loads.take("https://x.com/home", f"load {i}")
            clock["t"] += 1
    assert page_loads.seconds_until_room(work_priority.WATCH) == 0
    # A Reply page fits from 75 loads down: two must leave the window, the second one at t0 + 1 s + 900 s.
    assert page_loads.seconds_until_room(work_priority.REPLY) == pytest.approx(900 + 1 - 76)
    clock["t"] += 900 + 1 - 76
    assert page_loads.seconds_until_room(work_priority.REPLY) == 0
