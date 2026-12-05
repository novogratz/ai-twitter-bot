"""Style cards for ordinary Replies: real variety in length and tone, never a phrase bank.

Operator, 2026-12-04: "vary diversify responses between long responses, short ones with
emoticons, medium ones, smart ones, sharp ones, funny ones, be like a real human person
that everyone like and is funny and nice and sweet". Before this, every ordinary Reply was
one short line, most of them closed by the same blue heart or thumbs up.

One card per ordinary (non-watched) draft: a weighted mix the source lane tilts, never
the same card twice in a row, gently pulled back toward the target mix over this
process's recent picks. A card is a drafting direction, not a quota: the post's intent
still decides, and final admission still judges length, hearts, repetition and language.
The picks live in memory only; a restart starts a fresh rotation.
"""
import random
import re
import threading
from collections import Counter, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Card:
    name: str
    weight: int  # share of the target mix, in percent
    emoji: str  # "one", "optional" or "none"
    direction: str


CARDS = (
    Card("tiny", 18, "one",
         "TINY: three to seven words plus exactly one emoji that fits the mood. A natural English "
         "phrase built on everyday words (this, that's, it's, is, my, the, so), never a lone "
         "adjective or a bare emoji."),
    Card("short", 18, "optional",
         "SHORT: one punchy line of five to fourteen words, specific to this post."),
    Card("medium", 18, "optional",
         "MEDIUM, WARM: one or two sentences, fifteen to thirty words. Talk to them like a friend "
         "who gets it: nice, sweet and specific, no filler."),
    Card("funny", 16, "optional",
         "FUNNY: one or two lines with a light joke, playful exaggeration or friendly tease that "
         "builds on THIS post. Everyday words, no obscure reference; the person is in on the joke."),
    Card("sharp", 12, "none",
         "SHARP: a confident take with a reason, one or two sentences of twelve to thirty-five "
         "words. Agree or push back with substance; no hedging, no lecture."),
    Card("smart", 12, "none",
         "SMART, LONGER: two or three sentences, thirty to forty-five words and at most 260 "
         "characters. One real insight, implication or 'what this unlocks' that people would "
         "want to save. No list, no lesson, no recap of their post."),
    Card("question", 6, "none",
         "QUESTION: one curious, specific question about a detail they mentioned, eight to twenty "
         "words. If nothing in the post invites a real question, write a short warm reaction instead."),
)
NAMES = tuple(card.name for card in CARDS)
_BY_NAME = {card.name: card for card in CARDS}

# A help request needs an answer; art and wins invite warmth and play.
_LANE_TILT = {
    "technical": {"tiny": 0.2, "short": 1.0, "medium": 1.5, "funny": 0.4, "sharp": 1.5, "smart": 2.5, "question": 1.0},
    "artist": {"tiny": 1.6, "short": 1.0, "medium": 1.4, "funny": 1.3, "sharp": 0.4, "smart": 0.5, "question": 0.6},
}

# Suggestions by mood, never a rotation. Hearts come only through the heart rule.
_PALETTES = {
    "tiny": "😂🤣😭🔥👀🙌✨🚀😅🤯🫡🥹😍💯",
    "short": "🔥👀🙌✨🚀🤯💯😅",
    "medium": "🥹😍✨🙌🫶🚀",
    "funny": "😂🤣😭💀😅",
    "sharp": "💯👀🫡",
    "smart": "👀🤯✨",
    "question": "👀🤔",
}
# A wide match for emoji plus the ASCII faces the account used to lean on.
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿]|(?<!\\w)[:;]-?[)(dDpP](?!\\w)")
_RECENT_PICKS = 40
_lock = threading.Lock()
_recent = deque(maxlen=_RECENT_PICKS)
_random = random.Random()


def reset() -> None:
    """Forget this process's picks (tests, or a deliberate fresh rotation)."""
    with _lock:
        _recent.clear()


def recent_picks() -> list:
    with _lock:
        return list(_recent)


def _weights(lane: str, exclude: set) -> dict:
    tilt = _LANE_TILT.get(lane, {})
    picks = list(_recent)
    counts = Counter(picks)
    total = sum(card.weight for card in CARDS)
    weights = {}
    for card in CARDS:
        if card.name in exclude:
            continue
        weight = card.weight * tilt.get(card.name, 1.0)
        if len(picks) >= 10:
            # Pull a drifting mix back toward the target, within bounds.
            observed = counts[card.name] / len(picks)
            weight *= min(2.0, max(0.5, ((card.weight / total) / max(observed, 0.02)) ** 0.5))
        weights[card.name] = weight
    return weights


def pick(lane: str = "share", *, exclude=()) -> Card:
    """One card for this draft; never the previous pick, nor any card in `exclude`."""
    with _lock:
        banned = set(exclude)
        if _recent:
            banned.add(_recent[-1])
        weights = _weights(lane, banned) or _weights(lane, set(exclude)) or _weights(lane, set())
        names = list(weights)
        name = _random.choices(names, weights=[weights[n] for n in names])[0]
        _recent.append(name)
        return _BY_NAME[name]


def card(name: str) -> Card:
    return _BY_NAME[name]


def recent_emoji(texts) -> list:
    """Emoji and ASCII faces of these texts, most used first."""
    found = Counter()
    for text in texts:
        for match in EMOJI.findall((text or "").replace("️", "")):
            found[match] += 1
    return [mark for mark, _ in found.most_common()]


def styled(fields: dict, url: str, *, exclude=()) -> dict:
    """`fields` (reply_selection.draft_fields) with this draft's card, for an ordinary
    broad draft; a watched author's draft keeps his own register and gets none."""
    from ..core import account, engagement_log
    from ..guards import reply_selection
    if not reply_selection.broad() or account.watched_url(url):
        return fields
    chosen = pick(fields.get("lane") or "share", exclude=exclude)
    avoid = recent_emoji(engagement_log.recent_replies(10))
    if not reply_selection.thumbs_allowed() and "👍" not in avoid:
        avoid.append("👍")
    return {**fields, "style": chosen.name, "style_card": render(chosen, avoid=avoid)}


def render(chosen: Card, *, avoid=(), heart_note: str = "") -> str:
    """The prompt block for `chosen`; `avoid` lists recently used emoji."""
    avoided = set(avoid)
    palette = [mark for mark in _PALETTES[chosen.name] if mark not in avoided]
    if chosen.emoji == "one":
        emoji = "Exactly one emoji, at the end or where it lands naturally"
    elif chosen.emoji == "optional":
        emoji = "Optional: at most one emoji, only when it adds feeling; plain text is just as good"
    else:
        emoji = "No emoji unless one is truly natural here"
    if palette and chosen.emoji != "none":
        emoji += ", for example " + " ".join(palette[:6])
    if heart_note and chosen.emoji != "none":
        emoji += ". " + heart_note.rstrip(".")
    lines = [
        "STYLE FOR THIS REPLY (you vary like a real person; the post's intent still decides): "
        + chosen.direction,
        "Emoji: " + emoji + ".",
    ]
    if avoided:
        lines.append("Do not use " + " ".join(sorted(avoided)) + ": your last replies already used them.")
    lines.append("If this style truly does not fit the post (a real help request needs a real answer, a sad "
                 "post needs kindness), use the closest length and tone that fits instead; never SKIP just "
                 "because of the style.")
    return "\n".join(lines)
