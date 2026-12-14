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


# Operator, 2026-12-04, after the first live hour: "replies are too robotics not enough human and
# are too long". Short and casual leads; the longer, insightful card is rare and still short.
# Operator, 2026-12-05, in the lab group: "1. Reply with substance. Add something to the conversation instead
# of leaving one-word comments. 2. Ask better questions ... that invite personal experiences and opinions ...
# 3. Be consistent with your community". Every card adds something.
# 2026-12-10, 09:00, the Operator: "reply more per day and sound more human, make the responses shorter and funnier,
# and responses need to show love to the other people". Short, funny and loving lead; the analysis cards are rare.
# 2026-12-12, 15:29, Benoit in the lab group: "Make every reply specific — Reference something concrete from the
# video/post (a detail, line, visual, or reaction only that content would prompt). Generic "love this / fire /
# banger" style replies get filtered more easily", "Vary the language hard — Different openings, lengths, and
# structures". No card asks for an emoji any more, and every card names one concrete thing of THIS post (`SPECIFIC`).
# 2026-12-14, Benoit: "sound like a human", then "be cool" and "update them yourself so it sounds cool".
# The replies that landed that morning were dry and specific ("The $200 invoice saw MiniMax and kept walking",
# "Monday meme duty and I'm already late"). The ones that didn't were captions ("living in my head",
# "has me grinning", "took over my scroll"). Cool, on their side, never syrup.
CARDS = (
    Card("tiny", 22, "optional",
         "QUICK: one casual line of five to ten words about one concrete thing in THIS post, like a text. "
         "Cool and easy. Never a lone adjective or a bare emoji."),
    Card("short", 22, "optional",
         "SHORT: one line, five to twelve words, about one thing only this post has. Direct, a little warm, "
         "the way someone who is good on here actually writes."),
    Card("funny", 26, "optional",
         "FUNNY: one short line, at most twelve words, with a light joke or a friendly tease about THIS post. "
         "Dry beats loud. Laugh with them, never at them."),
    Card("medium", 18, "optional",
         "LOVE: one sentence, at most fourteen words, that shows love by being on their side about one specific "
         "thing they did. Hype the work. No syrup, no 'sweet', no 'I'm obsessed'."),
    Card("sharp", 3, "none",
         "SHARP: one straight opinion, at most twelve words. No essay and no 'the real story'."),
    Card("smart", 3, "none",
         "SMART: one short sentence, at most eighteen words, with one real point said like a person, not a thread."),
    Card("question", 6, "none",
         "QUESTION: one real question, at most twelve words, about something they actually posted. "
         "If nothing invites a question, write a short cool reaction instead."),
)
NAMES = tuple(card.name for card in CARDS)
_BY_NAME = {card.name: card for card in CARDS}

# A help request needs an answer; art and wins invite warmth and play.
_LANE_TILT = {
    "technical": {"tiny": 0.4, "short": 1.2, "medium": 1.2, "funny": 0.6, "sharp": 1.6, "smart": 3.0, "question": 2.0},
    "artist": {"tiny": 1.5, "short": 1.0, "medium": 1.3, "funny": 1.2, "sharp": 0.3, "smart": 0.3, "question": 0.5},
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


SPECIFIC = ("BE SPECIFIC: react to one concrete thing only THIS post has (a detail, a line they wrote, something in the "
            "picture or the clip, a number) so the reply could not sit under any other post. Say it the way you would "
            "text it, cool and plain. Never generic praise: no \"love this\", \"fire\", \"banger\", \"so good\", "
            "\"amazing\", \"W\". Start differently from your last replies and change the length and the shape "
            "(a joke, a question, a reaction, an opinion).")

HUMAN = ("SOUND COOL: the reply you would actually send. Short, specific, a little funny or warm. "
         "A caption is not a reply. Cool lines that already landed: \"The $200 invoice saw MiniMax and kept walking\", "
         "\"Monday meme duty and I'm already late\", \"Spraying a mailed scent recipe is unhinged\", "
         "\"You can love Claude and still be completely over this\". "
         "Never these: \"living in my head\", \"bookmark calling me\", \"pause the scroll\", "
         "\"such a sweet path\", \"the encouragement I needed\", \"the one I'd\", \"has me grinning\", "
         "\"has me dizzy\", \"took over my scroll\", \"my kind of\", \"such a relief\", \"hits different\", "
         "\"understood the assignment\", \"main character energy\". "
         "\"ok the shoulder dragons are too much\" is a text. \"Those shoulder dragons are gonna tip the crystal "
         "cauldron\" is a caption. Agree, tease, or name one feeling in ordinary words. Do not perform how the post "
         "made you feel, and do not open with That or Those plus a metaphor. "
         "Contractions and fragments are good. \"ok\", \"wait\", \"lol\" or \"honestly\" is fine now and then, "
         "never the same one twice in a row. "
         "Never sound like an analyst, a press release, LinkedIn or a teacher: no \"X is the headline, but\", "
         "\"is what makes\", \"is exactly the kind of\", \"is a great reminder\", \"turns X into Y\", "
         "\"the real story\", \"the part that\", \"which is new for\", no summary of their post and no explaining "
         "why it matters. Never restate what they said. Shorter is better.")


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
        SPECIFIC,
        HUMAN,
    ]
    if avoided:
        lines.append("Do not use " + " ".join(sorted(avoided)) + ": your last replies already used them.")
    lines.append("If this style truly does not fit the post (a real help request needs a real answer, a sad "
                 "post needs kindness), use the closest length and tone that fits instead; never SKIP just "
                 "because of the style.")
    return "\n".join(lines)


# Operator, 2026-12-05: "For replies sometimes reply with a GIF, like maybe 30% of the time". The GIF
# follows the Reply's own mood; the draw is stable per status, so a retried Reply keeps its choice.
_GIF_MOODS = (
    (re.compile(r"😂|🤣|💀|\blol\b|\blmao\b|\bhaha", re.I), ("laughing", "dying laughing", "lol")),
    (re.compile(r"🤯|\bwild\b|\binsane\b|\bcrazy\b|\bno way\b", re.I), ("mind blown", "shocked", "wow")),
    (re.compile(r"🔥|🚀|\blet'?s go\b|\bhuge\b|\bbanger\b", re.I), ("lets go", "fire", "hype")),
    (re.compile(r"❤️|💙|🩷|😍|\blove\b|\bcute\b|\bbeautiful\b", re.I), ("love it", "heart eyes", "so cute")),
    (re.compile(r"👀|\bhmm\b|\bcurious\b|\?\s*$", re.I), ("eyes", "thinking", "interesting")),
    (re.compile(r"👏|\bcongrats\b|\bwell done\b|\bnailed\b|\bimpressive\b", re.I), ("applause", "slow clap", "nailed it")),
    (re.compile(r"\bfacts\b|\bexactly\b|\bagree\b|\btrue\b|💯", re.I), ("exactly", "facts", "nodding")),
)


def gif_for(url: str, reply: str) -> str:
    """A GIF search for this Reply, or "" (most Replies, and every one the share does not draw)."""
    import zlib
    from ..core import settings
    from ..x import x_urls
    share = settings.get("REPLY_GIF_SHARE")
    sid = x_urls.status_id(x_urls.canonical_status_url(url) or "") or url
    if not share or (zlib.crc32(f"gif:{sid}".encode()) % 1000) / 1000 >= share:
        return ""
    for pattern, queries in _GIF_MOODS:
        if pattern.search(reply or ""):
            return queries[zlib.crc32(sid.encode()) % len(queries)]
    return ("this is fine", "nice", "yes", "big mood")[zlib.crc32(sid.encode()) % 4]
