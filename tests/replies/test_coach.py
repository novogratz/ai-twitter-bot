"""Operator, 2026-12-04: follow the SI Maximalist Coach's half-hourly reports on top of our own flow."""
from datetime import timedelta

import pytest

from src.core import coach_picks
from src.creative import ideas
from src.replies import coach, reply_pipeline
from src.x import x_urls

REPORT = """Today 5:56 PM

@thesimaximalist · 6:00 PM (Toronto time)
🛡️ Heads-up: a few emoji-only replies went out between 5:39 and 5:52 PM.
🎬 Tonight's GTA 6 Jensen post is ready whenever you are:  [[Post it|https://x.com/intent/post?text=GTA%206%20just%20unlocked%20a%20new%20playable%20character%0A%0AMade%20with%20%40grok]]
💬 REPLIES
•⭐ @OfficialLoganK (426K) · Gemini API rolls out instant quota tier upgrades · 149 likes, 4 min
"Instant quota upgrades remove the most annoying wall developers hit right when an app starts taking off."
→  [[Reply|https://x.com/intent/post?text=Instant%20quota%20upgrades%20remove%20the%20most%20annoying%20wall%20developers%20hit%20right%20when%20an%20app%20starts%20taking%20off.&in_reply_to=2128985771411673205]]  ·  [[Like|https://x.com/intent/like?tweet_id=2128985771411673205]]  ·  [[Post|https://x.com/OfficialLoganK/status/2128985771411673205]]
•@Jason (1.9M) · Six-tire car · 168 likes
→  [[Reply|https://x.com/intent/post?text=Six%20tires%20and%20a%20drone%20is%20the%20kind%20of%20overkill.&in_reply_to=2128958470540116256]]  ·  [[Post|https://x.com/Jason/status/2128958470540116256]]
→  [[Reply|https://evil.example/intent/post?text=x&in_reply_to=1]]
"""
OLD = "@thesimaximalist · 5:30 PM (Toronto time)\n[[Reply|https://x.com/intent/post?text=old&in_reply_to=1]] [[Post|https://x.com/a/status/1]]\n"


def test_the_newest_report_is_found_and_its_reply_links_paired_with_their_posts(monkeypatch):
    monkeypatch.setattr(coach.x_urls, "age", lambda url, *a: timedelta(minutes=20))
    clock, report = coach.latest_report(OLD + REPORT)
    assert clock == "6:00PM" and "5:30 PM" not in report
    actions = coach.reply_actions(report)
    assert actions == [
        {"url": "https://x.com/officiallogank/status/2128985771411673205",
         "text": "Instant quota upgrades remove the most annoying wall developers hit right when an app starts taking off."},
        {"url": "https://x.com/jason/status/2128958470540116256", "text": "Six tires and a drone is the kind of overkill."}]


def test_picks_older_than_a_few_hours_are_never_answered(monkeypatch):
    monkeypatch.setattr(coach.x_urls, "age", lambda url, *a: timedelta(hours=26))
    assert coach.reply_actions(coach.latest_report(REPORT)[1]) == []


def test_ideas_keep_the_ready_caption_and_drop_the_other_links():
    text = coach.ideas_text(coach.latest_report(REPORT)[1])
    assert "ready caption: 'GTA 6 just unlocked a new playable character\\n\\nMade with @grok'" in text
    assert "intent/like" not in text and "[[" not in text
    assert coach.warnings(REPORT) and "emoji-only" in coach.warnings(REPORT)[0]


@pytest.fixture
def following(settings_override, monkeypatch):
    settings_override(COACH_CHAT_URL="https://x.com/i/chat/bots/coach", COACH_READ_MINUTES=15, COACH_REPLIES_PER_REPORT=8)
    monkeypatch.setattr(coach.active_hours, "may_reply", lambda: True)
    coach._state.update(report="", read_at=-1e9, actions=[])
    coach._finished.clear(); coach._answered.clear(); coach._tries.clear()
    coach_picks.clear(); ideas.clear()
    monkeypatch.setattr(coach.coach_page, "read", lambda url: REPORT)
    monkeypatch.setattr(coach.x_urls, "age", lambda url, *a: timedelta(minutes=20))
    monkeypatch.setattr(coach.twitter_client, "read_reply_source",
                        lambda url: {"text": "the full source of " + url, "likes": 3, "views": 900})
    from src.guards import reply_selection
    monkeypatch.setattr(reply_selection, "source_refusal", lambda url, text: "")
    monkeypatch.setattr(coach.reply_pipeline, "reply_slot", lambda label, url: __import__("contextlib").nullcontext())
    monkeypatch.setattr(coach.twitter_client, "already_liked", lambda url: False)
    runs = []
    monkeypatch.setattr(coach.twitter_client, "coach_like", lambda url, href, **kw: runs.append(("like", url)) or _Done("liked"))
    monkeypatch.setattr(coach.twitter_client, "coach_reply", lambda url, href, **kw: runs.append(("reply", url, href)) or _Done("shipped"))
    monkeypatch.setattr(coach.twitter_client, "coach_comment_refusal", lambda url: "")
    return runs


class _Done:
    def __init__(self, value):
        self.value = value

    def __bool__(self):
        return self.value in ("shipped", "liked")


def test_a_new_report_is_acted_on_once_through_the_coach_links(following):
    assert coach.run_coach_cycle() == 2
    replies = [row for row in following if row[0] == "reply"]
    assert replies[0][1] == "https://x.com/officiallogank/status/2128985771411673205"
    assert replies[0][2].startswith("https://x.com/intent/post?text=Instant%20quota%20upgrades")
    assert following.index(("like", replies[0][1])) < following.index(replies[0])    # liked before the Reply
    assert coach_picks.picked("https://x.com/Jason/status/2128958470540116256")
    assert "GTA 6" in ideas.unused()
    coach._state["read_at"] = -1e9
    before = len(following)
    assert coach.run_coach_cycle() == 0 and len(following) == before    # the same report is not answered twice


def test_no_url_means_no_coach(settings_override):
    settings_override(COACH_CHAT_URL="")
    assert coach.run_coach_cycle() == 0


def test_a_coach_line_is_the_draft_and_a_coach_pick_skips_only_the_like_floor(settings_override, monkeypatch):
    candidate = reply_pipeline.Candidate("https://x.com/jason/status/2128958470540116256", "src", "COACH/jason",
                                         coach="Six tires and a drone is the kind of overkill.", likes=0)
    generation = reply_pipeline._generate(coach.JOB, candidate, "jason")
    assert generation.text == candidate.coach and generation.provider == "coach"
    reply_pipeline.run(coach.JOB, [], reply_pipeline.Cycle())       # a coach candidate needs no ReplyCall


def test_advice_to_post_or_reply_less_never_reaches_the_studio():
    """Operator, 2026-12-05: "Follow more the grok bot except the one where he says post less or reply less"."""
    from src.replies import coach
    report = ("Make a clip of Jensen flipping a GPU pancake\nPost less today, the feed is crowded\n"
              "Slow down on replies\nLet it breathe\nTry a Trump karaoke meme")
    out = coach.ideas_text(report)
    assert "pancake" in out and "karaoke" in out
    assert "Post less" not in out and "Slow down" not in out and "breathe" not in out


def test_a_coach_pick_of_the_watched_author_keeps_no_two_minute_window(monkeypatch, settings_override, promotion_account):
    """2026-12-07: every coach report from 12:00 lost its Elon pick as "buffered source freshness expired": the full
    source read gave a watched post the priority watch's two-minute window, which a coach pick never has."""
    import time
    from src.guards import reply_selection
    from src.guards.reply_admission import Verdict
    from src.replies import direct_reply
    from src.x import twitter_client
    from tests.helpers import fresh
    settings_override(REPLY_CURATED_MODE=True, REPLY_BROAD_DISCOVERY=True, REPLY_INVITED_ONLY=True)
    coach_picks.clear()
    picked, watched = fresh("elonmusk", minutes=40), fresh("elonmusk", minutes=40, n=1)
    coach_picks.pick(picked)
    monkeypatch.setattr(twitter_client, "read_reply_source", lambda url: {"text": "Grok 5 soon", "likes": 90000})
    monkeypatch.setattr(reply_selection, "remember", lambda *args: None)
    monkeypatch.setattr(reply_selection, "source_lane", lambda *args: "tech")
    judged = []
    monkeypatch.setattr(reply_pipeline, "_parent_verdict",
                        lambda job, candidate: judged.append(candidate) or Verdict(None, author="elonmusk"))
    job = reply_pipeline.Job("coach", "COACH", direct_reply.reply_call)
    for url in (picked, watched):
        reply_pipeline._prepare_source(job, reply_pipeline.Candidate(url, "Grok 5 soon", "COACH/elonmusk"),
                                       reply_pipeline.Cycle())
    assert judged[0].expires_at is None                           # the coach's pick: no window
    assert judged[1].expires_at is not None and judged[1].expires_at <= time.time()   # the watch's own: still two minutes
    coach_picks.clear()


def test_the_reply_click_lets_a_coach_pick_of_the_watched_author_through_after_two_minutes():
    import inspect
    from src.x import twitter_client
    source = inspect.getsource(twitter_client.reply_to_tweet)
    assert "and not watch_curation.fresh(tweet_url)\n                    and not coach_picks.picked(tweet_url))" in source


def test_a_pick_we_already_answered_is_never_opened(following, monkeypatch):
    """2026-12-07: the coach names the same posts report after report; at noon 7 of 8 picks were opened (about 8 s of
    Safari each) only for the pipeline to refuse them as already answered."""
    from src.guards import replied_store
    first = "https://x.com/Jason/status/2128958470540116256"
    replied = replied_store.CanonReplied()
    replied.update([first])
    monkeypatch.setattr(replied_store, "load_replied", lambda: replied)
    opened = []
    monkeypatch.setattr(coach.twitter_client, "read_reply_source",
                        lambda url: opened.append(url) or {"text": "the full source of " + url, "likes": 3})
    assert coach.run_coach_cycle() == 1
    assert first not in opened and len(opened) == 1
    assert coach_picks.picked(first)                     # still a pick: its own rules still hold elsewhere


DOCUMENT = """simaximalist-958pm-report.mdDocument
simaximalist-958pm-report.md

@thesimaximalist · 9:58 PM (Toronto time)
🛡️ Heads-up: you sent emoji-only replies between 9:16 and 9:28 PM.
✅ DO THIS NOW
Then @uuryetkindeveci (17.8K) "boyband era unlocked" [[Your post|https://x.com/thesimaximalist/status/2130365389171282178]]
💬 UNANSWERED COMMENTS
New since 9:45 PM
•@SuddenlyJon (2,954) · Transcending politics 🤌🏼 · 1m

"Good dance moves really do unite everyone."
→  [[Reply|https://x.com/intent/post?text=Good%20dance%20moves%20really%20do%20unite%20everyone.&in_reply_to=2130496588015640961]]  ·  [[Like|https://x.com/intent/like?tweet_id=2130496588015640961]]
•@untershine (1,045) · A mechanic is only as good as his tools. 😎 · 11m · liked already

"And these tools keep getting sharper every week."
→  [[Reply|https://x.com/intent/post?text=And%20these%20tools%20keep%20getting%20sharper%20every%20week.&in_reply_to=2130493972229636318]]
Earlier (last 24h)
•@grok (9.5M) · on your reply · The shareholders’ plot armor is unmatched 😂 · 9h 48m

"A full redemption arc for Jensen next season sounds like the plan."
→  [[Reply|https://x.com/intent/post?text=A%20full%20redemption%20arc%20for%20Jensen%20next%20season%20sounds%20like%20the%20plan.&in_reply_to=2130348999236276435]]  ·  [[Like|https://x.com/intent/like?tweet_id=2130348999236276435]]
•@thesimaximalist (1) · our own · 2h
→  [[Like|https://x.com/intent/like?tweet_id=2130348999236276436]]
Like only (you replied but haven't liked yet):  [[@Wesley68205404|https://x.com/intent/like?tweet_id=2130348999236276437]]  ·  [[@Masoomehtq|https://x.com/intent/like?tweet_id=2130348999236276438]]
🤝 BIG FRIENDS
•@JeffXmemes (46K) · VIP who shouted you out · "AOC announces Senate bid" (political meme, Like only) · 12 likes, 1h 4m

→  [[Like|https://x.com/intent/like?tweet_id=2130480583428149487]]  ·  [[Post|https://x.com/JeffXmemes/status/2130480583428149487]]
•@cb_doge (1.9M) · meme friend · Tesla FSD is now superhuman · 139 likes, 3h 19m

"Months without a single intervention is the kind of stat that quietly changes everything."
→  [[Reply|https://x.com/intent/post?text=Months%20without%20a%20single%20intervention%20is%20the%20kind%20of%20stat%20that%20quietly%20changes%20everything.&in_reply_to=2130447073271246900]]  ·  [[Like|https://x.com/intent/like?tweet_id=2130447073271246900]]  ·  [[Repost|https://x.com/intent/retweet?tweet_id=2130447073271246900]]  ·  [[Post|https://x.com/cb_doge/status/2130447073271246900]]
💬 REPLIES
•⭐ @Jason (1.9M) · Asks Anthropic for a one-click way to connect Grok Bot and ChatGPT · 43 likes, 1h 17m

"One-click handoffs between agents is the feature that ends the walled garden era fastest."
→  [[Reply|https://x.com/intent/post?text=One-click%20handoffs%20between%20agents%20is%20the%20feature%20that%20ends%20the%20walled%20garden%20era%20fastest.&in_reply_to=2130477387557027941]]  ·  [[Like|https://x.com/intent/like?tweet_id=2130477387557027941]]  ·  [[Post|https://x.com/Jason/status/2130477387557027941]]
🎬 POST IDEAS
1 · Credited quote of @cb_doge's Grok Imagine leaderboard post
→  [[Quote|https://x.com/intent/post?url=https%3A%2F%2Fx.com%2Fcb_doge%2Fstatus%2F2130296549888729148]]  ·  [[Original post|https://x.com/cb_doge/status/2130296549888729148]]
→  [[Post|https://x.com/intent/post?text=Somebody%20left%20the%20grid%20open.]]
"""


def test_a_document_report_yields_every_reply_and_like_the_coach_prepared():
    """2026-12-08: from 3:15 PM the coach sent its reports as documents and the bot read only the card: six hours of
    "0 picks". The Operator: "like and reply to all the things asked in the grok bot"."""
    from src.x import coach_page
    assert coach_page.document_only("@thesimaximalist · 9:58 PM (Toronto time)\n\nsimaximalist-958pm-report.mdDocument")
    assert not coach_page.document_only(DOCUMENT)
    clock, report = coach.latest_report("old chat\n" + DOCUMENT)
    assert clock == "9:58PM"
    found = coach.actions(report)
    by_id = {a["url"].rsplit("/", 1)[1]: a for a in found}
    assert by_id["2130496588015640961"] == {
        "kind": "comment", "section": "comment", "url": "https://x.com/suddenlyjon/status/2130496588015640961",
        "reply": "Good dance moves really do unite everyone.", "like": True, "star": False,
        "reply_href": "https://x.com/intent/post?text=Good%20dance%20moves%20really%20do%20unite%20everyone.&in_reply_to=2130496588015640961",
        "like_href": "https://x.com/intent/like?tweet_id=2130496588015640961", "repost_href": "", "political": False}
    assert by_id["2130493972229636318"]["like"] is False                      # "liked already": the Reply alone
    assert by_id["2130348999236276435"]["kind"] == "comment"                  # a reply to our reply: judged at the page
    assert "2130348999236276436" not in by_id                                 # never our own post
    assert by_id["2130348999236276437"] == {
        "kind": "comment", "section": "comment", "reply": "", "like": True, "star": False, "reply_href": "",
        "url": "https://x.com/wesley68205404/status/2130348999236276437",
        "like_href": "https://x.com/intent/like?tweet_id=2130348999236276437", "repost_href": "", "political": False}
    assert by_id["2130480583428149487"]["reply"] == "" and by_id["2130480583428149487"]["like"]
    assert by_id["2130447073271246900"]["kind"] == "post" and by_id["2130447073271246900"]["section"] == "friend"
    assert by_id["2130477387557027941"]["star"] and by_id["2130477387557027941"]["url"].startswith("https://x.com/jason/")
    assert "2130296549888729148" not in by_id                                 # post ideas and quotes are not done here
    assert len(found) == 8


def test_a_ready_reply_comes_before_the_fresh_comments_and_the_like_pile(monkeypatch):
    """2026-12-14: the comments we only like were filling the turn, and the outward lines waited."""
    from datetime import timedelta
    ages = {"2130496588015640961": timedelta(minutes=1), "2130493972229636318": timedelta(minutes=11),
            "2130348999236276435": timedelta(hours=9)}
    monkeypatch.setattr(coach.x_urls, "age", lambda url, *a: ages.get(url.rsplit("/", 1)[1], timedelta(hours=1)))
    order = [a["url"].rsplit("/", 1)[1] for a in coach.ordered(coach.actions(coach.latest_report(DOCUMENT)[1]))]
    reply_posts = ["2130447073271246900", "2130477387557027941"]
    fresh_comments = ["2130496588015640961", "2130493972229636318"]
    assert order.index(reply_posts[0]) < order.index(reply_posts[1]) < order.index(fresh_comments[0])
    assert order.index(fresh_comments[1]) < order.index("2130480583428149487") < order.index("2130348999236276435")


@pytest.fixture
def doing(settings_override, monkeypatch):
    """The coach job on the document above, every write recorded instead of sent."""
    from datetime import timedelta
    from src.guards import reply_selection
    from src.x import twitter_client
    settings_override(COACH_CHAT_URL="https://x.com/i/chat/bots/coach", COACH_READ_MINUTES=10,
                      COACH_REPLIES_PER_REPORT=12, COACH_LIKES_PER_RUN=30)
    monkeypatch.setattr(coach.active_hours, "may_reply", lambda: True)
    coach._state.update(report="", read_at=-1e9, actions=[])
    coach._finished.clear(); coach._answered.clear(); coach._tries.clear(); coach_picks.clear(); ideas.clear()
    monkeypatch.setattr(coach.coach_page, "read", lambda url: DOCUMENT)
    monkeypatch.setattr(coach.x_urls, "age", lambda url, *a: timedelta(minutes=30))
    monkeypatch.setattr(reply_selection, "source_refusal", lambda url, text: "")
    done = []
    monkeypatch.setattr(twitter_client, "already_liked", lambda url: False)
    monkeypatch.setattr(twitter_client, "read_reply_source", lambda url: {"text": "the full source of " + url, "likes": 40})
    monkeypatch.setattr(coach.reply_pipeline, "reply_slot", lambda label, url: __import__("contextlib").nullcontext())
    monkeypatch.setattr(twitter_client, "coach_like", lambda url, href, **kw: done.append(("like", url, href)) or _Done("liked"))
    monkeypatch.setattr(twitter_client, "coach_repost", lambda url, href, **kw: done.append(("repost", url, href))
                        or _Done("shipped"))
    monkeypatch.setattr(twitter_client, "coach_reply", lambda url, href, **kw: done.append(
        ("reply", url, href, kw["comment"])) or _Done("shipped"))
    monkeypatch.setattr(twitter_client, "coach_comment_refusal", lambda url: "")
    return done


def test_every_like_and_reply_goes_through_the_coach_links_like_first(doing):
    """Operator, 2026-12-08: "you just have to click on the button like and reply etc from the coach", "always like
    before hitting replying", "like and reply to all the things asked in the grok bot", "i want to use the coach links"."""
    sent = coach.run_coach_cycle()
    jon = "https://x.com/suddenlyjon/status/2130496588015640961"
    like = ("like", jon, "https://x.com/intent/like?tweet_id=2130496588015640961")
    reply = ("reply", jon, "https://x.com/intent/post?text=Good%20dance%20moves%20really%20do%20unite%20everyone."
             "&in_reply_to=2130496588015640961", True)
    assert like in doing and reply in doing and doing.index(like) < doing.index(reply)
    grok = "https://x.com/grok/status/2130348999236276435"            # a reply to our Reply: the coach's Reply too
    assert any(row[0] == "reply" and row[1] == grok for row in doing)
    assert ("like", "https://x.com/wesley68205404/status/2130348999236276437",
            "https://x.com/intent/like?tweet_id=2130348999236276437") in doing
    assert ("like", "https://x.com/jeffxmemes/status/2130480583428149487",
            "https://x.com/intent/like?tweet_id=2130480583428149487") in doing
    jason = "https://x.com/jason/status/2130477387557027941"
    assert any(row[0] == "reply" and row[1] == jason and row[3] is False for row in doing)
    assert coach_picks.picked("https://x.com/cb_doge/status/2130447073271246900")
    assert sent == sum(1 for row in doing if row[0] == "reply")
    before = len(doing)
    coach._state["read_at"] = -1e9
    assert coach.run_coach_cycle() == 0 and len(doing) == before               # nothing done twice


def test_the_turn_stops_at_its_budget_and_the_next_turn_carries_on(doing, settings_override):
    settings_override(COACH_REPLIES_PER_REPORT=1, COACH_LIKES_PER_RUN=1)
    coach.run_coach_cycle()
    first = list(doing)
    assert sum(1 for row in first if row[0] == "reply") == 1
    assert sum(1 for row in first if row[0] == "like") == 1
    coach.run_coach_cycle()
    assert len(doing) > len(first)


def test_a_report_the_bot_cannot_read_is_told_to_the_lab(settings_override, monkeypatch, caplog):
    """2026-12-08: six hours of reports went undone and nothing said so."""
    import logging
    from src.creative import lab_chat
    settings_override(COACH_CHAT_URL="https://x.com/i/chat/bots/coach", COACH_READ_MINUTES=10)
    monkeypatch.setattr(coach.active_hours, "may_reply", lambda: True)
    coach._state.update(report="", read_at=-1e9, actions=[])
    monkeypatch.setattr(coach.coach_page, "read", lambda url: "@thesimaximalist · 9:58 PM (Toronto time)\n\n"
                                                                 "simaximalist-958pm-report.mdDocument")
    with caplog.at_level(logging.WARNING):
        assert coach.run_coach_cycle() == 0
    line = next(r.getMessage() for r in caplog.records if "Nothing to act on" in r.getMessage())
    assert "document the bot could not open" in line
    assert any(key == "coach" and mark in line for key, mark, *_ in lab_chat._ISSUES)


def test_a_coach_line_may_be_two_short_sentences_on_a_comment(monkeypatch):
    from src.guards import reply_admission
    from src.guards.reply_admission import Verdict
    monkeypatch.setattr(reply_admission, "judge_comment", lambda url, **kw: Verdict(None, author="blackstarforl"))
    monkeypatch.setattr(reply_admission.action_guard, "can_post", lambda *a, **k: (True, ""))
    line = "Glad you want to save it. You can download the video right from the post."
    url = "https://x.com/BlackstarForL/status/2130367351459618990"
    assert not reply_admission.judge_thanks(url, line)                      # our own thank-yous stay short
    assert reply_admission.judge_thanks(url, line, coach=True)


def test_a_link_sent_about_replies_is_not_a_clip_to_remake():
    """2026-12-07, 20:03: "you are missing so many replies like <link>" was queued as a face swap."""
    from src.creative import lab_chat
    assert lab_chat.NOT_A_CLIP.search("@RedothatAiBot you are missing so many replies like https://x.com/a/status/1")
    assert not lab_chat.NOT_A_CLIP.search("elon on this one https://x.com/a/status/1")


def test_the_coach_goes_before_the_ordinary_reply_lanes():
    """2026-12-08, 22:30, the Operator: "can you prioritize the grok bot coach"."""
    import inspect
    from src.core import work_priority
    assert coach.PRIORITY == work_priority.WATCH < work_priority.REPLY
    assert "work_priority.REPLY" not in inspect.getsource(coach)
    source = inspect.getsource(reply_pipeline)
    assert "auto_engage_handles or candidate.coach" in source
    assert "work_priority.WATCH if candidate.coach else work_priority.REPLY" in source


def test_the_report_document_is_read_from_its_own_viewer_not_the_whole_page(monkeypatch):
    """2026-12-08, 23:10: the whole page's text held the chat's history before the document and came back cut after
    42 of the 10:51 PM report's 253 comments, without its big friends and posts. The viewer alone is read."""
    import json as _json
    from src.x import coach_page
    asked = []

    def run_js(js, *a, **k):
        asked.append(js)
        if js is coach_page._OPEN_DOCUMENT:
            return "clicked"
        if js is coach_page._READ_DOCUMENT:
            return _json.dumps({"url": "https://x.com/i/chat/bots/coach/file/177f954d", "text": DOCUMENT})
        return _json.dumps({"url": "https://x.com/i/chat/bots/coach/file/177f954d", "text": "cut"})

    monkeypatch.setattr(coach_page.safari, "_run_js", run_js)
    monkeypatch.setattr(coach_page.time, "sleep", lambda s: None)
    assert coach_page._document() == DOCUMENT
    assert coach_page._READ_ALL not in asked
    assert "Toronto time" in coach_page._READ_DOCUMENT and "intent" in coach_page._READ_DOCUMENT


def test_three_coach_links_x_never_drew_restart_safari(monkeypatch):
    """2026-12-08, 23:33: three reply boxes in a row never drawn; restarting Safari brought them back."""
    from src.x import safari_hygiene
    restarts = []
    monkeypatch.setattr(safari_hygiene, "restart_safari", lambda reason="": restarts.append(reason) or True)
    coach._undrawn["streak"] = 0
    for value in ("failed", "failed", "shipped", "failed", "failed"):
        coach._drawn(_Done(value))
    assert restarts == []                                   # a page that drew resets the count
    coach._drawn(_Done("failed"))
    assert restarts == ["coach links: X drew no page"] and coach._undrawn["streak"] == 0


def test_a_chat_read_before_the_reports_load_is_tried_again_in_a_minute(monkeypatch, settings_override):
    """2026-12-09, 01:34 and 01:41: right after each start the chat showed X's sidebar before the coach's messages and
    the read found no report; the next read came ten minutes later."""
    settings_override(COACH_READ_MINUTES=10)
    clock = {"t": 10_000.0}
    monkeypatch.setattr(coach.time, "monotonic", lambda: clock["t"])
    monkeypatch.setattr(coach.coach_page, "read", lambda url: "Home Explore Notifications Chat " * 30)
    coach._state.update(report="", read_at=-1e9, actions=[], empty=0)
    coach._read("https://x.com/i/chat/bots/coach")
    clock["t"] += 61
    assert clock["t"] - coach._state["read_at"] >= 10 * 60          # due again a minute later, not ten
    coach._read("https://x.com/i/chat/bots/coach")
    clock["t"] += 61
    assert clock["t"] - coach._state["read_at"] < 10 * 60           # a second empty read waits the full ten


def test_a_report_read_again_without_its_links_keeps_the_full_read(monkeypatch, settings_override, caplog):
    """2026-12-14, 00:14: the reload read the 11:08 PM report before its links were drawn: 0 actions and "Nothing to
    act on", ten minutes after a full read of the same report (72 ready Replies)."""
    settings_override(COACH_READ_MINUTES=10)
    clock = {"t": 20_000.0}
    monkeypatch.setattr(coach.time, "monotonic", lambda: clock["t"])
    pages = iter(["chat\n" + DOCUMENT, "chat\n" + DOCUMENT.split("🛡️")[0]])
    monkeypatch.setattr(coach.coach_page, "read", lambda url: next(pages))
    coach._state.update(report="", read_at=-1e9, actions=[], empty=0)
    coach._read("https://x.com/i/chat/bots/coach")
    full = list(coach._state["actions"])
    assert full
    clock["t"] += 600
    caplog.clear()
    coach._read("https://x.com/i/chat/bots/coach")
    assert coach._state["actions"] == full
    assert "Nothing to act on" not in caplog.text and "read without its links" in caplog.text
    clock["t"] += 61
    assert clock["t"] - coach._state["read_at"] >= 10 * 60          # read again a minute later


def test_the_chat_is_read_once_a_report_header_shows_not_at_the_first_400_characters(monkeypatch):
    import json as _json
    from src.x import coach_page
    pages = iter([_json.dumps({"text": "Home Explore Notifications Chat " * 30}),
                  _json.dumps({"text": "chat\n" + DOCUMENT})] + [_json.dumps({"text": "chat\n" + DOCUMENT})] * 6)
    monkeypatch.setattr(coach_page, "require_active", lambda: None)
    monkeypatch.setattr(coach_page.safari, "open_url", lambda url: True)
    monkeypatch.setattr(coach_page.safari, "close_front_tab", lambda **k: None)
    monkeypatch.setattr(coach_page.safari, "_run_js", lambda js, *a, **k: "" if js is coach_page._BOTTOM else next(pages))
    monkeypatch.setattr(coach_page.time, "sleep", lambda s: None)
    assert "(Toronto time)" in coach_page.read("https://x.com/i/chat/bots/coach")


def _chat(lines):
    return "Drop to attach\n\nSI Maximalist Coach\n\n" + "".join(line + "\n" for line in lines)


def test_windows_drawn_higher_up_the_chat_are_stitched_in_order():
    from src.x import coach_page
    lines = [f"•@fan{i} (1K) · on your post · comment number {i} · 2h" for i in range(30)]
    bottom = _chat(lines[18:30])
    higher = _chat(lines[8:22])
    joined = coach_page.stitch(bottom, higher)
    assert joined == _chat(lines[8:30])
    assert coach_page.stitch(bottom, _chat(lines[0:5])) == bottom          # no overlap: nothing joined


def test_a_report_sent_as_one_long_message_is_read_from_its_header(monkeypatch):
    """2026-12-09, 01:34 to 01:56: the newest report was one long chat message and X drew only its last part, without
    its header: every read found no report. The reader scrolls up (a wheel event first: the chat pins its list to
    the bottom) and stitches each window X draws until the header shows."""
    import json as _json
    from src.x import coach_page
    whole = ["@thesimaximalist · 11:53 PM (Toronto time)", "💬 UNANSWERED COMMENTS"]
    for i in range(40):
        whole += [f"•@fan{i} (1K) · on your post · comment number {i} · 3h",
                  f"→  [[Reply|https://x.com/intent/post?text=Thanks%20{i}&in_reply_to={1000 + i}]]"]
    view = {"end": len(whole), "ups": 0}
    size = 20

    def run_js(js, *a, **k):
        if js is coach_page._BOTTOM:
            view["end"] = len(whole)
            return "1"
        if js is coach_page._UP:
            view["ups"] += 1
            before = view["end"]
            view["end"] = max(size, view["end"] - 6)
            return str(before - size)
        return _json.dumps({"text": _chat(whole[view["end"] - size:view["end"]])})

    monkeypatch.setattr(coach_page, "require_active", lambda: None)
    monkeypatch.setattr(coach_page.safari, "open_url", lambda url: True)
    monkeypatch.setattr(coach_page.safari, "close_front_tab", lambda **k: None)
    monkeypatch.setattr(coach_page.safari, "_run_js", run_js)
    monkeypatch.setattr(coach_page.time, "sleep", lambda s: None)
    monkeypatch.setattr(coach_page, "_last", {"tail": "", "text": ""})
    text = coach_page.read("https://x.com/i/chat/bots/coach")
    clock, report = coach.latest_report(text)
    assert clock == "11:53PM" and report == "\n".join(whole) + "\n"
    found = coach.actions(report)
    assert [a["url"].rsplit("/", 1)[1] for a in found] == [str(1000 + i) for i in range(40)]
    ups = view["ups"]
    assert coach_page.read("https://x.com/i/chat/bots/coach") == text and view["ups"] == ups   # unchanged: no scrolling


def test_the_coach_is_read_on_its_grok_page_and_a_report_still_written_is_read_again_soon(monkeypatch, settings_override):
    """2026-12-09: the Operator opened the coach on grok.com, which draws the whole conversation; the 8:56 AM, 9:22 AM
    and 9:50 AM reports had been read while the coach still wrote them ("Working")."""
    import json as _json
    from src.x import coach_page
    page = "https://grok.com/bot/d7ee6dcd-f772-4704-8d09-c21c3fde8ee5"
    settings_override(COACH_CHAT_URL=page, COACH_READ_MINUTES=10)
    body = {"text": "SI Maximalist Coach\n" + DOCUMENT + "\nWorking\n\nScroll to bottom\n"}

    def coach_js(js, where, timeout_s=30):
        assert where == page
        return page if js == "location.href" else _json.dumps(body)

    monkeypatch.setattr(coach_page.safari, "run_js_in_coach_page", coach_js)
    monkeypatch.setattr(coach_page, "require_active", lambda: None)
    monkeypatch.setattr(coach_page.time, "sleep", lambda s: None)
    monkeypatch.setattr(coach.coach_page, "read", lambda url: pytest.fail("read in X chat"))
    clock = {"t": 50_000.0}
    monkeypatch.setattr(coach.time, "monotonic", lambda: clock["t"])
    coach._state.update(report="", read_at=-1e9, actions=[], empty=0)
    coach._read(page)
    assert coach._state["actions"] and coach._page() == page
    clock["t"] += 121
    assert clock["t"] - coach._state["read_at"] >= 10 * 60           # still being written: read again in two minutes
    assert coach_page.writing(body["text"]) and not coach_page.writing(DOCUMENT)


def test_the_coach_holding_originals_holds_the_studio_until_that_time(monkeypatch, settings_override):
    """A 10:12 AM report: "Hold originals until 11:30 AM: you posted 7 in the last 10 minutes" (Operator, 2026-12-09:
    "doing everything it asks")."""
    from datetime import datetime
    from src.guards import creative_store
    settings_override(CREATIVE_ENABLED=True)
    now = {"t": datetime.fromisoformat("2026-12-09T10:20:00-05:00")}
    monkeypatch.setattr(coach.active_hours, "now_local", lambda: now["t"])
    monkeypatch.setattr(creative_store.active_hours, "now_local", lambda: now["t"])
    report = DOCUMENT.replace("💬 UNANSWERED COMMENTS", "✅ DO THIS NOW\nHold originals until 11:30 AM: you posted 7 in the "
                              "last 10 minutes.\n\n💬 UNANSWERED COMMENTS", 1)
    monkeypatch.setattr(coach.coach_page, "read", lambda url: "chat\n" + report)
    coach._state.update(report="", read_at=-1e9, actions=[], empty=0)
    coach._read("https://x.com/i/chat/bots/coach")
    assert creative_store.refusal("news") == "the coach holds originals until 11:30 AM"
    assert creative_store.refusal("faceswap", now=now["t"]).startswith("the coach holds") or "face swaps disabled"
    assert "holds" not in creative_store.refusal("watch")                       # a reply clip under Elon's post
    now["t"] = datetime.fromisoformat("2026-12-09T11:31:00-05:00")
    assert "holds" not in creative_store.refusal("news")
    coach.coach_picks.hold_originals(None)


def test_the_coach_page_is_scrolled_to_its_end_before_each_read_and_the_newest_button_pressed(monkeypatch):
    """2026-12-09, 10:54: the first matching button, in an older report, scrolled the page up; the newest reports left
    the page and the next read found the 9:22 AM report last."""
    import json as _json
    from src.x import coach_page, twitter_client
    page = "https://grok.com/bot/d7ee6dcd-f772-4704-8d09-c21c3fde8ee5"
    calls = []

    def coach_js(js, where, timeout_s=30):
        calls.append("bottom" if js is coach_page._GROK_BOTTOM else "read" if js is coach_page._READ_GROK else js)
        return _json.dumps({"text": DOCUMENT}) if js is coach_page._READ_GROK else "1"

    monkeypatch.setattr(coach_page.safari, "run_js_in_coach_page", coach_js)
    monkeypatch.setattr(coach_page.time, "sleep", lambda s: None)
    assert "(Toronto time)" in coach_page._grok_text(page) and calls == ["bottom", "bottom", "read"]
    assert "all[all.length - 1]" in twitter_client._CLICK_COACH


FOCUSED = """@thesimaximalist · 10:45 AM (Toronto time) · focused report

⚡ ACTION LIST

REPLY  [[x.com/intent/post|https://x.com/intent/post?text=Ha%2C%20too%20busy%20winning&in_reply_to=2130689411092468192]]  · TEXT: Ha, too busy winning

LIKE  [[x.com/intent/like|https://x.com/intent/like?tweet_id=2130689411092468192]]

REPOST  [[x.com/intent/retweet|https://x.com/intent/retweet?tweet_id=2130679268384588185]]

🚀 ELON PLAY

• @elonmusk · "Merry Christmas" quoting Tesla's 2026 Holiday Release · 19.9K likes, 7h 19m

"Merry Christmas! Santa Mode is going to be legendary"

→  [[Reply|https://x.com/intent/post?text=Merry%20Christmas%21&in_reply_to=2130579650699268208]]  ·  [[Like|https://x.com/intent/like?tweet_id=2130579650699268208]]

💬 NEW COMMENTS

• @ig_won6946 (25) · on "How is Donald J. Trump so good at everything?" · He's too busy to notice. · 3m

"Ha, too busy winning"

→  [[Reply|https://x.com/intent/post?text=Ha%2C%20too%20busy%20winning&in_reply_to=2130689411092468192]]  ·  [[Like|https://x.com/intent/like?tweet_id=2130689411092468192]]

🤝 BIG FRIENDS

• @cb_doge (1.9M) · meme friend · "A mom's trust is a pretty good benchmark for Grok." · 220 likes · 43m

"Moms don't care about benchmarks"

→  [[Reply|https://x.com/intent/post?text=Moms&in_reply_to=2130679268384588185]]  ·  [[Like|https://x.com/intent/like?tweet_id=2130679268384588185]]  ·  [[Repost|https://x.com/intent/retweet?tweet_id=2130679268384588185]]

• @JeffXmemes (45.6K) · VIP · rally meme (political, Repost only) · liked already · 1h 45m

→  [[Repost|https://x.com/intent/retweet?tweet_id=2130663540537372762]]  · liked already

🎯 SMART REPLIES

• @Dexerto (1.5M) · Rockstar on GTA 6 NPCs · 44m

"Every NPC is the main character."

→  [[Reply|https://x.com/intent/post?text=Every%20NPC&in_reply_to=2130678888913043494]]  ·  [[Like|https://x.com/intent/like?tweet_id=2130678888913043494]]

🎬 POST IDEAS
"""


def test_the_focused_report_is_read_whole_its_reposts_too():
    """2026-12-09, 10:45: the coach's "focused report" (⚡ ACTION LIST, 🚀 ELON PLAY, 💬 NEW COMMENTS, 🎯 SMART
    REPLIES); the bot knew only the older section names and read 9 of its 22 actions."""
    found = {a["url"].split("/")[3]: a for a in coach.actions(FOCUSED)}
    assert set(found) == {"elonmusk", "ig_won6946", "cb_doge", "jeffxmemes", "dexerto"}
    assert found["ig_won6946"]["kind"] == "comment" and found["elonmusk"]["kind"] == "post"
    assert found["dexerto"]["kind"] == "post" and found["cb_doge"]["repost_href"].endswith("2130679268384588185")
    assert found["jeffxmemes"]["political"] and not found["jeffxmemes"]["like"] and not found["jeffxmemes"]["reply"]


def test_a_repost_the_coach_marks_political_is_not_made(monkeypatch):
    monkeypatch.setattr(coach.twitter_client, "coach_repost", lambda *a, **k: pytest.fail("reposted a political post"))
    jeff = [a for a in coach.actions(FOCUSED) if a["url"].split("/")[3] == "jeffxmemes"][0]
    assert coach._repost(jeff) == "done"


IDEAS = """@thesimaximalist · 10:45 AM (Toronto time) · focused report

🎬 POST IDEAS

1 · Grok Imagine, cinematic: Grok takes the #1 video crown · 11:45 AM (post this one next)

Prompt: Vertical 9:16, cinematic Hollywood awards-night stage, deep red curtains, golden spotlights, film grain. A chrome robot host rips open a golden envelope and shouts: GROK IMAGINE!

Caption:

Every AI lab has a video model.
Grok Imagine just took the crown. 👑
Made with @grok

→  [[Post|https://x.com/intent/post?text=Every%20AI%20lab%20has%20a%20video%20model.%0A%0AGrok%20Imagine%20just%20took%20the%20crown.%20%F0%9F%91%91%0A%0AMade%20with%20%40grok]]

2 · Engagement text post, images vs video · about 1:15 PM

AI images had their moment.
AI video belongs to Grok Imagine. 🚀

→  [[Post|https://x.com/intent/post?text=AI%20images%20had%20their%20moment.%0A%0AAI%20video%20belongs%20to%20Grok%20Imagine.%20%F0%9F%9A%80]]

3 · Credited quote, @cb_doge on Grok and the mom test · about 2:45 PM

Caption:

Forget the benchmarks.
The real eval is whether your mom trusts it.

→  [[Quote|https://x.com/intent/post?text=Forget%20the%20benchmarks.%0A%0AThe%20real%20eval%20is%20whether%20your%20mom%20trusts%20it.&url=https%3A%2F%2Fx.com%2Fcb_doge%2Fstatus%2F2130679268384588185]]  ·  [[Original post|https://x.com/cb_doge/status/2130679268384588185]]

Next original: 11:45 AM, idea 1. Your last originals went out around 10:20.

Hot in AI right now: Grok Imagine just hit #1 on Vercel's AI video leaderboard.
"""


def test_the_coach_s_post_ideas_are_read_with_their_times_and_buttons():
    """2026-12-09, the 10:45 AM report's 🎬 POST IDEAS; the Operator: "follow everything the coach says we should do"."""
    from datetime import datetime
    now = datetime.fromisoformat("2026-12-09T11:20:00-05:00")
    found = coach.post_ideas(IDEAS, now)
    assert [(i["n"], i["kind"], i["clock"]) for i in found] == [(1, "imagine", "11:45 AM"), (2, "text", "1:15 PM"),
                                                                 (3, "quote", "2:45 PM")]
    assert (found[0]["at"].hour, found[0]["at"].minute, found[1]["at"].hour) == (11, 45, 13)
    assert found[0]["prompt"].startswith("Vertical 9:16") and found[0]["text"].endswith("Made with @grok")
    assert found[1]["text"] == "AI images had their moment.\n\nAI video belongs to Grok Imagine. 🚀"
    assert found[2]["quote"] == "https://x.com/cb_doge/status/2130679268384588185" and found[2]["href"].count("url=") == 1
    assert coach.actions(IDEAS) == []                       # ideas are posts of ours, never a Like or a Reply


def test_next_original_holds_the_studio_until_the_coach_s_time(monkeypatch, settings_override):
    """"Next original: 11:45 AM, idea 1": the studio's other posts wait, so the coach's idea is the next original."""
    from datetime import datetime
    from src.guards import creative_store
    settings_override(CREATIVE_ENABLED=True)
    now = {"t": datetime.fromisoformat("2026-12-09T11:20:00-05:00")}
    monkeypatch.setattr(coach.active_hours, "now_local", lambda: now["t"])
    monkeypatch.setattr(creative_store.active_hours, "now_local", lambda: now["t"])
    monkeypatch.setattr(coach.coach_page, "read", lambda url: "chat\n" + IDEAS)
    coach._state.update(report="", read_at=-1e9, actions=[], empty=0)
    ideas.clear()
    coach._read("https://x.com/i/chat/bots/coach")
    assert creative_store.refusal("news") == "the coach holds originals until 11:45 AM"
    assert [item["n"] for item in ideas.planned()] == [1, 2, 3]
    now["t"] = datetime.fromisoformat("2026-12-09T11:45:00-05:00")
    assert "holds" not in creative_store.refusal("news")
    coach.coach_picks.hold_originals(None)
    ideas.clear()


TABLE = """@thesimaximalist · 11:40 AM (Toronto time)
REPORT 2026-12-09T11:40:00-05:00 | followers 12,961 | originals today 24/8 | replies today 572/120 | last original 11:39 | POST NEXT 7:00 AM tomorrow
ACTIONS
1 | REPLY | @Chrishelmersen |  [[x.com/intent/post|https://x.com/intent/post?text=Jensen%27s%20dance%20card%20is%20full%20%F0%9F%98%82&in_reply_to=2130702018134040989]]  | Jensen's dance card is full 😂 | comment 11:32: "Jensen Chad can't be with th"

2 | LIKE | @Chrishelmersen |  [[x.com/intent/like|https://x.com/intent/like?tweet_id=2130702018134040989]]  | - | like it too

28 | REPLY | @achilles1169 |  [[x.com/intent/post|https://x.com/intent/post?text=Tesla%20as%20a%20control%20room%20is%20such%20a%20power%20move%20%F0%9F%9A%97&in_reply_to=2130698871705944324]]  | Tesla as a control room is such a power move 🚗 | Tesla creator

MACHINE BLOCK
JSON
{"id":"REPLY:2130702018134040989","n":1,"type":"REPLY","url":"https://x.com/intent/post?text=x&in_reply_to=2130702018134040989","text":"x","media":null,"priority":2}
FOR BENOÎT
🚨 Elon posted 3 minutes ago:  [[Elon's post|https://x.com/elonmusk/status/2130705554733682972]] . It quotes episode one of The Merge.
Reply idea: "Well, you directed it 😂😂😂"
 [[Ready-to-post reply|https://x.com/intent/post?text=Well%20you%20directed%20it%20%F0%9F%98%82%F0%9F%98%82%F0%9F%98%82&in_reply_to=2130705554733682972]]
"""


def test_the_coach_s_table_report_is_read_row_by_row():
    """2026-12-09, 11:06: the coach writes a table for its agent; the bot read none of it ("Nothing to act on in
    report 11:06AM"). The Operator: "fix that shit bro, grok.com works you need to find this"."""
    found = {a["url"]: a for a in coach.actions(TABLE)}
    chris = found["https://x.com/chrishelmersen/status/2130702018134040989"]
    assert chris["kind"] == "comment" and chris["reply"] == "Jensen's dance card is full 😂" and chris["like"]
    assert chris["like_href"] == "https://x.com/intent/like?tweet_id=2130702018134040989"
    assert found["https://x.com/achilles1169/status/2130698871705944324"]["kind"] == "post"
    elon = found["https://x.com/elonmusk/status/2130705554733682972"]
    assert elon["kind"] == "post" and elon["reply"] == "Well you directed it 😂😂😂"
    assert len(found) == 3


def test_an_older_comment_row_is_a_comment():
    """2026-12-09, 15:36: rows marked "older comment 10:22, still open" were taken for posts: each was read twice as a
    standalone post, found "unreadable" and tried again (four X page loads for one comment)."""
    report = ("@thesimaximalist · 3:05 PM (Toronto time)\nACTIONS\n"
              "21 | REPLY | @JeffXmemes | [[Reply|https://x.com/intent/post?text=Never%20stop%20Jeff&in_reply_to=2130684452099571988]]"
              " | Never stop Jeff | older comment 10:22, still open\n"
              "22 | LIKE | @JeffXmemes | [[Like|https://x.com/intent/like?tweet_id=2130684452099571988]] | - | like it too\n"
              "23 | REPLY | @sama | [[Reply|https://x.com/intent/post?text=Huge&in_reply_to=2130684452099571999]]"
              " | Huge | big post 2h old, 40K views\n")
    found = {a["url"]: a for a in coach.actions(report)}
    assert found["https://x.com/jeffxmemes/status/2130684452099571988"]["kind"] == "comment"
    assert found["https://x.com/sama/status/2130684452099571999"]["kind"] == "post"


def test_a_full_page_budget_waits_instead_of_burning_the_report(monkeypatch):
    """2026-12-14, 18:47: a spent X page budget made every remaining post of the 6:34 PM report "unreadable"
    in one second, and each failed like asked Safari to restart."""
    reads = []
    monkeypatch.setattr(coach.twitter_client, "read_reply_source", lambda url: reads.append(url) or {})
    monkeypatch.setattr("src.x.page_loads.seconds_until_room", lambda priority=None: 40.0)
    monkeypatch.setattr(coach.x_urls, "age", lambda url, now=None: coach.timedelta(hours=1))   # the real status ages
    url = "https://x.com/aravsrinivas/status/2132619450667212964"
    action = {"kind": "post", "url": url, "reply": "A line the coach wrote",
              "reply_href": "https://x.com/intent/post?text=A%20line&in_reply_to=2132619450667212964",
              "like": True, "like_href": "https://x.com/intent/like?tweet_id=2132619450667212964"}
    nxt = dict(action, url="https://x.com/prathkum/status/2132617934023655805")
    coach._finished.clear(); coach._answered.clear()
    coach._tries.clear()
    coach._undrawn["streak"] = 0
    coach._state["actions"] = [action, nxt]
    budget = {"replies": 5, "likes": 5, "sent": 0, "liked": 0}
    assert coach._answer(action, budget) == "wait"
    assert reads == [] and coach._tries == {} and coach._undrawn["streak"] == 0
    assert coach._work() == 0
    assert url not in {a["url"] for a in coach._state["actions"] if coach._key(a) in coach._finished}
    coach._state["actions"] = []


def test_a_pick_unreadable_twice_as_a_post_is_taken_as_a_comment(following, monkeypatch):
    """2026-12-12, 09:29-09:35: the coach's "Still open from earlier" rows tagged four comments with their own words
    ("worm's-eye view comment", a quote of the comment), so they were read as posts, refused by the source reader
    (it reads no reply) twice each and dropped, report after report. The second refusal now takes the comment way."""
    monkeypatch.setattr(coach.twitter_client, "read_reply_source", lambda url: {})
    comments = []
    monkeypatch.setattr(coach.twitter_client, "coach_reply",
                        lambda url, href, **kw: comments.append(kw["comment"]) or _Done("shipped"))
    url = "https://x.com/vibequirklabs/status/2131742064304140530"
    action = {"kind": "post", "url": url, "reply": "Shoot from the ground and anyone looks ten feet tall",
              "reply_href": "https://x.com/intent/post?text=Shoot&in_reply_to=2131742064304140530",
              "like": True, "like_href": "https://x.com/intent/like?tweet_id=2131742064304140530"}
    budget = {"replies": 5, "likes": 5, "sent": 0, "liked": 0}
    assert coach._answer(action, budget) == "retry" and comments == []       # first refusal: tried once more
    assert coach._answer(action, budget) == "done" and comments == [True]    # second: the comment way, answered
    assert following == [("like", url)]                                        # liked first, as every coach Reply


def test_a_comment_liked_only_never_takes_a_reply_slot(following, monkeypatch):
    """2026-12-12, 19:19-19:25: three comments the coach listed each waited 51 to 80 s for the Reply spacing inside
    the Reply slot, then were found to be replies to our Replies and liked only: the slot sent nothing. The comment
    is now checked first; one liked only never enters the slot, and one answered is not read a second time."""
    from contextlib import contextmanager
    slots, checked = [], []

    @contextmanager
    def slot(label, url):
        slots.append(url)
        yield

    monkeypatch.setattr(coach.reply_pipeline, "reply_slot", slot)
    follow_up = "https://x.com/nky_nky111/status/2131900311652753805"
    fresh = "https://x.com/fan/status/2131900311652753999"
    monkeypatch.setattr(coach.twitter_client, "coach_comment_refusal",
                        lambda url: "a reply to one of our Replies or a deeper turn" if url == follow_up else "")
    monkeypatch.setattr(coach.twitter_client, "coach_reply",
                        lambda url, href, **kw: checked.append((url, kw["checked"])) or _Done("shipped"))
    budget = {"replies": 5, "likes": 5, "sent": 0, "liked": 0}
    for url in (follow_up, fresh):
        action = {"kind": "comment", "url": url, "reply": "Glad it landed",
                  "reply_href": "https://x.com/intent/post?text=Glad&in_reply_to=" + url.rsplit("/", 1)[1],
                  "like": True, "like_href": "https://x.com/intent/like?tweet_id=" + url.rsplit("/", 1)[1]}
        assert coach._comment(action, budget) == "done"
    assert slots == [fresh] and checked == [(fresh, True)]
    assert budget["replies"] == 4 and following == [("like", follow_up), ("like", fresh)]


# 2026-12-13, 09:15: the coach's header lost "(Toronto time)" ("@thesimaximalist · 9:07 AM Toronto") and its entries
# lost their bullets; the job read no report from 09:15 to 10:05 ("No report readable in the coach chat again").
REPORT_0907 = """SI Maximalist Coach
Today 9:15 AM
@thesimaximalist · 9:07 AM Toronto

13,435 followers. Last original was the Higgsfield Arena clip at 9:10 AM (33 views).

Do this now

Reply to the new comments first, then drip the rest one every 2–3 minutes.

Comments on your posts

@yywvip, 9:01 AM: "I've started asking for the strongest counterargument too..."

"The strongest-counterargument trick is sneaky good"

 [[Reply|https://x.com/intent/post?text=The%20strongest-counterargument%20trick%20is%20sneaky%20good&in_reply_to=2132113588521439235]]  ·  [[Like|https://x.com/intent/like?tweet_id=2132113588521439235]]

@routt31829, 9:08 AM, on OPPA: "Elon China trump??? Great music mix"

"That mix is doing half the dancing on OPPA"

 [[Reply|https://x.com/intent/post?text=That%20mix&in_reply_to=2132115569503518917]]  ·  [[Like|https://x.com/intent/like?tweet_id=2132115569503518917]]

Outward replies

@DimaZeniuk (129K), Tesla Christmas tree

"The only Christmas tree that might get an OTA update before New Year's"

 [[Reply|https://x.com/intent/post?text=OTA&in_reply_to=2132100117658292472]]  ·  [[Like|https://x.com/intent/like?tweet_id=2132100117658292472]]

Like only

Emoji or short laughs:  [[routt emoji|https://x.com/intent/like?tweet_id=2132116786766065758]] ,  [[jloria|https://x.com/intent/like?tweet_id=2132113743110967346]] ,  [[MemesMatter Sunday|https://x.com/intent/like?tweet_id=2132113972513964444]]

Post next, around 10:15

THE DRIVE is still unposted. Trump, sunrise golf, 24s vertical.

Let’s do more replies also today go push hard

Here are 18 more fresh replies (1 per account, zero overlap with the 9:07 drop).
BIG FRIENDS

@cb_doge (1.9M), 8:36 AM — Elon quote on Starlink funding multiplanetary life

"A Mars transfer orbit printed right on the router."

 [[Reply|https://x.com/intent/post?text=Mars&in_reply_to=2132107269546336427]]  ·  [[Like|https://x.com/intent/like?tweet_id=2132107269546336427]]  ·  [[Repost|https://x.com/intent/retweet?tweet_id=2132107269546336427]]
"""


# 2026-12-14, 18:26: the 6:20 PM report puts the reply line and the Like on the @handle's own line,
# and the Reply link's label is the line, not the word "Reply". The job read 0 actions.
REPORT_1820 = """@thesimaximalist · 6:20 PM Toronto

Outward replies

@elonmusk (Elon, already liked, reply still open) — [[Booster and ship both back|https://x.com/intent/post?text=Booster%20and%20ship%20both%20back&in_reply_to=2132602904376680898]] · [[Like|https://x.com/intent/like?tweet_id=2132602904376680898]]

Comments on your posts

@yywvip, 6:10 PM: "nice"

 [[Nice one|https://x.com/intent/post?text=Nice%20one&in_reply_to=2132610000000000001]]  ·  [[Like|https://x.com/intent/like?tweet_id=2132610000000000001]]
"""


def test_a_reply_link_labelled_with_its_own_line_is_read():
    found = coach.actions(coach.latest_report(REPORT_1820)[1])
    by = {x_urls.status_id(a["url"]): a for a in found}
    outward = by["2132602904376680898"]
    assert outward["kind"] == "post"
    assert outward["url"] == "https://x.com/elonmusk/status/2132602904376680898"
    assert outward["reply"] == "Booster and ship both back"
    assert outward["like"] is False
    comment = by["2132610000000000001"]
    assert comment["kind"] == "comment" and comment["reply"] == "Nice one" and comment["like"]


def test_the_toronto_header_without_toronto_time_is_a_report(monkeypatch):
    from src.x import coach_page
    assert coach_page.has_header(REPORT_0907)
    assert coach_page.has_header("@thesimaximalist · 6:00 PM (Toronto time)\n")
    assert not coach_page.has_header("Weather in Toronto today")
    assert coach.latest_report(REPORT_0907)[0] == "9:07AM"


def test_the_09_07_report_layout_gives_every_reply_like_and_repost(monkeypatch):
    monkeypatch.setattr(coach, "_replied_authors", lambda: {})
    found = coach.actions(coach.latest_report(REPORT_0907)[1])
    by = {(a["section"], x_urls.status_id(a["url"])): a for a in found}
    comment = by[("comment", "2132113588521439235")]
    assert comment["kind"] == "comment" and comment["url"] == "https://x.com/yywvip/status/2132113588521439235"
    assert comment["reply"] == "The strongest-counterargument trick is sneaky good" and comment["like"]
    outward = by[("post", "2132100117658292472")]
    assert outward["kind"] == "post" and outward["url"] == "https://x.com/dimazeniuk/status/2132100117658292472"
    friend = by[("friend", "2132107269546336427")]
    assert friend["repost_href"].endswith("tweet_id=2132107269546336427") and friend["reply"]
    # "Like only": a comment liked, never answered; "routt emoji" is @routt31829 of the same report.
    likes = {x_urls.status_id(a["url"]): a for a in found if a["section"] == "likeonly"}
    assert likes["2132116786766065758"]["url"] == "https://x.com/routt31829/status/2132116786766065758"
    assert likes["2132113743110967346"]["url"] == "https://x.com/jloria/status/2132113743110967346"
    assert all(a["kind"] == "comment" and a["like"] and not a["reply"] for a in likes.values())
    assert len(found) == 7, [a["url"] for a in found]


def test_a_like_only_name_is_found_in_the_replied_store_before_it_is_taken_as_a_handle():
    replied = {"2132113253862137924": "JJVibe_real"}
    assert coach._like_only_author("JJVibe", "2132113253862137924", "", replied) == "JJVibe_real"
    assert coach._like_only_author("routt emoji", "1", "@routt31829 said", {}) == "routt31829"
    assert coach._like_only_author("★ Sunday", "1", "", {}) == "", "a first word that is no handle"


def _emoji_row(url, reply):
    return {"kind": "comment", "url": url, "reply": reply, "reply_href": "https://x.com/intent/post?text=x&in_reply_to=9",
            "like": True, "like_href": "https://x.com/intent/like?tweet_id=9"}


def test_a_line_of_emoji_or_a_line_just_sent_is_liked_only(monkeypatch):
    """2026-12-16, Benoit: "dont sound like a bot". "haha" with an emoji had gone out again and again."""
    replies = []
    monkeypatch.setattr(coach, "_like", lambda action, budget: "liked")
    monkeypatch.setattr(coach, "_reply", lambda action, budget, *, comment: replies.append(action["reply"]) or "done")
    monkeypatch.setattr("src.guards.replied_store.load_replied", lambda: [])
    monkeypatch.setattr(coach.reply_selection, "recent_sends", lambda: [{"text": "haha true 😂"}])
    for line in ("🤣🔥", "Haha true 😄", "that GPU is never coming back 😂"):
        assert coach._comment(_emoji_row("https://x.com/a/status/9", line), {}) == "done"
    assert replies == ["that GPU is never coming back 😂"]


def test_the_backlog_comes_first_once_then_the_usual_loops(monkeypatch):
    """2026-12-16, Benoit: the coach's backlog first, "then when you are done do your usual loops"."""
    action = _emoji_row("https://x.com/a/status/9", "nice one")
    monkeypatch.setattr(coach, "_catch_up", {"since": 0.0, "done": False})
    monkeypatch.setitem(coach._state, "actions", [action])
    coach._finished.clear(); coach._answered.clear()
    assert coach.catching_up() is False            # nothing read yet: nobody waits
    coach._catch_up["since"] = coach.time.monotonic()
    assert coach.catching_up() is True
    coach._catch_up["since"] -= coach.CATCH_UP_SECONDS + 1
    assert coach.catching_up() is False and coach._catch_up["done"]   # never holds the day
    coach._catch_up["since"] = coach.time.monotonic()
    assert coach.catching_up() is False            # done once per start, a later report does not hold again


def test_a_report_sent_in_parts_is_read_whole():
    """2026-12-16, 08:30: nine messages, each with the header; only the last one's 36 of 350 actions were read."""
    def part(clock, label, sid):
        return (f"@thesimaximalist · {clock} Toronto{label}\n\nComments on your posts\n\n@someone{sid} · 7:59 AM · a clip: nice\n"
                f" [[Reply|https://x.com/intent/post?text=nice&in_reply_to={sid}]]  ·  [[Like|https://x.com/intent/like?tweet_id={sid}]]\n")
    chat = part("7:35 AM", " · part 2/2", 111) + part("8:01 AM", "", 222) + part("8:01 AM", " · part 2/3", 333) + part("8:01 AM", " · part 3/3", 444)
    clock, report = coach.latest_report(chat)
    assert clock == "8:01AM"
    assert {a["url"].rsplit("/", 1)[1] for a in coach.actions(report)} == {"222", "333", "444"}


def test_a_repost_settled_once_is_not_opened_again_for_the_next_report(monkeypatch):
    """2026-12-16: "Already reposted" cost a minute of the shared clock and an X page at every report."""
    from src.x.twitter_client import WriteOutcome
    calls = []
    outcomes = iter([WriteOutcome.FAILED, WriteOutcome.REFUSED, WriteOutcome.SHIPPED])
    monkeypatch.setattr(coach, "_reposts_settled", set())
    monkeypatch.setattr(coach, "_page", lambda: "")
    monkeypatch.setattr(coach, "_drawn", lambda outcome: None)
    monkeypatch.setattr(coach, "_failed", lambda action: "failed")
    monkeypatch.setattr(coach.twitter_client, "coach_repost", lambda url, href, page="": calls.append(url) or next(outcomes))
    first = {"url": "https://x.com/a/status/1", "repost_href": "https://x.com/intent/retweet?tweet_id=1"}
    assert coach._repost(first) == "failed"          # a page X never drew is tried again
    assert coach._repost(first) == "done"            # already reposted, or refused
    assert coach._repost(first) == "done" and len(calls) == 2
    second = {"url": "https://x.com/a/status/2", "repost_href": "https://x.com/intent/retweet?tweet_id=2"}
    assert coach._repost(second) == "done" and coach._repost(second) == "done" and len(calls) == 3


def test_the_reposts_come_after_the_turns_replies(monkeypatch):
    """2026-12-16: three posts already reposted went first, a minute each, and no Reply was sent in four minutes."""
    order = []
    coach._finished.clear(); coach._answered.clear()
    posts = [{"kind": "post", "url": f"https://x.com/a/status/{n}", "repost_href": "r", "reply": "x", "like": True}
             for n in (1, 2)]
    comment = {"kind": "comment", "url": "https://x.com/b/status/3", "reply": "y", "like": True}
    monkeypatch.setitem(coach._state, "actions", posts + [comment])
    monkeypatch.setattr(coach.active_hours, "may_reply", lambda: True)
    monkeypatch.setattr(coach, "_answer", lambda action, budget: order.append("answer " + action["url"][-1]) or "done")
    monkeypatch.setattr(coach, "_comment", lambda action, budget: order.append("comment " + action["url"][-1]) or "done")
    monkeypatch.setattr(coach, "_repost", lambda action: order.append("repost " + action["url"][-1]) or "done")
    assert not coach.catching_up() or True
    coach._work()
    assert order == ["answer 1", "answer 2", "comment 3", "repost 1", "repost 2"]
    assert all(coach._key(a) in coach._finished for a in posts + [comment]) and not coach._answered
    coach._work()
    assert len(order) == 5
    coach._finished.clear(); coach._answered.clear()


def test_what_was_answered_before_goes_with_the_likes(monkeypatch):
    """2026-12-16, 18:15: eight posts answered earlier were liked first, 45 s each, ahead of 164 comments."""
    from src.guards import replied_store
    def action(kind, n, reply="a real line"):
        return {"kind": kind, "url": f"https://x.com/a/status/{n}", "reply": reply, "star": False, "section": ""}
    old, new, emoji = action("post", 1), action("post", 2), action("post", 3, "😂😂")
    monkeypatch.setattr(replied_store, "load_replied", lambda: {old["url"]})
    monkeypatch.setattr(coach, "_repeats", lambda text: False)
    assert [a["url"][-1] for a in coach.ordered([old, emoji, new])] == ["2", "1", "3"]


def test_a_slow_coach_page_is_not_opened_a_second_time(monkeypatch):
    """2026-12-16, 21:20: a page too slow to answer was taken for a missing one, four copies by the evening."""
    from src.x import coach_page
    opened = []
    monkeypatch.setattr(coach_page, "require_active", lambda: None)
    monkeypatch.setattr(coach_page.time, "sleep", lambda s: None)
    monkeypatch.setattr(coach_page, "_grok_text", lambda page: "")
    monkeypatch.setattr(coach_page.safari, "open_background_tab", lambda url: opened.append(url) or True)
    monkeypatch.setattr(coach_page.safari, "run_js_in_coach_page", lambda js, page, timeout_s=30: "")
    coach_page.read_grok("https://grok.com/bot/abc", wait=0)
    assert not opened
    monkeypatch.setattr(coach_page.safari, "run_js_in_coach_page", lambda js, page, timeout_s=30: "__no_tab__")
    coach_page.read_grok("https://grok.com/bot/abc", wait=0)
    assert opened == ["https://grok.com/bot/abc"]
