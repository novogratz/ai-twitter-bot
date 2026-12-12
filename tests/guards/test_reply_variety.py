"""Operator, 2026-12-04: Replies that never read like a bot: no thumbs-up tic, no
repeated opening or ending shape, and the watched author keeps his own register."""
from datetime import datetime, timedelta

import pytest

from src.core import engagement_log
from src.guards import reply_admission, reply_selection
from src.x import x_urls
from tests.helpers import TORONTO, clock

NOW = datetime(2026, 12, 4, 12, tzinfo=TORONTO)
SOURCE = "A new open SI model was released today and it runs on a laptop."


def url(author="builder", n=0):
    stamp = int((NOW - timedelta(hours=1)).timestamp() * 1000)
    return f"https://x.com/{author}/status/{((stamp - x_urls._TWITTER_EPOCH_MS) << 22) + n}"


@pytest.fixture(autouse=True)
def mode(monkeypatch, settings_override, memory_ledger):
    clock(monkeypatch, NOW)
    settings_override(REPLY_CURATED_MODE=True, REPLY_BROAD_DISCOVERY=True, REPLY_INVITED_ONLY=True,
                      MAX_REPLIES_PER_DAY=1400, REPLY_MIN_LIKES=5, REPLY_SHORT_MAX_CHARS=160)
    monkeypatch.setattr(reply_selection, "_sources", {})
    monkeypatch.setattr(reply_selection.time, "time", lambda: NOW.timestamp())
    reply_selection.remember(url(), SOURCE, "share", {})


def recent(monkeypatch, texts):
    monkeypatch.setattr(engagement_log, "recent_replies", lambda limit=100: list(texts)[-limit:])


def admitted(text, author="builder"):
    return reply_admission.judge_text(author, text, manual_review=True, source_url=url(author))


def test_one_thumbs_up_in_four_sends_at_most(monkeypatch):
    draft = "Running this on a laptop is the dream 👍"
    recent(monkeypatch, ["Cute idea 😂", "That pipeline is so clean 👍", "Wild timing"])
    assert "thumbs up" in reply_selection.text_refusal("builder", draft, url=url())
    assert not admitted(draft)
    recent(monkeypatch, ["That pipeline is so clean 👍", "Cute idea 😂", "Wild timing", "Such a good call"])
    assert reply_selection.text_refusal("builder", draft, url=url()) == ""
    assert admitted(draft)


def test_the_same_opening_as_two_of_the_last_ten_refuses(monkeypatch):
    draft = "That laptop part is the real headline here."
    recent(monkeypatch, ["That pipeline is clean 🔥", "THAT LAPTOP demo again!", "Wild timing", "Other one", "Third one"])
    assert reply_selection.structure_refusal(draft) == ""
    recent(monkeypatch, ["That pipeline is clean 🔥", "THAT LAPTOP demo again!", "that, laptop: yes", "Wild timing",
                         "Other one", "Third one"])
    assert "opens like 2 of the last ten" in reply_selection.structure_refusal(draft)
    assert not admitted(draft)
    old = ["that laptop one", "That laptop two"] + [f"Different start number {n}" for n in range(10)]
    recent(monkeypatch, old)
    assert reply_selection.structure_refusal(draft) == ""


def test_the_same_three_word_ending_as_any_of_the_last_thirty_refuses(monkeypatch):
    draft = "Open weights on a laptop is a fun idea 😂"
    history = [f"Distinct reply {n}" for n in range(29)] + ["Fresh to spoiled is a fun idea."]
    recent(monkeypatch, history)
    assert "ends like a recent Reply" in reply_selection.structure_refusal(draft)
    assert not admitted(draft)
    recent(monkeypatch, ["Fresh to spoiled is a fun idea."] + [f"Distinct reply {n}" for n in range(30)])
    assert reply_selection.structure_refusal(draft) == ""


def test_short_drafts_and_varied_shapes_pass(monkeypatch):
    recent(monkeypatch, ["That pipeline is clean 🔥", "Wild timing", "What changed for agents?"])
    for draft in ("This is the laptop dream 🔥", "ok running this on my laptop tonight",
                  "Laptop models are the best thing this year, no kidding"):
        verdict = admitted(draft)
        assert verdict, (draft, verdict.reason)


@pytest.mark.parametrize("draft", [
    "A new scan from the negative is the headline, but the archive is what makes this disc last.",
    "Open weights that fit on a laptop change who builds. That is the real story here.",
    "Publishing the loss curve turns transparency into a competitive move, which is new for labs.",
    "Instant quota upgrades is exactly the kind of fix that matters."])
def test_analyst_and_press_release_shapes_are_refused(monkeypatch, draft):
    """Operator, 2026-12-04: "replies are too robotics not enough human"."""
    recent(monkeypatch, ["Distinct earlier reply"])
    assert "analyst" in reply_selection.text_refusal("someone", draft)


def test_the_watched_author_keeps_his_short_register_without_shape_checks(monkeypatch, watched_account):
    recent(monkeypatch, ["Big if true", "Big if true twice"])
    assert reply_selection.text_refusal("elonmusk", "Big if true") == ""
    assert reply_selection.text_refusal("elonmusk", "Huge. Worth a try")
    assert reply_selection.short_reply_limits("elonmusk") == (90, 12)


def test_a_reply_that_restates_their_post_is_refused():
    """2026-12-04: "Thirteen years of silence and then a clothing brand, somehow 😂" on exactly that post."""
    source = "After thirteen years of silence the band is back... with a clothing brand"
    assert "restates" in reply_selection.recap_refusal("Thirteen years of silence and then a clothing brand, somehow 😂", source)
    assert reply_selection.recap_refusal("ok I would still buy the hoodie 😂", source) == ""
    assert reply_selection.recap_refusal("lol same", source) == ""


def test_the_same_first_word_as_one_of_the_last_three_refuses(monkeypatch):
    """2026-12-12, Benoit: "Vary the language hard — Different openings, lengths, and structures"."""
    draft = "Honestly that render is clean"
    recent(monkeypatch, ["Honestly wild", "Another one", "Third one"])
    assert "same word" in reply_selection.structure_refusal(draft)
    recent(monkeypatch, ["Honestly wild", "Another one", "Third one", "Fourth one"])
    assert reply_selection.structure_refusal(draft) == ""
