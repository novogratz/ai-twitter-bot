"""Operator, 2026-11-25: one short thank-you to each person who comments on our posts."""
from dataclasses import replace

import pytest

from src.core import account
from src.guards import content_guard, reply_admission, replied_store
from src.replies import commenter_thanks, reply_generator
from src.x import twitter_client
from src.x.confirmed_write import WriteOutcome

COMMENT = "https://x.com/fan/status/2125590588900921732"


@pytest.fixture
def thanking(monkeypatch, settings_override, open_topic_account):
    settings_override(DRY_RUN=False, HOURLY_BREAK_MINUTES=0)
    profile = replace(open_topic_account, thank_commenters=True, thanks_style="Nice, sharp, sweet.")
    monkeypatch.setattr(account, "current", lambda: profile)
    monkeypatch.setattr(reply_admission.active_hours, "may_reply", lambda: True)
    return profile


def test_account_must_opt_in_and_never_answers_itself_or_a_blocked_author(thanking, monkeypatch):
    assert reply_admission.judge_comment(COMMENT)
    own = "https://x.com/" + next(iter(account.own_handles())) + "/status/2125590588900921732"
    assert reply_admission.judge_comment(own).refusal is reply_admission.Refusal.OWN_POST
    monkeypatch.setattr(account, "current", lambda: replace(thanking, thank_commenters=False))
    assert reply_admission.judge_comment(COMMENT).refusal is reply_admission.Refusal.CONVERSATION


@pytest.mark.parametrize("text,ok", [("Thanks 🙏", True), ("Trying to keep it fun 😎", True), ("He never saw it coming 😂", True),
    ("Thanks so much, follow me at https://x.com/me", False), ("Thanks @fan", False), ("#thanks", False),
    ("Merci beaucoup pour ce commentaire, c'est vraiment gentil de ta part", False),
    ("word " * 13, False), ("", False)])
def test_thank_you_text_is_short_plain_and_english(thanking, text, ok):
    assert bool(reply_admission.judge_thanks(COMMENT, text)) is ok


def test_the_same_line_never_goes_out_twice_in_a_row(thanking):
    assert not reply_admission.judge_thanks(COMMENT, "Thanks 🙏", recent=("thanks!", "Glad you liked it 😎"))
    assert reply_admission.judge_thanks(COMMENT, "Thanks 🙏", recent=("a", "b", "c", "Thanks 🙏"))


def test_short_reaction_allowance_is_for_its_caller_only(thanking):
    assert not content_guard.validate("Thanks 🙏", kind="reply")[0]
    assert content_guard.validate("Thanks 🙏", kind="reply", short_reaction=True)[0]
    assert not content_guard.validate("Thanks 🙏", kind="reply", short_title=True)[0]


def test_one_thanks_per_comment_for_ever(thanking):
    assert replied_store.claim(COMMENT)
    assert reply_admission.judge_comment(COMMENT).refusal is reply_admission.Refusal.ALREADY_REPLIED


def _cycle(monkeypatch, pages, outcome=WriteOutcome.SHIPPED, text="Glad you liked it 😎"):
    sent = []
    commenter_thanks._done.clear(); commenter_thanks._reads.clear()
    monkeypatch.setattr(commenter_thanks, "_last_cycle", 0.0)
    monkeypatch.setattr(commenter_thanks, "hot", lambda now=None: False)
    monkeypatch.setattr(commenter_thanks.time, "monotonic", lambda: 10_000.0)
    monkeypatch.setattr(commenter_thanks, "require_active", lambda: None)
    monkeypatch.setattr(commenter_thanks.x_urls, "age", lambda url, *a: __import__("datetime").timedelta(minutes=5))
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_mentions", lambda max_tweets=30: [{"url": url} for url in pages])
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_x_search", lambda *a, **k: [])
    commenter_thanks._POSTS.update(urls=[], at=0.0)
    commenter_thanks._QUIET.clear()
    monkeypatch.setattr(commenter_thanks.twitter_client, "read_comment", lambda url: pages[url])
    monkeypatch.setattr(commenter_thanks.reply_generator, "generate", lambda call, **k: reply_generator.Generation(
        reply_generator.Outcome.WRITTEN, "en", text, provider="grok", model="m"))
    monkeypatch.setattr(commenter_thanks.twitter_client, "thank_commenter",
                        lambda url, reply, **k: sent.append((url, reply, k["expected_text"])) or outcome)
    monkeypatch.setattr(commenter_thanks.engagement_log, "log_reply", lambda *a, **k: None)
    monkeypatch.setattr(commenter_thanks, "recent", lambda limit=6: ())
    return sent


def test_cycle_thanks_real_comments_and_leaves_plain_mentions_and_answered_threads(thanking, monkeypatch):
    other = "https://x.com/someone/status/2125590588900921733"
    answered = "https://x.com/third/status/2125590588900921734"
    pages = {COMMENT: {"url": COMMENT, "text": "OMG cool!", "parent_text": "Jensen duet era"},
             other: {}, answered: {"already_replied": True}}
    sent = _cycle(monkeypatch, pages)
    assert commenter_thanks.run_thanks_cycle() == 1
    assert sent == [(COMMENT, "Glad you liked it 😎", "OMG cool!")]
    assert commenter_thanks.run_thanks_cycle() == 0      # the three-minute pace: nothing is read again yet


def test_a_refused_send_is_tried_again_and_an_uncertain_one_never(thanking, monkeypatch):
    pages = {COMMENT: {"url": COMMENT, "text": "OMG cool!", "parent_text": "post"}}
    _cycle(monkeypatch, pages, outcome=WriteOutcome.REFUSED)
    commenter_thanks.run_thanks_cycle()
    assert COMMENT not in commenter_thanks._done
    _cycle(monkeypatch, pages, outcome=WriteOutcome.UNCONFIRMED)
    commenter_thanks.run_thanks_cycle()
    assert COMMENT in commenter_thanks._done


def test_first_half_hour_after_a_post_reads_every_minute_and_answers_everyone(thanking, monkeypatch):
    pages = {f"https://x.com/fan{i}/status/21255905889009217{i:02d}": {"text": "love it", "parent_text": "post"} for i in range(8)}
    sent = _cycle(monkeypatch, pages)
    monkeypatch.setattr(commenter_thanks, "hot", lambda now=None: True)
    assert commenter_thanks.run_thanks_cycle() == 8 and len(sent) == 8
    monkeypatch.setattr(commenter_thanks, "_last_cycle", 10_000.0)
    assert commenter_thanks.run_thanks_cycle() == 0      # hot: the pass runs again at once, all already done


def test_comment_script_requires_our_post_directly_above_and_one_own_turn():
    import inspect
    source = inspect.getsource(twitter_client._comment_page)
    # Operator, 2026-11-25: only the first reply under a thread we started; never a reply to our reply.
    for rule in ("parent_not_ours", "not_first_level", "parent_is_a_reply", "already_replied", "comment_text", "copy_author"):
        assert rule in source


def test_live_account_thanks_commenters_and_scheduler_runs_the_job(monkeypatch):
    import tomllib
    from pathlib import Path
    raw = tomllib.loads(Path("accounts/theaishrink/account.toml").read_text())
    assert raw["thank_commenters"] is True and "Thanks" in raw["thanks_style"]


def test_reservation_does_not_apply_ordinary_reply_text_rules_to_a_thank_you(thanking, settings_override):
    # 2026-11-25, first live send: "hearts belong to artist reactions" refused "Glad you liked it 💙".
    from src.guards import reply_budget
    settings_override(REPLY_CURATED_MODE=True, REPLY_BROAD_DISCOVERY=True)
    other = COMMENT[:-1] + "9"
    assert "heart" in reply_budget.begin(other, "Glad you liked it 💙")
    assert reply_budget.begin(COMMENT, "Glad you liked it 💙", thanks=True) == ""


def test_fast_pace_reads_the_real_video_history_with_an_aware_time(thanking, monkeypatch):
    # 2026-11-25: a float was passed where the history wants an aware datetime; the fast pace never started.
    from datetime import datetime
    from src.video import config as video_config
    now = datetime.fromisoformat("2026-11-25T12:10:00-05:00")
    seen = []
    monkeypatch.setattr(video_config, "legacy_usage", lambda at: seen.append(at) or (1, at.timestamp() - 600))
    assert commenter_thanks.hot(now) and seen[0].tzinfo is not None
    monkeypatch.setattr(video_config, "legacy_usage", lambda at: (1, at.timestamp() - 3600))
    assert not commenter_thanks.hot(now)


def test_a_follow_up_to_our_reply_is_hearted_never_answered(thanking, monkeypatch, settings_override):
    """Operator, 2026-12-04: "we reply on their reply then if they reply we just heart it"."""
    settings_override(THANKS_HEART_FOLLOW_UPS=True)
    follow_up = "https://x.com/fan2/status/2125590588900921799"
    pages = {COMMENT: {"url": COMMENT, "text": "OMG cool!", "parent_text": "Jensen duet era"},
             follow_up: {"follow_up": True}}
    sent = _cycle(monkeypatch, pages)
    hearted = []
    monkeypatch.setattr(commenter_thanks.twitter_client, "heart_follow_up",
                        lambda url: hearted.append(url) or twitter_client.LikeOutcome.LIKED)
    assert commenter_thanks.run_thanks_cycle() == 1
    assert [row[0] for row in sent] == [COMMENT] and hearted == [follow_up]


def test_a_follow_up_is_left_alone_when_hearts_are_off(thanking, monkeypatch, settings_override):
    settings_override(THANKS_HEART_FOLLOW_UPS=False)
    follow_up = "https://x.com/fan2/status/2125590588900921799"
    sent = _cycle(monkeypatch, {follow_up: {"follow_up": True}})
    monkeypatch.setattr(commenter_thanks.twitter_client, "heart_follow_up", lambda url: pytest.fail("no heart"))
    assert commenter_thanks.run_thanks_cycle() == 0 and not sent


def test_a_comment_page_read_before_our_post_is_drawn_is_read_again(monkeypatch):
    """2026-12-05: every comment on our best post of the night was refused 'comment_position'
    because X had not drawn our post above the comment yet."""
    reads = iter([{"parent_not_drawn": True}, {"parent_not_drawn": True}, {"url": "https://x.com/a/status/2"}])
    monkeypatch.setattr(twitter_client, "_comment_page", lambda url, **k: next(reads))
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    assert twitter_client._comment_target("https://x.com/a/status/2") == {"url": "https://x.com/a/status/2"}


def test_a_comment_answer_waits_for_the_next_reply_slot_ahead_of_ordinary_replies(thanking, monkeypatch):
    """Operator, 2026-12-05: "there are so many replies on my posts that are not answered by bot like
    literally the top post": a thank-you gave up "too soon after the last Reply" whenever an ordinary
    Reply had taken the slot. It now waits in the send queue at the watched-author priority."""
    from contextlib import contextmanager
    from src.core import work_priority
    from src.replies import reply_pipeline
    slots = []

    @contextmanager
    def slot(label, url, priority=work_priority.WATCH):
        slots.append((label, url, priority))
        yield
    monkeypatch.setattr(reply_pipeline, "reply_slot", slot)
    pages = {COMMENT: {"url": COMMENT, "text": "OMG cool!", "parent_text": "Jensen duet era"}}
    sent = _cycle(monkeypatch, pages)
    assert commenter_thanks.run_thanks_cycle() == 1 and sent
    assert slots == [("THANKS", COMMENT, work_priority.WATCH)]
    assert work_priority.WATCH < work_priority.REPLY


def test_the_reply_slot_waits_out_the_spacing_inside_the_send_turn(monkeypatch):
    from src.core import work_priority
    from src.replies import reply_pipeline
    order = []
    monkeypatch.setattr(reply_pipeline, "require_active", lambda: None)
    monkeypatch.setattr(reply_pipeline, "_wait_out_reply_spacing", lambda label, url="": order.append(("wait", label, url)))
    with reply_pipeline.reply_slot("THANKS", COMMENT):
        order.append(("send", work_priority.current_priority(), reply_pipeline._SEND_LOCK.owned()))
    assert order == [("wait", "THANKS", COMMENT), ("send", work_priority.WATCH, True)]
    assert not reply_pipeline._SEND_LOCK.owned()


POST = "https://x.com/thesimaximalist/status/2129066796330426854"


def test_replies_under_our_most_commented_post_are_answered_before_the_mentions_tab(thanking, monkeypatch, settings_override):
    """Operator, 2026-12-05: "there are so many replies on my posts that are not answered by bot like literally
    the top post that is close to 200k today": the mentions tab is flooded by answers to our Replies elsewhere."""
    under = [f"https://x.com/fan{i}/status/21290667963304268{i:02d}" for i in range(2)]
    mention = "https://x.com/other/status/2129066796330426899"
    pages = {url: {"text": "so good", "parent_text": "post"} for url in under + [mention]}
    sent = _cycle(monkeypatch, pages)
    searched, listed = [], []
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_x_search", lambda query, **k: searched.append(query) or [
        {"url": "https://x.com/thesimaximalist/status/2129066796330426800", "replies": 4},
        {"url": POST, "replies": 212},
        {"url": "https://x.com/someone/status/2129066796330426801", "replies": 90}])
    monkeypatch.setattr(commenter_thanks.growth_pages, "comments", lambda post: listed.append(post) or (under if post == POST else []))
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_mentions", lambda max_tweets=30: [{"url": mention}])
    assert commenter_thanks.run_thanks_cycle() == 3
    assert [url for url, *_ in sent] == under + [mention]
    assert "from:thesimaximalist" in searched[0] and "min_replies:" in searched[0] and "-filter:replies" in searched[0]
    assert listed[0] == POST and len(listed) == 2                       # most commented first, two posts a pass
    assert "someone" not in " ".join(listed)                             # never another account's post
    monkeypatch.setattr(commenter_thanks, "_last_cycle", 0.0)
    commenter_thanks.run_thanks_cycle()
    assert len(searched) == 1 and len(listed) == 2                       # search kept half an hour, lists read every 15 min


def test_a_search_x_refuses_keeps_the_last_list_and_is_tried_again(monkeypatch, settings_override):
    """2026-12-12, 05:01 and 05:33: X's search limit refused the search for our commented posts and its empty answer
    was kept half an hour as "0 post(s) of ours with comments": no comment under our posts was read for two hours."""
    from src.x import search_budget
    clock = [10_000.0]
    monkeypatch.setattr(commenter_thanks.time, "monotonic", lambda: clock[0])
    commenter_thanks._POSTS.update(urls=[POST], at=clock[0])
    searched = []
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_x_search", lambda query, **k: searched.append(query) or [])
    clock[0] += commenter_thanks._POSTS_SECONDS + 1
    waits = ["33 of 44 searches used in the last 15 minutes"]
    purposes = []
    monkeypatch.setattr(search_budget, "refusal", lambda cost=1: purposes.append(search_budget.replying()) or waits[0])
    assert commenter_thanks.commented_posts() == [POST] and searched == []      # refused: the last list is kept
    assert purposes == [True]                                                     # and it waits as a Reply search
    waits[0] = ""
    assert commenter_thanks.commented_posts() == [POST] and len(searched) == 1  # tried at the next pass; an empty
    assert commenter_thanks._POSTS["at"] < clock[0]                              # answer is not kept for half an hour
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_x_search", lambda query, **k: [{"url": POST, "replies": 9}])
    assert commenter_thanks.commented_posts() == [POST] and commenter_thanks._POSTS["at"] == clock[0]


def test_the_mentions_tab_is_not_read_when_our_posts_fill_the_pass(thanking, monkeypatch, settings_override):
    settings_override(THANKS_PER_CYCLE=1)
    under = "https://x.com/fan/status/2129066796330426811"
    sent = _cycle(monkeypatch, {under: {"text": "so good", "parent_text": "post"}})
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_x_search", lambda query, **k: [{"url": POST, "replies": 30}])
    monkeypatch.setattr(commenter_thanks.growth_pages, "comments", lambda post: [under])
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_mentions", lambda **k: pytest.fail("the pass was already full"))
    assert commenter_thanks.run_thanks_cycle() == 1 and sent[0][0] == under


def test_the_replies_reader_stops_at_discover_more():
    from src.x import growth_pages
    assert "Discover more" in growth_pages._COMMENTS and "DOCUMENT_POSITION_FOLLOWING" in growth_pages._COMMENTS



def test_a_comment_page_is_read_at_reply_priority(thanking, monkeypatch):
    """2026-12-05: at routine priority each comment page waited behind the feed reads."""
    from src.core import work_priority
    seen = []
    pages = {COMMENT: {"url": COMMENT, "text": "OMG cool!", "parent_text": "post"}}
    _cycle(monkeypatch, pages)
    monkeypatch.setattr(commenter_thanks.twitter_client, "read_comment",
                        lambda url: seen.append(work_priority.current_priority()) or pages[url])
    commenter_thanks.run_thanks_cycle()
    assert seen == [work_priority.REPLY]


def test_the_replies_reader_leaves_out_replies_with_our_answer_under_them(monkeypatch):
    """2026-12-05, 19:16-19:27: a pass opened twenty replies under our most commented post, all already
    answered, and answered none."""
    from src.x import growth_pages
    post = "https://x.com/thesimaximalist/status/2129066796330426854"
    ours = "https://x.com/thesimaximalist/status/2129066796330426860"
    a, b, c, d = (f"https://x.com/fan{i}/status/212906679633042687{i}" for i in range(4))
    views = iter([[post, a, ours, b], [ours, b, c], [c, d]])         # overlapping viewports, in drawn order
    monkeypatch.setattr(growth_pages.active_hours, "require_active", lambda: None)
    monkeypatch.setattr(growth_pages.safari, "open_url", lambda url: True)
    monkeypatch.setattr(growth_pages.safari, "close_front_tab", lambda **k: None)
    monkeypatch.setattr(growth_pages.safari, "_run_js", lambda js, *a, **k: "SCROLLED")
    monkeypatch.setattr(growth_pages.time, "sleep", lambda s: None)
    monkeypatch.setattr(growth_pages, "_json", lambda script, default: [{"url": u} for u in next(views, [])])
    assert growth_pages.comments(post, views=3) == [b, c, d]   # a has our answer under it


def test_a_comment_we_answered_before_is_not_read_again(thanking, monkeypatch):
    """2026-12-05, 20:38-20:46: after a restart a pass re-opened the comments it had answered (14 read, 1 answered):
    X does not always draw our answer under a comment on the post's page."""
    from src.guards import replied_store
    answered = "https://x.com/third/status/2125590588900921734"
    assert replied_store.claim(answered)
    pages = {answered: {"url": answered, "text": "so good", "parent_text": "post"},
             COMMENT: {"url": COMMENT, "text": "OMG cool!", "parent_text": "Jensen duet era"}}
    opened = []
    sent = _cycle(monkeypatch, pages)
    monkeypatch.setattr(commenter_thanks.twitter_client, "read_comment", lambda url: opened.append(url) or pages[url])
    assert commenter_thanks.run_thanks_cycle() == 1
    assert opened == [COMMENT] and [url for url, *_ in sent] == [COMMENT] and answered in commenter_thanks._done


def test_each_pass_says_why_comments_were_not_answered(thanking, monkeypatch, caplog):
    other = "https://x.com/someone/status/2125590588900921733"
    pages = {COMMENT: {"url": COMMENT, "text": "OMG cool!", "parent_text": "post"}, other: {}}
    _cycle(monkeypatch, pages, outcome=WriteOutcome.REFUSED)
    with caplog.at_level("INFO"):
        commenter_thanks.run_thanks_cycle()
    line = [r.getMessage() for r in caplog.records if "comment(s) read" in r.getMessage()][0]
    assert "2 comment(s) read, 0 thanked" in line and "not under our post or not loaded 1" in line and "send refused 1" in line


def test_a_commenter_we_replied_to_elsewhere_today_is_still_answered(thanking, monkeypatch, settings_override):
    """2026-12-05, Benoit: "Make sure you do reply to each and every person": five of eight comments in the 21:21
    pass were refused because their authors had a Reply from us elsewhere that day."""
    from src.guards import action_guard, reply_budget
    settings_override(REPLY_INVITED_ONLY=True)
    monkeypatch.setattr(reply_budget, "used_today", lambda author="": 1 if author else 0)
    monkeypatch.setattr(reply_budget, "ceiling", lambda: 1400)
    assert reply_admission.judge_comment(COMMENT)
    assert reply_budget.refusal(COMMENT) == ""          # 2026-12-11: ordinary Replies no longer one per author a day
    monkeypatch.setattr(reply_budget, "ceiling", lambda: 0)
    assert reply_admission.judge_comment(COMMENT).refusal is reply_admission.Refusal.DAILY_CAP   # the ceiling holds
    monkeypatch.setattr(reply_budget, "ceiling", lambda: 1400)
    monkeypatch.setattr(action_guard, "can_debate_turn", lambda author: (False, "debate turn cap reached (4/day)"))
    assert reply_admission.judge_comment(COMMENT).refusal is reply_admission.Refusal.DEBATE_TURN_CAP



def test_a_refused_comment_answer_gets_one_rewrite_told_why(thanking, monkeypatch):
    """2026-12-07, 04:14: "Wonders, plus a full dance number 😂" read as French ("plus") and the comment got no
    answer: comment answers now get the one rewrite Replies get (2026-12-04)."""
    pages = {COMMENT: {"url": COMMENT, "text": "Which wonder is this?", "parent_text": "post"}}
    sent = _cycle(monkeypatch, pages)
    asked = []

    def generate(call, **k):
        asked.append(k["fields"]["thanks_style"])
        text = "Wonders, plus a full dance number 😂" if len(asked) == 1 else "All seven wonders and a dance floor 😂"
        return reply_generator.Generation(reply_generator.Outcome.WRITTEN, "en", text, provider="grok", model="m")
    monkeypatch.setattr(commenter_thanks.reply_generator, "generate", generate)
    assert commenter_thanks.run_thanks_cycle() == 1
    assert sent == [(COMMENT, "All seven wonders and a dance floor 😂", "Which wonder is this?")]
    assert len(asked) == 2 and "YOUR FIRST ANSWER WAS REFUSED (English-only account" in asked[1]



def test_a_declined_comment_is_logged_with_its_text(thanking, monkeypatch, caplog):
    """2026-12-07, 05:48: the model declined 8 of 13 comments under our 36.5K-view post, and nothing said what they were."""
    pages = {COMMENT: {"url": COMMENT, "text": "Buy my course, link in bio", "parent_text": "post"}}
    sent = _cycle(monkeypatch, pages)
    monkeypatch.setattr(commenter_thanks.reply_generator, "generate", lambda call, **k: reply_generator.Generation(
        reply_generator.Outcome.DECLINED, "en", "", provider="grok", model="m"))
    with caplog.at_level("INFO"):
        assert commenter_thanks.run_thanks_cycle() == 0
    assert not sent and any("declined @fan's comment" in r.getMessage() and "Buy my course" in r.getMessage()
                            for r in caplog.records)


def test_a_comment_answer_follows_its_own_rules_not_the_shared_reply_delivery(settings_override):
    """2026-12-07, 08:16: "I wish these were reel", a fan under our post, was declined: the shared Reply delivery
    ("SKIP if the point requires an unseen clip", "SKIP is welcome") framed the comment prompt."""
    from src.replies import reply_generator
    settings_override(REPLY_CURATED_MODE=True, REPLY_BROAD_DISCOVERY=True)
    prompt = reply_generator._prompt(commenter_thanks.CALL, "agentkarma369", "I wish these were reel",
                                     "Elon and Optimus dance at the White House", "en",
                                     {"thanks_style": "", "max_words": 12, "max_chars": 80, "recent": "[]"})
    assert "a fan wishing the clip were real" in prompt and "SKIP is welcome" not in prompt
    assert "a fan's friendly\n  comment about the clip is not politics" in prompt
    assert "DELIVERY" not in prompt
    ordinary = reply_generator.ReplyCall("Reply to: {tweet_text}", commenter_thanks.CALL.surface, "TEST")
    assert "DELIVERY" in reply_generator._prompt(ordinary, "someone", "A post", "", "en", {})


def test_a_comment_is_answered_with_a_short_real_sentence_never_an_emoji_alone(thanking):
    """2026-12-09, the coach in every report: "Self-reposts and emoji-only replies drag down reach", "Real sentences
    are what travel"; the Operator: "doing everything it asks" (it replaces the lone emoji of 2026-12-07)."""
    verdict = reply_admission.judge_thanks(COMMENT, "❤️")                # emoji alone answers emoji alone only
    assert not verdict and "emoji alone" in verdict.reason
    assert "Never an emoji alone" in commenter_thanks.PROMPT and "ONLY one or two emoji" not in commenter_thanks.PROMPT
    assert "{recent}" in commenter_thanks.PROMPT


def test_a_post_whose_replies_are_all_too_old_rests_half_an_hour(thanking, monkeypatch, settings_override, caplog):
    """2026-12-07, 20:00-20:28: three posts of December 6 were read thirteen times, 30 replies "not yet answered"
    every time, each past the 24 hours and dropped without a word: no answer and about a sixth of Safari's time."""
    import datetime
    old, young = "https://x.com/fan/status/2129715264933724611", "https://x.com/fan/status/2129715264933724612"
    sent = _cycle(monkeypatch, {young: {"text": "so good", "parent_text": "post"}})
    ages = {old: datetime.timedelta(hours=30), young: datetime.timedelta(minutes=20)}
    monkeypatch.setattr(commenter_thanks.x_urls, "age", lambda url, *a: ages.get(url))
    stale, fresh = POST, "https://x.com/thesimaximalist/status/2129066796330426800"
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_x_search",
                        lambda query, **k: [{"url": stale, "replies": 160}, {"url": fresh, "replies": 4}])
    listed = []
    monkeypatch.setattr(commenter_thanks.growth_pages, "comments",
                        lambda post: listed.append(post) or ([old] if post == stale else [young]))
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_mentions", lambda **k: [])
    with caplog.at_level("INFO"):
        assert commenter_thanks.run_thanks_cycle() == 1
    assert [url for url, *_ in sent] == [young]                          # the old reply is never opened
    assert "older than 24 h: not read again for 30 min" in caplog.text
    clock = [10_000.0 + 20 * 60]                                         # twenty minutes on, past the scan interval
    monkeypatch.setattr(commenter_thanks.time, "monotonic", lambda: clock[0])
    growth_store_reads = {}
    monkeypatch.setattr(commenter_thanks.growth_store, "list_read_at", lambda key: growth_store_reads.get(key))
    monkeypatch.setattr(commenter_thanks.growth_store, "mark_list_read", lambda key: None)
    commenter_thanks.run_thanks_cycle()
    assert listed.count(stale) == 1 and listed.count(fresh) == 2         # the stale post rests, the fresh one is read
    clock[0] = 10_000.0 + 31 * 60
    monkeypatch.setattr(commenter_thanks, "_last_cycle", 0.0)
    commenter_thanks.run_thanks_cycle()
    assert listed.count(stale) == 2                                      # read again after half an hour



def test_the_coachs_comment_answers_pass_the_four_a_person_limit_the_bots_own_do_not(thanking, settings_override):
    """The Operator, 2026-12-09, asked about the coach's comments past four a person a day: "i dont want to pause
    anything follow everything the coach says we should do"."""
    from src.guards import action_guard
    settings_override(DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY=1)
    action_guard.record(action_guard.DEBATE_TURN, target="fan")
    assert reply_admission.judge_comment(COMMENT).refusal is reply_admission.Refusal.DEBATE_TURN_CAP
    assert reply_admission.judge_comment(COMMENT, coach=True)
    assert reply_admission.judge_thanks(COMMENT, "Glad it made you laugh this hard.", coach=True)


def test_our_posts_comment_lists_and_the_mentions_tab_are_read_at_reply_priority(thanking, monkeypatch):
    """2026-12-12, 13:55-15:25: no comment answered in 90 minutes. The list of comments under our post was read at
    routine priority, which X's page budget refuses from 55 of 85 loads, and the Reply lanes kept it above that: "X
    page waits (61 of 85 X page loads used ...)", then "The page of <our post> did not open". Comments on our posts
    come first (Benoit, 2026-12-06)."""
    from src.core import work_priority
    seen = {}
    under = ["https://x.com/fan1/status/2129066796330426801"]
    mention = "https://x.com/other/status/2129066796330426899"
    sent = _cycle(monkeypatch, {url: {"text": "so good", "parent_text": "post"} for url in under + [mention]})
    monkeypatch.setattr(commenter_thanks, "commented_posts", lambda: [POST])
    monkeypatch.setattr(commenter_thanks.growth_pages, "comments",
                        lambda post: seen.setdefault("list", work_priority.current_priority()) and under)
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_mentions",
                        lambda max_tweets=30: seen.setdefault("mentions", work_priority.current_priority()) and [{"url": mention}])
    commenter_thanks.run_thanks_cycle()
    assert seen == {"list": work_priority.REPLY, "mentions": work_priority.REPLY}
    assert [url for url, *_ in sent] == under + [mention]


def test_an_emoji_only_comment_is_answered_with_emoji_in_its_mood(thanking, monkeypatch):
    """2026-12-13, Benoit in the lab group: "when people reply to our post with smileys or emoticons let's reply also
    with smileys or emoticons" (2026-12-12 they were liked only). No model call for them."""
    emoji, words = "https://x.com/fan1/status/2129066796330426801", "https://x.com/fan2/status/2129066796330426802"
    sent = _cycle(monkeypatch, {emoji: {"text": "😂🔥", "parent_text": "post"}, words: {"text": "so good", "parent_text": "post"}})
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_mentions", lambda max_tweets=30: [{"url": emoji}, {"url": words}])
    asked = []
    real = commenter_thanks.reply_generator.generate
    monkeypatch.setattr(commenter_thanks.reply_generator, "generate", lambda call, **kw: asked.append(kw["text"]) or real(call, **kw))
    commenter_thanks.run_thanks_cycle()
    assert [url for url, *_ in sent] == [emoji, words]
    answer = sent[0][1]
    assert answer in ("😂😂", "🤣", "😂🙌", "💀😂", "🤣🔥") and content_guard.wordless(answer)   # laughing first: its mood
    assert asked == ["so good"]


def test_an_emoji_answer_follows_the_mood_and_never_repeats_the_last_three():
    url = "https://x.com/fan/status/2129066796330426801"
    assert commenter_thanks.emoji_answer("❤️❤️", url) in ("❤️", "🥰", "🫶", "💙", "❤️🙏")
    assert commenter_thanks.emoji_answer("🔥", url) in ("🔥🔥", "🙌🔥", "🚀", "💯", "🙏🔥")
    assert commenter_thanks.emoji_answer(":)", url) in ("❤️🙌", "🙏❤️", "🔥🙌", "🫶")
    last = ("🤯", "👀🔥")
    assert commenter_thanks.emoji_answer("🤯🤯", url, last) == "😮🔥"
    answers = {commenter_thanks.emoji_answer("😂", f"https://x.com/f/status/{n}") for n in range(40)}
    assert len(answers) > 2                                   # different comments get different answers


def test_emoji_alone_answers_a_comment_of_emoji_alone_only(thanking):
    """The chokepoint: `thank_commenter` passes `emoji` when the comment it reads back is emoji alone."""
    assert not reply_admission.judge_thanks(COMMENT, "😂🙌")
    assert reply_admission.judge_thanks(COMMENT, "😂🙌", emoji=True)


def test_a_mention_deeper_in_a_thread_or_under_another_post_is_not_opened(monkeypatch):
    """2026-12-13, 10:15-10:17: 9 of the 11 comments a pass opened were refused "not_first_level", a page load each.
    X's own data behind the mention card says which post it answers and its thread's first post."""
    first = {"url": "https://x.com/fan/status/2132089459239772237", "reply_to": "2131878223768154410",
             "thread": "2131878223768154410", "reply_to_author": "thesimaximalist"}
    deeper = {"url": "https://x.com/jeffni3/status/2132084612939862397", "reply_to": "2132081718622314630",
              "thread": "2131708150516740415", "reply_to_author": "thesimaximalist"}
    elsewhere = {"url": "https://x.com/x/status/2132084612939862398", "reply_to": "2132081718622314631",
                 "thread": "2132081718622314631", "reply_to_author": "someoneelse"}
    unknown = {"url": "https://x.com/y/status/2132084612939862399"}      # no card data: opened as before
    monkeypatch.setattr(commenter_thanks, "_post_comments", lambda now: iter(()))
    monkeypatch.setattr(commenter_thanks.scraper, "scrape_mentions", lambda max_tweets=60: [first, deeper, elsewhere, unknown])
    yielded = [u for u in commenter_thanks._candidates(None) if u]
    assert yielded == [first["url"], unknown["url"]]
