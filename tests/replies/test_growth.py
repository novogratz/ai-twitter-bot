"""Operator, 2026-12-05: "find relevant accounts to follow everyday like 10 to 20 the best ones and follow
them + like and comment their pin post + like another post of them", and "when big accounts or verified
accounts like or retweet our posts, we make sure we follow them + we like and reply on top of their pin
post and we like a random post relevant in their home page"."""
from datetime import datetime

import pytest

from src.replies import growth
from src.core import courtesy
from src.guards import follow_policy, growth_store
from src.x import twitter_client

PINNED = "https://x.com/bigaicreator/status/1900000000000000001"
RECENT_AI = "https://x.com/bigaicreator/status/2129000000000000002"
RECENT_OTHER = "https://x.com/bigaicreator/status/2129000000000000003"
OURS = "https://x.com/thesimaximalist/status/2129234418913161512"


@pytest.fixture
def clock(settings_override, monkeypatch):
    settings_override(GROWTH_FOLLOW_ENABLED=True, GROWTH_FOLLOWS_PER_DAY=15, FOLLOWBACK_BIG_PER_DAY=15,
                      FOLLOWBACK_BIG_MIN_FOLLOWERS=1000, FOLLOW_MIN_FOLLOWERS=10000, FOLLOWBACK_SCAN_MINUTES=30)
    now = {"t": datetime.fromisoformat("2026-12-05T12:00:00-05:00")}
    for module in (growth.active_hours, growth_store.active_hours):
        monkeypatch.setattr(module, "now_local", lambda: now["t"])
    monkeypatch.setattr(growth.active_hours, "is_active", lambda *a: True)
    growth._state["scan_at"] = -1e9
    courtesy.clear()
    yield now
    courtesy.clear()


def _page(followers=5000, verified=True, pinned=PINNED):
    return {"handle": "bigaicreator", "followers": followers, "verified": verified, "name": "Big AI Creator",
            "bio": "I make cinematic AI videos", "following": False,
            "pinned": {"url": pinned, "text": "my best clip"} if pinned else {},
            "posts": [{"url": RECENT_OTHER, "text": "lunch with my dog", "liked": False},
                      {"url": RECENT_AI, "text": "new AI video workflow with Grok Imagine", "liked": False}]}


def test_the_write_gate_admits_a_follow_only_for_a_growth_pick(clock, settings_override):
    from src.x import confirmed_write
    from src.x.confirmed_write import WriteOutcome
    from src.guards import action_guard
    settings_override(REPLY_INVITED_ONLY=True, REPLY_REVIEW_ONLY=False)
    rows = lambda: [(action_guard.FOLLOW, "bigaicreator")]
    assert confirmed_write._admit("FOLLOW", WriteOutcome, lambda: "follow", rows, []) == WriteOutcome.REFUSED
    growth_store.add("bigaicreator", "engaged", 5000, OURS)
    assert confirmed_write._admit("FOLLOW", WriteOutcome, lambda: "follow", rows, []) is None
    settings_override(GROWTH_FOLLOW_ENABLED=False)
    assert confirmed_write._admit("FOLLOW", WriteOutcome, lambda: "follow", rows, []) == WriteOutcome.REFUSED


def test_the_write_gate_admits_a_like_only_on_a_courtesy_post(clock, settings_override):
    from src.x import confirmed_write
    from src.x.confirmed_write import WriteOutcome
    from src.guards import action_guard
    settings_override(REPLY_INVITED_ONLY=True, REPLY_REVIEW_ONLY=False)
    rows = lambda: [(action_guard.LIKE, PINNED)]
    assert confirmed_write._admit("LIKE", WriteOutcome, lambda: "like", rows, []) == WriteOutcome.REFUSED
    courtesy.allow(PINNED, ("like",))
    assert confirmed_write._admit("LIKE", WriteOutcome, lambda: "like", rows, []) is None
    assert action_guard.can_post(action_guard.LIKE, target=PINNED)[0]
    assert not courtesy.allowed(PINNED, "reply")


def test_a_pick_is_its_own_relation_and_an_engaged_account_needs_no_ai_bio(clock):
    assert follow_policy.relation("bigaicreator") is follow_policy.Relation.STRANGER
    growth_store.add("bigaicreator", "engaged", 5000, OURS)
    assert follow_policy.relation("bigaicreator") is follow_policy.Relation.PICK
    assert follow_policy._engaged_decision(5000, "dad, runner, coffee", "Sam")[0]
    assert not follow_policy._engaged_decision(500, "dad, runner, coffee", "Sam")[0]
    assert not follow_policy._engaged_decision(5000, "bitcoin trader, crypto signals", "Sam")[0]


def test_another_post_is_a_relevant_one_and_an_engaged_account_gets_nothing_else(clock):
    posts = _page()["posts"]
    assert growth._other_post({"reason": "engaged"}, posts) == RECENT_AI
    assert growth._other_post({"reason": "engaged"}, posts[:1]) == ""
    assert growth._other_post({"reason": "pick"}, posts[:1]) == RECENT_OTHER


def test_picks_are_spread_across_the_day_and_mid_size_accounts_come_first(clock, monkeypatch):
    from src.guards import reply_selection
    rows = [{"handle": "giant", "followers": 30_000_000, "bio": "AI researcher"},
            {"handle": "midsize", "followers": 80_000, "bio": "AI video artist"},
            {"handle": "small", "followers": 3_000, "bio": "AI video artist"},
            {"handle": "offtopic", "followers": 90_000, "bio": "I sell shoes"}]
    monkeypatch.setattr(reply_selection, "known_profiles", lambda: rows)
    monkeypatch.setattr(follow_policy, "followed", lambda: set())
    assert growth._pick_candidate(clock["t"]) == "midsize"
    clock["t"] = datetime.fromisoformat("2026-12-05T06:30:00-05:00")
    assert growth._pick_candidate(clock["t"]) == ""
    clock["t"] = datetime.fromisoformat("2026-12-05T08:00:00-05:00")
    growth_store.add("someone", "pick", 50_000)
    growth_store.add("someone_else", "pick", 50_000)
    assert growth._pick_candidate(clock["t"]) == ""  # two picks by 08:00 already meet the even spread


def test_an_engaged_big_account_is_followed_liked_and_answered(clock, monkeypatch):
    from src.guards import creative_store
    from src.x import growth_pages, reply_metrics
    monkeypatch.setattr(creative_store, "recent", lambda kind="", limit=0: [{"kind": "faceswap", "url": OURS}])
    monkeypatch.setattr(reply_metrics, "last_own_posts", lambda *a: [])
    monkeypatch.setattr(growth_pages, "engagers", lambda url, which="likes", **k:
                        [{"handle": "bigaicreator", "verified": True, "following": False}] if which == "likes" else [])
    monkeypatch.setattr(growth_pages, "profile", lambda handle: _page())
    monkeypatch.setattr(follow_policy, "followed", lambda: set())
    done = []
    monkeypatch.setattr(twitter_client, "follow_account", lambda h: done.append(("follow", h)) or twitter_client.FollowOutcome.FOLLOWED)
    def like(url):
        assert courtesy.allowed(url, "like")
        done.append(("like", url))
        return twitter_client.LikeOutcome.LIKED
    monkeypatch.setattr(twitter_client, "like_courtesy_post", like)
    monkeypatch.setattr(twitter_client, "read_reply_source", lambda url: {"text": "my best clip", "likes": 900})
    def run(job, candidates, cycle, max_generations=0):
        assert courtesy.allowed(candidates[0].url, "reply") and candidates[0].source == "GROWTH/bigaicreator"
        done.append(("reply", candidates[0].url))
        return 1
    monkeypatch.setattr(growth.reply_pipeline, "run", run)
    assert growth.run_growth_cycle() == 1
    assert done == [("follow", "bigaicreator"), ("like", PINNED), ("reply", PINNED), ("like", RECENT_AI)]
    row = growth_store.picks()["bigaicreator"]
    assert row["reason"] == "engaged" and row["done"]["pinned_reply"] == "shipped"
    assert growth._unfinished() == ""


def test_a_follow_held_by_the_spacing_is_resumed_later(clock, monkeypatch):
    outcomes = [twitter_client.FollowOutcome.TOO_SOON, twitter_client.FollowOutcome.FOLLOWED]
    monkeypatch.setattr(twitter_client, "follow_account", lambda h: outcomes.pop(0))
    monkeypatch.setattr(twitter_client, "like_courtesy_post", lambda url: twitter_client.LikeOutcome.LIKED)
    monkeypatch.setattr(twitter_client, "read_reply_source", lambda url: {})
    growth_store.add("bigaicreator", "pick", 50_000)
    growth_store.note("bigaicreator", pinned=PINNED, other=RECENT_AI)
    assert growth.run_growth_cycle() == 0
    assert growth._unfinished() == "bigaicreator"
    assert growth.run_growth_cycle() == 1
    assert growth_store.picks()["bigaicreator"]["done"]["follow"] == "followed"


def test_a_refused_follow_gets_no_like_or_reply(clock, monkeypatch):
    monkeypatch.setattr(twitter_client, "follow_account", lambda h: twitter_client.FollowOutcome.QUALITY_REJECTED)
    monkeypatch.setattr(twitter_client, "like_courtesy_post", lambda url: pytest.fail("liked a refused account"))
    growth_store.add("bigaicreator", "pick", 50_000)
    growth_store.note("bigaicreator", pinned=PINNED, other=RECENT_AI)
    assert growth.work_on("bigaicreator")
    assert set(growth_store.picks()["bigaicreator"]["done"].values()) == {"quality_rejected", "skipped: not followed"}


def test_a_pinned_post_may_be_old_and_its_author_answered_twice_a_day(clock, settings_override, monkeypatch):
    from src.guards import reply_budget, reply_selection
    from src.core import coach_picks
    settings_override(REPLY_INVITED_ONLY=True)
    old = "https://x.com/bigaicreator/status/1800000000000000001"
    monkeypatch.setattr(reply_selection, "freshness_refusal", lambda url: "")
    assert "older than 24 hours" in reply_selection.basic_refusal(old, "my best clip ever")
    courtesy.allow(old)
    assert "older than 24 hours" not in reply_selection.basic_refusal(old, "my best clip ever")
    monkeypatch.setattr(reply_budget, "used_today", lambda author="": 1 if author else 0)
    monkeypatch.setattr(reply_budget, "ceiling", lambda: 1400)
    other = "https://x.com/bigaicreator/status/2129000000000000009"
    assert "already received a Reply" in reply_budget.refusal(other)
    assert reply_budget.refusal(old) == ""
    coach_picks.pick(other)
    assert reply_budget.refusal(other) == ""
    coach_picks.clear()


QUOTE = "https://x.com/smallfan/status/2129300000000000077"


def test_the_growth_jobs_declare_a_reply_call_so_the_pipeline_drafts_instead_of_raising(clock, monkeypatch):
    """2026-12-05: with reply_call=None, reply_pipeline.run raised "a job without a ReplyCall needs
    candidates that carry their reply" on every pinned-post Reply."""
    from src.replies import reply_pipeline
    from src.guards.reply_admission import Refusal, Verdict
    monkeypatch.setattr(reply_pipeline, "_parent_verdict", lambda job, c: Verdict(Refusal.ALREADY_REPLIED, "test"))
    for job in (growth.JOB, growth.QUOTES_JOB):
        assert job.reply_call is not None
        candidate = reply_pipeline.Candidate(PINNED, "my best clip", "GROWTH/bigaicreator", note="pinned")
        assert reply_pipeline.run(job, [candidate], reply_pipeline.Cycle(), max_generations=1) == 0


def test_a_courtesy_reply_has_no_like_floor_at_admission_or_at_the_click(clock, settings_override, monkeypatch):
    from src.replies import reply_pipeline
    from src.guards import reply_selection
    from src.guards.reply_admission import Verdict
    settings_override(REPLY_CURATED_MODE=True, REPLY_BROAD_DISCOVERY=True)
    monkeypatch.setattr(reply_pipeline, "judge_parent", lambda *a, **k: Verdict(None, author="smallfan"))
    monkeypatch.setattr(reply_selection, "topic_allowed", lambda url, text: True)
    candidate = reply_pipeline.Candidate(QUOTE, "this clip is wild", "QUOTES/smallfan", likes=0)
    assert not reply_pipeline._parent_verdict(growth.QUOTES_JOB, candidate)
    monkeypatch.setattr(twitter_client, "_page_posts", lambda *a: {"url": QUOTE, "likes": 0})
    assert not twitter_client._reply_engagement_ok(QUOTE)
    courtesy.allow(QUOTE)
    assert reply_pipeline._parent_verdict(growth.QUOTES_JOB, candidate)
    assert twitter_client._reply_engagement_ok(QUOTE)


def test_a_quote_of_our_post_is_liked_and_answered_once_with_its_context(clock, settings_override, monkeypatch):
    """Operator, 2026-12-05: "please reply to people quote retweeting my bangers and like it bro"."""
    from src.guards import creative_store
    from src.x import growth_pages, reply_metrics
    settings_override(QUOTE_THANKS_ENABLED=True, QUOTE_THANKS_PER_CYCLE=3, QUOTE_SCAN_MINUTES=20)
    monkeypatch.setattr(creative_store, "recent", lambda kind="", limit=0: [{"kind": "imagine", "url": OURS,
                                                                               "caption": "He brought his own pack 😂"}])
    monkeypatch.setattr(reply_metrics, "last_own_posts", lambda *a: [])
    reads = []
    monkeypatch.setattr(growth_pages, "quotes", lambda url, **k: reads.append(url) or [
        {"url": QUOTE, "text": "this clip is wild 😭", "liked": False},
        {"url": OURS, "text": "ours", "liked": False}])
    done = []
    monkeypatch.setattr(twitter_client, "like_courtesy_post", lambda url: done.append(("like", url)) or twitter_client.LikeOutcome.LIKED)
    monkeypatch.setattr(twitter_client, "read_reply_source", lambda url: {"text": "this clip is wild 😭", "likes": 0})
    def run(job, candidates, cycle, max_generations=0):
        c = candidates[0]
        assert job is growth.QUOTES_JOB and courtesy.allowed(c.url, "reply")
        assert "QUOTES OUR OWN post" in c.note and "He brought his own pack" in c.note
        done.append(("reply", c.url))
        return 1
    monkeypatch.setattr(growth.reply_pipeline, "run", run)
    assert growth.run_quotes_cycle() == 1
    assert reads == [OURS] and done == [("like", QUOTE), ("reply", QUOTE)]
    assert growth_store.quotes()[QUOTE]["done"] == {"like": "liked", "reply": "shipped"}
    assert growth.run_quotes_cycle() == 0 and reads == [OURS]  # the list waits QUOTE_SCAN_MINUTES; nothing twice


def test_a_quote_reply_held_back_is_tried_again_without_a_second_like(clock, settings_override, monkeypatch):
    settings_override(QUOTE_THANKS_ENABLED=True, QUOTE_THANKS_PER_CYCLE=3)
    growth_store.add_quote(QUOTE, OURS, "wild")
    growth_store.mark_quote(QUOTE, "like", "liked")
    monkeypatch.setattr(growth, "_quote_posts", lambda now: [])
    monkeypatch.setattr(twitter_client, "like_courtesy_post", lambda url: pytest.fail("liked twice"))
    monkeypatch.setattr(twitter_client, "read_reply_source", lambda url: {"text": "wild", "likes": 0})
    monkeypatch.setattr(growth.reply_pipeline, "run", lambda job, c, cycle, max_generations=0: 1)
    assert growth.run_quotes_cycle() == 1
    assert growth_store.quotes_pending() == []
