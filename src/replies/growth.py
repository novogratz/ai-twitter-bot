"""Growth (Operator, 2026-12-05): follow relevant big accounts, and big accounts that engage with us.

"Try to find relevant accounts to follow everyday like 10 to 20 the best ones and follow them + like
and comment their pin post + like another post of them. Do it at different time of the day", then
"when big accounts or verified accounts like or retweet our posts, we make sure we follow them + we like
and reply on top of their pin post and we like a random post relevant in their home page".

One account at a time, every GROWTH_MINUTES: an account still being worked on goes first (a follow
held by the ten-minute spacing is tried again), then a big or verified account that liked or reposted
one of our posts, then a relevant pick when the day's picks are behind an even spread across 07:00 to
21:30. Each account gets, in order: the follow (follow_account, every follow cap), a like on its pinned
post, one Reply on it (the ordinary Reply pipeline and its final checks), and a like on one other recent
post, a relevant one first. Picks come from the authors our Replies already read: AI bios, at least
FOLLOW_MIN_FOLLOWERS followers, mid-size accounts before giants.
"""
import math
from datetime import datetime, timedelta

from ..core import account, courtesy, settings, work_priority
from ..core.logger import log
from ..guards import active_hours, creative_store, follow_policy, growth_store
from ..guards.reply_admission import is_blocked_account
from . import reply_pipeline
from ..x import growth_pages, twitter_client, x_urls

def _reply_call(_author: str):
    # Broad mode drafts with its own style cards; a job still declares its ReplyCall (2026-12-05: with
    # None the pipeline raised "a job without a ReplyCall needs candidates that carry their reply").
    from .curated import CALL
    return CALL


JOB = reply_pipeline.Job("growth", "GROWTH", reply_call=_reply_call)
QUOTES_JOB = reply_pipeline.Job("quotes", "QUOTES", reply_call=_reply_call)
STEPS = ("follow", "pinned_like", "pinned_reply", "other_like")
DAY_START, DAY_END = 7.0, 21.5  # the even spread of the day's picks, Toronto hours
_state = {"scan_at": -1e9}


def enabled() -> bool:
    return bool(settings.get("GROWTH_FOLLOW_ENABLED"))


# --- one account ---------------------------------------------------------------

def _other_post(row: dict, posts: list) -> str:
    """One recent post to like besides the pinned one: a relevant one first; a pick may fall back to
    its newest post outside the excluded topics, an engaged account only gets a relevant one."""
    off = account.current().relevance.off_topic
    fresh = [p for p in posts if p.get("url") and not p.get("liked") and not off.search(p.get("text", ""))]
    relevant = [p for p in fresh if account.matches_niche(p.get("text", ""))]
    chosen = (relevant or (fresh if row.get("reason") == "pick" else []))[:1]
    return chosen[0]["url"] if chosen else ""


def _like(handle: str, url: str, step: str) -> None:
    courtesy.allow(url, ("like",))
    outcome = twitter_client.like_courtesy_post(url)
    growth_store.mark(handle, step, getattr(outcome, "value", str(outcome)))
    log.info("[GROWTH] @%s %s: %s %s", handle, step.replace("_", " "), getattr(outcome, "value", outcome), url)


def _reply(handle: str, url: str) -> None:
    courtesy.allow(url)
    with work_priority.scope(work_priority.REPLY):
        page = twitter_client.read_reply_source(url)
    if not page or not page.get("text"):
        growth_store.mark(handle, "pinned_reply", "unreadable")
        log.info("[GROWTH] @%s pinned post unreadable: %s", handle, url)
        return
    candidate = reply_pipeline.Candidate(url, page["text"], f"GROWTH/{handle}", likes=page.get("likes"),
                                         views=page.get("views"),
                                         note=(f"this is @{handle}'s pinned post and we just followed them. React to "
                                               "it like a warm new fan: short and casual, about what the post says."))
    cycle = reply_pipeline.Cycle()
    shipped = reply_pipeline.run(JOB, [candidate], cycle, max_generations=1)
    growth_store.mark(handle, "pinned_reply", "shipped" if shipped else
                      ("not sent: " + ", ".join(cycle.refusals)) if cycle.refusals else "declined")
    log.info("[GROWTH] @%s pinned Reply %s%s", handle, "sent" if shipped else "not sent",
             f" ({dict(cycle.refusals)})" if cycle.refusals else "")


def work_on(handle: str) -> bool:
    """Run the next steps for one picked account; False when its follow waits for the follow budget."""
    row = growth_store.picks().get(handle) or {}
    done = row.get("done", {})
    if "follow" not in done:
        outcome = twitter_client.follow_account(handle)
        if outcome in (twitter_client.FollowOutcome.TOO_SOON, twitter_client.FollowOutcome.CAP_REACHED):
            log.info("[GROWTH] @%s follow waits (%s).", handle, outcome.value)
            return False
        growth_store.mark(handle, "follow", outcome.value)
        log.info("[GROWTH] @%s follow: %s", handle, outcome.value)
        if outcome not in (twitter_client.FollowOutcome.FOLLOWED, twitter_client.FollowOutcome.ALREADY_FOLLOWED):
            for step in STEPS[1:]:
                growth_store.mark(handle, step, "skipped: not followed")
            return True
    pinned, other = row.get("pinned", ""), row.get("other", "")
    if "pinned_like" not in done:
        if pinned:
            _like(handle, pinned, "pinned_like")
        else:
            growth_store.mark(handle, "pinned_like", "no pinned post")
    if "pinned_reply" not in done:
        if pinned:
            _reply(handle, pinned)
        else:
            growth_store.mark(handle, "pinned_reply", "no pinned post")
    if "other_like" not in done:
        if other:
            _like(handle, other, "other_like")
        else:
            growth_store.mark(handle, "other_like", "no relevant post")
    return True


def _start(handle: str, why: str, page: dict, source: str) -> bool:
    growth_store.add(handle, why, page.get("followers"), source)
    pinned = (page.get("pinned") or {}).get("url", "")
    other = _other_post({"reason": why}, page.get("posts") or [])
    growth_store.note(handle, pinned=pinned, other=other)
    log.info("[GROWTH] Picked @%s (%s, %s followers%s) from %s; pinned %s, other %s", handle, why,
             page.get("followers"), ", verified" if page.get("verified") else "", source, pinned or "none", other or "none")
    return work_on(handle)


def _unfinished() -> str:
    for handle, row in growth_store.picks().items():
        done = row.get("done", {})
        try:
            age = active_hours.now_local() - datetime.fromisoformat(row["at"])
        except (KeyError, TypeError, ValueError):
            continue
        if age < timedelta(hours=12) and any(step not in done for step in STEPS):
            return handle
    return ""


# --- finding accounts --------------------------------------------------------------

def _eligible(handle: str) -> bool:
    handle = (handle or "").lower()
    if not handle or handle in account.own_handles() or is_blocked_account(handle):
        return False
    try:
        if handle in {h.lower() for h in follow_policy.followed()}:
            return False
    except Exception:
        return False
    return not growth_store.considered(handle)


def _our_recent_posts(now) -> list:
    """Our posts of the last 36 hours the routine knows: studio and face-swap posts, and every post
    the half-hourly report last read on our profile (manual ones included)."""
    from ..x import reply_metrics
    urls = {}
    for row in creative_store.recent("", 200):
        url = x_urls.canonical_status_url(row.get("url") or "")
        at = x_urls.posted_at(url) if url else None
        if at and now - at < timedelta(hours=36):
            urls[url] = row.get("kind", "")
    for row in reply_metrics.last_own_posts():
        url = x_urls.canonical_status_url(row.get("url") or "")
        at = x_urls.posted_at(url) if url else None
        if at and now - at < timedelta(hours=36):
            urls.setdefault(url, "manual")
    return sorted(urls, key=lambda u: int(x_urls.status_id(u)), reverse=True)


def _engaged_candidate(now) -> tuple:
    """(handle, post) for a verified account that liked or reposted one of our posts, or ("", "")."""
    if growth_store.started_today("engaged", now) >= settings.get("FOLLOWBACK_BIG_PER_DAY"):
        return "", ""
    import time
    if time.monotonic() - _state["scan_at"] < settings.get("FOLLOWBACK_SCAN_MINUTES") * 60:
        return "", ""
    _state["scan_at"] = time.monotonic()
    def due(url):
        read = growth_store.list_read_at(x_urls.status_id(url))
        return read is None or now - read.astimezone(now.tzinfo) > timedelta(hours=2)
    for url in [u for u in _our_recent_posts(now) if due(u)][:2]:
        growth_store.mark_list_read(x_urls.status_id(url))
        people = growth_pages.engagers(url, "likes") + growth_pages.engagers(url, "retweets")
        for person in people:
            if person.get("verified") and not person.get("following") and _eligible(person["handle"]):
                return person["handle"], url
    return "", ""


def _pick_candidate(now) -> str:
    """A relevant big account among the authors our Replies read, when today's picks are behind."""
    target = settings.get("GROWTH_FOLLOWS_PER_DAY")
    hours = max(0.0, min(1.0, (now.hour + now.minute / 60 - DAY_START) / (DAY_END - DAY_START)))
    if growth_store.started_today("pick", now) >= min(target, math.ceil(target * hours)):
        return ""
    from ..guards import reply_selection
    floor = settings.get("FOLLOW_MIN_FOLLOWERS")
    rows = [row for row in reply_selection.known_profiles()
            if type(row.get("followers")) is int and row["followers"] >= floor
            and account.engagement_allowed(row.get("bio", ""), profile=True) and _eligible(row.get("handle", ""))]
    # Mid-size accounts first: they notice a follow and a Reply; giants after them.
    rows.sort(key=lambda r: (r["followers"] > 1_000_000, -r["followers"]))
    return rows[0]["handle"] if rows else ""


def run_growth_cycle() -> int:
    """Scheduled every GROWTH_MINUTES in its own worker: one account at most per run."""
    if not enabled() or not active_hours.is_active():
        return 0
    now = active_hours.now_local()
    if handle := _unfinished():
        return int(work_on(handle))
    handle, source = _engaged_candidate(now)
    why = "engaged"
    if not handle:
        handle, source, why = _pick_candidate(now), "Reply authors", "pick"
    if not handle:
        return 0
    page = growth_pages.profile(handle)
    floor = settings.get("FOLLOWBACK_BIG_MIN_FOLLOWERS" if why == "engaged" else "FOLLOW_MIN_FOLLOWERS")
    if not page or type(page.get("followers")) is not int or page["followers"] < floor or page.get("following"):
        growth_store.consider(handle, "profile unreadable, too small or already followed")
        log.info("[GROWTH] @%s passed over (%s followers, following=%s, need %d).", handle,
                 (page or {}).get("followers"), (page or {}).get("following"), floor)
        return 0
    if why == "engaged" and not page.get("verified") and page["followers"] < settings.get("FOLLOW_MIN_FOLLOWERS"):
        growth_store.consider(handle, "neither verified nor big")
        return 0
    return int(_start(handle, why, page, source))


# --- quotes of our posts -------------------------------------------------------------

def _quote_posts(now) -> list:
    """Our posts whose quotes are due a read: the most viewed first (the half-hourly report's counts),
    then the newest, each read at most every QUOTE_SCAN_MINUTES."""
    from ..x import reply_metrics
    views = {x_urls.canonical_status_url(r.get("url") or ""): r.get("views") or 0 for r in reply_metrics.last_own_posts(6 * 3600)}
    due = []
    for url in _our_recent_posts(now):
        read = growth_store.list_read_at("q" + x_urls.status_id(url))
        if read is None or now - read.astimezone(now.tzinfo) >= timedelta(minutes=settings.get("QUOTE_SCAN_MINUTES")):
            due.append(url)
    return sorted(due, key=lambda u: (-(views.get(u) or 0), -int(x_urls.status_id(u))))


def _thank_quote(url: str, row: dict) -> int:
    """Like the quote, then answer it once through the Reply pipeline; 1 when a step shipped."""
    handle = x_urls.author(url)
    done = row.get("done", {})
    courtesy.allow(url)
    worked = 0
    if "like" not in done:
        outcome = twitter_client.like_courtesy_post(url)
        growth_store.mark_quote(url, "like", getattr(outcome, "value", str(outcome)))
        worked |= bool(outcome)
        log.info("[QUOTES] @%s quote like: %s %s", handle, getattr(outcome, "value", outcome), url)
    if "reply" not in done:
        with work_priority.scope(work_priority.REPLY):
            page = twitter_client.read_reply_source(url)
        if not page or not page.get("text"):
            growth_store.mark_quote(url, "reply", "unreadable")
            log.info("[QUOTES] @%s quote unreadable: %s", handle, url)
            return worked
        ours = (row.get("of_text") or "").strip()
        candidate = reply_pipeline.Candidate(
            url, page["text"], f"QUOTES/{handle}", likes=page.get("likes"), views=page.get("views"),
            note=("this post QUOTES OUR OWN post" + (f" ({ours[:160]!r})" if ours else "") + ": they shared our "
                  "clip with their own comment. Answer their comment like a friend thanking them: short, warm, "
                  "playful; never describe our clip as someone else's work."))
        cycle = reply_pipeline.Cycle()
        shipped = reply_pipeline.run(QUOTES_JOB, [candidate], cycle, max_generations=1)
        growth_store.mark_quote(url, "reply", "shipped" if shipped else
                                ("not sent: " + ", ".join(cycle.refusals)) if cycle.refusals else "declined")
        log.info("[QUOTES] @%s quote Reply %s%s: %s", handle, "sent" if shipped else "not sent",
                 f" ({dict(cycle.refusals)})" if cycle.refusals else "", url)
        worked |= bool(shipped)
    return int(worked)


def run_quotes_cycle() -> int:
    """Operator, 2026-12-05: "please reply to people quote retweeting my bangers and like it bro".

    Each quote of one of our posts (last 36 hours) is liked and answered once. Pending quotes first, then
    up to two quotes lists read a turn; a turn handles up to QUOTE_THANKS_PER_CYCLE quotes."""
    if not settings.get("QUOTE_THANKS_ENABLED") or not active_hours.is_active():
        return 0
    now = active_hours.now_local()
    limit = settings.get("QUOTE_THANKS_PER_CYCLE")
    handled = worked = 0
    for url, row in growth_store.quotes_pending(now):
        if handled >= limit:
            return worked
        handled += 1
        worked += _thank_quote(url, row)
    own = account.own_handles()
    for post in _quote_posts(now)[:2]:
        growth_store.mark_list_read("q" + x_urls.status_id(post))
        texts = {x_urls.canonical_status_url(r.get("url") or ""): r.get("caption", "") for r in creative_store.recent("", 200)}
        for quote in growth_pages.quotes(post):
            url = x_urls.canonical_status_url(quote.get("url") or "")
            handle = x_urls.author(url) if url else ""
            age = x_urls.age(url) if url else None
            if (not handle or handle in own or is_blocked_account(handle) or url in growth_store.quotes()
                    or age is None or age > timedelta(hours=48)):
                continue
            growth_store.add_quote(url, post, quote.get("text", ""))
            growth_store.note_quote(url, of_text=texts.get(post, ""))
            log.info("[QUOTES] New quote of %s by @%s: %s %r", post, handle, url, (quote.get("text") or "")[:80])
            if handled < limit:
                handled += 1
                worked += _thank_quote(url, growth_store.quotes().get(url, {}))
    return worked
