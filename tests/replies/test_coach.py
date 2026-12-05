"""Operator, 2026-12-04: follow the SI Maximalist Coach's half-hourly reports on top of our own flow."""
from datetime import timedelta

import pytest

from src.core import coach_picks
from src.creative import ideas
from src.replies import coach, reply_pipeline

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
    coach._state.update(report="", read_at=-1e9)
    coach_picks.clear(); ideas.clear()
    monkeypatch.setattr(coach.coach_page, "read", lambda url: REPORT)
    monkeypatch.setattr(coach.x_urls, "age", lambda url, *a: timedelta(minutes=20))
    monkeypatch.setattr(coach.twitter_client, "read_reply_source",
                        lambda url: {"text": "the full source of " + url, "likes": 3, "views": 900})
    runs = []
    monkeypatch.setattr(coach.reply_pipeline, "run", lambda job, candidates, cycle, **kw: runs.append(candidates) or len(candidates))
    return runs


def test_a_new_report_is_acted_on_once_through_the_reply_pipeline(following):
    assert coach.run_coach_cycle() == 2
    candidates = following[0]
    assert [c.coach for c in candidates][0].startswith("Instant quota upgrades")
    assert all(c.source.startswith("COACH/") and c.text.startswith("the full source") for c in candidates)
    assert coach_picks.picked("https://x.com/Jason/status/2128958470540116256")
    assert "GTA 6" in ideas.unused()
    coach._state["read_at"] = -1e9
    assert coach.run_coach_cycle() == 0 and len(following) == 1      # the same report is not answered twice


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
