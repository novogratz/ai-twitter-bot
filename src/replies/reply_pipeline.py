"""Reply pipeline: a job's candidates in, shipped Replies out.

A job keeps its sub-sources (what it scrapes), its declaration to the Reply
source (`reply_source`), which selects its candidates among the scraped posts,
its budgets and its ReplyCall; the jobs not yet moved to the Reply source
still select their candidates themselves. Everything between a candidate and
a logged Reply happens here, the same way for every job: Reply admission
before the model call, the posts each job sets aside until restart, the
rate-limit stop, the spacing wait of the pipelined jobs, the write through
`twitter_client.reply_to_tweet`, and the engagement log after a shipped Reply
only.

Only `OutsideActiveHours` and `StateUnreadable` end a cycle: the first is
bedtime or a stop request, the second a state file no Reply can ship
without. Any other error in a scrape, a generation or a write is logged and
leaves the post replayable.
"""
import random
import re
import time
import traceback
from contextlib import contextmanager
from contextvars import copy_context
from collections import Counter
from dataclasses import dataclass, field, replace
from typing import Callable

from ..core import account, engagement_log, reply_wording, work_priority, video_pressure, reply_diagnostics, settings
from ..core.humanizer import humanize
from ..core.logger import log
from ..core.pattern_tags import extract_pattern
from ..core.state_errors import StateUnreadable
from ..guards import action_guard
from ..guards.active_hours import OutsideActiveHours, require_active, reply_activity
from ..guards.reply_admission import Refusal, Verdict, judge_parent
from ..x import twitter_client, x_urls
from . import reply_style
from . import reply_generator
from .reply_generator import Generation, Outcome, ReplyCall


@dataclass(frozen=True)
class Job:
    """How one Reply job runs its candidates."""
    # Jobs with the same name share the posts they set aside.
    name: str
    label: str  # the log prefix, "EARLYBIRD", "SEARCH-HOT"…
    # The ReplyCall for the author Reply admission read from the status URL;
    # None for a job whose candidates carry their reply text.
    reply_call: Callable[[str], ReplyCall] | None
    debate_turn: bool = False
    # Generate the next candidate while this one posts, and wait out the
    # Reply spacing before each send (#131). Every job takes a send turn and
    # waits; pipelining only changes whether generation overlaps posting.
    pipelined: bool = False
    # Seconds slept after a shipped Reply, drawn in this range.
    pause: tuple[int, int] = (0, 0)
    # Reply text lengths the job sends, after humanize.
    text_bounds: tuple[int, int] | None = None


@dataclass(frozen=True)
class Candidate:
    """A post a job wants to answer, past the job's own filters."""
    url: str
    text: str
    source: str  # the engagement log tag, "EARLYBIRD/sama"
    context: str = ""  # the post the parent answers (replyback)
    # Reply text the reply search wrote while finding the post: no generation.
    reply: str = ""
    pattern: str = ""
    provider: str = ""  # the provider and model that wrote `reply`
    model: str = ""
    is_reply: bool = False
    gif: str = ""  # a reaction GIF search for the composer; best effort, never required
    coach: str = ""  # the Operator's coach's suggested Reply for this post (2026-12-04); final checks still apply
    queued_at: float = field(default_factory=time.monotonic, compare=False, repr=False)
    expires_at: float | None = None  # buffered source freshness, never a posting claim
    likes: int | None = None  # observed parent counter; missing is unknown
    views: int | None = None  # observed parent reach, never an author follower count
    # What the draft must know that the post cannot show (2026-12-05: "they quoted our own post",
    # "this is the pinned post of an account we just followed"); a drafting hint, never a lift.
    note: str = ""


@dataclass
class Cycle:
    """One pass of a job, across its pipeline runs."""
    tried: set = field(default_factory=set)  # admitted this cycle, in memory only
    rate_limited: bool = False
    refusals: Counter = field(default_factory=Counter)  # Reply admission refusals by value
    completed: set = field(default_factory=set)  # resolved source work for the disposable buffer
    offered: int = 0  # candidates handed to admission


def _why(verdict) -> str:
    """The funnel's name for a refusal: its value, or its own reason for the two values that stand for many rules
    (2026-12-09: "no explicit request for this Account's help" carried every curated source rule, "daily Reply cap
    reached" the one Reply per author a day)."""
    if verdict.refusal in (Refusal.NOT_INVITED, Refusal.DAILY_CAP) and verdict.reason:
        return re.sub(r"\s*\([^)]*\d[^)]*\)", "", verdict.reason).strip()[:70]
    return verdict.refusal.value


def funnel(cycle: Cycle) -> str:
    """Where a cycle's candidates went, for its closing log line (2026-12-09: the pipeline counted its refusals and
    never said them, so a lane that read dozens of posts and sent nothing could not be diagnosed)."""
    dropped = ", ".join(f"{why} {n}" for why, n in cycle.refusals.most_common())
    return f"{cycle.offered} candidate(s)" + (f"; dropped: {dropped}" if dropped else "")


# Posts each job is done with until restart, by job name: definitive Reply
# admission refusals, before the generation or at the write (a Reply that
# names a Respected account), posts the model declined, posts answered. Temporary
# refusals, failed generations and failed writes stay replayable.
_skipped: dict[str, set] = {}

_SPACING_WAIT_SLICE_SECONDS = 1.0
_sleep = time.sleep
_SEND_LOCK = work_priority.PriorityLock(check=lambda: require_active())


@contextmanager
def _send_turn():
    """Serialize wait + submit across Reply jobs, without holding Safari while waiting."""
    with reply_diagnostics.measure("send_queue_wait"):
        _SEND_LOCK.acquire()
    try:
        require_active()
        yield
    finally:
        if _SEND_LOCK.owned():
            _SEND_LOCK.release()


@contextmanager
def reply_slot(label: str, url: str, priority=work_priority.WATCH):
    """Hold the Reply send turn at `priority` and wait out the Reply spacing, for a sender outside the
    pipeline. Operator, 2026-12-05, on our top post's comments: "there are so many replies on my posts
    that are not answered by bot": a comment answer gave up "too soon after the last Reply" whenever an
    ordinary Reply had taken the slot; it now waits for the next slot, ahead of ordinary Replies."""
    with work_priority.scope(priority), _send_turn():
        _wait_out_reply_spacing(label, url)
        yield


@reply_activity()
def run(job: Job, candidates, cycle: Cycle, *, max_generations: int | None = None,
        max_shipped: int | None = None, ordinary_priority: bool = False) -> int:
    """Order a job's candidates without changing admission or its write priority.

    `max_generations` bounds the candidates admitted (the generations paid),
    `max_shipped` the Replies shipped. Nothing is admitted once
    `cycle.rate_limited` is set. A job without a ReplyCall takes only
    candidates that carry their reply: ValueError before any admission."""
    candidates = prioritize(candidates, ordinary=ordinary_priority, diversify_authors=ordinary_priority)
    if job.reply_call is None:
        candidates = list(candidates)
        if any(not c.reply and not c.coach for c in candidates):
            raise ValueError(f"[{job.label}] a job without a ReplyCall needs candidates that carry their reply")
    if job.pipelined:
        return _run_pipelined(job, iter(candidates), cycle, max_generations, max_shipped)
    shipped = generations = 0
    for candidate in candidates:
        if cycle.rate_limited or _reached(generations, max_generations) or _reached(shipped, max_shipped):
            break
        author = _admit(job, candidate, cycle)
        if author is None:
            continue
        generations += 1
        try:
            candidate = _prepare_source(job, candidate, cycle)
            if candidate is None:
                continue
            generation = _generate(job, candidate, author)
        except (OutsideActiveHours, StateUnreadable):
            raise
        except Exception:
            traceback.print_exc()  # a failed generation: the post stays replayable
            continue
        if generation.outcome is Outcome.RATE_LIMITED:
            _stop_for_rate_limit(job, cycle)
            break
        shipped += _send(job, candidate, author, generation)
        cycle.completed.add(candidate.url)
    return shipped


def priority_authors():
    """The operator-designated large-account group, only when enabled."""
    if not settings.get("REPLY_PRIORITIZE_LARGE_ACCOUNTS"):
        return set()
    return {handle.lower().lstrip("@") for handle in account.current().network.big_ai_hype}


def prioritize(candidates, *, diversify_authors=False, ordinary=False):
    """Preserve ordinary freshness ranking through buffered dispatch.

    For You discovery shares the source's engagement-per-minute ranking.
    Author diversity stays within each freshness/known-like tier. Otherwise,
    ordinary buffers retain their configured-author and observed-view ordering;
    default/watched jobs keep their stable like preference.
    """
    if (ordinary and settings.get("REPLY_BROAD_DISCOVERY")
            and settings.get("REPLY_FOR_YOU_FIRST")):
        # Import here: reply_source constructs this module's Candidate type.
        from .reply_source import hot_source_sort_key
        ranked = sorted(((hot_source_sort_key(candidate.url, likes=candidate.likes,
                                              views=candidate.views), candidate)
                         for candidate in candidates), key=lambda row: row[0])
        if not diversify_authors:
            return [candidate for _, candidate in ranked]
        seen = Counter()

        def fresh_key(row):
            rank, candidate = row
            author = x_urls.author(candidate.url) or candidate.url
            tier = rank[:2]
            occurrence = seen[(*tier, author)]
            seen[(*tier, author)] += 1
            return (*tier, occurrence, *rank[2:])

        return [candidate for _, candidate in sorted(ranked, key=fresh_key)]

    threshold = settings.get("REPLY_PREFERRED_MIN_LIKES")
    large = priority_authors() if ordinary else set()
    seen = Counter()

    def reach(candidate):
        views = candidate.views if type(candidate.views) is int and candidate.views >= 0 else None
        return (views is None, -(views if views is not None else 0))

    if ordinary:
        # Assign each author's first round to their strongest observed post.
        candidates = sorted(candidates, key=reach)

    def key(candidate):
        preference = bool(threshold and (candidate.likes is None or candidate.likes < threshold))
        author = x_urls.author(candidate.url) or candidate.url
        leading = (author not in large, preference) if large else (preference,)
        if not diversify_authors:
            return (*leading, *(reach(candidate) if ordinary else ()), 0)
        group = (*leading, author)
        occurrence = seen[group]
        seen[group] += 1
        return (*leading, occurrence, *(reach(candidate) if ordinary else ()))

    return sorted(candidates, key=key)


def scrape(label: str, what: str, read: Callable[..., list | None], *args, **kwargs) -> list:
    """A job's scrape, `read(*args, **kwargs)`. A failed one reads as nothing
    found; bedtime and an unreadable state file end the cycle."""
    from ..x import search_budget
    start = time.monotonic()
    try:
        with search_budget.for_replies():
            found = read(*args, **kwargs) or []
    except (OutsideActiveHours, StateUnreadable):
        reply_diagnostics.record("discovery", "interrupted", time.monotonic() - start)
        raise
    except Exception:
        reply_diagnostics.record("discovery", "failed", time.monotonic() - start)
        log.info(f"[{label}] Scrape failed for {what}:")
        traceback.print_exc()
        return []
    reply_diagnostics.record("discovery", "results" if found else "empty", time.monotonic() - start, len(found))
    return found


def _reached(count: int, bound: int | None) -> bool:
    return bound is not None and count >= bound


def _set_aside(job: Job) -> set:
    # replyback_job and babysit_job share this set from two scheduler
    # threads, and a post can pass both check-then-add races. Tolerated:
    # reply_to_tweet claims the Replied store and refuses the second Reply,
    # so the worst case is one generation paid twice.
    return _skipped.setdefault(job.name, set())


def _admit(job: Job, candidate: Candidate, cycle: Cycle) -> str | None:
    """Reply admission, just before the model call: it re-reads the Replied
    store, so a post another job answered since the scrape is dropped here,
    not after a paid generation. Returns the author it read, or None."""
    require_active()
    url = candidate.url
    cycle.offered += 1
    if url in cycle.tried or url in _set_aside(job):
        if url in _set_aside(job):
            cycle.completed.add(url)
        reply_diagnostics.record("admission", "already_seen")
        cycle.refusals["set aside before"] += 1
        return None
    verdict = _parent_verdict(job, candidate)
    if not verdict:
        reply_diagnostics.record("admission", verdict.refusal.name.lower())
        cycle.refusals[_why(verdict)] += 1
        if candidate.coach or job.name in ("growth", "quotes"):
            log.info("[%s] Refused (%s): %s", job.label, verdict.reason, url)
        if verdict.refusal.definitive:
            _set_aside(job).add(url)
            cycle.completed.add(url)
        if verdict.refusal is Refusal.STALE_CANDIDATE:
            cycle.completed.add(url)
        log.debug(f"[{job.label}] Not admitted ({verdict.refusal.value}: {verdict.reason}): {url}")
        return None
    # In memory only: the chokepoint claims the Replied store itself and
    # refuses anything already in it (2026-06-05 premark bug).
    cycle.tried.add(url)
    reply_diagnostics.record("admission", "admitted")
    return verdict.author


def _parent_verdict(job: Job, candidate: Candidate):
    if candidate.expires_at is not None and time.time() >= candidate.expires_at:
        return Verdict(Refusal.STALE_CANDIDATE, "buffered source freshness expired")
    invited_only = settings.get("REPLY_INVITED_ONLY")
    if invited_only:
        from ..guards import reply_intent
        reply_intent.remember_opt_out(candidate.url, candidate.text)
        if why := reply_intent.source_refusal(candidate.url, candidate.text):
            return Verdict(Refusal.NOT_INVITED, why)
    verdict = judge_parent(candidate.url, debate_turn=job.debate_turn,
                           is_reply=candidate.is_reply or bool(candidate.context)
                           or (candidate.text.lstrip().startswith("@") and not invited_only))
    from ..guards import reply_selection
    topic_ok = (reply_selection.topic_allowed(candidate.url, candidate.text) if reply_selection.enabled()
                else account.engagement_allowed(candidate.text, url=candidate.url))
    if verdict and not topic_ok:
        return Verdict(Refusal.TOPIC, "source is outside the Account's engagement niche", verdict.author)
    minimum = reply_selection.minimum_likes()
    from ..core import courtesy
    if candidate.coach or courtesy.allowed(candidate.url, "reply"):
        # A coach pick is often minutes old on a big account; a courtesy Reply (a pinned post, a quote of
        # our own post, 2026-12-05) answers a person, not a popular post. Every other rule stays.
        minimum = 0
    if verdict and minimum and (type(candidate.likes) is not int or candidate.likes < minimum):
        return Verdict(Refusal.ENGAGEMENT, "at least the configured observed parent likes required", verdict.author)
    return verdict


def _prepare_source(job, candidate, cycle):
    """Bind generation to the full original, never a shortened search/feed card."""
    if not settings.get("REPLY_INVITED_ONLY"):
        return candidate
    from ..guards import reply_intent, reply_selection
    # 2026-12-07: the follower floor first (a cached count costs nothing): 22 small accounts in three hours had
    # their page opened, about 8 s of Safari each, only to be refused for it afterwards.
    if why := _audience_refusal(candidate):
        log.info("[%s] Author refused (%s): %s", job.label, why, candidate.url)
        cycle.refusals["author below follower floor"] += 1
        cycle.completed.add(candidate.url)
        return None
    # A candidate already found is ready work: its exact-source read goes before routine reads. 2026-12-07: at
    # routine priority each read waited one to three minutes behind face-swap searches, quote lists and reports,
    # and each Reply lane reads one candidate at a time (five Replies from 12:00 to 13:20). A routine waiter still
    # gets its turn after `work_priority.AGE_SECONDS`.
    with work_priority.scope(work_priority.WATCH if candidate.coach else work_priority.REPLY):
        page = twitter_client.read_reply_source(candidate.url)
    if not page or not page.get("text"):
        log.info("[%s] Exact full source unavailable: %s", job.label, candidate.url)
        cycle.refusals["full source unavailable"] += 1
        return None
    text = page["text"]
    reply_intent.remember_opt_out(candidate.url, text)
    # Already-generated bytes must stay bound to their original evidence.
    if candidate.reply and candidate.text.strip() != text.strip():
        cycle.refusals["prepared draft source changed"] += 1
        cycle.completed.add(candidate.url)
        return None
    if reply_selection.broad():
        lane = reply_selection.source_lane(candidate.url, text, candidate.source)
        reply_selection.remember(candidate.url, text, lane, page)
    refreshed = replace(candidate, text=text, likes=page.get("likes"), views=page.get("views"))
    from ..core import coach_picks
    if reply_selection.broad() and account.watched_url(candidate.url) and not coach_picks.picked(candidate.url):
        from ..guards import watch_curation
        # 2026-11-25: this still carried the old sixty seconds after the window became a setting.
        # 2026-12-07: never on a coach pick: the coach names the watched author's posts minutes or hours later, and
        # each report from 12:00 lost its Elon pick as "buffered source freshness expired".
        refreshed = replace(refreshed, expires_at=x_urls.posted_at(candidate.url).timestamp() + watch_curation.window())
    verdict = _parent_verdict(job, refreshed)
    if not verdict:
        log.info("[%s] Full source refused (%s): %s", job.label, verdict.reason, candidate.url)
        cycle.refusals[verdict.refusal.value] += 1
        cycle.completed.add(candidate.url)
        return None
    return refreshed


def _audience_refusal(candidate) -> str:
    """Broad mode's follower floor (Operator, 2026-12-05: "account >2000 followers")."""
    from ..guards import reply_selection
    from ..core import courtesy
    floor = settings.get("REPLY_BROAD_MIN_FOLLOWERS")
    if (not floor or not reply_selection.broad() or candidate.coach or account.watched_url(candidate.url)
            or courtesy.allowed(candidate.url, "reply")):
        return ""
    author = x_urls.author(candidate.url)
    with work_priority.scope(work_priority.REPLY):
        followers = reply_selection.profile(author, refresh=True).get("followers")
    if type(followers) is not int:
        return "author follower count unavailable"
    return "" if followers >= floor else f"{followers} followers, below {floor}"


def _generate(job: Job, candidate: Candidate, author: str) -> Generation:
    if (candidate.coach and settings.get("REPLY_CURATED_MODE") and settings.get("REPLY_BROAD_DISCOVERY")
            and not settings.get("COACH_VERBATIM")):
        # Operator, 2026-12-04: follow the coach, but its lines read like an analyst ("replies are too
        # robotics ... too long"): its angle goes into our own short, casual draft of the full source.
        log.info(f"[{job.label}] Generating reply for @{author} from the coach's angle...")
        with video_pressure.measure("generation"):
            return _broad_draft(job, candidate, author, hint=candidate.coach)
    if candidate.coach:
        return Generation(Outcome.WRITTEN, language="en", text=candidate.coach, provider="coach", model="")
    if candidate.reply:
        # The reply search prompt is English (LanguageRule.ENGLISH).
        return Generation(Outcome.WRITTEN, language="en", text=candidate.reply,
                          provider=candidate.provider, model=candidate.model)
    if settings.get("REPLY_BROAD_DISCOVERY") and account.watched_url(candidate.url):
        from ..guards import watch_curation
        selected = watch_curation.selected(candidate.url)
        if selected.get("text") == candidate.text and selected.get("reply"):
            return Generation(Outcome.WRITTEN, language="en", text=selected["reply"],
                              provider=selected.get("provider", ""), model=selected.get("model", ""))
        return Generation(Outcome.DECLINED, language="en")
    log.info(f"[{job.label}] Generating reply for @{author}...")
    with video_pressure.measure("generation"):
        if settings.get("REPLY_CURATED_MODE"):
            from ..guards import reply_selection
            from .curated import CALL
            if reply_selection.broad():
                return _broad_draft(job, candidate, author)
            return reply_generator.generate(CALL, author=author, text=candidate.text,
                        fields=reply_selection.draft_fields(candidate.url, candidate.text))
        return reply_generator.generate(job.reply_call(author), author=author, text=candidate.text,
                                        context=candidate.context)


def _draft_refusal(author: str, url: str, draft: str) -> str:
    """Final admission's text rules, on the exact text `_send` would ship; "" when they pass.

    Only a text refusal counts: every other verdict is the send path's to judge."""
    from ..guards.reply_admission import judge_text
    reply, _ = extract_pattern(draft)
    verdict = judge_text(author, reply_wording.apply(humanize(reply)),
                         manual_review=settings.get("REPLY_INVITED_ONLY"), source_url=url)
    return verdict.reason if not verdict and verdict.refusal is Refusal.TEXT else ""


def _broad_draft(job: Job, candidate: Candidate, author: str, hint: str = "") -> Generation:
    """One draft with its style card; a draft the final text rules would refuse gets one
    rewrite with the reason and a different card (Operator, 2026-12-04), instead of
    losing the candidate. A refused rewrite declines the post like a SKIP."""
    import json
    from ..guards import reply_selection
    from . import reply_style
    from .curated import BROAD_CALL
    import json as _json
    angle = ("\nYOUR COACH'S ANGLE FOR THIS POST (use the idea if it fits, never its wording; say it your own "
             "way, shorter and casual): " + _json.dumps(hint, ensure_ascii=False)) if hint else ""
    if candidate.note:
        angle += "\nCONTEXT FOR THIS POST: " + candidate.note
    fields = reply_style.styled(reply_selection.draft_fields(candidate.url, candidate.text), candidate.url)
    fields["style_card"] = fields.get("style_card", "") + angle
    first = reply_generator.generate(BROAD_CALL, author=author, text=candidate.text, fields=fields)
    if first.outcome is not Outcome.WRITTEN:
        return first
    why = _draft_refusal(author, candidate.url, first.text)
    if not why:
        return first
    reply_diagnostics.record("generation", "rewrite")
    log.info("[%s] Draft for @%s would be refused (%s): one rewrite.", job.label, author, why)
    retry = reply_style.styled(reply_selection.draft_fields(candidate.url, candidate.text), candidate.url,
                               exclude=(fields.get("style"),))
    retry["style_card"] = (retry.get("style_card", "") + angle + "\nYOUR FIRST DRAFT WAS REFUSED (" + why
                           + "). Do not reuse its wording: " + json.dumps(first.text, ensure_ascii=False)
                           + ". Write a different reply that avoids the problem.").strip()
    second = reply_generator.generate(BROAD_CALL, author=author, text=candidate.text, fields=retry)
    if second.outcome is Outcome.WRITTEN and (again := _draft_refusal(author, candidate.url, second.text)):
        log.info("[%s] Rewrite for @%s would be refused too (%s).", job.label, author, again)
        return Generation(Outcome.DECLINED, language=second.language)
    return second


def _stop_for_rate_limit(job: Job, cycle: Cycle) -> None:
    log.info(f"[{job.label}] LLM rate limit reached; stopping this cycle.")
    cycle.rate_limited = True


def _send(job: Job, candidate: Candidate, author: str, generation: Generation) -> int:
    """Send a generation that is not a rate limit; 1 when the Reply shipped."""
    url = candidate.url
    if generation.outcome is Outcome.DECLINED:
        log.info(f"[{job.label}] The model declined @{author}: set aside.")
        _set_aside(job).add(url)
        return 0
    if generation.outcome is not Outcome.WRITTEN:
        return 0  # a failed generation: the post stays replayable
    reply, pattern_id = extract_pattern(generation.text)
    reply = reply_wording.apply(humanize(reply))
    if job.text_bounds and not job.text_bounds[0] <= len(reply) <= job.text_bounds[1]:
        reply_diagnostics.record("send", "text_bounds")
        log.info(f"[{job.label}] Reply of {len(reply)} chars out of {job.text_bounds}: not sent.")
        return 0
    refusals = []
    try:
        # 2026-12-08, the Operator: "can you prioritize the grok bot coach": a coach pick sends as the watched author's.
        priority = (work_priority.WATCH if x_urls.author(url) in account.current().auto_engage_handles or candidate.coach
                    else work_priority.REPLY)
        with video_pressure.measure("send"), work_priority.scope(priority), _send_turn():
            # Another worker may have shipped while this draft generated or
            # queued. A duplicate must not spend a spacing gap ahead of a
            # useful new Reply. This is still the shared admission rule.
            verdict = _parent_verdict(job, candidate)
            if not verdict:
                reply_diagnostics.record("send", "parent_no_longer_admitted")
                if verdict.refusal.definitive:
                    _set_aside(job).add(url)
                log.info("[%s] Parent no longer admitted before spacing (%s): %s",
                         job.label, verdict.refusal.value, url)
                return 0
            with reply_diagnostics.measure("spacing_wait"):
                if (candidate.expires_at is not None and account.watched_url(url)
                        and action_guard.seconds_until_allowed(action_guard.REPLY, url)
                        >= candidate.expires_at - time.time()):
                    log.info("[%s] Watched Reply would miss its source deadline during pacing: %s", job.label, url)
                    return 0
                _wait_out_reply_spacing(job.label, url)
                _wait_for_page_budget(job.label)
            verdict = _parent_verdict(job, candidate)
            if not verdict:
                reply_diagnostics.record("send", "parent_no_longer_admitted")
                return 0
            log.info(f"[{job.label}] Replying to @{author} ({len(reply)} chars): {reply}")
            start = time.monotonic()
            try:
                source = {"expected_text": candidate.text} if settings.get("REPLY_INVITED_ONLY") else {}
                gif = candidate.gif or reply_style.gif_for(url, reply)
                if gif:
                    source["gif_query"] = gif
                shipped = twitter_client.reply_to_tweet(url, reply, debate_turn=job.debate_turn,
                                                        on_refused=refusals.append, **source)
            except (OutsideActiveHours, StateUnreadable):
                reply_diagnostics.record("send", "interrupted", time.monotonic() - start)
                raise
            except Exception:
                reply_diagnostics.record("send", "failed", time.monotonic() - start)
                raise
            reply_diagnostics.record("send", getattr(shipped, "value", "shipped" if shipped else "unconfirmed"),
                                     time.monotonic() - start)
    except (OutsideActiveHours, StateUnreadable):
        raise
    except Exception:
        log.info(f"[{job.label}] Reply failed for {url}:")
        traceback.print_exc()
        return 0
    if not shipped:
        # The chokepoint's outcome is logged there; no phantom log row.
        if any(refusal.definitive for refusal in refusals):
            log.info(f"[{job.label}] Reply admission refused @{author} for good "
                     f"({refusals[0].value}): set aside.")
            _set_aside(job).add(url)
        return 0
    _set_aside(job).add(url)
    video_pressure.observe("confirmed", time.monotonic() - candidate.queued_at, _SEND_LOCK.pending())
    try:
        engagement_log.log_reply(url, reply, "reply", source=candidate.source,
                                 pattern_id=pattern_id or candidate.pattern,
                                 provider=generation.provider, model=generation.model,
                                 parent_text=candidate.text)
    except Exception:
        log.info(f"[{job.label}] Engagement log failed for a shipped Reply {url}:")
        traceback.print_exc()
    if job.pause[1]:
        _sleep(random.randint(*job.pause))
    return 1


def _run_pipelined(job: Job, candidates, cycle: Cycle, max_generations: int | None,
                   max_shipped: int | None) -> int:
    """Reply N+1 generates (worker thread, no Safari lock) while reply N
    posts (2026-06-09, operator: "BOT REALLY SLOW... ACCELERATE"): a cycle
    takes about max(generation, post) per Reply instead of their sum."""
    from concurrent.futures import ThreadPoolExecutor

    shipped = submitted = 0

    def next_generation(pool):
        nonlocal submitted
        if cycle.rate_limited or _reached(submitted, max_generations) or _reached(shipped, max_shipped):
            return None
        for candidate in candidates:
            author = _admit(job, candidate, cycle)
            if author is None:
                continue
            submitted += 1
            candidate = _prepare_source(job, candidate, cycle)
            if candidate is None:
                if _reached(submitted, max_generations):
                    return None
                continue
            try:
                future = pool.submit(copy_context().run, _generate, job, candidate, author)
            except RuntimeError:
                # The executor is shutting down (SIGTERM mid-cycle): end the
                # stream instead of crashing the cycle.
                return None
            return candidate, author, future
        return None

    pool = ThreadPoolExecutor(max_workers=1)
    try:
        pending = next_generation(pool)
        # The budget check here too: the generation submitted before the
        # last budgeted Reply shipped is dropped unsent.
        while pending is not None and not _reached(shipped, max_shipped):
            candidate, author, future = pending
            # Submit the next generation before blocking on Safari for this
            # one: this line is what buys the overlap.
            upcoming = next_generation(pool)
            try:
                generation = future.result()
            except (OutsideActiveHours, StateUnreadable):
                raise  # bedtime, or no prompt can be built: the next candidates would fail too
            except Exception:
                traceback.print_exc()  # a failed generation: the post stays replayable
                pending = upcoming
                continue
            if generation.outcome is Outcome.RATE_LIMITED:
                _stop_for_rate_limit(job, cycle)
                break
            # No sleep after a ship: the spacing is waited out before the
            # next send, for the gap action_guard drew.
            shipped += _send(job, candidate, author, generation)
            cycle.completed.add(candidate.url)
            pending = upcoming
    finally:
        # Leave without waiting for the generation in flight: at a rate
        # limit, bedtime or an unreadable state file it would cost one more
        # model call and delay the stop. Only this thread sends and sets
        # posts aside, so its result is never read and its post stays
        # replayable.
        pool.shutdown(wait=False, cancel_futures=True)
    return shipped


PAGE_BUDGET_WAIT_SECONDS = 150


def _wait_for_page_budget(label: str) -> None:
    """Wait, outside the Safari lock, until the Reply's own page fits X's app-load budget at this priority.

    2026-12-09, 20:24: three written Replies in three seconds ended "Page did not open; nothing sent" at 76 of X's 85
    loads, each draft's model call wasted; a load leaves X's 15-minute window every few seconds. After
    `PAGE_BUDGET_WAIT_SECONDS` the send goes ahead and the chokepoint judges as before. An urgent sender (the
    watched author, the coach) goes first meanwhile."""
    from ..x import page_loads
    wait = page_loads.seconds_until_room()
    if wait <= 0:
        return
    log.info(f"[{label}] Waiting {min(wait, PAGE_BUDGET_WAIT_SECONDS):.0f}s for X's page budget "
             f"({page_loads.used()} loads in the last 15 minutes)...")
    deadline = time.monotonic() + PAGE_BUDGET_WAIT_SECONDS
    while page_loads.seconds_until_room() > 0 and time.monotonic() < deadline:
        require_active()
        _SEND_LOCK.yield_to_urgent()
        _sleep(min(5.0, max(_SPACING_WAIT_SLICE_SECONDS, page_loads.seconds_until_room())))


def _wait_out_reply_spacing(label: str, url: str = "") -> None:
    """Wait, outside the Safari lock, for the Reply spacing action_guard will
    require: the next generation is often ready 0-2 s after the last Reply
    and would be refused on spacing, its model call wasted. The chokepoint
    still judges. Re-read spacing after a competing sender or urgent handoff,
    preserving the finished draft instead of knowingly submitting too soon.
    Short slices so a stop request or bedtime raises OutsideActiveHours."""
    remaining = action_guard.seconds_until_allowed(action_guard.REPLY, url)
    if remaining > 0:
        log.info(f"[{label}] Waiting {remaining:.1f}s for Reply spacing...")
    while remaining > 0:
        require_active()
        if _SEND_LOCK.yield_to_urgent():
            remaining = action_guard.seconds_until_allowed(action_guard.REPLY, url)
            continue
        step = min(remaining, _SPACING_WAIT_SLICE_SECONDS)
        _sleep(step)
        remaining = action_guard.seconds_until_allowed(action_guard.REPLY, url)
