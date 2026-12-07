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


MANUAL = "https://x.com/thesimaximalist/status/2129400000000000001"
PINNED = "https://x.com/thesimaximalist/status/2129400000000000002"


def test_a_manual_post_under_1000_views_at_16_hours_is_deleted_too(posts, settings_override, monkeypatch):
    """Operator, 2026-12-06: "you should delete even the manual posts if they dont meet the 1k views in 16hours"."""
    settings_override(POST_CLEANUP_MANUAL=True)
    post_cleanup._MANUAL_READ["at"] = None
    now = active_hours.now_local()
    post_cleanup_store.STATE.write({"since": (now - timedelta(hours=10)).isoformat(), "posts": {},
                                    "manual_since": (now - timedelta(hours=10)).isoformat(), "manual": {}})
    profile = [{"url": MANUAL, "at": now - timedelta(hours=9), "text": "my own words", "pinned": False},
               {"url": PINNED, "at": now - timedelta(hours=9), "text": "pinned", "pinned": True},
               {"url": OLD, "at": now - timedelta(hours=30), "text": "before the rule", "pinned": False}]
    monkeypatch.setattr(reply_metrics, "own_posts", lambda max_views=10, today=True: profile)
    monkeypatch.setattr(reply_metrics, "observe", lambda url: {"views": 300})
    deleted = []
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda url: deleted.append(url) or WriteOutcome.SHIPPED)
    post_cleanup.run_post_cleanup_cycle()
    assert deleted == [MANUAL]
    assert post_cleanup_store.eligible(MANUAL) is False      # decided: never judged again
    assert not post_cleanup_store.eligible(PINNED) and not post_cleanup_store.eligible(OLD)


def test_manual_posts_are_never_judged_unless_the_operator_turned_it_on(posts, monkeypatch):
    post_cleanup._MANUAL_READ["at"] = None
    monkeypatch.setattr(reply_metrics, "own_posts", lambda **k: pytest.fail("profile read"))
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda url: pytest.fail("deleted"))
    post_cleanup.run_post_cleanup_cycle()


# Operator, 2026-12-07: "delete the posts of the day that are low quality with low views - I let you judge how a
# successful post is or not ... Do this periodically 3 to 4 times a day", then "I mean delete on Twitter as well".
def _row(now, hours_ago, views, n, pinned=False):
    return {"url": f"https://x.com/thesimaximalist/status/21300000000000000{n:02d}", "at": now - timedelta(hours=hours_ago),
            "text": f"post {n}", "views": views, "likes": 1, "pinned": pinned}


@pytest.fixture
def day(posts, settings_override):
    settings_override(POST_CLEANUP_HOURS=16, POST_CLEANUP_DAY_VIEWS_PER_HOUR=100, POST_CLEANUP_DAY_HOURS=3,
                      POST_CLEANUP_DAY_TIMES="11:00,15:00,19:00,23:00")
    return active_hours.now_local().replace(hour=15, minute=30, second=0, microsecond=0)


def test_a_post_of_the_day_needs_100_views_an_hour_up_to_the_16_hour_floor(day):
    assert post_cleanup.day_floor(timedelta(hours=3)) == 300
    assert post_cleanup.day_floor(timedelta(hours=5, minutes=30)) == 550
    assert post_cleanup.day_floor(timedelta(hours=20)) == 1000


def test_each_day_pass_runs_once_within_two_hours_of_its_time(day, settings_override):
    key = post_cleanup.day_pass_due(day)
    assert key == f"{day.date().isoformat()} 15:00"
    assert post_cleanup.day_pass_due(day.replace(hour=10, minute=59)) == ""
    assert post_cleanup.day_pass_due(day.replace(hour=17, minute=0)) == ""
    assert post_cleanup.day_pass_due(day.replace(hour=11, minute=0)).endswith(" 11:00")
    post_cleanup_store.mark_day_pass(key)
    assert post_cleanup.day_pass_due(day) == ""
    settings_override(POST_CLEANUP_DAY_VIEWS_PER_HOUR=0)
    assert post_cleanup.day_pass_due(day.replace(hour=19, minute=5)) == ""


def test_a_day_pass_deletes_only_old_weak_unpinned_posts_weakest_first(day, monkeypatch):
    rows = [_row(day, 4, 250, 1), _row(day, 1, 40, 2), _row(day, 4, 900, 3), _row(day, 6, 10, 4, pinned=True),
            _row(day, 7, 120, 5), _row(day, 5, None, 6)]
    monkeypatch.setattr(reply_metrics, "last_own_posts", lambda max_age_seconds=3600: rows)
    deleted = []
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda url: deleted.append(url) or WriteOutcome.SHIPPED)
    post_cleanup._day_pass(day, "key")
    assert deleted == [rows[4]["url"], rows[0]["url"]]
    assert post_cleanup_store.STATE.read()["posts"][rows[0]["url"]]["decision"] == "deleted"
    assert post_cleanup_store.day_pass_done("key")


def test_a_day_pass_deletes_six_at_most(day, monkeypatch):
    rows = [_row(day, 5, n, n) for n in range(10)]
    monkeypatch.setattr(reply_metrics, "last_own_posts", lambda max_age_seconds=3600: rows)
    deleted = []
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda url: deleted.append(url) or WriteOutcome.SHIPPED)
    post_cleanup._day_pass(day, "key")
    assert deleted == [row["url"] for row in rows[:6]]


def test_a_misread_page_judges_nothing_and_the_pass_comes_back(day, monkeypatch):
    rows = [_row(day, 5, None, 1), _row(day, 5, None, 2), _row(day, 5, 10, 3)]
    monkeypatch.setattr(reply_metrics, "last_own_posts", lambda max_age_seconds=3600: [])
    monkeypatch.setattr(reply_metrics, "own_posts_today", lambda max_views=10: rows)
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda url: pytest.fail("deleted"))
    post_cleanup._day_pass(day, "key")
    assert not post_cleanup_store.day_pass_done("key")
