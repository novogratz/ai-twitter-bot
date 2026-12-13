"""Operator, 2026-12-04: Grok Imagine clips posted through Grok's own Post to X; news takes quoting
their source; follow-ups to our Replies hearted, never answered."""
from datetime import datetime, timedelta

import json

import pytest

from src.guards import creative_store as store
from src.x import grok_imagine, safari, twitter_client
from src.x.confirmed_write import WriteOutcome

SOURCE = "https://x.com/elonmusk/status/2128822982592094000"


@pytest.fixture
def live(settings_override, monkeypatch):
    settings_override(CREATIVE_ENABLED=True, DRY_RUN=False, CREATIVE_MIN_GAP_MINUTES=40, HOURLY_BREAK_MINUTES=0)
    now = {"at": datetime.fromisoformat("2026-12-04T12:00:00-05:00")}
    monkeypatch.setattr(store.active_hours, "now_local", lambda: now["at"])
    monkeypatch.setattr(store.active_hours, "is_active", lambda *a: True)
    monkeypatch.setattr(twitter_client, "require_active", lambda: None)
    monkeypatch.setattr(grok_imagine, "require_active", lambda: None)
    monkeypatch.setattr(safari, "close_front_tab", lambda **k: None)
    monkeypatch.setattr(grok_imagine, "close_tab_on", lambda *hosts: True)
    monkeypatch.setattr(grok_imagine, "discard_composer", lambda: True)
    monkeypatch.setattr(twitter_client, "_activate_or_abort", lambda url: True)
    monkeypatch.setattr(twitter_client, "_paste_or_abort", lambda text, tag: True)
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    monkeypatch.setattr(twitter_client, "_record_posted", lambda text: None)
    monkeypatch.setattr(twitter_client, "_register_own_original", lambda url: None)
    return now


def _imagine(monkeypatch, *, words, clicked=True, receipt="https://x.com/thesimaximalist/status/2129000000000000001"):
    monkeypatch.setattr(grok_imagine, "generate", lambda prompt, seconds, aspect: {
        "post_id": "5e9e83ac-0872-43c3-84ba-6261d64e778f", "url": "https://grok.com/imagine/post/5e9e83ac-0872-43c3-84ba-6261d64e778f"})
    monkeypatch.setattr(grok_imagine, "share_to_x", lambda post_id, handle: {"ready": True})
    monkeypatch.setattr(grok_imagine, "focus_editor", lambda: True)
    monkeypatch.setattr(grok_imagine, "composer", lambda: {"words": words, "media_ready": True, "uploading": False})
    monkeypatch.setattr(grok_imagine, "click_post", lambda: clicked)
    monkeypatch.setattr(twitter_client, "_studio_receipt", lambda caption, since, quote="", video=False, replies=False: receipt)


def test_a_quoting_clip_ships_with_the_caption_credit_and_source_and_is_recorded(live, monkeypatch):
    text = "Like this? 🤣\nMade with @grok @imagine " + SOURCE
    _imagine(monkeypatch, words=grok_imagine.words(text))
    outcome = twitter_client.post_creative("imagine", "Like this? 🤣", prompt="Elon at a hearing, 1080p 60fps", seconds=10,
                                           quote_url=SOURCE, credit="Made with @grok @imagine")
    assert outcome is WriteOutcome.SHIPPED
    row = store.posts()[-1]
    assert row["status"] == "confirmed" and row["source"] == SOURCE and row["grok"].startswith("https://grok.com/imagine/post/")
    assert store.used(SOURCE)


def test_the_watched_authors_clip_is_a_reply_to_his_post_never_a_quote(live, monkeypatch):
    """Operator, 2026-12-06: "for Elon i dont want a quote retweet grok imagine, i just want a reply on his
    post with grok imagine"."""
    _imagine(monkeypatch, words=grok_imagine.words("Like this? 🤣"))
    monkeypatch.setattr(grok_imagine, "share_to_x", lambda *a, **k: pytest.fail("a quote composer"))
    replies, receipts = [], []
    monkeypatch.setattr(grok_imagine, "reply_with_clip",
                        lambda post_id, status, handle, files=(): replies.append((post_id, status, files)) or {"ready": True})
    monkeypatch.setattr(twitter_client, "_studio_receipt", lambda caption, since, quote="", video=False, replies=False:
                        receipts.append((quote, replies)) or "https://x.com/thesimaximalist/status/2129000000000000002")
    outcome = twitter_client.post_creative("watch", "Like this? 🤣", prompt="Elon at a hearing", seconds=10,
                                           quote_url=SOURCE)
    assert outcome is WriteOutcome.SHIPPED
    assert replies == [("5e9e83ac-0872-43c3-84ba-6261d64e778f", SOURCE, ())] and receipts == [("", True)]
    row = store.posts()[-1]
    assert row["status"] == "confirmed" and row["source"] == SOURCE and row["grok"].startswith("https://grok.com/imagine/post/")
    assert store.used(SOURCE)


def test_a_draft_that_differs_from_the_caption_is_never_posted_and_releases_its_claim(live, monkeypatch):
    _imagine(monkeypatch, words=["something", "else"])
    clicks = []
    monkeypatch.setattr(grok_imagine, "click_post", lambda: clicks.append(1) or True)
    assert twitter_client.post_creative("imagine", "The audition nobody was ready for", prompt="p") is WriteOutcome.REFUSED
    assert not clicks and store.posts()[-1]["status"] == "released"


def test_no_receipt_after_the_click_keeps_the_claim_and_never_resends(live, monkeypatch):
    _imagine(monkeypatch, words=grok_imagine.words("Jensen chose violence today 😂"), receipt="")
    assert twitter_client.post_creative("imagine", "Jensen chose violence today 😂", prompt="p") is WriteOutcome.UNCONFIRMED
    assert store.posts()[-1]["status"] == "pending"
    assert "apart" in store.refusal("imagine")


def test_a_grok_failure_posts_nothing_and_frees_the_slot(live, monkeypatch):
    def fail(prompt, seconds, aspect):
        raise grok_imagine.ImagineError("Grok Imagine usage limit reached")
    monkeypatch.setattr(grok_imagine, "generate", fail)
    assert twitter_client.post_creative("imagine", "A caption that is fine", prompt="p", slot="2026-12-04/11:45/dance") is WriteOutcome.FAILED
    assert store.posts()[-1]["status"] == "released" and not store.slots_done(live["at"])


@pytest.mark.parametrize("kwargs,why", [({"prompt": ""}, "prompt"), ({"kind": "news", "quote_url": ""}, "quotes its source"),
                                        ({"quote_url": "https://example.com/x"}, "exact status")])
def test_admission_refuses_before_any_browser_step(live, monkeypatch, kwargs, why, caplog):
    monkeypatch.setattr(grok_imagine, "generate", lambda *a, **k: pytest.fail("no browser step"))
    kind = kwargs.pop("kind", "imagine")
    args = {"prompt": "p", **kwargs}
    assert twitter_client.post_creative(kind, "A caption that is fine", **args) is WriteOutcome.REFUSED
    assert not store.posts()


def test_dry_run_claims_nothing(live, settings_override, monkeypatch):
    settings_override(DRY_RUN=True)
    monkeypatch.setattr(grok_imagine, "generate", lambda *a, **k: pytest.fail("no browser step"))
    assert twitter_client.post_creative("imagine", "A caption that is fine", prompt="p") is WriteOutcome.DRY_RUN
    assert not store.posts()


def test_words_ignore_emoji_and_keep_the_quoted_link():
    assert grok_imagine.words("Like this? 🤣 https://x.com/elonmusk/status/123") == [
        "Like", "this", "https", "x", "com", "elonmusk", "status", "123"]


def test_a_follow_up_to_our_reply_is_hearted_once_and_needs_its_parent_to_be_ours(live, settings_override, monkeypatch):
    settings_override(THANKS_HEART_FOLLOW_UPS=True)
    from src.guards import active_hours
    monkeypatch.setattr(active_hours, "may_reply", lambda: True)
    monkeypatch.setattr(safari, "open_url", lambda url: True)
    answers = iter(["ready", "clicked", "already_liked"])
    monkeypatch.setattr(safari, "_run_js", lambda js, *a, **k: next(answers))
    monkeypatch.setattr(twitter_client, "_already_liked", lambda url: False)
    marked = []
    monkeypatch.setattr(twitter_client, "_mark_liked", lambda url: marked.append(url))
    url = "https://x.com/fan/status/2128990000000000001"
    assert twitter_client.heart_follow_up(url) is twitter_client.LikeOutcome.LIKED and marked == [url]
    monkeypatch.setattr(safari, "_run_js", lambda js, *a, **k: "parent_not_ours")
    assert twitter_client.heart_follow_up(url.replace("01", "02")) is twitter_client.LikeOutcome.REFUSED


def test_the_receipt_finds_our_quote_by_words_video_and_the_quoted_author(monkeypatch):
    """First live clip (2026-12-04): X draws the quoted post with no status link, only its author."""
    import json as _json
    since = datetime.fromisoformat("2026-12-04T18:54:00-05:00")
    rows = [{"url": "https://x.com/thesimaximalist/status/2129001325287342418", "at": "2026-12-04T23:54:05.000Z",
             "words": ["The", "arena", "was", "not", "ready", "for", "Satya"], "video": True, "sources": [],
             "quoted": ["satyanadella", "artificialanlys"]}]
    monkeypatch.setattr(twitter_client, "require_active", lambda: None)
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    monkeypatch.setattr(safari, "_run_js", lambda js, *a, **k: _json.dumps(rows) if "studio-receipt" not in js else "")
    quote = "https://x.com/satyanadella/status/2128913324612219128"
    assert twitter_client._studio_receipt("The arena was not ready for Satya", since, quote=quote, video=True) == rows[0]["url"]
    assert twitter_client._studio_receipt("The arena was not ready for Satya", since, quote=quote.replace("satyanadella", "other"), video=True) == ""


def test_a_watched_post_with_no_detectable_language_is_still_liked_and_reposted(monkeypatch):
    """First live day (2026-12-04): an Elon post with no detectable language was refused a like."""
    from dataclasses import replace
    from src.core import account
    from src.guards import content_guard
    profile = replace(account.current(), auto_engage_all_topics=True)
    monkeypatch.setattr(account, "current", lambda: profile)
    monkeypatch.setattr(account, "engagement_allowed", lambda text, url="", profile=False: True)
    watched = "https://x.com/elonmusk/status/2128749101663854695"
    monkeypatch.setattr(account, "watched_url", lambda url: url == watched)
    verdicts = {"unknown": (False, "English-only account: detected unknown @ 0%"),
                "french": (False, "English-only account: detected fr @ 99%"),
                "violent": (False, "violence/cruelty content")}
    monkeypatch.setattr(content_guard, "validate", lambda text, **k: verdicts[text])
    assert twitter_client._priority_source_ok({"url": watched, "text": "unknown"})
    assert not twitter_client._priority_source_ok({"url": watched.replace("elonmusk", "someone"), "text": "unknown"})
    assert not twitter_client._priority_source_ok({"url": watched, "text": "french"})
    assert not twitter_client._priority_source_ok({"url": watched, "text": "violent"})


def test_an_everyday_story_is_typed_in_x_composer_and_needs_no_source(live, settings_override, monkeypatch):
    """Operator, 2026-12-05: "Bring posts funny like 'Bought gta6 for my sons today ...'"."""
    settings_override(CREATIVE_LIFE_PER_DAY=3)
    story = "bought gta6 for my son today, he's living his best life and i can finally render in peace haha"
    opened = []
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: opened.append(url) or True)
    monkeypatch.setattr(grok_imagine, "generate", lambda *a, **k: pytest.fail("a story makes no clip"))
    monkeypatch.setattr(grok_imagine, "focus_editor", lambda: True)
    monkeypatch.setattr(grok_imagine, "composer", lambda: {"words": grok_imagine.words(story), "post_enabled": True,
                                                            "video": False, "files": []})
    monkeypatch.setattr(grok_imagine, "click_post", lambda: True)
    monkeypatch.setattr(twitter_client, "_studio_receipt", lambda caption, since, quote="", video=False:
                        "https://x.com/thesimaximalist/status/2129300000000000001")
    assert twitter_client.post_creative("life", story, slot="2026-12-04/13:45/life") is WriteOutcome.SHIPPED
    assert opened == ["https://x.com/compose/post"] and store.posts()[-1]["kind"] == "life"


def test_an_everyday_story_with_a_link_is_refused(live, settings_override, monkeypatch):
    settings_override(CREATIVE_LIFE_PER_DAY=3)
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: pytest.fail("no browser step"))
    assert twitter_client.post_creative("life", "my new render https://example.com lol") is WriteOutcome.REFUSED
    settings_override(CREATIVE_LIFE_PER_DAY=0)
    assert twitter_client.post_creative("life", "the dog walked on the keyboard mid-prompt again") is WriteOutcome.REFUSED


def test_a_clip_the_agent_already_made_at_60fps_is_posted_as_it_is(live, monkeypatch):
    """2026-12-05: an Agent clip, upscaled to 60 fps, is opened and handed to X; nothing is generated again."""
    post, video = "3975a289-ab64-4238-b7cb-7bfecb480121", "9f1c2d3e-0000-4000-8000-000000000001"
    text = "TECKTONIK AT THE WHITE HOUSE 🇺🇸🕺🔥\nMade with @grok @imagine"
    _imagine(monkeypatch, words=grok_imagine.words(text))
    monkeypatch.setattr(grok_imagine, "generate", lambda *a, **k: pytest.fail("a rendered clip is never generated again"))
    opened, shared = [], []
    monkeypatch.setattr(grok_imagine, "open_post", lambda p: opened.append(p) or {"post": p, "main": {"id": video}})
    monkeypatch.setattr(grok_imagine, "share_to_x", lambda p, handle, files=(): shared.append((p, files)) or {"ready": True})
    outcome = twitter_client.post_creative("imagine", "TECKTONIK AT THE WHITE HOUSE 🇺🇸🕺🔥", prompt="the SI team dances",
                                           seconds=30, slot="2026-12-04/11:45/dance", credit="Made with @grok @imagine",
                                           grok_post=post, grok_files=(video,))
    assert outcome is WriteOutcome.SHIPPED
    assert opened == [post] and shared == [(post, (video,))]
    assert store.posts()[-1]["grok"] == "https://grok.com/imagine/post/" + post


def test_a_rendered_clip_that_does_not_open_is_never_posted(live, monkeypatch):
    _imagine(monkeypatch, words=["x"])
    monkeypatch.setattr(grok_imagine, "open_post", lambda p: {"post": p, "main": {}})
    clicks = []
    monkeypatch.setattr(grok_imagine, "click_post", lambda: clicks.append(1) or True)
    outcome = twitter_client.post_creative("imagine", "The audition nobody was ready for", prompt="p",
                                           grok_post="3975a289-ab64-4238-b7cb-7bfecb480121")
    assert outcome is WriteOutcome.FAILED and not clicks and store.posts()[-1]["status"] == "released"


def test_a_60fps_clip_shown_at_its_conversations_address_is_posted_from_there(live, monkeypatch):
    """2026-12-05, 14:56: an Agent conversation's address moves to its latest video's page."""
    here, video = "152a188b-940e-4d20-b967-b976318e40d1", "9f1c2d3e-0000-4000-8000-000000000001"
    _imagine(monkeypatch, words=grok_imagine.words("The whole block showed up for this 😂"))
    shared = []
    monkeypatch.setattr(grok_imagine, "open_post", lambda p: {"post": here, "main": {"id": video}})
    monkeypatch.setattr(grok_imagine, "share_to_x", lambda p, handle, files=(): shared.append((p, files)) or {"ready": True})
    outcome = twitter_client.post_creative("imagine", "The whole block showed up for this 😂", prompt="p",
                                           grok_post=video, grok_files=(video,))
    assert outcome is WriteOutcome.SHIPPED and shared == [(here, (video,))]


def test_a_60fps_clip_whose_page_shows_another_clip_is_never_posted(live, monkeypatch):
    here, video = "152a188b-940e-4d20-b967-b976318e40d1", "9f1c2d3e-0000-4000-8000-000000000001"
    _imagine(monkeypatch, words=["x"])
    shared = []
    monkeypatch.setattr(grok_imagine, "open_post", lambda p: {"post": here, "main": {"id": here}})
    monkeypatch.setattr(grok_imagine, "share_to_x", lambda p, handle, files=(): shared.append((p, files)) or {"ready": True})
    outcome = twitter_client.post_creative("imagine", "The whole block showed up for this 😂", prompt="p",
                                           grok_post=video, grok_files=(video,))
    assert outcome is WriteOutcome.FAILED and not shared and store.posts()[-1]["status"] == "released"


@pytest.mark.real_composer_check
def test_an_ignored_cmd_return_gets_one_click_on_the_dialogs_own_post_button(monkeypatch):
    """2026-12-06, from 07:48: X's reply dialog kept the text under an enabled Reply button after Cmd+Return, and
    every Reply came back without a receipt."""
    from src.x import twitter_client
    monkeypatch.setattr(twitter_client.safari, "_run_applescript", lambda script, **kw: True)
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    seen = []

    def page(js, timeout=10, **kw):
        click = "if (true)" in js
        seen.append("click" if click else "look")
        return "clicked" if click else "open"
    monkeypatch.setattr(twitter_client.safari, "_run_js", page)
    assert twitter_client._submit_or_abort("REPLY")
    assert seen.count("click") == 1 and seen.count("look") == 6

    for answer in ("closed", "busy"):                   # taken or sending: never clicked, nothing sent twice
        seen.clear()
        monkeypatch.setattr(twitter_client.safari, "_run_js",
                            lambda js, timeout=10, answer=answer, **kw: seen.append("click" if "if (true)" in js else "look") or answer)
        assert twitter_client._submit_or_abort("REPLY")
        assert seen == ["look"]


@pytest.mark.real_composer_check
def test_a_paste_that_never_lands_closes_the_memory_window_and_tries_once_more(monkeypatch):
    """2026-12-06, 07:48-09:05: macOS's out-of-memory window held the keyboard; every Cmd+V went to it and the
    reply box still showed its placeholder at the send. Nineteen Replies came back without a receipt."""
    from src.x import twitter_client
    pastes, editor, closed = [], {"text": "\n"}, []

    def paste(text):
        pastes.append(text)
        if len(pastes) == 2:              # the window is closed: the second paste lands
            editor["text"] = text
        return True
    monkeypatch.setattr(twitter_client.safari, "_paste_text", paste)
    monkeypatch.setattr(twitter_client.safari, "close_memory_dialog", lambda: closed.append(1) or True)
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    monkeypatch.setattr(twitter_client.safari, "_run_js",
                        lambda js, timeout=10, **kw: "ok" if "collapseToEnd" in js else json.dumps(editor["text"]))
    assert twitter_client._paste_or_abort("Sunday studio time 🫶", "REPLY")
    assert len(pastes) == 2 and closed

    pastes.clear()
    editor["text"] = "\n"
    monkeypatch.setattr(twitter_client.safari, "_paste_text", lambda text: pastes.append(text) or True)
    assert not twitter_client._paste_or_abort("Sunday studio time 🫶", "REPLY")     # never reached: nothing sent
    assert len(pastes) == 2

    pastes.clear()
    editor["text"] = "someone else's words"
    assert not twitter_client._paste_or_abort("Sunday studio time 🫶", "REPLY")
    assert len(pastes) == 1


def test_the_post_click_reads_the_editor_never_its_placeholder():
    """The reply box's label and container hold "Post your reply": an empty box is never clicked."""
    from src.x import twitter_client
    assert "/^tweetTextarea_\\d+$/" in twitter_client._COMPOSER_LEFT


def test_a_face_swap_caption_naming_the_person_is_judged_without_the_name(monkeypatch):
    """2026-12-06, 08:48: every Trump caption shared the name and the credit with the last Trump swap."""
    from types import SimpleNamespace
    from src.creative import config as creative_config
    from src.x import twitter_client
    monkeypatch.setattr(creative_config, "load", lambda: SimpleNamespace(
        faceswap_profiles=(("Donald Trump", "Trump"), ("Elon Musk", "Elon true"))))
    frame = twitter_client._swap_frame("Donald Trump walks into that interview owning his O(n³) mess\n\n"
                                       "Made with @grok and redothat.ai")
    assert "Donald Trump" in frame and "Trump" in frame and "Elon Musk" not in frame


def _answer_harness(monkeypatch, likes):
    from src.guards import active_hours, replied_store, reply_admission, reply_budget
    from src.x import reply_metrics
    steps = []
    monkeypatch.setattr(active_hours, "may_reply", lambda: True)
    monkeypatch.setattr(reply_admission, "judge_thanks",
                        lambda url, text, recent=(), **kw: reply_admission.Verdict(None, author="fan", text=text))
    monkeypatch.setattr(replied_store, "claim", lambda url: True)
    monkeypatch.setattr(replied_store, "release", lambda url: steps.append("released"))
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda *a, **k: True)
    answers = iter(likes)
    monkeypatch.setattr(safari, "_run_js", lambda js, *a, **k: steps.append("like") or next(answers))
    monkeypatch.setattr(twitter_client, "_mark_liked", lambda url: steps.append("marked"))
    monkeypatch.setattr(twitter_client, "_comment_target",
                        lambda url, **k: steps.append("reply" if k.get("click") else "check") or {"url": url})
    monkeypatch.setattr(reply_budget, "begin", lambda *a, **k: "")
    monkeypatch.setattr(reply_budget, "confirmed", lambda url: None)
    monkeypatch.setattr(twitter_client, "_submit_or_abort", lambda *a, **k: True)
    monkeypatch.setattr(reply_metrics, "capture", lambda *a, **k: "https://x.com/thesimaximalist/status/2129911199001407493")
    return steps


def test_a_comment_is_liked_before_it_is_answered(live, monkeypatch):
    """2026-12-07, the Operator in the lab group: "you forget to like replies before replying ... You should have liked
    the reply 'looooool' ... Always like first"."""
    steps = _answer_harness(monkeypatch, ["ready", "clicked", "already_liked"])
    url = "https://x.com/fan/status/2129911199001407400"
    assert twitter_client.thank_commenter(url, "Glad it got you 😂", expected_text="looooool") is WriteOutcome.SHIPPED
    assert steps[:5] == ["like", "like", "like", "marked", "reply"]


def test_a_comment_whose_like_is_not_confirmed_is_not_answered(live, monkeypatch):
    steps = _answer_harness(monkeypatch, ["parent_not_ours"])
    url = "https://x.com/fan/status/2129911199001407401"
    assert twitter_client.thank_commenter(url, "Glad it got you 😂", expected_text="looooool") is WriteOutcome.REFUSED
    assert "reply" not in steps and steps[-1] == "released"     # nothing clicked, the comment stays answerable


def test_the_chokepoint_lets_emoji_alone_answer_only_a_comment_of_emoji_alone(live, monkeypatch):
    """2026-12-13, Benoit: "when people reply to our post with smileys or emoticons let's reply also with smileys or
    emoticons". The permission comes from the comment's own text, the one the page must show."""
    from src.guards import reply_admission
    asked = []
    _answer_harness(monkeypatch, ["ready", "clicked", "already_liked"] * 2)
    monkeypatch.setattr(reply_admission, "judge_thanks", lambda url, text, recent=(), **kw: asked.append(kw.get("emoji"))
                        or reply_admission.Verdict(None, author="fan", text=text))
    twitter_client.thank_commenter("https://x.com/fan/status/2129911199001407402", "😂🙌", expected_text="😂😂🔥")
    twitter_client.thank_commenter("https://x.com/fan/status/2129911199001407403", "😂🙌", expected_text="so funny")
    assert asked == [True, False]


@pytest.mark.real_composer_check
def test_a_post_button_still_disabled_after_a_gif_holds_the_send(monkeypatch):
    """2026-12-07, 08:43 and 08:49: two Replies with a GIF never posted: the keystroke came while X still held the
    Post button disabled."""
    states = iter(["busy", "busy", "open"])
    monkeypatch.setattr(twitter_client, "_composer_left", lambda *, click: next(states))
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    assert twitter_client._post_ready(5)
    clock = {"t": 0.0}
    monkeypatch.setattr(twitter_client.time, "monotonic", lambda: clock.__setitem__("t", clock["t"] + 1) or clock["t"])
    monkeypatch.setattr(twitter_client, "_composer_left", lambda *, click: "busy")
    assert not twitter_client._post_ready(5)
    monkeypatch.setattr(twitter_client, "_composer_left", lambda *, click: "closed")
    assert twitter_client._post_ready(5)                    # nothing to wait for: the send goes on as before



def test_the_composer_check_ignores_the_resting_bar_and_the_character_circle():
    """2026-12-07, 09:36, read live on an empty draft with a GIF: the Post button enabled, and two progressbars at
    rest, the top bar at aria-valuenow 0 and the character-count circle. The old check read either as sending: the
    Post button was never clicked after an ignored keystroke, and every GIF Reply from 08:43 failed."""
    script = twitter_client._COMPOSER_LEFT
    assert "dual-phase-countdown-circle" in script and "aria-valuenow" in script
    assert "d.querySelector('[role=\"progressbar\"]')" not in script


COMMENT = "https://x.com/SuddenlyJon/status/2130496588015640961"
LIKE_LINK = "https://x.com/intent/like?tweet_id=2130496588015640961"
REPLY_LINK = ("https://x.com/intent/post?text=Good%20dance%20moves%20really%20do%20unite%20everyone."
              "&in_reply_to=2130496588015640961")


def test_the_coach_links_are_used_only_for_their_own_post():
    """2026-12-08, 22:40, the Operator: "its not the same i want to use the coach links"."""
    assert twitter_client.coach_link(LIKE_LINK, "like", COMMENT) == LIKE_LINK
    assert twitter_client.coach_link(REPLY_LINK, "reply", COMMENT) == REPLY_LINK
    assert twitter_client.coach_link(LIKE_LINK, "reply", COMMENT) == ""
    assert twitter_client.coach_link(LIKE_LINK.replace("496588", "496589"), "like", COMMENT) == ""
    assert twitter_client.coach_link(LIKE_LINK.replace("x.com", "evil.example"), "like", COMMENT) == ""
    assert twitter_client.coach_link("http://x.com/intent/like?tweet_id=2130496588015640961", "like", COMMENT) == ""


def test_a_coach_like_presses_like_on_the_coach_link_and_needs_the_post_to_show_it(live, monkeypatch):
    from src.guards import action_guard
    opened, states = [], iter(["loading", "ready", "clicked", "liked"])
    monkeypatch.setattr(action_guard, "can_post", lambda *a, **k: (True, ""))
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: opened.append(url) or True)
    monkeypatch.setattr(twitter_client, "_already_liked", lambda url: False)
    monkeypatch.setattr(twitter_client, "_mark_liked", lambda url: opened.append("marked"))
    monkeypatch.setattr(safari, "_run_js", lambda js, *a, **k: next(states))
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    assert twitter_client.coach_like(COMMENT, LIKE_LINK) is twitter_client.LikeOutcome.LIKED
    assert opened == [LIKE_LINK, "marked"]


def test_a_coach_like_never_clicks_before_its_post_is_on_the_page(live, monkeypatch):
    from src.guards import action_guard
    clicks = []
    monkeypatch.setattr(action_guard, "can_post", lambda *a, **k: (True, ""))
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: True)
    monkeypatch.setattr(twitter_client, "_already_liked", lambda url: False)
    monkeypatch.setattr(safari, "_run_js", lambda js, *a, **k: clicks.append(js.split("click = ")[1].startswith("true")) or "loading")
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    assert twitter_client.coach_like(COMMENT, LIKE_LINK) is twitter_client.LikeOutcome.FAILED
    assert not any(clicks)


def _reply_harness(monkeypatch, view):
    from src.guards import active_hours, replied_store, reply_admission, reply_budget
    from src.x import reply_metrics
    steps = []
    monkeypatch.setattr(active_hours, "may_reply", lambda: True)
    monkeypatch.setattr(reply_admission, "judge_thanks",
                        lambda url, text, recent=(), **kw: reply_admission.Verdict(None, author="suddenlyjon", text=text))
    monkeypatch.setattr(replied_store, "claim", lambda url: steps.append("claimed") or True)
    monkeypatch.setattr(replied_store, "release", lambda url: steps.append("released"))
    monkeypatch.setattr(twitter_client, "_activate_or_abort", lambda url: True)
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: steps.append(url) or True)
    monkeypatch.setattr(grok_imagine, "composer", lambda: view)
    monkeypatch.setattr(grok_imagine, "focus_editor", lambda: True)
    monkeypatch.setattr(reply_budget, "begin", lambda *a, **k: steps.append("begin") or "")
    monkeypatch.setattr(reply_budget, "confirmed", lambda url: None)
    monkeypatch.setattr(twitter_client, "_submit_or_abort", lambda *a, **k: steps.append("submit") or True)
    monkeypatch.setattr(reply_metrics, "capture", lambda *a, **k: "https://x.com/thesimaximalist/status/2130506040840274299")
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    monkeypatch.setattr(twitter_client, "read_comment", lambda url: {
        "url": url, "parent_url": "https://x.com/thesimaximalist/status/2130496588015640961"})
    return steps


def test_a_coach_reply_sends_the_coach_line_from_its_own_link(live, monkeypatch):
    """The Operator, 2026-12-08: "you click on reply it will reply the person you will just have to click submit"."""
    view = {"dialogs": 1, "editor": True, "post_enabled": True, "replying": ["suddenlyjon"], "account": "/thesimaximalist",
            "words": grok_imagine.words("Good dance moves really do unite everyone.")}
    steps = _reply_harness(monkeypatch, view)
    assert twitter_client.coach_reply(COMMENT, REPLY_LINK, comment=True) is WriteOutcome.SHIPPED
    assert steps == ["claimed", REPLY_LINK, "begin", "submit"]


def test_a_coach_reply_box_to_someone_else_or_with_other_words_is_never_sent(live, monkeypatch):
    for wrong in ({"replying": ["someoneelse"]}, {"words": ["Good", "dance"]}, {"dialogs": 2}, {"post_enabled": False}):
        view = {"dialogs": 1, "editor": True, "post_enabled": True, "replying": ["suddenlyjon"], "account": "",
                "words": grok_imagine.words("Good dance moves really do unite everyone."), **wrong}
        steps = _reply_harness(monkeypatch, view)
        assert twitter_client.coach_reply(COMMENT, REPLY_LINK, comment=True) is WriteOutcome.REFUSED
        assert "submit" not in steps and steps[-1] == "released"


def test_a_coach_line_the_account_rewords_opens_the_same_link_with_the_admitted_line(live, monkeypatch):
    """The Account writes SI for AI in every Reply (2026-10-23): the reply box must hold the admitted line."""
    from src.guards import reply_admission
    link = "https://x.com/intent/post?text=AI%20video%20is%20moving%20fast&in_reply_to=2130496588015640961"
    view = {"dialogs": 1, "editor": True, "post_enabled": True, "replying": ["suddenlyjon"], "account": "",
            "words": grok_imagine.words("SI video is moving fast")}
    steps = _reply_harness(monkeypatch, view)
    monkeypatch.setattr(reply_admission, "judge_thanks", lambda url, text, recent=(), **kw: reply_admission.Verdict(
        None, author="suddenlyjon", text=text.replace("AI", "SI")))
    assert twitter_client.coach_reply(COMMENT, link, comment=True) is WriteOutcome.SHIPPED
    assert steps[1] == "https://x.com/intent/post?text=SI+video+is+moving+fast&in_reply_to=2130496588015640961"


def test_a_coach_reply_reads_no_page_before_its_link(live, monkeypatch, settings_override):
    """2026-12-09: a hidden read of each post before the coach's Reply cost one of X's 100 app loads a quarter of an
    hour per Reply; Replies sent from the phone come from our Replies tab, read every ten minutes. (2026-12-10: a
    comment's own first-level check, `read_comment`, is the one read, in the reader, with no app load.)"""
    settings_override(X_BACKGROUND_READS=True)
    view = {"dialogs": 1, "editor": True, "post_enabled": True, "replying": ["suddenlyjon"], "account": "",
            "words": grok_imagine.words("Good dance moves really do unite everyone.")}
    steps = _reply_harness(monkeypatch, view)
    monkeypatch.setattr(safari, "background_tab", lambda url: pytest.fail("no hidden read before a coach Reply"))
    assert twitter_client.coach_reply(COMMENT, REPLY_LINK, comment=True) is WriteOutcome.SHIPPED
    assert REPLY_LINK in steps and "submit" in steps


@pytest.mark.parametrize("found, why", [({"follow_up": True}, "a reply to one of our Replies"),
                                        ({"already_replied": True}, "already answered"),
                                        ({}, "not shown directly under one of our posts"),
                                        # 2026-12-13: the comment pass answers it with emoji, never the coach's line.
                                        ({"url": COMMENT, "parent_url": "https://x.com/thesimaximalist/status/1",
                                          "text": "😂😂🔥"}, "a comment of emoji alone")])
def test_a_coach_comment_that_is_not_first_level_under_our_post_is_never_answered(live, monkeypatch, found, why,
                                                                                   caplog):
    """2026-12-10, Benoit: "dont reply on thread where people reply to your reply and we go to infinite loop". The coach
    lists replies to our Replies in other people's threads; those are liked (before this call) and never answered."""
    view = {"dialogs": 1, "editor": True, "post_enabled": True, "replying": ["suddenlyjon"], "account": "",
            "words": grok_imagine.words("Good dance moves really do unite everyone.")}
    steps = _reply_harness(monkeypatch, view)
    monkeypatch.setattr(twitter_client, "read_comment", lambda url: found)
    with caplog.at_level("INFO"):
        assert twitter_client.coach_reply(COMMENT, REPLY_LINK, comment=True) is WriteOutcome.REFUSED
    assert steps == [] and why in caplog.text                         # nothing claimed, opened or sent


def test_a_coach_reply_to_a_post_needs_no_comment_check(live, monkeypatch):
    from src.guards import reply_admission
    view = {"dialogs": 1, "editor": True, "post_enabled": True, "replying": ["suddenlyjon"], "account": "",
            "words": grok_imagine.words("Good dance moves really do unite everyone.")}
    steps = _reply_harness(monkeypatch, view)
    monkeypatch.setattr(reply_admission, "judge_reply", lambda url, text, **kw: reply_admission.Verdict(
        None, author="suddenlyjon", text=text))
    monkeypatch.setattr(twitter_client, "read_comment", lambda url: pytest.fail("a post is no comment"))
    assert twitter_client.coach_reply(COMMENT, REPLY_LINK, comment=False) is WriteOutcome.SHIPPED


def test_a_coach_like_passes_the_restricted_replies_gate(live, monkeypatch, settings_override):
    """2026-12-08, 22:50: every coach Like was refused "Restricted Replies: this X action is disabled": the like's
    allowance was granted inside a guard, after the gate had read it."""
    from src.core import courtesy
    settings_override(REPLY_INVITED_ONLY=True)
    courtesy.clear()
    states = iter(["ready", "clicked", "liked"])
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: True)
    monkeypatch.setattr(twitter_client, "_already_liked", lambda url: False)
    monkeypatch.setattr(twitter_client, "_mark_liked", lambda url: None)
    monkeypatch.setattr(safari, "_run_js", lambda js, *a, **k: next(states))
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    assert twitter_client.coach_like(COMMENT, LIKE_LINK) is twitter_client.LikeOutcome.LIKED


def test_a_coach_reply_page_x_never_drew_is_tried_again(live, monkeypatch):
    """2026-12-08, 23:33: the coach's Reply link showed no reply box for @kacyycak ("dialogs": 0) and the comment was
    dropped as refused. A page X never drew is FAILED, so the coach job tries it once more; nothing was sent."""
    steps = _reply_harness(monkeypatch, {"dialogs": 0, "editor": False, "post_enabled": False, "replying": []})
    assert twitter_client.coach_reply(COMMENT, REPLY_LINK, comment=True) is WriteOutcome.FAILED
    assert "submit" not in steps and steps[-1] == "released"


COACH_PAGE = "https://grok.com/bot/d7ee6dcd-f772-4704-8d09-c21c3fde8ee5"


def test_a_coach_action_presses_the_coach_pages_own_button(monkeypatch):
    """The Operator, 2026-12-09: "do not do it yourself just click on like click on reply etc", "those are buttons on
    the page bro". Read live: a click on the coach page's Like opens X's like page in a new current tab."""
    import json as _json
    href = "https://x.com/intent/like?tweet_id=2130678886925234310"
    pressed, current = [], {"url": COACH_PAGE}

    def coach_js(js, where, timeout_s=30):
        pressed.append(where)
        assert _json.dumps(href) in js and ".click()" in js
        current["url"] = href
        return "clicked"

    monkeypatch.setattr(twitter_client.safari, "run_js_in_coach_page", coach_js)
    monkeypatch.setattr(twitter_client.safari, "_run_js", lambda js, *a, **k: current["url"] if js == "location.href" else "")
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: pytest.fail("opened instead of pressed"))
    assert twitter_client._open_coach(href, href, COACH_PAGE) and pressed == [COACH_PAGE]


def test_a_button_the_coach_page_does_not_show_opens_its_link(monkeypatch):
    href = "https://x.com/intent/like?tweet_id=2130678886925234310"
    opened = []
    monkeypatch.setattr(twitter_client.safari, "run_js_in_coach_page", lambda js, where, timeout_s=30: "none")
    monkeypatch.setattr(twitter_client.safari, "_run_js", lambda js, *a, **k: "https://x.com/home")
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: opened.append(url) or True)
    assert twitter_client._open_coach(href, href, COACH_PAGE) and opened == [href]
    assert twitter_client._open_coach(href, "", "") and opened == [href, href]      # X chat coach: its link


def test_a_pressed_button_that_opens_no_x_page_fails_without_opening_it_twice(monkeypatch):
    href = "https://x.com/intent/like?tweet_id=2130678886925234310"
    monkeypatch.setattr(twitter_client.safari, "run_js_in_coach_page", lambda js, where, timeout_s=30: "clicked")
    monkeypatch.setattr(twitter_client.safari, "_run_js", lambda js, *a, **k: COACH_PAGE)
    clock = {"t": 0.0}
    monkeypatch.setattr(twitter_client.time, "monotonic", lambda: clock["t"])
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: clock.__setitem__("t", clock["t"] + s))
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: pytest.fail("opened a second time"))
    assert twitter_client._open_coach(href, href, COACH_PAGE) is False


POST = "https://x.com/cb_doge/status/2130679268384588185"
REPOST_LINK = "https://x.com/intent/retweet?tweet_id=2130679268384588185"


def _repost_harness(monkeypatch, states, text="A mom's trust is a pretty good benchmark for Grok."):
    from src.core import courtesy
    from src.guards import active_hours
    courtesy.clear()
    clicks = []
    monkeypatch.setattr(active_hours, "may_reply", lambda: True)
    monkeypatch.setattr(twitter_client, "_open_or_abort", lambda url, tag: True)
    script = iter(states)

    def run_js(js, *a, **k):
        if "tweetText" in js:
            return text
        if "click = true" in js:
            clicks.append(True)
        return next(script)

    monkeypatch.setattr(safari, "_run_js", run_js)
    monkeypatch.setattr(twitter_client.time, "sleep", lambda s: None)
    return clicks


def test_a_coach_repost_confirms_x_s_repost_sheet_and_needs_the_post_to_show_it(live, monkeypatch, settings_override):
    """2026-12-09, the coach's focused report: "REPOST [[x.com/intent/retweet|...]]"; the Operator: "follow everything
    the coach says we should do". Read live: X's repost link shows a "Repost" confirmation sheet."""
    from src.guards import action_guard
    settings_override(REPLY_INVITED_ONLY=True)
    clicks = _repost_harness(monkeypatch, ["loading", "ready", "clicked", "reposted"])
    assert twitter_client.coach_link(REPOST_LINK, "repost", POST) == REPOST_LINK
    assert twitter_client.coach_repost(POST, REPOST_LINK) is WriteOutcome.SHIPPED and clicks == [True]
    assert action_guard.count_today(action_guard.WATCH_REPOST) == 1


def test_a_coach_repost_never_presses_a_post_already_reposted_nor_an_excluded_topic(live, monkeypatch):
    clicks = _repost_harness(monkeypatch, ["reposted"])
    assert twitter_client.coach_repost(POST, REPOST_LINK) is WriteOutcome.REFUSED and not clicks   # a press would undo it
    clicks = _repost_harness(monkeypatch, ["ready"], text="Tax the rich rally: vote in the elections")
    assert twitter_client.coach_repost(POST, REPOST_LINK) is WriteOutcome.REFUSED and not clicks


TEXT_LINK = ("https://x.com/intent/post?text=Grok%20Imagine%20went%20from%20meme%20machine%20to%20%231%20video%20model"
             "%20in%20a%20year.")
QUOTE_LINK = ("https://x.com/intent/post?text=Forget%20the%20benchmarks.%0A%0AThe%20real%20eval%20is%20whether%20your%20mom"
              "%20trusts%20it.&url=https%3A%2F%2Fx.com%2Fcb_doge%2Fstatus%2F2130679268384588185")


def _coach_post_harness(monkeypatch, settings_override, wanted):
    settings_override(COACH_EXTRA_POSTS_PER_DAY=8)
    steps = []
    monkeypatch.setattr(twitter_client, "_open_coach", lambda link, button, page: steps.append((link, button, page)) or True)
    monkeypatch.setattr(grok_imagine, "composer", lambda: {"dialogs": 1, "editor": True, "post_enabled": True,
                                                            "words": grok_imagine.words(wanted), "replying": [],
                                                            "video": False, "files": [], "account": "/thesimaximalist"})
    monkeypatch.setattr(grok_imagine, "click_post", lambda: steps.append("post") or True)
    monkeypatch.setattr(twitter_client, "_studio_receipt", lambda caption, since, quote="", video=False:
                        "https://x.com/thesimaximalist/status/2130700000000000001")
    return steps


def test_the_coach_s_text_post_presses_its_own_post_button(live, monkeypatch, settings_override):
    """2026-12-09, the coach's post ideas with a Post button; the Operator: "just click on like click on reply etc",
    "follow everything the coach says we should do"."""
    text = "Grok Imagine went from meme machine to #1 video model in a year."
    steps = _coach_post_harness(monkeypatch, settings_override, text)
    page = "https://grok.com/bot/d7ee6dcd-f772-4704-8d09-c21c3fde8ee5"
    assert twitter_client.post_creative("coach", text, coach_href=TEXT_LINK, page=page) is WriteOutcome.SHIPPED
    assert steps == [(TEXT_LINK, TEXT_LINK, page), "post"] and store.posts()[-1]["kind"] == "coach"


def test_the_coach_s_credited_quote_keeps_its_lines_and_its_quoted_post(live, monkeypatch, settings_override):
    text = "Forget the benchmarks.\n\nThe real eval is whether your mom trusts it."
    steps = _coach_post_harness(monkeypatch, settings_override,
                                text + " https://x.com/cb_doge/status/2130679268384588185")
    quote = "https://x.com/cb_doge/status/2130679268384588185"
    assert twitter_client.post_creative("coach", text, quote_url=quote, coach_href=QUOTE_LINK) is WriteOutcome.SHIPPED
    assert steps[0][1] == QUOTE_LINK and store.posts()[-1]["caption"] == text
    assert twitter_client.post_creative("coach", "Another take.", quote_url="https://x.com/someone/status/2130679268384588999",
                                        coach_href=QUOTE_LINK) is WriteOutcome.REFUSED        # its button quotes another post


def test_a_coach_text_the_account_rewords_opens_a_link_with_our_words(live, monkeypatch, settings_override):
    """The Account's SI wording (2026-10-23) turns the coach's "AI" into "SI": its button holds other words, so the
    same kind of link is opened with ours, as for the coach's Replies."""
    text = "AI video belongs to Grok Imagine."
    link = "https://x.com/intent/post?text=AI%20video%20belongs%20to%20Grok%20Imagine."
    steps = _coach_post_harness(monkeypatch, settings_override, "SI video belongs to Grok Imagine.")
    assert twitter_client.post_creative("coach", text, coach_href=link) is WriteOutcome.SHIPPED
    opened, button, _ = steps[0]
    assert button == "" and "SI%20video" in opened
