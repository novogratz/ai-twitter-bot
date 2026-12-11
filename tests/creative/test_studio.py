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
    settings_override(CREATIVE_ENABLED=True, CREATIVE_IMAGINE_PER_DAY=26, CREATIVE_NEWS_PER_DAY=4, CREATIVE_WATCH_PER_DAY=8,
                      CREATIVE_MAX_POSTS_PER_DAY=22, CREATIVE_MIN_GAP_MINUTES=40, CREATIVE_IMAGINE_SECONDS=15,
                      CREATIVE_WATCH_SECONDS=10, COACH_EXTRA_POSTS_PER_DAY=3)
    now = {"at": datetime.fromisoformat("2026-12-04T08:50:00-05:00")}
    monkeypatch.setattr(store.active_hours, "now_local", lambda: now["at"])
    monkeypatch.setattr(studio.active_hours, "now_local", lambda: now["at"])
    monkeypatch.setattr(studio.active_hours, "is_active", lambda: True)
    studio._attempts.clear(); studio._leads.clear(); studio._trends.clear(); ideas.clear()
    monkeypatch.setattr(studio, "_trends_at", 1e18)  # no live trend read
    return now


def test_the_live_account_has_its_daily_series_dances_episodes_gags_and_news_takes():
    """2026-12-05: "do at least 2 video dance a day", "revive optimus and elon in wow world"; 2026-12-06: "more
    dances videos like we discussed breakdances and more fantasy world of warcraft stuff"; 2026-12-07: "I want every
    day series on grok imagine minimum 1 shivon and Elon, 1 Optimus and Elon in wow forever, 1 in GTA6 ..., one funny
    clip, one dance at the SI White House etc + a cinematic one"."""
    cfg = config.load()
    kinds = [slot.kind for slot in cfg.slots]
    # 2026-12-10, 09:00: "2 grok imagine per day with Elon or Trump ... Trump do a big basketball smash dunk", then
    # "majestuous scenes like [October 6] ... where people go on their knees and praise him": a sports highlight at
    # 12:45 and the Elon & Optimus fantasy episode at 20:15; the other series off, their briefs kept. 22:26: "let's do
    # more grok imagine post ... ideally a dance with the si team": two SI-team dances, 10:15 and 17:15.
    assert (kinds.count("imagine"), kinds.count("dance"), kinds.count("saga"), kinds.count("news")) == (0, 2, 1, 8)
    assert [(slot.clock, slot.kind) for slot in cfg.slots if slot.kind in ("sport", "saga")] == [
        ("12:45", "sport"), ("20:15", "saga")]
    assert {name: kinds.count(name) for name in ("couple", "gta", "cinematic", "remake")} == {
        "couple": 0, "gta": 0, "cinematic": 0, "remake": 0}
    assert "slam dunk" in cfg.series_of("sport").brief and "own real voice" in cfg.series_of("sport").brief
    assert "drop to one knee" in cfg.saga_brief
    assert "Shivon Zilis" in cfg.series_of("couple").brief and "GTA 6" in cfg.series_of("gta").brief
    assert cfg.series_of("remake").quote and cfg.series_of("remake").queries
    assert "BREAKDANCE BATTLE" in cfg.dance_brief
    assert "White House" in cfg.dance_brief and cfg.credit == "Made with @grok @imagine"
    assert "60 frames per second (60 fps, not 24 or 30)" in cfg.prompt
    assert "Optimus" in cfg.saga_brief and "WoW" in cfg.saga_brief
    assert {track[1] for track in cfg.dance_tracks} >= {"SI Tektonik", "Mayahi (Dragostea Din Tei)", "YMCA"}


def test_elon_trump_or_jensen_star_in_their_real_voices_without_a_narrator():
    """Operator, 2026-12-05: "always put donald trump and elon musk in middle of videos in future"; 2026-12-07: "why
    do we hear two voices a narrator and the Elon voice… come on remove the narrator voice"; 2026-12-08: "at least
    Elon or Jensen or Trump in it", "make sure we have Elon Trump or Jensen with their real voices"."""
    cfg = config.load()
    prompt = " ".join(cfg.prompt.split())
    assert "THE STARS" in prompt and "middle" in prompt
    # 2026-12-10: "with Elon or Trump", "you are an Elon fan that loves him lets make him look great".
    assert "Elon Musk, CEO of Tesla and SpaceX, is the star of almost every clip" in prompt
    assert "Donald Trump may star beside him or alone" in prompt and "Jensen Huang's voice" not in prompt
    assert "own real, recognizable voices" in prompt and "speak in their own real voices" in prompt
    assert "is NOT in our clips" not in prompt
    assert "ALWAYS in the middle" in cfg.dance_brief and "middle of the shot" in cfg.saga_brief
    assert "don't bring Trump" in cfg.dance_brief and "don't bring Trump" in cfg.saga_brief
    assert "Trump" in cfg.series_of("gta").brief                    # the one series he asked to bring him into
    for text in (cfg.prompt, cfg.dance_brief, cfg.saga_brief, *(series.brief for series in cfg.series)):
        assert "narrator" in text.lower()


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
    # The 07:15 dance (2026-12-06) is already rendering, so the 07:40 news slot is the earliest open one.
    monkeypatch.setattr(studio.render_store, "slots_taken", lambda now=None: {"2026-12-04/07:15/dance"})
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
    """Operator, 2026-12-05: "Bring posts funny like 'Bought gta6 for my sons today ...'". Six slots for four hours
    on December 7: six of the seven stories checked since December 5 were deleted under the view rules (15 to 604
    views), so three remain."""
    cfg = config.load()
    life = [slot for slot in cfg.slots if slot.kind == "life"]
    assert [slot.clock for slot in life] == ["06:50", "13:45", "19:30"]
    assert "Bought gta6 for my sons" in cfg.life_prompt
    for slot in life:
        others = [s.minute for s in cfg.slots if s.kind != "life"]
        assert min(abs(slot.minute - m) for m in others) >= 25    # the gap, 25 minutes from 2026-12-06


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


TOLD = ["the dog sat on the keyboard mid prompt and somehow that was the best take all day haha",
        "my mom asked what i actually do all day. i said i talk to my laptop until it makes a movie lol",
        "my laptop fan just joined the group chat. apparently one more render was a lie lol",
        "family group chat just saw the new clip. three hearts and my aunt asking if that was really me lol",
        "son put his headphones on and the whole house went quiet. finally rendering in peace haha"]


def test_a_retold_everyday_story_is_caught_and_a_new_one_is_not():
    """2026-12-10: "dog stepped on the keyboard mid prompt" was the dog story's third telling (December 5, 7, 10), and
    "my mom watched an SI clip i made and asked who the actor was" retold December 7's, in new words each time."""
    assert studio._retold("dog stepped on the keyboard mid prompt. the video came out weirder and somehow funnier lol",
                          TOLD) == TOLD[0]
    assert studio._retold("my mom watched an SI clip i made and asked who the actor was. i just said the computer lol",
                          TOLD) == TOLD[1]
    for fresh in ("the self checkout asked if i needed help and i almost typed a prompt into it lol",
                  "my laptop fan sounds like a jet again, the neighbours probably think i'm launching something haha",
                  "my son asked me to make his gym bro look like a superhero. now the whole team wants one lol"):
        assert studio._retold(fresh, TOLD) == "", fresh


def test_an_everyday_story_sees_every_past_story_and_a_retold_one_is_written_again(clock, monkeypatch):
    from src.guards import creative_store
    rows = [{"id": f"id{n}", "kind": "life", "source": "", "caption": TOLD[0] if n == 0 else f"story number {n} at the beach lol",
             "prompt": "", "slot": "", "status": "confirmed", "at": f"2026-12-0{1 + n % 3}T0{n % 10}:00:00-05:00",
             "url": f"https://x.com/thesimaximalist/status/{n + 1}", "grok": ""}
            for n in range(20)]                           # more than the 14 recent posts of the general block
    creative_store.STATE.write({"posts": rows})
    prompts = []
    answers = iter([{"post": "dog stepped on the keyboard mid prompt. the video came out weirder lol"},
                    {"post": "the self checkout asked if i needed help and i almost typed a prompt into it lol"}])
    monkeypatch.setattr(studio, "_ask", lambda prompt, label: prompts.append(prompt) or next(answers))
    assert studio.life_post() == "the self checkout asked if i needed help and i almost typed a prompt into it lol"
    assert "Stories already told" in prompts[0] and TOLD[0] in prompts[0] and "story number 19" in prompts[0]
    assert "retells a story already told" in prompts[1]


def test_the_everyday_story_prompt_gives_no_story_to_copy():
    cfg = config.load()
    for parroted in ("dog walking across the keyboard", "explaining what she does to her own", "promising \"one more"):
        assert parroted not in cfg.life_prompt
    assert "NEVER RETELL" in cfg.life_prompt


def test_a_life_slot_posts_an_everyday_story(clock, settings_override, monkeypatch):
    settings_override(CREATIVE_LIFE_PER_DAY=3)
    clock["at"] = datetime.fromisoformat("2026-12-04T13:50:00-05:00")
    monkeypatch.setattr(studio, "due_slot", lambda now, cfg: (config.Slot("13:45", "life"), "2026-12-04/13:45/life"))
    monkeypatch.setattr(studio, "life_post", lambda cfg=None: "the dog walked across the keyboard mid-prompt and honestly the clip got better")
    posted = []
    monkeypatch.setattr(studio, "_post", lambda kind, idea, key="", credit="": posted.append((kind, idea["caption"], key)) or True)
    assert studio.run_studio_cycle() == 1
    assert posted and posted[0][0] == "life" and posted[0][2].endswith("/life")


# --- Agent clips at 60 fps (Operator, 2026-12-05: "do at least 2 video dance a day with grok imagine - make
# sure its extremely smooth high 60 frames per second use the agent mode", "fully 60 fps").

P1, P2 = "2cbdaa15-7d72-47a3-9b23-65a630f12bd8", "3975a289-ab64-4238-b7cb-7bfecb480121"
V1, V2 = "1a06087b-7a41-497e-8deb-6601bdc03bcf", "9f1c2d3e-0000-4000-8000-000000000001"


@pytest.fixture
def agent(clock, settings_override, monkeypatch, tmp_path):
    """A studio with one dance slot at 08:45, two songs on disk, and Grok's side faked."""
    from contextlib import nullcontext
    from src.guards import render_store
    settings_override(CREATIVE_60FPS=True, CREATIVE_RENDERS_IN_FLIGHT=1, CREATIVE_RENDER_CHECK_SECONDS=60,
                      CREATIVE_RENDER_TIMEOUT_MINUTES=50)
    (tmp_path / "p.md").write_text("prompt")
    (tmp_path / "music").mkdir()
    (tmp_path / "music" / "si_tektonik.mp3").write_bytes(b"ID3")
    (tmp_path / "music" / "mayahi.mp3").write_bytes(b"ID3")
    cfg = config.parse(tmp_path, {
        "prompt_file": "p.md", "news_prompt_file": "p.md", "slot_grace_minutes": 100, "slot_jitter_minutes": 0,
        "news_min_likes": 1, "news_max_age_hours": 6, "slots": [{"clock": "08:45", "kind": "dance"}],
        "dance_brief": "THE DANCE at the White House", "credit": "Made with @grok @imagine", "music_folder": "music",
        "dance_tracks": [{"file": "si_tektonik.mp3", "title": "SI Tektonik", "moves": "tecktonik arms"},
                         {"file": "mayahi.mp3", "title": "Mayahi", "moves": "numa numa"},
                         {"file": "gone.mp3", "title": "Gone", "moves": "missing file"}]})
    monkeypatch.setattr(studio.config, "load", lambda: cfg)
    monkeypatch.setattr(studio, "_FIRST_LOOK_MINUTES", 0)
    monkeypatch.setattr(studio, "news_leads", lambda cfg=None, reads=1: [])
    monkeypatch.setattr(studio, "watch_sources", lambda cfg=None: [])
    monkeypatch.setattr(studio.safari, "_safari_lock", nullcontext())
    monkeypatch.setattr(studio.grok_imagine, "close_tab_on", lambda *hosts: True)
    monkeypatch.setattr(studio.active_hours, "require_active", lambda: None)
    fake = {"submitted": [], "asked": [], "pages": {}, "facts": {}, "posted": []}
    monkeypatch.setattr(studio.grok_imagine, "agent_submit",
                        lambda prompt, audio=None, image=None: fake["submitted"].append((prompt, audio))
                        or {"post_id": P1, "url": "u/" + P1, "before": [T0, T1]})
    monkeypatch.setattr(studio.grok_imagine, "open_post", lambda post: dict(fake["pages"][post], post=post))
    monkeypatch.setattr(studio.grok_imagine, "clip_facts", lambda video: fake["facts"].get(video, {}))
    monkeypatch.setattr(studio.twitter_client, "post_creative",
                        lambda kind, caption, **k: fake["posted"].append((kind, caption, k)) or studio.WriteOutcome.SHIPPED)
    _answer(monkeypatch, {"caption": "TECKTONIK AT THE WHITE HOUSE 🇺🇸🕺🔥", "prompt": "The SI team dances, Trump and Elon in the middle"})
    return fake, render_store, cfg


def _later(clock, minutes):
    clock["at"] = clock["at"] + timedelta(minutes=minutes)


T0, T1 = "0000aaaa-0000-4000-8000-000000000000", "0000aaaa-0000-4000-8000-000000000001"


def _video(ident, width, height, seconds, area=200000):
    return {"id": ident, "ready": 4, "width": width, "height": height, "duration": seconds, "area": area}


def _page(*videos, strip=(), busy=False):
    """A clip page as grok_imagine.open_post reads it: the clip large, the latest generations tiny beside it
    (two older ones, T0 and T1, already listed when the clip started)."""
    side = [dict(_video(i, w, h, s, area=1116), ready=1) for i, w, h, s in strip]   # metadata only, as live
    old = [dict(_video(T0, 1920, 1080, 30.0, area=1116), ready=1), dict(_video(T1, 1920, 1080, 10.0, area=1116), ready=1)]
    return {"busy": busy, "videos": [*videos, *side, *old], "main": max(videos, key=lambda v: v["area"], default={})}


def test_a_dance_starts_in_agent_mode_with_its_song_and_posts_only_its_60fps_version(clock, agent):
    fake, renders, cfg = agent
    fake["facts"][T0] = fake["facts"][T1] = {"fps": 60.0, "width": 1920, "height": 1080, "duration": 30.0}
    assert [t[1] for t in cfg.tracks()] == ["SI Tektonik", "Mayahi"]          # a missing song file is skipped
    assert studio.run_studio_cycle() == 1
    prompt, audio = fake["submitted"][0]
    assert audio.name == "si_tektonik.mp3" and "attached song" in prompt and "one 30 second" in prompt
    assert "Then use ffmpeg to convert the final video to 1920x1080 at a true 60 frames per second" in prompt
    assert prompt.index("ffmpeg") < prompt.index("Storyboard:")              # a long storyboard never cuts it off
    row = renders.open_renders()[0]
    assert (row["state"], row["track"], row["seconds"], row["slot"], row["seen"]) == (
        "rendering", "SI Tektonik", 30, "2026-12-04/08:45/dance", [T0, T1])
    assert not fake["posted"] and studio.due_slot(clock["at"]) is None         # the slot is held while it renders

    _later(clock, 3)                                                           # still preparing
    fake["pages"][P1] = _page(busy=True)
    assert studio.run_studio_cycle() == 1 and renders.open_renders()[0]["state"] == "rendering"

    _later(clock, 3)                                                           # the 24 fps cut only
    fake["pages"][P1] = _page(_video(V1, 1280, 720, 30.0), strip=[(V1, 1280, 720, 30.0)])
    fake["facts"][V1] = {"fps": 24.0, "width": 1280, "height": 720, "duration": 30.0, "audio": True}
    assert studio.run_studio_cycle() == 1
    row = renders.open_renders()[0]
    assert row["state"] == "rendering" and row["seen"] == [T0, T1, V1]       # older 60 fps files are never its own

    _later(clock, 3)                                                           # its ffmpeg version joins the list
    fake["pages"][P1] = _page(_video(V1, 1280, 720, 30.0), strip=[(V2, 1920, 1080, 29.5), (V1, 1280, 720, 30.0)])
    fake["facts"][V2] = {"fps": 60.0, "width": 1920, "height": 1080, "duration": 29.5, "audio": True}
    assert studio.run_studio_cycle() == 1
    row = renders.open_renders()[0]
    assert (row["state"], row["video"], row["upscale_post"], row["fps"]) == ("ready", V2, V2, 60.0) and not fake["posted"]

    assert studio.run_studio_cycle() == 1                                      # posted from that video's own page
    kind, caption, k = fake["posted"][0]
    assert (kind, k["grok_post"], k["grok_files"], k["slot"], k["credit"]) == (
        "imagine", V2, (V2,), "2026-12-04/08:45/dance", "Made with @grok @imagine")
    assert not renders.open_renders() and renders.renders()[-1]["state"] == "posted"


def test_a_60fps_file_of_another_length_is_not_the_clips_own(clock, agent):
    fake, renders, _ = agent
    assert studio.run_studio_cycle() == 1
    _later(clock, 3)
    fake["pages"][P1] = _page(_video(V1, 1280, 720, 10.0), strip=[(V2, 1920, 1080, 29.5)])
    fake["facts"][V1] = {"fps": 24.0, "width": 1280, "height": 720, "duration": 10.0}
    fake["facts"][V2] = {"fps": 60.0, "width": 1920, "height": 1080, "duration": 29.5}
    assert studio.run_studio_cycle() == 1
    row = renders.open_renders()[0]
    assert row["state"] == "rendering" and V2 not in row["seen"] and not fake["posted"]


def test_another_renders_60fps_clip_on_the_page_is_never_taken(clock, agent):
    fake, renders, _ = agent
    renders.add(kind="imagine", slot="2026-12-04/06:00/imagine", caption="c", prompt="p", seconds=30, aspect="16:9",
                post="11111111-0000-4000-8000-000000000000", url="u", video=V2, state="posted")
    assert studio.run_studio_cycle() == 1
    _later(clock, 3)
    fake["pages"][P1] = _page(_video(V2, 1920, 1080, 30.0))
    fake["facts"][V2] = {"fps": 60.0, "width": 1920, "height": 1080, "duration": 30.0}
    assert studio.run_studio_cycle() == 1
    assert renders.open_renders()[0]["state"] == "rendering" and not fake["posted"]


def test_a_clip_that_never_reaches_60fps_is_never_posted(clock, agent):
    fake, renders, _ = agent
    assert studio.run_studio_cycle() == 1
    fake["pages"][P1] = _page(_video(V1, 1280, 720, 30.0), strip=[(V1, 1280, 720, 30.0)])
    fake["facts"][V1] = {"fps": 24.0, "width": 1280, "height": 720, "duration": 30.0}
    for _ in range(20):                                                        # an hour of looks, past the deadline
        _later(clock, 3)
        studio.run_studio_cycle()
    assert renders.renders()[0]["state"] == "failed" and not fake["posted"]


def test_a_render_past_its_deadline_is_given_up_and_frees_the_slot(clock, agent):
    fake, renders, _ = agent
    assert studio.run_studio_cycle() == 1
    _later(clock, 51)
    fake["pages"][P1] = _page(busy=True)
    studio.run_studio_cycle()
    assert renders.renders()[0]["state"] == "failed" and not fake["posted"]


def test_no_new_clip_starts_while_the_renders_in_flight_are_full(clock, agent, settings_override):
    fake, renders, _ = agent
    settings_override(CREATIVE_RENDERS_IN_FLIGHT=1)
    renders.add(kind="imagine", slot="2026-12-04/06:00/imagine", caption="c", prompt="p", seconds=15, aspect="16:9",
                post=P1, url="u")
    fake["pages"][P1] = _page(busy=True)
    assert studio.run_studio_cycle() == 1                                      # a check, never a new start
    assert not fake["submitted"]


def test_the_dance_names_its_song_and_lasts_30_seconds_in_agent_mode(clock, agent, monkeypatch):
    from pathlib import Path
    asked = _answer(monkeypatch, {"caption": "HAPPY FRIDAY 🕺", "prompt": "dance"})
    idea = studio.concept("dance", track=(Path("x.mp3"), "Mayahi", "numa numa arms"))
    assert idea["seconds"] == 30 and idea["aspect"] == "16:9"
    assert 'THE SONG: "Mayahi" (numa numa arms)' in asked[0][1]


def test_the_daily_episode_gets_its_brief_and_its_recent_episodes_and_no_news(clock, monkeypatch):
    store.claim("imagine", "", "POV: Elon and Optimus just unlocked flying in WoW Forever 💀", "p", slot="2026-12-03/09:50/saga")
    asked = _answer(monkeypatch, {"caption": "POV: Elon and Optimus tame a legendary dragon 🐉", "prompt": "Stormwind",
                                  "quote": True, "source": 1, "aspect": "9:16", "seconds": 6})
    idea = studio.concept("saga", leads=[LEAD])
    label, prompt = asked[0]
    assert label == "STUDIO_SAGA" and "WOW FOREVER" in prompt and "unlocked flying" in prompt
    assert LEAD["text"] not in prompt and "Fresh, popular AI posts" not in prompt
    assert (idea["seconds"], idea["aspect"], idea["quote"]) == (15, "16:9", "")


def test_dance_tracks_need_a_file_title_and_moves_and_a_saga_slot_needs_its_brief(tmp_path):
    (tmp_path / "p.md").write_text("prompt")
    base = {"prompt_file": "p.md", "news_prompt_file": "p.md", "slot_grace_minutes": 60, "slot_jitter_minutes": 0,
            "news_min_likes": 1, "news_max_age_hours": 6}
    for bad in ({**base, "dance_tracks": [{"file": "a.mp3", "title": "A"}]},
                {**base, "dance_tracks": [{"file": "../a.mp3", "title": "A", "moves": "m"}]},
                {**base, "dance_tracks": [{"file": "a.exe", "title": "A", "moves": "m"}]},
                {**base, "slots": [{"clock": "09:50", "kind": "saga"}]}):
        with pytest.raises(config.CreativeConfigError):
            config.parse(tmp_path, bad)
    cfg = config.parse(tmp_path, {**base, "slots": [{"clock": "09:50", "kind": "saga"}], "saga_brief": "Elon & Optimus"})
    assert cfg.slots[0].kind == "saga" and cfg.tracks() == ()


def test_a_60fps_clip_starts_inside_the_gap_between_posts_and_posts_once_the_gap_ends(clock, agent):
    """2026-12-05: a slot waited out the 40 minutes after a post, then rendered for a quarter of an hour."""
    fake, renders, _ = agent
    store.claim("imagine", "", "An earlier clip, just posted", "p", slot="2026-12-04/06:00/imagine")
    assert "apart" in store.refusal("imagine")
    assert studio.run_studio_cycle() == 1 and fake["submitted"]                # the render starts at once
    _later(clock, 3)
    fake["pages"][P1] = _page(_video(V1, 1280, 720, 30.0), strip=[(V2, 1920, 1080, 29.5)])
    fake["facts"][V1] = {"fps": 24.0, "width": 1280, "height": 720, "duration": 30.0}
    fake["facts"][V2] = {"fps": 60.0, "width": 1920, "height": 1080, "duration": 29.5}
    studio.run_studio_cycle()
    assert renders.open_renders()[0]["state"] == "ready"
    studio.run_studio_cycle()
    assert not fake["posted"]                                                  # ready, but the gap still holds
    _later(clock, 38)
    studio.run_studio_cycle()
    assert fake["posted"] and fake["posted"][0][2]["grok_post"] == V2


def test_a_news_take_still_waits_for_the_gap(clock, monkeypatch, settings_override):
    settings_override(CREATIVE_60FPS=True)
    store.claim("imagine", "", "An earlier clip, just posted", "p", slot="2026-12-04/06:00/imagine")
    assert studio._start_refusal("news") and studio._start_refusal("life")
    assert studio._start_refusal("imagine") == "" and studio._start_refusal("watch") == ""
    settings_override(CREATIVE_60FPS=False)
    assert "apart" in studio._start_refusal("imagine")


def test_a_clip_slot_renders_while_an_earlier_news_slot_waits_for_the_gap(clock, agent, monkeypatch, tmp_path):
    """2026-12-05: the 14:45 news take waited out the gap and held the 15:45 clip slot behind it."""
    fake, renders, cfg = agent
    from dataclasses import replace
    news = config.Slot(clock="08:30", kind="news")
    monkeypatch.setattr(studio.config, "load", lambda: replace(cfg, slots=(news, *cfg.slots)))
    store.claim("imagine", "", "An earlier clip, just posted", "p", slot="2026-12-04/06:00/imagine")
    assert studio.due_slot(clock["at"])[0].kind == "news"
    assert studio.run_studio_cycle() == 1 and fake["submitted"]                # the dance starts rendering
    assert renders.open_renders()[0]["slot"] == "2026-12-04/08:45/dance"
    assert studio.due_slot(clock["at"])[0].kind == "news"                      # the news slot is still open


def test_a_clip_is_not_looked_at_before_its_60fps_version_can_exist(clock, agent, monkeypatch):
    """2026-12-05: the 60 fps version came 20 to 28 minutes after the start; earlier looks held Safari."""
    fake, renders, _ = agent
    monkeypatch.setattr(studio, "_FIRST_LOOK_MINUTES", 12)
    looked = []
    monkeypatch.setattr(studio.grok_imagine, "open_post", lambda post: looked.append(post) or dict(_page(_video(V1, 1280, 720, 30.0)), post=post))
    fake["facts"][V1] = {"fps": 24.0, "width": 1280, "height": 720, "duration": 30.0}
    assert studio.run_studio_cycle() == 1 and fake["submitted"]
    for minutes in (3, 3, 3):
        _later(clock, minutes)
        studio.run_studio_cycle()
    assert not looked
    _later(clock, 4)
    studio.run_studio_cycle()
    assert looked == [P1]


def test_castle_gates_are_not_bill_gates():
    """2026-12-05, 18:06: a fantasy episode at "the citadel gates" was refused as a face Grok Imagine does not render."""
    cfg = config.load()
    assert not cfg.unrecognizable.search("Elon and Optimus ride gryphons through the citadel gates at sunrise")
    assert cfg.unrecognizable.search("Bill Gates joins the dance") and cfg.unrecognizable.search("Satya Nadella waves")


def test_the_viewer_check_knows_the_series_and_the_dances(monkeypatch):
    """2026-12-05, 18:16: a majestic Elon & Optimus episode was refused for "unexplained 'WoW Forever' jargon"."""
    asked = []
    monkeypatch.setattr(studio, "_ask", lambda prompt, surface: asked.append(prompt) or {"clear": True, "score": 8})
    idea = {"caption": "POV: Elon and Optimus just unlocked dragon flight in WoW Forever 💀", "prompt": "p", "quote": ""}
    assert studio.viewer_refusal(idea, kind="saga") == ""
    assert "World of Warcraft" in asked[-1] and "not an inside joke" in asked[-1]
    studio.viewer_refusal(dict(idea, caption="Friday vibes 🕺"), kind="dance")
    assert "does not need a joke" in asked[-1]
    studio.viewer_refusal(dict(idea, caption="He brought his own pack 😂"))
    assert "World of Warcraft" not in asked[-1] and "does not need a joke" not in asked[-1]


def test_the_operators_clip_idea_is_made_next_and_skips_the_viewer_score(clock, monkeypatch, settings_override):
    """2026-12-05: "do what benoit asks": a clip idea from the lab group becomes the next clip."""
    from src.creative import lab_chat
    settings_override(CREATIVE_60FPS=True)
    said, made, prompts = [], [], []
    ident = lab_chat.add_idea("Elon and Optimus ride a dragon over Stormwind at sunrise.", "Benoit F.")
    monkeypatch.setattr(lab_chat, "say", lambda text: said.append(text) or True)
    monkeypatch.setattr(studio, "_room", lambda kind: True)
    monkeypatch.setattr(studio, "viewer_refusal", lambda *a, **k: pytest.fail("the Operator's idea is his call"))
    monkeypatch.setattr(studio, "_ask", lambda prompt, label: prompts.append(prompt) or {
        "idea": "Elon and Optimus ride a dragon", "caption": "Dragon mount unlocked 🐉", "prompt": "x" * 2000,
        "quote": False, "aspect": "16:9", "seconds": 15})
    monkeypatch.setattr(studio, "_make", lambda kind, idea, key, **k: made.append((kind, key)) or True)
    now = studio.active_hours.now_local()
    assert studio._operator_clip(now, config.load()) == 1
    assert made[0][0] == "imagine" and made[0][1].startswith("operator/") and ident in made[0][1]
    assert "THE OPERATOR ASKED FOR THIS CLIP" in prompts[0] and "dragon over Stormwind" in prompts[0]
    assert lab_chat.next_idea() == {} and "Rendering your clip now" in said[0]


def test_dead_center_is_not_a_death_topic():
    """2026-12-05, 22:23: "stand dead center" refused the 21:45 dance as an excluded topic."""
    cfg = config.load()
    assert not cfg.excluded.search("Trump and Elon stand dead center and lead a Numa Numa party dance")
    assert not cfg.excluded.search("they land dead-center on the stage, dead centre of the frame")
    assert cfg.excluded.search("two dead in a crash") and cfg.excluded.search("the king is dead")


def _day_at(hour, minute=0):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime(2026, 12, 6, hour, minute, tzinfo=ZoneInfo("America/Toronto"))


def test_the_dances_and_episodes_keep_their_place_under_the_daily_ceiling(clock, settings_override, monkeypatch):
    """2026-12-05: at 23:02 the day's ten Grok Imagine posts were used up by start-up clips of six restarts and the
    coach's extras, and the 21:45 dance never ran."""
    settings_override(CREATIVE_IMAGINE_PER_DAY=26)
    # The live account runs no dance or episode slot since 2026-12-08: the rule is pinned on the schedule it guards.
    from dataclasses import replace
    cfg = replace(config.load(), slots=tuple(
        config.Slot(clock=c, kind=k) for c, k in (
            ("05:50", "saga"), ("07:15", "dance"), ("08:15", "couple"), ("08:45", "imagine"), ("11:45", "dance"),
            ("16:45", "saga"), ("18:45", "dance"), ("20:15", "imagine"), ("21:45", "dance"))))
    monkeypatch.setattr(studio.render_store, "open_renders", lambda: [])
    monkeypatch.setattr(studio.render_store, "slots_taken", lambda now=None: set())
    monkeypatch.setattr(studio.store, "slots_done", lambda now=None: set())
    owed = sum(1 for s in cfg.slots if s.kind in ("dance", "saga") or cfg.series_of(s.kind))   # the series too
    assert studio._held_for_slots(_day_at(4, 0), cfg) == owed
    assert studio._held_for_slots(_day_at(23, 59), cfg) == 0
    morning = _day_at(7, 0)
    monkeypatch.setattr(studio.store, "count_today", lambda kind="", now=None: 0)
    assert studio._extra_room(morning, cfg)                          # a start-up clip in the morning: yes
    evening = _day_at(20, 0)
    late = studio._held_for_slots(evening, cfg)
    assert late >= 1                                                 # the 21:45 dance is still owed
    monkeypatch.setattr(studio.store, "count_today", lambda kind="", now=None: 26 - late)
    assert not studio._extra_room(evening, cfg)                      # no gag clip in its place
    monkeypatch.setattr(studio.store, "count_today", lambda kind="", now=None: 25 - late)
    assert studio._extra_room(evening, cfg)


def test_one_start_up_clip_a_day_however_often_the_bot_restarts(clock, settings_override, monkeypatch):
    settings_override(CREATIVE_ENABLED=True, CREATIVE_STARTUP_IMAGINE=True)
    monkeypatch.setattr(studio, "_startup", {"key": ""})
    monkeypatch.setattr(studio, "_attempts", {})
    monkeypatch.setattr(studio, "watch_sources", lambda cfg: [])
    monkeypatch.setattr(studio, "due_slot", lambda now, cfg=None: None)
    monkeypatch.setattr(studio, "_coach_extra", lambda now, cfg: 0)
    monkeypatch.setattr(studio, "_extra_room", lambda now, cfg: True)
    today = studio.active_hours.now_local().date().isoformat()
    monkeypatch.setattr(studio.store, "slots_done", lambda now=None: {f"startup/{today}/0702"})
    monkeypatch.setattr(studio, "concept", lambda kind, **k: pytest.fail("a second start-up clip the same day"))
    assert studio.run_studio_cycle() == 0


def test_a_refused_idea_says_which_word_refused_it(clock, monkeypatch, caplog):
    """2026-12-06, 02:02: a castle archery idea was refused and the log did not say on which word."""
    monkeypatch.setattr(studio, "_ask", lambda prompt, label: {
        "idea": "Trump and Elon win the archery final at a medieval castle", "caption": "Shooting like that 😂",
        "prompt": "x" * 2000, "quote": False, "aspect": "16:9", "seconds": 10})
    monkeypatch.setattr(studio, "trends", lambda cfg: [])
    with caplog.at_level("INFO"):
        assert studio.concept("imagine", cfg=config.load()) == {}
    assert any("excluded word 'Shooting'" in r.getMessage() for r in caplog.records)


def test_a_clip_starts_from_a_chatgpt_still_and_without_it_when_chatgpt_fails(clock, settings_override, monkeypatch, tmp_path):
    """Operator, 2026-12-06: "use chat gpt to generate pictures first to help you", "dont forget to use chat gpt to
    generate photos"."""
    from contextlib import nullcontext
    settings_override(CREATIVE_60FPS=True, CREATIVE_STILL_FIRST=True)
    monkeypatch.setattr(studio.safari, "_safari_lock", nullcontext())
    monkeypatch.setattr(studio.grok_imagine, "close_tab_on", lambda *hosts: True)
    monkeypatch.setattr(studio.active_hours, "require_active", lambda: None)
    monkeypatch.setattr(studio.render_store, "add", lambda **row: "r1")
    asked, submitted = [], []
    still = tmp_path / "still-1.jpg"
    monkeypatch.setattr(studio.chatgpt_page, "make_still", lambda prompt, folder: asked.append(prompt) or still)
    monkeypatch.setattr(studio.grok_imagine, "agent_submit", lambda prompt, audio=None, image=None:
                        submitted.append((prompt, image)) or {"post_id": "p", "url": "u", "before": []})
    idea = {"caption": "c", "prompt": "PREMISE: a scene.", "seconds": 10, "aspect": "16:9", "quote": "",
            "idea": "i", "still": "Donald Trump and Elon Musk side by side in the East Room."}
    assert studio._make("imagine", idea, "2026-12-04/08:45/imagine")
    assert "East Room" in asked[0] and "16:9 landscape" in asked[0]
    assert submitted[0][1] == still and "Start from the attached photo" in submitted[0][0]

    def refuse(prompt, folder):
        raise studio.chatgpt_page.ChatGPTError("no image: I can't help with that")
    monkeypatch.setattr(studio.chatgpt_page, "make_still", refuse)
    assert studio._make("imagine", idea, "2026-12-04/12:45/imagine")
    assert submitted[1][1] is None and "Start from the attached photo" not in submitted[1][0]


def test_a_clip_grok_will_not_start_from_the_still_starts_from_its_storyboard_and_pauses_the_stills(
        clock, settings_override, monkeypatch, tmp_path):
    """2026-12-06, 08:38-08:56: with the ChatGPT still attached, Grok's Submit started nothing three times."""
    from contextlib import nullcontext
    settings_override(CREATIVE_60FPS=True, CREATIVE_STILL_FIRST=True)
    monkeypatch.setattr(studio.safari, "_safari_lock", nullcontext())
    monkeypatch.setattr(studio.grok_imagine, "close_tab_on", lambda *hosts: True)
    monkeypatch.setattr(studio.active_hours, "require_active", lambda: None)
    monkeypatch.setattr(studio.render_store, "add", lambda **row: "r1")
    monkeypatch.setattr(studio, "_still_off", {"song": None, "plain": None})
    monkeypatch.setattr(studio, "_still_fails", {"song": 0, "plain": 0})
    asked, submitted = [], []
    still = tmp_path / "still-1.jpg"
    monkeypatch.setattr(studio.chatgpt_page, "make_still", lambda prompt, folder: asked.append(prompt) or still)

    def submit(prompt, audio=None, image=None):
        submitted.append((prompt, image))
        if image:
            raise studio.grok_imagine.ImagineError("Imagine post page not reached within 60 s")
        return {"post_id": "p", "url": "u", "before": []}
    monkeypatch.setattr(studio.grok_imagine, "agent_submit", submit)
    idea = {"caption": "c", "prompt": "PREMISE: a scene.", "seconds": 10, "aspect": "16:9", "quote": "",
            "idea": "i", "still": "Donald Trump and Elon Musk side by side in the East Room."}
    assert studio._make("imagine", idea, "2026-12-04/08:45/imagine")
    assert [image for _, image in submitted] == [still, None]
    assert "Start from the attached photo" not in submitted[1][0]
    assert studio._make("imagine", idea, "2026-12-04/12:45/imagine")      # one failure: the still is tried again
    assert len(asked) == 2 and [image for _, image in submitted[2:]] == [still, None]
    assert studio._make("imagine", idea, "2026-12-04/14:45/imagine")      # two in a row: stills paused
    assert len(asked) == 2 and submitted[4][1] is None


def test_the_operators_ending_closes_every_agent_request_even_after_a_long_storyboard():
    """The Operator, 2026-12-06: "Please always add this to your grok prompt at the end ... Ask for ffmpeg smooth
    1080p up scaling and 60 frames per seconds 60fps during entire video", and "Let's give dynamic energetic clips"."""
    idea = {"seconds": 10, "aspect": "16:9", "prompt": "PREMISE: Trump and Elon dance. " + "Beat. " * 900}
    asked = studio._agent_prompt(idea, None)
    assert asked.endswith(studio._OPERATOR_ENDING) and len(asked) <= 3950
    assert "60 fps) during the entire video" in asked and "one final round" in asked
    assert "dynamic and energetic" in asked and "slow smooth camera" not in asked


V3 = "9f1c2d3e-0000-4000-8000-000000000003"


def _ready_dance(clock, fake, renders, video, page_main=V1):
    """Start the 08:45 dance (or its redo) and bring its 60 fps `video` onto its page."""
    _later(clock, 3)
    fake["pages"][P1] = _page(_video(page_main, 1280, 720, 30.0), strip=[(video, 1920, 1080, 29.5)])
    fake["facts"][video] = {"fps": 60.0, "width": 1920, "height": 1080, "duration": 29.5, "audio": True}
    assert studio.run_studio_cycle() == 1


def test_a_clip_under_the_bar_is_made_once_more_from_a_fixed_storyboard_then_dropped(clock, agent, settings_override,
                                                                                      monkeypatch):
    """The Operator, 2026-12-06, 11:03: "Please have an agent reviewing the grok imagine video before posting. If the
    grade is not good enough, update prompt and update video on grok imagine. If it's still not satisfying after a
    second prompt, discard it and save it in your data base." """
    fake, renders, _ = agent
    settings_override(CREATIVE_REVIEW=True, CREATIVE_MIN_RATING=7)
    said = []
    from src.creative import lab_chat
    monkeypatch.setattr(lab_chat, "say", lambda text: said.append(text) or True)
    reviewed = []
    monkeypatch.setattr(studio, "review_clip", lambda row: reviewed.append(row["id"]) or {
        "rating": 4, "notes": "faces morph at 3 s, the dancers barely move", "suggestion": "one wide shot, fast hits",
        "post": False, "why": "rated 4/10, below 7", "transcript": ""})
    asked = _answer(monkeypatch, {"caption": "TECKTONIK AT THE WHITE HOUSE 🇺🇸🕺🔥",
                                  "prompt": "The SI team dances, Trump and Elon in the middle",
                                  "skip": False})
    assert studio.run_studio_cycle() == 1                                      # the dance starts
    _ready_dance(clock, fake, renders, V2)
    first = renders.open_renders()[0]
    assert (first["state"], first["file"]) == ("ready", "")

    _answer(monkeypatch, {"prompt": "FIXED: one wide shot of the South Lawn, fast hits on every beat"})
    assert studio.run_studio_cycle() == 1                                      # reviewed 4/10: made again
    assert renders.get(first["id"])["state"] == "redone" and renders.get(first["id"])["rating"] == 4
    redo = renders.open_renders()[0]
    assert (redo["attempt"], redo["first"], redo["track"], redo["slot"], redo["caption"]) == (
        2, first["id"], "SI Tektonik", first["slot"], first["caption"])
    prompt, audio = fake["submitted"][-1]
    assert "FIXED: one wide shot" in prompt and audio.name == "si_tektonik.mp3"
    assert "rated 4/10" in said[-1] and "Made again once" in said[-1]

    _ready_dance(clock, fake, renders, V3)                                     # the redo's own 60 fps version
    assert renders.get(redo["id"])["video"] == V3
    assert studio.run_studio_cycle() == 1                                      # second review fails: dropped
    gone = renders.get(redo["id"])
    assert gone["state"] == "rejected" and gone["rating"] == 4 and "faces morph" in gone["review"]
    assert "dropped after 2 tries" in said[-1] and not fake["posted"]
    assert first["slot"] in renders.slots_taken(clock["at"]) and studio.due_slot(clock["at"]) is None
    assert reviewed == [first["id"], redo["id"]]


def test_a_clip_at_the_bar_posts_after_its_review(clock, agent, settings_override, monkeypatch):
    fake, renders, _ = agent
    settings_override(CREATIVE_REVIEW=True, CREATIVE_MIN_RATING=7)
    monkeypatch.setattr(studio, "review_clip", lambda row: {
        "rating": 8, "notes": "clean, fast", "suggestion": "", "post": True, "why": "", "transcript": ""})
    assert studio.run_studio_cycle() == 1
    _ready_dance(clock, fake, renders, V2)
    assert studio.run_studio_cycle() == 1 and not fake["posted"]             # the review
    assert renders.open_renders()[0]["rating"] == 8
    assert studio.run_studio_cycle() == 1 and len(fake["posted"]) == 1       # then the post


def test_a_review_that_never_runs_does_not_stop_the_studio(clock, agent, settings_override, monkeypatch):
    fake, renders, _ = agent
    settings_override(CREATIVE_REVIEW=True)
    monkeypatch.setattr(studio, "review_clip", lambda row: {"retry": True, "why": "review unavailable (TimeoutExpired)"})
    assert studio.run_studio_cycle() == 1
    _ready_dance(clock, fake, renders, V2)
    for _ in range(studio._REVIEW_TRIES):
        assert studio.run_studio_cycle() == 1 and not fake["posted"]
    row = renders.open_renders()[0]
    assert row["review"].startswith("unreviewed") and row["review_tries"] == studio._REVIEW_TRIES
    assert studio.run_studio_cycle() == 1 and len(fake["posted"]) == 1


def test_a_line_said_twice_is_a_repeat_but_not_whispers_filler():
    """2026-12-06: the 10:26 WoW episode said "The capital is open." twice ("we hear two times the dialog")."""
    wow = [[0.0, 9.2, "The capital is open."], [9.2, 10.2, "The capital is open."], [10.2, 12.0, "We ride at sunrise."]]
    assert studio._repeated_line(wow) == "The capital is open."
    assert studio._repeated_line([[0, 1, "Thank you for watching!"], [1, 2, "Thank you for watching!"]]) == ""
    assert studio._repeated_line([[0, 1, "Let's go!"], [1, 2, "Let's go!"]]) == ""              # two words: a cheer
    assert studio._repeated_line([[0, 1, "We ride at sunrise."], [1, 2, "The capital is open."]]) == ""


def test_a_clip_file_is_only_ever_fetched_from_groks_asset_host(tmp_path):
    for url in ("", "https://evil.example/clip.mp4", "file:///etc/passwd", "https://assets.grok.com/users/a/x.mov"):
        assert studio._clip_file({"file": url}, tmp_path) is None


def _fetch_page(monkeypatch, data, *, blank=1, alive=True):
    """A fake Safari for fetch_clip: its own tab, a blank placeholder answering first, then the page."""
    import base64
    from src.x import grok_imagine
    calls, tabs, started = [], [], []
    state = {"blank": blank}

    def run_js(code, wait=15, target_url=None, target_prefix=None, log_prefix=""):
        calls.append((target_url, target_prefix))
        if code == "location.href + '|' + document.readyState":
            if state["blank"]:
                state["blank"] -= 1
                return "about:blank|complete"         # 2026-12-07, 06:22: the placeholder before the page commits
            return "https://grok.com/robots.txt|complete"
        if "fetch(" in code:
            assert not state["blank"], "the fetch started before the page loaded"
            assert '"https://assets.grok.com/users/u/generated/v/generated_video.mp4"' in code
            started.append(code)
            return "ok"
        if code.startswith("JSON.stringify([window.__gvb"):
            return json.dumps([len(data) if alive else 0, "", alive])
        if "subarray(" in code:
            at = int(code.split("subarray(")[1].split(",")[0])
            return base64.b64encode(data[at:at + 750000]).decode()
        return "ok"
    monkeypatch.setattr(grok_imagine.safari, "_run_js", run_js)
    monkeypatch.setattr(grok_imagine.safari, "open_background_tab", lambda url: tabs.append(("open", url)) or True)
    monkeypatch.setattr(grok_imagine.safari, "close_background_tab", lambda url: tabs.append(("close", url)) or True)
    monkeypatch.setattr(grok_imagine.time, "sleep", lambda s: None)
    return calls, tabs, started


def test_a_clip_not_yet_shared_is_fetched_inside_a_grok_tab_never_the_front_one(monkeypatch, tmp_path):
    """2026-12-06, 22:15: Grok's asset host answered 403 for the ready clip (a shared clip is public); the page's
    session fetches it, in slices of the bytes it holds. 2026-12-07, 06:22: a fetch started in a fresh tab's blank
    placeholder was wiped when the page arrived: the fetch runs in a tab of its own, once its page has loaded."""
    from src.x import grok_imagine
    data = b"\x00\x00\x00\x18ftypmp42" + bytes(range(256)) * 4000           # about a megabyte: two slices
    calls, tabs, started = _fetch_page(monkeypatch, data)
    path = grok_imagine.fetch_clip("https://assets.grok.com/users/u/generated/v/generated_video.mp4", tmp_path / "c.mp4")
    assert path.read_bytes() == data and len(started) == 1
    page = "https://grok.com/robots.txt"
    assert set(calls) == {(page, None)}                       # never a tab found by origin, never the front one
    assert tabs == [("close", page), ("open", page), ("close", page)]
    with pytest.raises(grok_imagine.ImagineError):
        grok_imagine.fetch_clip("https://evil.example/v.mp4", tmp_path / "d.mp4")


def test_a_clip_fetch_whose_page_was_replaced_fails_at_once(monkeypatch, tmp_path):
    from src.x import grok_imagine
    _, tabs, _ = _fetch_page(monkeypatch, b"", blank=0, alive=False)
    with pytest.raises(grok_imagine.ImagineError, match="replaced"):
        grok_imagine.fetch_clip("https://assets.grok.com/users/u/generated/v/generated_video.mp4", tmp_path / "c.mp4")
    assert tabs[-1] == ("close", "https://grok.com/robots.txt")


SAGA_MORNING = "POV: Elon and Optimus just took the dawn flight in WoW Forever 💀 Every tower looks like a final boss ⚔️🦾"
SAGA_NIGHT = "POV: Elon and Optimus just took the royal gryphon in WoW Forever 💀 Floating islands, no waiting. ⚔️🦾"


def test_a_new_episode_is_not_a_near_duplicate_on_the_series_words_alone(monkeypatch):
    """2026-12-06, 22:20: a 7/10 WoW Forever episode was refused as a near-duplicate of the 10:26 one on
    "POV: Elon and Optimus just ... in WoW Forever" alone."""
    from src.guards import content_guard
    from src.x import twitter_client
    monkeypatch.setattr(content_guard, "_recent_profiles",
                        lambda limit=40: [content_guard._dup_profile(SAGA_MORNING, age_hours=12.0)])
    frame = twitter_client._studio_frame(SAGA_NIGHT)
    assert "Elon and Optimus just" in frame and "in WoW Forever" in frame
    assert content_guard.is_duplicate(SAGA_NIGHT)                       # the series words alone made it one
    assert not content_guard.is_duplicate(SAGA_NIGHT, frame=frame)
    assert content_guard.is_duplicate(SAGA_MORNING, frame=twitter_client._studio_frame(SAGA_MORNING))  # a rerun still is


def test_a_large_60fps_file_of_another_length_is_not_the_clips_own(clock, agent):
    """2026-12-06, 22:38: a 15 s 60 fps file of the WoW episode, shown large on the 30 s dance's page, was taken
    as the dance's own; the review saw a griffin ride and the dance was made again for nothing."""
    fake, renders, _ = agent
    assert studio.run_studio_cycle() == 1                                      # a 30 s dance
    _later(clock, 3)
    fake["pages"][P1] = _page(_video(V2, 1920, 1080, 15.0))                   # shown large, 15 s
    fake["facts"][V2] = {"fps": 60.0, "width": 1920, "height": 1080, "duration": 15.0, "audio": True}
    assert studio.run_studio_cycle() == 1
    row = renders.open_renders()[0]
    assert row["state"] == "rendering" and not fake["posted"]
    _later(clock, 3)                                                           # still shown large: nothing taken
    fake["pages"][P1] = _page(_video(V2, 1920, 1080, 15.0), strip=[(V3, 1920, 1080, 29.6)])
    fake["facts"][V3] = {"fps": 60.0, "width": 1920, "height": 1080, "duration": 29.6, "audio": True}
    assert studio.run_studio_cycle() == 1 and renders.open_renders()[0]["state"] == "rendering"
    _later(clock, 3)                                                           # its own 30 s cut, then its 60 fps file
    fake["pages"][P1] = _page(_video(V1, 1280, 720, 30.0), strip=[(V3, 1920, 1080, 29.6)])
    assert studio.run_studio_cycle() == 1
    assert renders.open_renders()[0]["video"] == V3


def test_a_narrator_voice_over_fails_the_review_but_a_dance_song_does_not():
    """2026-12-07, 07:33, the Operator on the Midtown clip: "why do we hear two voices a narrator and the Elon voice…
    come on remove the narrator voice in your prompt for grok imagine"."""
    good = {"rating": 8, "safe": True, "repeat": False, "narrator": False, "notes": "", "suggestion": ""}
    assert studio._judged(good, {})["post"]
    told = studio._judged({**good, "narrator": True}, {})
    assert not told["post"] and told["why"] == "a narrator voice-over"
    assert studio._judged({**good, "narrator": True}, {"track": "SI Tektonik"})["post"]   # a song is no narrator
    assert "narrator" in studio._REVIEW_KEYS
    ask = studio._agent_prompt({"seconds": 15, "aspect": "16:9", "prompt": "Elon and Optimus surf."}, None)
    assert "no narrator, no voice-over" in ask


def test_a_series_slot_gets_its_brief_recent_episodes_and_its_own_length(clock, monkeypatch):
    """2026-12-07: "I want every day series on grok imagine ... do series like this every day let's build a recurring
    stuff"."""
    asked = _answer(monkeypatch, {"caption": "Player 2 has entered the game 🥹❤️", "prompt": "Elon and Shivon play Diablo 4.",
                                  "seconds": 6, "aspect": "9:16", "quote": True, "source": 1})
    idea = studio.concept("couple", leads=[LEAD])
    label, prompt = asked[0]
    assert label == "STUDIO_SERIES" and "Elon & Shivon" in prompt and "Shivon Zilis" in prompt
    assert idea["seconds"] == 15 and idea["aspect"] == "16:9"        # the series' own length, landscape
    assert idea["quote"] == ""                                       # this series never quotes
    assert "Fresh, popular AI posts" not in prompt                   # no news block for a series


def test_a_remake_episode_quotes_the_viral_post_it_remakes(clock, monkeypatch):
    """2026-12-06: "redo the big viral clips with Elon ... with grok imagine", "copy big ai memes with grok imagine"."""
    viral = {"url": "https://x.com/memes/status/2129900000000000001", "text": "When the robot vacuum finds the cat",
             "likes": 120000}
    asked = _answer(monkeypatch, {"caption": "Elon's version hits different 😂", "prompt": "Optimus chases a robot vacuum.",
                                  "quote": True, "source": 1})
    idea = studio.concept("remake", leads=[viral])
    assert idea["quote"] == viral["url"] and "robot vacuum finds the cat" in asked[0][1]


def test_remake_leads_keep_only_fresh_viral_posts_never_used(clock, monkeypatch):
    cfg = config.load()
    series = cfg.series_of("remake")
    fresh = "https://x.com/memes/status/2129900000000000002"
    rows = [{"url": fresh, "text": "Robot dog learns to skate", "likes": 90000},
            {"url": "https://x.com/memes/status/2129900000000000003", "text": "Small clip", "likes": 40},
            {"url": "https://x.com/thesimaximalist/status/2129900000000000004", "text": "Ours", "likes": 900000}]
    monkeypatch.setattr(studio, "_search", lambda query, **k: rows)
    monkeypatch.setattr(studio.x_urls, "age", lambda url: timedelta(hours=5))
    assert [row["url"] for row in studio.series_leads(series, cfg)] == [fresh]


def test_a_series_table_is_checked_at_load(tmp_path):
    (tmp_path / "p.md").write_text("prompt")
    base = {"prompt_file": "p.md", "news_prompt_file": "p.md", "slot_grace_minutes": 60, "slot_jitter_minutes": 0,
            "news_min_likes": 1, "news_max_age_hours": 6}
    good = {**base, "series": {"couple": {"title": "Elon & Shivon", "brief": "A cute moment."}},
            "slots": [{"clock": "08:15", "kind": "couple"}]}
    cfg = config.parse(tmp_path, good)
    assert cfg.slots[0].kind == "couple" and cfg.series_of("couple").seconds == 15 and "couple" in cfg.kinds()
    for bad in ({**good, "series": {"couple": {"title": "x"}}},                         # no brief
                {**good, "series": {"dance": {"brief": "b"}}},                          # a built-in kind's name
                {**good, "series": {"couple": {"brief": "b", "seconds": 30}}},          # Grok makes 6, 10 or 15 s
                {**good, "series": {"couple": {"brief": "b", "surprise": 1}}},
                {**base, "slots": [{"clock": "08:15", "kind": "couple"}]}):            # a slot of no series
        with pytest.raises(config.CreativeConfigError):
            config.parse(tmp_path, bad)


SPOKEN = ('SOUND: pounding synthwave, engine roar, crowd roar. DIALOGUE: Elon Musk (on screen, lips synced, his own '
          'voice): "Last lap. I am taking it." Jensen Huang (on screen, lips synced, his own voice): "Stay with me."')


def test_a_voice_reading_the_description_is_a_narrator():
    """2026-12-08, the Operator: "we hear both the real elon musk voice and a narrator voice. make sure we only hear the
    real voices of the characters". The clip's storyboard said 'Elon Musk, CEO of Tesla and SpaceX, says "..."'."""
    narrated = [[0.4, 2.9, "Elon Musk, CEO of Tesla and SpaceX, says"], [3.0, 4.6, "Last lap, I'm taking it."]]
    assert "ceo" in studio._narration(narrated, SPOKEN) and "musk" in studio._narration(narrated, SPOKEN)
    clean = [[1.0, 2.5, "Last lap. I'm taking it!"], [6.1, 7.0, "Stay with me."], [14.2, 14.6, "Thank you."]]
    assert studio._narration(clean, SPOKEN) == ""
    assert studio._narration([[2.0, 3.0, "Elon! Elon! Elon!"]], SPOKEN) == ""           # a crowd cheering his name
    story = [[0.0, 6.0, "In a world where machines race for glory, two legends meet tonight on the final lap."]]
    assert studio._narration(story, SPOKEN).startswith("speech that is none of the storyboard's lines")
    assert studio._narration([], SPOKEN) == ""


def test_a_narrated_clip_fails_its_review_and_is_made_again_without_it():
    good = {"rating": 8, "safe": True, "repeat": False, "narrator": False, "notes": "", "suggestion": ""}
    told = studio._judged(good, {"prompt": SPOKEN}, narrated="the voice reads the storyboard's description (ceo)")
    assert not told["post"] and told["why"].startswith("a narrator voice-over: the voice reads")
    assert studio._judged(good, {"prompt": SPOKEN, "track": "SI Tektonik"}, narrated="x")["post"]    # a dance's song


def test_spoken_lines_are_screenplay_lines_never_a_description():
    cfg = config.load()
    prompt = " ".join(cfg.prompt.split())
    assert 'Never write a spoken line as a description ("Elon Musk, CEO of Tesla and SpaceX, says ...")' in prompt
    assert "a spoken line's tag is the name alone" in prompt
    assert ('Always end with: "Audio: only the quoted dialogue lines, spoken on screen by the people saying them, lips '
            "synced, in their own real voices") in prompt
    ask = studio._agent_prompt({"seconds": 10, "aspect": "16:9", "prompt": SPOKEN}, None)
    assert "The only voices are the storyboard's quoted dialogue lines" in ask and "no text-to-speech" in ask


def _plan(now):
    from src.replies import coach
    return coach.post_ideas(open(__file__.replace("creative/test_studio.py", "replies/test_coach.py")).read()
                            .split('IDEAS = """', 1)[1].split('"""', 1)[0], now)


def test_the_coach_s_clip_idea_starts_early_enough_to_be_ready_at_its_time(clock, monkeypatch, settings_override):
    """2026-12-09, 10:45 AM report: "1 · Grok Imagine, cinematic ... · 11:45 AM (post this one next)", with its own
    prompt and caption; the Operator: "follow everything the coach says we should do"."""
    settings_override(CREATIVE_60FPS=True, CREATIVE_RENDERS_IN_FLIGHT=2)
    clock["at"] = datetime.fromisoformat("2026-12-09T11:05:00-05:00")
    ideas.plan(_plan(clock["at"]))
    made = []
    monkeypatch.setattr(studio, "_make", lambda kind, idea, key="", credit="", **kw: made.append((kind, idea, key, credit)) or True)
    assert studio._coach_plan(clock["at"], config.load()) == 0        # 40 minutes ahead: not yet
    clock["at"] = datetime.fromisoformat("2026-12-09T11:12:00-05:00")
    assert studio._coach_plan(clock["at"], config.load()) == 1
    kind, idea, key, credit = made[0]
    assert kind == "imagine" and key.startswith("coachplan/2026-12-09/") and credit == "Made with @grok @imagine"
    assert idea["caption"] == "Every AI lab has a video model.\nGrok Imagine just took the crown. 👑" or \
        idea["caption"] == "Every AI lab has a video model.\n\nGrok Imagine just took the crown. 👑"
    assert idea["aspect"] == "9:16" and idea["lines"] and "awards-night" in idea["prompt"]
    assert "60 frames per second" in idea["prompt"]


def test_the_coach_s_text_post_and_quote_go_at_their_time_through_its_buttons(clock, monkeypatch, settings_override):
    settings_override(COACH_EXTRA_POSTS_PER_DAY=8, COACH_CHAT_URL="https://grok.com/bot/d7ee6dcd-f772-4704-8d09-c21c3fde8ee5")
    clock["at"] = datetime.fromisoformat("2026-12-09T13:10:00-05:00")
    plan = [item for item in _plan(clock["at"]) if item["kind"] != "imagine"]
    ideas.plan(plan)
    posted = []
    monkeypatch.setattr(studio.twitter_client, "post_creative", lambda kind, caption, **kw: posted.append((kind, caption, kw)) or True)
    assert studio._coach_plan(clock["at"], config.load()) == 0 and not posted        # 1:15 PM not come yet
    clock["at"] = datetime.fromisoformat("2026-12-09T13:16:00-05:00")
    assert studio._coach_plan(clock["at"], config.load()) == 1
    kind, caption, kw = posted[0]
    assert kind == "coach" and caption.startswith("AI images had their moment.") and kw["coach_href"] == plan[0]["href"]
    assert kw["page"].startswith("https://grok.com/bot/") and not kw["quote_url"]
    clock["at"] = datetime.fromisoformat("2026-12-09T14:50:00-05:00")
    monkeypatch.setattr(studio.store, "slots_done", lambda now=None: {kw["slot"]})
    assert studio._coach_plan(clock["at"], config.load()) == 1
    assert posted[1][0] == "coach" and posted[1][2]["quote_url"] == "https://x.com/cb_doge/status/2130679268384588185"


def test_a_ready_clip_waits_out_the_coach_s_hold_instead_of_being_dropped(clock, monkeypatch, settings_override):
    """2026-12-09: a ready clip refused "the coach holds originals until 11:45 AM" was dropped as if the day were
    full; the hold, as the gap between posts, clears by itself."""
    from src.core import coach_picks
    from src.guards import render_store
    settings_override(CREATIVE_60FPS=True, CREATIVE_REVIEW=False)
    clock["at"] = datetime.fromisoformat("2026-12-09T11:20:00-05:00")
    coach_picks.hold_originals(datetime.fromisoformat("2026-12-09T11:45:00-05:00"))
    try:
        ident = render_store.add(kind="imagine", slot="coachplan/x", caption="Grok Imagine just took the crown.",
                                 prompt="p", url="https://grok.com/imagine/post/abc", post="abc")
        render_store.update(ident, state="ready", fps=60)
        monkeypatch.setattr(studio, "_post_render", lambda row: pytest.fail("posted during the coach's hold"))
        assert studio._advance_renders(clock["at"]) == 0
        assert next(r for r in render_store.renders() if r["id"] == ident)["state"] == "ready"
    finally:
        coach_picks.hold_originals(None)


def _best_rows(monkeypatch, settings_override, rows, posted=0, at="21:45", hour=22):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from src.creative import studio
    from src.guards import active_hours, creative_store, render_store
    settings_override(CREATIVE_BEST_OF_DAY_AT=at, CREATIVE_BEST_OF_DAY_MIN=6, CREATIVE_IMAGINE_PER_DAY=2)
    now = datetime(2026, 12, 10, hour, 0, tzinfo=ZoneInfo("America/Toronto"))
    data = {"renders": [dict(row) for row in rows]}
    monkeypatch.setattr(render_store, "renders", lambda: data["renders"])
    monkeypatch.setattr(render_store, "open_renders", lambda: [r for r in data["renders"] if r.get("state") in render_store.OPEN])
    def update(ident, **fields):
        row = next(r for r in data["renders"] if r["id"] == ident)
        row.update(fields)
        return row
    monkeypatch.setattr(render_store, "update", update)
    monkeypatch.setattr(creative_store, "count_today", lambda kind="", now=None: posted)
    monkeypatch.setattr(creative_store, "slots_done", lambda now=None: set())
    said = []
    from src.creative import lab_chat
    monkeypatch.setattr(lab_chat, "say", lambda text, *a, **k: said.append(text) or True)
    return studio, now, data, said


def _clip(ident, rating, review=None, slot="2026-12-10/20:15/saga", state="rejected"):
    return {"id": ident, "kind": "imagine", "state": state, "started": "2026-12-10T20:19:48-05:00", "slot": slot,
            "rating": rating, "review": review or f"rated {rating}/10, below 8. notes", "post": "https://grok.com/imagine/post/" + ident,
            "caption": "POV: Elon " + ident, "url": "https://grok.com/imagine/post/" + ident}


def test_the_best_clip_of_the_day_posts_when_none_reached_the_bar(monkeypatch, settings_override):
    """2026-12-10, 22:26, Benoit: "let's post the Best 2 grok imagine you have per Day": every clip that day came
    under 8 (sport 6 and 5, the Elon episode 6 twice) and none posted."""
    rows = [_clip("a", 6, slot="2026-12-10/12:45/sport", state="redone"), _clip("b", 5, slot="2026-12-10/12:45/sport"),
            _clip("c", 7, state="redone"), _clip("d", 6)]
    studio, now, data, said = _best_rows(monkeypatch, settings_override, rows)
    assert studio._best_of_day(now) == 1
    assert [r["id"] for r in data["renders"] if r["state"] == "ready"] == ["c"] and said


@pytest.mark.parametrize("case", ["early", "two posted", "rendering", "unsafe", "below the floor", "off"])
def test_the_best_clip_of_the_day_waits_or_skips(monkeypatch, settings_override, case):
    rows = [_clip("a", 7)]
    if case == "rendering":
        rows.append(dict(_clip("r", 0), state="rendering"))
    if case == "unsafe":
        rows = [_clip("a", 7, review="not safe to post. notes")]
    if case == "below the floor":
        rows = [_clip("a", 5)]
    studio, now, data, said = _best_rows(monkeypatch, settings_override, rows, posted=2 if case == "two posted" else 0,
                                         at="" if case == "off" else "21:45", hour=20 if case == "early" else 22)
    assert studio._best_of_day(now) == 0 and not said
    assert all(r["state"] != "ready" for r in data["renders"] if r["id"] == "a")


def test_a_best_clip_of_the_day_never_posts_the_next_day(monkeypatch, settings_override):
    """2026-12-10, 23:25: the second best clip was made ready inside the 25 minutes after the first and five minutes
    before bedtime; it would have posted at the next morning's wake, taking one of that day's two."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    rows = [dict(_clip("k", 6), state="ready", reviewed="2026-12-10T12:59:00-05:00", note="best of the day (6/10)")]
    studio, now, data, said = _best_rows(monkeypatch, settings_override, rows)
    monkeypatch.setattr(studio.render_store, "get", lambda ident: next(r for r in data["renders"] if r["id"] == ident))
    posted = []
    monkeypatch.setattr(studio, "_post_render", lambda row: posted.append(row["id"]) or 1)
    morning = datetime(2026, 12, 11, 4, 31, tzinfo=ZoneInfo("America/Toronto"))
    assert studio._advance_renders(morning) == 0 and not posted
    assert data["renders"][0]["state"] == "rejected"
