"""The confirmed-write sequence shared by every write chokepoint of
`twitter_client`: admission, dry run, Safari lock, page steps, ledger rows
for a confirmed write only, tab cleanup. A chokepoint supplies its guards,
its page steps and its ledger rows; the order lives here once.

A guard returns None to go on, or the outcome that ends the write. `steps`
opens the page first thing and returns the outcome of the write; ledger
rows are written only when that outcome is truthy, which only a shipped
write is."""
from enum import Enum
from typing import Callable, Sequence, TypeVar

from ..core import config, settings
from ..core.logger import log
from ..guards import action_guard, action_pace
from ..guards.active_hours import OutsideActiveHours
from . import account_hold, safari


class WriteOutcome(Enum):
    """What a write chokepoint did. Truthy only for SHIPPED, so a caller that
    tests the result logs, counts and persists only what shipped."""
    SHIPPED = "shipped"          # confirmed by the page; ledger rows written
    REFUSED = "refused"          # a guard, or the page state, left nothing to write
    FAILED = "failed"            # a page step failed before anything was sent
    UNCONFIRMED = "unconfirmed"  # the write may have reached X; the page never confirmed it
    DRY_RUN = "dry_run"          # DRY_RUN: dry-run ledger rows, nothing sent

    def __bool__(self):
        return self is WriteOutcome.SHIPPED


# An outcome enum: `WriteOutcome`, `LikeOutcome` for the like or
# `FollowOutcome` for the follow. Each is truthy only for the shipped write
# and carries DRY_RUN and FAILED; the first two carry UNCONFIRMED too.
O = TypeVar("O", bound=Enum)

Rows = Callable[[], list[tuple[str, str | None]]]


class _DryRunExit:
    def __repr__(self):
        return "DRY_RUN_EXIT"


# Where, in a chokepoint's guards, a dry run stops: every guard before it
# runs in a dry run too, every guard after it runs live only.
DRY_RUN_EXIT = _DryRunExit()

Guards = Sequence[Callable[[], O | None] | _DryRunExit]

# Outcomes that sent nothing because of a failure, or may have reached X:
# they get their own log line. A refusal already has the guard's line.
_FAILURES = ("FAILED", "UNCONFIRMED")


def run(tag: str, outcomes: type[O], *, would: Callable[[], str], rows: Rows,
        steps: Callable[[], O], before_lock: Guards[O] = (), under_lock: Guards[O] = (),
        after_record: Callable[[], None] | None = None, close_tab: bool = True) -> O:
    """Run one write of `outcomes`, in this order:

    1. `before_lock`, in order.
    2. Take the Safari lock, released on every path.
    3. `under_lock`, in order.
    4. `steps`: the page steps, opening the page first.
    5. On a truthy outcome only: `rows()` in the ledger, then `after_record`.
    6. With `close_tab`, close the tab `steps` opened. A stop raised there
       never hides a shipped write.

    `DRY_RUN_EXIT` sits exactly once in `before_lock` or `under_lock`. When
    DRY_RUN is on there, the write logs "[TAG][DRY_RUN] would <would()>",
    writes `rows()` as dry-run rows and returns `outcomes.DRY_RUN`.
    """
    if sum(isinstance(guard, _DryRunExit) for guard in (*before_lock, *under_lock)) != 1:
        raise ValueError(f"[{tag}] needs exactly one DRY_RUN_EXIT among its guards")
    outcome = _admit(tag, outcomes, would, rows, before_lock)
    if outcome is not None:
        return outcome
    key = _pace_key(tag, rows)
    while True:
        turn = action_pace.wait(tag, key)   # before the lock: the others keep reading while this one waits
        with safari._safari_lock:
            if not action_pace.mine(turn):
                continue   # another action went out while this one waited for Safari: wait a full gap again
            outcome = _admit(tag, outcomes, would, rows, under_lock)
            if outcome is not None:
                return outcome
            outcome = steps()
            # 2026-12-16, 18:05: a post already reposted (REFUSED: nothing pressed) restarted the clock, so the
            # coach's list spent a minute on each and sent no Reply. Only an action that left the page, or may
            # have, starts the next gap.
            if outcome or getattr(outcome, "name", "") == "UNCONFIRMED":
                action_pace.done(tag, key)
            else:
                action_pace.spared(turn)
            if not outcome:
                account_hold.look()
            if outcome:
                _record(rows())
                if after_record is not None:
                    after_record()
            if close_tab:
                try:
                    safari.close_front_tab()
                except OutsideActiveHours:
                    if not outcome:
                        raise
        break
    return outcome if outcome else _stopped(tag, outcome)


def _pace_key(tag: str, rows: Rows) -> str:
    """The post this write is about, so a like and the Reply after it count as one visit."""
    if tag not in action_pace.PACED:
        return ""
    from . import x_urls
    try:
        target = rows()[0][1] or ""
    except Exception:
        return ""   # rows only known once the page is read: paced as a new post
    return x_urls.status_id(target) or target


def _admit(tag: str, outcomes: type[O], would: Callable[[], str], rows: Rows,
           guards: Guards[O]) -> O | None:
    # Checked before and under the browser lock, before even dry-run rows.
    # Manual review never authorizes a browser send from any alternate job.
    if account_hold.held():
        log.info("[%s] X asks for a login or an account check; nothing is sent.", tag)
        return outcomes["REFUSED"]
    if settings.get("REPLY_REVIEW_ONLY"):
        log.info("[%s] Manual Reply review: X writes disabled.", tag)
        return outcomes["REFUSED"]
    from ..video import config as video_config
    # 2026-11-23: the reserved video post is the one profile publication the
    # Operator re-enabled beside restricted Replies. post_video still checks
    # its reservation, the live switch and the publisher role before the lock.
    video = tag == "VIDEO" and video_config.live()
    # 2026-11-25: a reviewed video share is the second profile publication the
    # Operator enabled; post_video_share checks its store, window and review.
    video = video or (tag == "VIDEO_SHARE" and settings.get("VIDEO_SHARE_ENABLED"))
    # 2026-12-04: studio posts (Grok Imagine clips, AI news takes) are the third profile
    # publication beside restricted Replies; post_creative checks its store and ceilings.
    video = video or (tag == "CREATIVE" and settings.get("CREATIVE_ENABLED"))
    # 2026-12-05: a reviewed face-swap remake is the fourth; post_faceswap claims it in
    # creative_store (kind faceswap). The first one, rated 8/10, was refused here.
    video = video or (tag == "FACESWAP" and settings.get("FACESWAP_ENABLED"))
    # 2026-12-14: a checked factory video is posted natively. post_banger claims it in the factory
    # store. It does not count toward the eight-post profile ceiling.
    video = video or (tag == "BANGER" and settings.get("BANGER_FACTORY_ENABLED"))
    # 2026-12-05: deleting one of our own new posts under the view rule; delete_own_post checks
    # that the post is one the bot made and recorded after the rule started.
    video = video or (tag == "DELETE" and settings.get("POST_CLEANUP_ENABLED"))
    # 2026-12-04: a heart on a reply to one of our own posts; heart_follow_up proves the parent is ours.
    video = video or (tag == "HEART" and settings.get("THANKS_HEART_FOLLOW_UPS"))
    if settings.get("REPLY_INVITED_ONLY") and tag != "REPLY" and not video:
        from ..core import courtesy
        from ..guards import growth_store, reply_selection, reply_parent_like
        # Rows are read only when an allowance could apply: a refused write never reaches the ledger.
        permitted = (reply_selection.enabled()
                     or (tag == "LIKE" and (reply_parent_like.active() or courtesy.active()))
                     or (tag == "FOLLOW" and growth_store.enabled())
                     or (tag == "REPOST" and courtesy.active()))
        actions = rows() if permitted and tag in {"LIKE", "REPOST", "FOLLOW"} else []
        # 2026-12-05: the growth routine's follows of the accounts it picked, and its likes on their
        # pinned and recent posts (courtesy allowances for one exact status each).
        if (not actions
                or not all((action == action_guard.LIKE and (reply_parent_like.allowed(target or "")
                                                             or courtesy.allowed(target or "", "like")))
                           or (action == action_guard.FOLLOW and growth_store.follow_allowed(target or ""))
                           # 2026-12-09: a repost the coach asks for, that one status (twitter_client.coach_repost)
                           or (action == action_guard.WATCH_REPOST and courtesy.allowed(target or "", "repost"))
                           or (reply_selection.enabled() and reply_selection.write_allowed(action, target or ""))
                           for action, target in actions)):
            log.info("[%s] Restricted Replies: this X action is disabled.", tag)
            return outcomes["REFUSED"]
    for guard in guards:
        if isinstance(guard, _DryRunExit):
            if config.dry_run():
                log.info(f"[{tag}][DRY_RUN] would {would()}")
                _record(rows(), dry_run=True)
                return outcomes["DRY_RUN"]
            continue
        outcome = guard()
        if outcome is not None:
            return _stopped(tag, outcome)
    return None


def _record(rows: list[tuple[str, str | None]], dry_run: bool = False) -> None:
    flags = {"dry_run": True} if dry_run else {}
    for action, target in rows:
        if target is None:
            action_guard.record(action, **flags)
        else:
            action_guard.record(action, target=target, **flags)


def _stopped(tag: str, outcome: O) -> O:
    log_line = log.info if outcome.name in _FAILURES else log.debug
    log_line(f"[{tag}] Write {outcome.value}; no ledger row.")
    return outcome
