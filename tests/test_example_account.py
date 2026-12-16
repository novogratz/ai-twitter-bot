"""Cross-cutting: an Account on another domain runs on the same engine (#208).

accounts/example/ is a fictitious home vegetable gardener, with no Relation:
`main.py --dry-run` with BOT_ACCOUNT=example lists its jobs and its ceilings,
without a browser or a model, and its state is state/example/. The dry run of
theaishrink keeps the jobs and ceilings it had before the refactor of #187,
frozen below from commit 9748c36d.
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

import pytest

from src.core import account, settings, state_store

ROOT = Path(__file__).resolve().parent.parent

# `main.py --dry-run` at 9748c36d, before #187, with no .env: every key it
# printed. Since then the dry run adds the keys of NEW_KEYS.
PRE_187 = {
    "timezone": "America/Toronto",
    "active": "04:30–00:00",
    "min_target_posts": 3,
    "target_posts": 6,
    "max_profile_posts": 8,
    "replies": "unlimited",
    "quotes": 0,
    "reposts": 0,
    "slots": [
        ["05:00", "Priority: the AI update worth understanding this morning"],
        ["07:15", "A useful AI workflow with a concrete first step"],
        ["09:30", "Priority: an AI article or model update with a sharp consequence"],
        ["10:00", "Trending: the AI topic X is talking about right now, told from a trusted source"],
        ["11:45", "An AI concept explained through a clear example"],
        ["13:00", "Trending: the AI topic X is talking about right now, told from a trusted source"],
        ["14:00", "A model or tool update and what changes for its users"],
        ["15:00", "Trending: the AI topic X is talking about right now, told from a trusted source"],
        ["16:15", "Priority: an evidence-backed take on an AI tradeoff"],
        ["18:30", "A practical AI idea worth saving or sharing"],
        ["20:45", "Optional: an exceptional fresh AI update or unusually useful source"],
    ],
    "trend_slots": ["10:00", "13:00", "15:00"],
    "startup_post": "every start in waking hours, restarts included",
    "jobs": [
        "editorial_job", "direct_reply_job", "feed_sweep_job", "reply_report_job", "early_bird_job", "replyback_job",
        "debate_job", "mega_watch_job", "babysit_job", "notify_job", "engage_job", "followback_job",
        "follow_engagers_job", "like_job", "pin_job", "session_refresh_job", "follower_tracker_job",
        "reach_report_job", "tab_trim_job",
    ],
}
# The values the code at 9748c36d used with no .env, for each setting that
# has a bound today: its os.environ.get defaults and config constants.
PRE_187_BOUNDED = {
    "MAX_ORIGINALS_PER_DAY": 8, "MIN_SECONDS_BETWEEN_POSTS": 1200, "POST_JITTER_SECONDS": 0,
    "MIN_SECONDS_BETWEEN_REPLIES": 8, "REPLY_JITTER_SECONDS": 7, "FOLLOW_TOTAL_CAP": 300,
    "MAX_FOLLOWS_PER_DAY": 20, "BAN_SHORT_TERM_PRICE_TARGETS": True,
    "DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY": 4, "DUP_JACCARD_THRESHOLD": 0.45,
    "DUP_CONTAINMENT_THRESHOLD": 0.6, "DUP_SHARED_BIGRAMS": 3, "DUP_TOPIC_WINDOW_HOURS": 24.0,
    "DUP_TOPIC_SHARED_WORDS": 3, "DUP_TEXT_WINDOW_HOURS": 48.0, "REPLY_MIN_CHARS": 25,
    "LIKE_BOT_PER_CYCLE": 10, "LIKE_BOT_DAILY_CAP": 500, "FOLLOWBACK_CAP": 8,
    "FOLLOW_ENGAGERS_PER_DAY": 10, "FOLLOW_ENGAGERS_PER_CYCLE": 2,
}
# #189 lists the providers and fallbacks it cannot run, #201 the bounded
# settings and the values brought back to a bound.
NEW_KEYS = {"unknown_llm_providers", "ignored_llm_fallbacks", "bounded_settings", "settings_warnings",
            "auto_engage_handles", "reply_excluded_handles", "advisory_reply_targets", "editorial_route", "startup_interactions_held", "news",
            "startup_publications", "reply_min_likes", "self_reposts", "profile_budget_note", "skip_sleep_night_date", "awake_72h_start", "meme_reposts", "reply_all_day"}
WATCH_BOUNDS = {"PRIORITY_WATCH_NOTIFICATIONS": False, "MEME_REPOST_ENABLED": False,
                "MEME_REPOST_DAILY_CAP": 2, "MEME_REPOST_MIN_LIKES": 0, "MEME_REPOST_MIN_VIEWS": 0,
                "MEME_REPOST_INTERVAL_MINUTES": 30, "PRIORITY_WATCH_INTERVAL_SECONDS": 20, "PRIORITY_WATCH_MAX_AGE_HOURS": 24,
                "PRIORITY_WATCH_SCAN_LIMIT": 20, "PRIORITY_WATCH_MAX_REPLIES": 1,
                "PRIORITY_WATCH_REPLY_WINDOW_SECONDS": 60, "THANKS_PER_CYCLE": 3, "THANKS_MAX_AGE_HOURS": 24, "THANKS_POST_SCAN_MINUTES": 15,
                "THANKS_HOT_MINUTES": 30, "VIDEO_SHARE_DAILY_CAP": 16, "VIDEO_SHARE_MAX_AGE_HOURS": 36,
                "VIDEO_SHARE_MIN_LIKES": 500, "VIDEO_SHARE_SPACING_MINUTES": 10,
                "PRIORITY_WATCH_DISPATCH_SECONDS": 2, "PRIORITY_WATCH_QUEUE_LIMIT": 80,
                "PRIORITY_WATCH_ACTIONS_PER_CYCLE": 4, "PRIORITY_WATCH_REPLY_RETRY_SECONDS": 60,
                "PRIORITY_WATCH_REPLY_RETRY_MAX_SECONDS": 900, "PRIORITY_WATCH_CATCHUP_SCROLLS": 3,
                "PRIORITY_REPOST_MIN_SECONDS": 60, "PRIORITY_QUOTE_DAILY_CAP": 2,
                "PRIORITY_QUOTE_INTERVAL_MINUTES": 240}
CREATIVE_BOUNDS = {"ACTION_GAP_SECONDS": 60, "ACTION_GAP_JITTER_SECONDS": 120, "BANGER_PER_DAY": 10, "BANGER_MIN_GAP_MINUTES": 20, "BANGER_LATE_GRACE_MINUTES": 15, "BANGER_CHECK_MINUTES": 15, "AWAKE_WINDOW_HOURS": 72, "X_SEARCHES_PER_15_MIN": 44, "X_PAGE_LOADS_PER_15_MIN": 85, "CREATIVE_RENDERS_IN_FLIGHT": 1, "CREATIVE_RENDER_CHECK_SECONDS": 150, "CREATIVE_RENDER_TIMEOUT_MINUTES": 50, "QUOTE_SCAN_MINUTES": 20, "QUOTE_THANKS_PER_CYCLE": 3, "GROWTH_FOLLOWS_PER_DAY": 15, "FOLLOWBACK_BIG_PER_DAY": 15, "FOLLOWBACK_BIG_MIN_FOLLOWERS": 1000, "FOLLOWBACK_SCAN_MINUTES": 30, "GROWTH_MINUTES": 10, "CREATIVE_LIFE_PER_DAY": 0, "POST_CLEANUP_HOURS": 16, "POST_CLEANUP_MIN_VIEWS": 1000, "POST_CLEANUP_DAY_HOURS": 3, "POST_CLEANUP_DAY_VIEWS_PER_HOUR": 0, "FACESWAP_PER_DAY": 6, "FACESWAP_IN_FLIGHT": 2, "FACESWAP_STARTS_PER_DAY": 24, "FACESWAP_MIN_RATING": 7, "FACESWAP_LIKENESS_MIN": 0.0, "FACESWAP_LIKENESS_LOST_SECONDS": 1.0, "FACESWAP_FOLLOW_MIN": 0.0, "CREATIVE_MIN_RATING": 6, "CREATIVE_BEST_OF_DAY_MIN": 6, "FACESWAP_MAX_SECONDS": 30, "FACESWAP_REPORT_MINUTES": 30, "CREATIVE_IMAGINE_PER_DAY": 6, "CREATIVE_NEWS_PER_DAY": 4, "CREATIVE_WATCH_PER_DAY": 8,
                   "CREATIVE_MAX_POSTS_PER_DAY": 18, "CREATIVE_MIN_GAP_MINUTES": 40, "CREATIVE_WATCH_GAP_MINUTES": 10,
                   "CREATIVE_IMAGINE_SECONDS": 15, "CREATIVE_WATCH_SECONDS": 10, "CREATIVE_WATCH_MAX_AGE_MINUTES": 45,
                   "COACH_READ_MINUTES": 15, "COACH_REPLIES_PER_REPORT": 8, "COACH_LIKES_PER_RUN": 20,
                   "COACH_EXTRA_POSTS_PER_DAY": 3}
REPLY_STYLE_BOUNDS = {"REPLY_GIF_SHARE": 0.0, "REPLY_MIN_CHARS": 8, "REPLY_MIN_LIKES": 0, "FEED_SWEEP_INTERVAL_MINUTES": 8, "CODEX_MIN_TIMEOUT_SECONDS": 300, "NEWS_MIN_SECONDS_BETWEEN_POSTS": 7200,
                      "REPLY_FOR_YOU_FIRST": False, "DIRECT_REPLY_INTERVAL_MINUTES": 2,
                      "DIRECT_REPLY_MAX_AGE_MINUTES": 7200, "FEED_FOLLOWING_EVERY_CYCLES": 10,
                      "REPLY_WORKLOAD_BOOST_DAYS": 4, "REPLY_WORKLOAD_BOOST_TARGET": 200,
                      "REPLY_CURATED_MODE": False, "REPLY_BROAD_DISCOVERY": False, "REPLY_MIN_FOLLOWERS": 5000, "REPLY_BROAD_MIN_FOLLOWERS": 0, "REPLY_SHORT_MAX_CHARS": 140,
                      "CURATED_WATCH_REPLIES_PER_DAY": 3, "CURATED_WATCH_REPOSTS_PER_DAY": 3,
                      "REPLY_REQUIRE_PARENT_LIKE": False, "REPLY_PARENT_LIKE_SHARE": 1.0,
                      "CURATED_WATCH_REPLY_MIN_SECONDS": 21600, "CURATED_WATCH_REPOST_MIN_SECONDS": 21600,
                      "MAX_REPLIES_PER_DAY": 1400, "REPLY_ALL_DAY": False,
                      "REPLY_REVIEW_ONLY": False, "REPLY_MANUAL_DISCOVERY": False, "REPLY_MANUAL_ORDINARY": False,
                      "REPLY_INVITED_ONLY": False, "REPLY_PUBLIC_REQUESTS": False, "REPLY_REVIEW_DAILY_LIMIT": 20,
                      "REPLY_CANDIDATE_BUFFER_LIMIT": 400, "REPLY_CANDIDATE_BUFFER_TTL_SECONDS": 1800,
                      "REPLY_RECENT_MEMORY_COUNT": 100, "REPLY_PREFERRED_MIN_LIKES": 2,
                      "DIRECT_REPLY_QUERIES_PER_CYCLE": 8, "DIRECT_REPLY_MAX_PER_CYCLE": 3,
                      "DIRECT_REPLY_PRIORITY_QUERIES_PER_CYCLE": 0,
                      "DIRECT_REPLY_CREATOR_QUERIES_PER_CYCLE": 0,
                      "DIRECT_REPLY_LATEST_QUERIES_PER_CYCLE": 4,
                      "REPLY_PRIORITIZE_LARGE_ACCOUNTS": False,
                      "FEED_SWEEP_MAX_REPLIES_PER_CYCLE": 8}


def test_like_repost_watch_keeps_independent_workers_without_a_reply_job(watched_account, monkeypatch, settings_override):
    import main
    from dataclasses import replace
    settings_override(PRIORITY_WATCH_INTERVAL_SECONDS=20)
    profile = replace(account.current(), reply_excluded_handles=("elonmusk",))
    monkeypatch.setattr(account, "current", lambda: profile)
    jobs = {job.id: job for job in main.build_scheduler().get_jobs()}
    assert jobs["priority_watch_job"].executor == "watch"
    assert jobs["priority_actions_job"].executor == "watch_actions"
    assert "priority_reply_job" not in jobs
    assert jobs["priority_watch_job"].trigger.interval.total_seconds() == 20
    assert jobs["priority_actions_job"].trigger.interval.total_seconds() == 2


def test_permitted_watched_authors_still_get_their_independent_reply_worker(monkeypatch):
    import main
    from dataclasses import replace
    profile = replace(account.current(), auto_engage_handles=("elonmusk", "builder"))
    monkeypatch.setattr(account, "current", lambda: profile)
    jobs = {job.id: job for job in main.build_scheduler().get_jobs()}
    assert jobs["priority_reply_job"].executor == "watch_reply"
    assert jobs["priority_reply_job"].trigger.interval.total_seconds() == 2


@pytest.fixture
def dry_run(monkeypatch, tmp_path, unwalled, capsys):
    """`dry_run(environ)`: settings loaded afresh from an empty .env and
    `environ`, then `main.py --dry-run`, its JSON returned. The project
    root is a temporary folder; a model call fails the test."""
    import main
    from src.core import llm_client
    from tests.helpers import FakeAdapter

    shutil.copytree(ROOT / "accounts" / "example", Path(account.ACCOUNTS_DIR) / "example")
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.setattr(state_store, "PROJECT_ROOT", str(project))
    monkeypatch.setattr(state_store, "LEGACY_DIR", str(project))
    monkeypatch.setattr(state_store, "root", unwalled["state_root"])
    calls = []
    monkeypatch.setattr(llm_client, "ADAPTERS", {name: FakeAdapter(name, calls) for name in llm_client.ADAPTERS})
    monkeypatch.setattr(settings, "_values", None)
    monkeypatch.setattr(settings, "_warnings", [])
    monkeypatch.setattr(settings, "_overrides", {})
    env_file = tmp_path / ".env"
    env_file.write_text("")

    def run(environ):
        settings.load(env_file=str(env_file), environ=dict(environ))
        monkeypatch.setattr(sys, "argv", ["main.py", "--dry-run"])
        main.main()
        assert calls == [], "the dry run called a model"
        return json.loads(capsys.readouterr().out)
    run.project = project
    return run


def test_live_account_uses_automatic_broad_replies_and_fast_scoped_elon_actions(dry_run):
    shown = dry_run({})
    assert shown["mode"] == "broad_artist_and_technical"
    assert set(shown["jobs"]) == {"direct_reply_job", "feed_sweep_job", "opt_out_mentions_job", "manual_replies_job", "priority_watch_job", "priority_actions_job", "curated_repost_job", "priority_reply_job", "tab_trim_job"}
    assert shown["manual_review_required"] is False
    assert shown["manual_discovery"] is False
    assert shown["daily_draft_limit"] == shown["draft_session_limit"] == 0
    assert shown["workload_boost"]["active"] is False
    assert shown["draft_sessions"] == []
    assert shown["maximum_replies_per_day"] == shown["planned_daily_total_cap"] == 1400
    assert shown["daily_advisory_target"] == 1200
    assert shown["advisory_reply_targets"] == [1000, 1400]
    assert shown["minimum_followers"] is None and shown["minimum_parent_likes"] == 5
    assert shown["large_account_priority"] is False
    # Operator, 2026-12-04: varied but short and human, two sentences and 160 characters at most.
    assert shown["maximum_reply_characters"] == 160
    assert shown["maximum_reply_words"] == 30 and shown["maximum_reply_sentences"] == 2
    assert shown["maximum_per_author_per_day"] == 1
    assert shown["minimum_seconds_between_replies"] == 25
    assert shown["reply_jitter_seconds"] == 35
    assert shown["reposts"] == 60 and shown["watched_replies"] == 20  # 2026-12-04: every Elon original
    assert shown["confirmed_parent_like_required"] is True
    assert shown["watched_repost_scope"] == "verified new watched-author originals across topics"
    assert shown["watched_reply_limits"] == {"words": 12, "characters": 90}
    assert shown["watched_reply_minimum_seconds"] == 8
    assert shown["watched_repost_minimum_seconds"] == 60
    assert shown["watched_source_deadline_seconds"] == 60
    assert shown["watched_dispatch_seconds"] == 2
    assert shown["watched_discovery_seconds"] == 40
    assert shown["follows"] == shown["originals"] == 0
    assert settings.get("REPLY_ALL_DAY") is False
    assert settings.get("MEME_REPOST_ENABLED") is False
    assert account.current().auto_engage_handles == ("elonmusk", "elonmuskaoc")
    assert account.current().reply_excluded_handles == ()


def test_dry_run_reports_fixed_boost_and_combined_manual_reservation(dry_run, monkeypatch):
    from datetime import datetime
    from tests.helpers import TORONTO, clock
    clock(monkeypatch, datetime(2026, 11, 20, 18, tzinfo=TORONTO))
    shown = dry_run({"REPLY_WORKLOAD_BOOST_START_DATE": "2026-11-20",
                     "REPLY_MANUAL_ORDINARY": "1", "REPLY_MANUAL_DISCOVERY": "1",
                     "CURATED_WATCH_REPLIES_PER_DAY": "3",
                     "MAX_REPLIES_PER_DAY": "80", "REPLY_DAILY_TARGET_MIN": "60", "REPLY_DAILY_TARGET_MAX": "80"})
    assert shown["maximum_replies_per_day"] == shown["planned_daily_total_cap"] == 200
    assert shown["advisory_reply_targets"] == [200, 200]
    assert shown["normal_advisory_reply_targets"] == [60, 80]
    # Three reserved Replies per watched author; two watched authors since 2026-12-07.
    assert shown["daily_draft_limit"] == 194
    assert shown["draft_session_limit"] == 50
    assert shown["remaining_watched_reserve"] == 6
    assert shown["workload_boost"] == {"active": True, "starts_on": "2026-11-20", "expires_on": "2026-11-24"}


def test_the_example_account_lists_its_jobs_and_ceilings(dry_run):
    project = dry_run.project
    # theaishrink's state, unreadable: the example Account never reads it.
    theirs = project / "state" / "theaishrink"
    theirs.mkdir(parents=True)
    (theirs / "action_ledger.json").write_text("not json")

    shown = dry_run({"BOT_ACCOUNT": "example"})

    assert account.current().name == "example"
    assert settings.get("BOT_HANDLE") == "ExampleGardener"
    assert shown["jobs"] == PRE_187["jobs"]
    assert shown["auto_engage_handles"] == [] and shown["reposts"] == 0
    assert shown["trend_slots"] == ["10:00", "15:00"]
    assert [clock for clock, _ in shown["slots"]] == ["06:30", "09:00", "10:00", "12:30", "15:00",
                                                     "17:30", "19:45"]
    assert all("AI" not in angle.split() for _, angle in shown["slots"])
    # Its [limits] lowers the day's ceiling to 4, and the targets under it.
    assert (shown["min_target_posts"], shown["target_posts"], shown["max_profile_posts"]) == (3, 4, 4)
    bounded = {name: bound["value"] for name, bound in shown["bounded_settings"].items()}
    assert bounded == {**PRE_187_BOUNDED, **WATCH_BOUNDS, **REPLY_STYLE_BOUNDS, **CREATIVE_BOUNDS, "MAX_ORIGINALS_PER_DAY": 4, "MAX_FOLLOWS_PER_DAY": 5,
                       "LIKE_BOT_DAILY_CAP": 100, "FEED_SCROLL_PASSES": 8,
                       "FEED_SWEEP_SCAN_LIMIT": 80, "HOURLY_BREAK_MINUTES": 0, "REPLY_DAILY_TARGET_MIN": 0, "REPLY_DAILY_TARGET_MAX": 0}
    assert shown["settings_warnings"] == []
    assert state_store.root() == str(project / "state" / "example")
    assert os.listdir(project / "state") == ["theaishrink"]
    assert os.listdir(theirs) == ["action_ledger.json"]
    assert (theirs / "action_ledger.json").read_text() == "not json"


def test_the_example_account_has_no_relation_and_names_no_real_account(monkeypatch, unwalled):
    monkeypatch.setattr(account, "ACCOUNTS_DIR", unwalled["accounts_dir"])
    monkeypatch.setattr(account, "_loaded", {})
    example = account.load("example")
    assert example.relations.handles == {} and example.relations.default is None
    net = example.network
    assert all(getattr(net, field) == () for field in net.__dataclass_fields__)
    assert example.limits == {"MAX_ORIGINALS_PER_DAY": 4, "MAX_FOLLOWS_PER_DAY": 5,
                              "LIKE_BOT_DAILY_CAP": 100}
    assert example.niche.post.search("Sowing tomato seedlings in the greenhouse")
    assert not example.niche.post.search("OpenAI shipped a new reasoning model")
    assert not example.relevance.topic.search("OpenAI shipped a new reasoning model")


def test_the_example_operator_files_read(monkeypatch, settings_override):
    from src.guards import follow_policy, respect_list

    monkeypatch.setattr(account, "_loaded", {})
    shutil.copytree(ROOT / "accounts" / "example", Path(account.ACCOUNTS_DIR) / "example")
    settings_override(BOT_ACCOUNT="example")
    assert account.current().name == "example"
    assert respect_list.RESPECT.read() == {"handles": {}}
    wl = follow_policy.load_whitelist()
    assert wl["all"] == set()
    for name in ("whitelist.json", "respect_list.json", "following_baseline.json"):
        json.loads((ROOT / "accounts" / "example" / name).read_text())


def test_the_example_ceiling_holds_at_runtime(monkeypatch, settings_override):
    """The dry run's ceiling is the one the editorial job enforces."""
    from src.core import config
    from src.editorial import editorial_bot
    from src.guards import action_guard

    monkeypatch.setattr(account, "_loaded", {})
    shutil.copytree(ROOT / "accounts" / "example", Path(account.ACCOUNTS_DIR) / "example")
    settings_override(BOT_ACCOUNT="example", MAX_ORIGINALS_PER_DAY=4)
    monkeypatch.setattr(action_guard, "profile_count_today", lambda: 0)
    assert config.posts_ceiling() == 4 and config.post_targets() == (3, 4)
    now = editorial_bot._local()
    state = {"date": now.date().isoformat(), "published": [],
             "slots": {clock: "published" for clock in ("06:30", "09:00", "10:00", "12:30")}}
    assert editorial_bot._pending_refusal(state, now) == (
        "daily ceiling reached with pending submissions (4/4)")


def _words(text):
    return set(re.findall(r"\w+", text))


def test_the_example_prompts_name_its_domain(monkeypatch, settings_override):
    """The prompts and the trending searches take the Account's domain: the
    gardener's Originals, review, Trending posts and Replies never say AI."""
    from types import SimpleNamespace
    from src.core import llm_client
    from src.editorial import editorial_bot, trending
    from src.replies import direct_reply, reply_generator
    from src.x import scraper

    monkeypatch.setattr(account, "_loaded", {})
    shutil.copytree(ROOT / "accounts" / "example", Path(account.ACCOUNTS_DIR) / "example")
    settings_override(BOT_ACCOUNT="example")
    prompts = []
    monkeypatch.setattr(editorial_bot, "_json_call",
                        lambda prompt, label, profile: prompts.append(prompt) or {"reason": "no"})
    monkeypatch.setattr(reply_generator, "run_llm", lambda prompt, model, **kw: prompts.append(prompt) or
                        SimpleNamespace(status=llm_client.LLMStatus.ANSWERED, returncode=0,
                                        stdout="SKIP", stderr="", provider="p", model="m"))
    body = "Mulch keeps the soil moist through a dry summer week in the vegetable patch. " * 6
    source = dict(id="0", title="Mulch", url="https://www.rhs.org.uk/mulch", publisher="RHS",
                  published_at="", kind="news", body=body)
    posts = [dict(text="Sowing tomato seedlings", likes=90, views=900, age_minutes=30,
                  likes_per_minute=3.0)] * 3
    trend = next(slot for slot in editorial_bot.slots() if slot.trend)
    editorial_bot.draft_post(trend, [source], [], "", posts)
    draft = dict(source_id="0", text="Mulch keeps the soil moist through a dry week, so lay it "
                 "after rain and water less often in the vegetable patch.",
                 angle="a", takeaway="t", evidence_ids=["0"])
    editorial_bot.review_draft(draft, [source], [], trending=posts)
    reply_generator.generate(direct_reply.reply_call("someone"), author="someone",
                             text="My raised bed tomatoes split after the rain")
    assert len(prompts) == 3
    draft_prompt, review_prompt, reply_prompt = prompts
    assert "Write ONE original gardening post" in draft_prompt
    assert "fastest-rising gardening posts" in draft_prompt
    assert "strict independent gardening editor" in review_prompt
    assert "stable gardening knowledge" in reply_prompt
    assert all("AI" not in _words(prompt) for prompt in prompts)

    queries = []
    monkeypatch.setattr(scraper, "scrape_x_search", lambda query, **kw: queries.append(query) or [])
    trending.collect_trending_posts(trend)
    assert queries == list(account.current().searches.trending)
    assert all("AI" not in _words(query) for query in queries)
