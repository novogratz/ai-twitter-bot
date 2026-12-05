"""Operator, 2026-12-05: viral clips remade on redothat.ai with Elon, Trump, Jensen or Dario,
reviewed, captioned like the original plus the name, 5 to 10 a day, each source once for ever."""
from datetime import datetime, timedelta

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
    cfg = config.load()
    assert faceswap._next_person(cfg)[0] == "Elon Musk"
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "")
    assert faceswap._next_person(cfg) == ("Donald Trump", "Trump")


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
    monkeypatch.setattr(studio, "_ask", lambda prompt, label: {"caption": "This scene is iconic 🎬 (Elon version)"})
    assert faceswap.write_caption("Elon Musk", "This Scene is iconic Till next 200 Years 🎬")


def test_a_done_remake_is_dropped_when_the_review_refuses(clock, monkeypatch, tmp_path):
    from src.x import redothat
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "iconic")
    clip = tmp_path / "x.mp4"
    clip.write_bytes(b"0")
    monkeypatch.setattr(redothat, "download", lambda ident, folder: clip)
    monkeypatch.setattr(faceswap, "review", lambda path, person, text: "face melts at 4 s")
    faceswap._finish(faceswap_store.jobs()[0])
    row = faceswap_store.jobs()[0]
    assert row["state"] == "rejected" and "melts" in row["reason"]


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


def test_a_failed_render_is_replaced_by_a_new_clip_never_redone(clock, monkeypatch):
    """Operator, 2026-12-05: "dont redo it but find new one", "we need to have redothat.ai always
    doing something"."""
    from src.x import redothat
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "iconic")
    clock["t"] += timedelta(minutes=5)
    monkeypatch.setattr(redothat, "status", lambda ident: "failed")
    started = []
    monkeypatch.setattr(faceswap, "_start", started.append)
    faceswap.run_faceswap_cycle()                     # reads the failure
    assert faceswap_store.jobs()[0]["state"] == "failed" and not started
    faceswap.run_faceswap_cycle()                     # nothing rendering: a new clip starts
    assert started


def test_renders_keep_running_until_the_daily_start_ceiling(clock, settings_override, monkeypatch):
    settings_override(FACESWAP_IN_FLIGHT=2, FACESWAP_STARTS_PER_DAY=2)
    started = []
    monkeypatch.setattr(faceswap, "_start", started.append)
    faceswap_store.add("014e5e78-18b8-4454-9655-9857740b1ff3", CLIP, "Elon Musk", "Elon true", "")
    faceswap_store.update("014e5e78-18b8-4454-9655-9857740b1ff3", checked=clock["t"].isoformat())
    faceswap.run_faceswap_cycle()
    assert len(started) == 1                          # one rendering, room for a second
    faceswap_store.add("15cbae96-a197-4d3f-8451-5aa3cc00f2d9", OTHER, "Donald Trump", "Trump", "")
    faceswap_store.update("014e5e78-18b8-4454-9655-9857740b1ff3", state="failed")
    faceswap_store.update("15cbae96-a197-4d3f-8451-5aa3cc00f2d9", state="failed")
    faceswap.run_faceswap_cycle()
    assert len(started) == 1                          # two started today: the ceiling holds


def test_the_profile_is_picked_by_its_label_line_and_a_miss_is_logged(monkeypatch):
    """First live run, 2026-12-05: an exact label match never found "Elon true" on step 2."""
    from src.x import redothat
    sent = []
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: sent.append(script) or "ok")
    assert redothat._pick_profile("Elon true")
    assert 'name=\\"fiche\\"' not in sent[0] and 'name="fiche"' in sent[0] and '"Elon true"' in sent[0]
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: ["Trump", "Dario"])
    assert not redothat._pick_profile("Elon true")


def test_two_faces_turn_off_face_finding_before_the_profile(monkeypatch):
    """Live, 2026-12-05: with two people found, Continue stays disabled until face finding is off."""
    from src.x import redothat
    clicks, steps = [], iter(["1", "1", "2", "2", "3", "3", "3", "3"])
    monkeypatch.setattr(redothat.safari, "open_url", lambda url: True)
    monkeypatch.setattr(redothat, "require_active", lambda: None)
    monkeypatch.setattr(redothat.time, "sleep", lambda s: None)
    monkeypatch.setattr(redothat, "_click", lambda label, tags="button": clicks.append(label) or True)
    monkeypatch.setattr(redothat, "_pick_profile", lambda p: clicks.append("pick " + p) or True)

    def step():
        s = next(steps, "3")
        return {"step": s, "faces": 2 if s == "1" else None, "start": s == "3", "checking": False,
                "far": 0, "seconds": 28.3, "path": "/generation?id=15cbae96-a197-4d3f-8451-5aa3cc00f2d9"
                if clicks and clicks[-1] == "Start" else "/remake"}
    monkeypatch.setattr(redothat, "_step", step)
    monkeypatch.setattr(redothat, "_js", lambda script, timeout=12: "ok")
    started = redothat.submit(CLIP, "Trump")
    assert started["id"] == "15cbae96-a197-4d3f-8451-5aa3cc00f2d9"
    assert clicks.index("Turn off face finding") < clicks.index("pick Trump") < clicks.index("Start")
