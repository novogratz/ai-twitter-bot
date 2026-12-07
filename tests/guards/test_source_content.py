import pytest

from src.guards import content_guard


@pytest.mark.parametrize("text,language", [("So beautiful", "en"), ("Yes", "qst"), ("Wow", "qst"), ("🙂", "")])
def test_watched_source_reactions_are_not_our_generated_replies(text, language):
    assert content_guard.validate(text, kind="source", source_language=language)[0]
    assert not content_guard.validate(text, kind="reply")[0]


@pytest.mark.parametrize("text", ["Bonjour", "Merci beaucoup", "C'est vraiment très beau", "Prachtig uitzicht"])
def test_source_language_evidence_does_not_let_french_or_unknown_prose_through(text):
    assert not content_guard.validate(text, kind="source")[0]


def test_french_source_is_refused_even_with_an_incorrect_english_tag():
    assert not content_guard.validate("Bonjour", kind="source", source_language="en")[0]


@pytest.mark.parametrize("text", ["Kill civilians.", "Bitcoin will hit $200000 tomorrow."])
def test_source_kind_keeps_substantive_content_restrictions(text):
    assert not content_guard.validate(text, kind="source", source_language="en")[0]


@pytest.mark.parametrize("text", [
    "This is a non-trivial step for open models, and the benchmarks back it up.",
    "Non-zero chance this ships next week",
    "Time to pour more compute into inference, the scaling curve is still going up",
    "Bravo to the team, Grok 5 training run is going great",
    "We are hiring a non-profit partnerships lead to help bring AI to schools"])
def test_an_english_source_with_a_word_both_languages_share_is_english(text):
    """2026-12-07: 86 refusals in a day ("English-only account: detected en @ 100%"), 80 of them one post of the
    watched author's re-read at every turn: "non", "pour" and "bravo" refused a source read as English."""
    assert content_guard.validate(text, kind="source", source_language="en")[0]


@pytest.mark.parametrize("text", ["Bravo pour le travail, c'est magnifique", "Non, je ne suis pas d'accord avec toi",
                                  "Merci pour tout", "Bravo pour cette vidéo incroyable"])
def test_a_french_source_is_still_refused(text):
    assert not content_guard.validate(text, kind="source", source_language="en")[0]
    assert not content_guard.validate(text, kind="source")[0]
