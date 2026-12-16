"""Central write-action guard (2026-06-02 pivot).

Single chokepoint for rate-limits, daily caps and anti-churn. Wired into
the lowest-level write functions in twitter_client (post_tweet /
reply_to_tweet, and follow_account through `follow_policy`, which asks it
for today's follows, the follow spacing and the last touch of a handle) so
every caller — whichever of the ~30 bots — is governed by the same rules
without rewriting each bot. Background likes stop at the daily like threshold;
the verified parent like required by an admitted Reply is exempt.
Watched-author reposts share the Originals' publication ceiling and spacing.
Pins are recorded in the ledger without a cap or spacing here.

This bot is Safari/AppleScript driven (no X API), so "respect API rate limits
/ back off on 429" maps to Safari write-pacing: per-action daily caps, a
minimum interval between same-type actions, and randomized jitter so writes
never burst. Same intent, different mechanism.

Every executed (or dry-run) write is recorded in the action ledger
(`src/guards/ledger.py`) as {action, target, ts}. The policy asks the ledger
for today's counts, the last write of an action and the last follow or
unfollow of a handle, and never knows where it stores them.
"""
import os
import random
import time
from datetime import timedelta
from typing import Optional, Tuple

from ..core import config, settings
from .active_hours import break_until, is_active, now_local, stop_requested, window_label
from .ledger import Ledger, file_ledger
# Action types, named by callers as action_guard.POST, action_guard.PIN...
from .ledger import DEBATE_TURN, FOLLOW, LIKE, PIN, POST, QUOTE, REPLY, RETWEET, UNFOLLOW, WATCH_REPOST, MEME_REPOST, VIDEO_SHARE, CREATIVE, DELETE, BANGER

# --- ledger ----------------------------------------------------------------

# The ledger the policy asks. None stands for the file at
# config.ACTION_LEDGER_FILE, resolved at each call; tests set a MemoryLedger.
LEDGER: Optional[Ledger] = None


def _ledger() -> Ledger:
    return LEDGER if LEDGER is not None else file_ledger(os.fspath(config.ACTION_LEDGER_FILE))


def record(action: str, target: str = "", dry_run: bool = False) -> None:
    """Append an action to the ledger (thread-safe)."""
    _ledger().append(action, target, dry_run, now_local())


def count_today(action: str) -> int:
    """Shipped writes of `action` on the Toronto day, dry runs excluded."""
    return _ledger().count(action, now_local().date())


def profile_count_today() -> int:
    return sum(count_today(action) for action in (POST, QUOTE, RETWEET))


def debate_turn_authors() -> list:
    """Every author answered by a Debate turn in the ledger's 90 days,
    newest first: the Engagers the account conversed with."""
    return _ledger().targets(DEBATE_TURN)


def can_debate_turn(author: str) -> Tuple[bool, str]:
    """Per-author daily cap on Debate turns, shared by every answering bot."""
    if not (author or "").strip().lstrip("@"):
        return False, "debate turn without an author handle"
    cap = settings.get("DEBATE_MAX_TURNS_PER_AUTHOR_PER_DAY")
    if _ledger().count(DEBATE_TURN, now_local().date(), author) >= cap:
        return False, f"debate turn cap reached for @{author} ({cap}/day)"
    return True, ""


def _seconds_since_last(action: str) -> float:
    last = _last_write(action)
    return now_local().timestamp() - last.timestamp() if last else float("inf")


def last_write(action: str):
    """Stamp of the latest shipped write of `action`; None when there is none."""
    return _ledger().last_write(action)


def _last_write(action: str):
    if action == REPLY:
        from . import reply_budget
        last = _ledger().last_write(action)
        return max(([last] if last else []) + reply_budget.submission_times(), default=None)
    if action not in (POST, RETWEET):
        return _ledger().last_write(action)
    from . import repost_store
    times = [_ledger().last_write(kind) for kind in (POST, QUOTE, RETWEET)]
    return max([at for at in times if at] + repost_store.pending_times(), default=None)


def profile_submission_refusal(journal, now) -> str:
    """Include pending and operator-confirmed Originals and uncertain reposts."""
    from . import repost_store
    submitted = journal.submissions(now.date())
    used = (max(count_today(POST), submitted.published) + count_today(QUOTE)
            + count_today(RETWEET) + submitted.pending + repost_store.pending_today())
    cap = config.posts_ceiling()
    if used >= cap:
        return f"daily ceiling reached with pending submissions ({used}/{cap})"
    last = journal.last_submission()
    gap = config.MIN_SECONDS_BETWEEN_POSTS + config.POST_JITTER_SECONDS
    if last and (now - last).total_seconds() < gap:
        return f"too soon since the last submission (need ~{gap}s gap)"
    return ""


def within_churn_cooldown(target: str) -> bool:
    """True when `target` was followed or unfollowed, dry runs included,
    within CHURN_COOLDOWN_DAYS."""
    last = _ledger().last_touch(target)
    if last is None:
        return False
    return (now_local() - last) < timedelta(days=config.CHURN_COOLDOWN_DAYS)


# --- pacing -----------------------------------------------------------------

def jitter_sleep(max_seconds: int) -> None:
    """Sleep a random 0..max_seconds so writes never burst. No-op in dry-run."""
    if config.dry_run() or max_seconds <= 0:
        return
    time.sleep(random.uniform(0, max_seconds))


# action -> (minimum gap, jitter) as config attribute names, read at call time.
_SPACING = {
    REPLY: ("MIN_SECONDS_BETWEEN_REPLIES", "REPLY_JITTER_SECONDS"),
    POST: ("MIN_SECONDS_BETWEEN_POSTS", "POST_JITTER_SECONDS"),
    RETWEET: ("MIN_SECONDS_BETWEEN_POSTS", "POST_JITTER_SECONDS"),
    FOLLOW: ("MIN_SECONDS_BETWEEN_FOLLOWS", "FOLLOW_SPACING_JITTER_SECONDS"),
}


def _watched_reply(target: str) -> bool:
    """A watched author's Reply keeps its own short gap (Operator, 2026-11-29)."""
    if not target:
        return False
    from . import reply_selection
    from ..core import account
    return reply_selection.broad() and account.watched_url(target)


def _spacing_gap(action: str, target: str = "") -> float:
    """The gap the next write of `action` needs after the previous one.

    The jitter is drawn once per previous write of that action, seeded on its
    ledger timestamp: every caller sees the same gap, so a job waiting it out
    is admitted when the wait ends, and retrying cannot fish for a small draw.
    """
    if action not in _SPACING:
        raise ValueError(f"no write spacing for {action!r}")
    base, jitter = (getattr(config, name) for name in _SPACING[action])
    if action == REPLY and _watched_reply(target):
        # Operator, 2026-11-29: ordinary Replies are paced like a person (minutes
        # apart); the watched author's first-two-minute Reply keeps the 8-second floor.
        return 8.0
    if action == REPLY:
        from . import reply_selection
        if reply_selection.broad():
            base = max(8, base)
        elif settings.get("REPLY_CURATED_MODE"):
            base = max(600, base)
        elif settings.get("REPLY_INVITED_ONLY"):
            base = max(240, base)
    last = _last_write(action)
    seed = f"{POST if action == RETWEET else action}:{last.isoformat() if last else ''}"
    return base + random.Random(seed).uniform(0, jitter)


def seconds_until_allowed(action: str, target: str = "") -> float:
    """Seconds before `can_post(action)` stops refusing on spacing; 0 when
    the spacing is clear or nothing was written yet. Never more than one
    gap: a ledger row stamped in the future (clock set back, copied ledger)
    must not park a waiting job for hours; can_post still refuses it."""
    gap = _spacing_gap(action, target)
    return min(gap, max(0.0, gap - _seconds_since_last(action)))


def too_soon(action: str, target: str = "") -> str:
    """Why the spacing refuses the next write of `action`, "" when clear."""
    gap = _spacing_gap(action, target)
    if _seconds_since_last(action) < gap:
        return f"too soon since last {action} (need ~{int(gap)}s gap)"
    return ""


# --- policy decisions -------------------------------------------------------

def watched_repost_wait_seconds() -> float:
    """Remaining watched spacing, including uncertain sends; never a sleep."""
    from . import repost_store
    latest = max((at for at in (repost_store.independent_last(), _ledger().last_write(WATCH_REPOST)) if at),
                 default=None)
    if latest is None:
        return 0.0
    elapsed = (now_local() - latest).total_seconds()
    return max(0.0, settings.get("PRIORITY_REPOST_MIN_SECONDS") - elapsed)


def can_post(action: str, *, target: str = "", reply_parent: bool = False, news: bool = False) -> Tuple[bool, str]:
    """Hard day budget and bedtime."""
    if settings.get("REPLY_INVITED_ONLY") and action != REPLY:
        from . import reply_selection, reply_parent_like
        from ..core import courtesy
        required = ((action == LIKE and (reply_parent_like.allowed(target) or courtesy.allowed(target, "like")))
                    or (action == WATCH_REPOST and courtesy.allowed(target, "repost")))   # the coach's, 2026-12-09
        if not required and (not reply_selection.enabled() or not reply_selection.write_allowed(action, target)):
            return False, "restricted Replies and scoped Elon actions only"
        if action == LIKE:
            reply_parent = True  # exact required parent or scoped watched like only
    from . import repost_store
    independent = action == RETWEET and repost_store.independent(target)
    if action in (POST, RETWEET) and not independent:
        from ..video.config import owns_profile, legacy_usage
        news = news and action == POST and settings.get("NEWS_ENABLED") and settings.get("NEWS_AUTO_PUBLISH")
        if owns_profile() and not news:
            return False, "main profile publications reserved for the video scheduler"
        video_count, video_last = legacy_usage(now_local())
        # 2026-11-07: verified news has a bounded text budget alongside videos.
        # post_news owns its reservation and reciprocal video spacing.
        if not news and video_count and profile_count_today() + video_count >= config.posts_ceiling():
            return False, "daily profile ceiling includes confirmed video publications"
        if not news and video_last is not None and now_local().timestamp() - video_last < config.MIN_SECONDS_BETWEEN_POSTS:
            return False, "profile spacing includes the latest confirmed video"
    if stop_requested():
        return False, "stop requested"
    reply_action = action == REPLY or (action == LIKE and reply_parent)
    if not is_active() and not (reply_action and settings.get("REPLY_ALL_DAY")):
        return False, f"asleep (active {window_label()})"
    pause_end = break_until()
    if pause_end is not None and not (reply_action and settings.get("REPLY_ALL_DAY")):
        return False, f"scheduled break until {pause_end.isoformat(timespec='minutes')}"
    if action == MEME_REPOST:
        from . import meme_repost_store
        if not target:
            return False, "meme repost requires an exact reviewed source URL"
        why = meme_repost_store.refusal(target)
        return (False, why) if why else (True, "")
    if action == QUOTE:
        from . import quote_store
        if not quote_store.eligible_source(target):
            return False, "quote requires an enabled exact watched source URL"
        why = quote_store.refusal(target)
        return (False, why) if why else (True, "")
    if independent:
        if settings.get("REPLY_CURATED_MODE"):
            from . import watch_curation
            if why := watch_curation.refusal(target):
                return False, why
        from ..x import x_urls
        age = x_urls.age(target)
        if age is None or not timedelta(0) <= age <= timedelta(hours=settings.get("PRIORITY_WATCH_MAX_AGE_HOURS")):
            return False, "watched source missing a fresh timestamp"
        if watched_repost_wait_seconds():
            return False, "watched repost spacing"
        return True, ""
    if action == RETWEET:
        from . import repost_store
        if not repost_store.allowed_url(target):
            return False, "reposts require an explicitly watched author and exact status URL"
        from ..editorial.slot_journal import FileJournal
        journal = FileJournal()
        why = profile_submission_refusal(journal, now_local())
        if why:
            return False, why
        submissions = journal.submissions(now_local().date())
        originals = max(count_today(POST), submissions.published) + submissions.pending
        reserved = max(0, min(config.post_targets()[0], config.posts_ceiling()) - originals)
        committed = (max(count_today(POST), submissions.published) + count_today(QUOTE)
                     + count_today(RETWEET) + submissions.pending + repost_store.pending_today())
        if config.posts_ceiling() - committed <= reserved:
            return False, "remaining profile slots reserved for the minimum Original target"
    if action in (POST, RETWEET):
        from . import repost_store
        cap = config.posts_ceiling()
        if profile_count_today() + repost_store.pending_today() >= cap:
            return False, f"daily profile publication cap reached ({cap})"
        if action == POST and count_today(POST) >= config.MAX_ORIGINALS_PER_DAY:
            return False, f"daily post cap reached ({config.MAX_ORIGINALS_PER_DAY})"
    elif action == LIKE:
        # Always read the guarded ledger, even for uncapped required likes.
        # The Reply chokepoint alone authorizes this narrow exception.
        likes = count_today(LIKE)
        if not reply_parent and likes >= settings.get("LIKE_BOT_DAILY_CAP"):
            return False, "daily like cap reached"
        return True, ""
    elif action != REPLY:
        return True, ""
    if action == REPLY:
        from . import reply_budget
        if why := reply_budget.refusal(target):
            return False, why
    why = too_soon(action, target if action == REPLY else "")
    return (False, why) if why else (True, "")
