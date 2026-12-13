"""Content validation layer (2026-06-02 pivot).

Gates on every generated draft before it can publish, among them:

  1. NO short-term price targets. A draft that pairs a price / multiplier with
     a near-term timeframe ("$RKLB to $40 next week", "objectif 50€ d'ici
     vendredi", "x2 ce mois-ci") is rejected. Theses must be multi-year and
     reasoned (setup / catalyst / risk / asymmetry), never price-and-date.

  2. LANGUAGE. An English-only Account applies its policy to every surface.
     Otherwise Originals use CONTENT_LANG_PRIMARY and Replies follow their
     configured parent-language rules.

Usage:
    ok, reason = content_guard.validate(text, kind="original")
"""
import re
from typing import Tuple

from ..core import account, config, reply_language, settings
from ..core.state_errors import StateUnreadable

# X composer limit for replies; Reply admission trims to it.
REPLY_MAX_CHARS = 278

# --- near-duplicate detection (no posting the same story twice) -----------
# The LLM kept re-posting the same news in slightly different words (e.g. 4
# Microsoft/OpenAI/quantum variants). URL dedup missed it because the wording
# (and sometimes the article URL) differed.
#
# v2 (2026-06-05): word-set Jaccard alone missed "same thesis, different
# words" — e.g. "Everyone watches GPU supply. The real bottleneck is the
# power bill" posted twice 1h apart scored ~0.23 Jaccard (< the 0.5 gate).
# Now FOUR signals, any one of which flags a duplicate:
#   1. Jaccard on stemmed content words      >= DUP_JACCARD_THRESHOLD (0.45)
#   2. Containment (∩ / smaller set)         >= DUP_CONTAINMENT_THRESHOLD (0.6)
#   3. Shared distinctive bigrams            >= DUP_SHARED_BIGRAMS (3)
#      ("real bottleneck", "power bill"… — phrase-level reuse)
#   4. Same-story window: shared named entity (Anthropic, $TAO, AGI…) AND
#      >= DUP_TOPIC_SHARED_WORDS stemmed content words in common with a post
#      from the last DUP_TOPIC_WINDOW_HOURS — catches "Anthropic raise"
#      covered 3× in one morning under different angles.

_RECENT_NORM: list = []          # in-memory profiles of this run's posts
# Text-similarity signals (jaccard/containment/bigrams) only apply to posts
# from the last DUP_TEXT_WINDOW_HOURS — the account legitimately revisits its
# core topics (datacenter power, BTC ETFs…) week after week; a 7-day-old post
# sharing 3 content bigrams is topic continuity, not duplication (false-positive fix
# 2026-06-05 — two fresh Decodes were blocked against week-old posts).

# Generic words that must never count as "shared content" between two posts
# (EN + FR). Market/tech words (gpu, valuation, datacenter…) deliberately
# stay IN — they are the content.
_DUP_STOPWORDS = {
    # EN function/filler
    "about", "after", "again", "against", "ahead", "along", "also", "always",
    "another", "anyone", "around", "because", "been", "before", "behind",
    "being", "between", "both", "cannot", "could", "does", "doesn", "dont",
    "down", "during", "else", "even", "ever", "every", "everyone", "everything",
    "exactly", "finally", "first", "found", "from", "going", "gonna", "have",
    "having", "here", "into", "isnt", "just", "keep", "know", "last", "like",
    "look", "made", "make", "many", "maybe", "mean", "more", "most", "much",
    "need", "never", "next", "nobody", "nothing", "only", "other", "over",
    "people", "real", "really", "right", "same", "should", "since", "some",
    "something", "still", "such", "than", "that", "their", "them", "then",
    "there", "these", "they", "thing", "think", "this", "those", "through",
    "time", "today", "tonight", "until", "very", "want", "watch", "watches",
    "well", "were", "what", "when", "where", "which", "while", "wont", "would",
    "your", "youre", "will", "with", "without", "yesterday",
    # own header/series scaffolding — never content, never an "entity"
    "decode", "daily", "weekly", "monthly", "quotidien", "hebdo",
    "hebdomadaire", "mensuel", "décode",
    # niche-universal terms: present in nearly every post of this account, so
    # they carry zero dedup signal and must never count as a shared entity
    "ai", "ia",
    # FR function/filler
    "alors", "aussi", "autre", "avant", "avec", "bien", "cest", "cette",
    "celui", "chaque", "comme", "dans", "deja", "déjà", "depuis", "donc",
    "encore", "entre", "etre", "être", "faire", "fait", "jamais", "leur",
    "maintenant", "mais", "meme", "même", "moins", "notre", "nous", "plus",
    "pour", "quand", "quelque", "rien", "sans", "sont", "sous", "tout",
    "toute", "tous", "trop", "vous", "votre", "voila", "voilà",
}


def _stem(w: str) -> str:
    """Crude EN suffix strip so raises/raised/raising collide on 'rais'."""
    for suf in ("ing", "ed", "es", "s"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def _dedup_clean(text: str) -> str:
    t = (text or "").lower()
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"\[pattern:[^\]]*\]", " ", t)
    t = re.sub(r"#\w+", " ", t)
    t = re.sub(r"@\w+", " ", t)
    # drop the recurring header scaffolding so two different stories under the
    # same "Le Décode #N — IA" / "The Decode Daily #N. AI" header aren't seen
    # as similar on the header alone (EN header added 2026-06-05 after two
    # fresh Decodes were false-positive blocked on shared header bigrams).
    t = re.sub(r"(?:le d[eé]code|the decode)[^\n]*", " ", t)
    return re.sub(r"[^\w\s]", " ", t)


def _content_tokens(text: str) -> list:
    """Ordered, stemmed, stopword-free content words of a draft."""
    toks = []
    for w in _dedup_clean(text).split():
        if len(w) <= 3 or w in _DUP_STOPWORDS:
            continue
        sw = _stem(w)
        if len(sw) >= 3:
            toks.append(sw)
    return toks


def _entities(text: str) -> set:
    """Salient named things: $TICKERS, ALLCAPS acronyms (TAO, AGI, GPU),
    Capitalized proper-ish nouns (Anthropic, Nvidia). Lowercased + stemmed."""
    body = re.sub(r"https?://\S+", " ", text or "")
    ents = set()
    for m in re.finditer(r"\$[A-Za-z]{2,8}\b", body):
        ents.add(m.group(0)[1:].lower())
    for m in re.finditer(r"\b[A-Z]{2,8}\b", body):
        w = m.group(0).lower()
        if w not in _DUP_STOPWORDS:
            ents.add(w)
    for m in re.finditer(r"\b[A-Z][a-z][\w&.\-]{2,}\b", body):
        w = m.group(0).lower()
        if w not in _DUP_STOPWORDS and len(w) > 3:
            ents.add(_stem(w))
    return ents


def _dup_profile(text: str, age_hours: float = 0.0) -> dict:
    toks = _content_tokens(text)
    return {
        "words": set(toks),
        "bigrams": {f"{a} {b}" for a, b in zip(toks, toks[1:])},
        "entities": _entities(text),
        # Normalized full text — catches exact/near-exact rehash of SHORT
        # stopword-heavy posts (therapist one-liners) that fall under the
        # min-content-words guard below.
        "norm": " ".join(_dedup_clean(text).split()),
        "age_h": age_hours,
    }


def _recent_profiles(limit: int = 40) -> list:
    from datetime import datetime
    from ..core.history import load_history
    profiles = list(_RECENT_NORM[-limit:])
    now = datetime.now()
    for entry in load_history()[-limit:]:
        if not isinstance(entry, dict):
            continue
        age_h = 9999.0
        try:
            age_h = (now - datetime.fromisoformat(entry.get("timestamp", ""))).total_seconds() / 3600.0
        except (TypeError, ValueError):
            pass
        p = _dup_profile(entry.get("text", ""), age_hours=age_h)
        if p["words"]:
            profiles.append(p)
    return profiles


def is_duplicate(text: str, *, frame: tuple = ()) -> bool:
    """True if `text` is a near-duplicate (or same-story rehash) of a
    recently posted original. See the v2 signal list above.

    `frame`: phrases every post of a series repeats (a face swap's "(Donald Trump version)" tag, the
    name in it, its credit line). The exact-text check reads the whole text; the similarity checks read
    it without them. 2026-12-06: on its frame alone an 8/10 Trump face swap was a "near-duplicate" of
    the previous day's Trump swap and was refused 142 times overnight."""
    jaccard = settings.get("DUP_JACCARD_THRESHOLD")
    containment = settings.get("DUP_CONTAINMENT_THRESHOLD")
    shared_bigrams = settings.get("DUP_SHARED_BIGRAMS")
    text_window_h = settings.get("DUP_TEXT_WINDOW_HOURS")
    topic_window_h = settings.get("DUP_TOPIC_WINDOW_HOURS")
    topic_shared_words = settings.get("DUP_TOPIC_SHARED_WORDS")
    p = _dup_profile(text)
    # Exact normalized-text rehash is always a duplicate, even for short
    # stopword-heavy one-liners that the content-word signals can't profile.
    if p["norm"]:
        for prev in _recent_profiles():
            if prev.get("norm") and prev["norm"] == p["norm"]:
                return True
    if frame:
        own = text
        for phrase in sorted({str(f) for f in frame if f}, key=len, reverse=True):
            own = re.sub(rf"(?<!\w){re.escape(phrase)}(?!\w)", " ", own, flags=re.I)
        p = _dup_profile(own)
    ws = p["words"]
    if len(ws) < 4:
        return False
    for prev in _recent_profiles():
        pw = prev["words"]
        if not pw:
            continue
        inter = len(ws & pw)
        union = len(ws | pw)
        age_h = prev.get("age_h", 9999.0)
        if age_h <= text_window_h:
            if union and (inter / union) >= jaccard:
                return True
            if (inter / max(1, min(len(ws), len(pw)))) >= containment:
                return True
            if len(p["bigrams"] & prev["bigrams"]) >= shared_bigrams:
                return True
        if (
            age_h <= topic_window_h
            and (p["entities"] & prev["entities"])
            and inter >= topic_shared_words
        ):
            return True
    return False


def note_posted(text: str) -> None:
    """Record a just-posted original so the next post can dedup against it
    immediately (survives within the process run; tweet_history covers restarts)."""
    p = _dup_profile(text)
    if p["words"]:
        _RECENT_NORM.append(p)
        if len(_RECENT_NORM) > 60:
            del _RECENT_NORM[:-60]

# --- price + near-term timeframe detection -------------------------------

# A "price-ish" token: $40, 40$, 50€, €50, 40 USD, 1.2M, 800k, +30%, x2, 2x,
# "objectif 50", "price target 40", "cours cible".
_PRICE_RE = re.compile(
    r"(?:[$€£]\s?\d[\d.,]*"
    r"|\d[\d.,]*\s?(?:\$|€|£|usd|eur|k|m|md|mds|bn|b)\b"
    r"|\d[\d.,]*\s?%"
    r"|\b[x×]\s?\d+(?:[.,]\d+)?\b|\b\d+(?:[.,]\d+)?\s?[x×]\b"
    r"|\bobjectif\s+(?:de\s+)?\d"
    r"|\bcours\s+cible\b|\bprice\s+target\b|\bPT\s*[:=]?\s*[$€]?\d"
    r"|\btarget\s+(?:of\s+)?[$€]?\d)",
    re.IGNORECASE,
)

# Near-term timeframe markers (FR + EN). Deliberately short windows only —
# "multi-year", "2030", "d'ici 2030", "long terme" are FINE.
_NEAR_TERM_RE = re.compile(
    r"(?:"
    r"\btoday\b|\btonight\b|\btomorrow\b|\bthis\s+(?:week|month|morning|afternoon|evening)\b"
    r"|\bnext\s+(?:week|month|few\s+days|couple\s+of\s+days)\b"
    r"|\bby\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|tonight|tomorrow|end\s+of\s+(?:the\s+)?(?:week|month|day))\b"
    r"|\bin\s+(?:the\s+next\s+)?\d+\s+(?:hours?|days?|weeks?)\b"
    r"|\bwithin\s+(?:the\s+)?\d*\s*(?:hours?|days?|weeks?)\b"
    r"|\baujourd'?hui\b|\bce\s+soir\b|\bdemain\b|\baprès[- ]demain\b"
    r"|\bcette\s+semaine\b|\bce\s+mois(?:-ci)?\b|\ben\s+ce\s+moment\b"
    r"|\bsemaine\s+prochaine\b|\bla\s+semaine\s+prochaine\b|\bmois\s+prochain\b"
    r"|\bd'ici\s+(?:lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche|ce\s+soir|demain|la\s+fin\s+de\s+(?:la\s+)?(?:semaine|journée)|la\s+fin\s+du\s+mois|quelques?\s+(?:jours|semaines)|\d+\s+(?:heures?|jours?|semaines?))\b"
    r"|\bavant\s+(?:lundi|mardi|mercredi|jeudi|vendredi|la\s+fin\s+de\s+(?:la\s+)?(?:semaine|journée|mois))\b"
    r"|\bdans\s+(?:les\s+)?(?:\d+\s+)?(?:heures?|jours?|prochains?\s+jours?)\b"
    r")",
    re.IGNORECASE,
)


def has_near_term_price_target(text: str) -> bool:
    """True only when a price/multiplier sits CLOSE TO a near-term timeframe —
    a real 'X to $Y by Friday' prediction — not merely both present somewhere
    in the post.

    Bug 2026-06-04: the loose any-price AND any-timeframe check was a false
    positive on normal news ('$75B IPO ... this year', 'raised $40M ... today')
    and was silently SKIPPING most posts at the chokepoint — the #1 reason post
    volume cratered. Now we require them within PROXIMITY_CHARS of each other.
    """
    t = text or ""
    PROXIMITY_CHARS = 40
    price_pos = [m.start() for m in _PRICE_RE.finditer(t)]
    if not price_pos:
        return False
    near_pos = [m.start() for m in _NEAR_TERM_RE.finditer(t)]
    if not near_pos:
        return False
    return any(abs(p - n) <= PROXIMITY_CHARS for p in price_pos for n in near_pos)


# --- language detection ---------------------------------------------------

_FR_MARKERS = (
    " le ", " la ", " les ", " des ", " une ", " un ", " du ", " de ", " et ",
    " est ", " sont ", " pour ", " avec ", " sur ", " dans ", " qui ", " que ",
    " pas ", " plus ", " mais ", " ça ", " c'est", " d'", " l'", " qu'", " au ",
    " aux ", " ce ", " cette ", " son ", " ses ", " leur ", " on ", " vous ",
    " marché", " bourse", " entreprise", " croissance", " année", " déjà ",
)
_EN_MARKERS = (
    " the ", " and ", " is ", " are ", " of ", " to ", " for ", " with ", " from ",
    " this ", " that ", " these ", " their ", " you ", " your ", " it's ",
    " they ", " we ", " will ", " just ", " market", " growth", " company ",
    " here ", " there ", " about ", " than ", " because ",
    " my ", " our ", " i ", " can ", " could ", " would ", " should ", " might ", " must ",
    " has ", " have ", " does ", " did ", " how ", " why ", " what ", " which ",
    " without ", " through ", " into ", " across ", " between ", " before ", " after ",
    " when ", " where ", " while ", " then ",
    " i'm ", " you're ", " we're ", " they're ", " i've ", " you've ", " we've ", " they've ",
    " i'd ", " you'd ", " we'd ", " they'd ", " i'll ", " you'll ", " we'll ", " they'll ",
    " isn't ", " aren't ", " wasn't ", " weren't ", " don't ", " doesn't ", " didn't ",
    " can't ", " couldn't ", " won't ", " wouldn't ", " shouldn't ",
    " hasn't ", " haven't ", " hadn't ", " that's ", " there's ", " let's ",
)
_FR_ACCENTS_RE = re.compile(r"[àâçéèêëîïôûùüÿœæ]")
# A capitalised name particle before a capitalised name ("De Niro", "Des Moines", "Van Gogh"): part of the name,
# never language evidence (2026-12-12: the coach's "De Niro hosting SNL tonight, the cold open basically writes
# itself" read French at 50%). "Le" and "La" still count: far more often French articles than name particles.
_NAME_PARTICLE = re.compile(r"\b(?:De|Des|Du|Da|Di|Del|Van|Von|Der)\s+(?=[A-Z][a-z])")
# These faces are punctuation, never language evidence or substantive words.
_ASCII_FACE = re.compile(r"(?<!\w)[:;]-?[)dDpP](?!\w)")

# Short English reactions often have no function-word markers. This narrow
# fallback applies only to Replies of at most 80 characters, never Originals.
_SHORT_ENGLISH_CUES = re.compile(
    r"\b(?:my|mine|your|yours|that's|it's|i'm|i'd|i'll|isn't|doesn't|can't|won't|"
    r"less|more|still|finally|worth|wait|love|lovely|please|thanks|ouch|yep|nope|"
    r"tiny|cheap|cheaper|expensive|faster|slower|slow|boring|wins|hurts|hurt|works|working|"
    r"nicely|quietly|neatly|honestly|exactly|saved|saving|belongs|beats|"
    r"beautifully|delightfully|well|done|fair|enough|fewer|empty|tricks|"
    r"required|without|better|worse|good|neat|pay|rent|checking|shipped|such|sounds|"
    r"happy|congrats|congratulations|deserve|deserves|give|keep|keeps|insists|building|fake|only|sound|unexpected|quite|makes|video|verifying|crew|hours)\b", re.IGNORECASE)
_FRENCH_REPLY_CUES = re.compile(
    r"\b(?:bonjour|merci|oui|non|mais|avec|pour|très|tres|c'est|j'aime|"
    r"vraiment|beaucoup|toujours|jamais|bravo)\b", re.IGNORECASE)
# Strong French cues still refuse mixed prose even when an English contraction
# is recognized. Shared English words (pour, bravo, non- prefixes) are not proof.
_UNAMBIGUOUS_FRENCH_CUES = re.compile(
    r"\b(?:bonjour|merci|oui|mais|avec|très|tres|c['’]est|j['’]aime|"
    r"vraiment|beaucoup|toujours|jamais|magnifiques?|heureux|heureuses?)\b", re.IGNORECASE)
# French function words that are not English words or abbreviations ("la", "de", "des", "est", "on" and "me" are:
# "LA", "Des Moines", "de facto"); two of them in a post X tags English still mark it French (2026-12-09).
_STRONG_FRENCH = re.compile(
    r"\b(?:les|une|dans|pour|sur|avec|pas|sont|mais|aussi|très|tout|toute|cette|qui|que|quand|comme|depuis|faire|"
    r"faut|peut|encore|selon|même|après|avant|sans|je|tu|elle|nous|vous|ils|elles|notre|votre|leur|ces|ses|mon|mes|"
    r"tes|enfin|rien|jamais|toujours|être|avoir|du|le)\b", re.IGNORECASE)
_SHORT_ENGLISH_WORDS = set("""
a an the and or but of to for with this that these those their you your yours
they we i it is are was were be been my mine our ours its that's it's i'm i'd
i'll isn't doesn't can't won't don't didn't you're you've there's who's let's
less more still finally worth wait love lovely please thanks ouch yep yeah nope tiny
cheap cheaper expensive faster slower wins win hurts hurt works working nicely
quietly neatly honestly exactly saved saving belongs beats beautifully
delightfully well done fair enough offline online local model models big small
tokens token mistakes mistake lag latency time money compute memory budget
price bill costs cost benchmarks benchmark quantization context speed useful
use detail distinction result results test tests laptop gpu si inference training code
coding power cooling heat bandwidth retry retries starts cold warm really
actually already now then back again too much so little looks feels needed
old new same fewer empty seats tricks required internet without better worse
good neat pay pays paid rent checking checked check shipped ship shipping
can could should would might may must never ever yet before after off under
out over only even also each every all any some none no yes not because while
if when where what which why how who whom whose being having has have had
get gets got getting make makes made making do does did doing need needs
want wants try trying tried keep keeps kept let lets left right going gone
way thing things part job work doing enough almost finally actually both
such fun matchup tender idea image images generation inside vs clear pricing
easier designer eye prompt preset spell seventeen sounds like safe request
charmed brain excellent listening little vampire drama handing github tasks
very tempting order tracking me
charming stargazing playful sweet story stories character characters concept
concepts premise premises haiku art artist artists artwork fantasy collection
collections anniversary morning treat weekend welcome romantic seeing celebrated
celebration celebrate celebrating glorious silliness honeymoon
self reflection on builder builders row rows insists private query queries one
command honest personal taste deserve deserves save button blind comparisons
crushes give agents house style snake suspense happy congrats congratulations
go build robot technicians robots building rockets oh fake keys bills fifty tools
real two hands swordswoman lead pastel paper collage cities sound inviting heroes
rebuilding skeletons apartments unexpected plot twist brains grok smarts per
mecha apple intelligence support holding onto m ipad appealing api switching
sweeter quite gas behind autumn cool video
family tech includes verifying reality
slow day another boring just
crew four hours
""".split())


def _short_english_reply(prose: str) -> bool:
    normalized = _ASCII_FACE.sub(" ", prose.replace("’", "'"))
    words = re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", normalized.lower())
    return (len(prose.strip()) <= 80 and len(words) >= 2
            and all(word in _SHORT_ENGLISH_WORDS for word in words)
            and bool(_SHORT_ENGLISH_CUES.search(normalized))
            and not _FRENCH_REPLY_CUES.search(normalized)
            and not _FR_ACCENTS_RE.search(normalized.lower()))


def detect_language(text: str) -> Tuple[str, float]:
    """Lightweight FR/EN detector. Returns (lang, confidence in 0..1).

    Pads with spaces so leading/trailing markers match. Confidence is the
    winning share of marker hits; accents nudge toward FR. For short or
    ambiguous text confidence is low and the caller decides (the mandate:
    default to French only when low-confidence AND the account is FR-leaning).
    """
    # Sentence-final words still count: "...building launchpads for." is
    # English even though the old literal " for " marker missed the period.
    prose = (text or '').lower().replace("’", "'").replace("‘", "'")
    prose = re.sub(r"[.,!?;:()\[\]{}\"“”]|(?<!\w)'|'(?!\w)", " ", prose)
    t = f" {prose} "
    en = sum(t.count(m) for m in _EN_MARKERS)
    # Shared English words cannot cancel clear English evidence. Keep them
    # as French signals when there is no English evidence to resolve them.
    fr = sum(t.count(m) for m in _FR_MARKERS if not (en and m in {" on ", " son "}))
    fr += 2 * len(_FR_ACCENTS_RE.findall(t))
    total = fr + en
    if total == 0:
        return ("unknown", 0.0)
    if fr >= en:
        return ("fr", fr / total)
    return ("en", en / total)


# --- public validation API ------------------------------------------------

# Low-effort replies the account must never send (the spec: "never 'great
# post'"). Matched only when they're ~the WHOLE reply, so a longer substantive
# reply that merely starts with "Exactement, mais…" still passes.
_LAZY_REPLIES = {
    "great post", "nice", "exactly", "this", "so true", "well said", "agree", "agreed", "i agree",
    "facts", "based", "real", "lol", "lmao", "amazing", "incredible", "wow",
    "thanks for sharing", "thank you for sharing", "interesting take", "great insight",
    "great insights", "well put", "this is the future", "game changer", "this changes everything",
    "couldnt agree more", "could not agree more",
    "bien vu", "exactement", "tellement vrai", "trop vrai", "carrement",
    "carrément", "dac", "daccord", "d accord", "merci", "bravo", "gg",
    "mdr", "enorme", "énorme", "ouais", "clairement", "evidemment", "évidemment",
}


_EMOJI_OR_FACE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]|(?<!\\w)[:;]-?[)(dDpP](?!\\w)")


def wordless(text: str) -> bool:
    """Only emoji, faces or punctuation, no word at all (2026-12-12, Benoit: "Emoji-only comments Like them instead")."""
    return not re.search(r"\w", _EMOJI_OR_FACE.sub("", text or ""))


def _is_lazy_reply(text: str) -> bool:
    stripped = _ASCII_FACE.sub(" ", text or "").strip()
    if len(stripped) < settings.get("REPLY_MIN_CHARS"):
        return True
    norm = " ".join(re.sub(r"[^\w\s]", "", stripped.lower()).split())
    return norm in _LAZY_REPLIES


def looks_truncated(text: str) -> bool:
    """True when a draft looks cut off mid-sentence — the 2026-06-05 incident:
    a blind [:220] slice published "…la vraie question n" and a follower
    called the account out as a botched ChatGPT paste.

    Signals (any one):
      - ends with connector punctuation (, ; : — - « " ' ( [)
      - ends with a dangling 1-2 letter alphabetic fragment after a longer
        word, with no terminal punctuation ("question n", "et le m")
      - ends mid-word with a hyphen
    Casual unpunctuated endings ("give it 2 weeks", "screenshot this") pass.
    """
    t = (text or "").rstrip()
    if not t:
        return False
    if re.search(r"[,;:—«\"'(\[\-]$", t):
        return True
    m = re.search(r"(\w{3,})\s+([A-Za-zÀ-ÿ]{1,2})$", t)
    if m and m.group(2).lower() not in {
        # legit short final words (EN + FR)
        "ai", "si", "ok", "go", "no", "so", "up", "us", "it", "is", "on", "in",
        "to", "of", "at", "by", "ça", "là", "où", "eu", "vu", "du", "un",
        "en", "et", "or", "if", "we", "be", "me", "my", "do",
    }:
        return True
    return False


# Stock phrases the account over-posted until they read as a bot signature
# (live audit 2026-06-09: "we are so early" in 6+ posts in ONE day, each one
# 0 likes). Substring match, lowercase. Originals only — replies are
# already the surface that converts and never developed the tic.
_BURNED_CATCHPHRASES = (
    "we are so early",
    "we're so early",
    "okay this is genuinely",
    "nobody's saying out loud",
    "numb to miracles",
    "plot twist:",
)

# Burned STRUCTURES (2026-06-10, operator: "you got spotted as a bot").
# After the catchphrase ban the model migrated to a contrast-reframe
# skeleton — "That's not fear, that's a crush" / "That's not skepticism,
# that's grief" — which shipped 6+ times in 40 posts and became the new
# tell. Regexes because it's a shape, not a phrase.
_BURNED_PATTERNS = (
    re.compile(r"that(?:'?s| is) not [^.!?,]{1,40}, (?:that|it)(?:'?s| is)\b",
               re.IGNORECASE),
    re.compile(r"\bis(?:n'?t| not) [^.!?]{1,40}\. it(?:'?s| is)\b",
               re.IGNORECASE),
)

# VIOLENCE / CRUELTY GATE (2026-07-29 — SHIPPED LIVE: "Killing the right
# terrorist = higher ROI on every contract" as a PLTR reply, 2026-07-28
# 15:29). The persona's "never cruel" rule is prompt-level; the reply lane
# runs on an uncensored local model that ignores it. The account has ZERO
# need to tweet about killing people — glib violence torches the warm-
# therapist brand in one screenshot. Refused at the chokepoint for EVERY
# surface. Idioms stay allowed ("killer app", "made a killing", "AI killed
# my job" — no human target).
_VIOLENCE_TERMS_RE = re.compile(
    r"\b(terrorists?|terrorism|casualt(?:y|ies)|body ?count|drone strikes?|"
    r"airstrikes?|kill chain|warheads?|bloodshed|war crimes?)\b",
    re.IGNORECASE,
)
_KILL_PERSON_RE = re.compile(
    r"\bkill(?:ing|ed|s)?\b[^.!?\n]{0,40}\b(terrorists?|civilians?|people|"
    r"enemies|enemy|soldiers?|humans?|someone|anyone)\b"
    r"|\b(terrorists?|civilians?|people|enemies|enemy|soldiers?|humans?)\b"
    r"[^.!?\n]{0,40}\bkill(?:ing|ed|s)?\b",
    re.IGNORECASE,
)


def _violence_content(text: str) -> bool:
    return bool(_VIOLENCE_TERMS_RE.search(text) or _KILL_PERSON_RE.search(text))


# RATIONED winner shapes (2026-07-28): prompts say "~1 in 5, never twice in
# a row" but ollama ignores rationing instructions — the "me [verb]ing"
# self-snapshot shipped in 7 of 15 posts (three near-identical "me
# refreshing my portfolio" variants) and became the new broken record.
# Same family as banned catchphrases -> banned structures: the ration is
# enforced HERE, where model discipline can't fail. A draft using a
# rationed shape is refused when any post in the recent window already
# used it (window sized so the shape lands ~1 in 5-7 posts/day).
_RATIONED_OPENER_SHAPES = (
    re.compile(r"^\s*[\"'«]?me\s+\w+ing\b", re.IGNORECASE),  # "me refreshing…"
)


def _rationed_shape_overused(text: str) -> bool:
    """True when `text` uses a rationed opener shape that already appeared
    in the last RATIONED_SHAPE_WINDOW_HOURS of posted content."""
    matched = [p for p in _RATIONED_OPENER_SHAPES if p.match(text or "")]
    if not matched:
        return False
    window_h = settings.get("RATIONED_SHAPE_WINDOW_HOURS")
    try:
        from ..core.history import get_recent_tweets
        recent = get_recent_tweets(hours=window_h)
    except StateUnreadable:
        raise  # an unreadable history is a refusal, not "no recent shape"
    except Exception:
        return False
    for prior in recent:
        for p in matched:
            if p.match(prior or ""):
                return True
    return False


# 2026-10-31: a provider refusal passed English/length checks and shipped.
# Match self-referential refusal openings, not technical limitations or a
# discussion quoting a model's refusal. Honest bot disclosures stay allowed.
_MODEL_REFUSAL = re.compile(
    r"^(?:(?:i'm sorry|i am sorry|sorry|apologies)[,!.:; ]*(?:but )?)?"
    r"(?:as an? (?:(?:ai|si) )?(?:assistant|(?:large )?language model)[,; ]+)?"
    r"(?:i(?:'m| am| was) (?:trained|programmed|designed|instructed) "
    r"(?:to not|not to|to avoid)\b"
    r"|i(?: (?:cannot|can't|won't)|(?:'m| am) unable to) "
    r"(?:(?:help|assist)(?: you)? with (?:that|this|your)(?: request| task)?(?:[.!?,]|$)"
    r"|comply with (?:that|this|your) (?:request|instruction)\b"
    r"|(?:give|provide|express|offer) (?:political (?:opinions?|views?|endorsements?)\b"
    r"|(?:opinions?|views?|endorsements?) (?:on|about|for or against) political\b)))",
    re.IGNORECASE,
)


def is_model_refusal(text: str) -> bool:
    """Recognize provider boilerplate; never rewrite a refusal into a draft."""
    normalized = " ".join((text or "").replace("’", "'").split())
    return bool(_MODEL_REFUSAL.match(normalized.lstrip(" \"'“”‘`*")))


def validate(text: str, kind: str = "original", *, source_language: str = "", source_url: str = "",
             short_title: bool = False, short_reaction: bool = False, coach: bool = False) -> Tuple[bool, str]:
    """Validate a draft or a watched source. kind ∈ {"original", "reply", "source"}.

    English-only Accounts require English on all surfaces. Otherwise
    Originals and sources use CONTENT_LANG_PRIMARY; Replies match the parent elsewhere.
    Returns (ok, reason); reason is "" when ok.
    Raises ValueError on any other kind: it would match no surface gate.
    """
    if kind not in ("original", "reply", "source"):
        raise ValueError(f"unknown content kind: {kind!r}")
    if not text or not text.strip():
        return (False, "empty")

    # SKIP-rationale leak (2026-06-07, shipped live: "SKIP. The tweet is
    # incomplete (cuts off mid-sentence)... LOL BRO" — operator). Generators
    # check for SKIP, but a model that appends its reasoning slipped past an
    # exact-match check once; never let any text OPENING with SKIP publish.
    # No word boundary: live leaks included "SKIPPED" and "Skip." — any
    # text OPENING with skip* is a refusal, never content. (A legit lede
    # starting with "Skipping..." is sacrificed; SKIP is free.)
    if re.match(r"^[\s\"'«]*skip", text, re.IGNORECASE):
        return (False, "SKIP-rationale leak (model refusal as content)")

    if kind != "source" and is_model_refusal(text):
        return (False, "model refusal boilerplate (not a publication draft)")

    if config.ban_short_term_price_targets() and has_near_term_price_target(text):
        return (False, "near-term price target (price + near-term timeframe)")

    # ALL surfaces — replies included (the 2026-07-29 leak WAS a reply).
    if _violence_content(text):
        return (False, "violence/cruelty content (killing, terrorism, casualties) — never on-brand, SKIP")

    english_only = account.current().english_only
    if not english_only and kind in {"original", "source"}:
        # Enforce the CONFIGURED primary language (not hardcoded). Bug 2026-06-04:
        # this was pinned to "fr", so after the English flip it REJECTED our
        # English posts and let French through. Now: primary=en → reject French,
        # primary=fr → reject English. Unknown/short → allow.
        primary = settings.get("CONTENT_LANG_PRIMARY").strip().lower()
        if primary in ("en", "fr"):
            lang, conf = detect_language(text)
            if lang != "unknown" and lang != primary:
                return (False, f"wrong language: need {primary}, detected {lang} @ {conf:.0%}")

    from . import reply_selection
    simple_reaction = kind == "reply" and reply_selection.simple_reaction(source_url, text)
    # 2026-11-25: a thank-you to a commenter ("Thanks 🙏") is short on purpose; its
    # caller passes short_reaction and bounds the text itself.
    if kind == "reply" and not simple_reaction and not short_reaction and _is_lazy_reply(text):
        return (False, "low-effort reply (too short / generic — must be substantive)")

    if kind == "original":
        # Burned-catchphrase backstop (2026-06-09). The prompts planted these
        # as quoted examples and the model parroted them ("we are so early"
        # shipped 6+ times in one day) — the #1 bot-tell killing likes on the
        # profile surfaces. Examples are gone from the prompts; this gate
        # guarantees the phrases never ship again regardless of model drift.
        low = text.lower()
        for phrase in _BURNED_CATCHPHRASES:
            if phrase in low:
                return (False, f"burned catchphrase ({phrase!r}) — bot-tell, rewrite fresh")
        for pat in _BURNED_PATTERNS:
            if pat.search(text):
                return (False, "burned structure (contrast-reframe \"that's not X, that's Y\") — bot-tell, rewrite fresh")
        if _rationed_shape_overused(text):
            return (False, "rationed shape overused (\"me [verb]ing…\" already posted in window) — vary the opener")

    if kind == "reply":
        # Hard X limit for replies — an over-limit draft gets cut by
        # the composer mid-sentence, which reads as a botched AI paste.
        if len(text) > REPLY_MAX_CHARS:
            return (False, f"too long for a reply ({len(text)} chars > {REPLY_MAX_CHARS}) — would truncate mid-sentence")
        if looks_truncated(text):
            return (False, "looks truncated mid-sentence (dangling fragment / connector ending)")

    if english_only:
        # Operator, 2026-10-23: every surface uses English; references are not prose.
        prose = _NAME_PARTICLE.sub("", re.sub(r"https?://\S+|@[A-Za-z0-9_]+", "", text))
        lang, conf = detect_language(prose)
        # A closed English vocabulary can also resolve a lone shared "on"
        # marker. Unknown words, accents and explicit French still refuse.
        short_english = simple_reaction or (kind == "reply" and lang != "en" and _short_english_reply(prose))
        # A source is someone else's post, not our drafted Original. X's
        # English tag or an unambiguous short reaction can resolve an unknown
        # result. Neither relaxes the language/quality gate on our Reply.
        source_english = (kind == "source" and lang == "unknown"
                          and (source_language.lower() == "en" or _short_english_source(prose)))
        # 2026-11-24: a verified video caption of a name and a few words
        # ("Jensen VS Dario ❤️") has no detectable language; every short
        # caption was refused at the Post click. Unknown passes for that
        # caller only; detected French and the French cues below still refuse.
        # 2026-11-25: "Best passenger on a long drive." counted one French marker (" on ") and no
        # English one, so it read as French at 100%. For these short callers a result that rests
        # only on words both languages share is treated as unknown; any other French marker or an
        # accent still refuses.
        folded = " " + re.sub(r"[^a-zà-ÿ' ]", " ", prose.lower()) + " "
        shared_only = (lang == "fr" and not _FR_ACCENTS_RE.search(folded)
                       and not any(m in folded for m in _FR_MARKERS if m not in (" on ", " son ")))
        title = ((short_title and kind == "original" or short_reaction and kind == "reply")
                 and (lang == "unknown" or shared_only) and len(text) <= 45)
        # 2026-12-09: the coach's own lines ("It adds up fast, but every clip teaches me something new.", "Home
        # Alone but make it ASI 😂") hold none of the marker words and read "unknown @ 0%": five were refused that
        # morning. The Operator: "follow everything the coach says". An unidentified coach line passes; French
        # words, cues and accents still refuse it.
        coach_line = coach and kind == "reply" and (lang == "unknown" or shared_only)
        # 2026-12-07: an English source holding a word both languages share ("non-trivial", "non-profit",
        # "pour", "bravo") was refused as French although read as English at 80-100%: 86 refusals in a day, 80
        # of them one post of the watched author's, re-read at every turn. Those words refuse a source only when
        # the detector does not read it as English; French prose and the unambiguous French cues still refuse.
        confident_english = lang == "en" and conf >= 0.75
        # 2026-12-09: for someone else's post, X's own language tag (a trained model) wins over this marker count,
        # which read "Our café in LA now runs on a local LLM" as French and refused 11 to 12 English sources a
        # direct cycle ("detected en @ 100%": an accent and "on", or two words both languages share). A post X tags
        # English still refuses on the unambiguous French cues (bonjour, merci, c'est, très...) or two French words
        # that are not also English.
        x_english = kind == "source" and source_language.lower() == "en"
        if x_english:
            if (_UNAMBIGUOUS_FRENCH_CUES.search(prose)
                    or len({word.lower() for word in _STRONG_FRENCH.findall(prose)}) >= 2):
                return (False, "English-only account: French words in a post X tags English")
        elif ((lang != "en" and not short_english and not source_english and not title and not coach_line)
                or reply_language.looks_french(prose) or _UNAMBIGUOUS_FRENCH_CUES.search(prose)
                or (kind == "source" and not confident_english and _FRENCH_REPLY_CUES.search(prose))):
            return (False, f"English-only account: detected {lang} @ {conf:.0%}")
    return (True, "")


def _short_english_source(text: str) -> bool:
    """Short source reactions only; never an outgoing-text exemption."""
    words = re.findall(r"[A-Za-z]+", text.lower())
    vocabulary = {"yes", "no", "wow", "so", "very", "beautiful", "amazing", "incredible",
                  "exactly", "true", "indeed", "agreed", "absolutely", "cool", "nice",
                  "interesting", "awesome", "excellent", "love", "lovely", "great", "wonderful",
                  "brilliant", "this", "is", "really", "it", "works"}
    return (len(text) <= 80 and not _FR_ACCENTS_RE.search(text)
            and (bool(words) and set(words) <= vocabulary or not re.search(r"\w", text)))
