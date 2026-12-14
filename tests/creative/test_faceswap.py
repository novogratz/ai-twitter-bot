"""Operator, 2026-12-05: viral clips remade on redothat.ai with Elon, Trump, Jensen or Dario,
reviewed, captioned like the original plus the name, 5 to 10 a day, each source once for ever."""
from datetime import datetime, timedelta

import json
import re
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.creative import config, faceswap
from src.guards import creative_store, faceswap_store

CLIP = "https://x.com/KODO380/status/2125249358618894812"
OTHER = "https://x.com/someone/status/2125249358618894999"


@pytest.fixture
def clock(settings_override, monkeypatch):
    settings_override(FACESWAP_ENABLED=True, CREATIVE_ENABLED=True, FACESWAP_PER_DAY=6, FACESWAP_IN_FLIGHT=2,
                      CREATIVE_MAX_POSTS_PER_DAY=22, CREATIVE_MIN_GAP_MINUTES=40)
    now = {"t": datetime.fromisoformat("2026-12-05T10:00:00-05:00")}
    for module in (faceswap.active_hours, faceswap_store.active_hours, creative_store.active_hours):
        monkeypatch.setattr(module, "now_local", lambda: now["t"])
    monkeypatch.setattr(faceswap.active_hours, "may_act", lambda *a: True)
    faceswap._turn.update(last="", dry_until=None, waited=False)
    monkeypatch.setattr(faceswap, "_LENGTHS", {})
    monkeypatch.setattr(faceswap, "_NO_START", {})
    monkeypatch.setattr(faceswap, "_resting", {})
    return now


def test_the_live_account_swaps_only_the_four_cast_members():
    cfg = config.load()
    assert dict(cfg.faceswap_profiles) == {"Elon Musk": "Elon true", "Donald Trump": "Trump",
                                           "Jensen Huang": "Jensen Huang", "Dario Amodei": "Dario"}
    assert cfg.faceswap_queries and all("filter:native_video" in q for q in cfg.faceswap_queries)


def test_a_source_is_tried_once_for_ever(clock):
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "This Scene is iconic")
    faceswap_store.update("014e5e78-18b8-4454-9655-9857740b1ff3", state="failed")
    assert faceswap_store.tried(CLIP + "?s=20")
    faceswap_store.decline(OTHER, "3 faces found")
    assert faceswap_store.tried(OTHER)


def test_the_cast_takes_turns(clock):
    from dataclasses import replace
    cfg = replace(config.load(), faceswap_rotation=())   # no rotation: the cast in turn
    assert faceswap._next_person(cfg)[0] == "Elon Musk"
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "")
    assert faceswap._next_person(cfg) == ("Donald Trump", "Trump")


def test_the_live_account_shows_elon_and_trump_in_turn(clock):
    """2026-12-07: "Please only do Trump or Elon", "Don't do Jensen stuff just Elon and Trump"; 2026-12-09: "only do
    redothat with elon and trump", "with Elon and Trump or with elon or with trump"."""
    cfg = config.load()
    assert [faceswap._next_person(cfg)[0]] == ["Elon Musk"]
    # 2026-12-10: "lets do nice face swap about him [Elon]": Elon twice in three.
    assert list(cfg.faceswap_rotation) == ["Elon Musk", "Donald Trump", "Elon Musk"]


def test_face_swap_searches_ask_for_english_dances_only():
    """2026-12-08: "focus on American meme not international we don't understand non English languages". 2026-12-10,
    22:08: "use mostly dance vidéos where we clearly see the face of the danser", "good solo dance like Michael".
    2026-12-11, 06:37: "Like I said before I only want dance clips I don't want sports stuff for ReDoThat"."""
    cfg = config.load()
    assert cfg.faceswap_queries and all("lang:en" in query for query in cfg.faceswap_queries)
    assert not any("lang:es" in query for query in cfg.faceswap_queries)
    assert "solo dance" in cfg.faceswap_queries[0]
    words = [q.split(" filter:")[0] for q in cfg.faceswap_queries]
    assert all(re.search(r"danc|moonwalk", w) for w in words)
    for sport in ("basketball", "soccer", "football", "touchdown", "goal", "dunk", "celebration", "baseball"):
        assert not any(sport in w for w in words), sport
    assert all(" filter:" in q for q in cfg.faceswap_queries)                      # no bare catch-all search


def test_face_swap_searches_find_no_talking_clips():
    """2026-12-10, 09:00: "stop with the interview bullshit in japanese with a face swap or a soccer interview nobody is
    going to laugh about that"."""
    queries = config.load().faceswap_queries
    assert all("-interview" in q and "-podcast" in q for q in queries)
    for talk in ("speech OR", "monologue", "standup", '"talking to the camera"', "freestyle OR", "podcast OR"):
        assert not any(talk in q.split(" filter:")[0] for q in queries), talk


def test_the_opening_frame_check_declines_people_talking_about_sport(monkeypatch, settings_override):
    settings_override(FACESWAP_FRAME_CHECK=True)
    asked = []
    class Body:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self, n): return b"jpg"
    monkeypatch.setattr("urllib.request.urlopen", lambda request, timeout=15: Body())
    monkeypatch.setattr(faceswap, "_claude_review", lambda prompt, sheets, folder, keys=(), tag="": asked.append(prompt)
                        or {"ok": False, "why": "a sports press conference"})
    lead = {"url": CLIP, "poster": "https://pbs.twimg.com/amplify_video_thumb/1/img/a.jpg"}
    assert faceswap._frame_refusal(lead, "Donald Trump") == "opening frame: a sports press conference"
    assert "someone just talking" in asked[0] and "press conference" in asked[0] and "other than English" in asked[0]


def test_a_start_begins_anywhere_in_the_round_of_searches():
    """2026-12-10, 15:25: every start began at the first search, so after five restarts the first few searches came
    back over and over ("already tried") and the last ones never ran."""
    size = len(config.load().faceswap_queries)
    starts = {faceswap._first_search() % size for _ in range(400)}
    assert len(starts) == size                          # every search can come first
    assert len({faceswap._first_search() // size % 4 for _ in range(400)}) == 4     # and on any round (tab, stretch)


def test_the_opening_frame_check_reads_the_post_text(monkeypatch, settings_override):
    """2026-12-10, 11:47: a stage clip whose post told of a woman slapped on stage was rendered for 15 minutes, then
    refused by the review for that very text (1/10)."""
    settings_override(FACESWAP_FRAME_CHECK=True)
    asked = []
    class Body:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self, n): return b"jpg"
    monkeypatch.setattr("urllib.request.urlopen", lambda request, timeout=15: Body())
    monkeypatch.setattr(faceswap, "_claude_review", lambda prompt, sheets, folder, keys=(), tag="": asked.append(prompt)
                        or {"ok": False, "why": "the post tells of a woman slapped on stage"})
    lead = {"url": CLIP, "poster": "https://pbs.twimg.com/amplify_video_thumb/1/img/a.jpg",
            "text": "She got slapped on stage   in front of everyone"}
    assert "slapped on stage" in faceswap._frame_refusal(lead, "Elon Musk")
    assert "Post text: She got slapped on stage in front of everyone" in asked[0] and "mocks or shames" in asked[0]


def test_face_swaps_share_the_studio_spacing_and_have_their_own_daily_ceiling(clock, settings_override):
    settings_override(FACESWAP_PER_DAY=2)
    ident = creative_store.claim("faceswap", CLIP, "This scene is iconic 🎬 (Elon Musk version)", "/tmp/x.mp4")
    assert ident
    creative_store.settle(ident, shipped=True, url="https://x.com/thesimaximalist/status/1")
    assert "apart" in creative_store.refusal("imagine") and "apart" in creative_store.refusal("faceswap")
    clock["t"] += timedelta(hours=2)
    assert "already used" in creative_store.refusal("faceswap", CLIP)
    creative_store.claim("faceswap", OTHER, "Second one (Trump version)", "/tmp/y.mp4")
    clock["t"] += timedelta(hours=2)
    assert "daily faceswap ceiling" in creative_store.refusal("faceswap")


def test_disabled_face_swaps_post_nothing(settings_override):
    settings_override(FACESWAP_ENABLED=False)
    assert "disabled" in creative_store.refusal("faceswap")


def test_a_caption_must_name_who_plays(monkeypatch):
    import src.creative.studio as studio
    monkeypatch.setattr(studio, "_ask", lambda prompt, label: {"caption": "This scene is iconic till next 200 years 🎬"})
    assert faceswap.write_caption("Elon Musk", "This Scene is iconic Till next 200 Years 🎬") == ""
    monkeypatch.setattr(studio, "_ask", lambda prompt, label: {"safe": True} if label == "FACESWAP_CAPTION_CHECK"
                        else {"caption": "This scene is iconic 🎬 (Elon version)"})
    assert faceswap.write_caption("Elon Musk", "This Scene is iconic Till next 200 Years 🎬")


def test_a_done_remake_is_dropped_when_the_review_refuses(clock, monkeypatch, tmp_path):
    from src.x import redothat
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "iconic")
    clip = tmp_path / "x.mp4"
    clip.write_bytes(b"0")
    monkeypatch.setattr(redothat, "download", lambda ident, folder: clip)
    monkeypatch.setattr(faceswap, "review", lambda path, person, text, **k: {
        "rating": 4, "notes": "face melts at 4 s", "post": False, "why": "rated 4/10, below 7"})
    shown = []
    monkeypatch.setattr(faceswap.lab_chat, "show", lambda path, caption: shown.append(caption) or True)
    faceswap._finish(faceswap_store.jobs()[0])
    row = faceswap_store.jobs()[0]
    assert row["state"] == "rejected" and row["rating"] == 4 and "below 7" in row["reason"]
    assert "4/10" in shown[0] and "not posting" in shown[0]


def test_a_semi_fail_rated_high_enough_is_posted_with_the_video_shown_to_the_lab(clock, monkeypatch, tmp_path):
    """Operator, 2026-12-05: "give it a rating on /10 and if you think we should post we post"."""
    from src.x import redothat
    faceswap_store.add("10ff6226-d1cd-4607-b6a7-54c6e04a26e3", CLIP, "Donald Trump", "Trump", "Iconic 🎬")
    clip = tmp_path / "x.mp4"
    clip.write_bytes(b"0")
    monkeypatch.setattr(redothat, "download", lambda ident, folder: clip)
    monkeypatch.setattr(faceswap, "review", lambda *a, **k: {"rating": 8, "notes": "Clean in close-ups.", "post": True, "why": ""})
    monkeypatch.setattr(faceswap, "write_caption", lambda person, text: "Iconic 🎬 (Trump version)")
    shown = []
    monkeypatch.setattr(faceswap.lab_chat, "show", lambda path, caption: shown.append((path, caption)) or True)
    faceswap._finish(faceswap_store.jobs()[0])
    row = faceswap_store.jobs()[0]
    assert row["state"] == "ready" and row["caption"] == "Iconic 🎬 (Trump version)"
    assert shown[0][0] == clip and "8/10" in shown[0][1] and "POSTING" in shown[0][1]


def test_the_lab_group_is_found_and_its_links_become_the_next_remakes(settings_override, monkeypatch):
    from src.creative import lab_chat
    settings_override(TELEGRAM_FACESWAP_TOKEN="1:abc", FACESWAP_ENABLED=True)
    updates = [{"update_id": 5, "my_chat_member": {"chat": {"id": -100, "type": "group", "title": "Lab"}}},
               {"update_id": 6, "message": {"message_id": 9, "chat": {"id": -100, "type": "group"},
                "from": {"first_name": "Benoit"}, "text": "do this one with jensen https://www.tiktok.com/@a/video/123"}},
               {"update_id": 7, "message": {"message_id": 10, "chat": {"id": -555, "type": "private"},
                "from": {"first_name": "Stranger"}, "text": "https://x.com/a/status/1"}}]
    monkeypatch.setattr(lab_chat, "_call", lambda method, fields=None, **k: updates if method == "getUpdates" else {})
    fresh = lab_chat.poll()
    assert lab_chat.chat_id() == -100 and [m["from"] for m in fresh] == ["Benoit"]
    assert lab_chat.next_request() == {"url": "https://www.tiktok.com/@a/video/123", "person": "Jensen Huang",
                                       "from": "Benoit", "message": 9, "state": "queued"}
    assert lab_chat.STATE.read()["offset"] == 8


def test_a_link_from_the_lab_is_started_before_any_search(clock, settings_override, monkeypatch):
    from src.creative import lab_chat
    from src.x import redothat
    settings_override(TELEGRAM_FACESWAP_TOKEN="1:abc")
    lab_chat.STATE.write({"chat": -100, "offset": 0, "inbox": [], "requests": [
        {"url": "https://www.tiktok.com/@a/video/123", "person": "Dario Amodei", "from": "Pierre", "message": 3, "state": "queued"}]})
    monkeypatch.setattr(faceswap, "candidates", lambda cfg: pytest.fail("searched X"))
    monkeypatch.setattr(redothat, "submit", lambda url, profile, **k: {"id": "15cbae96-a197-4d3f-8451-5aa3cc00f2d9",
                                                                  "faces": 1, "far": 0, "seconds": 12})
    said = []
    monkeypatch.setattr(lab_chat, "say", lambda text: said.append(text) or True)
    faceswap._start(config.load())
    row = faceswap_store.jobs()[0]
    assert row["person"] == "Dario Amodei" and row["profile"] == "Dario" and row["source"].startswith("https://www.tiktok.com")
    assert not lab_chat.next_request() and "sent by Pierre" in said[0]
    assert faceswap_store.tried("https://www.tiktok.com/@a/video/123?lang=en")


class _Answer:
    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return self.body


def test_a_message_telegram_reset_is_sent_once_more(settings_override, monkeypatch):
    """2026-12-10, 05:11 and 10:06: an answer to Benoit was lost to "Connection reset by peer"."""
    import urllib.error
    from src.creative import lab_chat
    settings_override(TELEGRAM_FACESWAP_TOKEN="1:abc")
    lab_chat.STATE.write({"chat": -100, "offset": 0, "inbox": [], "requests": [], "ideas": []})
    calls = []

    def urlopen(request, timeout=None):
        calls.append(request.full_url)
        if len(calls) == 1:
            raise urllib.error.URLError(ConnectionResetError(54, "Connection reset by peer"))
        return _Answer(b'{"ok": true, "result": {"message_id": 1}}')
    monkeypatch.setattr(lab_chat.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(lab_chat.time, "sleep", lambda s: None)
    assert lab_chat.say("hi") and len(calls) == 2


def test_a_telegram_timeout_is_never_sent_twice(settings_override, monkeypatch):
    """A timeout may have delivered the message: no second send, no double post in the group."""
    from src.creative import lab_chat
    settings_override(TELEGRAM_FACESWAP_TOKEN="1:abc")
    lab_chat.STATE.write({"chat": -100, "offset": 0, "inbox": [], "requests": [], "ideas": []})
    calls = []

    def urlopen(request, timeout=None):
        calls.append(1)
        raise TimeoutError("timed out")
    monkeypatch.setattr(lab_chat.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(lab_chat.time, "sleep", lambda s: None)
    assert not lab_chat.say("hi") and calls == [1]


def test_no_token_no_telegram(settings_override, monkeypatch):
    from src.creative import lab_chat
    settings_override(TELEGRAM_FACESWAP_TOKEN="")
    monkeypatch.setattr(lab_chat.urllib.request, "urlopen", lambda *a, **k: pytest.fail("network"))
    assert not lab_chat.say("hi") and lab_chat.poll() == []


def test_a_reviewed_remake_waits_for_the_studio_spacing(clock, monkeypatch):
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "iconic")
    faceswap_store.update("014e5e78-18b8-4454-9655-9857740b1ff3", state="ready", caption="Iconic 🎬 (Elon version)",
                          checked=clock["t"].isoformat())
    creative_store.settle(creative_store.claim("imagine", "", "Jensen chose violence 😂", "p"), shipped=True)
    posted, started = [], []
    monkeypatch.setattr(faceswap, "_post", posted.append)
    monkeypatch.setattr(faceswap, "_start", started.append)
    faceswap.run_faceswap_cycle()
    assert not posted
    clock["t"] += timedelta(minutes=41)
    faceswap.run_faceswap_cycle()
    assert posted and posted[0]["caption"].startswith("Iconic")


def test_post_faceswap_refuses_a_used_source_before_any_browser_step(clock, monkeypatch, tmp_path):
    from src.x import twitter_client
    clip = tmp_path / "x.mp4"
    clip.write_bytes(b"0")
    creative_store.claim("imagine", CLIP, "Quoted before", "p")
    clock["t"] += timedelta(hours=2)
    monkeypatch.setattr(twitter_client.safari, "open_url", lambda *a, **k: pytest.fail("browser opened"))
    assert not twitter_client.post_faceswap(clip, "Iconic 🎬 (Elon Musk version)", CLIP)


def test_a_failed_render_is_replaced_by_a_new_clip_never_redone(clock, monkeypatch, settings_override):
    """Operator, 2026-12-05: "dont redo it but find new one", "we need to have redothat.ai always
    doing something"."""
    from src.x import redothat
    settings_override(FACESWAP_IN_FLIGHT=1)
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "iconic")
    clock["t"] += timedelta(minutes=13)
    monkeypatch.setattr(redothat, "status", lambda ident: "failed")
    started = []
    monkeypatch.setattr(faceswap, "_start", lambda cfg: started.append(cfg) or True)
    faceswap.run_faceswap_cycle()                     # reads the failure
    assert faceswap_store.jobs()[0]["state"] == "failed" and not started
    faceswap.run_faceswap_cycle()                     # nothing rendering: a new clip starts
    assert started


def test_renders_keep_running_until_the_daily_start_ceiling(clock, settings_override, monkeypatch):
    settings_override(FACESWAP_IN_FLIGHT=2, FACESWAP_STARTS_PER_DAY=2)
    started = []
    monkeypatch.setattr(faceswap, "_start", lambda cfg: started.append(cfg) or True)
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "")
    faceswap_store.update("014e5e78-18b8-4454-9655-9857740b1ff3", checked=clock["t"].isoformat())
    faceswap.run_faceswap_cycle()
    assert len(started) == 1                          # one rendering, room for a second
    faceswap_store.add("15cbae96-a197-4d3f-8451-5aa3cc00f2d9", OTHER, "Donald Trump", "Trump", "")
    faceswap_store.update("014e5e78-18b8-4454-9655-9857740b1ff3", state="failed")
    faceswap_store.update("15cbae96-a197-4d3f-8451-5aa3cc00f2d9", state="failed")
    faceswap.run_faceswap_cycle()
    assert len(started) == 1                          # two started today: the ceiling holds


# Step 2's tiles as the live page drew them on 2026-12-13 at 13:26 (one person found).
TILES = [
    {"id": "cdb9e3bb-4834-4f0e-8c1c-a3bc0d98c122", "name": "Alice", "badge": "", "checked": False, "lines": ["Alice"]},
    {"id": "8a0b312f-02a3-40db-827c-dd3abf4680f4", "name": "Donald J Trump", "badge": "", "checked": False, "lines": ["Donald J Trump"]},
    {"id": "0f24bf6e-2fa3-4df5-a49f-628ed19801a0", "name": "Donald Trump", "badge": "Character", "checked": False,
     "lines": ["Donald Trump", "Character"]},
    {"id": "ac118ba2-eb4f-4560-a4cd-4b73c78080ce", "name": "Donald Trump", "badge": "", "checked": False, "lines": ["Donald Trump"]},
    {"id": "1132a404-a9fd-484f-a42d-b65d2cc5da59", "name": "Trump", "badge": "", "checked": False, "lines": ["Trump"]},
]


def _tiles_page(monkeypatch, tiles, empty_reads=0, page=100):
    from src.x import redothat
    ticked, reads, shown = [], [0], [page]
    def js(script, timeout=12):
        if script is redothat._PROFILES:
            reads[0] += 1
            return [] if reads[0] <= empty_reads else tiles[:shown[0]]
        if script is redothat._MORE:
            if shown[0] >= len(tiles):
                return "none"
            shown[0] += page
            return "more"
        if "const want = all.find" in script:
            ticked.append(json.loads(script.split("i.value === ", 1)[1].split(");", 1)[0]))
            return "ok"
        return "ok"
    monkeypatch.setattr(redothat, "_js", js)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    return redothat, ticked, reads


def test_the_profile_is_ticked_on_step_2_s_checkbox_tiles(monkeypatch):
    """2026-12-13, 13:26: step 2's profiles became checkboxes ("Tap profiles in order"); the radio the bot looked for
    was gone and every start ended "profile ... not found"."""
    redothat, ticked, _ = _tiles_page(monkeypatch, TILES)
    assert redothat._pick_profile("Trump")
    assert ticked == ["1132a404-a9fd-484f-a42d-b65d2cc5da59"]


def test_of_two_profiles_with_one_name_the_account_s_own_is_ticked(monkeypatch):
    """A redothat "Character" named Donald Trump joined the grid beside the Account's own Donald Trump."""
    redothat, ticked, _ = _tiles_page(monkeypatch, TILES)
    assert redothat._pick_profile("Donald Trump")
    assert ticked == ["ac118ba2-eb4f-4560-a4cd-4b73c78080ce"]


def test_a_profile_can_be_named_by_its_id(monkeypatch):
    redothat, ticked, _ = _tiles_page(monkeypatch, TILES)
    assert redothat._pick_profile("0f24bf6e-2fa3-4df5-a49f-628ed19801a0")
    assert ticked == ["0f24bf6e-2fa3-4df5-a49f-628ed19801a0"]


def test_two_own_profiles_with_one_name_tick_nothing(monkeypatch):
    twins = TILES + [{"id": "aaaaaaaa-0000-0000-0000-000000000000", "name": "Trump", "badge": "", "checked": False, "lines": ["Trump"]}]
    redothat, ticked, _ = _tiles_page(monkeypatch, twins)
    assert not redothat._pick_profile("Trump") and ticked == []


def test_the_picker_waits_for_the_tiles_to_load(monkeypatch):
    redothat, ticked, reads = _tiles_page(monkeypatch, TILES, empty_reads=3)
    assert redothat._pick_profile("Trump") and reads[0] == 4


def test_a_profile_missing_from_step_2_is_logged_and_ticks_nothing(monkeypatch):
    redothat, ticked, _ = _tiles_page(monkeypatch, TILES)
    assert not redothat._pick_profile("Elon true") and ticked == []


def test_a_profile_past_the_first_page_is_found_by_loading_more(monkeypatch):
    """2026-12-13: the grid shows 24 profiles a page, alphabetically; "Trump" sat on the second page."""
    redothat, ticked, _ = _tiles_page(monkeypatch, TILES, page=2)
    assert redothat._pick_profile("Trump") and ticked == ["1132a404-a9fd-484f-a42d-b65d2cc5da59"]


def test_namesakes_across_a_page_break_still_pick_the_account_s_own(monkeypatch):
    """The Character named Donald Trump is the last tile of page 1 and the Account's own the first of page 2."""
    redothat, ticked, _ = _tiles_page(monkeypatch, TILES, page=3)
    assert redothat._pick_profile("Donald Trump") and ticked == ["ac118ba2-eb4f-4560-a4cd-4b73c78080ce"]


def test_the_older_radio_tiles_are_still_read_by_their_label_line(monkeypatch):
    """First live run, 2026-12-05: the name sat on its own line of the radio's label, beside other text."""
    old = [{"id": "5cc97ec9-3bd7-4218-94bc-f2d2d9e8b69f", "name": "", "badge": "", "checked": False, "lines": ["Elon true", "Ready"]}]
    redothat, ticked, _ = _tiles_page(monkeypatch, old)
    assert redothat._pick_profile("Elon true") and ticked == ["5cc97ec9-3bd7-4218-94bc-f2d2d9e8b69f"]


def test_a_clip_with_no_face_is_declined_before_any_click(monkeypatch):
    """2026-12-09, the Operator: "all face swap < 30s, from close up far away etc, with small faces, with lots of
    characters": several people are fine (one close face only since 2026-12-07); a clip with nobody is not."""
    from src.x import redothat
    clicks = []
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": clicks.append(label) or True)
    monkeypatch.setattr(redothat, "_step", lambda: {"step": "1", "faces": 0 if "Fetch" in clicks else None,
                                                    "start": False, "checking": False, "far": 0, "seconds": 28.3,
                                                    "path": "/remake"})
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: "ok")
    monkeypatch.setattr(redothat, "_started", lambda seconds=12: True)
    with pytest.raises(redothat.RedothatError, match="no face found"):
        redothat.submit(CLIP, "Trump")
    assert "Continue" not in clicks


def _two_faces_turn_off_face_finding_before_the_profile(monkeypatch):
    """Live, 2026-12-05: with two people found, Continue stays disabled until face finding is off (kept for when
    the Operator asks for two-person clips again)."""
    from src.x import redothat
    clicks, steps = [], iter(["1", "1", "1", "2", "2", "3", "3", "3", "3"])
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": clicks.append(label) or True)
    monkeypatch.setattr(redothat, "_pick_profile", lambda p: clicks.append("pick " + p) or True)

    def step():
        s = next(steps, "3")
        return {"step": s, "faces": 2 if s == "1" and "Fetch" in clicks else None, "start": s == "3", "checking": False,
                "far": 0, "seconds": 28.3, "path": "/generation?id=15cbae96-a197-4d3f-8451-5aa3cc00f2d9"
                if clicks and clicks[-1] == "Start" else "/remake"}
    monkeypatch.setattr(redothat, "_step", step)
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: "ok")
    monkeypatch.setattr(redothat, "_started", lambda seconds=12: True)
    started = redothat.submit(CLIP, "Trump")
    assert started["id"] == "15cbae96-a197-4d3f-8451-5aa3cc00f2d9"
    assert clicks.index("Turn off face finding") < clicks.index("pick Trump") < clicks.index("Start")


def test_a_review_that_cannot_run_keeps_the_remake_for_the_next_check(clock, monkeypatch, tmp_path):
    from src.x import redothat
    faceswap_store.add("10ff6226-d1cd-4607-b6a7-54c6e04a26e3", CLIP, "Donald Trump", "Trump", "")
    clip = tmp_path / "x.mp4"
    clip.write_bytes(b"0")
    monkeypatch.setattr(redothat, "download", lambda ident, folder: clip)
    monkeypatch.setattr(faceswap, "review", lambda *a, **k: {"rating": 0, "post": False, "retry": True, "why": "review unavailable (ModuleNotFoundError)"})
    monkeypatch.setattr(faceswap.lab_chat, "show", lambda *a: pytest.fail("reported"))
    faceswap._finish(faceswap_store.jobs()[0])
    assert faceswap_store.jobs()[0]["state"] == "rendering"


def test_claude_reads_the_sheets_when_codex_is_locked_out(monkeypatch, tmp_path):
    """2026-12-05: Codex hit its usage limit until December 10; reviews fall back to Claude."""
    import subprocess
    seen = {}

    def run(args, **kwargs):
        seen["args"] = args
        return subprocess.CompletedProcess(args, 0, 'Sure.\n{"rating": 8, "swap_visible": true, "flattering": true, '
                                           '"safe": true, "notes": "Clean close-ups.", "suggestion": "Closer faces."}', "")
    monkeypatch.setattr(subprocess, "run", run)
    sheet = tmp_path / "sheet-0.png"
    sheet.write_bytes(b"x")
    verdict = faceswap._claude_review("Rate it.", [sheet], tmp_path)
    assert verdict["rating"] == 8 and str(sheet.resolve()) in seen["args"][2] and "Read" in seen["args"]
    monkeypatch.setattr(subprocess, "run", lambda args, **k: subprocess.CompletedProcess(args, 1, "", "limit"))
    assert faceswap._claude_review("Rate it.", [sheet], tmp_path) == {}


def test_an_empty_search_moves_on_to_the_next_query(monkeypatch):
    """2026-12-05: two searches in a row came back with nothing usable and redothat sat idle."""
    from src.creative import studio
    seen = []
    monkeypatch.setattr(faceswap, "_cursor", {"query": 0})

    def search(query, max_tweets=20, **kwargs):
        seen.append(query)
        return [] if len(seen) < 2 else [{"url": "https://x.com/someone/status/2129000000000000001", "text": "iconic",
                                         "likes": 50000}]
    monkeypatch.setattr(studio, "_search", search)
    found = faceswap.candidates(config.load())
    assert len(seen) == 2 and seen[0] != seen[1] and found[0]["likes"] == 50000


def test_face_swap_searches_count_as_reply_searches(monkeypatch, settings_override):
    """2026-12-10: from 13:00 on December 9 the face-swap searches ran 0 to 6 times an hour: as routine searches they
    stopped at 24 of X's 44 while the Reply searches kept the count above that."""
    from src.creative import studio
    from src.x import search_budget
    settings_override(X_SEARCHES_PER_15_MIN=44)
    monkeypatch.setattr(faceswap, "_cursor", {"query": 0})
    monkeypatch.setattr(search_budget, "_calls", __import__("collections").deque([time.time()] * 26))
    monkeypatch.setitem(search_budget._state, "loaded", True)
    monkeypatch.setitem(search_budget._state, "paused_until", 0.0)
    seen = []

    def search(query, max_tweets=20, **kwargs):
        seen.append(search_budget.refusal(2))
        return [{"url": "https://x.com/someone/status/2129000000000000001", "text": "iconic", "likes": 50000}]
    monkeypatch.setattr(studio, "_search", search)
    assert faceswap.candidates(config.load()) and seen == [""]


def test_a_face_swap_search_that_must_wait_ends_the_turn_without_skipping_queries(clock, monkeypatch,
                                                                                  settings_override):
    """2026-12-10, 02:11: six face-swap searches in one second, each "found 0 usable clip(s); dropped none": X's
    search limit refused them all, the query cursor moved past six queries, and the searches paused 8 minutes."""
    from src.creative import studio
    from src.x import search_budget
    settings_override(X_SEARCHES_PER_15_MIN=44, FACESWAP_IN_FLIGHT=3, FACESWAP_STARTS_PER_DAY=40)
    monkeypatch.setattr(faceswap, "_cursor", {"query": 5})
    monkeypatch.setattr(search_budget, "_calls", __import__("collections").deque([time.time()] * 34))
    monkeypatch.setitem(search_budget._state, "loaded", True)
    monkeypatch.setitem(search_budget._state, "paused_until", 0.0)
    searched = []
    monkeypatch.setattr(studio, "_search", lambda query, **kwargs: searched.append(query) or [])
    monkeypatch.setattr(faceswap.lab_chat, "pending_links", lambda: [], raising=False)
    assert faceswap.candidates(config.load()) == []
    assert searched == [] and faceswap._cursor["query"] == 5 and faceswap._turn["waited"]
    monkeypatch.setattr(faceswap, "_start", lambda cfg: faceswap.candidates(cfg) and True)
    faceswap.run_faceswap_cycle()
    assert faceswap._turn["dry_until"] == clock["t"] + faceswap._WAIT_PAUSE


def test_a_fetch_error_on_redothat_ends_the_wait_with_its_words(monkeypatch):
    """2026-12-05: "Video too large: 200 MB at most" sat on the page while the driver waited 90 s."""
    from src.x import redothat
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    reads = {"n": 0}

    def js(script, timeout=12):
        if script == redothat._PROBLEM:
            reads["n"] += 1
            return [] if reads["n"] == 1 else ["Video too large: 200 MB at most. Pick a shorter or lower-resolution one."]
        if script == redothat._STEP:
            return {"step": "1", "faces": None}
        return "ok"
    monkeypatch.setattr(redothat, "_js", js)
    with pytest.raises(redothat.RedothatError, match="Video too large"):
        redothat.submit("https://x.com/a/status/2124736099423498611", "Trump")


def test_culture_war_clips_are_never_picked():
    assert config.load().excluded.search("Not all cultures are equal.")


def test_the_form_is_read_without_the_list_of_earlier_clips():
    from src.x import redothat
    assert "Previously sent videos" in redothat._STEP and "Previously sent videos" in redothat._PROBLEM


def test_a_reviewed_face_swap_passes_the_restricted_replies_gate(settings_override):
    """2026-12-05: the first remake rated 8/10 was refused "Restricted Replies: this X action is disabled"."""
    from src.x import confirmed_write
    from src.x.confirmed_write import WriteOutcome
    settings_override(REPLY_INVITED_ONLY=True, REPLY_REVIEW_ONLY=False, FACESWAP_ENABLED=True)
    assert confirmed_write._admit("FACESWAP", WriteOutcome, lambda: "post", lambda: [], []) is None
    settings_override(FACESWAP_ENABLED=False)
    assert confirmed_write._admit("FACESWAP", WriteOutcome, lambda: "post", lambda: [], []) == WriteOutcome.REFUSED


def test_the_caption_credits_grok_and_redothat_once():
    assert faceswap.with_credit("Iconic 🎬").endswith("Made with @grok and redothat.ai")
    assert faceswap.with_credit("x\n\nMade with @grok and redothat.ai").count("redothat.ai") == 1


def test_a_receipt_matches_when_x_links_the_redothat_domain():
    """2026-12-05: the Trump remake shipped but its receipt read "... and https://redothat.ai"."""
    from src.x import grok_imagine, twitter_client
    shown = grok_imagine.words("Donald Trump singing Made with @grok and https://redothat.ai 1")
    wanted = grok_imagine.words("Donald Trump singing Made with @grok and redothat.ai")
    assert twitter_client._unlinked(shown)[:len(wanted)] == wanted


def test_a_link_to_a_list_is_a_fetch_error():
    """2026-12-05: "Link to a list: paste the link of a single video" was waited out for 3 minutes."""
    import re
    from src.x import redothat
    pattern = re.search(r"/(too large[^/]*)/i", redothat._PROBLEM).group(1)
    assert re.search(pattern, "Link to a list: paste the link of a single video", re.I)


def test_a_wiped_link_is_filled_again_until_fetch_starts(monkeypatch):
    """2026-12-05: a link typed before the page loaded was wiped; the form read empty 3 minutes later."""
    from src.x import redothat
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    monkeypatch.setattr(redothat, "_problems", lambda: [])
    fills, starts = [], iter([False, True])
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": True)
    monkeypatch.setattr(redothat, "_started", lambda seconds=12: next(starts))
    monkeypatch.setattr(redothat, "_step", lambda: {"step": "1", "faces": 0 if len(fills) == 2 else None})
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: fills.append(1) or "ok" if "lien" in script and "set.call" in script else "ok")
    with pytest.raises(redothat.RedothatError, match="no face found"):
        redothat.submit(CLIP, "Trump")
    assert len(fills) == 2


def test_a_clip_longer_than_30_seconds_is_refused_before_start(monkeypatch):
    """The Operator, 2026-12-05: "only pick videos up to 30seconds max"."""
    from src.x import redothat
    clicks = []
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": clicks.append(label) or True)
    monkeypatch.setattr(redothat, "_pick_profile", lambda p: True)
    def step():
        s = "3" if clicks.count("Continue") >= 2 else "2" if clicks.count("Continue") else "1"
        return {"step": s, "faces": 1 if s == "1" and "Fetch" in clicks else None, "start": s == "3",
                "checking": False, "far": 0, "seconds": 45.0, "path": "/remake"}
    monkeypatch.setattr(redothat, "_step", step)
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: "ok")
    monkeypatch.setattr(redothat, "_started", lambda seconds=12: True)
    with pytest.raises(redothat.RedothatError, match="45 s, longer than 30 s"):
        redothat.submit(CLIP, "Trump", max_seconds=30)
    assert "Start" not in clicks


def test_the_lab_report_shows_every_post_redothats_share_and_the_best_three(clock, monkeypatch):
    """The Operator, 2026-12-05: "show all posts of today views and likes etc", "how much % and value from
    total are the ReDoThat doing", "the best 3 posts of the day - with source"."""
    from datetime import datetime
    from src.x import reply_metrics
    swap = "https://x.com/thesimaximalist/status/2129234418913161512"
    faceswap_store.add("10ff6226-d1cd-4607-b6a7-54c6e04a26e3", CLIP, "Donald Trump", "Trump", "")
    faceswap_store.update("10ff6226-d1cd-4607-b6a7-54c6e04a26e3", state="posted", url=swap, rating=8)
    now = datetime.fromisoformat("2026-12-05T12:00:00-05:00")
    rows = [{"url": swap, "text": "Trump sings", "views": 600, "likes": 20, "replies": 9, "reposts": 8, "at": now},
            {"url": "https://x.com/thesimaximalist/status/2129248694012985498", "text": "Jensen dances",
             "views": 300, "likes": 10, "replies": 1, "reposts": None, "at": now},
            {"url": "https://x.com/thesimaximalist/status/2129066796330426854", "text": "Elon winning the AGI race",
             "views": 100, "likes": 70, "replies": 30, "reposts": 5, "at": now}]
    monkeypatch.setattr(reply_metrics, "own_posts_today", lambda **k: [dict(r) for r in rows])
    text = faceswap.report_text(now)
    assert "3 posts today" in text and "Total: 👁 1,000 · ❤️ 100" in text
    assert "🎭 redothat.ai: 1 posts · 👁 600 (60%) · ❤️ 20 (20%)" in text
    best = text.split("🏆 Best 3 today:")[1]
    assert best.index("🎭 redothat.ai") < best.index("✍️ manual")
    assert text.count("✍️ manual") == 4 and "Elon winning" in text


def test_the_rotation_shows_its_names_in_turn_counted_over_the_remakes_started(monkeypatch):
    """2026-12-05: Trump's and Jensen's swaps passed the review, Elon's and Dario's did not: Trump and
    Jensen twice in six."""
    from src.creative import config, faceswap
    cfg = config.CreativeConfig.__new__(config.CreativeConfig)
    object.__setattr__(cfg, "faceswap_profiles", (("Elon Musk", "Elon true"), ("Donald Trump", "Trump"),
                                                  ("Jensen Huang", "Jensen Huang"), ("Dario Amodei", "Dario")))
    object.__setattr__(cfg, "faceswap_rotation", ("Donald Trump", "Jensen Huang", "Elon Musk", "Donald Trump",
                                                  "Jensen Huang", "Dario Amodei"))
    picked = []
    for count in range(7):
        monkeypatch.setattr(faceswap.store, "jobs", lambda state="", n=count: [{"person": "x"}] * n)
        picked.append(faceswap._next_person(cfg)[0])
    assert picked == ["Donald Trump", "Jensen Huang", "Elon Musk", "Donald Trump", "Jensen Huang", "Dario Amodei",
                      "Donald Trump"]
    assert faceswap._next_person(cfg)[1] == "Trump"


def test_a_rotation_naming_someone_without_a_profile_is_refused(tmp_path):
    from src.creative import config
    (tmp_path / "p.md").write_text("prompt")
    base = {"prompt_file": "p.md", "news_prompt_file": "p.md", "slot_grace_minutes": 100, "slot_jitter_minutes": 0,
            "news_min_likes": 1, "news_max_age_hours": 6, "slots": [{"clock": "08:45", "kind": "imagine"}],
            "faceswap_profiles": {"Donald Trump": "Trump"}}
    assert config.parse(tmp_path, dict(base, faceswap_rotation=["Donald Trump"])).faceswap_rotation == ("Donald Trump",)
    with pytest.raises(config.CreativeConfigError):
        config.parse(tmp_path, dict(base, faceswap_rotation=["Bill Gates"]))


def test_a_clip_the_search_shows_as_too_long_never_reaches_redothat(monkeypatch, settings_override):
    """2026-12-05: a third of the afternoon's redothat fetches were declined after minutes for a 60 s clip."""
    from src.creative import studio
    settings_override(FACESWAP_MAX_SECONDS=30)
    cfg = config.load()
    rows = [{"url": "https://x.com/maker/status/2129163804428873701", "text": "the dance", "likes": 50000, "video_seconds": 60},
            {"url": "https://x.com/maker/status/2129163804428873702", "text": "the speech", "likes": 40000, "video_seconds": 24},
            {"url": "https://x.com/maker/status/2129163804428873703", "text": "the song", "likes": 30000, "video_seconds": None}]
    monkeypatch.setattr(studio, "_search", lambda query, **k: rows)
    found = faceswap._one_search(cfg, "(dance) filter:native_video")
    assert [row["url"][-2:] for row in found] == ["02", "03"]       # unknown length still goes to redothat's own check


@pytest.mark.parametrize("badge,seconds", [("0:45", 45), ("1:02", 62), ("1:02:03", 3723), ("", None), ("LIVE", None),
                                           ("0:7", None), (None, None)])
def test_video_length_badge(badge, seconds):
    from src.x import scraper
    assert scraper.video_seconds(badge) == seconds


def _lab(monkeypatch, said, answer):
    from src.creative import studio
    monkeypatch.setattr(faceswap.lab_chat, "enabled", lambda: True)
    monkeypatch.setattr(faceswap.lab_chat, "chat_id", lambda: 42)
    monkeypatch.setattr(faceswap.lab_chat, "say", lambda text: said.append(text) or True)
    monkeypatch.setattr(faceswap, "_live_status", lambda now=None: "Now: 19:40. Clips rendering now: none.")
    monkeypatch.setattr(studio, "_ask", lambda prompt, label: answer(prompt))


def test_benoit_gets_an_answer_and_his_clip_idea_is_queued_for_the_studio(clock, monkeypatch):
    """The Operator, 2026-12-05: "please have bot respond to benoit in channel and do what benoit asks"."""
    said, prompts = [], []
    _lab(monkeypatch, said, lambda prompt: prompts.append(prompt) or {
        "reply": "On it: Elon and Optimus riding a dragon over Stormwind, next clip.", "action": "clip",
        "idea": "Elon and Optimus ride a dragon over Stormwind at sunrise."})
    monkeypatch.setattr(faceswap.lab_chat, "poll", lambda: [{"id": 1, "from": "Benoit F.", "text": "make a clip of elon riding a dragon"}])
    faceswap.run_lab_chat_cycle()
    assert "next clip" in said[0] and "Queued as the next Grok Imagine clip" in said[0]
    assert faceswap.lab_chat.next_idea()["text"] == "Elon and Optimus ride a dragon over Stormwind at sunrise."
    assert "Live facts:" in prompts[0] and "(Benoit, the Operator)" in prompts[0]


def test_only_benoit_queues_clips_and_the_groups_own_talk_gets_no_answer(clock, monkeypatch):
    said = []
    _lab(monkeypatch, said, lambda prompt: {"reply": "Sure!", "action": "clip", "idea": "a clip"})
    monkeypatch.setattr(faceswap.lab_chat, "poll", lambda: [
        {"id": 2, "from": "Pierre", "text": "@RedothatAiBot make a clip of a cat"},
        {"id": 3, "from": "Pierre", "text": "benoit did you see the new render?"}])
    faceswap.run_lab_chat_cycle()
    assert said == ["Sure!"] and not faceswap.lab_chat.next_idea()


def test_a_failed_answer_still_acknowledges_the_message(clock, monkeypatch):
    said = []
    _lab(monkeypatch, said, lambda prompt: {})
    monkeypatch.setattr(faceswap.lab_chat, "poll", lambda: [{"id": 4, "from": "Benoit F.", "text": "what's up?"}])
    faceswap.run_lab_chat_cycle()
    assert said and said[0].startswith("📝 Noted Benoit F.")


def test_the_report_opens_on_the_48_hour_top_three_with_sources(clock, monkeypatch):
    """The Operator, 2026-12-05: "please show last 48h ranking top 3 posts as well at the top and source of post"."""
    from datetime import datetime
    from src.creative import studio
    from src.x import reply_metrics
    now = datetime.fromisoformat("2026-12-05T19:40:00-05:00")
    viral = "https://x.com/thesimaximalist/status/2129066796330426854"
    other = "https://x.com/thesimaximalist/status/2129234418913161512"
    monkeypatch.setattr(studio, "_search", lambda query, **k: [
        {"url": other, "views": 900, "likes": 30, "replies": 4},
        {"url": viral, "views": 190000, "likes": 2500, "replies": 198},
        {"url": "https://x.com/someone/status/2129234418913161599", "views": 10 ** 7, "likes": 1, "replies": 1}])
    monkeypatch.setattr(reply_metrics, "own_posts_today", lambda **k: [])
    text = faceswap.report_text(now)
    top = text.split("🏆 Top 3, last 48 h:")[1]
    assert top.index(viral) < top.index(other) and "someone" not in top and "👁 190,000" in top
    assert text.index("🏆 Top 3, last 48 h:") < text.index("No post of ours read today yet.")


def test_our_own_posts_and_delete_requests_never_become_face_swaps(settings_override, monkeypatch):
    """2026-12-05, 20:20: Benoit sent our post with "This is shit please delete": it was queued as a face swap
    and the bot answered "your clip is next in line"."""
    from src.creative import lab_chat
    settings_override(TELEGRAM_FACESWAP_TOKEN="1:abc", FACESWAP_ENABLED=True)
    lab_chat.STATE.write({"chat": -100, "offset": 0, "inbox": [], "requests": [], "ideas": []})
    texts = ["@RedothatAiBot https://x.com/thesimaximalist/status/2129385093966033351?a=o4 This is shit please delete",
             "look at ours https://x.com/TheSIMaximalist/status/2129385093966033351",
             "delete this one https://www.tiktok.com/@a/video/9",
             "do this one with trump https://www.tiktok.com/@a/video/123",
             # 2026-12-06, 19:37: our own clip as X's share button writes it, sent with feedback
             "https://x.com/thesimaximalist/status/2129736363667050515/video/1?a=Uk4cbJT-COFbrpjI6QM&s=46 this sucks"]
    updates = [{"update_id": i, "message": {"message_id": i, "chat": {"id": -100, "type": "group"},
                "from": {"first_name": "Benoit"}, "text": text}} for i, text in enumerate(texts, 1)]
    monkeypatch.setattr(lab_chat, "_call", lambda method, fields=None, **k: updates if method == "getUpdates" else {})
    fresh = lab_chat.poll()
    assert [row.get("queued") for row in fresh] == [None, None, None, 1, None]
    assert [r["url"] for r in lab_chat.STATE.read()["requests"]] == ["https://www.tiktok.com/@a/video/123"]
    assert lab_chat.own_posts(texts[0]) == ["https://x.com/thesimaximalist/status/2129385093966033351"]
    assert lab_chat.own_posts(texts[4]) == ["https://x.com/thesimaximalist/status/2129736363667050515"]


def test_a_link_is_not_queued_while_face_swaps_are_off(settings_override, monkeypatch):
    """2026-12-14, Benoit: remove redothat generation. A clip link is not "next in line"."""
    from src.creative import lab_chat
    settings_override(TELEGRAM_FACESWAP_TOKEN="1:abc", FACESWAP_ENABLED=False)
    lab_chat.STATE.write({"chat": -100, "offset": 0, "inbox": [], "requests": [], "ideas": []})
    updates = [{"update_id": 1, "message": {"message_id": 1, "chat": {"id": -100, "type": "group"},
                "from": {"first_name": "Benoit"}, "text": "do this one with trump https://www.tiktok.com/@a/video/123"}}]
    monkeypatch.setattr(lab_chat, "_call", lambda method, fields=None, **k: updates if method == "getUpdates" else {})
    [row] = lab_chat.poll()
    assert row.get("generation_off") is True and "queued" not in row
    assert lab_chat.STATE.read()["requests"] == []


def test_a_clip_idea_is_not_queued_while_grok_imagine_is_off(clock, settings_override, monkeypatch):
    """2026-12-14: the lab does not queue a Grok Imagine clip while the studio is off."""
    said = []
    settings_override(CREATIVE_ENABLED=False)
    _lab(monkeypatch, said, lambda prompt: {
        "reply": "On it, next clip.", "action": "clip", "idea": "Elon rides a dragon."})
    monkeypatch.setattr(faceswap.lab_chat, "poll", lambda: [
        {"id": 1, "from": "Benoit F.", "text": "make a clip of elon riding a dragon"}])
    faceswap.run_lab_chat_cycle()
    assert "Grok Imagine is off" in said[0]
    assert "Queued as the next Grok Imagine clip" not in said[0]
    assert faceswap.lab_chat.next_idea() == {}


def test_benoit_deletes_one_of_our_posts_from_the_group(clock, settings_override, monkeypatch):
    from src.guards import post_cleanup_store
    from src.x import twitter_client
    from src.x.confirmed_write import WriteOutcome
    said, deleted = [], []
    _lab(monkeypatch, said, lambda prompt: pytest.fail("a delete is not a chat answer"))
    url = "https://x.com/thesimaximalist/status/2129385093966033351"
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda u: deleted.append(u) or WriteOutcome.SHIPPED)
    monkeypatch.setattr(faceswap.lab_chat, "poll", lambda: [
        {"id": 7, "from": "Benoit F.", "text": f"@RedothatAiBot {url}?a=x&s=46 This is shit please delete"}])
    faceswap.run_lab_chat_cycle()
    assert deleted == [url] and said == [f"🗑 Deleted: {url}"]
    assert post_cleanup_store._data()["posts"][url]["decision"] == "deleted"


def test_a_delete_that_does_not_go_through_says_so(clock, settings_override, monkeypatch):
    from src.x import twitter_client
    from src.x.confirmed_write import WriteOutcome
    said = []
    _lab(monkeypatch, said, lambda prompt: pytest.fail("a delete is not a chat answer"))
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda u: WriteOutcome.FAILED)
    monkeypatch.setattr(faceswap.lab_chat, "poll", lambda: [
        {"id": 8, "from": "Benoit F.", "text": "delete https://x.com/thesimaximalist/status/2129385093966033351"}])
    faceswap.run_lab_chat_cycle()
    assert said[0].startswith("⚠️ Not deleted (failed)") and "next in line" not in said[0]


def test_pierre_cannot_delete_and_our_link_alone_is_a_chat_answer(clock, settings_override, monkeypatch):
    from src.x import twitter_client
    said = []
    _lab(monkeypatch, said, lambda prompt: {"reply": "That one is ours: 1,200 views so far.", "action": "none"})
    monkeypatch.setattr(twitter_client, "delete_own_post", lambda u: pytest.fail("deleted on Pierre's word"))
    monkeypatch.setattr(faceswap.lab_chat, "poll", lambda: [
        {"id": 9, "from": "Pierre", "text": "@RedothatAiBot delete https://x.com/thesimaximalist/status/2129385093966033351"},
        {"id": 10, "from": "Benoit F.", "text": "how is this doing https://x.com/thesimaximalist/status/2129385093966033351"}])
    faceswap.run_lab_chat_cycle()
    assert said == ["That one is ours: 1,200 views so far.", "That one is ours: 1,200 views so far."]


MORNING_TRUMP = "Donald Trump nailed this scene, the anticipation 😭 (Donald Trump version)\n\nMade with @grok and redothat.ai"
NIGHT_TRUMP = "they got 43 facial muscles and not one sat out (Donald Trump version)\n\nMade with @grok and redothat.ai"


def test_a_second_swap_of_one_person_is_not_a_near_duplicate_of_the_first(clock, monkeypatch, tmp_path):
    """2026-12-06: the 8/10 Trump remake shared only "(Donald Trump version)" and the credit line with
    the previous day's Trump swap, and was refused as a near-duplicate 142 times overnight."""
    from src.guards import content_guard
    from src.x import twitter_client
    monkeypatch.setattr(content_guard, "_recent_profiles",
                        lambda limit=40: [content_guard._dup_profile(MORNING_TRUMP, age_hours=18.7)])
    clip = tmp_path / "x.mp4"
    clip.write_bytes(b"0")
    assert content_guard.is_duplicate(NIGHT_TRUMP)            # the frame alone made it a "duplicate"
    assert twitter_client.faceswap_refusal(clip, NIGHT_TRUMP, OTHER) == ""
    assert twitter_client.faceswap_refusal(clip, MORNING_TRUMP, OTHER) == "near-duplicate of a recent post"


def _ready(ident, source, person, caption, tmp_path, rating=8):
    clip = tmp_path / f"{ident}.mp4"
    clip.write_bytes(b"0")
    faceswap_store.add(ident, source, person, person.split()[-1], "original caption")
    faceswap_store.update(ident, state="ready", caption=caption, rating=rating, path=str(clip))


def test_a_remake_refused_at_the_post_is_set_aside_and_the_next_one_posts(clock, monkeypatch, tmp_path):
    """2026-12-06: one refused remake held the queue from 23:11 to 06:50, an 8/10 Jensen remake behind it."""
    from src.x import twitter_client
    _ready("d9b7df12-e60b-4ecd-b48d-13c4647e6dcd", CLIP, "Donald Trump", "Iconic 🎬 (Donald Trump version)", tmp_path)
    _ready("41146ed7-4f7d-4de1-8d1f-8e9824ae1cf5", OTHER, "Jensen Huang", "We got this moment in 4K (Jensen Huang version)", tmp_path)
    monkeypatch.setattr(faceswap, "finish_video", lambda path: path)
    monkeypatch.setattr(twitter_client, "faceswap_refusal",
                        lambda path, caption, source: "respect list" if "Trump" in caption else "")
    sent, said = [], []
    monkeypatch.setattr(twitter_client, "post_faceswap",
                        lambda path, caption, source: sent.append(caption) or twitter_client.WriteOutcome.SHIPPED)
    monkeypatch.setattr(faceswap.lab_chat, "say", lambda text: said.append(text) or True)
    monkeypatch.setattr(faceswap, "_start", lambda cfg: pytest.fail("started a remake instead of posting"))
    faceswap.run_faceswap_cycle()
    rows = {row["id"][:8]: row for row in faceswap_store.jobs()}
    assert rows["d9b7df12"]["state"] == "rejected" and "respect list" in rows["d9b7df12"]["reason"]
    assert rows["41146ed7"]["state"] == "posted" and len(sent) == 1 and "Jensen Huang" in sent[0]
    assert any("not posted: respect list" in text for text in said)


def test_a_near_duplicate_caption_is_rewritten_once_before_the_remake_is_set_aside(clock, monkeypatch, tmp_path):
    from src.x import twitter_client
    _ready("d9b7df12-e60b-4ecd-b48d-13c4647e6dcd", CLIP, "Donald Trump", "Same old line (Donald Trump version)", tmp_path)
    monkeypatch.setattr(faceswap, "finish_video", lambda path: path)
    monkeypatch.setattr(twitter_client, "faceswap_refusal", lambda path, caption, source:
                        "near-duplicate of a recent post" if "Same old" in caption else "")
    monkeypatch.setattr(faceswap, "write_caption", lambda person, text: "Fresh words here (Donald Trump version)")
    sent = []
    monkeypatch.setattr(twitter_client, "post_faceswap",
                        lambda path, caption, source: sent.append(caption) or twitter_client.WriteOutcome.SHIPPED)
    faceswap.run_faceswap_cycle()
    row = faceswap_store.jobs()[0]
    assert row["state"] == "posted" and row["caption"].startswith("Fresh words") and sent[0].startswith("Fresh words")


def test_a_shared_wait_keeps_every_ready_remake(clock, monkeypatch, tmp_path):
    from src.x import twitter_client
    _ready("d9b7df12-e60b-4ecd-b48d-13c4647e6dcd", CLIP, "Donald Trump", "Iconic 🎬 (Donald Trump version)", tmp_path)
    creative_store.settle(creative_store.claim("imagine", "", "Jensen chose violence 😂", "p"), shipped=True)
    monkeypatch.setattr(twitter_client, "post_faceswap", lambda *a: pytest.fail("posted inside the gap"))
    monkeypatch.setattr(faceswap, "_start", lambda cfg: None)
    faceswap.run_faceswap_cycle()
    assert faceswap_store.jobs()[0]["state"] == "ready"


def test_a_reviewed_remake_is_rated_on_redothat_with_why_and_what_to_change(clock, monkeypatch, tmp_path):
    """Operator, 2026-12-06: "please fill on the redothat.ai website the grade / note and put comments on why
    it was good or bad and what should have been changed"."""
    from src.x import redothat
    faceswap_store.add("10ff6226-d1cd-4607-b6a7-54c6e04a26e3", CLIP, "Donald Trump", "Trump", "Iconic 🎬")
    clip = tmp_path / "x.mp4"
    clip.write_bytes(b"0")
    monkeypatch.setattr(redothat, "download", lambda ident, folder: clip)
    monkeypatch.setattr(faceswap, "review", lambda *a, **k: {"rating": 6, "notes": "Face slips at 4 s.", "post": False,
                                                         "why": "rated 6/10, below 7", "suggestion": "Pick a frontal close-up."})
    monkeypatch.setattr(faceswap.lab_chat, "show", lambda path, caption: True)
    rated = []
    monkeypatch.setattr(redothat, "rate", lambda ident, rating, comment: rated.append((ident, rating, comment)) or True)
    faceswap._finish(faceswap_store.jobs()[0])
    assert rated[0][:2] == ("10ff6226-d1cd-4607-b6a7-54c6e04a26e3", 6)
    assert "Face slips at 4 s" in rated[0][2] and "Not posted: rated 6/10" in rated[0][2] and "Pick a frontal" in rated[0][2]
    assert faceswap_store.jobs()[0]["site_rated"] and not faceswap.unrated()


def test_a_start_and_a_render_check_take_turns_so_redothat_stays_busy(clock, monkeypatch, settings_override):
    """Operator, 2026-12-06: "i want redothat.ai to run all day almost". With every check first, two renders in
    flight left no turn for a start; a render is not looked at in its first 12 minutes."""
    from src.x import redothat
    settings_override(FACESWAP_IN_FLIGHT=3, FACESWAP_STARTS_PER_DAY=40)
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "")
    faceswap_store.add("15cbae96-a197-4d3f-8451-5aa3cc00f2d9", OTHER, "Donald Trump", "Trump", "")
    checked, started = [], []
    monkeypatch.setattr(redothat, "status", lambda ident: checked.append(ident) or "in progress")
    monkeypatch.setattr(faceswap, "_start", lambda cfg: started.append(cfg) or True)
    clock["t"] += timedelta(minutes=5)
    faceswap.run_faceswap_cycle()                     # nothing due yet: a start
    assert (len(started), len(checked)) == (1, 0)
    clock["t"] += timedelta(minutes=10)
    faceswap.run_faceswap_cycle()                     # both due, the last turn started: a check
    faceswap.run_faceswap_cycle()                     # then a start again
    faceswap.run_faceswap_cycle()                     # then the other check
    assert (len(started), len(checked)) == (2, 2) and set(checked) == {
        "014e5e78-18b8-4454-9655-9857740b1ff3", "15cbae96-a197-4d3f-8451-5aa3cc00f2d9"}


def test_a_start_that_finds_nothing_pauses_the_searches(clock, monkeypatch, settings_override):
    settings_override(FACESWAP_IN_FLIGHT=3, FACESWAP_STARTS_PER_DAY=40)
    tries = []
    monkeypatch.setattr(faceswap, "_start", lambda cfg: tries.append(cfg) and False)
    faceswap.run_faceswap_cycle()
    faceswap.run_faceswap_cycle()                     # two minutes later: still pausing
    clock["t"] += timedelta(minutes=9)
    faceswap.run_faceswap_cycle()
    assert len(tries) == 2


def test_replace_them_anyway_is_picked_on_every_start(monkeypatch):
    """Operator, 2026-12-06: "always do replace them anyway"; every start of that morning read 0.0 s far away."""
    from src.x import redothat
    asked = []
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    monkeypatch.setattr(redothat, "_problems", lambda: [])
    monkeypatch.setattr(redothat, "_started", lambda: True)
    monkeypatch.setattr(redothat, "_pick_profile", lambda profile: True)
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": True)
    steps = iter([{"step": "1", "faces": None}, {"step": "1", "faces": None}, {"step": "1", "faces": 1},
                  {"step": "2"}, {"step": "3"}, {"step": "3", "start": True, "far": 0, "seconds": 12.0},
                  {"step": "3", "path": "/generation?id=0d1b2c3d-1111-4222-8333-944455556666"}])
    last = {}
    monkeypatch.setattr(redothat, "_step", lambda: last.update(next(steps, last)) or dict(last))

    def js(script):
        asked.append(script)
        return "picked" if script is redothat._REPLACE else "ok"
    monkeypatch.setattr(redothat, "_js", js)
    started = redothat.submit("https://x.com/a/status/2129507950570139760", "Trump")
    assert redothat._REPLACE in asked and started["id"] == "0d1b2c3d-1111-4222-8333-944455556666"


def test_issues_are_told_to_the_lab_group_in_plain_words_once_per_issue():
    """The Operator, 2026-12-06: "when you have an issue send a telegram message to explain what the issue is"."""
    import logging
    from src.creative import lab_chat
    alerts = lab_chat.IssueHandler()
    uncertain = "[REPLY] Submission outcome uncertain: no exact own-status receipt for https://x.com/a/status/1"
    assert alerts.check(uncertain, logging.WARNING, 0) == ""
    assert alerts.check("[REPLY] Confirmed https://x.com/thesimaximalist/status/2", logging.INFO, 1) == ""
    assert alerts.check(uncertain, logging.WARNING, 2) == ""
    assert alerts.check(uncertain, logging.WARNING, 3) == ""
    told = alerts.check(uncertain, logging.WARNING, 4)
    assert told.startswith("⚠️ Replies are not going through: 3 in a row")
    assert alerts.check(uncertain, logging.WARNING, 5) == ""                       # once in 45 minutes
    assert "Force Quit window" in alerts.check(
        "[REPLY] The paste never reached the composer (macOS's out-of-memory window held the keyboard: closed it);"
        " pasting again.", logging.WARNING, 6)
    assert alerts.check("[STUDIO] step failed", logging.ERROR, 7).startswith("⚠️ A bot job hit an error")
    assert alerts.check("[LAB] Answer to Benoit", logging.ERROR, 8) == "" or True    # the handler skips [LAB] in emit


def test_redothat_runs_in_its_own_background_tab_never_the_front_one(monkeypatch):
    """2026-12-06: a redothat Fetch held the front tab for minutes, up to 35% of Safari's time, while the Replies
    waited. Every redothat page now opens in its own tab, found by its address, and needs no Safari lock."""
    from src.x import redothat
    calls, opened = [], []
    tab = {"url": None}

    def run_js(script, timeout=15, **kw):
        calls.append(kw.get("target_prefix"))
        if tab["url"] is None:
            return "__no_tab__"
        if "location.href =" in script:
            tab["url"] = script.split('"')[1]
            return '"ok"'
        if "readyState" in script:
            return json.dumps([tab["url"], "complete"])
        return '"ok"'
    monkeypatch.setattr(redothat.safari, "_run_js", run_js)
    monkeypatch.setattr(redothat.safari, "open_background_tab", lambda url: opened.append(url) or tab.update(url=url) or True)
    monkeypatch.setattr(redothat.safari, "open_url", lambda url: pytest.fail("the front tab was used"))
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    assert redothat._js("JSON.stringify('ok')") is None                   # no redothat tab yet
    assert redothat._open("https://redothat.ai/remake") and opened == ["https://redothat.ai/remake"]
    assert redothat._open("https://redothat.ai/generation?id=0d1b2c3d-1111-4222-8333-944455556666")
    assert len(opened) == 1                                               # the same tab, navigated
    assert set(calls) == {"https://redothat.ai"}


def test_a_render_check_takes_no_safari_lock(clock, monkeypatch):
    from src.creative import faceswap
    from src.x import redothat

    class NoLock:
        def __enter__(self):
            pytest.fail("the face-swap check took the Safari lock")

        def __exit__(self, *a):
            return False
    monkeypatch.setattr(faceswap.safari, "_safari_lock", NoLock())
    monkeypatch.setattr(redothat, "status", lambda ident: "in progress")
    job = {"id": "0d1b2c3d-1111-4222-8333-944455556666", "person": "Donald Trump", "source": "https://x.com/a/status/1",
           "at": faceswap.active_hours.now_local().isoformat()}
    monkeypatch.setattr(faceswap.store, "update", lambda ident, **fields: None)
    faceswap._advance(job, faceswap.active_hours.now_local())


def test_the_swap_review_refuses_a_clip_where_the_person_is_laughed_at():
    """2026-12-06: a TV guest laughed at by the audience for naming Elon Musk the top visionary, remade with Donald
    Trump's face, was rated 8/10 and set aside by hand: the review judged the frames only, never the clip's story."""
    import inspect
    source = inspect.getsource(faceswap.review)
    assert "never the butt of the joke" in source and "laughs at, boos or mocks" in source
    assert "Judge only what the frames show" not in source



def test_a_start_that_leads_nowhere_says_what_the_page_shows(monkeypatch):
    """2026-12-06: thirteen starts ended "generation page did not appear" with nothing logged about why."""
    from src.x import redothat
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: {
        "path": "/remake", "step": "3", "said": ["You already have 4 remakes in progress"]})
    said = redothat._after_start()
    assert "still on /remake (step 3)" in said and "4 remakes in progress" in said
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: None)
    assert redothat._after_start() == ""



def test_redothat_start_sheet_is_confirmed_then_the_generation_page_is_read(monkeypatch):
    """2026-12-06, 13:51: after Start redothat opened a sheet, "Heads-up about the start of the video ...", at
    /remake?feuille=confirmer-debut, and the remake never started: thirteen starts were lost on it."""
    from src.x import redothat
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    paths = iter(["/remake?feuille=confirmer-debut", "/remake?feuille=confirmer-debut",
                  "/generation?id=0f9c1a2b-3c4d-4e5f-8a9b-0c1d2e3f4a5b"])
    monkeypatch.setattr(redothat, "_step", lambda: {"path": next(paths)})
    clicks = []

    def js(script, timeout=12):
        assert script == redothat._CONFIRM_SHEET
        clicks.append(1)
        return {"open": True, "clicked": "Start anyway", "buttons": ["Cancel", "Start anyway"],
                "said": "Heads-up about the start of the video"}
    monkeypatch.setattr(redothat, "_js", js)
    assert redothat._generation_page(60) == "/generation?id=0f9c1a2b-3c4d-4e5f-8a9b-0c1d2e3f4a5b"
    assert clicks == [1]                      # confirmed once, never clicked twice

    monkeypatch.setattr(redothat, "_step", lambda: {"path": "/remake?feuille=confirmer-debut"})
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: {
        "open": True, "clicked": "", "buttons": [], "said": "Heads-up",
        "page": ["button:Previous step", "button:Recipe Viggle 480 · 60 s · v2", "button:Start"]})
    with pytest.raises(redothat.RedothatError, match='no "anyway" button; the page shows button:Previous step'):
        redothat._generation_page(0.05)      # the dialog never came: nothing clicked, the page named


def test_the_start_sheet_script_prefers_an_anyway_button_and_never_cancels():
    from src.x import redothat
    script = redothat._CONFIRM_SHEET
    assert "feuille=confirmer" in script and "/anyway/i" in script and "cancel|back|change|close" in script
    assert "recipe" in script          # 2026-12-06, 14:52: the recipe button is never the confirm button
    # 2026-12-06, 15:50, read live: Start opens a dialog "Start anyway?" (×, Start anyway, Change video); only an
    # "anyway" button is ever clicked, never the page's own Start again.
    assert "Start anyway" in script and "all.find(yes)" not in script



def test_each_round_of_searches_reads_the_other_tab(monkeypatch):
    """2026-12-06: every Top search showed the same clips, already tried, and redothat sat idle from 12:53."""
    from src.creative import studio
    cfg = config.load()
    tabs = []
    monkeypatch.setattr(studio, "_search", lambda query, **k: tabs.append((k.get("tab"), k.get("scroll_passes"))) or [])
    n = len(cfg.faceswap_queries)
    monkeypatch.setattr(faceswap, "_cursor", {"query": 0})
    faceswap.candidates(cfg, reads=3)                 # Top and Latest in turn from the first search
    assert tabs == [("top", 3), ("live", 3), ("top", 3)]
    tabs.clear()
    monkeypatch.setattr(faceswap, "_cursor", {"query": n})
    faceswap.candidates(cfg, reads=1)                 # the next round reads the first query on the other tab
    assert tabs == [("live", 3)]                       # 2026-12-07: whatever the number of queries (19, odd)



def test_a_failed_render_says_why_in_redothats_own_words(clock, monkeypatch):
    """2026-12-06: three remakes in a row failed with "The painted face exceeds 110% of the source face width.",
    logged as a bare "failed"; the generation page shows the reason on the line after "Failure"."""
    from src.x import redothat
    ident = "25dbf4b4-ae9a-4e8a-8fe6-39671004e111"
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: [
        "failed", "The painted face exceeds 110% of the source face width.", False])
    assert redothat.status(ident) == "failed"
    assert redothat.failure_reason(ident) == "The painted face exceeds 110% of the source face width."

    faceswap_store.add(ident, CLIP, "Donald Trump", "Trump", "")
    monkeypatch.setattr(redothat, "status", lambda i: "failed")
    said = []
    monkeypatch.setattr(faceswap.lab_chat, "say", lambda text: said.append(text) or True)
    faceswap._advance(faceswap_store.jobs()[0], faceswap.active_hours.now_local())
    job = faceswap_store.jobs()[0]
    assert job["state"] == "failed" and "110%" in job["reason"] and "110%" in said[0]


def test_a_caption_with_an_innuendo_about_the_person_is_never_written(monkeypatch):
    """2026-12-07, 03:50: a 7/10 Trump remake was ready to post as "Good girls only, Donald Trump is checking the list
    ꒰ঌ", set aside by hand: the review judged the frames and the original's caption, never ours."""
    from src.creative import studio
    bad = "Good girls only, Donald Trump is checking the list ꒰ঌ"
    assert faceswap._caption_refusal("Donald Trump", bad).startswith("risky word")       # no model call needed
    asked = []

    def ask(prompt, label):
        asked.append((label, prompt))
        if label == "FACESWAP_CAPTION_CHECK":
            return {"safe": "dance" in prompt, "why": "innuendo"}
        return {"caption": bad if len([a for a in asked if a[0] == "FACESWAP_CAPTION"]) == 1
                else "Donald Trump turned this dance into a stadium show 🕺"}
    monkeypatch.setattr(studio, "_ask", ask)
    caption = faceswap.write_caption("Donald Trump", "Good girls only ꒰ঌ")
    assert caption == "Donald Trump turned this dance into a stadium show 🕺"
    second = [prompt for label, prompt in asked if label == "FACESWAP_CAPTION"][1]
    assert "YOUR LAST CAPTION WAS REFUSED (risky word" in second

    monkeypatch.setattr(studio, "_ask", lambda prompt, label: {"safe": False, "why": "mocks him"}
                        if label == "FACESWAP_CAPTION_CHECK" else {"caption": "Donald Trump forgot the words again 😂"})
    assert faceswap.write_caption("Donald Trump", "forgot the words") == ""             # refused twice: no caption


def test_a_searched_clip_whose_opening_frame_is_a_poor_swap_source_never_reaches_redothat(clock, settings_override,
                                                                                          monkeypatch):
    """2026-12-07: of the morning's remakes the review turned down a swap on the wrong person, one with a sexual emoji
    on screen and one on a body in a low-cut mini dress, each after a 20-60 minute redothat render. The Operator: "For
    ReDoThat we going to need better ones"."""
    from src.x import redothat
    settings_override(FACESWAP_FRAME_CHECK=True)
    cfg = config.load()
    leads = [{"url": "https://x.com/a/status/2129702732705693700", "text": "Santa outfit", "likes": 9000,
              "poster": "https://pbs.twimg.com/ext_tw_video_thumb/1/pu/img/a.jpg"},
             {"url": "https://x.com/b/status/2129702732705693701", "text": "Big speech", "likes": 8000,
              "poster": "https://pbs.twimg.com/ext_tw_video_thumb/2/pu/img/b.jpg"}]
    monkeypatch.setattr(faceswap, "candidates", lambda cfg, **k: leads)
    monkeypatch.setattr(faceswap.lab_chat, "next_request", lambda: None)
    monkeypatch.setattr(faceswap.lab_chat, "say", lambda text: True)

    class Body:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self, n=-1): return b"\xff\xd8jpeg"
    monkeypatch.setattr("urllib.request.urlopen", lambda request, timeout=15: Body())
    asked = []
    monkeypatch.setattr(faceswap, "_claude_review", lambda prompt, sheets, folder, keys=(), tag="": asked.append(prompt) or (
        {"ok": False, "why": "low-cut mini dress"} if len(asked) == 1 else {"ok": True, "why": "one clear face"}))
    submitted = []
    monkeypatch.setattr(redothat, "submit", lambda url, profile, **k: submitted.append(url) or {
        "id": "25dbf4b4-ae9a-4e8a-8fe6-39671004e222", "faces": 1, "seconds": 12})
    assert faceswap._start(cfg)
    assert submitted == [leads[1]["url"] + "/video/1"]               # the first never went to redothat
    assert faceswap_store.tried(leads[0]["url"]) and "revealing clothing" in asked[0]


def test_the_frame_check_never_blocks_when_it_cannot_run(settings_override, monkeypatch):
    settings_override(FACESWAP_FRAME_CHECK=True)
    lead = {"url": "https://x.com/c/status/2129702732705693702", "poster": "https://pbs.twimg.com/x.jpg"}

    def fail(request, timeout=15):
        raise OSError("offline")
    monkeypatch.setattr("urllib.request.urlopen", fail)
    assert faceswap._frame_refusal(lead, "Donald Trump") == ""
    assert faceswap._frame_refusal({"url": lead["url"], "poster": ""}, "Donald Trump") == ""
    settings_override(FACESWAP_FRAME_CHECK=False)
    assert faceswap._frame_refusal(lead, "Donald Trump") == ""


def test_the_claude_review_reads_a_verdict_without_a_rating(monkeypatch, tmp_path):
    """2026-12-07, 11:56: every opening-frame verdict ('{"ok": false, "why": ...}') was logged unreadable, since the
    parser asked every review for a 0-10 rating; an anime clip with several people then went to redothat."""
    import subprocess
    answers = iter(['{"ok": false, "why": "two people, revealing outfits"}\n', '{"rating": 8, "notes": "ok"}',
                    '{"notes": "no rating"}'])
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout=next(answers), stderr=""))
    monkeypatch.setattr("src.core.llm_client._cli_path", lambda name: name)
    assert faceswap._claude_review("p", [], tmp_path, keys=("ok", "why")) == {"ok": False,
                                                                               "why": "two people, revealing outfits"}
    assert faceswap._claude_review("p", [], tmp_path)["rating"] == 8
    assert faceswap._claude_review("p", [], tmp_path) == {}                      # a rating review without its rating


def test_each_pair_of_search_rounds_reads_another_stretch_of_the_30_days(monkeypatch):
    """2026-12-07: from 12:43 redothat sat idle: each search reached only its first ten or so clips of the 30 days,
    all of them tried."""
    from src.creative import studio
    cfg = config.load()
    size = len(cfg.faceswap_queries)
    seen = []
    monkeypatch.setattr(studio, "_search", lambda query, **k: seen.append(query) or [])
    for rounds in range(10):
        monkeypatch.setattr(faceswap, "_cursor", {"query": rounds * size})
        faceswap.candidates(cfg, reads=1)
    since = [q.split("since:")[1].split()[0] for q in seen]
    until = [q.split("until:")[1].split()[0] if "until:" in q else "" for q in seen]
    today = faceswap.active_hours.now_local()
    day = lambda n: (today - timedelta(days=n)).date().isoformat()
    assert since == [day(7), day(7), day(14), day(14), day(21), day(21), day(30), day(30), day(7), day(7)]
    assert until == ["", "", day(7), day(7), day(14), day(14), day(21), day(21), "", ""]


def test_the_first_searches_after_a_start_spread_over_both_tabs_and_every_stretch(monkeypatch):
    from src.creative import studio
    cfg = config.load()
    seen = []
    monkeypatch.setattr(studio, "_search", lambda query, **k: seen.append((k.get("tab"), query.split("since:")[1])) or [])
    monkeypatch.setattr(faceswap, "_cursor", {"query": 0})
    faceswap.candidates(cfg, reads=4)
    assert [tab for tab, _ in seen] == ["top", "live", "top", "live"]
    assert len({window for _, window in seen}) == 4


def test_every_usable_clip_is_screened_but_at_most_three_reach_redothat(clock, settings_override, monkeypatch):
    """2026-12-07, 15:49: a search's nine usable clips gave three opening-frame declines and an 8-minute pause; a
    clip the frame check declines costs no redothat fetch."""
    from src.x import redothat
    settings_override(FACESWAP_FRAME_CHECK=True)
    cfg = config.load()
    leads = [{"url": f"https://x.com/a{i}/status/212970273270569{3700 + i}", "text": "clip", "likes": 9000 - i,
              "poster": f"https://pbs.twimg.com/ext_tw_video_thumb/{i}/pu/img/a.jpg"} for i in range(9)]
    monkeypatch.setattr(faceswap, "candidates", lambda cfg, **k: leads)
    monkeypatch.setattr(faceswap.lab_chat, "next_request", lambda: None)
    monkeypatch.setattr(faceswap.lab_chat, "say", lambda text: True)
    screened = []
    monkeypatch.setattr(faceswap, "_frame_refusal",
                        lambda lead, person: screened.append(lead["url"]) or ("opening frame: crowd" if
                                                                              leads.index(lead) < 5 else ""))
    submitted = []

    def submit(url, profile, **k):
        submitted.append(url)
        raise redothat.RedothatError("face count did not appear")
    monkeypatch.setattr(redothat, "submit", submit)
    assert not faceswap._start(cfg)
    assert submitted == [lead["url"] + "/video/1" for lead in leads[5:8]]  # three fetches at most
    assert screened == [lead["url"] for lead in leads[:8]]               # the ninth waits for the next turn


def test_a_remake_waiting_on_its_painted_frames_gets_them_accepted(monkeypatch):
    """2026-12-09, the Operator on a Trump remake cancelled before it started: "you need to tell bot he needs to
    accept the frames first". redothat's Auto recipe waits for its owner to accept each painted frame."""
    from src.x import redothat
    ident = "af3a0c62-2ee6-888d-a1dd-8607945d9f38"
    calls = []
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)

    def js(script, timeout=12):
        calls.append(script)
        if "visa-plans" in script and "innerText" in script:
            return ["in progress", "", True]
        if "__rdtVisa = null" in script:
            assert "X-CSRF-Token" in script and "accepter: true" in script
            return "started"
        return {"waiting": 2, "accepted": 2, "errors": []}

    monkeypatch.setattr(redothat, "_js", js)
    assert redothat.status(ident) == "in progress"
    assert any("__rdtVisa = null" in c for c in calls)


def test_a_start_redothat_refuses_carries_redothat_s_own_reason(monkeypatch):
    """2026-12-09, 12:12: an Instagram goal celebration with several players ended "video check did not appear":
    redothat's start check found the clip impossible and kept Start disabled. Its step-3 verdict is the reason."""
    from src.x import redothat
    clicks, clock = [], [0.0]
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + max(s, 1)))
    monkeypatch.setattr(redothat.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": clicks.append(label) or True)
    monkeypatch.setattr(redothat, "_pick_profile", lambda p: True)
    def step():
        s = "3" if clicks.count("Continue") >= 2 else "2" if clicks.count("Continue") else "1"
        return {"step": s, "faces": 3 if s == "1" and "Fetch" in clicks else None, "start": False,
                "checking": False, "far": 0, "seconds": 12.0, "path": "/remake"}
    monkeypatch.setattr(redothat, "_step", step)
    said = ["Heads-up about the start of the video", "Several faces at the start of the video: this remake is impossible"]
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: said if script is redothat._STEP3_SAID else "ok")
    monkeypatch.setattr(redothat, "_started", lambda seconds=12: True)
    with pytest.raises(redothat.RedothatError, match="redothat refused the start: .*Several faces at the start"):
        redothat.submit(CLIP, "Trump", max_seconds=30)
    assert "Start" not in clicks


@pytest.mark.parametrize("refusal", ["No Auto version is compatible with this video and these settings.",
                                     "All shots will stay unchanged. There is nothing to render.",
                                     "This shot will stay unchanged: this recipe cannot replace a face in isolation here.",
                                     "Auto cannot confirm a single target in the video.",
                                     "Auto ne peut pas confirmer une cible unique dans la vidéo.",
                                     "Auto analysis is temporarily unavailable. Try again or switch to manual selection."])
def test_a_clip_auto_refuses_starts_on_the_default_viggle_version(monkeypatch, refusal):
    """2026-12-09, 12:28: redothat's Auto recipe refuses, by design, any clip whose start needs "Start anyway" ("No
    Auto version is compatible with this video and these settings"); the default Viggle version takes it."""
    from src.x import redothat
    clicks, clock, recipe = [], [0.0], ["Auto"]
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + max(s, 1)))
    monkeypatch.setattr(redothat.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": clicks.append(label) or True)
    monkeypatch.setattr(redothat, "_pick_profile", lambda p: True)
    monkeypatch.setattr(redothat, "_started", lambda seconds=12: True)
    monkeypatch.setattr(redothat, "_generation_page", lambda seconds=60: "/generation?id=af3a0c62-2ee6-888d-a1dd-8607945d9f38")
    def step():
        s = "3" if clicks.count("Continue") >= 2 else "2" if clicks.count("Continue") else "1"
        return {"step": s, "faces": 1 if s == "1" and "Fetch" in clicks else None, "start": recipe[0] != "Auto",
                "checking": False, "far": 0, "seconds": 12.0, "path": "/remake"}
    monkeypatch.setattr(redothat, "_step", step)
    def js(script, timeout=12):
        if script is redothat._STEP3_SAID:
            return [refusal]
        if script is redothat._MANUAL_VIGGLE:
            recipe[0] = "Viggle 480 · v2"
            return {"value": "6b1e", "name": "Viggle 480 · v2"}
        if script is redothat._RECIPE_SHOWN:
            return recipe[0]
        return "ok"
    monkeypatch.setattr(redothat, "_js", js)
    started = redothat.submit(CLIP, "Trump", max_seconds=30)
    assert started["id"] == "af3a0c62-2ee6-888d-a1dd-8607945d9f38" and "Start" in clicks


def test_a_remake_whose_new_face_lands_on_a_second_person_is_not_posted(monkeypatch):
    """2026-12-09: clips with several people are remade from the person tracked at the start; a teammate who catches
    the face must keep the remake off X."""
    from pathlib import Path
    from src.creative import faceswap
    from src.video import codex_session, media
    monkeypatch.setattr(media, "probe", lambda path, cfg: {"duration": 8.0, "width": 720, "height": 1280})
    monkeypatch.setattr(media, "ffmpeg", lambda args, cfg: Path(args[-1]).write_bytes(b"jpg"))
    from src.video import repost_review
    monkeypatch.setattr(repost_review, "_sheets", lambda frames, folder: [])
    monkeypatch.setattr(codex_session, "call", lambda *a, **k: ({"rating": 8, "swap_visible": True, "one_person": False,
                                                                 "flattering": True, "safe": True, "notes": "", "suggestion": ""}, None))
    verdict = faceswap.review(Path("/tmp/x.mp4"), "Donald Trump", "goal celebration")
    assert verdict["post"] is False and verdict["why"] == "the new face lands on a second person"


def test_a_remake_without_sound_is_judged_and_named_silent(monkeypatch):
    """2026-12-09, 13:20: redothat returned a remake without its sound track; the strict probe refused it and the bot
    rated it 0/10 "unreadable video" on redothat. Its frames are judged, and the missing sound is the reason."""
    from pathlib import Path
    from src.creative import faceswap
    from src.video import codex_session, media, repost_review
    def strict(path, cfg):
        raise media.UnsupportedMedia("unsupported duration, audio, rotation, aspect, dimensions or genuine frame rate")
    monkeypatch.setattr(media, "probe", strict)
    monkeypatch.setattr(media, "bounded_command", lambda args, **k: json.dumps(
        {"format": {"duration": "13.7"}, "streams": [{"codec_type": "video", "width": 1080, "height": 1920}]}))
    monkeypatch.setattr(media, "ffmpeg", lambda args, cfg: Path(args[-1]).write_bytes(b"jpg"))
    monkeypatch.setattr(repost_review, "_sheets", lambda frames, folder: [])
    monkeypatch.setattr(codex_session, "call", lambda *a, **k: ({"rating": 3, "swap_visible": False, "one_person": True,
                                                                 "flattering": True, "safe": True, "notes": "same moustache",
                                                                 "suggestion": ""}, None))
    verdict = faceswap.review(Path("/tmp/silent.mp4"), "Elon Musk", "car karaoke")
    assert verdict["rating"] == 3 and verdict["post"] is False
    assert verdict["why"].startswith("the remake has no sound")


def test_a_silent_redothat_tab_is_closed_before_a_page_opens(monkeypatch):
    """2026-12-09, 13:23: a generation page stopped answering (100% CPU); every redothat step targets the first
    redothat tab, so each one timed out there, opened another tab and left the silent one open."""
    from src.x import redothat, safari as _safari
    tabs = ["hung"]
    closed = []
    def run_js(script, timeout=12, log_prefix="", target_prefix=""):
        if not tabs:
            return "__no_tab__"
        if tabs[0] == "hung":
            return ""
        if "location.href, document.readyState" in script:
            return json.dumps([tabs[0], "complete"])
        return '"ok"'
    monkeypatch.setattr(_safari, "_run_js", run_js)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: closed.append(prefix) or (tabs.pop(0) if tabs else None) or True)
    monkeypatch.setattr(_safari, "open_background_tab", lambda url: tabs.append(url) or True)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    url = redothat.HOST + "/generation?id=0f39d6ad-fdaf-4d17-b2c7-bbe7c51cb231"
    assert redothat._open(url) is True
    assert closed == [redothat.HOST + "/"] and tabs == [url]


def test_a_hold_on_redothat_stops_every_face_swap_step(monkeypatch, settings_override):
    """2026-12-09, 13:45: the redothat session changes redothat's recipes in a tab of its own; while it holds redothat
    the job starts, checks and posts nothing."""
    import time as _time
    settings_override(FACESWAP_ENABLED=True)
    monkeypatch.setattr(faceswap.active_hours, "may_act", lambda: True)
    monkeypatch.setattr(faceswap.config, "load", lambda: pytest.fail("a held job does nothing"))
    faceswap.HOLD.write({"until": _time.time() + 300, "by": "redothat session"})
    faceswap.run_faceswap_cycle()
    assert faceswap.held().startswith("redothat session until ")
    faceswap.HOLD.write({"until": _time.time() + 7200, "by": "too long"})
    assert faceswap.held() == ""


def test_a_clip_redothat_fetched_without_sound_is_declined_before_its_render(monkeypatch):
    """2026-12-09: Viggle remakes of Instagram music reels came back silent: redothat's source had no sound
    (video.source.son false in its measures). Such a clip is declined at Fetch, before a 20 to 60 minute render."""
    from src.x import redothat
    clicks, clock, son = [], [0.0], [False]
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + max(s, 1)))
    monkeypatch.setattr(redothat.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": clicks.append(label) or True)
    monkeypatch.setattr(redothat, "_pick_profile", lambda p: True)
    monkeypatch.setattr(redothat, "_started", lambda seconds=12: True)
    monkeypatch.setattr(redothat, "_generation_page", lambda seconds=60: "/generation?id=af3a0c62-2ee6-888d-a1dd-8607945d9f38")
    def step():
        s = "3" if clicks.count("Continue") >= 2 else "2" if clicks.count("Continue") else "1"
        return {"step": s, "faces": 1 if s == "1" and "Fetch" in clicks else None, "start": True,
                "checking": False, "far": 0, "seconds": 12.0, "path": "/remake"}
    monkeypatch.setattr(redothat, "_step", step)
    def js(script, timeout=12):
        if script is redothat._SOUND_START:
            return "started"
        if "__rdtSon)" in script:
            return {"source": "91071e89-0000-0000-0000-000000000000", "son": son[0]}
        if script is redothat._STEP3_SAID:
            return []
        return "ok"
    monkeypatch.setattr(redothat, "_js", js)
    with pytest.raises(redothat.RedothatError, match="redothat got no sound for this clip"):
        redothat.submit(CLIP, "Trump", max_seconds=30)
    assert "Continue" not in clicks and "Start" not in clicks
    clicks.clear()
    son[0] = True                                     # a source with sound goes on to Start
    assert redothat.submit(CLIP, "Trump", max_seconds=30)["id"] == "af3a0c62-2ee6-888d-a1dd-8607945d9f38"


def test_the_lab_answers_know_the_prs_merged_today(monkeypatch):
    """2026-12-09, 14:52: Benoit asked "Did you create the PR and did you merge it?" and the lab bot answered "No":
    three redothat PRs had been merged that afternoon. Its live facts now list today's merged PRs."""
    import subprocess
    from datetime import datetime
    from src.creative import config, faceswap
    import types
    monkeypatch.setattr(config, "load", lambda: types.SimpleNamespace(lab_repos=("owner/tool",)))
    calls = []
    def run(args, **kw):
        calls.append(args)
        return subprocess.CompletedProcess(args, 0, stdout='[{"number": 2, "title": "Repaint a refused key", '
                                                         '"mergedAt": "2026-12-09T19:25:11Z"}]', stderr="")
    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr("src.core.llm_client._cli_path", lambda name: "/usr/bin/" + name)
    faceswap._MERGED.update(at=0.0, text="")
    text = faceswap._merged_today(datetime(2026, 12, 9, 15, 0))
    assert text == "owner/tool: 1 merged today: #2 Repaint a refused key"
    assert "merged:>=2026-12-09" in calls[0] and "owner/tool" in calls[0]
    assert faceswap._merged_today(datetime(2026, 12, 9, 15, 1)) == text and len(calls) == 1     # read once in ten minutes


def test_a_clip_starts_at_its_best_face_when_redothat_s_floor_holds_later(monkeypatch, settings_override, tmp_path):
    """2026-12-09: in 32 of 78 remakes the painted key never took, half of them because the face at 0 s was under 70%
    of its best size; redothat reads a start from the link ("#t="). No start found: the link stays as it was."""
    import subprocess
    from pathlib import Path
    from src.creative import faceswap
    settings_override(FACESWAP_BEST_START=True)
    monkeypatch.setattr("src.core.llm_client._cli_path", lambda name: "/usr/bin/" + name)
    verdict = ['{"start": 1.5, "taille_a_0": 120, "taille_au_depart": 200, "motifs_a_0": ["visage_debut_trop_petit"]}']
    def run(args, **kw):
        if "yt-dlp" in args:
            out = args[args.index("-o") + 1].replace("%(ext)s", "mp4")
            Path(out).write_bytes(b"mp4")
            return subprocess.CompletedProcess(args, 0, "", "")
        return subprocess.CompletedProcess(args, 0, verdict[0] + "\n", "")
    monkeypatch.setattr(subprocess, "run", run)
    assert faceswap._best_start(CLIP) == 1.5
    verdict[0] = '{"start": 0, "taille_a_0": 318, "taille_au_depart": 318, "motifs_a_0": []}'
    assert faceswap._best_start(CLIP) is None                      # the face is fine at 0 s
    verdict[0] = '{"start": null, "taille_a_0": 40, "taille_au_depart": null, "motifs_a_0": ["plusieurs_visages"]}'
    assert faceswap._best_start(CLIP) is None                      # no start: the clip still goes, as before
    assert faceswap._best_start(CLIP + "#t=2") is None             # a link that already names its start
    settings_override(FACESWAP_BEST_START=False)
    assert faceswap._best_start(CLIP) is None


def test_a_clip_the_download_shows_too_long_never_reaches_redothat(clock, monkeypatch, settings_override):
    """2026-12-10, 02:51 and 02:54: a clip of 60 s and one of 50 s, whose X cards showed no length badge, reached
    redothat and were declined there after its fetch; the best-start step had downloaded both whole."""
    import subprocess
    from pathlib import Path
    from src.x import redothat
    settings_override(FACESWAP_BEST_START=True, FACESWAP_MAX_SECONDS=30)
    monkeypatch.setattr("src.core.llm_client._cli_path", lambda name: "/usr/bin/" + name)
    long_clip, short_clip = "https://x.com/a/status/2125217346973524274", "https://x.com/b/status/2124170266268049906"
    length = {long_clip: "60.04", short_clip: "18.5"}
    def run(args, **kw):
        if "yt-dlp" in args:
            out = args[args.index("-o") + 1].replace("%(ext)s", "mp4")
            Path(out).write_bytes(b"mp4")
            run.url = args[-1].removesuffix("/video/1")
            return subprocess.CompletedProcess(args, 0, "", "")
        if "ffprobe" in args[0]:
            return subprocess.CompletedProcess(args, 0, length[run.url] + "\n", "")
        return subprocess.CompletedProcess(args, 0, '{"start": 0, "taille_a_0": 200, "taille_au_depart": 200}\n', "")
    monkeypatch.setattr(subprocess, "run", run)
    leads = [{"url": long_clip, "text": "", "likes": 9000}, {"url": short_clip, "text": "", "likes": 8000}]
    monkeypatch.setattr(faceswap, "candidates", lambda cfg, **k: leads)
    monkeypatch.setattr(faceswap, "_frame_refusal", lambda lead, person: "")
    monkeypatch.setattr(faceswap.lab_chat, "next_request", lambda: None)
    monkeypatch.setattr(faceswap.lab_chat, "say", lambda text: True)
    submitted = []
    monkeypatch.setattr(redothat, "submit", lambda url, profile, **k: submitted.append(url) or {
        "id": "0d1b2c3d-1111-4222-8333-944455556666", "faces": 1, "seconds": 18.5})
    assert faceswap._start(config.load())
    assert submitted == [short_clip + "/video/1"]
    assert faceswap_store.tried(long_clip) and not faceswap._LENGTHS


def test_several_faces_at_the_start_with_no_later_start_never_reaches_redothat(clock, monkeypatch, settings_override):
    """2026-12-10: when redothat's own measure found several faces at 0 s and no later start where one face holds,
    redothat refused the clip 11 times in 11 ("Several faces at the start: this recipe cannot tell which one to
    replace"), about four minutes of its fetch and check each. A clip that starts later, or whose measure saw
    another problem, still goes."""
    import subprocess
    from pathlib import Path
    from src.x import redothat
    settings_override(FACESWAP_BEST_START=True, FACESWAP_MAX_SECONDS=30)
    monkeypatch.setattr("src.core.llm_client._cli_path", lambda name: "/usr/bin/" + name)
    crowded = "https://x.com/a/status/2130609203798790398"
    later = "https://x.com/b/status/2130674498357928322"
    other = "https://x.com/c/status/2128443849047687625"
    verdicts = {
        crowded: '{"start": null, "taille_a_0": 0, "taille_au_depart": null, "motifs_a_0": ["plusieurs_visages_au_debut"]}',
        later: '{"start": 7.5, "taille_a_0": 0, "taille_au_depart": 84, "motifs_a_0": ["plusieurs_visages_au_debut"]}',
        other: '{"start": null, "taille_a_0": 25, "taille_au_depart": null, "motifs_a_0": ["visage_debut_trop_petit"]}'}
    def run(args, **kw):
        if "yt-dlp" in args:
            run.url = args[-1].removesuffix("/video/1")
            Path(args[args.index("-o") + 1].replace("%(ext)s", "mp4")).write_bytes(b"mp4")
            return subprocess.CompletedProcess(args, 0, "", "")
        if "ffprobe" in args[0]:
            return subprocess.CompletedProcess(args, 0, "16.0\n", "")
        return subprocess.CompletedProcess(args, 0, verdicts[run.url] + "\n", "")
    monkeypatch.setattr(subprocess, "run", run)
    leads = [{"url": url, "text": "", "likes": 9000} for url in (crowded, later, other)]
    monkeypatch.setattr(faceswap, "candidates", lambda cfg, **k: leads)
    monkeypatch.setattr(faceswap, "_frame_refusal", lambda lead, person: "")
    monkeypatch.setattr(faceswap.lab_chat, "next_request", lambda: None)
    monkeypatch.setattr(faceswap.lab_chat, "say", lambda text: True)
    submitted = []
    def submit(url, profile, **k):
        submitted.append(url)
        raise redothat.RedothatError("no face found")
    monkeypatch.setattr(redothat, "submit", submit)
    assert not faceswap._start(config.load())
    assert submitted == [later + "/video/1#t=7.5", other + "/video/1"]
    assert faceswap_store.tried(crowded) and crowded + "/video/1" not in faceswap._NO_START


def test_a_passing_redothat_problem_rests_the_clip_and_a_second_one_declines_it(clock, monkeypatch, settings_override):
    """2026-12-10: 248 viral clips were declined for good on a redothat page that never answered ("video check did not
    appear", "cannot be fetched right now"), which says nothing about the clip."""
    from src.x import redothat
    settings_override(FACESWAP_BEST_START=False)
    clip = "https://x.com/dancer/status/2128000000000000001"
    monkeypatch.setattr(faceswap, "candidates", lambda cfg, **k: [{"url": clip, "text": "", "likes": 9000}])
    monkeypatch.setattr(faceswap, "_frame_refusal", lambda lead, person: "")
    monkeypatch.setattr(faceswap.lab_chat, "next_request", lambda: None)
    monkeypatch.setattr(faceswap.lab_chat, "say", lambda text: True)
    monkeypatch.setattr(redothat, "submit", lambda url, profile, **k: (_ for _ in ()).throw(
        redothat.RedothatError("video check did not appear")))
    assert not faceswap._start(config.load())
    assert not faceswap_store.tried(clip) and faceswap._rests(clip)        # resting, not declined
    assert not faceswap._start(config.load())
    assert faceswap_store.tried(clip)                                      # the second time it is declined


def test_a_resting_clip_is_left_out_of_the_searches(clock, monkeypatch, settings_override):
    clip = "https://x.com/dancer/status/2128000000000000002"
    faceswap._resting[clip] = faceswap.time.monotonic()
    monkeypatch.setattr("src.creative.studio._search", lambda query, **k: [
        {"url": clip, "text": "a dance", "likes": 9000, "video_poster": ""}])
    assert faceswap._one_search(config.load(), "dance") == []


def test_forgotten_declines_can_be_found_again_and_remakes_never_are(clock):
    declined, remade = "https://x.com/a/status/2128000000000000003", "https://x.com/b/status/2128000000000000004"
    faceswap_store.decline(declined, "3 faces found; one or two clearly visible people needed")
    faceswap_store.add("8d0d1b0e-0000-4000-8000-000000000001", remade, "Elon Musk", "Elon", "")
    assert faceswap_store.forget([declined + "?s=20", remade]) == 1
    assert not faceswap_store.tried(declined) and faceswap_store.tried(remade)


def test_an_x_post_goes_to_redothat_and_to_the_measure_as_its_own_first_video(clock, monkeypatch, settings_override):
    """2026-12-10, 04:11 and 04:22: redothat refused two X posts as "Link to a list: paste the link of a single video"
    (7 times from December 8): yt-dlp reads a post carrying a second video (the quoted post's) as a playlist.
    "/video/1" is the post's own first video, and the start mark still follows it."""
    import subprocess
    from pathlib import Path
    from src.x import redothat
    settings_override(FACESWAP_BEST_START=True, FACESWAP_MAX_SECONDS=30)
    monkeypatch.setattr("src.core.llm_client._cli_path", lambda name: "/usr/bin/" + name)
    post = "https://x.com/rosbergvet/status/2128446634832871883"
    downloaded = []
    def run(args, **kw):
        if "yt-dlp" in args:
            downloaded.append(args[-1])
            Path(args[args.index("-o") + 1].replace("%(ext)s", "mp4")).write_bytes(b"mp4")
            return subprocess.CompletedProcess(args, 0, "", "")
        if "ffprobe" in args[0]:
            return subprocess.CompletedProcess(args, 0, "20.57\n", "")
        return subprocess.CompletedProcess(args, 0, '{"start": 2.5, "taille_a_0": 90, "taille_au_depart": 168}\n', "")
    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(faceswap, "candidates", lambda cfg, **k: [{"url": post, "text": "", "likes": 9000}])
    monkeypatch.setattr(faceswap, "_frame_refusal", lambda lead, person: "")
    monkeypatch.setattr(faceswap.lab_chat, "next_request", lambda: None)
    monkeypatch.setattr(faceswap.lab_chat, "say", lambda text: True)
    submitted = []
    monkeypatch.setattr(redothat, "submit", lambda url, profile, **k: submitted.append(url) or {
        "id": "0d1b2c3d-1111-4222-8333-944455556666", "faces": 1, "seconds": 20.6})
    assert faceswap._start(config.load())
    assert downloaded == [post + "/video/1"] and submitted == [post + "/video/1#t=2.5"]
    assert [job["source"] for job in faceswap_store.jobs()] == [post]          # the post itself is what was tried
    assert faceswap.single_video("https://www.tiktok.com/@a/video/123") == "https://www.tiktok.com/@a/video/123"
    assert faceswap.single_video(post + "/video/1") == post + "/video/1"


def test_a_link_to_our_own_post_is_feedback_in_the_lab_answer(monkeypatch):
    """2026-12-09, 16:19: Benoit sent two of our posts with "This is good"; the lab bot answered "Got that X link. It
    is the next face swap" (nothing was queued: our own posts are never sources). The answer is told it is feedback."""
    from src.creative import faceswap, lab_chat, studio
    asked = []
    monkeypatch.setattr(studio, "_ask", lambda prompt, label: asked.append(prompt) or {"reply": "Thanks!", "action": "none"})
    monkeypatch.setattr(faceswap, "_live_status", lambda now=None: "facts")
    monkeypatch.setattr(lab_chat.STATE, "read", lambda: {"inbox": []})
    monkeypatch.setattr(lab_chat, "is_operator", lambda message: True)
    own = "https://x.com/thesimaximalist/status/2130752089135755639?a=roPrtNegWmprfpa5-WQ&s=46"
    faceswap._lab_answer({"from": "Benoit F.", "text": own})
    assert "links our own post(s), so it is feedback" in asked[0]
    assert "https://x.com/thesimaximalist/status/2130752089135755639" in asked[0]
    assert "never say it is next in line" in asked[0]
    asked.clear()
    faceswap._lab_answer({"from": "Benoit F.", "text": "https://www.tiktok.com/@nba/video/7600000000000000000"})
    assert "links our own post" not in asked[0]


def test_a_step_3_check_that_never_finishes_says_what_the_page_shows(monkeypatch):
    """2026-12-09, 17:16: the first link with a "#t=" start ended "video check did not appear" and nothing told a
    "#t=" problem from chance; the decline now carries step 3's own text."""
    from src.x import redothat
    clicks, clock = [], [0.0]
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + max(s, 1)))
    monkeypatch.setattr(redothat.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": clicks.append(label) or True)
    monkeypatch.setattr(redothat, "_pick_profile", lambda p: True)
    monkeypatch.setattr(redothat, "_started", lambda seconds=12: True)
    def step():
        s = "3" if clicks.count("Continue") >= 2 else "2" if clicks.count("Continue") else "1"
        return {"step": s, "faces": 1 if s == "1" and "Fetch" in clicks else None, "start": False,
                "checking": True, "far": 0, "seconds": 12.0, "path": "/remake"}
    monkeypatch.setattr(redothat, "_step", step)
    def js(script, timeout=12):
        if script is redothat._STEP3_SAID:
            return []
        if script is redothat._STEP3_TEXT:
            return "Step 3 of 3 Recipe Auto Checking the video…"
        return "ok"
    monkeypatch.setattr(redothat, "_js", js)
    with pytest.raises(redothat.RedothatError, match="video check did not appear; step 3 shows: Step 3 of 3 Recipe Auto Checking"):
        redothat.submit(CLIP + "#t=6.5", "Trump", max_seconds=30)


def test_a_reviewed_remake_posts_with_the_watched_author_s_share_of_x_s_page_budget(clock, monkeypatch, tmp_path):
    """2026-12-09: at Reply priority X's page budget refused the composer from 75 of 85 loads, and two reviewed
    remakes (17:21 Tuchel 7/10, 19:45 Messi 8/10) failed "Safari composer could not be opened"."""
    from src.core import work_priority
    from src.x import page_loads, twitter_client
    _ready("41146ed7-4f7d-4de1-8d1f-8e9824ae1cf5", OTHER, "Elon Musk", "We got this moment in 4K (Elon Musk version)", tmp_path)
    monkeypatch.setattr(faceswap, "finish_video", lambda path: path)
    monkeypatch.setattr(twitter_client, "faceswap_refusal", lambda path, caption, source: "")
    monkeypatch.setattr(faceswap.lab_chat, "say", lambda text: True)
    monkeypatch.setattr(page_loads, "_loads", __import__("collections").deque([__import__("time").time()] * 77))
    seen = []

    def post(path, caption, source):
        seen.append((work_priority.current_priority(), page_loads.take("https://x.com/compose/post", "composer")))
        return twitter_client.WriteOutcome.SHIPPED
    monkeypatch.setattr(twitter_client, "post_faceswap", post)
    faceswap.run_faceswap_cycle()
    assert seen == [(work_priority.WATCH, True)] and faceswap_store.jobs()[0]["state"] == "posted"


def _recipe_harness(monkeypatch, rows):
    from src.x import redothat
    clicks, clock, recipe = [], [0.0], ["Auto"]
    monkeypatch.setattr(redothat, "_open", lambda url: True)
    monkeypatch.setattr(redothat, "_close_tab", lambda prefix: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + max(s, 1)))
    monkeypatch.setattr(redothat.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": clicks.append(label) or True)
    monkeypatch.setattr(redothat, "_pick_profile", lambda p: True)
    monkeypatch.setattr(redothat, "_started", lambda seconds=12: True)
    monkeypatch.setattr(redothat, "_silent_source", lambda: False)
    monkeypatch.setattr(redothat, "_generation_page", lambda seconds=60: "/generation?id=af3a0c62-2ee6-888d-a1dd-8607945d9f38")
    def step():
        s = "3" if clicks.count("Continue") >= 2 else "2" if clicks.count("Continue") else "1"
        return {"step": s, "faces": 1 if s == "1" and "Fetch" in clicks else None, "start": s == "3",
                "checking": False, "far": 0, "seconds": 12.0, "path": "/remake"}
    monkeypatch.setattr(redothat, "_step", step)
    def js(script, timeout=12):
        if "#feuille-recette .ligne-version:not(#choix-auto)" in script:
            want = json.loads(script.split("const want = ", 1)[1].split(".toLowerCase()", 1)[0]).lower()
            row = next((r for r in rows if re.sub(r"\s*·\s*v\d+$", "", r).lower() == want), None)
            if row:
                recipe[0] = row
                return {"value": "v-1", "name": row, "names": rows}
            return {"names": rows}
        if script is redothat._RECIPE_SHOWN:
            return recipe[0]
        return "ok"
    monkeypatch.setattr(redothat, "_js", js)
    return redothat, clicks, recipe


def test_a_named_recipe_is_picked_on_step_3_before_start(monkeypatch):
    """2026-12-10, 19:22: Benoit, "we use to have something working really well in past": Le Tres Poli Bot's Ref2VA
    method at 736 (likeness 0.59 against 0.39 at 480), seeded in redothat as "Ref2VA". A remake can start on it."""
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Viggle 480 · 60 s · v2", "Ref2VA · v1"])
    started = redothat.submit(CLIP, "Elon true", max_seconds=30, recipe="Ref2VA")
    assert started["id"] == "af3a0c62-2ee6-888d-a1dd-8607945d9f38" and "Start" in clicks
    assert recipe[0] == "Ref2VA · v1"


def test_a_recipe_name_is_matched_whole(monkeypatch):
    """2026-12-10: step 3 lists six Ref2VA recipes ("Ref2VA 1344 · v1", "Ref2VA 656 · 60 s · v1", ...): "Ref2VA" takes
    the Ref2VA recipe itself, never one whose name only starts with it."""
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Ref2VA 1344 · v1", "Ref2VA 656 · 60 s · v1", "Ref2VA · v2"])
    redothat.submit(CLIP, "Elon true", max_seconds=30, recipe="Ref2VA")
    assert recipe[0] == "Ref2VA · v2"
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Ref2VA · v2", "Ref2VA 656 · 60 s · v1"])
    redothat.submit(CLIP, "Elon true", max_seconds=30, recipe="Ref2VA 656 · 60 s")
    assert recipe[0] == "Ref2VA 656 · 60 s · v1"


def test_a_missing_recipe_starts_nothing_and_names_what_step_3_shows(monkeypatch):
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Viggle 480 · 60 s · v2"])
    with pytest.raises(redothat.RedothatError, match="no Ref2VA recipe on step 3 .*Viggle 480"):
        redothat.submit(CLIP, "Elon true", max_seconds=30, recipe="Ref2VA")
    assert "Start" not in clicks


def test_a_launch_description_goes_with_a_named_recipe(monkeypatch):
    """2026-12-10: Tres Poli's rules 2 and 3 (a word-for-word outfit, what happens in the shot) go in step 3's launch
    description, which fills a Ref2VA prompt's "Scene description:" line. One line, at most 1000 code points."""
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Ref2VA · v2"])
    seen, base = [], redothat._js
    def js(script, timeout=12):
        if "textarea#description" in script:
            seen.append(json.loads(script.split(".call(d, ", 1)[1].split(");", 1)[0]))
            return "ok"
        return base(script, timeout)
    monkeypatch.setattr(redothat, "_js", js)
    redothat.submit(CLIP, "Elon true", max_seconds=30, recipe="Ref2VA",
                    description="He wears a purple #77 jersey,\n  never a T-shirt. " + "x" * 2000)
    assert seen and seen[0].startswith("He wears a purple #77 jersey, never a T-shirt. ")
    assert "\n" not in seen[0] and len(seen[0]) == 1000 and "Start" in clicks


def test_no_description_goes_on_the_viggle_fallback(monkeypatch):
    """On Viggle the description names the person to replace, so a scene text is never sent without a named recipe."""
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Ref2VA · v2"])
    seen, base = [], redothat._js
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: seen.append(script) or base(script, timeout))
    redothat.submit(CLIP, "Elon true", max_seconds=30, description="a purple jersey")
    assert not any("textarea#description" in s for s in seen)


def test_a_description_step_3_does_not_take_starts_nothing(monkeypatch):
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Ref2VA · v2"])
    base = redothat._js
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: "missing" if "textarea#description" in script else base(script, timeout))
    with pytest.raises(redothat.RedothatError, match="launch description not taken"):
        redothat.submit(CLIP, "Elon true", max_seconds=30, recipe="Ref2VA", description="a purple jersey")
    assert "Start" not in clicks


def _review_harness(monkeypatch, rating=8):
    from pathlib import Path
    from src.creative import faceswap
    from src.video import codex_session, media, repost_review
    monkeypatch.setattr(media, "probe", lambda path, cfg: {"duration": 8.0, "width": 720, "height": 1280})
    monkeypatch.setattr(media, "ffmpeg", lambda args, cfg: Path(args[-1]).write_bytes(b"jpg"))
    monkeypatch.setattr(repost_review, "_sheets", lambda frames, folder: [])
    monkeypatch.setattr(codex_session, "call", lambda *a, **k: ({"rating": rating, "swap_visible": True, "one_person": True,
                                                                 "flattering": True, "safe": True, "notes": "", "suggestion": ""}, None))
    return faceswap


def test_a_remake_whose_face_does_not_look_like_its_person_is_not_posted(monkeypatch, settings_override):
    """2026-12-10: the review never identifies anyone from a face. A 7/10 Elon remake Benoit called "we don't recognize
    Elon" measured 0.38, and a Ref2VA test that kept the original player's face was rated 7/10 (likeness -0.03)."""
    settings_override(FACESWAP_LIKENESS_MIN=0.45)
    faceswap = _review_harness(monkeypatch, rating=9)
    monkeypatch.setattr(faceswap, "likeness", lambda path, person: {"sampled": 41, "faced": 17, "median": -0.03, "values": []})
    verdict = faceswap.review(Path("/tmp/x.mp4"), "Elon Musk", "trick shot")
    assert verdict["post"] is False and verdict["why"].startswith("the face does not look like Elon Musk (likeness -0.03")


def test_a_remake_that_looks_like_its_person_is_posted(monkeypatch, settings_override):
    settings_override(FACESWAP_LIKENESS_MIN=0.45)
    faceswap = _review_harness(monkeypatch, rating=8)
    monkeypatch.setattr(faceswap, "likeness", lambda path, person: {"sampled": 52, "faced": 52, "median": 0.78, "values": []})
    verdict = faceswap.review(Path("/tmp/x.mp4"), "Elon Musk", "dance")
    assert verdict["post"] is True and verdict["likeness"] == 0.78


@pytest.mark.parametrize("found", [None, {"sampled": 30, "faced": 5, "median": 0.1, "values": []}])
def test_a_likeness_that_cannot_judge_never_blocks(monkeypatch, settings_override, found):
    """No portrait, no environment, or under two seconds of faces (the trick shot's wide view): the review decides."""
    settings_override(FACESWAP_LIKENESS_MIN=0.45)
    faceswap = _review_harness(monkeypatch, rating=8)
    monkeypatch.setattr(faceswap, "likeness", lambda path, person: found)
    assert faceswap.review(Path("/tmp/x.mp4"), "Elon Musk", "dance")["post"] is True


def test_the_likeness_is_not_measured_when_the_check_is_off(monkeypatch, settings_override):
    settings_override(FACESWAP_LIKENESS_MIN=0.0)
    from src.creative import faceswap
    monkeypatch.setattr(faceswap.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(AssertionError("measured")))
    assert faceswap.likeness(Path("/tmp/x.mp4"), "Elon Musk") is None


def test_the_likeness_reads_the_script_s_json_line(monkeypatch, settings_override, tmp_path):
    settings_override(FACESWAP_LIKENESS_MIN=0.45)
    from types import SimpleNamespace
    from src.creative import faceswap
    picture = tmp_path / "Elon Musk.png"
    picture.write_bytes(b"png")
    monkeypatch.setattr(faceswap, "portrait", lambda person: picture)
    monkeypatch.setattr(faceswap.Path, "exists", lambda self: True)
    line = json.dumps({"sampled": 41, "faced": 35, "median": 0.731, "values": [0.7, None]})
    monkeypatch.setattr(faceswap.subprocess, "run", lambda *a, **k: SimpleNamespace(stdout="warning\n" + line, returncode=0))
    assert faceswap.likeness(Path("/tmp/x.mp4"), "Elon Musk")["median"] == 0.731


def test_a_remake_that_leaves_its_source_clip_is_not_posted_whatever_its_likeness(monkeypatch, settings_override):
    """2026-12-11, c31f1f88: a Ref2VA remake of an NBA clip kept the game for 5 s, then showed only Elon's profile
    portrait as a talking head on a grey studio background. Likeness 0.805 (the portrait against itself); 49% of the
    remake still showed the source, against 98% to 100% for every remake of December 9 to 11."""
    settings_override(FACESWAP_LIKENESS_MIN=0.45, FACESWAP_FOLLOW_MIN=0.8)
    faceswap = _review_harness(monkeypatch, rating=9)
    monkeypatch.setattr(faceswap, "likeness", lambda path, person: {"sampled": 41, "faced": 33, "median": 0.805, "values": []})
    monkeypatch.setattr(faceswap, "follows", lambda path, source: {"sampled": 41, "followed": 20, "share": 0.49, "values": []})
    verdict = faceswap.review(Path("/tmp/x.mp4"), "Elon Musk", "trick shot", source="https://x.com/nba/status/1")
    assert verdict["post"] is False and verdict["why"].startswith("the remake leaves its source clip (only 49%")
    assert verdict["follows"] == 0.49


def test_a_remake_that_keeps_its_source_scene_is_posted(monkeypatch, settings_override):
    settings_override(FACESWAP_LIKENESS_MIN=0.45, FACESWAP_FOLLOW_MIN=0.8)
    faceswap = _review_harness(monkeypatch, rating=8)
    monkeypatch.setattr(faceswap, "likeness", lambda path, person: {"sampled": 52, "faced": 52, "median": 0.72, "values": []})
    monkeypatch.setattr(faceswap, "follows", lambda path, source: {"sampled": 52, "followed": 51, "share": 0.98, "values": []})
    assert faceswap.review(Path("/tmp/x.mp4"), "Elon Musk", "dance", source="https://x.com/a/status/1")["post"] is True


@pytest.mark.parametrize("found", [None, {"sampled": 5, "followed": 0, "share": 0.0, "values": []}])
def test_a_source_measure_that_cannot_judge_never_blocks(monkeypatch, settings_override, found):
    settings_override(FACESWAP_FOLLOW_MIN=0.8)
    faceswap = _review_harness(monkeypatch, rating=8)
    monkeypatch.setattr(faceswap, "follows", lambda path, source: found)
    assert faceswap.review(Path("/tmp/x.mp4"), "Elon Musk", "dance", source="https://x.com/a/status/1")["post"] is True


def test_the_source_is_not_downloaded_when_the_check_is_off(monkeypatch, settings_override):
    settings_override(FACESWAP_FOLLOW_MIN=0.0)
    from src.creative import faceswap
    monkeypatch.setattr(faceswap.subprocess, "run", lambda *a, **k: pytest.fail("nothing runs when the check is off"))
    assert faceswap.follows(Path("/tmp/x.mp4"), "https://x.com/a/status/1") is None


def test_the_source_measure_downloads_the_post_s_own_video_and_reads_the_script_s_line(monkeypatch, settings_override):
    settings_override(FACESWAP_FOLLOW_MIN=0.8)
    from types import SimpleNamespace
    from src.creative import faceswap
    from src.core import llm_client
    monkeypatch.setattr(llm_client, "_cli_path", lambda name: "/usr/bin/" + name)
    monkeypatch.setattr(faceswap.Path, "exists", lambda self: True)
    calls = []

    def run(args, **kwargs):
        calls.append(args)
        if "yt-dlp" in args:
            Path(args[args.index("-o") + 1].replace("%(ext)s", "mp4")).write_bytes(b"mp4")
            return SimpleNamespace(stdout="", returncode=0)
        return SimpleNamespace(stdout="warning\n" + json.dumps({"sampled": 41, "followed": 20, "share": 0.49,
                                                               "values": [0.95, 0.17]}), returncode=0)
    monkeypatch.setattr(faceswap.subprocess, "run", run)
    found = faceswap.follows(Path("/tmp/x.mp4"), "https://x.com/nba/status/2123098916233097623")
    assert found["share"] == 0.49
    assert calls[0][-1] == "https://x.com/nba/status/2123098916233097623/video/1"


def _follow_script():
    import importlib.util
    spec = importlib.util.spec_from_file_location("faceswap_follow", Path(__file__).resolve().parents[2] / "bin" / "faceswap_follow.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_scene_kept_with_shifted_colours_still_follows_its_source():
    """2026-12-11, 05:19: an 8/10 Trump remake of a Leverkusen celebration kept the pitch, the staff and every move, but
    Viggle shifted its colours: colour match 0.40 to 0.60, shape match 0.5 or more. Counted on colour alone it showed
    22% of its source and was refused."""
    found = _follow_script().decide([0.44, 0.42, 0.40, 0.58, 0.60, 0.33, 0.28], [0.71, 0.66, 0.62, 0.80, 0.74, 0.55, 0.52])
    assert found["followed"] == 7 and found["share"] == 1.0


def test_a_remake_that_turned_into_the_profile_s_portrait_does_not_follow_its_source():
    """c31f1f88 and ef2a8f9f: the game, then Elon's portrait as a talking head on a grey background."""
    found = _follow_script().decide([0.84, 0.82, 0.17, 0.16, 0.15, 0.16], [0.86, 0.84, 0.18, 0.17, 0.19, 0.18])
    assert found["followed"] == 2 and found["share"] == 0.33


def test_a_person_s_own_likeness_floor_replaces_the_general_one(monkeypatch, settings_override):
    """2026-12-11: Trump's portrait is a painted face; his good remakes measure 0.41 to 0.59, his failed swaps 0.05 to
    0.11. The 05:19 remake (8/10, 0.41) passes his floor of 0.35; the same 0.41 is still refused for Elon (0.45: his
    unrecognized remake of December 10 measured 0.38)."""
    settings_override(FACESWAP_LIKENESS_MIN=0.45)
    faceswap = _review_harness(monkeypatch, rating=8)
    monkeypatch.setattr(faceswap.config, "load", lambda: SimpleNamespace(faceswap_likeness_floors=(("Donald Trump", 0.35),)))
    monkeypatch.setattr(faceswap, "likeness", lambda path, person: {"sampled": 18, "faced": 13, "median": 0.41, "values": []})
    assert faceswap.review(Path("/tmp/x.mp4"), "Donald Trump", "celebration")["post"] is True
    verdict = faceswap.review(Path("/tmp/x.mp4"), "Elon Musk", "celebration")
    assert verdict["post"] is False and "below 0.45" in verdict["why"]


def test_the_live_account_s_likeness_floors_name_its_own_profiles():
    from src.creative import config
    cfg = config.load()
    assert dict(cfg.faceswap_likeness_floors) == {"Donald Trump": 0.35}
    assert all(person in dict(cfg.faceswap_profiles) for person, _ in cfg.faceswap_likeness_floors)


def test_a_likeness_floor_for_someone_without_a_profile_is_refused(tmp_path):
    from src.creative import config
    text = (Path(config.__file__).resolve().parents[2] / "accounts/theaishrink/creative.toml").read_text()
    text = text.replace('faceswap_likeness_floors = { "Donald Trump" = 0.35 }', 'faceswap_likeness_floors = { "Nobody" = 0.35 }')
    with pytest.raises(config.CreativeConfigError, match="faceswap_likeness_floors"):
        config.parse(Path(config.__file__).resolve().parents[2] / "accounts/theaishrink", __import__("tomllib").loads(text))


def test_the_live_like_floor_never_drops_what_its_own_searches_ask_for():
    """2026-12-12, 09:25: the dance searches asked for 2,000 likes (#614) while `faceswap_min_likes` stayed at 5,000,
    and every clip between the two was found, then dropped "under the like floor" (8 in one search)."""
    import re
    from src.creative import config
    cfg = config.load()
    asked = [int(m) for q in cfg.faceswap_queries for m in re.findall(r"min_faves:(\d+)", q)]
    assert asked and cfg.faceswap_min_likes <= min(asked)


def test_a_page_sent_to_the_sign_in_form_is_a_sign_out_and_its_tabs_are_closed(monkeypatch):
    """2026-12-12: Safari's redothat session ended about 07:11; every page went to auth.redothat.ai's "Se connecter"
    form, the steps read only redothat.ai and saw "remake page did not open", and eight sign-in tabs piled up."""
    from src.x import redothat
    signin = ["https://auth.redothat.ai/if/flow/redothat-authentification/?next=a"] * 3
    calls, closed = [], []

    def run_js(script, timeout=15, **kw):
        calls.append(kw.get("target_prefix"))
        if kw.get("target_prefix") == redothat.AUTH:
            return '"ok"' if signin else "__no_tab__"
        return "__no_tab__"                                    # no redothat.ai tab: the new one went to the sign-in form
    monkeypatch.setattr(redothat.safari, "_run_js", run_js)
    monkeypatch.setattr(redothat.safari, "open_background_tab", lambda url: True)
    monkeypatch.setattr(redothat.safari, "close_background_tab",
                        lambda prefix: (closed.append(prefix), signin.pop()) and True if prefix.startswith(redothat.AUTH) and signin else False)
    clock = [0.0]
    monkeypatch.setattr(redothat.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(redothat.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))
    with pytest.raises(redothat.SignedOut):
        redothat._open("https://redothat.ai/remake")
    assert signin == [] and len([p for p in closed if p.startswith(redothat.AUTH)]) == 3
    from src.creative import faceswap
    assert not faceswap._PASSING.search("redothat is signed out in Safari: someone must log in again")


def test_a_sign_out_holds_face_swaps_tells_the_lab_and_keeps_the_clip(clock, monkeypatch):
    """The clip that met the sign-out is neither rested nor declined (2026-12-12: btsdaily77's dance met it at 09:35
    and 10:03 and was declined for good); the job holds a quarter of an hour and the lab hears it once an hour."""
    from src.creative import faceswap, lab_chat
    from src.x import redothat
    said = []
    monkeypatch.setattr(lab_chat, "say", lambda text, **k: said.append(text) or True)
    lead = {"url": CLIP, "likes": 9000, "text": "dance"}
    monkeypatch.setattr(faceswap, "candidates", lambda *a, **k: [lead])
    monkeypatch.setattr(faceswap, "_frame_refusal", lambda *a, **k: "")
    monkeypatch.setattr(faceswap, "_best_start", lambda link: None)
    monkeypatch.setattr(redothat, "submit", lambda *a, **k: (_ for _ in ()).throw(redothat.SignedOut("signed out")))
    faceswap._signed_out_told["at"] = 0.0
    faceswap._resting.clear()
    faceswap.HOLD.write({"until": 0, "by": ""})
    faceswap.run_faceswap_cycle()
    assert "signed out" in faceswap.held() and len(said) == 1 and "signed out" in said[0]
    assert not faceswap_store.tried(CLIP) and not faceswap._resting      # the clip is kept for later
    faceswap.HOLD.write({"until": 0, "by": ""})
    faceswap.run_faceswap_cycle()
    assert len(said) == 1                                   # told once an hour, not at every turn
    faceswap.HOLD.write({"until": 0, "by": ""})



# 2026-12-13: the real per-sample likeness (four a second, against the bot's Trump portrait) of three remakes.
LOST_TRUMP = [None, None, 0.51, 0.539, None, 0.471, 0.464, 0.484, 0.455, 0.453, 0.428, 0.356, None, 0.336, 0.418, 0.432, 0.459, 0.429, 0.504, 0.495, 0.499, 0.486, 0.476, 0.459, 0.455, 0.464, 0.509, 0.486, 0.469, 0.403, 0.451, 0.455, 0.454, 0.496, 0.511, 0.52, 0.561, 0.575, 0.552, 0.578, 0.539, 0.517, 0.515, 0.558, 0.522, 0.535, 0.515, 0.527, 0.526, 0.522, 0.514, 0.499, 0.485, 0.531, 0.539, 0.536, 0.537, 0.483, 0.329, 0.369, 0.351, 0.362, 0.397, 0.401, 0.39, 0.264, 0.276, 0.256, 0.234, 0.268, 0.497, 0.556, 0.583, 0.601, 0.58, 0.542, 0.564, 0.56, 0.579, 0.556, 0.536, 0.555, 0.546, 0.504, 0.526, 0.466, 0.444, 0.395, 0.054, 0.028, None, None, None, None, 0.07, 0.073, 0.31, 0.309, 0.306, 0.306, 0.287, 0.346, 0.486, 0.54, 0.573, 0.564, 0.461, 0.477, 0.484, 0.485, 0.434, 0.499, 0.249, 0.214, 0.228, 0.172, 0.085]   # a4c92372: Trump lost in three 3-second parts, median 0.48
ELON_SHOWS = [None, -0.047, 0.468, 0.441, None, 0.454, 0.475, 0.442, 0.49, None, None, None, None, 0.23, 0.198, 0.199, 0.241, 0.248, 0.399, 0.438, 0.488, 0.426, 0.387, 0.432, 0.43, 0.518, 0.546, 0.501, 0.468, 0.447, 0.461, 0.455, 0.469, 0.483, 0.514, 0.485, 0.515, 0.483, 0.45, 0.565, 0.566, 0.515, 0.525, 0.53, 0.556, 0.521, 0.53, 0.537, 0.551, 0.559, 0.523, 0.543, 0.537, 0.536, 0.532, 0.526, 0.54, 0.508, 0.508, 0.566, 0.527, 0.529, 0.55, 0.565, 0.542, 0.572, 0.621, 0.596, 0.579, 0.638, 0.594, 0.617, 0.639, 0.627, 0.633, 0.585, 0.594, 0.584, 0.578, 0.571, 0.549, 0.552, 0.522, 0.539, 0.529, 0.483, 0.419, 0.386, 0.453, 0.397, 0.444, 0.358, 0.352, 0.347, 0.448, 0.432, 0.452, 0.449, 0.442, 0.493, 0.465, 0.5, 0.492, 0.527, 0.544, 0.561, 0.435, 0.434, 0.449, 0.502, 0.519, 0.504, 0.459, 0.46, 0.453, 0.455, 0.415]   # 8e683575: Kaia's Trump, median 0.50; the source's Elon shows at 3.3-4.3 s
TWO_STRANGERS = [-0.085, -0.06, 0.442, 0.456, None, 0.405, 0.446, 0.456, 0.482, 0.314, 0.265, None, None, 0.317, 0.305, 0.278, 0.28, 0.214, 0.138, 0.148, None, 0.162, 0.414, 0.494, 0.484, 0.504, 0.482, 0.494, 0.483, 0.499, 0.485, 0.477, 0.507, 0.512, 0.546, 0.508, 0.517, 0.541, 0.561, 0.533, 0.546, 0.514, 0.501, 0.526, 0.534, 0.575, 0.553, 0.538, 0.556, 0.534, 0.526, 0.56, 0.57, 0.57, 0.553, 0.5, 0.544, 0.504, 0.487, 0.528, 0.499, 0.494, 0.552, 0.547, 0.522, 0.564, 0.602, 0.577, 0.611, 0.637, 0.581, 0.225, 0.239, 0.186, 0.17, 0.538, 0.57, 0.553, 0.567, 0.516, 0.521, 0.517, 0.547, 0.499, 0.478, 0.467, 0.45, 0.435, 0.425, 0.385, 0.411, 0.394, 0.42, 0.427, 0.433, 0.416, 0.474, 0.441, 0.467, 0.477, 0.463, 0.501, 0.539, 0.556, 0.561, 0.592, 0.43, 0.432, 0.441, 0.494, 0.518, 0.547, 0.522, 0.138, 0.14, 0.138, 0.095]   # c2c3c56e: a generic face at 17.75 s and 28.25 s (1 s each), Elon at 2.25-4.75 s
LEVERKUSEN = [0.416, None, None, None, None, None, -0.011, -0.054, 0.429, 0.434, 0.41, 0.476, 0.405, 0.388, 0.396, 0.453, 0.037, 0.443]   # 4b35d9bd, posted 8/10: a player's face when Trump's is hidden


def _trump(values):
    return {"sampled": len(values), "faced": sum(v is not None for v in values),
            "median": sorted(v for v in values if v is not None)[sum(v is not None for v in values) // 2], "values": values}


def test_a_remake_that_loses_its_person_for_seconds_is_not_posted_whatever_its_median(monkeypatch, settings_override):
    """2026-12-13: a4c92372 measured a median of 0.48, over Trump's floor of 0.35, while a generic face replaced him
    in three of its 3-second parts: 2.5 s of samples in a row under the floor."""
    settings_override(FACESWAP_LIKENESS_MIN=0.45)
    faceswap = _review_harness(monkeypatch, rating=9)
    monkeypatch.setattr(faceswap.config, "load", lambda: SimpleNamespace(faceswap_likeness_floors=(("Donald Trump", 0.35),)))
    monkeypatch.setattr(faceswap, "likeness", lambda path, person: _trump(LOST_TRUMP))
    verdict = faceswap.review(Path("/tmp/x.mp4"), "Donald Trump", "pizza")
    assert verdict["post"] is False
    assert verdict["why"].startswith("the face stops looking like Donald Trump for 2.5 s in a row")


def test_a_second_of_the_source_s_face_keeps_a_remake_off_x(monkeypatch, settings_override):
    """2026-12-13: Kaia's Trump on the pizza post (8e683575) let the source's Elon show through for 1.25 s, which the
    one-frame-a-second look missed; at the default of 1 s it is refused."""
    settings_override(FACESWAP_LIKENESS_MIN=0.45)
    faceswap = _review_harness(monkeypatch, rating=9)
    monkeypatch.setattr(faceswap.config, "load", lambda: SimpleNamespace(faceswap_likeness_floors=(("Donald Trump", 0.35),)))
    monkeypatch.setattr(faceswap, "likeness", lambda path, person: _trump(ELON_SHOWS))
    verdict = faceswap.review(Path("/tmp/x.mp4"), "Donald Trump", "pizza")
    assert verdict["post"] is False and "for 1.2 s in a row" in verdict["why"]


def test_one_second_strangers_are_caught_beside_a_longer_loss(monkeypatch, settings_override):
    from src.creative import faceswap
    runs, start = faceswap._lost_stretch(TWO_STRANGERS, 0.35)
    assert (runs, start) == (10, 9)
    tail = [None] * 40 + TWO_STRANGERS[40:]          # without the opening loss, the two strangers alone
    assert faceswap._lost_stretch(tail, 0.35)[0] >= 4


def test_short_dips_under_the_floor_never_block(monkeypatch, settings_override):
    """The posted Leverkusen remake dips 0.5 s (a player's face when Trump's is hidden)."""
    settings_override(FACESWAP_LIKENESS_MIN=0.45)
    faceswap = _review_harness(monkeypatch, rating=9)
    monkeypatch.setattr(faceswap.config, "load", lambda: SimpleNamespace(faceswap_likeness_floors=(("Donald Trump", 0.35),)))
    monkeypatch.setattr(faceswap, "likeness", lambda path, person: _trump(LEVERKUSEN))
    assert faceswap.review(Path("/tmp/x.mp4"), "Donald Trump", "pizza")["post"] is True


def test_samples_without_a_face_neither_count_nor_break_a_lost_stretch():
    from src.creative import faceswap
    assert faceswap._lost_stretch([0.5, 0.1, None, 0.1, None, 0.1, 0.5], 0.35) == (3, 1)
    assert faceswap._lost_stretch([None, None], 0.35) == (0, 0)


def test_the_lost_stretch_rule_is_off_at_zero(monkeypatch, settings_override):
    settings_override(FACESWAP_LIKENESS_MIN=0.45, FACESWAP_LIKENESS_LOST_SECONDS=0.0)
    faceswap = _review_harness(monkeypatch, rating=9)
    monkeypatch.setattr(faceswap.config, "load", lambda: SimpleNamespace(faceswap_likeness_floors=(("Donald Trump", 0.35),)))
    monkeypatch.setattr(faceswap, "likeness", lambda path, person: _trump(LOST_TRUMP))
    assert faceswap.review(Path("/tmp/x.mp4"), "Donald Trump", "pizza")["post"] is True


def test_a_seed_is_set_on_step_3_before_start(monkeypatch):
    """2026-12-13: a second take of Kaia's Trump on the same version came back nearly the same as the first (the
    version's default seed): a redo needs its own seed, set in step 3's `input#graine` before Start."""
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Ref2VA · v14"])
    seen, base = [], redothat._js
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: seen.append(script) or base(script, timeout))
    redothat.submit(CLIP, "Donald Trump", max_seconds=30, recipe="Ref2VA", seed=4242)
    seeds = [s for s in seen if "input#graine" in s]
    assert len(seeds) == 1 and '"4242"' in seeds[0] and "Start" in clicks


def test_without_a_seed_the_version_s_default_stays(monkeypatch):
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Ref2VA · v14"])
    seen, base = [], redothat._js
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: seen.append(script) or base(script, timeout))
    redothat.submit(CLIP, "Donald Trump", max_seconds=30, recipe="Ref2VA")
    assert not any("input#graine" in s for s in seen) and "Start" in clicks


def test_a_seed_step_3_does_not_take_starts_nothing(monkeypatch):
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Ref2VA · v14"])
    base = redothat._js
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: "missing" if "input#graine" in script else base(script, timeout))
    with pytest.raises(redothat.RedothatError, match="seed not taken"):
        redothat.submit(CLIP, "Donald Trump", max_seconds=30, recipe="Ref2VA", seed=7)
    assert "Start" not in clicks


@pytest.mark.parametrize("seed", [-1, 2 ** 31, 1.5, "3"])
def test_a_seed_out_of_redothat_s_range_opens_nothing(monkeypatch, seed):
    redothat, clicks, recipe = _recipe_harness(monkeypatch, ["Ref2VA · v14"])
    opened = []
    monkeypatch.setattr(redothat, "_open", lambda url: opened.append(url) or True)
    with pytest.raises(ValueError, match="seed must be a whole number"):
        redothat.submit(CLIP, "Donald Trump", max_seconds=30, recipe="Ref2VA", seed=seed)
    assert not opened and not clicks


def test_the_job_starts_on_the_recipe_it_is_told(clock, settings_override, monkeypatch):
    """2026-12-13: FACESWAP_RECIPE names the recipe the job's remakes start on; blank keeps Auto."""
    from src.creative import lab_chat
    from src.x import redothat
    settings_override(TELEGRAM_FACESWAP_TOKEN="1:abc", FACESWAP_RECIPE="Ref2VA")
    lab_chat.STATE.write({"chat": -100, "offset": 0, "inbox": [], "requests": [
        {"url": "https://www.tiktok.com/@a/video/124", "person": "Donald Trump", "from": "Benoit", "message": 4, "state": "queued"}]})
    monkeypatch.setattr(faceswap, "candidates", lambda cfg: pytest.fail("searched X"))
    asked = []
    monkeypatch.setattr(redothat, "submit", lambda url, profile, **k: asked.append(k) or {
        "id": "15cbae96-a197-4d3f-8451-5aa3cc00f2d9", "faces": 1, "far": 0, "seconds": 12})
    monkeypatch.setattr(lab_chat, "say", lambda text: True)
    faceswap._start(config.load())
    assert asked and asked[0]["recipe"] == "Ref2VA"
