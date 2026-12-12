"""Operator, 2026-12-04: varied Replies (tiny with an emoji, short, medium, funny, sharp,
smart, the odd question), and one rewrite instead of losing a candidate."""
import random
from collections import Counter
from datetime import datetime, timedelta

import pytest

from src.core import engagement_log
from src.guards import reply_selection
from src.replies import reply_pipeline as pipeline, reply_style
from src.replies.reply_generator import Generation, Outcome
from src.x import x_urls
from src.x.confirmed_write import WriteOutcome
from tests.helpers import TORONTO, clock

NOW = datetime(2026, 12, 4, 12, tzinfo=TORONTO)
ART = "Here is my new SI slopcore film."


def url(author="artist", n=0):
    stamp = int((NOW - timedelta(hours=1)).timestamp() * 1000)
    return f"https://x.com/{author}/status/{((stamp - x_urls._TWITTER_EPOCH_MS) << 22) + n}"


@pytest.fixture(autouse=True)
def mode(monkeypatch, settings_override, memory_ledger):
    clock(monkeypatch, NOW)
    settings_override(REPLY_CURATED_MODE=True, REPLY_BROAD_DISCOVERY=True, REPLY_INVITED_ONLY=True,
                      MAX_REPLIES_PER_DAY=1400, REPLY_MIN_LIKES=5, REPLY_JITTER_SECONDS=0,
                      MIN_SECONDS_BETWEEN_REPLIES=25, REPLY_SHORT_MAX_CHARS=160)
    monkeypatch.setattr(reply_selection, "_sources", {})
    monkeypatch.setattr(reply_selection.time, "time", lambda: NOW.timestamp())
    monkeypatch.setattr(engagement_log, "recent_replies", lambda limit=100: [])
    monkeypatch.setattr(pipeline, "_skipped", {})
    monkeypatch.setattr(reply_style, "_random", random.Random(7))
    reply_style.reset()
    yield
    reply_style.reset()


def shares(lane, n=3000):
    picks = Counter(reply_style.pick(lane).name for _ in range(n))
    return {name: picks[name] / n for name in reply_style.NAMES}


def test_the_share_mix_follows_the_target_weights_and_uses_every_card():
    got = shares("share")
    for card in reply_style.CARDS:
        assert abs(got[card.name] - card.weight / 100) < 0.05, (card.name, got)
    # 2026-12-10, the Operator: "make the responses shorter and funnier, and responses need to show love to the other
    # people": the short, funny and loving cards are most of the mix, the analysis cards rare.
    short_and_warm = sum(got[name] for name in ("tiny", "short", "funny", "medium"))
    assert short_and_warm > 0.8 and got["funny"] >= got["short"] and got["smart"] + got["sharp"] < 0.1


def test_every_card_asks_for_a_short_line_and_the_warm_ones_for_love():
    """2026-12-10, the Operator: "make the responses shorter and funnier, and responses need to show love"."""
    import re
    numbers = {"nine": 9, "ten": 10, "twelve": 12, "fourteen": 14, "eighteen": 18}
    for card in reply_style.CARDS:
        limits = [numbers[word] for word in re.findall(r"(?:at most|to) (\w+)(?: words)?", card.direction)
                  if word in numbers]
        assert limits and max(limits) <= 18, card.name
    assert "love" in reply_style._BY_NAME["medium"].direction


def test_the_same_card_never_comes_twice_in_a_row():
    picks = [reply_style.pick(lane).name for lane in ("share", "artist", "technical") * 300]
    assert all(a != b for a, b in zip(picks, picks[1:]))


def test_the_lane_tilts_the_mix():
    technical = shares("technical")
    reply_style.reset()
    artist = shares("artist")
    # 2026-12-04, after the first live hour: short and casual lead everywhere; a help request
    # still gets more of the substantive cards than art does.
    assert technical["smart"] + technical["sharp"] + technical["question"] > 2 * (artist["smart"] + artist["sharp"] + artist["question"])
    assert artist["tiny"] + artist["funny"] > technical["tiny"] + technical["funny"]
    assert technical["tiny"] + technical["short"] + artist["tiny"] + artist["short"] > 0.6
    assert technical["smart"] < 0.15 and artist["smart"] < 0.05


def test_a_rewrite_never_reuses_an_excluded_card():
    for _ in range(200):
        assert reply_style.pick("share", exclude=("tiny", "funny")).name not in {"tiny", "funny"}


def test_recently_used_emoji_are_avoided_and_suggestions_vary(monkeypatch):
    monkeypatch.setattr(engagement_log, "recent_replies",
                        lambda limit=100: ["So good 💙", "Love that 👍", "Edits are the race now :D"])
    reply_selection.remember(url(), ART, "artist", {})
    styled = reply_style.styled(reply_selection.draft_fields(url(), ART), url())
    assert styled["style"] in reply_style.NAMES
    card = styled["style_card"]
    assert "Do not use" in card and all(mark in card.split("Do not use")[1] for mark in ("💙", "👍", ":D"))
    suggested = card.split("for example")[1].split(".")[0] if "for example" in card else ""
    assert "💙" not in suggested and "👍" not in suggested


def test_a_recent_thumbs_up_is_avoided_even_outside_the_emoji_window(monkeypatch):
    monkeypatch.setattr(reply_style, "recent_emoji", lambda texts: [])
    monkeypatch.setattr(reply_selection, "thumbs_allowed", lambda: False)
    styled = reply_style.styled(reply_selection.draft_fields(url(), ART), url())
    assert "Do not use 👍" in styled["style_card"]


@pytest.mark.parametrize("name", reply_style.NAMES)
def test_every_card_states_its_emoji_rule(name):
    text = reply_style.render(reply_style.card(name))
    assert text.startswith("STYLE FOR THIS REPLY") and "Emoji:" in text and "never SKIP just" in text
    # 2026-12-12, Benoit: "Make every reply specific": no card asks for an emoji, every card names one concrete thing.
    assert "Exactly one emoji" not in text and "BE SPECIFIC" in text and "love this" in text


def test_watched_and_non_broad_drafts_get_no_card(monkeypatch, settings_override):
    from src.core import account
    monkeypatch.setattr(account, "watched_url", lambda target: True)
    assert reply_style.styled({"lane": "share", "style": "", "style_card": ""}, url()) == {
        "lane": "share", "style": "", "style_card": ""}
    monkeypatch.setattr(account, "watched_url", lambda target: False)
    settings_override(REPLY_BROAD_DISCOVERY=False)
    assert reply_style.styled({"lane": "share", "style_card": ""}, url())["style_card"] == ""


def run_with_drafts(monkeypatch, drafts):
    calls, sent = [], []
    monkeypatch.setattr(pipeline.twitter_client, "read_reply_source",
                        lambda target: dict(url=target, text=ART, likes=50))

    def generate(call, **kwargs):
        calls.append(kwargs["fields"])
        return Generation(Outcome.WRITTEN, "en", drafts[len(calls) - 1])

    monkeypatch.setattr(pipeline.reply_generator, "generate", generate)
    monkeypatch.setattr(pipeline, "_wait_out_reply_spacing", lambda label, *_: None)

    def send(target, text, **kwargs):
        sent.append(text)
        return WriteOutcome.SHIPPED

    monkeypatch.setattr(pipeline.twitter_client, "reply_to_tweet", send)
    job = pipeline.Job("style_test", "STYLE", lambda author: None, pipelined=True)
    shipped = pipeline.run(job, [pipeline.Candidate(url(), ART, "SEARCH-CREATOR", likes=50)], pipeline.Cycle())
    return shipped, calls, sent


def test_an_admissible_draft_is_sent_without_a_rewrite(monkeypatch):
    shipped, calls, sent = run_with_drafts(monkeypatch, ["This slopcore film idea is such a fun ride 😂"])
    assert shipped == 1 and len(calls) == 1 and calls[0]["style"] in reply_style.NAMES
    assert sent == ["This slopcore film idea is such a fun ride 😂"]


def test_a_refused_draft_gets_one_rewrite_with_the_reason_and_another_card(monkeypatch):
    too_long = "Love it. So good. Really fun. Great idea."
    shipped, calls, sent = run_with_drafts(monkeypatch, [too_long, "This one is such a fun ride 😂"])
    assert shipped == 1 and sent == ["This one is such a fun ride 😂"]
    assert len(calls) == 2 and calls[1]["style"] != calls[0]["style"]
    assert "YOUR FIRST DRAFT WAS REFUSED" in calls[1]["style_card"] and too_long in calls[1]["style_card"]


def test_a_refused_rewrite_declines_the_post(monkeypatch):
    shipped, calls, sent = run_with_drafts(monkeypatch, ["Love it. So good. Really fun. Great idea."] * 2)
    assert shipped == 0 and len(calls) == 2 and sent == []
    assert url() in pipeline._skipped["style_test"]


def test_about_three_replies_in_ten_carry_a_gif_that_fits_the_mood(settings_override):
    """Operator, 2026-12-05: "sometimes reply with a GIF, like maybe 30% of the time"."""
    from src.replies import reply_style
    settings_override(REPLY_GIF_SHARE=0.3)
    urls = [f"https://x.com/someone/status/21290000000000{n:05d}" for n in range(1000)]
    picks = [reply_style.gif_for(u, "haha this is wild 😂") for u in urls]
    share = sum(1 for p in picks if p) / len(picks)
    assert 0.25 < share < 0.35
    assert {p for p in picks if p} <= {"laughing", "dying laughing", "lol"}
    assert reply_style.gif_for(urls[0], "x") == reply_style.gif_for(urls[0], "x")
    settings_override(REPLY_GIF_SHARE=0.0)
    assert not any(reply_style.gif_for(u, "lol") for u in urls[:50])
