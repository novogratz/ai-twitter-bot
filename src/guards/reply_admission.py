"""Reply admission: the Operator's rules a Reply must pass before it ships.

Two judgements (CONTEXT.md: Reply admission):

- `judge_parent(url)` looks at the post being answered only. Jobs call it
  before paying for a generation.
- `judge_reply(url, draft)` replays the parent rules, adds reply spacing,
  then turns the draft into the exact text that ships and judges that text
  last. `reply_to_tweet` calls it under the Safari lock, right before the
  claim, so the ledger rules it reads cannot move before the write.

Neither writes anything: no claim, no ledger row. A refusal says whether it
is definitive for the post (the job may drop the post for good) or
temporary (the post stays replayable, with a new generation if the text
was refused). A text that names a Respected account is definitive: the
job drops the post as after a model SKIP. Every environment switch and
state file is read at call time; an unreadable Replied store or ledger
raises `StateUnreadable`.
"""
import csv
import re
from dataclasses import dataclass
from enum import Enum

from . import (
    action_guard,
    active_hours,
    content_guard,
    replied_store,
    respect_list,
)
from ..core import account, config, engagement_log, humanizer, reply_language, reply_wording, settings
from ..x import x_urls
from ..core.logger import log


class Refusal(Enum):
    NO_AUTHOR = "no author handle in the URL"
    BLOCKED_ACCOUNT = "Blocked account"
    REPLY_EXCLUDED = "author excluded from Replies"
    OPT_OUT = "author opted out of Replies"
    MANUAL_REVIEW = "parent retained in manual review history"
    OWN_POST = "own post"
    CONVERSATION = "conversation follow-up or nested reply"
    ALREADY_REPLIED = "already Replied"
    OVERNIGHT = "Overnight or stop requested"
    STARTUP_VIDEO = "startup video must be confirmed before Replies"
    DEBATE_TURN_CAP = "Debate turn cap reached"
    DAILY_CAP = "daily Reply cap reached"
    SPACING = "too soon after the last Reply"
    TEXT = "text refused"
    TOPIC = "source outside engagement niche"
    ENGAGEMENT = "source below required observed likes"
    STALE_CANDIDATE = "buffered source expired"
    NOT_INVITED = "no explicit request for this Account's help"
    RESPECTED_ACCOUNT = "text names a Respected account"

    @property
    def definitive(self) -> bool:
        """True when the job drops this post for good: no later cycle could
        get it admitted, or its Reply named a Respected account."""
        return self in _DEFINITIVE


_DEFINITIVE = frozenset({Refusal.NO_AUTHOR, Refusal.BLOCKED_ACCOUNT, Refusal.REPLY_EXCLUDED,
                         Refusal.OPT_OUT, Refusal.MANUAL_REVIEW, Refusal.OWN_POST,
                         Refusal.ALREADY_REPLIED, Refusal.RESPECTED_ACCOUNT, Refusal.CONVERSATION})


@dataclass(frozen=True)
class Verdict:
    refusal: Refusal | None
    reason: str = ""
    author: str = ""
    text: str = ""  # the exact text to send; set by judge_reply when admitted

    def __bool__(self) -> bool:
        return self.refusal is None


def judge_startup() -> Verdict:
    """Also rechecked immediately before a prepared Reply is submitted."""
    if settings.get("REPLY_INVITED_ONLY"):
        return Verdict(None)  # This mode starts no profile/video publisher.
    from ..video.startup import waiting_reason
    reason = waiting_reason()
    return Verdict(Refusal.STARTUP_VIDEO, reason) if reason else Verdict(None)


def judge_parent(url: str, *, debate_turn: bool = False, is_reply: bool = False) -> Verdict:
    """May the account answer this post at all? Definitive rules first, so a
    Blocked account is dropped for good even when judged Overnight."""
    author = x_urls.author(url)
    if not author:
        return Verdict(Refusal.NO_AUTHOR, f"no author handle in {url!r}")
    if is_blocked_account(author):
        return Verdict(Refusal.BLOCKED_ACCOUNT, f"@{author} matches the blocklist", author)
    if author in account.current().reply_excluded_handles:
        return Verdict(Refusal.REPLY_EXCLUDED, f"@{author} has a Reply-only exclusion", author)
    if author in account.own_handles():
        return Verdict(Refusal.OWN_POST, "the account never answers itself", author)
    if settings.get("REPLY_MANUAL_ORDINARY") and not account.watched_url(url):
        return Verdict(Refusal.MANUAL_REVIEW, "ordinary Replies require operator review and manual posting", author)
    from . import review_store
    if review_store.opted_out(author):
        return Verdict(Refusal.OPT_OUT, "author requested no further contact", author)
    if review_store.reserved_for_manual_review(url):
        return Verdict(Refusal.MANUAL_REVIEW, "manual drafts and decisions cannot become automatic Replies", author)
    if account.current().standalone_replies_only and (debate_turn or is_reply):
        return Verdict(Refusal.CONVERSATION, "one Reply to another account's standalone original only", author)
    if url in replied_store.load_replied():
        return Verdict(Refusal.ALREADY_REPLIED, "one Reply per post", author)
    from . import reply_selection
    if why := reply_selection.freshness_refusal(url):
        return Verdict(Refusal.STALE_CANDIDATE, why, author)
    if not active_hours.may_reply():
        return Verdict(Refusal.OVERNIGHT, "outside Waking hours or stop requested", author)
    startup = judge_startup()
    if not startup:
        return Verdict(startup.refusal, startup.reason, author)
    if debate_turn:
        ok, why = action_guard.can_debate_turn(author)
        if not ok:
            return Verdict(Refusal.DEBATE_TURN_CAP, why, author)
    from . import reply_budget
    if why := reply_budget.refusal(url):
        return Verdict(Refusal.DAILY_CAP, why, author)
    return Verdict(None, author=author)


def judge_comment(url: str, *, coach: bool = False) -> Verdict:
    """May the account thank the author of this comment on one of its posts?

    Operator, 2026-11-25: "always reply 1 time when people reply on our posts".
    This is the one answer the standalone policy allows inside a conversation;
    the browser proves the comment sits directly under one of our posts and that
    we have not answered in that thread. One per comment, for ever."""
    author = x_urls.author(url)
    if not author:
        return Verdict(Refusal.NO_AUTHOR, f"no author handle in {url!r}")
    if not account.current().thank_commenters:
        return Verdict(Refusal.CONVERSATION, "thanking commenters is not enabled for this Account", author)
    if is_blocked_account(author):
        return Verdict(Refusal.BLOCKED_ACCOUNT, f"@{author} matches the blocklist", author)
    if author in account.own_handles():
        return Verdict(Refusal.OWN_POST, "the account never answers itself", author)
    from . import review_store
    if review_store.opted_out(author):
        return Verdict(Refusal.OPT_OUT, "author requested no further contact", author)
    if url in replied_store.load_replied():
        return Verdict(Refusal.ALREADY_REPLIED, "one Reply per post", author)
    if not active_hours.may_reply():
        return Verdict(Refusal.OVERNIGHT, "outside Waking hours or stop requested", author)
    startup = judge_startup()
    if not startup:
        return Verdict(startup.refusal, startup.reason, author)
    # The Operator, 2026-12-09, asked whether the coach's comments past four a person a day may be answered: "i dont
    # want to pause anything follow everything the coach says we should do". A coach answer keeps every other check.
    ok, why = action_guard.can_debate_turn(author)
    if not ok and not coach:
        return Verdict(Refusal.DEBATE_TURN_CAP, why, author)
    from . import reply_budget
    if why := reply_budget.refusal(url, comment=True):
        return Verdict(Refusal.DAILY_CAP, why, author)
    return Verdict(None, author=author)


THANKS_MAX_CHARS, THANKS_MAX_WORDS = 80, 12
# 2026-12-08: the Operator's coach writes its comment answers as one or two short sentences ("Glad you want to save
# it. You can download the video right from the post."); its line keeps the ordinary Reply length.
COACH_THANKS_MAX_CHARS, COACH_THANKS_MAX_WORDS = 160, 30


def judge_thanks(url: str, draft: str, recent: tuple = (), *, coach: bool = False, emoji: bool = False) -> Verdict:
    """The comment and the final text of a thank-you; `recent` holds the last ones sent; `coach` for the
    coach's ready line; `emoji` when the comment it answers is emoji alone, which emoji alone may answer."""
    verdict = judge_comment(url, coach=coach)
    if not verdict:
        return verdict
    author = verdict.author
    ok, why = action_guard.can_post(action_guard.REPLY)
    if not ok:
        return Verdict(Refusal.SPACING, why, author)
    text = " ".join(humanizer.strip_dashes(reply_wording.apply(draft or "")).split())
    words, chars = (COACH_THANKS_MAX_WORDS, COACH_THANKS_MAX_CHARS) if coach else (THANKS_MAX_WORDS, THANKS_MAX_CHARS)
    if not text or len(text) > chars or len(text.split()) > words or re.search(r"https?://|[@#]", text):
        return Verdict(Refusal.TEXT, f"a thank-you stays within {words} words and "
                                     f"{chars} characters, without links, mentions or hashtags", author)
    if content_guard.wordless(text) and not emoji:
        # 2026-12-12, Benoit: "Emoji-only comments Like them instead"; 2026-12-13: "when people reply to our post with
        # smileys or emoticons let's reply also with smileys or emoticons". Emoji alone answers emoji alone only.
        return Verdict(Refusal.TEXT, "an emoji alone answers only a comment of emoji alone", author)
    fold = lambda value: re.sub(r"[^\w]", "", value.casefold())
    # "Dont spam": the same line never goes out twice in a row.
    if fold(text) and any(fold(text) == fold(previous) for previous in recent[:3]):
        return Verdict(Refusal.TEXT, "same wording as one of the last three thank-yous", author)
    ok, why = content_guard.validate(text, kind="reply", short_reaction=True, coach=coach)
    if not ok:
        return Verdict(Refusal.TEXT, why, author)
    _, why = respect_list.scrub_text_or_skip(text, addressee=author)
    if why:
        return Verdict(Refusal.RESPECTED_ACCOUNT, why, author)
    return Verdict(None, author=author, text=text)


def judge_reply(url: str, draft: str, *, debate_turn: bool = False, coach: bool = False) -> Verdict:
    """Judge the post and the final text; an admitted Verdict carries the
    exact text to send. Casualize and the typo are random: call it once per
    send and ship `verdict.text`, never the draft."""
    verdict = judge_parent(url, debate_turn=debate_turn)
    if not verdict:
        return verdict
    author = verdict.author
    ok, why = action_guard.can_post(action_guard.REPLY, target=url)
    if not ok:
        return Verdict(Refusal.SPACING, why, author)

    return judge_text(author, draft, manual_review=settings.get("REPLY_INVITED_ONLY"), source_url=url, coach=coach)


def judge_text(author: str, draft: str, *, manual_review: bool = False, source_url: str = "",
               coach: bool = False) -> Verdict:
    """Shared text gates for a live Reply and a local draft; never claim a parent. `coach`: the coach's exact line,
    sent as written (no casual rewrite or typo), outside the style rules written for our own drafts."""

    # Every Reply loses its dashes here, including paths that skip humanize().
    text = humanizer.strip_dashes(reply_wording.apply(draft))
    if settings.get("REPLY_CURATED_MODE"):
        from . import reply_selection
        if why := reply_selection.text_refusal(author, text, url=source_url, coach=coach):
            return Verdict(Refusal.TEXT, why, author)
    if len(text) > content_guard.REPLY_MAX_CHARS:
        # The generation is already paid for: trim on a sentence boundary
        # rather than discard; validate below still rejects what can't be saved.
        trimmed = humanizer.smart_trim(text, content_guard.REPLY_MAX_CHARS)
        log.info(f"[REPLY] over-length ({len(text)} chars) — smart-trimmed to {len(trimmed)}.")
        text = trimmed
    if not manual_review and not coach:
        text = humanizer.casualize(text)
    # The language is judged on the text as written, before the typo.
    if reply_language.is_fr_forced(author) and reply_language.looks_english(text):
        return Verdict(Refusal.TEXT, f"FR-forced parent @{author}, reply looks English", author)
    if not manual_review and not coach and author in _handles("HUMAN_TYPO_HANDLES"):
        text = humanizer.inject_human_typo(text)
        log.info(f"[REPLY] human-typo injected for @{author}.")
    # Keep the Account's wording authoritative after every formatting step.
    text = reply_wording.apply(text)
    # Validate last, so the text that ships is the text that was checked.
    context = {"source_url": source_url} if source_url and settings.get("REPLY_BROAD_DISCOVERY") else {}
    if source_url and account.watched_url(source_url):
        # 2026-11-25: "Passenger seat finally pulls its weight." has no detectable language and
        # was refused on a watched post. A watched Reply is at most twelve words by its own rule;
        # an unidentified one of 45 characters or fewer passes, detected French still refuses.
        context["short_reaction"] = True
    if coach:
        context["coach"] = True
    ok, why = content_guard.validate(text, kind="reply", **context)
    if not ok:
        return Verdict(Refusal.TEXT, why, author)
    try:
        if engagement_log.repeated_reply(text):
            return Verdict(Refusal.TEXT, "recycled wording from a recent confirmed Reply", author)
    except (OSError, ValueError, csv.Error):
        return Verdict(Refusal.TEXT, "recent Reply text unavailable", author)
    _, why = respect_list.scrub_text_or_skip(text, addressee=author)
    if why:
        return Verdict(Refusal.RESPECTED_ACCOUNT, why, author)
    return Verdict(None, author=author, text=text)


def _normalise(handle: str) -> str:
    return re.sub(r"[\s_\-@]", "", (handle or "").lower())


def is_blocked_account(author: str) -> bool:
    """A Blocked account token anywhere in the handle, both sides stripped of
    case, spaces, dashes and underscores: "la pique" catches @la_pique_off.
    The tokens are the engine's BLOCKLIST and those the Account adds to it."""
    handle = _normalise(author)
    tokens = (*config.BLOCKLIST, *account.current().network.blocked_accounts)
    return any(token and token in handle for token in map(_normalise, tokens))


def _handles(name: str) -> set:
    return {h.strip().lstrip("@").lower() for h in settings.get(name).split(",") if h.strip()}
