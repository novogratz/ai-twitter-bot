"""The 8-hour view rule (Operator, 2026-12-05: "if it does less than 1000 views in 8hours, delete it,
otherwise leave it")."""
from datetime import timedelta

import pytest

from src.account import post_cleanup
from src.guards import post_cleanup_store
from src.guards import active_hours, creative_store
from src.x import confirmed_write, reply_metrics, twitter_client
from src.x.confirmed_write import WriteOutcome

OURS = "https://x.com/thesimaximalist/status/2129300000000000001"
OLD = "https://x.com/thesimaximalist/status/2129100000000000001"


@pytest.fixture
def posts(settings_override, monkeypatch):
    settings_override(POST_CLEANUP_ENABLED=True, POST_CLEANUP_HOURS=8, POST_CLEANUP_MIN_VIEWS=1000)
    now = active_hours.now_local()
    rows = []

    def add(url, hours_ago, status="confirmed"):
        rows.append({"id": url[-4:], "kind": "imagine", "source": "", "caption": "clip", "prompt": "", "slot": "",
                     "status": status, "at": (now - timedelta(hours=hours_ago)).isoformat(), "url": url, "grok": ""})
    monkeypatch.setattr(creative_store, "posts", lambda: rows)
    post_cleanup_store.STATE.write({"since": (now - timedelta(hours=10)).isoformat(), "posts": {}})
    monkeypatch.setattr(post_cleanup.lab_chat if hasattr(post_cleanup, "lab_chat") else __import__(
        "src.creative.lab_chat", fromlist=["say"]), "say", lambda text: True)
    return add


def test_a_new_post_under_1000_views_at_8_hours_is_deleted(posts, monkeypatch):
    posts(OURS, 9)
    monkeypatch.setattr(reply_metrics, "observe", lambda url: {"views": 640})
    deleted = []
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda url: deleted.append(url) or WriteOutcome.SHIPPED)
    post_cleanup.run_post_cleanup_cycle()
    assert deleted == [OURS] and post_cleanup_store.STATE.read()["posts"][OURS]["decision"] == "deleted"


def test_a_post_with_enough_views_is_kept_for_ever(posts, monkeypatch):
    posts(OURS, 9)
    monkeypatch.setattr(reply_metrics, "observe", lambda url: {"views": 1000})
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda url: pytest.fail("deleted"))
    post_cleanup.run_post_cleanup_cycle()
    post_cleanup.run_post_cleanup_cycle()
    assert post_cleanup_store.STATE.read()["posts"][OURS]["decision"] == "kept"


def test_young_older_and_unconfirmed_posts_are_never_judged(posts, monkeypatch):
    posts(OURS, 3)                                     # not 8 hours old yet
    posts(OLD, 30)                                     # before the rule started
    posts("https://x.com/thesimaximalist/status/2129300000000000002", 9, status="pending")
    monkeypatch.setattr(reply_metrics, "observe", lambda url: pytest.fail("read " + url))
    post_cleanup.run_post_cleanup_cycle()
    assert not post_cleanup_store.eligible(OLD)


def test_an_unreadable_count_is_never_a_zero(posts, monkeypatch):
    posts(OURS, 9)
    monkeypatch.setattr(reply_metrics, "observe", lambda url: {"views": None})
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda url: pytest.fail("deleted"))
    for _ in range(post_cleanup_store.MAX_READS):
        post_cleanup.run_post_cleanup_cycle()
    assert post_cleanup_store.STATE.read()["posts"][OURS]["decision"] == "kept"


def test_the_delete_chokepoint_refuses_anything_but_our_new_posts(posts, settings_override):
    posts(OURS, 9)
    assert twitter_client.delete_own_post("https://x.com/someoneelse/status/2129300000000000003") is WriteOutcome.REFUSED
    assert twitter_client.delete_own_post(OLD) is WriteOutcome.REFUSED
    settings_override(POST_CLEANUP_ENABLED=False, REPLY_INVITED_ONLY=True, REPLY_REVIEW_ONLY=False)
    assert confirmed_write._admit("DELETE", WriteOutcome, lambda: "d", lambda: [], []) is WriteOutcome.REFUSED
