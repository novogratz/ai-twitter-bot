"""Operator, 2026-11-29: a post answered by hand (phone) is never answered by the bot."""
import json

from src.core import account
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
