"""Thank the people who comment on our posts: one short Reply each.

Operator, 2026-11-25: "always reply 1 time when people reply on our posts ...
do it naturally like dont spam but do respond to all people commenting on our
posts. check my responses that I did manually recently to do similar things."

The mentions tab lists every reply to us. A comment is answered once, for ever
(Replied store); the browser proves it sits directly under one of our posts and
that we have not answered in that thread, so nobody gets a second turn.
"""
import json
import time
import zlib
from collections import Counter
from types import SimpleNamespace
from datetime import timedelta

from ..core import account, engagement_log, settings, work_priority
from ..core.llm_client import Surface
from ..core.logger import log
from ..core.state_errors import StateUnreadable
from ..guards import active_hours, content_guard, growth_store, replied_store, reply_admission
from ..guards.reply_admission import Refusal
from ..guards.active_hours import OutsideActiveHours, require_active
from ..x import growth_pages, scraper, search_budget, twitter_client, x_urls
from ..x.twitter_client import LikeOutcome
from . import reply_generator, reply_pipeline
from .reply_generator import LanguageRule, Outcome, ReplyCall

SOURCE = "THANKS"
# Operator, 2026-12-07, in the lab group: "We got flagged there [blockedforaireply.com] so let's be smart when we
# reply and not look weird. Especially when people reply on our posts, just an emoticon ❤️ is always better than
# a weirdly AI long response."
PROMPT = """Someone commented on YOUR post. Answer them once, the way you would if you were glad they showed up and good at this.

Your post: "{original_tweet}"
Their comment (from @{author}): "{tweet_text}"

{thanks_style}
- Answer with one short real sentence about what they said (4 to 12 words), cool and specific, the way you
  would actually type it, with at most one emoji at the end. Never an emoji alone: the coach found emoji-only answers drag
  reach down, and real sentences travel (2026-12-09). At most {max_words} words and {max_chars} characters. Never a
  thank-you speech, never "Thanks for ...".
- Your last answers were: {recent}. Vary them the way a person does.
- No link, no @mention, no hashtag, no question that asks for engagement, no invented personal detail
  (where you live, family, plans), no claim about anything you cannot see in the two texts above.
- Answer every friendly or neutral comment, even "lol" or a fan wishing the clip were real. A comment that
  mentions politics in passing without taking a side gets a warm answer that stays off politics.
- Our posts are fun AI parody clips starring public figures (Elon, Trump, Obama, other leaders): a fan's friendly
  comment about the clip is not politics, even though the clip shows politicians. Answer it warmly.
- If the comment itself is hostile, an insult, spam, sexual, takes a political side or attacks a politician or a
  group, or asks you to stop replying, output exactly: SKIP

Output ONLY the reply text, or SKIP."""

CALL = ReplyCall(PROMPT, Surface.REPLY, SOURCE, language=LanguageRule.ENGLISH, dossier=False, text_limit=600, timeout=40,
                 delivery=False)   # its own rules above; the Voice, memory and hard rules still frame it

# 2026-12-13, Benoit in the lab group: "when people reply to our post with smileys or emoticons let's reply also with
# smileys or emoticons". An emoji-only comment gets emoji back, in its mood (the first mood its emoji show), never
# the same as one of the last three answers; no model call. It reverses the like-only rule of 2026-12-12.
_EMOJI_MOODS = (
    ("😂🤣😆😹💀😅", ("😂😂", "🤣", "😂🙌", "💀😂", "🤣🔥")),
    ("❤♥😍🥰💙💕💖😘🫶💗💜🧡💛💚🤍", ("❤️", "🥰", "🫶", "💙", "❤️🙏")),
    ("🔥💯🚀👏🙌💪⚡👍🏆😎", ("🔥🔥", "🙌🔥", "🚀", "💯", "🙏🔥")),
    ("😮😲🤯😳👀😱", ("🤯", "👀🔥", "😮🔥")),
)
_EMOJI_ANYWAY = ("❤️🙌", "🙏❤️", "🔥🙌", "🫶")


def emoji_answer(comment: str, url: str, recent=()) -> str:
    """The emoji answer to the emoji-only comment `comment` at `url`: one of its mood's answers, stable for the
    comment, never one of the last three answers `recent`."""
    marks = [(comment.find(mark), answers) for signs, answers in _EMOJI_MOODS for mark in signs if mark in comment]
    pool = min(marks, key=lambda found: found[0])[1] if marks else _EMOJI_ANYWAY
    fresh = [answer for answer in pool if answer not in list(recent)[:3]] or list(pool)
    return fresh[zlib.crc32(url.encode()) % len(fresh)]


def _text_refusal(url: str, text: str, previous: tuple) -> str:
    """The final text rules of a comment answer, on this draft; "" when they pass. Only a text refusal counts:
    the comment, the spacing and the rest are the send path's to judge."""
    verdict = reply_admission.judge_thanks(url, text, recent=previous)
    return verdict.reason if not verdict and verdict.refusal is Refusal.TEXT else ""
_done = {}  # comment URL -> monotonic time; disposable, the Replied store is the record
_reads = {}


def recent(limit=6):
    """The last thank-yous that shipped, newest first."""
    try:
        return tuple(engagement_log.recent_by_source(SOURCE, limit))
    except Exception:
        return ()


def _forget():
    now = time.monotonic()
    for store in (_done, _reads):
        for url, at in list(store.items()):
            if now - (at if store is _done else at[1]) > 86400:
                del store[url]


def hot(now=None):
    """Inside the first minutes after one of our video posts (Operator's coach, 2026-11-25:
    "first 30 minutes of a post, reply to every comment")."""
    minutes = settings.get("THANKS_HOT_MINUTES")
    if not minutes:
        return False
    try:
        from ..guards import active_hours
        from ..video import config as video_config
        stamp = now or active_hours.now_local()   # an aware datetime: a float raised and the fast pace never started
        last = video_config.legacy_usage(stamp)[1]
        # 2026-12-04: a studio post (Grok Imagine clip or news take) opens the same hot window.
        from ..guards import creative_store
        studio = creative_store.last_at() if settings.get("CREATIVE_ENABLED") else None
        if studio is not None:
            last = max(last or 0, studio.timestamp())
    except Exception:
        log.exception("[THANKS] Latest video post time unreadable; keeping the three-minute pace")
        return False
    return bool(last) and 0 <= stamp.timestamp() - last <= minutes * 60


_last_cycle = 0.0
_POSTS = {"urls": [], "at": 0.0}  # our commented posts, from one search, kept _POSTS_SECONDS
_POSTS_SECONDS = 1800
_QUIET: dict = {}  # "c<status id>" -> monotonic time before which that post's replies are not read again
_QUIET_SECONDS = 1800


def commented_posts() -> list:
    """Our own posts of the last two days that drew comments, most commented first: one X Top search
    `from:<us> -filter:replies min_replies:3`, kept half an hour.

    Operator, 2026-12-05: "there are so many replies on my posts that are not answered by bot like
    literally the top post that is close to 200k today", then "bot is not replying to all the replies we
    got". The mentions tab alone is flooded by answers to our own Replies in other threads (38 of the
    day's comment pages were refused as not first-level), and a viral post's comments fall out of it."""
    if _POSTS["at"] and time.monotonic() - _POSTS["at"] < _POSTS_SECONDS:
        return list(_POSTS["urls"])
    # 2026-12-12, 05:01 and 05:33: X's search limit refused this search ("Search waits (33 of 44 searches used")
    # and its empty answer was kept half an hour as "0 post(s) of ours with comments": no comment under our posts
    # was read from 04:55 to 07:25. A search that cannot run now keeps the last list and is tried at the next
    # pass, and it counts as a Reply search (answering our commenters comes first).
    with search_budget.for_replies():
        why = search_budget.refusal(2)
        if why:
            log.info("[THANKS] The search for our commented posts waits (%s); kept the last %d post(s).",
                     why, len(_POSTS["urls"]))
            return list(_POSTS["urls"])
        since = (active_hours.now_local() - timedelta(days=2)).date().isoformat()
        try:
            found = scraper.scrape_x_search(f"from:{account.current().handle} -filter:replies min_replies:3 "
                                            f"since:{since}", max_tweets=20, tab="top") or []
        except OutsideActiveHours:
            raise
        except Exception:
            log.exception("[THANKS] The search for our commented posts failed")
            found = []
    if not found and _POSTS["urls"]:
        log.info("[THANKS] The search for our commented posts found nothing; kept the last %d post(s), "
                 "tried again at the next pass.", len(_POSTS["urls"]))
        return list(_POSTS["urls"])
    own, rows = account.own_handles(), {}
    for tweet in found:
        url = x_urls.canonical_status_url(tweet.get("url", ""))
        if url and x_urls.author(url) in own and not tweet.get("is_reply"):
            rows[url] = tweet.get("replies") or 0
    urls = sorted(rows, key=lambda u: (-rows[u], -int(x_urls.status_id(u))))
    _POSTS.update(urls=urls, at=time.monotonic())
    log.info("[THANKS] %d post(s) of ours with comments, most commented first: %s", len(urls),
             ", ".join(f"{u} ({rows[u]})" for u in urls[:3]) or "none")
    return urls


def _post_comments(now) -> list:
    """The replies under our most commented posts: two posts a pass, each read at most every
    THANKS_POST_SCAN_MINUTES. Each reply is still checked on its own page before an answer.

    Only a reply young enough to answer (THANKS_MAX_AGE_HOURS) is kept, and a post whose read finds none is left
    alone for half an hour: 2026-12-07, 20:00-20:28, three posts of December 6 were read thirteen times, 30 replies
    "not yet answered" every time, each past the 24 hours and dropped without a word, no answer at all, about a
    sixth of Safari's time. New comments on a resting post still come through the mentions tab."""
    urls, read = [], 0
    maximum_age = timedelta(hours=settings.get("THANKS_MAX_AGE_HOURS"))
    for post in commented_posts():
        if read >= 2:
            break
        key = "c" + x_urls.status_id(post)
        if _QUIET.get(key, 0.0) > time.monotonic():
            continue
        at = growth_store.list_read_at(key)
        if at is not None and now - at.astimezone(now.tzinfo) < timedelta(minutes=settings.get("THANKS_POST_SCAN_MINUTES")):
            continue
        growth_store.mark_list_read(key)
        read += 1
        # 2026-12-12, 13:55-15:25: no comment answered in 90 minutes. This list read ran at routine priority, which X's
        # page budget refuses from 55 of 85 loads; the Reply lanes kept the count above that ("X page waits (61 of
        # 85)", then "The page of <our post> did not open" five times). Comments on our posts come first (Benoit,
        # 2026-12-06): the list is read as the comment pages already are, at Reply priority.
        with work_priority.scope(work_priority.REPLY):
            found = growth_pages.comments(post)
        young = [url for url in found if (age := x_urls.age(url)) is not None and timedelta(0) <= age <= maximum_age]
        if not young:
            _QUIET[key] = time.monotonic() + _QUIET_SECONDS
            if found:
                log.info("[THANKS] The %d unanswered reply(ies) under %s are older than %d h: not read again for %d min.",
                         len(found), post, settings.get("THANKS_MAX_AGE_HOURS"), _QUIET_SECONDS // 60)
        urls += young
    return urls


def _candidates(now):
    """Replies under our commented posts first, then the mentions tab, read only when the pass still has room."""
    yield from _post_comments(now)
    yield ""  # the pass checks its room here, before the generator reads the mentions tab
    with work_priority.scope(work_priority.REPLY):  # read at Reply priority too (2026-12-12, see `_post_comments`)
        mentions = scraper.scrape_mentions(max_tweets=60)  # a viral post's first-level comments sit among many nested ones
    own = set(account.own_handles())
    deeper = elsewhere = 0
    for tweet in mentions:
        # 2026-12-13, 10:15-10:17: 9 of the 11 comments a pass opened were refused "not_first_level", each after a
        # page load: the mentions tab is mostly answers to our own Replies. X's own data for the card says which post
        # it answers and its thread's first post; a mention that answers anything but the first post of the thread,
        # or a post not ours, is no first-level comment on our post and is not opened. Without that data, it is.
        parent, root, author = tweet.get("reply_to", ""), tweet.get("thread", ""), tweet.get("reply_to_author", "")
        if parent and root and parent != root:
            deeper += 1
            continue
        if parent and author and author not in own:
            elsewhere += 1
            continue
        yield tweet.get("url", "")
    if deeper or elsewhere:
        log.info("[THANKS] Mentions not opened: %d deeper in a thread, %d under a post not ours.", deeper, elsewhere)


def run_thanks_cycle():
    """Scheduled every minute: a full pass every three, every minute while a post is fresh."""
    global _last_cycle
    profile = account.current()
    if not profile.thank_commenters:
        return 0
    require_active()
    fresh = hot()
    if not fresh and time.monotonic() - _last_cycle < 170:
        return 0
    _last_cycle = time.monotonic()
    per_cycle = 10 if fresh else settings.get("THANKS_PER_CYCLE")
    _forget()
    maximum_age = timedelta(hours=settings.get("THANKS_MAX_AGE_HOURS"))
    shipped = reads = hearts = closed = 0
    seen, skipped = set(), Counter()
    for raw in _candidates(active_hours.now_local()):
        if shipped >= per_cycle or reads >= 2 * per_cycle:
            break
        url = x_urls.canonical_status_url(raw or "")
        age = x_urls.age(url) if url else None
        if not url or url in seen or url in _done or age is None or not timedelta(0) <= age <= maximum_age:
            continue
        seen.add(url)
        verdict = reply_admission.judge_comment(url)
        if verdict.refusal is Refusal.ALREADY_REPLIED:
            # We answered this comment before: it is not a follow-up to heart and there is nothing to read.
            # 2026-12-05, 20:38-20:46: X does not always draw our answer under a comment on the post's page, so
            # after each restart a pass re-opened the comments it had answered (14 read, 1 answered).
            _done[url] = time.monotonic()
            closed += 1
            continue
        # Operator, 2026-12-04: a follow-up to one of our Replies is hearted, never answered; the
        # per-author and daily Reply limits that stop a thank-you do not stop a heart.
        may_heart = settings.get("THANKS_HEART_FOLLOW_UPS") and (
            bool(verdict) or verdict.refusal in (Refusal.DEBATE_TURN_CAP, Refusal.DAILY_CAP))
        if not verdict and not may_heart:
            skipped[verdict.refusal.name.lower()] += 1
            if verdict.refusal.definitive:
                _done[url] = time.monotonic()
            continue
        # An unreadable page is retried on two later cycles, then left alone.
        tries = _reads.get(url, (0, 0))[0]
        if tries >= 3:
            _done[url] = time.monotonic()
            continue
        reads += 1
        _reads[url] = (tries + 1, time.monotonic())
        # 2026-12-05: at routine priority each comment page waited behind the feed reads (three answers in
        # thirteen minutes on a post with 197 replies); a comment on our post is read as a Reply is.
        with work_priority.scope(work_priority.REPLY):
            page = twitter_client.read_comment(url)
        if page.get("follow_up"):
            _done[url] = time.monotonic()
            if may_heart:
                hearted = twitter_client.heart_follow_up(url)
                hearts += bool(hearted)
            continue
        if not verdict:
            skipped[verdict.refusal.name.lower()] += 1
            if verdict.refusal.definitive:
                _done[url] = time.monotonic()
            continue
        if page.get("already_replied") or (page and not page.get("text", "").strip()):
            _done[url] = time.monotonic()
            closed += 1
            continue
        if not page:
            skipped["not under our post or not loaded"] += 1
            continue  # a plain mention, a deeper thread, or a page that did not load
        previous = recent()
        if content_guard.wordless(page["text"]):
            # 2026-12-13, Benoit: "when people reply to our post with smileys or emoticons let's reply also with
            # smileys or emoticons" (2026-12-12, an emoji-only comment was liked only). `thank_commenter` likes it
            # first, as every comment it answers.
            generation = SimpleNamespace(outcome=Outcome.WRITTEN, text=emoji_answer(page["text"], url, previous),
                                         provider="", model="emoji")
        else:
            fields = {
                "thanks_style": ("The Operator's style for these replies: " + profile.thanks_style) if profile.thanks_style else "",
                "recent": ", ".join(repr(text) for text in previous) or "none yet",
                "max_words": reply_admission.THANKS_MAX_WORDS, "max_chars": reply_admission.THANKS_MAX_CHARS}
            generation = reply_generator.generate(CALL, author=verdict.author, text=page["text"], context=page["parent_text"],
                                                  fields=fields)
            if generation.outcome is Outcome.WRITTEN and (why := _text_refusal(url, generation.text, previous)):
                # 2026-12-07, 04:14: "Wonders, plus a full dance number 😂" read as French ("plus") and the comment got
                # no answer. Replies get one rewrite told why (2026-12-04); a comment answer now does too.
                log.info("[THANKS] Draft for %s would be refused (%s): one rewrite.", url, why)
                retry = {**fields, "thanks_style": (fields["thanks_style"] + "\nYOUR FIRST ANSWER WAS REFUSED (" + why
                                                    + "). Do not reuse its wording: "
                                                    + json.dumps(generation.text, ensure_ascii=False)
                                                    + ". Write a different short answer in plain English.").strip()}
                generation = reply_generator.generate(CALL, author=verdict.author, text=page["text"],
                                                      context=page["parent_text"], fields=retry)
        if generation.outcome is not Outcome.WRITTEN:
            skipped["model " + generation.outcome.name.lower()] += 1
            if generation.outcome is Outcome.DECLINED:
                _done[url] = time.monotonic()  # the model declined this comment: never ask again
                # 2026-12-07, 05:48: the model declined 8 of 13 comments under our 36.5K-view post and nothing said
                # what they were; the comment is logged so a wrong SKIP can be seen.
                log.info("[THANKS] The model declined @%s's comment %s: %r", verdict.author, url, page["text"][:160])
            continue
        try:
            with reply_pipeline.reply_slot("THANKS", url):
                outcome = twitter_client.thank_commenter(url, generation.text, expected_text=page["text"], recent=previous)
        except (OutsideActiveHours, StateUnreadable):
            raise
        except Exception:
            log.exception("[THANKS] Reply failed for %s", url)
            skipped["send error"] += 1
            continue
        if outcome or outcome.value == "unconfirmed":
            _done[url] = time.monotonic()  # a spacing refusal or a failed step is tried again later
        if not outcome:
            skipped["send " + outcome.value] += 1
        if outcome:
            shipped += 1
            try:
                engagement_log.log_reply(url, generation.text, "reply", source=f"{SOURCE}/{verdict.author}",
                                         provider=generation.provider, model=generation.model, parent_text=page["text"])
            except Exception:
                log.exception("[THANKS] Engagement log failed for a shipped Reply %s", url)
    if shipped or reads or closed:
        log.info("[THANKS] %d comment(s) read, %d thanked, %d already answered, %d follow-up(s) hearted%s.",
                 reads, shipped, closed, hearts,
                 "; not answered: " + ", ".join(f"{why} {n}" for why, n in skipped.most_common()) if skipped else "")
    return shipped
