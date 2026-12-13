"""Operator, 2026-11-29: a post answered by hand (phone) is never answered by the bot."""
import json

from src.core import account, work_priority
from src.guards import replied_store, reply_admission
from src.replies import manual_replies
from src.x import safari, scraper


def test_parents_seen_on_our_replies_tab_join_the_replied_store(monkeypatch):
    parent = "https://x.com/someone/status/2125000000000000010"
    monkeypatch.setattr(scraper, "scrape_own_reply_parents", lambda: [parent])
    assert parent not in replied_store.load_replied()
    assert manual_replies.sync_manual_replies() == 1
    assert parent in replied_store.load_replied()
    assert manual_replies.sync_manual_replies() == 0
    assert reply_admission.judge_parent(parent).refusal == reply_admission.Refusal.ALREADY_REPLIED


def test_unreadable_tab_records_nothing(monkeypatch):
    monkeypatch.setattr(scraper, "scrape_own_reply_parents", lambda: None)
    assert manual_replies.sync_manual_replies() == 0


def test_scraper_reads_every_viewport_and_closes_the_tab(monkeypatch):
    handle = account.current().handle
    pages = iter([
        {"parents": ["https://x.com/a/status/2125000000000000001"], "articles": 4},
        {"parents": ["https://x.com/a/status/2125000000000000001", "https://x.com/b/status/2125000000000000002"], "articles": 6},
    ])
    opened, closed = [], []
    monkeypatch.setattr(safari, "open_url", lambda url: opened.append(url) or True)
    monkeypatch.setattr(safari, "_run_js", lambda *a, **k: json.dumps(next(pages, {"parents": [], "articles": 6})))
    monkeypatch.setattr(safari, "_scroll_page", lambda: None)
    monkeypatch.setattr(safari, "close_front_tab", lambda **k: closed.append(1))
    monkeypatch.setattr(scraper.time, "sleep", lambda s: None)
    parents = scraper.scrape_own_reply_parents(scroll_passes=2)
    assert opened == [f"https://x.com/{handle}/with_replies"] and closed == [1]
    assert parents == ["https://x.com/a/status/2125000000000000001", "https://x.com/b/status/2125000000000000002"]


def test_scraper_returns_none_on_an_empty_page(monkeypatch):
    monkeypatch.setattr(safari, "open_url", lambda url: True)
    monkeypatch.setattr(safari, "_run_js", lambda *a, **k: "")
    monkeypatch.setattr(safari, "_scroll_page", lambda: None)
    monkeypatch.setattr(safari, "close_front_tab", lambda **k: None)
    monkeypatch.setattr(scraper.time, "sleep", lambda s: None)
    assert scraper.scrape_own_reply_parents(scroll_passes=1) is None


def test_the_replies_tab_is_read_at_reply_priority(monkeypatch):
    """2026-12-13: read as routine work, X's page budget refused it 25 times in 27 while the Reply lanes ran."""
    seen = []
    monkeypatch.setattr(scraper, "scrape_own_reply_parents", lambda: seen.append(work_priority.current_priority()) or [])
    manual_replies.sync_manual_replies()
    assert seen == [work_priority.REPLY]



def test_the_replies_tab_opens_past_the_routine_reserve_of_x_s_page_budget(monkeypatch, settings_override):
    """At 56 of 85 X page loads a routine page waits; the Replies tab still opens (2026-12-13: "X page waits (60 of 85
    ...)" before 25 of 27 reads)."""
    from src.x import page_loads
    settings_override(X_PAGE_LOADS_PER_15_MIN=85)
    monkeypatch.setattr(page_loads.time, "time", lambda: 1_800_000_000.0)
    page_loads.reset()
    with work_priority.scope(work_priority.BACKGROUND):
        for _ in range(55):
            assert page_loads.take("https://x.com/home")
        assert not page_loads.take("https://x.com/home"), "routine work stops at 55 of 85"
    opened = []
    monkeypatch.setattr(scraper, "scrape_own_reply_parents",
                        lambda: [] if page_loads.take("https://x.com/me/with_replies") and not opened.append(1) else None)
    with work_priority.scope(work_priority.BACKGROUND):  # the job itself runs as routine work
        manual_replies.sync_manual_replies()
    assert opened == [1]


def test_a_full_page_budget_is_waited_out_before_the_read(monkeypatch):
    """2026-12-13, 17:55: at 75 of 85 loads the read was refused at once; it now waits for room, as a Reply send does."""
    rooms = iter([12.0, 4.0, 0.0])
    slept, read = [], []
    monkeypatch.setattr(manual_replies.page_loads, "seconds_until_room", lambda *a: next(rooms, 0.0))
    monkeypatch.setattr(manual_replies.time, "sleep", slept.append)
    monkeypatch.setattr(scraper, "scrape_own_reply_parents", lambda: read.append(1) or [])
    manual_replies.sync_manual_replies()
    assert slept == [5.0, 4.0] and read == [1]


def test_the_wait_for_room_is_bounded(monkeypatch):
    clock = iter(range(0, 10_000, 60))
    monkeypatch.setattr(manual_replies.page_loads, "seconds_until_room", lambda *a: 300.0)
    monkeypatch.setattr(manual_replies.time, "monotonic", lambda: next(clock))
    monkeypatch.setattr(manual_replies.time, "sleep", lambda s: None)
    monkeypatch.setattr(scraper, "scrape_own_reply_parents", lambda: None)
    assert manual_replies.sync_manual_replies() == 0
