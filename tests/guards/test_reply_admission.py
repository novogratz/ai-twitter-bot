"""Reply admission (issue #100), tested through its interface: no Safari,
no model. conftest points the Replied store and the ledger at tmp_path and
fixes the clock at noon Toronto."""
import threading
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from src.guards import (
    action_guard,
    active_hours,
    content_guard,
    replied_store,
)
from src.core import config, humanizer
from src.guards.reply_admission import Refusal, judge_parent, judge_reply
from src.core.state_errors import StateUnreadable
from tests.helpers import url


TEXT = "Batching is where inference margins are won or lost."


def test_provider_refusal_is_checked_after_reply_formatting(monkeypatch):
    monkeypatch.setattr(humanizer, "casualize", lambda text:
                        "I'm trained to not give opinions for or against political figures.")
    verdict = judge_reply(url("someone"), TEXT)
    assert verdict.refusal is Refusal.TEXT
    assert "model refusal" in verdict.reason


# --- rules on the post ------------------------------------------------------


@pytest.mark.parametrize("handle,token", [
    ("pgm_pm", "pgm_pm"),
    ("PGM_PM", "pgm_pm"),
    ("la_pique_off", "la pique"),
    ("LaPique", "la-pique"),
])
def test_blocked_account_matches_normalised_tokens(monkeypatch, handle, token):
    monkeypatch.setattr(config, "BLOCKLIST", {token})
    verdict = judge_parent(url(handle))
    assert verdict.refusal is Refusal.BLOCKED_ACCOUNT
    assert verdict.refusal.definitive


def test_unrelated_handle_is_admitted(monkeypatch):
    monkeypatch.setattr(config, "BLOCKLIST", {"la pique", "pgm_pm"})
    verdict = judge_parent(url("karpathy"))
    assert verdict and verdict.author == "karpathy"


@pytest.mark.parametrize("handle", ["elonmusk", "ElonMusk", "ELONMUSK"])
def test_reply_exclusion_is_exact_and_does_not_block_other_actions(handle, monkeypatch):
    from src.core import account
    from src.guards.reply_admission import is_blocked_account
    from dataclasses import replace
    profile = replace(account.current(), reply_excluded_handles=("elonmusk",), auto_engage_handles=())
    monkeypatch.setattr(account, "current", lambda: profile)
    parent = url(handle)
    assert judge_parent(parent).refusal is Refusal.REPLY_EXCLUDED
    assert judge_reply(parent, TEXT).refusal is Refusal.REPLY_EXCLUDED
    assert Refusal.REPLY_EXCLUDED.definitive
    assert not account.watched_url(parent) and not is_blocked_account(handle)
    assert judge_parent(url("notelonmusk"))
    assert not replied_store.load_replied()


def test_own_post_and_author_less_url_are_definitive():
    own = judge_parent(url(config.BOT_HANDLE.upper()))
    anonymous = judge_parent("https://x.com/i/web/status/2063500000000000201")
    assert own.refusal is Refusal.OWN_POST and own.refusal.definitive
    assert anonymous.refusal is Refusal.NO_AUTHOR and anonymous.refusal.definitive


def test_already_replied_on_status_id_whatever_the_url_author():
    replied_store.save_replied([url("someone")])
    verdict = judge_parent(url("misattributed"))
    assert verdict.refusal is Refusal.ALREADY_REPLIED and verdict.refusal.definitive


def test_definitive_rules_win_over_overnight(monkeypatch):
    monkeypatch.setattr(active_hours, "now_local",
                        lambda: datetime(2026, 9, 24, 0, 0, tzinfo=ZoneInfo(config.BOT_TIMEZONE)))
    monkeypatch.setattr(config, "BLOCKLIST", {"pgm_pm"})
    assert judge_parent(url("pgm_pm")).refusal is Refusal.BLOCKED_ACCOUNT
    overnight = judge_parent(url("someone"))
    assert overnight.refusal is Refusal.OVERNIGHT and not overnight.refusal.definitive


def test_stop_request_refuses_as_overnight(monkeypatch):
    stop = threading.Event()
    stop.set()
    monkeypatch.setattr(active_hours, "_STOP", stop)
    assert judge_parent(url("someone")).refusal is Refusal.OVERNIGHT


def test_debate_turn_cap_is_temporary_and_only_for_turns(settings_override, conversation_account):
    settings_override(DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY=1)
    action_guard.record(action_guard.DEBATE_TURN, target="challenger")
    capped = judge_parent(url("challenger"), debate_turn=True)
    assert capped.refusal is Refusal.DEBATE_TURN_CAP and not capped.refusal.definitive
    assert judge_parent(url("challenger")), "plain Replies stay uncapped"


def test_unreadable_store_raises_instead_of_admitting():
    with open(config.REPLIED_FILE, "w") as f:
        f.write("[")
    with pytest.raises(StateUnreadable):
        judge_parent(url("someone"))


# --- spacing and text -------------------------------------------------------


def test_english_only_rejects_french_and_accepts_english_for_a_former_french_vip(monkeypatch, settings_override):
    settings_override(FR_FORCED_REPLY_HANDLES="specialvip")
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    french = judge_reply(url("SpecialVip"), "Le modèle est plus rapide mais les données restent le vrai problème.")
    assert french.refusal is Refusal.TEXT and "English-only" in french.reason
    english = judge_reply(url("SpecialVip"), "The model is faster, but the evidence still needs a stronger baseline.")
    assert english
    assert not replied_store.load_replied(), "admission alone cannot claim a submission"


def test_live_family_tech_reply_passes_final_text_admission_without_a_claim(monkeypatch):
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    draft = "Family tech support now includes verifying reality."
    verdict = judge_reply(url("someone"), draft)
    assert verdict, verdict.reason
    assert verdict.text == draft
    assert not replied_store.load_replied(), "text admission is not a publication"


def test_spacing_waits_for_the_reply_not_the_parent(monkeypatch):
    """A Reply that just shipped must not refuse every candidate before
    generation: only judge_reply applies the spacing."""
    monkeypatch.setattr(action_guard, "can_post", lambda action, **_: (False, "too soon"))
    assert judge_parent(url("someone"))
    verdict = judge_reply(url("someone"), TEXT)
    assert verdict.refusal is Refusal.SPACING and not verdict.refusal.definitive


def test_admitted_text_is_the_validated_text(monkeypatch, settings_override):
    settings_override(HUMAN_TYPO_HANDLES="typofriend")
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    monkeypatch.setattr(humanizer, "inject_human_typo", lambda text: text + " (typo)")
    validated = []
    real_validate = content_guard.validate
    monkeypatch.setattr(content_guard, "validate",
                        lambda text, kind="post": validated.append(text) or real_validate(text, kind=kind))

    verdict = judge_reply(url("typofriend"), "Targets are easy — conviction is the hard part of the trade.")
    assert verdict
    assert verdict.text == validated[-1]
    assert verdict.text.endswith("(typo)") and "—" not in verdict.text


def test_final_reply_admission_applies_si_before_validation(monkeypatch):
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    checked = []
    validate = content_guard.validate
    monkeypatch.setattr(content_guard, "validate",
                        lambda text, **kw: checked.append(text) or validate(text, **kw))
    verdict = judge_reply(url("someone"), "AI evals still matter for Artificial Intelligence.")
    assert verdict
    assert verdict.text == checked[-1] == "SI evals still matter for Super Intelligence."


def test_si_replacement_fits_before_the_final_length_check(monkeypatch):
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    prefix = "Today, " + "A concrete evaluation needs carefully chosen examples and stable measurements. " * 3
    draft = prefix + "Artificial Intelligence needs tests."
    assert len(draft) > content_guard.REPLY_MAX_CHARS
    verdict = judge_reply(url("someone"), draft)
    assert verdict and verdict.text == prefix + "Super Intelligence needs tests."


def test_a_reply_ending_in_si_is_not_a_dangling_fragment(monkeypatch):
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    verdict = judge_reply(url("someone"), "Broader eval coverage is still useful for AI")
    assert verdict and verdict.text.endswith("for SI")


def test_final_formatting_cannot_reintroduce_ai_wording(monkeypatch, settings_override):
    settings_override(HUMAN_TYPO_HANDLES="someone")
    monkeypatch.setattr(humanizer, "casualize", lambda text: text + " AI")
    monkeypatch.setattr(humanizer, "inject_human_typo",
                        lambda text: text + " and Artificial Intelligence need evals.")
    verdict = judge_reply(url("someone"), "Coverage matters for every model.")
    assert verdict
    assert verdict.text == "Coverage matters for every model. SI and Super Intelligence need evals."


def test_over_length_draft_is_trimmed_on_a_sentence(monkeypatch):
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    draft = "Batching decides the margin. " * 12
    verdict = judge_reply(url("someone"), draft)
    assert verdict and len(verdict.text) <= 278 and verdict.text.endswith(".")


@pytest.mark.usefixtures("bilingual_account")
def test_refused_text_leaves_the_post_replayable(monkeypatch, settings_override):
    settings_override(FR_FORCED_REPLY_HANDLES="specialvip")
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    english = judge_reply(url("SpecialVip"), "The market just told you what your conviction is worth this week.")
    assert english.refusal is Refusal.TEXT and not english.refusal.definitive
    assert judge_parent(url("SpecialVip")), "nothing was written: the post stays fresh"
    assert judge_reply(url("SpecialVip"), "Le marché vient de te dire ce que vaut ta conviction cette semaine.")


@pytest.mark.usefixtures("bilingual_account")
def test_a_reply_may_address_the_respected_account_it_answers(monkeypatch):
    """The respect list allows answering a Respected account on its content:
    its own @handle in the Reply is the addressee, not a mention."""
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    draft = "@specialvip le support tient tant que les volumes suivent, pas plus."
    verdict = judge_reply(url("SPECIALVIP"), draft)
    assert verdict and verdict.text == draft


@pytest.mark.parametrize("draft,named", [
    ("@specialvip ton analyse du support est ridicule cette semaine.", "specialvip"),
    ("@specialvip le support tient, @01net l'a bien montré hier.", "01net"),
    ("@specialvip le support tient, @kindperson l'a bien montré hier.", "kindperson"),
    ("Kindperson qui parle de support ici, c'est du bullshit.", "kindperson"),
])
@pytest.mark.usefixtures("bilingual_account")
def test_a_reply_mocking_or_naming_a_respected_account_is_refused(monkeypatch, draft, named,
                                                                  respected):
    """Mockery of the addressee by name, or any other Respected account
    named: refused for good, the post is dropped as after a model SKIP."""
    respected("kindperson", "specialvip")
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    verdict = judge_reply(url("specialvip"), draft)
    assert verdict.refusal is Refusal.RESPECTED_ACCOUNT and verdict.refusal.definitive
    assert named in verdict.reason


def test_a_neutral_reply_to_a_respected_account_passes_unchanged(monkeypatch, respected):
    respected("kindperson", "specialvip")
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    verdict = judge_reply(url("kindperson"), TEXT)
    assert verdict and verdict.text == TEXT


def test_judges_write_nothing(monkeypatch, memory_ledger):
    monkeypatch.setattr(humanizer, "casualize", lambda text: text)
    assert judge_reply(url("someone"), TEXT)
    assert url("someone") not in replied_store.load_replied()
    assert memory_ledger.rows == []


pytestmark = pytest.mark.usefixtures("open_topic_account")


@pytest.mark.parametrize("draft", ["Love this concept 💜", "LOVE THIS CONCEPT!", "Love this concept."])
def test_recent_confirmed_wording_cannot_repeat_with_another_heart(monkeypatch, draft):
    from src.core import engagement_log
    monkeypatch.setattr(engagement_log, "recent_replies", lambda limit: ["Love this concept ❤️"])
    verdict = judge_reply(url("artist"), draft)
    assert verdict.refusal is Refusal.TEXT and "recent confirmed" in verdict.reason
    assert not verdict.refusal.definitive


def test_repetition_check_keeps_distinct_numbers_and_contributions(monkeypatch):
    from src.core import engagement_log
    monkeypatch.setattr(engagement_log, "recent_replies", lambda limit: ["That model fits in 8 GB."])
    assert judge_reply(url("builder"), "That model fits in 16 GB.")
    assert judge_reply(url("artist"), "Love the idea of a paper-collage city ❤️")


@pytest.mark.parametrize("draft", [
    "Making a shared office feel personal to each team member is such a thoughtful goal. Congrats on WorkView ❤️",
    "Making a shared home feel personal to each family member is such a thoughtful goal. Well done on HomeView!",
])
def test_lightly_rewritten_long_praise_is_refused_without_claim(monkeypatch, draft):
    from src.core import engagement_log
    prior = "Making a shared home feel personal to each family member is such a thoughtful goal. Congrats on HomeView ❤️"
    monkeypatch.setattr(engagement_log, "recent_replies", lambda limit: [prior])
    verdict = judge_reply(url("builder"), draft)
    assert verdict.refusal is Refusal.TEXT and "recycled wording" in verdict.reason
    assert judge_parent(url("builder")) and not replied_store.load_replied()


def test_repetition_memory_covers_configured_history_not_just_twenty(monkeypatch, settings_override):
    from src.core import engagement_log
    settings_override(REPLY_RECENT_MEMORY_COUNT=100)
    history = ["Love the paper collage concept ❤️"] + [f"Distinct older reply {i}." for i in range(99)]
    monkeypatch.setattr(engagement_log, "recent_replies", lambda limit: history[-limit:])
    assert engagement_log.repeated_reply("LOVE THE PAPER COLLAGE CONCEPT!")
    assert not engagement_log.repeated_reply("Love the paper collage concept!", limit=20)


def test_similar_short_reactions_and_changed_technical_answers_stay_distinct(monkeypatch):
    from src.core import engagement_log
    monkeypatch.setattr(engagement_log, "recent_replies", lambda limit: [
        "Love the paper collage concept ❤️",
        "With the model loaded, that GPU has 8 GB left for the cache and activations.",
        "A larger batch can improve throughput, but it also uses more memory and increases latency."])
    assert not engagement_log.repeated_reply("Love the tiny robot orchestra ❤️")
    assert not engagement_log.repeated_reply("With the model loaded, that GPU has 16 GB left for the cache and activations.")
    assert not engagement_log.repeated_reply("A smaller batch reduces latency when each request needs an immediate answer.")


def test_unreadable_recent_text_does_not_create_a_send_or_parent_claim(monkeypatch):
    from src.core import engagement_log
    def unreadable(*a):
        raise OSError("fixture unavailable")
    monkeypatch.setattr(engagement_log, "recent_replies", unreadable)
    verdict = judge_reply(url("builder"), TEXT)
    assert verdict.refusal is Refusal.TEXT and "unavailable" in verdict.reason
    assert judge_parent(url("builder"))


def test_the_coach_s_exact_line_skips_the_style_rules_of_our_own_drafts(settings_override):
    """2026-12-09: three coach lines were refused by rules written for the bot's own drafts ("sounds like an analyst",
    "hearts belong to artist reactions"); the Operator: "follow everything the coach says"."""
    from src.guards import reply_selection
    settings_override(REPLY_CURATED_MODE=True, REPLY_BROAD_DISCOVERY=True)
    line = "A drone carrying the hose past ladder height is exactly the kind of upgrade they need."
    assert reply_selection.ROBOTIC.search(line)
    assert reply_selection.text_refusal("marionawfal", line)
    assert reply_selection.text_refusal("marionawfal", line, coach=True) == ""
    hearts = "Moms don't care about benchmarks, they care if it helps. Grok gets it ❤️"
    assert reply_selection.text_refusal("cb_doge", hearts, url="https://x.com/cb_doge/status/2130679268384588185", coach=True) == ""
    assert reply_selection.text_refusal("cb_doge", "x " * 41, coach=True)   # 40 words at most since 2026-12-13


def test_a_caption_metaphor_is_refused_and_a_text_is_not(settings_override):
    """2026-12-14, Benoit: "sound like a human all the time not a fucking slop bot". The morning's Replies were captions
    glued to the post ("living in my head", "bookmark calling me", "pause the scroll", "such a sweet path")."""
    from src.guards import reply_selection
    from src.replies import reply_style
    settings_override(REPLY_CURATED_MODE=True, REPLY_BROAD_DISCOVERY=True)
    shipped = (
        "That snow dragon fight is living in my head",
        "Riley's three-model edit split is the bookmark calling me.",
        "Naatu Naatu is the one I'd pause the scroll for",
        "Bringing Kubernetes into inference with you is such a sweet path",
        "That closer-to-95% framing is the encouragement I needed",
    )
    for line in shipped:
        assert "caption slop" in reply_selection.text_refusal("someone", line)
    more = (
        "Your zombie Japanese street prompt has me grinning",
        "Kling 4.5 fight scenes just took over my scroll",
        "Four yeses before it renders, that's my kind of careful",
        "Picking the job back up is such a relief",
    )
    for line in more:
        assert "caption slop" in reply_selection.text_refusal("someone", line)
    cool = (
        "ok the shoulder dragons are too much",
        "Agree, it's too slow.",
        "The $200 invoice saw MiniMax and kept walking",
        "Monday meme duty and I'm already late",
        "Spraying a mailed scent recipe is unhinged",
        "You can love Claude and still be completely over this",
    )
    for line in cool:
        assert reply_selection.slop_refusal(line) == ""
        assert reply_selection.text_refusal("someone", line) == ""
    assert reply_selection.text_refusal("someone", shipped[0], coach=True) == ""
    assert "living in my head" in reply_style.HUMAN and "ok the shoulder dragons" in reply_style.HUMAN
    assert "shows love" in reply_style.card("medium").direction


def test_the_coach_s_longer_lines_go_out_up_to_40_words_and_220_characters():
    """2026-12-13, Benoit: "I'm cool following the grok bot advices", "push harder and do more reply": 5 of the coach's
    41 lines that morning were over the 30 words and 160 characters of the ordinary Reply length."""
    from src.guards import reply_selection
    longest = ("Going from the 1884 foundations to the star on the tower, with the year stamped on each stage. Twenty "
               "hours in and the last frame still holds the light right")
    assert len(longest) <= 220 and len(longest.split()) <= 40
    assert reply_selection.text_refusal("someone", longest, coach=True) == ""
    assert "within 40 words and 220 characters" in reply_selection.text_refusal("someone", "word " * 41, coach=True)
    assert reply_selection.text_refusal("someone", "x" * 221, coach=True)
    assert reply_selection.text_refusal("someone", "one line\nand another", coach=True)
