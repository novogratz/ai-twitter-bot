"""Operator, 2026-12-04: the studio's slots, ideas, the daily dance, coach ideas and watched responses."""
import json
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from src.creative import config, ideas, studio
from src.guards import creative_store as store

LEAD = {"url": "https://x.com/OpenAI/status/2128985771411673205", "text": "Introducing GPT-6.3 with instant tool use",
        "likes": 4200}
WATCHED = "https://x.com/elonmusk/status/2128822982592094000"


@pytest.fixture
def clock(settings_override, monkeypatch):
    settings_override(CREATIVE_ENABLED=True, CREATIVE_IMAGINE_PER_DAY=9, CREATIVE_NEWS_PER_DAY=4, CREATIVE_WATCH_PER_DAY=8,
                      CREATIVE_MAX_POSTS_PER_DAY=22, CREATIVE_MIN_GAP_MINUTES=40, CREATIVE_IMAGINE_SECONDS=15,
                      CREATIVE_WATCH_SECONDS=10, COACH_EXTRA_POSTS_PER_DAY=3)
    now = {"at": datetime.fromisoformat("2026-12-04T08:50:00-05:00")}
    monkeypatch.setattr(store.active_hours, "now_local", lambda: now["at"])
    monkeypatch.setattr(studio.active_hours, "now_local", lambda: now["at"])
    monkeypatch.setattr(studio.active_hours, "is_active", lambda: True)
    studio._attempts.clear(); studio._leads.clear(); studio._trends.clear(); ideas.clear()
    monkeypatch.setattr(studio, "_trends_at", 1e18)  # no live trend read
    return now


def test_the_live_account_has_nine_imagine_slots_a_daily_dance_and_four_news_takes():
    cfg = config.load()
    kinds = [slot.kind for slot in cfg.slots]
    assert kinds.count("imagine") == 9 and kinds.count("dance") == 1 and kinds.count("news") == 4
    assert "White House" in cfg.dance_brief and cfg.credit == "Made with @grok @imagine"
    assert "60 frames per second (60 fps, not 24 or 30)" in cfg.prompt


def test_unknown_or_malformed_config_stops(tmp_path):
    (tmp_path / "p.md").write_text("prompt")
    base = {"prompt_file": "p.md", "news_prompt_file": "p.md", "slot_grace_minutes": 60, "slot_jitter_minutes": 0,
            "news_min_likes": 1, "news_max_age_hours": 6}
    assert config.parse(tmp_path, {**base, "slots": [{"clock": "09:00", "kind": "dance"}]}).slots[0].minute == 540
    for bad in ({**base, "surprise": 1}, {**base, "slots": [{"clock": "25:00", "kind": "news"}]},
                {**base, "slots": [{"clock": "09:00", "kind": "repost"}]}):
        with pytest.raises(config.CreativeConfigError):
            config.parse(tmp_path, bad)


def test_due_slot_is_the_earliest_open_one_and_a_taken_slot_closes(clock):
    cfg = config.load()
    slot, key = studio.due_slot(clock["at"], cfg)
    assert key.startswith("2026-12-04/") and slot.minute <= 8 * 60 + 50
    store.claim("news" if slot.kind == "news" else "imagine", "", "A real caption here", "p", slot=key)
    following = studio.due_slot(clock["at"], cfg)
    assert following is None or following[1] != key


def _answer(monkeypatch, payload, viewer=None):
    asked = []
    def ask(prompt, label):
        if label == "STUDIO_VIEWER":
            return viewer if viewer is not None else {"clear": True, "score": 9, "why": "instantly funny"}
        asked.append((label, prompt))
        return payload
    monkeypatch.setattr(studio, "_ask", ask)
    return asked


def test_an_imagine_concept_always_asks_for_1080p_60fps_and_can_quote_a_lead(clock, monkeypatch):
    asked = _answer(monkeypatch, {"caption": "GPT-6.3 walked into the lab like this 😂", "prompt": "Sam Altman as a heist hero",
                                  "quote": True, "source": 1, "aspect": "9:16", "seconds": 10})
    idea = studio.concept("imagine", leads=[LEAD])
    assert idea["quote"] == LEAD["url"] and idea["aspect"] == "9:16" and idea["seconds"] == 10
    assert idea["prompt"].endswith("multiple camera angles and zooms.") and "60 frames per second" in idea["prompt"]
    assert asked[0][0] == "STUDIO_IMAGINE" and LEAD["text"] in asked[0][1]


def test_the_dance_is_a_15_second_widescreen_standalone_clip(clock, monkeypatch):
    asked = _answer(monkeypatch, {"caption": "HAPPY FRIDAY 🇺🇸🕺🔥", "prompt": "The SI team dances in the East Room, 1080p 60fps",
                                  "quote": True, "source": 1, "aspect": "1:1", "seconds": 6})
    idea = studio.concept("dance", leads=[LEAD])
    assert (idea["seconds"], idea["aspect"], idea["quote"]) == (15, "16:9", "")
    assert asked[0][0] == "STUDIO_DANCE" and "White House" in asked[0][1]


def test_excluded_topics_and_skips_give_no_idea(clock, monkeypatch):
    _answer(monkeypatch, {"caption": "Election night energy", "prompt": "a vote count"})
    assert studio.concept("imagine") == {}
    _answer(monkeypatch, {"skip": True})
    assert studio.concept("imagine") == {}


def test_the_coach_ideas_reach_the_concept_and_may_make_an_extra_post(clock, monkeypatch):
    ideas.offer("🎬 GTA 6 Jensen post (ready caption: 'GTA 6 just unlocked a new playable character')")
    asked = _answer(monkeypatch, {"caption": "GTA 6 just unlocked a new playable character", "prompt": "Jensen in GTA 6"})
    monkeypatch.setattr(studio, "due_slot", lambda now, cfg=None: None)
    monkeypatch.setattr(studio, "news_leads", lambda cfg=None, reads=1: [])
    monkeypatch.setattr(studio, "watch_sources", lambda cfg=None: [])
    posted = []
    monkeypatch.setattr(studio, "_post", lambda kind, idea, key="", credit="": posted.append((kind, idea, key, credit)) or True)
    assert studio.run_studio_cycle() == 1
    assert "COACH" in asked[0][1] and "GTA 6" in asked[0][1]
    kind, idea, key, credit = posted[0]
    assert kind == "imagine" and key == "coach/2026-12-04/1" and credit == "Made with @grok @imagine"
    assert not ideas.unused()                                        # one idea, one attempt


def test_a_new_watched_original_is_answered_first_with_a_quoting_clip(clock, monkeypatch):
    from src.core import watch_discovery
    monkeypatch.setattr(watch_discovery, "recent", lambda: [{"url": WATCHED, "text": "When they do this to me, I will make it highly entertaining 😂", "likes": 9000}])
    monkeypatch.setattr(studio.x_urls, "age", lambda url, *a: timedelta(minutes=3))
    _answer(monkeypatch, {"caption": "Like this? 🤣", "prompt": "Elon turns a hearing into a stand-up show", "seconds": 15})
    posted = []
    monkeypatch.setattr(studio, "_post", lambda kind, idea, key="", credit="": posted.append((kind, idea, key, credit)) or True)
    assert studio.run_studio_cycle() == 1
    kind, idea, key, credit = posted[0]
    assert kind == "watch" and idea["quote"] == WATCHED and idea["seconds"] == 10 and credit == ""


def test_a_news_slot_quotes_the_hottest_fresh_lead_with_a_take(clock, monkeypatch):
    monkeypatch.setattr(studio, "watch_sources", lambda cfg=None: [])
    clock["at"] = datetime.fromisoformat("2026-12-04T07:55:00-05:00")
    monkeypatch.setattr(studio, "news_leads", lambda cfg=None, reads=1: [LEAD])
    _answer(monkeypatch, {"take": "Instant tool use is the part builders will feel first."})
    posted = []
    monkeypatch.setattr(studio, "_post", lambda kind, idea, key="", credit="": posted.append((kind, idea, key)) or True)
    assert studio.run_studio_cycle() == 1
    assert posted[0][0] == "news" and posted[0][1]["quote"] == LEAD["url"] and posted[0][2].endswith("/07:40/news")


def test_news_leads_keep_fresh_popular_on_topic_posts_only(clock, monkeypatch):
    rows = [{**LEAD},
            {"url": "https://x.com/someone/status/2128985771411673206", "text": "AI model launch", "likes": 10},
            {"url": "https://x.com/bitcoin/status/2128985771411673207", "text": "Bitcoin AI trading bot launch", "likes": 9000},
            {"url": "https://x.com/news/status/2128985771411673208", "text": "AI news on the war front", "likes": 9000}]
    monkeypatch.setattr(studio, "_search", lambda query, max_tweets=20: rows)
    monkeypatch.setattr(studio.x_urls, "age", lambda url, *a: timedelta(hours=2))
    leads = studio.news_leads(reads=1)
    assert [lead["url"] for lead in leads] == [LEAD["url"].lower()]


def test_the_studio_does_nothing_when_disabled(settings_override):
    settings_override(CREATIVE_ENABLED=False)
    assert studio.run_studio_cycle() == 0


def test_a_standalone_caption_that_leans_on_unseen_news_is_refused(clock, monkeypatch):
    """First live day: "The Dec 10 waitlist just got a lot longer 🚀" with nothing quoted was "missing context"."""
    _answer(monkeypatch, {"caption": "The Dec 10 waitlist just got a lot longer 🚀", "prompt": "Elon in a robotaxi on Mars"})
    assert studio.concept("imagine") == {}
    _answer(monkeypatch, {"caption": "This launch changes everything", "prompt": "Elon in a robotaxi on Mars"})
    assert studio.concept("imagine") == {}


def test_the_viewer_check_must_find_it_clear_and_worth_sharing(clock, monkeypatch):
    payload = {"caption": "Elon took the scenic route 😂", "prompt": "Elon drives a rover across Mars"}
    _answer(monkeypatch, payload, viewer={"clear": False, "score": 8, "why": "inside joke"})
    assert studio.concept("imagine") == {}
    _answer(monkeypatch, payload, viewer={"clear": True, "score": 5, "why": "bland"})
    assert studio.concept("imagine") == {}
    _answer(monkeypatch, payload, viewer={})
    assert studio.concept("imagine") == {}
    _answer(monkeypatch, payload)
    assert studio.concept("imagine")["caption"] == payload["caption"]


def test_faces_grok_imagine_cannot_render_are_never_prompted(clock, monkeypatch):
    """2026-12-04: "satyella doesnt look like this"."""
    _answer(monkeypatch, {"caption": "The arena was not ready", "prompt": "Satya Nadella strides into a neon coliseum"})
    assert studio.concept("imagine") == {}
    assert "Satya" not in config.load().dance_brief and "Elon Musk" in config.load().dance_brief


def test_a_full_storyboard_reaches_grok_imagine_and_the_viewer_judges_it(clock, monkeypatch):
    """2026-12-05: "i never understand anything ... we can do up to 4000 characters for the prompt"."""
    beat = "0-2 s: Jensen Huang in his black leather jacket holds up a GPU to a cheering studio audience. "
    storyboard = "PREMISE: Jensen runs a late-night infomercial. " + beat * 35
    assert 3000 < len(storyboard) < 3800
    seen = {}
    def ask(prompt, label):
        if label == "STUDIO_VIEWER":
            seen["viewer"] = prompt
            return {"clear": True, "score": 9, "why": "instantly funny"}
        return {"idea": "Jensen runs a late-night infomercial selling GPUs", "caption": "Operators are standing by 😂",
                "prompt": storyboard}
    monkeypatch.setattr(studio, "_ask", ask)
    idea = studio.concept("imagine")
    assert idea["prompt"].startswith(storyboard.strip()) and idea["prompt"].endswith("multiple camera angles and zooms.")
    assert len(idea["prompt"]) <= 4000
    assert "Jensen runs a late-night infomercial selling GPUs" in seen["viewer"]
    assert beat.strip()[:60] in seen["viewer"] and "metaphor" in seen["viewer"]


def test_the_creative_brief_asks_for_a_plain_premise_and_a_storyboard():
    prompt = config.load().prompt
    assert "PREMISE" in prompt and "BEATS WITH TIMECODES" in prompt and "4,000 characters" in prompt
    assert "No metaphors" in prompt and "60 to 140 words" not in prompt


def test_film_words_in_the_storyboard_never_refuse_an_idea_and_a_long_one_is_cut(monkeypatch):
    """2026-12-05: "lands dead-center" in a storyboard refused every idea of the morning."""
    from src.creative import studio
    board = ("PREMISE: Elon Musk flips a giant pancake on a TV cooking show. BEATS: 0-3 s the pancake "
             "flies; 3-6 s it lands dead-center on the plate, low shooting angle. ") * 40
    monkeypatch.setattr(studio, "_ask", lambda prompt, label: {
        "idea": "On a TV cooking show Elon Musk flips a giant pancake and it lands perfectly.",
        "caption": "Pancake diplomacy 🥞", "prompt": board, "quote": False})
    monkeypatch.setattr(studio, "trends", lambda cfg=None: [])
    monkeypatch.setattr(studio.coach_ideas, "latest", lambda: "")
    monkeypatch.setattr(studio, "viewer_refusal", lambda *a, **k: "")
    idea = studio.concept("imagine")
    assert idea and len(idea["prompt"]) <= 4000 and "60 frames per second" in idea["prompt"]


def test_the_framerate_line_is_added_even_when_the_model_wrote_the_old_one():
    """Operator, 2026-12-05: "I want the highest framerate possible minimum 60 fps"."""
    from src.creative import studio
    out = studio._finish_prompt("Elon on a dogsled. 1080p, 60fps, super smooth framerate.")
    assert "60 frames per second (60 fps, not 24 or 30)" in out


def test_a_start_makes_one_grok_imagine_post_outside_the_slots(clock, settings_override, monkeypatch):
    """The Operator, 2026-12-05: "make sure we do 1 grok imagine ... directly when we start"."""
    settings_override(CREATIVE_ENABLED=True, CREATIVE_STARTUP_IMAGINE=True)
    monkeypatch.setattr(studio, "_startup", {"key": ""})
    monkeypatch.setattr(studio, "_attempts", {})
    monkeypatch.setattr(studio, "watch_sources", lambda cfg: [])
    monkeypatch.setattr(studio, "due_slot", lambda now, cfg=None: None)
    monkeypatch.setattr(studio, "news_leads", lambda cfg, reads=1: [])
    posted = []
    monkeypatch.setattr(studio, "concept", lambda kind, **k: {"caption": "x", "prompt": "p", "seconds": 10, "aspect": "9:16"})
    monkeypatch.setattr(studio, "_post", lambda kind, idea, key="", credit="": posted.append(key) or True)
    assert studio.run_studio_cycle() == 1
    assert posted and posted[0].startswith("startup/")
    settings_override(CREATIVE_STARTUP_IMAGINE=False)
    monkeypatch.setattr(studio, "_coach_extra", lambda now, cfg: 0)
    assert studio.run_studio_cycle() == 0 and len(posted) == 1


def test_three_everyday_story_slots_fill_gaps_between_studio_posts():
    """Operator, 2026-12-05: "Bring posts funny like 'Bought gta6 for my sons today ...'"."""
    cfg = config.load()
    life = [slot for slot in cfg.slots if slot.kind == "life"]
    assert [slot.clock for slot in life] == ["06:50", "13:45", "19:30"]
    assert "Bought gta6 for my sons" in cfg.life_prompt
    for slot in life:
        others = [s.minute for s in cfg.slots if s.kind != "life"]
        assert min(abs(slot.minute - m) for m in others) >= 40


def test_a_life_slot_needs_its_prompt_file(tmp_path):
    for name in ("p.md", "n.md"):
        (tmp_path / name).write_text("text")
    raw = {"prompt_file": "p.md", "news_prompt_file": "n.md", "slots": [{"clock": "13:45", "kind": "life"}],
           "slot_grace_minutes": 60, "slot_jitter_minutes": 0, "news_min_likes": 0, "news_max_age_hours": 12}
    with pytest.raises(config.CreativeConfigError, match="life_prompt_file"):
        config.parse(tmp_path, raw)


@pytest.mark.parametrize("answer,ok", [
    ({"post": "promised one more render for the fifth time tonight, the coffee is cold again lol"}, True),
    ({"post": "new clip out https://x.com/a/status/1"}, False),
    ({"post": "render night #ai"}, False),
    ({"post": "", "skip": True}, False)])
def test_a_life_post_is_short_plain_and_unlinked(clock, monkeypatch, answer, ok):
    monkeypatch.setattr(studio, "_ask", lambda prompt, label: answer)
    assert bool(studio.life_post()) is ok


def test_a_life_slot_posts_an_everyday_story(clock, settings_override, monkeypatch):
    settings_override(CREATIVE_LIFE_PER_DAY=3)
    clock["at"] = datetime.fromisoformat("2026-12-04T13:50:00-05:00")
    monkeypatch.setattr(studio, "due_slot", lambda now, cfg: (config.Slot("13:45", "life"), "2026-12-04/13:45/life"))
    monkeypatch.setattr(studio, "life_post", lambda cfg=None: "the dog walked across the keyboard mid-prompt and honestly the clip got better")
    posted = []
    monkeypatch.setattr(studio, "_post", lambda kind, idea, key="", credit="": posted.append((kind, idea["caption"], key)) or True)
    assert studio.run_studio_cycle() == 1
    assert posted and posted[0][0] == "life" and posted[0][2].endswith("/life")
