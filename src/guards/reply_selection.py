"""Curated Reply evidence and short-text rules, checked again at final admission.

Evidence is disposable, never a publication claim. Restart requires a fresh read;
the permanent Reply journal and histories remain the authority on prior sends.
"""
from datetime import datetime, timedelta
import re
import time

from ..core import account, engagement_log, settings
from ..x import x_urls
from . import active_hours, content_guard, review_store

_profiles = {}
_sources = {}
HEART = re.compile("[❤♥♡💕💖💗💓💞💘💝💟🧡💛💚💙💜🤎🖤🤍🩷🩵🩶🫶]")
# Operator 2026-11-21: a thumbs up is a valid supportive reaction alongside
# hearts. One at most, never for watched authors, never a quota.
REACTION = re.compile("[👍]")


def enabled():
    return settings.get("REPLY_CURATED_MODE")


def broad():
    return enabled() and settings.get("REPLY_BROAD_DISCOVERY")


def minimum_likes():
    # 2026-12-05, the Operator: "you need at least 3 4 likes on the post".
    return max(3 if broad() else 20 if enabled() else 0, settings.get("REPLY_MIN_LIKES"))


def freshness_refusal(url):
    """The For You mode's ordinary-source deadline, independent of queue age."""
    if not broad() or not settings.get("REPLY_FOR_YOU_FIRST") or account.watched_url(url):
        return ""
    maximum = max(0, min(60, settings.get("DIRECT_REPLY_MAX_AGE_MINUTES")))
    canonical = x_urls.canonical_status_url(url)
    age = x_urls.age(canonical, active_hours.now_local()) if canonical else None
    if age is None or not timedelta(0) <= age <= timedelta(minutes=maximum):
        return f"ordinary source older than {maximum} minutes or unknown/future timestamp"
    return ""


_CREATIVE = re.compile(r"\b(?:slopcore|brainrot|art(?:ist|work)?|animation|animated|film|cinematic|music video|surreal|character|portrait)\b", re.I)
_SHARED_RESOURCE = re.compile(
    r"\b(?:roadmap|learning path|step[ -]?\d+|resources?|guides?|tutorials?|"
    r"checklists?|repositories|repository|repo|open[ -]source|datasets?|papers?)\b", re.I)
_PLAYFUL_COMPARISON = re.compile(
    r"(?P<subject>[a-z][a-z0-9]+(?:[ ._-][a-z0-9]+){0,3})\s*>\s*"
    r"(?:everyone|everything|the rest)\s*(?::[-]?[d)]|;[-]?\))", re.I)


def source_lane(url, text, source=""):
    from . import reply_intent
    if reply_intent.requests_advice(text):
        return "technical"
    if reply_intent._ROADMAP.search(text):
        return "share"
    if account.watched_url(url):
        return "share"
    if "CREATOR" in source or _CREATIVE.search(text):
        return "artist"
    return "share"


def profile(author, *, refresh=False):
    now = time.time()
    row = _profiles.get(author, {})
    if not 0 <= now - row.get("observed_at", 0) <= 21600:
        row = {}
    if not row and refresh:
        from ..x.profile_evidence import read
        for key, entry in list(_profiles.items()):
            if not 0 <= now - entry.get("observed_at", 0) <= 21600:
                del _profiles[key]
        if len(_profiles) >= 400:
            del _profiles[min(_profiles, key=lambda key: _profiles[key].get("observed_at", 0))]
        row = read(author)
        if row.get("handle") == author:
            _profiles[author] = row
    return row


def remember_profile(author, followers, bio="") -> None:
    """An author's follower count and bio as X's own data behind a feed or search card gives them (2026-12-09: the
    follower floor opened each new author's profile page for them, one of X's 100 page loads a quarter of an hour)."""
    author = (author or "").lower().lstrip("@")
    if not author or type(followers) is not int or followers < 0:
        return
    if author not in _profiles and len(_profiles) >= 400:
        del _profiles[min(_profiles, key=lambda key: _profiles[key].get("observed_at", 0))]
    _profiles[author] = {"handle": author, "followers": followers, "bio": bio or "", "observed_at": time.time(),
                         "from": "card"}


def known_profiles() -> list:
    """The author profiles the follower floor read in the last six hours (handle, followers, bio)."""
    now = time.time()
    return [dict(row) for row in list(_profiles.values()) if 0 <= now - row.get("observed_at", 0) <= 21600]


def audience_refusal(author):
    followers = profile(author).get("followers")
    if type(followers) is not int:
        return "author follower count unavailable or expired"
    if followers < settings.get("REPLY_MIN_FOLLOWERS"):
        return "author below follower floor"
    return ""


# X's own language tag of a scraped post (2026-12-09): the account's marker detector read clear English posts as
# French ("Our café in LA now runs on a local LLM": fr @ 60%; "Pokémon on Switch ...": an accent and "on"), and
# 11 to 12 sources a direct cycle were refused "English-only account: detected en @ 100%".
_languages: dict = {}


def remember_language(url, language) -> None:
    key = x_urls.canonical_status_url(url)
    if not key or not isinstance(language, str) or not re.fullmatch(r"[a-z]{2,3}", language):
        return
    if key not in _languages and len(_languages) >= 2000:
        del _languages[next(iter(_languages))]
    _languages[key] = language


def basic_refusal(url, text, *, source_language=""):
    from . import reply_intent
    if not x_urls.canonical_status_url(url) or x_urls.author(url) in account.own_handles():
        return "invalid or own source"
    if why := freshness_refusal(url):
        return why
    from ..core import courtesy
    age = x_urls.age(url, active_hours.now_local())
    # 2026-12-05: a pinned post of an account the growth routine follows may be old.
    oldest = timedelta(days=3650) if courtesy.allowed(url, "reply") else timedelta(hours=24)
    if age is None or not timedelta(0) <= age <= oldest:
        return "source older than 24 hours or unknown/future timestamp"
    outer = reply_intent.outer_text(text).replace("’", "'")
    if reply_intent.NO_BOTS.search(outer) or review_store.opted_out(x_urls.author(url)):
        return "author requested no bots or no contact"
    from ..core import coach_picks
    # 2026-12-08, the Operator: "do everything the bot is asking": the coach read the post and wrote the Reply, so its
    # pick is no bait to avoid nor a question for someone else (19 picks refused on these on December 8); the no-bot
    # requests above, the excluded topics, French and the source content rules below still refuse.
    picked = coach_picks.picked(url)
    if not picked and (reply_intent.BAIT.search(outer) or reply_intent._PROMOTION.search(outer)):
        return "promotion or engagement bait"
    if account.current().engagement_niche_only and account.current().relevance.off_topic.search(outer):
        return "source matches the Account's excluded topics"
    # A trailing artist/tool credit is not a request directed at that account.
    direct = re.match(r"^(?:(?:hey|hi|hello|please)[,! ]+)?@", outer, re.I)
    if not picked and (direct or "?" in outer) and reply_intent._addressed_elsewhere(outer):
        return "addressed to another recipient"
    language = (source_language or ((evidence(url, text).get("evidence") or {}).get("language", "") if broad() else "")
                or _languages.get(x_urls.canonical_status_url(url) or "", ""))
    if not language and picked:
        # 2026-12-07: 24 of the coach's picks since December 6 were refused "detected unknown @ 0%" (a line of emoji,
        # a name, a photo with three words). The coach read the post itself; its pick serves as X's English tag
        # does, for that exact status only: detected French and the French cues still refuse.
        language = "en"
    ok, reason = content_guard.validate(outer, kind="source", source_language=language)
    if not ok and picked and reason.startswith("English-only account: detected unknown"):
        return ""   # 2026-12-08: a coach pick of emoji, a name or a photo with three words; French still refuses
    return "" if ok else "source content refused: " + reason


def remember(url, text, lane, evidence=None):
    # Never extend a reviewed source's lifetime on rediscovery.
    now = time.time()
    for key, row in list(_sources.items()):
        if now - row["at"] > 1800:
            del _sources[key]
    if len(_sources) >= 400 and url not in _sources:
        del _sources[min(_sources, key=lambda k: _sources[k]["at"])]
    prior = _sources.get(url, {})
    if broad():
        lane = source_lane(url, text, "CREATOR" if lane == "artist" else "")
    _sources[url] = dict(text=text, lane=lane, evidence=evidence, at=prior.get("at", now))


def evidence(url, text):
    row = _sources.get(url, {})
    return row if row.get("text") == text and 0 <= time.time() - row.get("at", 0) <= 1800 else {}


def source_refusal(url, text):
    selected = {}
    if broad() and account.watched_url(url):
        from . import watch_curation
        selected = watch_curation.selected(url)
    language = selected.get("language", "") if selected.get("text") == text else ""
    if why := basic_refusal(url, text, source_language=language):
        return why
    if broad():
        from ..core import coach_picks, courtesy
        if account.watched_url(url):
            # 2026-12-07, the Operator: "follow what SI coach is saying in grok and do everything he says": a coach
            # pick of the watched author's post needs no selector review of its own (eight were refused on it); the
            # excluded topics above still apply.
            if coach_picks.picked(url):
                return ""
            if not selected or selected["text"] != text:
                return "watched source lacks a current exact selective topic review"
            return "" if account.watched_topic_allowed(text, url=url) else "watched source outside configured topics"
        return ("" if account.matches_niche(text) or coach_picks.picked(url) or courtesy.allowed(url, "reply")
                else "Reply requires AI/SI topic evidence in this post")
    if why := audience_refusal(x_urls.author(url)):
        return why
    row = evidence(url, text)
    if not row:
        return "source lacks current curated selection evidence"
    if row["lane"] == "artist":
        from ..video.artist_review import valid
        media = row.get("evidence") or {}
        if account.watched_url(url) or not valid(media, url, text, media.get("media_id")):
            return "artist video lacks an exact approved visual review"
    elif row["lane"] != "technical" or not account.matches_niche(text):
        return "technical Reply requires AI/SI topic evidence in this post"
    return ""


def topic_allowed(url, text):
    return not source_refusal(url, text)


def page_refusal(url, text, page):
    if why := source_refusal(url, text):
        return why
    row = evidence(url, text)
    if broad():
        # 2026-12-07, 12:57: a coach pick of the watched author has no selector review (`source_refusal` lifts
        # it for that exact status); its draft was refused here at the click.
        from ..core import coach_picks
        if account.watched_url(url) and not coach_picks.picked(url):
            from . import watch_curation
            # 2026-11-25: the opened page's `text` also carries a quoted post's text, the review
            # holds the outer text only; every watched quote post was refused here. Compare outer with outer.
            if not watch_curation.reviewed({**page, "text": text}):
                return "selected watched source or media changed or its review expired"
        if not row:
            return "full source was not read before drafting"
        media_id = (row.get("evidence") or {}).get("media_id")
        if media_id and page.get("media_id") != media_id:
            return "source video changed or disappeared"
        return ""
    if row["lane"] == "artist" and (page.get("has_video") is not True
            or page.get("media_id") != row["evidence"]["media_id"]):
        return "reviewed video changed or disappeared"
    return ""


def recent_sends():
    from . import reply_budget
    return sorted(reply_budget.entries().values(), key=lambda row: datetime.fromisoformat(row["submitted_at"]), reverse=True)


def heart_allowed():
    # Unknown historical journal texts defer to the confirmed writing memory.
    # Operator 2026-11-21: warmer voice — two heartless sends between hearts.
    gap = 2
    recent = recent_sends()[:gap]
    return (not any(row.get("heart") for row in recent)
            and not any(HEART.search(text) for text in engagement_log.recent_replies(gap)))


def thumbs_allowed():
    """At most one 👍 in any four consecutive sends (Operator 2026-12-04: no bot tics)."""
    gap = 3
    return (not any(REACTION.search(row.get("text") or "") for row in recent_sends()[:gap])
            and not any(REACTION.search(text) for text in engagement_log.recent_replies(gap)))


def _words(text):
    """Lowercase words without emoji, punctuation or curly apostrophes."""
    return re.findall(r"\w+(?:'\w+)*", (text or "").casefold().replace("’", "'"))


def structure_refusal(text, recent=None):
    """Same opening as two of the last ten confirmed Replies, the same first word as one of the last three, or the same
    three-word ending as any of the last thirty: the shapes that made the account read as a bot. 2026-12-12, Benoit:
    "Vary the language hard — Different openings, lengths, and structures. No repeating patterns"."""
    words = _words(text)
    if recent is None:
        recent = engagement_log.recent_replies(30)
    recent = list(recent)[-30:]
    if words and any(_words(prior)[:1] == words[:1] for prior in recent[-3:]):
        return f"starts with the same word as one of the three most recent Replies ({words[0]!r}); start differently"
    if len(words) >= 2:
        same = sum(_words(prior)[:2] == words[:2] for prior in recent[-10:])
        if same >= 2:
            return (f"opens like {same} of the last ten Replies ({' '.join(words[:2])!r}); "
                    "start differently")
    if len(words) >= 3 and any(_words(prior)[-3:] == words[-3:] for prior in recent):
        return f"ends like a recent Reply ({' '.join(words[-3:])!r}); end differently"
    return ""


def preferred_lane():
    lanes = [row.get("lane") for row in recent_sends()[:6]]
    # Search/queue preference only. No filler or forced alternating replies.
    return "technical" if lanes.count("artist") >= 4 else "artist"


# Operator, 2026-12-04: long, medium and short Replies alike; the watched author keeps
# his own few-word register.
# Operator, 2026-12-04, after the first live hour: "too robotic ... and are too long".
ORDINARY_MAX_CHARS, ORDINARY_MAX_WORDS, ORDINARY_MAX_SENTENCES = 160, 30, 2
# Analyst and press-release structures that made the first live Replies read like a bot.
ROBOTIC = re.compile(
    r"\b(?:is|was) (?:the|a) headline\b|\bis what makes\b|\bis exactly the kind of\b|\bis (?:a|such a) "
    r"(?:great|good|nice|powerful|perfect) reminder\b|\bthe real story\b|\bturns? (?:\w+ ){1,4}into (?:a |an )?"
    r"(?:competitive|real|whole)\b|\bwhich is new for\b|\bis the (?:part|release|bit|move|detail) that\b|"
    r"\bis where (?:\w+ ){1,3}(?:becomes?|stops?|starts?)\b|\bmakes sense,? since\b|\bthe kind of (?:\w+ ){0,2}"
    r"(?:that|which) (?:actually|truly|really)\b|\b(?:matters|counts) (?:most|more) than\b", re.I)
WATCHED_MAX_CHARS, WATCHED_MAX_WORDS = 90, 12


def short_reply_limits(author=""):
    """The active account's ordinary/watched text bounds: (characters, words)."""
    if not broad():
        return min(140, settings.get("REPLY_SHORT_MAX_CHARS")), 24
    if author.lower().lstrip("@") in account.current().auto_engage_handles:
        return min(WATCHED_MAX_CHARS, settings.get("REPLY_SHORT_MAX_CHARS")), WATCHED_MAX_WORDS
    return min(ORDINARY_MAX_CHARS, settings.get("REPLY_SHORT_MAX_CHARS")), ORDINARY_MAX_WORDS


_STOP = set("a an and are as at be been but by can could did do does for from had has have i if in is it its "
            "just me my of on or our so that the their them then there these they this those to was we were "
            "what when will with would you your yours really very still somehow honestly ok okay lol".split())


# Praise that fits any post (2026-12-12, Benoit: "Generic "love this / fire / banger" style replies get filtered more
# easily"). A Reply made only of these words, the stop words and emoji names nothing of the post it answers.
_GENERIC = set("love loving loved this that it fire banger bangers amazing awesome great cool nice insane wild incredible "
               "beautiful gorgeous stunning wow omg yes yess yesss sick crazy lit legendary legend epic perfect perfection "
               "absolutely totally vibe vibes energy damn goat w huge massive best ever iconic masterpiece chef kiss "
               "clean fantastic brilliant stellar solid dope hype hyped obsessed need needed want more here for us "
               "good so such one post work job content keep going up all time literally simply truly".split())


def generic_refusal(text: str) -> str:
    """A Reply that names nothing of its post: only generic praise words, stop words and emoji."""
    words = [w for w in _words(text) if w not in _STOP]
    if words and all(w in _GENERIC for w in words):
        return "generic praise that fits any post; name one concrete thing of THIS post"
    return ""


# Caption poetry and performed feelings that shipped on the morning of 2026-12-14
# ("living in my head", "bookmark calling me", "pause the scroll", "such a sweet path",
# "the encouragement I needed", "has me grinning", "took over my scroll", "my kind of careful").
# Benoit: sound like a person, then "be cool". A dry line does not match
# ("The $200 invoice saw MiniMax and kept walking", "Monday meme duty and I'm already late",
# "ok the shoulder dragons are too much", "Agree, it's too slow").
SLOP = re.compile(
    r"\bliving in my head\b"
    r"|\bpause the scroll\b"
    r"|\bbookmark calling me\b"
    r"|\bsuch a sweet\b"
    r"|\bsuch a relief\b"
    r"|\bthe encouragement I needed\b"
    r"|\bis the one I(?:'d| would)\b"
    r"|\bliving rent[- ]free\b"
    r"|\bate and left no crumbs\b"
    r"|\bunderstood the assignment\b"
    r"|\bhits different\b"
    r"|\bmain character energy\b"
    r"|\bhas me (?:grinning|dizzy|smiling|weak)\b"
    r"|\btook over my scroll\b"
    r"|\bmy kind of\b"
    r"|\bi(?:'m| am) (?:so |absolutely |literally )?obsessed\b"
    r"|\bcan(?:not|'t) stop (?:thinking|watching)\b",
    re.I)


def slop_refusal(text: str) -> str:
    """A caption glued onto their post: a cute stock metaphor instead of something a person would text."""
    if SLOP.search(text or ""):
        return ("caption slop, not a text a person would send; react in plain words "
                "(agree, tease, ask, or the feeling), never '[their thing] is [a cute metaphor]'")
    return ""


def recap_refusal(text: str, source: str) -> str:
    """A Reply that mostly restates the author's own post (2026-12-04: "Thirteen years of silence and
    then a clothing brand, somehow 😂" on a post about exactly that)."""
    # 2026-12-16, Benoit: "i dont want you to ... repeat messages of others when you reply": five of their words in a
    # row are their sentence, whatever surrounds them.
    said, theirs = (re.findall(r"[a-z0-9']+", value.casefold()) for value in (text, source or ""))
    runs = {tuple(theirs[i:i + 5]) for i in range(len(theirs) - 4)}
    if any(tuple(said[i:i + 5]) in runs for i in range(len(said) - 4)):
        return "repeats their own words back to them"
    words = [w for w in said if w not in _STOP and len(w) > 2]
    if len(words) < 4 or not source:
        return ""  # a short agreement ("Agree, it's too slow") naturally reuses their words
    source_words = set(re.findall(r"[a-z0-9']+", source.casefold()))
    shared = sum(1 for w in words if w in source_words or w.rstrip("s") in source_words)
    return "restates their post instead of reacting to it" if shared / len(words) >= 0.75 else ""


# The coach's own line, sent as written (2026-12-13: 40 words and 220 characters; 30 and 160 before).
COACH_MAX_WORDS = 40
COACH_MAX_CHARS = 220

def text_refusal(author, text, *, url="", coach=False):
    normalized = re.findall(r"\w+", text.casefold())
    if normalized and any(row.get("status") == "pending" and
            re.findall(r"\w+", row.get("text", "").casefold()) == normalized for row in recent_sends()[:100]):
        return "same wording as a recent unresolved Reply submission"
    from . import content_guard
    if content_guard.wordless(text):
        # 2026-12-12, Benoit: "Emoji-only comments Like them instead": an emoji alone is a like, never a Reply.
        return "an emoji alone is never sent as a Reply; the post is liked instead"
    if coach:
        # 2026-12-09: the coach's exact line ("follow everything the coach says"): the style rules written for our
        # own drafts (analyst shapes, hearts, thumbs, sentences) refused three of its lines that morning. One line.
        # 2026-12-13, Benoit: "I'm cool following the grok bot advices", "push harder and do more reply": the
        # coach's lines grew past the ordinary length (5 of its 41 that morning, up to 37 words and 201 characters).
        if not text.strip() or "\n" in text or len(text) > COACH_MAX_CHARS or len(text.split()) > COACH_MAX_WORDS:
            return (f"the coach's line must stay on one line, within {COACH_MAX_WORDS} words and "
                    f"{COACH_MAX_CHARS} characters")
        return ""
    if broad():
        characters, words = short_reply_limits(author)
        if not text.strip() or len(text) > characters or len(text.split()) > words or "\n" in text:
            return f"Reply must stay within {words} words and {characters} characters on one line"
        # Count an unfinished last sentence too; a terminal smiley or heart
        # is not another sentence. Decimal model versions remain one token.
        watched = author.lower().lstrip("@") in account.current().auto_engage_handles
        sentence_text = re.sub(r"(?<!\S)[:;]-?[)(dDpP](?=\s|$)", "", text)
        sentences = sum(bool(re.search(r"\w", part)) for part in re.split(r"[.!?]+(?:\s+|$)", sentence_text))
        if watched and sentences > 1:
            return "Reply must be a few words or one short sentence"
        if sentences > ORDINARY_MAX_SENTENCES:
            return f"Reply must stay within {ORDINARY_MAX_SENTENCES} sentences"
        if not watched and (why := structure_refusal(text)):
            return why
        if not watched and ROBOTIC.search(text):
            return "sounds like an analyst or a press release, not a person"
        if why := slop_refusal(text):
            return why
        if not watched and (why := generic_refusal(text)):
            return why
        if not watched and url and (why := recap_refusal(text, _sources.get(url, {}).get("text", ""))):
            return why
    else:
        if len(text) > min(140, settings.get("REPLY_SHORT_MAX_CHARS")) or len(text.split()) > 24 or "\n" in text:
            return "Reply must be one short line, at most 24 words and 140 characters"
        if len(re.findall(r"[.!?](?:\s|$)", text)) > 1:
            return "Reply must be a few words or one sentence"
    hearts = HEART.findall(text)
    if url:
        lane = _sources.get(url, {}).get("lane")
        if broad() and lane == "share":
            if re.match(r"^(?:you (?:should|need|must)|try|check|make sure|remember|consider|use|test|learn|fit|avoid|start|add|actually|instead)\b", text, re.I):
                return "unsolicited advice or correction on a shared post"
        if not broad() and lane == "artist" and (len(text) > 90 or len(text.split()) > 12):
            return "artist reaction must stay within 12 words and 90 characters"
        if hearts and lane not in ("artist", "share"):
            return "hearts belong to artist reactions and warm share replies"
    if hearts and (author in account.current().auto_engage_handles or len(hearts) > 1 or not heart_allowed()):
        return "heart reserved for occasional warm reactions; recent sends already used one"
    thumbs = REACTION.findall(text)
    if thumbs and (author in account.current().auto_engage_handles or len(thumbs) > 1):
        return "one thumbs up at most, never for watched authors"
    if thumbs and not thumbs_allowed():
        return "thumbs up used in one of the last three Replies; react another way"
    return ""


def simple_reaction(url, text):
    """Source-bound language/length exceptions, never a drafting phrase bank."""
    if not broad() or not url:
        return False
    row = _sources.get(url, {})
    if not evidence(url, row.get("text", "")):
        return False
    if source_refusal(url, row["text"]):
        return False
    plain = REACTION.sub("", HEART.sub("", text)).replace("\ufe0f", "").strip()
    words = re.sub(r"[!.]", "", plain).casefold().strip()
    if account.watched_url(url):
        # Source-bound English exception, never a phrase rotation or technical fallback.
        return not HEART.search(text) and not REACTION.search(text) and words in {
            "facts", "agree", "agreed", "i agree", "exactly", "nice", "neat", "promising", "impressive", "handy", "useful", "cool",
            "nice upgrade", "useful upgrade", "nice addition",
        }
    from . import reply_intent
    outer = reply_intent.outer_text(row["text"])
    # A brief agreement can stand alone on a freshly read eligible statement.
    # This only scopes the language/minimum-length exception: drafting still
    # has to support the agreement, and all source/history gates still apply.
    if row.get("lane") == "share" and not HEART.search(text) and words in {
        "facts", "agree", "agreed", "i agree", "exactly", "fair enough", "so true",
    }:
        return True
    # Compact playful comparisons lack English function words. Bind the
    # subject to this original rather than globally treating brand names as
    # English. A rhetorical question may still carry a technical lane hint.
    comparison = _PLAYFUL_COMPARISON.fullmatch(text.strip()) if len(text) <= 60 else None
    if comparison:
        subject = comparison["subject"].strip()
        personal = {"me", "my", "mine", "you", "your", "yours", "we", "us", "our", "ours",
                    "it", "this", "that", "these", "those", "everyone", "everything", "all"}
        return (not set(subject.lower().split()) & personal
                and bool(re.search(r"(?<!\w)" + re.escape(subject) + r"(?!\w)", outer, re.I)))
    if row.get("lane") == "artist":
        # Operator 2026-11-21: "Love it!!" and a few warm reactions can be the
        # whole reply on an artistic slopcore post. Admission scope only, never
        # a drafting rotation; repetition checks still apply.
        return (not plain and len(HEART.findall(text)) + len(REACTION.findall(text)) == 1) or words in {
            "love it", "love this idea", "love the idea", "lovely idea", "fun idea",
            "love this concept", "love the concept", "lovely concept",
            "so good", "so cute", "love it so much", "love everything about this",
        }
    if row.get("lane") == "share" and _SHARED_RESOURCE.search(outer):
        return not HEART.search(text) and words in {
            "thanks for sharing", "thank you for sharing", "useful, thanks", "helpful, thanks",
            "cool, thanks for sharing", "thanks for putting this together",
        }
    return False


def draft_fields(url, text):
    """Template fields for one draft. `style` and `style_card` stay empty here: the
    Reply pipeline fills them for an ordinary broad draft (replies.reply_style)."""
    import json
    row = evidence(url, text)
    media = row.get("evidence") or {}
    lane = row.get("lane", source_lane(url, text))
    if lane in ("artist", "share") and heart_allowed():
        hearts = ("One heart (❤️, 🩷, 💜, 🧡, 🤍, 🫶…) is allowed when you truly feel it; never mandatory, "
                  "and never the same heart as your last replies.")
    else:
        hearts = "No heart in this reply."
    fields = {"lane": lane,
              "media_evidence": json.dumps(media.get("verdict", {}).get("observations", []), ensure_ascii=False),
              "heart_instruction": hearts, "style": "", "style_card": "",
              "char_limit": short_reply_limits(x_urls.author(url) or "")[0]}
    return fields


def write_allowed(action, url):
    """The only extra X writes: exact configured watched authors' likes/reposts."""
    return (action in {"like", "retweet", "watch_repost"} and account.watched_url(url)
            and not review_store.opted_out(x_urls.author(url)))
