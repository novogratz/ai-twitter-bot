"""X answers this account 50 searches a quarter of an hour (read live 2026-12-09); the Operator: "why x has the
background issue again? fix it", "make sure we do fix that for future"."""
import pytest

from src.core import work_priority
from src.x import safari, scraper, search_budget


@pytest.fixture(autouse=True)
def fresh(settings_override, monkeypatch):
    settings_override(X_SEARCHES_PER_15_MIN=44, X_BACKGROUND_READS=False)
    search_budget.reset()
    clock = {"t": 1000.0}
    monkeypatch.setattr(search_budget.time, "monotonic", lambda: clock["t"])
    scraper._reset_blank_page_count()
    yield clock
    search_budget.reset()


def test_routine_searches_leave_room_for_replies_and_the_watched_author(fresh):
    for _ in range(24):
        assert search_budget.take("face swap search")                   # routine: 44 - 20
    assert not search_budget.take("face swap search")
    with work_priority.scope(work_priority.REPLY):
        assert all(search_budget.take("reply search") for _ in range(10))  # Reply: 44 - 10
        assert not search_budget.take("reply search")
    with work_priority.scope(work_priority.WATCH):
        assert all(search_budget.take("elon") for _ in range(10))
        assert not search_budget.take("elon")
    fresh["t"] += 15 * 60                                                # the window has passed
    assert search_budget.take("face swap search")


def test_empty_searches_pause_the_searches_and_never_restart_safari(fresh, monkeypatch):
    """2026-12-09, 11:22: three empty searches restarted Safari, a black X page until X's next window."""
    restarts = []
    monkeypatch.setattr(scraper, "_trigger_black_screen_recovery", lambda why: restarts.append(why))
    for _ in range(30):
        search_budget.take("x")
    for query in ("a", "b", "c", "d"):
        scraper._record_blank_page(label=f"search '{query}' (live)")
    assert not restarts and search_budget.refusal().startswith("X stopped answering searches")
    fresh["t"] += 15 * 60 + 1
    assert search_budget.refusal() == ""


def test_one_empty_search_is_a_query_with_no_posts(fresh):
    search_budget.empty("search 'from:nobody' (live)")
    search_budget.empty("search 'from:nobody' (live)")
    assert search_budget.refusal() == ""


def test_a_search_past_the_budget_loads_no_page(fresh, monkeypatch):
    for _ in range(24):
        search_budget.take("x")
    monkeypatch.setattr(safari, "open_url", lambda url: pytest.fail("opened a search X would not answer"))
    assert scraper.scrape_x_search("grok imagine") == []


def test_blank_ordinary_pages_still_restart_a_wedged_safari(fresh, monkeypatch):
    restarts = []
    monkeypatch.setattr(scraper, "_trigger_black_screen_recovery", lambda why: restarts.append(why))
    for label in ("profile @a", "profile @b", "profile @c"):
        scraper._record_blank_page(label=label)
    assert restarts
