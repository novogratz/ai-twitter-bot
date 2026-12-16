"""Write chokepoints for X via Safari + AppleScript (macOS only): each post,
reply, like, follow and pin has one function here that owns its rules, and
runs them through `confirmed_write`."""
import json
import re
import time
import urllib.parse
from contextvars import ContextVar
from enum import Enum
from ..core import config, settings
from ..core.logger import log
from ..core.state_store import DISPOSABLE, StateFile
from ..guards.active_hours import require_active, reply_activity
from ..guards import follow_policy
from . import confirmed_write, safari, scraper, x_urls
from .confirmed_write import WriteOutcome

_SUBMIT_KEYSTROKE = 'tell application "System Events" to keystroke return using command down'
_REPLY_LIKE_PARENT = ContextVar("reply_like_parent", default="")


def _open_or_abort(url: str, tag: str) -> bool:
    """Open the page a write acts on. On failure the front tab is not that
    page, so nothing may be typed or clicked: return False, and the write
    is FAILED."""
    if safari.open_url(url):
        return True
    log.info(f"[{tag}] Page did not open; nothing sent: {url[:120]}")
    return False


def _activate_or_abort(tweet_url: str) -> bool:
    """Bring Safari to the front before the Reply's keystrokes. On failure
    they would reach another app: return False, and the write is FAILED."""
    if safari._run_applescript('tell application "Safari" to activate',
                               timeout_s=safari.ACTIVATE_TIMEOUT_S):
        return True
    log.info(f"[REPLY] Safari did not come to the front; nothing sent: {tweet_url}")
    return False


def _paste_or_abort(text: str, tag: str) -> bool:
    """Paste into the open composer, then check our words are in it. On failure nothing was sent: return
    False.

    2026-12-06, 07:48-09:05: macOS's out-of-memory window held the keyboard and every Cmd+V went to it; read
    live, the reply box still showed its "Post your reply" placeholder at the send, and nineteen Replies came
    back without a receipt. A paste that does not land is tried once more, after that window is closed and the
    composer focused again; text still missing sends nothing (never an empty or GIF-only Reply). Typing the
    text in with insertText is no way out: X's Draft.js editor doubled it in Safari."""
    if not safari._paste_text(text):
        log.info(f"[{tag}] Paste failed; nothing sent.")
        return False
    time.sleep(1)
    seen = _composer_text()
    if seen is None or _holds(seen, text):          # unreadable: the caller's own checks and the receipt decide
        return True
    if _letters(seen):
        log.warning(f"[{tag}] The composer holds other text than ours; nothing sent.")
        return False
    closed = safari.close_memory_dialog()
    why = " (macOS's out-of-memory window held the keyboard: closed it)" if closed else ""
    log.warning(f"[{tag}] The paste never reached the composer{why}; pasting again.")
    _focus_composer()
    if not safari._paste_text(text):
        return False
    time.sleep(1)
    seen = _composer_text()
    if seen is None or _holds(seen, text):
        return True
    log.warning(f"[{tag}] The text never reached the composer: Safari's page is not getting the keyboard; nothing sent.")
    return False


# The open composer's editor: the dialog's when a composer dialog is open, else the page's first one.
_COMPOSER_EDITOR = r"""const vis = e => !!e && e.getClientRects().length > 0;
  const d = [...document.querySelectorAll('[role="dialog"]')].filter(vis)
    .filter(x => x.querySelector('[data-testid="tweetButton"]')).pop();
  const ed = [...(d || document).querySelectorAll('[data-testid="tweetTextarea_0"]')].filter(vis)[0];"""


def _letters(text: str) -> str:
    """Letters and digits only: X draws emoji in the composer as pictures."""
    return re.sub(r"[\W_]+", "", text or "").casefold()


def _holds(seen: str, text: str) -> bool:
    wanted = _letters(text)
    return wanted in _letters(seen) if wanted else bool((seen or "").strip())


def _composer_text():
    """The open composer's own text (never its placeholder), None when unreadable."""
    try:
        seen = json.loads(safari._run_js("(() => { " + _COMPOSER_EDITOR + " return JSON.stringify(ed ? ed.innerText || '' : null); })()", 8)
                          or "null")
    except (TypeError, ValueError):
        return None
    return seen if isinstance(seen, str) else None


def _focus_composer() -> str:
    return safari._run_js("(() => { " + _COMPOSER_EDITOR + " if (!ed) return 'missing'; ed.focus();"
                          " const s = window.getSelection(); s.selectAllChildren(ed); s.collapseToEnd(); return 'ok'; })()", 8)


# The composer dialog after Cmd+Return: "closed" once X took the post, "busy" while it sends, "open" when it
# still holds text under an enabled Post button.
_COMPOSER_LEFT = r"""(() => { const vis = e => !!e && e.getClientRects().length > 0;
  let d = [...document.querySelectorAll('[role="dialog"]')].filter(vis)
    .filter(x => x.querySelector('[data-testid="tweetButton"]')).pop();
  // 2026-12-16: the intent reply page has the Reply button on the page, not in a dialog.
  // A missing dialog used to read as "closed", so a keystroke X ignored was never clicked.
  const composePath = /^\/(intent|compose)\//.test((typeof location !== 'undefined' && location.pathname) || '');
  if (!d && composePath) {
    const editors = [...document.querySelectorAll('[data-testid^="tweetTextarea_"]')]
      .filter(e => /^tweetTextarea_\d+$/.test(e.getAttribute('data-testid') || '') && vis(e));
    const buttons = [...document.querySelectorAll('[data-testid="tweetButton"]')].filter(vis);
    if (editors.length === 1 && buttons.length === 1) d = document;
  }
  if (!d) return 'closed';
  const b = [...d.querySelectorAll('[data-testid="tweetButton"]')].filter(vis)[0];
  // The editors only: their label and container hold the "Post your reply" placeholder (2026-12-06).
  const text = [...d.querySelectorAll('[data-testid^="tweetTextarea_"]')]
    .filter(e => /^tweetTextarea_\d+$/.test(e.getAttribute('data-testid') || ''))
    .map(e => e.innerText || '').join(' ').trim();
  if (!b || !text) return 'closed';
  // Read live 2026-12-07, 09:36: every open dialog holds two progressbars at rest, a 3 px bar along its top at
  // aria-valuenow 0 and the character-count circle (dual-phase-countdown-circle). Only a bar under way is sending.
  const sending = [...d.querySelectorAll('[role="progressbar"]')]
    .filter(p => !p.closest('[data-testid="dual-phase-countdown-circle"]'))
    .some(p => { const v = p.getAttribute('aria-valuenow'); return v === null || Number(v) > 0; });
  if (b.getAttribute('aria-disabled') === 'true' || b.disabled || sending) return 'busy';
  if (__CLICK__) { b.click(); return 'clicked'; }
  return 'open'; })()"""


def _submit_or_abort(tag: str, target: str = "") -> bool:
    """Press Cmd+Return in the open composer. On failure the outcome is
    unknown: return False, and the write is UNCONFIRMED.

    2026-12-06, from 07:48: X's reply dialog ignored Cmd+Return (the text stayed under an enabled Reply button,
    seen live six seconds after the keystroke) and every Reply came back without a receipt. A dialog still
    open with its text and an enabled button three seconds after the keystroke gets one click on its own
    Post button; one that is sending or gone is left alone, so nothing is sent twice."""
    if not safari._run_applescript(_SUBMIT_KEYSTROKE, timeout_s=safari.KEYSTROKE_TIMEOUT_S):
        log.warning(f"[{tag}] Submit keystroke failed; outcome unknown"
                    f"{': ' + target if target else '.'}")
        return False
    for _ in range(6):
        time.sleep(0.5)
        if _composer_left(click=False) != "open":
            return True
    clicked = _composer_left(click=True)
    log.info(f"[{tag}] Cmd+Return left the composer open; its Post button: {clicked or 'unreadable'}.")
    return True


def _composer_left(*, click: bool) -> str:
    """The composer dialog's state after Cmd+Return; with `click`, one click on its enabled Post button."""
    return safari._run_js(_COMPOSER_LEFT.replace("__CLICK__", "true" if click else "false"), 5)


def _post_ready(seconds: float = 12) -> bool:
    """False while the open composer's Post button stays disabled (a GIF still loading) for `seconds`.

    2026-12-07, 08:43 and 08:49: two Replies with a GIF came back without a receipt and are not on our profile:
    the keystroke came while the Post button was still disabled, and its 'busy' state then read as sending.
    Any other state (ready, gone, unreadable) lets the send go on as before."""
    deadline = time.monotonic() + seconds
    while _composer_left(click=False) == "busy":
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.5)
    return True


def _scrub_metadata_leaks(text: str) -> str:
    """Last line of defense before any tweet hits Safari.

    Strips any leaked `[PATTERN ...]`, `[IMAGE: ...]`, `[SOURCE: ...]` or
    similar metadata tags that should have been pulled out by the agent's
    extract_* helpers. Bug 2026-05-06: the agent emitted multi-id
    `[PATTERN: FR_ANCHOR|UNDERSTATEMENT]` which the extract_pattern
    regex didn't match → tag leaked into the live tweet.

    Also strips codex tool-call XML (`<function=bash>...<parameter=...>`)
    that leaked into a hot take 2026-05-13.
    """
    if not text:
        return text
    # Tool-call XML — strip first because the URL extractor and other
    # downstream sanitizers will fish bogus URLs out of these blocks.
    from ..core.llm_client import strip_tool_calls
    text = strip_tool_calls(text)

    # Whole-line metadata tags
    for tag in ("PATTERN", "IMAGE", "SOURCE", "KEYWORD", "TOPIC", "ANGLE", "GIF"):
        text = re.sub(
            rf"^[ \t]*\[\s*{tag}[^\n\r]*\]\s*$\n?",
            "",
            text,
            flags=re.IGNORECASE | re.MULTILINE,
        )
    # Inline catch — strip "[PATTERN: ...]" wherever it appears.
    text = re.sub(
        r"\[\s*(?:PATTERN|IMAGE|SOURCE|KEYWORD|TOPIC|ANGLE|GIF)[^\]\n\r]*\]",
        "",
        text,
        flags=re.IGNORECASE,
    )
    # Generic metadata-tag catch (2026-06-14): qwen shipped "[SIGNS: yes]"
    # live at the end of a post. Strip any bracketed UPPERCASE label +
    # colon tag ("[SIGNS: yes]", "[NOTE: ...]", "[VERDICT: skip]") that the
    # keyword list above doesn't name. Requires an all-caps label (>=3
    # chars) + colon so real content like "[2026]" or "[A]" is untouched.
    text = re.sub(r"\[\s*[A-Z][A-Z _]{2,}\s*:[^\]\n\r]*\]", "", text)
    # Banned series header (operator 2026-06-06: "I don't want to see the
    # decode daily"). The prompt forbids it but weaker models (ollama
    # primary, 2026-06-11: 11 headered drafts in one night) keep emitting
    # it — and a headered draft with a valid URL would ship. Strip any
    # leading "🔎 The Decode Daily #109. AI. 2026-06-11" style header line
    # mechanically; the body opens with the hook as mandated.
    text = re.sub(
        r"^[\s🔎📰]*(?:the\s+|le\s+)?d[ée]code\s+(?:daily|weekly|monthly|quotidien|hebdo|mensuel|#?\d)[^\n]*\n+",
        "",
        text,
        flags=re.IGNORECASE,
    )
    # Bare bracketed pattern IDs — "[RENAME]", "[FR_ANCHOR|METAPHOR]" — leaked
    # live on 2026-06-05 ("CAPES DON'T SPIN COMPUTERS. WIRES DO. [RENAME]"):
    # only 4 bots call extract_pattern, and the rules above need the "PATTERN"
    # keyword. Strip every occurrence of a bracketed canonical ID here so all
    # post paths are covered.
    from ..core.pattern_tags import PATTERN_IDS
    _pat_alt = "|".join(sorted(PATTERN_IDS))
    text = re.sub(
        rf"\[\s*(?:{_pat_alt})(?:\s*[|/+,]\s*(?:{_pat_alt}))*\s*\]",
        "",
        text,
        flags=re.IGNORECASE,
    )
    # Truncated tag catch — model output cut off before closing ']', e.g. "[PATTERN: REPE"
    # at end-of-string or end-of-line with no closing bracket.
    text = re.sub(
        r"\[\s*(?:PATTERN|IMAGE|SOURCE|KEYWORD|TOPIC|ANGLE|GIF)[^\]]*$",
        "",
        text,
        flags=re.IGNORECASE,
    )
    # Prompt-instruction bleed (local-model output sometimes echoes the
    # rules back). qwen3.6 posted "⚠️ CRITIQUE: FR_ANCHOR" verbatim on
    # 2026-05-15. Strip whole lines starting with the warning emoji OR
    # containing common prompt-instruction keywords on their own line.
    text = re.sub(
        r"^[ \t]*[⚠❗🚨]️?[^\n\r]*(?:\n|$)",
        "",
        text,
        flags=re.MULTILINE,
    )
    text = re.sub(
        r"^[ \t]*(?:CRITIQUE|INTERDIT|RÈGLES?|RÈGLE|HARD\s+RULE|OUTPUT)\s*[:：][^\n\r]*(?:\n|$)",
        "",
        text,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    # Inline placeholder bleeds like "<UN_SEUL_ID>" or "<la hot take française>"
    text = re.sub(r"<[A-Z_]{3,}[^\n\r>]{0,80}>", "", text)
    # Stray standalone pattern IDs at end of post (the bracket is gone but
    # the bare word remains — e.g. "tweet body\n\nFR_ANCHOR").
    text = re.sub(
        r"\n+\s*(?:REPETITION|DIALOGUE|METAPHOR|RENAME|FR_ANCHOR|EN_ANCHOR|UNDERSTATEMENT|OTHER)\s*$",
        "",
        text,
    )
    # Hashtags banned account-wide (monetization mandate 2026-06-05 —
    # sponsor-clean timeline). Strip trailing tag runs AND inline tags.
    text = re.sub(r"(?:\s+#\w{2,50})+\s*$", "", text)
    text = re.sub(r"\s*#(\w{2,50})\b", r" \1", text)  # inline: keep the word, drop the #
    # Collapse blank-line gaps the strip may have left behind.
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text


class ToolCallLeakError(Exception):
    """Raised when a tweet still contains tool-call markup after scrubbing.

    Better to crash the cycle than to post '<function=bash>...' as a tweet.
    """


def post_tweet(text: str) -> WriteOutcome:
    """Publish an Original through the intent URL. No URL is stripped and
    nothing casualizes the text, so the source link and the reviewed wording
    reach X. `_scrub_metadata_leaks` still runs first: it removes leaked
    model output (tool-call markup, bracketed metadata tags, series headers,
    echoed prompt lines) and hashtags, a trailing run whole and the `#` of
    an inline one.

    Returns SHIPPED once the submit keystroke ran, REFUSED on a policy,
    content, respect list or dedup skip, FAILED when the page did not open or
    a step before the submit failed,
    UNCONFIRMED when the submit keystroke failed, DRY_RUN on a dry run.
    Only SHIPPED is truthy.
    """
    from ..core import reply_wording
    text = reply_wording.apply(_scrub_metadata_leaks(text), kind="original")

    # Hard reject — if tool-call markup OR a JSON stream envelope survived
    # scrubbing, refuse to post. Both of these went live in prod 2026-05-13
    # / 2026-05-14 ("<function=bash>" and `{"type":"step_start",...}`).
    from ..core.llm_client import contains_post_unsafe_leak
    if contains_post_unsafe_leak(text):
        log.error(f"[POST] Unsafe leak detected after scrub — refusing to post. Text: {text[:200]!r}")
        raise ToolCallLeakError("tool-call / stream-envelope markup in tweet text")

    # Central write policy: originals daily cap + jittered spacing, then the
    # content gates (French + no near-term price target). A flagged draft is
    # skipped here as a final safety net (generators regenerate upstream).
    from ..guards import action_guard, content_guard, respect_list
    # ⛔ Callers MUST gate engagement logging on this result — bot.py logged its posts
    # unconditionally, so a dedup-blocked repeat (e.g. the same hotake) never
    # hit Twitter but still logged 5 phantom rows, polluting the per-pillar
    # ROI loop (2026-06-09; same family as the reply phantom-log bug).

    def admit():
        ok, why = action_guard.can_post(action_guard.POST)
        if not ok:
            log.info(f"[POST] policy skip ({why}).")
            return WriteOutcome.REFUSED
        ok, why = content_guard.validate(text, kind="original")
        if not ok:
            log.info(f"[POST] content_guard skip ({why}): {text[:120]!r}")
            return WriteOutcome.REFUSED
        _, why = respect_list.scrub_text_or_skip(text)
        if why:
            log.info(f"[POST] respect list skip ({why}): {text[:120]!r}")
            return WriteOutcome.REFUSED
        if content_guard.is_duplicate(text):
            log.info(f"[POST] near-duplicate of a recent post — skipping (no duplication): {text[:120]!r}")
            return WriteOutcome.REFUSED
        return None

    def recheck():
        # The initial check happens before waiting for Safari. Recheck under
        # its lock so concurrent posts cannot both consume the last slot.
        ok, why = action_guard.can_post(action_guard.POST)
        if not ok:
            log.info("[POST] policy skip after browser wait (%s).", why)
            return WriteOutcome.REFUSED
        return None

    def steps():
        url = "https://x.com/intent/post?" + urllib.parse.urlencode({"text": text})
        log.info("Opening Twitter in your browser...")
        if not _open_or_abort(url, "POST"):
            return WriteOutcome.FAILED
        time.sleep(4)

        log.info("Auto-clicking Post...")
        if not _submit_or_abort("POST"):
            return WriteOutcome.UNCONFIRMED
        log.info("Tweet submitted!")
        return WriteOutcome.SHIPPED

    def after_record():
        content_guard.note_posted(text)
        _record_posted(text)

    return confirmed_write.run(
        "POST", WriteOutcome, would=lambda: f"post: {text[:200]!r}",
        rows=lambda: [(action_guard.POST, None)],
        before_lock=(admit, confirmed_write.DRY_RUN_EXIT), under_lock=(recheck,),
        steps=steps, after_record=after_record)


def post_news(store, cfg, ident: str) -> WriteOutcome:
    """Publish only a persisted, independently approved main news pick."""
    from ..news import publisher
    from ..video.security import Deferred
    from ..guards import action_guard, content_guard, respect_list
    from . import news_page, safari_video
    from ..core.work_priority import REPLY, scope

    payload = {}

    def admit():
        try:
            payload.update(publisher.admit(store, cfg, ident, time.time()))
            text = payload["tweet"]
            if not content_guard.validate(text, kind="original")[0] or respect_list.scrub_text_or_skip(text)[1]:
                return WriteOutcome.REFUSED
            if content_guard.is_duplicate(text):
                return WriteOutcome.REFUSED
        except (ValueError, Deferred) as exc:
            log.info("[NEWS] Publication deferred: %s", str(exc)[:200])
            return WriteOutcome.REFUSED

    def owner():
        safari_video.require_browser_owner()

    def steps():
        try:
            if not news_page.prepare(payload["tweet"]):
                return WriteOutcome.FAILED
            if admit() is not None:
                return WriteOutcome.REFUSED
            since = publisher.begin_submit(store, cfg, ident)
            if not news_page.composer(payload["tweet"], click=True):
                return WriteOutcome.UNCONFIRMED
            source = json.loads(store.rows("SELECT document FROM stories WHERE id=?", (ident,))[0]["document"])["url"]
            url = news_page.receipt(payload["tweet"], source, since, store=store, cfg=cfg)
            if not url:
                return WriteOutcome.UNCONFIRMED
            publisher.confirmed(store, ident, url, time.time())
            _register_own_original(url)
            return WriteOutcome.SHIPPED
        except Exception as exc:
            log.warning("[NEWS] Publication step failed (%s); recorded send state retained.", type(exc).__name__)
            state = store.rows("SELECT state FROM outbox WHERE id=?", (ident,))[0]["state"]
            if state == "published":
                return WriteOutcome.SHIPPED
            return WriteOutcome.UNCONFIRMED if state in ("submitting", "publish_unknown") else WriteOutcome.FAILED
        finally:
            store.execute("UPDATE outbox SET state='publish_unknown',error='no exact own-status receipt' WHERE id=? AND state='submitting'", (ident,))

    def record_text():
        content_guard.note_posted(payload["tweet"])
        _record_posted(payload["tweet"])

    with safari_video.publisher_session(), scope(REPLY):
        return confirmed_write.run("NEWS", WriteOutcome,
            would=lambda: "publish verified news " + ident,
            rows=lambda: [(action_guard.POST, ident)],
            before_lock=(admit, confirmed_write.DRY_RUN_EXIT, owner), under_lock=(admit,),
            steps=steps, after_record=record_text)


def reconcile_news(store, cfg):
    """Read an uncertain news receipt through the sole Safari owner; never resend."""
    from ..core import account, config
    from ..core.work_priority import REPLY, scope
    from ..guards import action_guard, content_guard
    from ..news import publisher
    from . import news_page, safari_video
    if config.dry_run() or not settings.get("NEWS_ENABLED") or not settings.get("NEWS_AUTO_PUBLISH"):
        return
    with safari_video.publisher_session(), scope(REPLY), safari._safari_lock:
        require_active()
        rows = store.rows("SELECT * FROM outbox WHERE state IN ('submitting','publish_unknown') ORDER BY acknowledged LIMIT 1")
        if not rows or not rows[0]["acknowledged"]:
            return
        row = rows[0]
        payload = json.loads(row["payload"])
        source = json.loads(store.rows("SELECT document FROM stories WHERE id=?", (row["story"],))[0]["document"])["url"]
        if not safari.open_url("https://x.com/" + account.current().handle):
            return
        try:
            url = news_page.receipt(payload["tweet"], source, row["acknowledged"], store=store, cfg=cfg)
            if url and publisher.confirmed(store, row["id"], url, time.time(), reconcile=True):
                action_guard.record(action_guard.POST, target=row["id"])
                content_guard.note_posted(payload["tweet"])
                _record_posted(payload["tweet"])
                log.info("[NEWS] Reconciled confirmed publication: %s", url)
        finally:
            safari.close_front_tab()


def post_video(store, cfg, ident: str, token: str) -> WriteOutcome:
    """Reserved video Original, using the existing Reply/Original Safari lock.

    Attachment readiness and an exact own-status receipt are required. A click
    without a receipt retains its durable publish_unknown claim.
    """
    from ..core import config as core_config
    from ..video import config as video_config, publisher
    from ..video.workers import owns_role
    from . import safari_video
    rows = store.rows("SELECT * FROM reservations WHERE id=? AND token=?", (ident, token))
    if not rows:
        return WriteOutcome.REFUSED
    reservation = rows[0]

    def admit():
        if core_config.dry_run():
            return None
        if not video_config.live() or cfg.publishing_transport != "safari":
            return WriteOutcome.REFUSED
        try:
            publisher.guard(store, ident, token, time.time(), cfg)
        except ValueError:
            return WriteOutcome.REFUSED

    def owner():
        safari_video.require_browser_owner()
        return None if owns_role("publisher") else WriteOutcome.REFUSED

    def steps():
        document = store.candidate(reservation["candidate"])["document"]
        page = None
        try:
            page = safari_video.Composer(document["output_path"], reservation["caption"], cfg,
                check=lambda: publisher.guard(store, ident, token, time.time(), cfg))
            evidence = page.prepare()
            with store.transaction() as db:
                changed = db.execute("UPDATE reservations SET state='uploading',browser_evidence=?,updated=? "
                    "WHERE id=? AND token=? AND state IN ('reserved','uploading')", (json.dumps(evidence), time.time(), ident, token)).rowcount
                if changed != 1:
                    raise ValueError("Safari reservation was lost during upload")
            publisher.authorize_submit(store, ident, token, time.time(), cfg)
            if not page.submit(store, ident, token):
                publisher.fail_before_submit(store, ident, token, time.time(), "verified composer did not click Post", rejected=True)
                return WriteOutcome.FAILED
            submitted = store.rows("SELECT submitted FROM reservations WHERE id=?", (ident,))[0]["submitted"]
            post_id = page.receipt(submitted)
            if not post_id:
                publisher.unknown(store, ident, token, time.time(), "Safari submit has no exact own-video receipt")
                return WriteOutcome.UNCONFIRMED
            publisher.confirm(store, ident, token, time.time(), post_id)
            return WriteOutcome.SHIPPED
        except Exception as exc:
            row = store.rows("SELECT state,network_started FROM reservations WHERE id=?", (ident,))[0]
            if row["state"] == "confirmed":
                return WriteOutcome.SHIPPED
            if row["state"] == "submitting" and row["network_started"] is not None:
                publisher.unknown(store, ident, token, time.time(), "Safari submission interrupted: " + type(exc).__name__)
                return WriteOutcome.UNCONFIRMED
            publisher.fail_before_submit(store, ident, token, time.time(), "Safari preparation failed: " + type(exc).__name__,
                                          rejected=row["state"] == "submitting")
            return WriteOutcome.FAILED
        finally:
            if page is not None:
                try:
                    page.close()
                except Exception as exc:
                    log.warning("[VIDEO] Safari cleanup failed (%s); publication state retained.", type(exc).__name__)

    def record_text():
        from ..guards import content_guard
        content_guard.note_posted(reservation["caption"])
        _record_posted(reservation["caption"])
        _register_own_original(store.rows("SELECT post_url FROM reservations WHERE id=?", (ident,))[0]["post_url"])

    # 2026-11-01: due videos share ready-Reply FIFO priority so ordinary Reply
    # arrivals cannot starve a reserved slot. Watched work remains first and an
    # existing browser transaction always finishes before this one begins.
    from ..core.work_priority import REPLY, scope
    with scope(REPLY):
        return confirmed_write.run("VIDEO", WriteOutcome,
            would=lambda: "publish reserved video " + ident,
            rows=lambda: [("video_post", store.rows("SELECT post_url FROM reservations WHERE id=?", (ident,))[0]["post_url"])],
            before_lock=(admit, confirmed_write.DRY_RUN_EXIT, owner), under_lock=(admit,),
            steps=steps, after_record=record_text, close_tab=False)


def _register_own_original(url):
    from ..guards import self_repost_store
    try:
        self_repost_store.observe(url)
    except Exception:
        log.exception("[SELF-REPOST] Could not register confirmed original; discovery must recover its timer.")


def _record_posted(text: str):
    """Persist a published original/quote into tweet_history.json from the
    write chokepoint — so EVERY surface (spicy, breakout, longform, quote…)
    feeds the dedup corpus + bot memory, not just the 4 bots that called
    history.save_tweet themselves. save_tweet is idempotent, so the bots
    that already record are safe. Bug 2026-06-05: spicy posted the same
    'GPU supply / power bill' take twice because its posts never landed in
    the on-disk history the dedup reads after a restart."""
    try:
        from ..core.history import save_tweet
        save_tweet(text)
    except Exception as e:
        log.info(f"[POST] history record failed (non-fatal): {e}")


def _ensure_parent_liked(tweet_url: str) -> bool:
    """Confirm the verified parent's current like before allowing a Reply.

    Operator 2026-10-23: every Reply requires a like first. A cache entry alone
    is insufficient; existing page likes need no new click or daily allowance.
    A failed or refused like leaves the Reply unsent and retryable.
    """
    from . import x_urls
    url = x_urls.canonical_status_url(tweet_url)
    if not url:
        return False
    target = x_urls.status_id(url)

    def state():
        page = _page_posts("read", target)
        if x_urls.canonical_status_url(page.get("url")) != url:
            return ""
        return page.get("result")

    before = state()
    if before == "already_liked":
        return True
    if before != "not_liked":
        return False
    outcome = like_tweet(url)
    if outcome not in (LikeOutcome.LIKED, LikeOutcome.ALREADY_LIKED):
        return False
    return state() == "already_liked"


# Disposable: a like clicks only a "like" button, never "unlike", so a lost
# cache costs a page read, never an un-like or a second like.
LIKED = StateFile("liked_tweets.json", [], DISPOSABLE)


def _load_liked_set():
    """Return a CanonReplied set of canonical IDs we've already liked."""
    from ..guards import replied_store
    s = replied_store.CanonReplied()
    s.update(u for u in LIKED.read() if isinstance(u, str))
    return s


def _already_liked(url: str) -> bool:
    if not url:
        return False
    return url in _load_liked_set()


def already_liked(url: str) -> bool:
    """The like cache holds this exact status (a like the bot made or saw on the page)."""
    return _already_liked(x_urls.canonical_status_url(url or "") or url)


def _mark_liked(url: str) -> None:
    """Append the status ID of `url` to the liked cache, capped at 50k from
    the tail."""
    from ..guards import replied_store
    cid = replied_store.canonical_tweet_id(url)
    if not cid:
        return

    def add(ids):
        ids = [u for u in ids if isinstance(u, str)]
        return None if cid in ids else (ids + [cid])[-50000:]
    LIKED.update(add)


class LikeOutcome(Enum):
    """What `like_tweet` did. Truthy only for LIKED, so a caller that tests
    the result counts only the likes that shipped. UNCONFIRMED: the click
    went out but the page never showed the post liked. DRY_RUN: a dry-run
    ledger row, nothing clicked."""
    LIKED = "liked"
    ALREADY_LIKED = "already_liked"
    BLOCKED = "blocked"
    REFUSED = "refused"
    FAILED = "failed"
    UNCONFIRMED = "unconfirmed"
    DRY_RUN = "dry_run"

    def __bool__(self):
        return self is LikeOutcome.LIKED


# The article is identified before anything is clicked: the post with status
# ID __TARGET_ID__, and no other. Only a data-testid="like" button is
# clicked, never "unlike", so a like can neither toggle off nor land on
# another post. Mode "read" clicks nothing; "list" returns the status URL of
# every post on the page.
_POSTS_JS = r"""
(function(mode, targetId) {
    var SEL = 'article[data-testid="tweet"]';
    function own(art, selector) {
        return Array.from(art.querySelectorAll(selector)).filter(function(el) {
            return el.closest('article') === art && !el.closest('[data-testid="quoteTweet"]')
                && !el.closest('div[role="link"]');
        });
    }
    function statusId(href) {
        var m = (href || '').match(/\/status\/(\d+)/);
        return m ? m[1] : '';
    }
    // A quoted post's timestamp link can come before the post's own.
    function statusLink(art) {
        var times = own(art, 'a[href*="/status/"] time');
        for (var j = 0; j < times.length; j++) {
            var a = times[j].closest('a');
            if (a && a.closest('article') === art) return a.href;
        }
        return '';
    }
    var all = document.querySelectorAll(SEL);
    var i;
    if (mode === 'list') {
        var posts = [];
        for (i = 0; i < all.length; i++) posts.push(statusLink(all[i]));
        return JSON.stringify({page: location.href, posts: posts});
    }
    var art = null;
    for (i = 0; targetId && !art && i < all.length; i++) {
        if (statusId(statusLink(all[i])) === targetId) art = all[i];
    }
    var url = art ? statusLink(art) : '';
    if (!statusId(url)) return JSON.stringify({url: '', result: 'failed'});
    var text = Array.from(art.querySelectorAll('[data-testid="tweetText"]'))
        .map(function(el) { return el.innerText || ''; }).join('\n');
    var counters = own(art, '[data-testid="like"]').concat(own(art, '[data-testid="unlike"]'));
    // "15 Likes. Like" parses. Right after the click X relabels the button "Liked"
    // and the count sits in the button's text, or on the action group, or only in
    // the post's own favorite_count (2026-12-16: every Reply died on that gap).
    function observedLikes(label) {
        var number = String(label || '').trim().match(/^((?:\d{1,3}(?:[, \u00a0\u202f]\d{3})+|\d+)(?:\.\d+)?)\s*([kKmMbB]?)(?:\s+[A-Za-zÀ-ÿ].*)?$/);
        if (!number) return null;
        var value = Number(number[1].replace(/[, \u00a0\u202f]/g, ''));
        var scale = {k: 1000, m: 1000000, b: 1000000000}[String(number[2] || '').toLowerCase()] || 1;
        var count = (number[2] || Number.isInteger(value)) ? Math.round(value * scale) : null;
        return Number.isSafeInteger(count) && count >= 0 ? count : null;
    }
    var likes = null;
    if (counters.length === 1) {
        likes = observedLikes(counters[0].getAttribute('aria-label') || '');
        if (likes === null) likes = observedLikes(counters[0].textContent || counters[0].innerText || '');
    }
    if (likes === null) {
        var groups = own(art, '[role="group"]');
        if (groups.length === 1) {
            var found = (groups[0].getAttribute('aria-label') || '').match(/(?:^|,\s*)((?:\d{1,3}(?:[, \u00a0\u202f]\d{3})+|\d+)(?:\.\d+)?)\s*([kKmMbB]?)\s+likes?\b/i);
            if (found) likes = observedLikes(found[1] + found[2]);
        }
    }
    if (likes === null) {
        try {
            var fiberKey = Object.keys(art).find(function (k) { return k.indexOf('__reactFiber$') === 0; });
            var fiber = fiberKey ? art[fiberKey] : null, hop = 0, sid = statusId(url);
            while (fiber && hop < 40) {
                var held = fiber.memoizedProps && fiber.memoizedProps.tweet;
                if (held && String(held.id_str) === sid && typeof held.favorite_count === 'number'
                        && Number.isSafeInteger(held.favorite_count) && held.favorite_count >= 0) {
                    likes = held.favorite_count;
                    break;
                }
                fiber = fiber.return;
                hop++;
            }
        } catch (e) { likes = null; }
    }
    if (own(art, '[data-testid="unlike"]').length === 1) {
        return JSON.stringify({url: url, text: text, ...(likes === null ? {} : {likes: likes}), result: 'already_liked'});
    }
    var buttons = own(art, '[data-testid="like"]');
    if (buttons.length !== 1 || buttons[0].disabled || buttons[0].getAttribute('aria-disabled') === 'true')
        return JSON.stringify({url: url, result: 'failed'});
    var button = buttons[0];
    if (mode !== 'press') return JSON.stringify({url: url, text: text, ...(likes === null ? {} : {likes: likes}), result: 'not_liked'});
    button.click();
    return JSON.stringify({url: url, result: 'clicked'});
})("__MODE__", "__TARGET_ID__")
"""


def _run_page_js(js: str) -> str:
    """Run `js` in Safari's front tab and return its result, "" when the
    osascript call fails."""
    return safari._run_js(js, 10, log_prefix="[LIKE]")


def _page_posts(mode: str, target_id: str = "") -> dict:
    """Run `_POSTS_JS` in `mode` ("list", "read" or "press") on the post
    with status ID `target_id`; {} when the page gave no answer."""
    js = _POSTS_JS.replace("__MODE__", mode).replace("__TARGET_ID__", target_id)
    try:
        data = json.loads(_run_page_js(js) or "null")
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def like_tweet(tweet_url: str) -> LikeOutcome:
    """Like the post of the open page whose status ID `tweet_url` carries.

    The 'l' shortcut toggles and acts on X's own selection, so it is never
    pressed: the post is found by its status ID and only its "like" button
    is clicked. A post by a Blocked account (author read from the URL,
    matched as Reply admission does) returns BLOCKED; nothing is clicked or
    recorded. LIKED is returned once
    the page shows the post liked; the liked cache and the ledger then carry
    the URL read on the page. A click the page does not confirm returns
    UNCONFIRMED and records nothing. A post in the liked cache or shown as
    liked is left alone. The page is read and clicked under the Safari lock.
    DRY_RUN writes a dry-run ledger row and returns DRY_RUN.
    Only the verified parent of a currently admitted Reply is exempt from
    the daily like threshold. Its context is local to the Reply's worker;
    other callers and other posts keep the normal cap.
    """
    from ..guards import action_guard, reply_admission
    from . import x_urls
    target = x_urls.status_id(tweet_url)
    liked_url = tweet_url

    def admit():
        parent = x_urls.canonical_status_url(_REPLY_LIKE_PARENT.get())
        required = bool(parent and parent == x_urls.canonical_status_url(tweet_url))
        ok, why = action_guard.can_post(action_guard.LIKE, target=tweet_url, reply_parent=required)
        if not ok:
            log.info("[LIKE] policy skip (%s).", why)
            return LikeOutcome.REFUSED
        handle = x_urls.author(tweet_url)
        if handle and reply_admission.is_blocked_account(handle):
            log.info(f"[LIKE] @{handle} is a Blocked account; {tweet_url} not liked.")
            return LikeOutcome.BLOCKED
        if _already_liked(tweet_url):
            log.info(f"[LIKE] already liked {tweet_url[-50:]}; skipping.")
            return LikeOutcome.ALREADY_LIKED
        return None

    def check_status_id():
        if not target:
            log.info(f"[LIKE] {tweet_url or '(no URL)'} carries no status ID; nothing clicked.")
            return LikeOutcome.FAILED
        return None

    def steps():
        nonlocal liked_url
        from ..core import account
        from ..guards import reply_parent_like, watch_curation
        expected_source = reply_parent_like.expected_source(tweet_url)
        required = expected_source is not None
        independent = (not required and settings.get("REPLY_CURATED_MODE")
                       and settings.get("REPLY_BROAD_DISCOVERY")
                       and watch_curation.independent_actions(tweet_url))
        from ..core import courtesy
        polite = not required and courtesy.allowed(tweet_url, "like")
        if required:
            if not _reply_target(tweet_url, expected_text=expected_source):
                return LikeOutcome.REFUSED
        elif settings.get("REPLY_CURATED_MODE"):
            from . import repost_page
            page = repost_page.read(tweet_url, "meme_read")
            if not page or not _priority_source_ok(page):
                return LikeOutcome.REFUSED
            # 2026-12-05: a growth courtesy like is no watched-author action: no selective review.
            if settings.get("REPLY_BROAD_DISCOVERY") and not independent and not polite:
                if not watch_curation.reviewed(page):
                    return LikeOutcome.REFUSED
        if account.current().engagement_niche_only:
            page = _page_posts("read", target)
            # The exact-source check above has already read the full parent.
            # This like-state reader may still expose a truncated card copy.
            source_text = expected_source if required else page.get("text") or ""
            if (x_urls.canonical_status_url(page.get("url") or "") !=
                    x_urls.canonical_status_url(tweet_url)
                    or not account.engagement_allowed(source_text, url=tweet_url)):
                log.info("[LIKE] Source outside the Account's engagement niche; nothing clicked.")
                return LikeOutcome.REFUSED
        if not required and not polite and settings.get("REPLY_CURATED_MODE") and settings.get("REPLY_BROAD_DISCOVERY"):
            if not (watch_curation.actions_fresh(tweet_url) if independent else watch_curation.fresh(tweet_url)):
                return LikeOutcome.REFUSED
        pressed = _page_posts("press", target)
        url = pressed.get("url") or ""
        if pressed.get("result") == "already_liked":
            log.info(f"[LIKE] already liked {url}; skipping.")
            return LikeOutcome.ALREADY_LIKED
        if pressed.get("result") != "clicked":
            log.info(f"[LIKE] Post {target} or its like button not found on the page; nothing clicked.")
            return LikeOutcome.FAILED
        time.sleep(1)
        if _page_posts("read", target).get("result") != "already_liked":
            log.info(f"[LIKE] Clicked like on {url} but the page does not show it liked.")
            return LikeOutcome.UNCONFIRMED
        log.info(f"[LIKE] Liked {url}")
        liked_url = url
        _mark_liked(url)
        return LikeOutcome.LIKED

    # The post is on the open page: nothing to open, no tab to close.
    return confirmed_write.run(
        "LIKE", LikeOutcome, would=lambda: f"like {tweet_url[-50:]}.",
        rows=lambda: [(action_guard.LIKE, liked_url)],
        before_lock=(admit, confirmed_write.DRY_RUN_EXIT, check_status_id),
        under_lock=(admit,),
        steps=steps, close_tab=False)


def _priority_source_ok(page: dict) -> bool:
    from ..core import account
    from ..guards import content_guard, respect_list
    text = page.get("text") or ""
    if settings.get("REPLY_CURATED_MODE"):
        from ..guards import reply_intent, review_store
        if (reply_intent.remember_opt_out(page.get("url", ""), text)
                or review_store.opted_out(x_urls.author(page.get("url", "")))):
            return False
    if not account.engagement_allowed(text, url=page.get("url", "")):
        log.info("[PRIORITY] Source outside the Account's engagement niche: %s", page.get("url", ""))
        return False
    ok, why = content_guard.validate(text, kind="source", source_language=page.get("language") or "")
    if (not ok and account.current().auto_engage_all_topics and account.watched_url(page.get("url", ""))
            and "detected unknown" in why):
        # Operator, 2026-12-04: "any Elon musk tweet directly like and retweet as fast as possible".
        # A post with no detectable language (a link, an image, a few emoji) was refused on its first
        # live day; French and every content refusal still stop the like and the repost.
        ok, why = True, ""
    if ok:
        _, why = respect_list.scrub_text_or_skip(text)
    if not ok or why:
        log.info("[PRIORITY] Source content refused (%s): %s", why, page.get("url", ""))
        return False
    return True


def like_priority_post(tweet_url: str) -> LikeOutcome:
    """Open and verify a watched standalone original before its idempotent like."""
    from ..core import config
    from ..guards import action_guard, repost_store, watch_curation
    from ..guards.active_hours import OutsideActiveHours
    from . import repost_page
    url = repost_store.allowed_url(tweet_url)
    if repost_store.independent(url):
        from datetime import timedelta
        age = x_urls.age(url)
        if age is None or not timedelta(0) <= age <= timedelta(hours=settings.get("PRIORITY_WATCH_MAX_AGE_HOURS")):
            return LikeOutcome.REFUSED
    if not url or not action_guard.can_post(action_guard.LIKE, target=url, reply_parent=repost_store.independent(url))[0]:
        return LikeOutcome.REFUSED
    selective = (settings.get("REPLY_CURATED_MODE") and settings.get("REPLY_BROAD_DISCOVERY")
                 and not watch_curation.independent_actions(url))
    if selective:
        if not watch_curation.selected(url):
            return LikeOutcome.REFUSED
    if _already_liked(url):
        return LikeOutcome.ALREADY_LIKED
    if config.dry_run():
        return like_tweet(url)
    from ..guards import action_pace
    action_pace.wait("LIKE", x_urls.status_id(url))   # 2026-12-16: waited out before this like takes Safari
    with safari._safari_lock:
        outcome = None
        try:
            if not _open_or_abort(url, "PRIORITY"):
                return LikeOutcome.FAILED
            time.sleep(6)
            page = repost_page.read(url, "meme_read") if settings.get("REPLY_CURATED_MODE") else repost_page.read(url)
            if not page or x_urls.canonical_status_url(page.get("url", "")) != url:
                log.info("[PRIORITY] Like source page unreadable or not a standalone original: %s", url)
                return LikeOutcome.REFUSED
            if not _priority_source_ok(page):
                return LikeOutcome.REFUSED
            if (selective and not watch_curation.reviewed(page)) or not watch_curation.actions_fresh(url):
                log.info("[PRIORITY] Like source not reviewed or outside its freshness window: %s", url)
                return LikeOutcome.REFUSED
            token = _REPLY_LIKE_PARENT.set(url) if repost_store.independent(url) else None
            try:
                outcome = like_tweet(url)
            finally:
                if token is not None:
                    _REPLY_LIKE_PARENT.reset(token)
            return outcome
        finally:
            try:
                safari.close_front_tab()
            except OutsideActiveHours:
                if not outcome:
                    raise


def like_courtesy_post(tweet_url: str) -> LikeOutcome:
    """Open a post of an account the growth routine follows and like it (Operator, 2026-12-05: "like
    and comment their pin post + like another post of them"). The routine grants a courtesy allowance
    for this exact status first; like_tweet keeps the blocklist, opt-outs, excluded topics, source
    content and liked-cache checks."""
    from ..core import config, courtesy
    from ..guards.active_hours import OutsideActiveHours
    url = x_urls.canonical_status_url(tweet_url)
    if not url or not courtesy.allowed(url, "like"):
        return LikeOutcome.REFUSED
    if _already_liked(url):
        return LikeOutcome.ALREADY_LIKED
    if config.dry_run():
        return like_tweet(url)
    from ..guards import action_pace
    action_pace.wait("LIKE", x_urls.status_id(url))   # 2026-12-16: waited out before this like takes Safari
    with safari._safari_lock:
        outcome = None
        try:
            if not _open_or_abort(url, "LIKE"):
                return LikeOutcome.FAILED
            time.sleep(5)
            outcome = like_tweet(url)
            return outcome
        finally:
            try:
                safari.close_front_tab()
            except OutsideActiveHours:
                if not outcome:
                    raise


def repost_tweet(tweet_url: str, *, _meme=False) -> WriteOutcome:
    """Repost a watched original once, retaining ambiguous claims across restarts."""
    from ..guards import action_guard, repost_store, meme_repost_store
    from . import repost_page
    url = (x_urls.canonical_status_url(tweet_url) if _meme else repost_store.allowed_url(tweet_url))
    kind = "meme" if _meme else "watched"
    action = action_guard.MEME_REPOST if _meme else action_guard.RETWEET
    expected_source = None

    def page_read(mode="read"):
        return repost_page.read(url, "meme_" + mode) if _meme or settings.get("REPLY_CURATED_MODE") else repost_page.read(url, mode)

    def reviewed(page):
        if not _meme:
            if settings.get("REPLY_CURATED_MODE"):
                from ..guards import watch_curation
                if watch_curation.independent_actions(url):
                    return bool(page and x_urls.canonical_status_url(page.get("url", "")) == url
                                and watch_curation.actions_fresh(url) and _priority_source_ok(page)
                                and (expected_source is None or expected_source == (
                                    page.get("text"), page.get("media_id", ""))))
                return watch_curation.reviewed(page)
            return True
        row = meme_repost_store.entries().get(x_urls.status_id(url), {})
        return (meme_repost_store.qualifies(page)
                and row.get("source_hash") == meme_repost_store.digest(page.get("text", ""))
                and row.get("media_id") == page.get("media_id") and bool(page.get("media_id")))

    def admit():
        if not url or repost_store.contains(url):
            return WriteOutcome.REFUSED
        ok, why = action_guard.can_post(action, target=url)
        if not ok:
            log.info("[REPOST] policy skip (%s).", why)
            return WriteOutcome.REFUSED
        return None

    def steps():
        nonlocal expected_source
        claimed = submitted = False
        try:
            if not _open_or_abort(url, "REPOST"):
                return WriteOutcome.FAILED
            time.sleep(6)
            page = page_read()
            if page.get("state") == "reposted":
                repost_store.remember(url, "observed", kind=kind)
                return WriteOutcome.REFUSED
            if not page:
                log.info("[REPOST] Source page unreadable or not a standalone original: %s", url)
                return WriteOutcome.REFUSED
            if not _priority_source_ok(page):
                return WriteOutcome.REFUSED
            if not reviewed(page):
                log.info("[REPOST] Source not reviewed for this repost: %s", url)
                return WriteOutcome.REFUSED
            expected_source = (page.get("text"), page.get("media_id", ""))
            if page.get("state") != "ready":
                log.info("[REPOST] Repost control not ready (%s): %s", page.get("state"), url)
                return WriteOutcome.REFUSED
            if admit() is not None:
                return WriteOutcome.REFUSED
            if not (repost_store.claim(url, kind="meme") if _meme else repost_store.claim(url)):
                return WriteOutcome.REFUSED
            claimed = True
            if page_read("open").get("state") != "menu_opened":
                return WriteOutcome.FAILED
            time.sleep(1)
            require_active()
            if (_meme or settings.get("REPLY_CURATED_MODE")) and not reviewed(page_read()):
                return WriteOutcome.REFUSED
            submitted = True
            result = page_read("confirm")
            if result.get("state") in {"ready", "unavailable", "reposted"}:
                # A complete page response proves no confirmation was clicked.
                submitted = False
                if result["state"] == "reposted":
                    repost_store.remember(url, "observed", kind=kind)
                return WriteOutcome.REFUSED
            if result.get("state") != "submitted":
                return WriteOutcome.UNCONFIRMED
            time.sleep(2)
            if page_read().get("state") != "reposted":
                return WriteOutcome.UNCONFIRMED
            return WriteOutcome.SHIPPED
        finally:
            if claimed and not submitted:
                repost_store.release(url)

    return confirmed_write.run(
        "REPOST", WriteOutcome, would=lambda: f"repost {url or tweet_url}.",
        rows=lambda: [(action_guard.MEME_REPOST if _meme else action_guard.WATCH_REPOST if repost_store.independent(url) else action_guard.RETWEET, url)],
        before_lock=(admit, confirmed_write.DRY_RUN_EXIT), under_lock=(admit,),
        steps=steps, after_record=lambda: repost_store.remember(url, "shipped", kind=kind))


def repost_meme(tweet_url: str) -> WriteOutcome:
    """Only an exact reviewed AI meme may use the bounded meme repost allowance."""
    return repost_tweet(tweet_url, _meme=True)


def read_meme_post(tweet_url: str) -> dict:
    from ..guards import meme_repost_store
    from . import repost_page
    url = x_urls.canonical_status_url(tweet_url)
    if config.dry_run() or not settings.get("MEME_REPOST_ENABLED") or not meme_repost_store.eligible(url):
        return {}
    with safari._safari_lock:
        try:
            if not _open_or_abort(url, "MEME-REPOST"):
                return {}
            time.sleep(4)
            return repost_page.read(url, "meme_read")
        finally:
            safari.close_front_tab()


def read_priority_post(tweet_url: str) -> dict:
    """Read exact watched source evidence without claiming or composing anything."""
    from ..guards import repost_store
    from . import repost_page
    url = repost_store.allowed_url(tweet_url)
    if not url or config.dry_run():
        return {}
    with safari._safari_lock:
        try:
            if not _open_or_abort(url, "PRIORITY"):
                return {}
            time.sleep(4)
            page = repost_page.read(url, "meme_read") if settings.get("REPLY_CURATED_MODE") else repost_page.read(url)
            return page if page and _priority_source_ok(page) else {}
        finally:
            safari.close_front_tab()


def quote_priority_post(tweet_url: str) -> WriteOutcome:
    """Only reviewed native quotes; uncertain sends never resubmit automatically."""
    from ..guards import action_guard, quote_store
    from . import quote_page, repost_page
    url = x_urls.canonical_status_url(tweet_url)
    row = {}

    def admit():
        nonlocal row
        row = quote_store.entries().get(x_urls.status_id(url), {})
        if (not action_guard.can_post(action_guard.QUOTE, target=url)[0]
                or row.get("state") != "approved" or not quote_store.valid_text(row.get("text"))):
            return WriteOutcome.REFUSED
        return None

    def steps():
        claimed = submitted = False
        try:
            if not _open_or_abort(url, "QUOTE"):
                return WriteOutcome.FAILED
            time.sleep(4)
            page = repost_page.read(url)
            if (not page or not _priority_source_ok(page)
                    or quote_store.digest(page["text"]) != row["source_hash"]):
                return WriteOutcome.REFUSED
            if not quote_page.prepare(url, row["text"]) or admit() is not None:
                return WriteOutcome.REFUSED
            if not quote_store.claim(url):
                return WriteOutcome.REFUSED
            claimed = True
            require_active()
            since = time.time()
            submitted = True
            result = quote_page.composer(url, row["text"], "submit")
            if result.get("ready") is False:
                submitted = False
                return WriteOutcome.FAILED
            if result.get("ready") is not True:
                return WriteOutcome.UNCONFIRMED
            receipt = quote_page.receipt(url, row["text"], since)
            if not receipt:
                return WriteOutcome.UNCONFIRMED
            quote_store.confirm(url, receipt)
            _register_own_original(receipt)
            log.info("[QUOTE] Confirmed %s", receipt)
            return WriteOutcome.SHIPPED
        finally:
            if claimed and not submitted:
                quote_store.release(url)

    return confirmed_write.run("QUOTE", WriteOutcome, would=lambda: f"quote {url}",
        rows=lambda: [(action_guard.QUOTE, url)], before_lock=(admit, confirmed_write.DRY_RUN_EXIT),
        under_lock=(admit,), steps=steps, after_record=lambda: _record_posted(row["text"]))


# What this process just verified on a post's own page, by status ID, kept for the few seconds of one write.
# 2026-12-16, from 12:00: X's Reply button opens /compose/post as a page of its own, no longer a dialog over the
# post, so at the send the post is not on screen any more: its like count, its video and the comment's place
# under our post cannot be read again there. Each was read on the post's page at the click; that read stands.
_PAGE_MEMORY_SECONDS = 240
_likes_seen: dict = {}       # status ID -> when its count met the floor
_click_reads: dict = {}      # status ID -> (when, has_video, media_id) of the read that clicked Reply
_comment_clicks: dict = {}   # comment status ID -> when its page was verified and its Reply clicked


def _remember(memory: dict, key: str, value) -> None:
    while len(memory) >= 200:
        del memory[next(iter(memory))]
    memory[key] = value


def _recent(memory: dict, key: str):
    """The value kept for `key` when it is at most `_PAGE_MEMORY_SECONDS` old, else None."""
    value = memory.get(key)
    when = value[0] if isinstance(value, tuple) else value
    return value if when is not None and time.monotonic() - when <= _PAGE_MEMORY_SECONDS else None


def _reply_engagement_ok(url: str) -> bool:
    from ..core import coach_picks, courtesy
    from ..guards import reply_selection
    minimum = reply_selection.minimum_likes()
    # The pipeline lifts the floor for a coach pick and a courtesy Reply; the page check agrees (2026-12-05:
    # a quote of our post by a small account would pass admission, then fail here at the click).
    if not minimum or coach_picks.picked(url) or courtesy.allowed(url, "reply"):
        return True
    canonical = x_urls.canonical_status_url(url)
    page = {}
    for attempt in range(3):
        page = _page_posts("read", x_urls.status_id(url))
        likes = page.get("likes")
        same = x_urls.canonical_status_url(page.get("url", "")) == canonical
        if same and type(likes) is int:
            if likes >= minimum:
                _remember(_likes_seen, x_urls.status_id(url), time.monotonic())
                return True
            _likes_seen.pop(x_urls.status_id(url), None)
            log.info("[REPLY] Like count on the open page is %s (need %s): %s", likes, minimum, url)
            return False
        # The count is missing while X redraws the heart. A real low count does not wait.
        if attempt < 2:
            time.sleep(0.5)
    # No count on screen: the heart being redrawn after our own like, or X's reply page, which shows no counts.
    # A count that met the floor on this post's page a moment ago stands; our like can only have raised it.
    shown = x_urls.canonical_status_url(page.get("url", ""))
    if shown in ("", canonical) and _recent(_likes_seen, x_urls.status_id(url)) is not None:
        return True
    log.info("[REPLY] Like count on the open page is %r (need %s): %s", page.get("likes"), minimum, url)
    return False


def repost_own_post(tweet_url: str) -> WriteOutcome:
    """Explicitly authorized own-post refresh; each toggle is verified and journaled."""
    from ..core import account
    from ..guards import active_hours, self_repost_store as store
    from ..guards.ledger import SELF_REPOST
    from . import repost_page
    url = x_urls.canonical_status_url(tweet_url)

    def admit():
        if (not account.current().self_reposts_enabled or not active_hours.may_act()
                or not url or x_urls.author(url) not in account.own_handles()):
            return WriteOutcome.REFUSED
        row = store.read()["posts"].get(x_urls.status_id(url))
        if not row or not store.due(row, active_hours.now_local().timestamp()):
            return WriteOutcome.REFUSED
        return None

    def steps():
        with store.locked():
            if admit() is not None:
                return WriteOutcome.REFUSED
            row = store.read()["posts"][x_urls.status_id(url)]
            now = active_hours.now_local().timestamp()
            if not _open_or_abort(url, "SELF-REPOST"):
                store.defer(url, now)
                return WriteOutcome.FAILED
            time.sleep(4)
            page = repost_page.read(url, "self_read")
            if page.get("state") not in {"ready", "reposted"}:
                store.defer(url, now)
                return WriteOutcome.REFUSED
            if row["phase"] == "repost_pending":
                if page["state"] == "reposted":
                    store.complete(url, now)
                    return WriteOutcome.SHIPPED  # positive reconciliation, never another click
                store.defer(url, now)
                return WriteOutcome.UNCONFIRMED
            if row["phase"] == "undo_pending":
                if page["state"] != "ready":
                    store.defer(url, now)
                    return WriteOutcome.UNCONFIRMED
                # The observed undone state permits finishing the same operation.
            elif not row["initial_done"] and page["state"] == "reposted":
                store.complete(url, now)
                return WriteOutcome.REFUSED  # already satisfied; no invented shipped write
            elif row["initial_done"]:
                views = page.get("views")
                if type(views) is not int or views <= store.VIEW_THRESHOLD:
                    store.update(url, views=views if type(views) is int else None, next_due=now + 300)
                    return WriteOutcome.REFUSED
                if page["state"] == "reposted":
                    if repost_page.read(url, "self_undo_open").get("state") != "menu_opened":
                        store.defer(url, now)
                        return WriteOutcome.FAILED
                    time.sleep(1)
                    require_active()
                    store.update(url, phase="undo_pending", attempted=now, next_due=now + 300)
                    result = repost_page.read(url, "self_undo_confirm")
                    if result.get("state") != "undo_submitted":
                        return WriteOutcome.UNCONFIRMED
                    time.sleep(2)
                    if repost_page.read(url, "self_read").get("state") != "ready":
                        return WriteOutcome.UNCONFIRMED
            if repost_page.read(url, "self_open").get("state") != "menu_opened":
                store.defer(url, now)
                return WriteOutcome.FAILED
            time.sleep(1)
            require_active()
            store.update(url, phase="repost_pending", attempted=now, next_due=now + 300)
            result = repost_page.read(url, "self_confirm")
            if result.get("state") != "submitted":
                return WriteOutcome.UNCONFIRMED
            time.sleep(2)
            if repost_page.read(url, "self_read").get("state") != "reposted":
                return WriteOutcome.UNCONFIRMED
            store.complete(url, active_hours.now_local().timestamp())
            return WriteOutcome.SHIPPED

    return confirmed_write.run("SELF-REPOST", WriteOutcome, would=lambda: f"repost own original {url}",
        rows=lambda: [(SELF_REPOST, url)], before_lock=(admit, confirmed_write.DRY_RUN_EXIT),
        under_lock=(admit,), steps=steps)


def read_reply_source(url: str) -> dict:
    """Read the full exact original before drafting; search cards can be truncated.

    No composer, like, claim or submission. The publisher still rechecks this
    exact full text, source identity and engagement at its final write.
    """
    from . import repost_page
    url = x_urls.canonical_status_url(url)
    if not url:
        return {}
    if settings.get("X_BACKGROUND_READS") and (page := _background_source(url)):
        return page
    with safari._safari_lock:
        try:
            if not _open_or_abort(url, "REPLY-SOURCE"):
                return {}
            time.sleep(3)
            for attempt in range(3):
                page = repost_page.read(url, "meme_read")
                if page:
                    return page
                if attempt < 2:
                    time.sleep(1)
            return {}
        finally:
            safari.close_front_tab()


def _background_source(url: str) -> dict:
    """The exact source read in a hidden tab of its own, without a turn of the front tab (2026-12-07: from 13:55 the
    Reply lanes held about half of Safari's time and waited behind every other job); {} sends it to the front tab."""
    from . import repost_page
    with safari.background_tab(url) as opened:
        if not opened:
            return {}
        time.sleep(2)
        for _ in range(8):
            page = repost_page.read(url, "meme_read", tab=url)
            if page:
                return page
            time.sleep(1)
    log.info("[REPLY-SOURCE] Nothing read in a background tab for %s; reading it in the front tab.", url)
    return {}


# Status IDs whose Reply dialog would not open (reply-restricted parents),
# skipped for a day. In-process and disposable; never a publication claim.
_no_composer: dict = {}
_NO_COMPOSER_TTL_SECONDS = 24 * 3600


def _reply_target(url: str, *, click: bool = False, on_answered=None, expected_text: str = "", composing: bool = False) -> bool:
    """Verify the actual parent and optionally click its own Reply button.

    The standalone Account policy also rejects comments and visible earlier
    answers by any of our identities. `on_answered` preserves the claim for a
    visible previous answer. Missing or ambiguous evidence refuses.
    """
    from ..core import account
    from ..guards import reply_admission
    from . import x_urls

    sid, expected = x_urls.status_id(url), x_urls.author(url)
    self_handles = account.own_handles()
    invited_only = settings.get("REPLY_INVITED_ONLY")
    if composing and (click or not invited_only):
        return False
    if not sid or not expected or expected in self_handles or reply_admission.is_blocked_account(expected):
        return False
    # Read the verified article before opening composition. Recheck the returned
    # text after the click too, so a changed page can never reach submission.
    # That pre-click read is also the like-count check: the click itself relabels
    # the heart, and reading the count again off the moving button refused the Reply.
    counted = False
    if click and (account.current().engagement_niche_only or invited_only):
        if not _reply_target(url, on_answered=on_answered, expected_text=expected_text):
            return False
        counted = True
    js = r"""(() => {
      const id = __TARGET__, author = __AUTHOR__, click = __CLICK__, self = __SELF__;
      const standalone = __STANDALONE__, invited = __INVITED__, expectedText = __EXPECTED_TEXT__, composing = __COMPOSING__;
      const refused = why => JSON.stringify('refused:' + why);
      const articles = [...document.querySelectorAll('article')]
        .filter(a => !invited || !a.closest('[role="dialog"]'));
      const own = (article, selector) => [...article.querySelectorAll(selector)]
        .filter(el => el.closest('article') === article
          && !el.closest('[data-testid="quoteTweet"], div[role="link"]'));
      const status = link => link?.pathname.match(/^\/([A-Za-z0-9_]{1,15})\/status\/(\d+)(?:\/history)?\/?$/);
      const permalink = article => own(article, 'a[href]').find(l => status(l) && l.querySelector('time'));
      const page = location.pathname.match(/^\/([A-Za-z0-9_]{1,15})\/status\/(\d+)\/?$/);
      const composeRoute = composing && /^\/compose\/(?:post|tweet)\/?$/.test(location.pathname);
      if (!composeRoute && (!page || page[2] !== id || page[1].toLowerCase() !== author)) return refused('route');
      const vis = e => !!e && e.getClientRects().length > 0;
      // The compact copy of the parent that X draws above the reply box: null when it is this author's post
      // with the text the Reply was written for, else the refusal (or the request to expand it first).
      const copyRefusal = copy => {
        // In X's compact parent copy the name/handle are plain text; the
        // avatar retains the author profile URL. Body mentions are not identity.
        const authors = own(copy, 'a[href]').filter(l => !l.closest('[data-testid="tweetText"]'))
          .map(l => l.pathname.match(/^\/([A-Za-z0-9_]{1,15})\/?$/)?.[1].toLowerCase()).filter(Boolean);
        // An affiliation badge adds a second profile link to the author block
        // (@AlyraModel, @claudecodelog, 2026-11-23); the author's own link must
        // be present, and a wrong parent still fails that requirement.
        if (!authors.includes(author)) return refused('copy_author');
        const copyText = own(copy, '[data-testid="tweetText"]')[0]?.innerText || '';
        // X's compact copy appends alias display text the standalone source
        // never renders in tweetText: a glued pic.x.com token for native
        // media, and the quoted status permalink, usually ellipsis-truncated
        // ("x.com/GiorgioPatrini…", 2026-11-21). Strip only those trailing
        // tokens, then require exact equality — the standalone source behind
        // the dialog was exact-matched above in this same read.
        // Strippable trailing renderings: pic.x.com media aliases, quoted
        // status permalinks, and a link card's URL text — full with scheme
        // ("…👇https://github.com/g/gitify", 2026-11-21) or display-truncated
        // with an ellipsis. Content before them must still match exactly.
        const alias = String.raw`(?:https?:\/\/\S+|(?:pic\.(?:x|twitter)\.com|(?:x|twitter)\.com\/[A-Za-z0-9_]{1,15}\/status\/\d+)\S*|\S+\.[a-z]{2,}(?:\/\S*)?…)`;
        const dealias = t => t.replace(new RegExp(String.raw`(?:\s*${alias})+\s*$`), '').trim();
        // The two reads render whitespace around inline mentions differently —
        // the scrape inserts breaks the dialog omits ("(\n@grants\n has" vs
        // "(@grants has", 2026-11-21). The standalone source behind the dialog
        // is already strictly matched above; this copy check only confirms the
        // dialog shows the same parent, so compare with whitespace removed.
        // Every letter, digit and symbol must still match in order.
        // Either side may carry trailing link text the other omits — the copy
        // appends a link card's URL or media alias; the scrape can keep a
        // trailing link the dialog drops ("…homepage!https://llmstxt.org"),
        // and both can end with the author's own truncated link before the
        // copy's extra alias ("vk…https://pic.x.com/uA", 2026-11-22). Strip
        // trailing aliases from both sides: the remaining prose must match
        // exactly and one side's removed tail must extend the other's —
        // two different rendered links still refuse; no link equivalence.
        const fold = t => t.replace(/\s+/g, '');
        const expTrim = expectedText.trim();
        const tailRe = new RegExp(String.raw`(?:\s*${alias})+\s*$`);
        // A pic.x.com alias is X's opaque rendering of the same native media
        // the other read shows as a status permalink ("pic.x.com/JfZ…" vs
        // "x.com/u/status/N/video/1…", 2026-11-23); the two schemes cannot be
        // compared. Drop opaque aliases from the tails, then the remaining
        // comparable link text must agree — /video/1 vs /video/2 still refuses.
        const tailOf = t => fold(((t.match(tailRe) || [''])[0])
          .replace(/(?:https?:\/\/)?pic\.(?:x|twitter)\.com\/[A-Za-z0-9]+/g, ''));
        const ct = tailOf(copyText), et = tailOf(expTrim);
        const tailsAgree = ct.startsWith(et) || et.startsWith(ct);
        if (copyText.trim() !== expTrim
            && !(fold(dealias(copyText)) === fold(dealias(expTrim)) && tailsAgree)) {
          // A truncated compact copy exposes a Show more control; expand only
          // this verified copy, then require full equality on the next read.
          // A bare prefix without that exact match never admits a send.
          const more = own(copy, '[data-testid="tweet-text-show-more-link"]');
          if (__EXPAND__ && more.length === 1) {
            more[0].click();
            return JSON.stringify('expand_parent');
          }
          const a = fold(dealias(copyText)) + '|tail:' + ct, b = fold(dealias(expTrim)) + '|tail:' + et;
          let d = 0;
          while (d < a.length && d < b.length && a[d] === b[d]) d++;
          return refused('copy_text:at=' + d
            + ':copy=' + JSON.stringify(a.slice(Math.max(0, d - 20), d + 150))
            + ':expected=' + JSON.stringify(b.slice(Math.max(0, d - 20), d + 150)));
        }
        return null;
      };
      // 2026-12-16, from 12:00: X's Reply button opens /compose/post as a page of its own, no longer a dialog
      // over the post (read live: no dialog, one editor and the Reply button in main, one compact copy of the
      // parent with no link to its status, "Replying to @author"). The post itself was verified on its own page
      // by the read that clicked Reply, in this same write; here the page must hold one reply box and one
      // copy, of this author, with this text.
      if (composeRoute && !document.querySelectorAll('[role="dialog"]').length) {
        const main = document.querySelectorAll('main[role="main"]')[0] || document;
        const editors = [...main.querySelectorAll('[data-testid="tweetTextarea_0"]')].filter(vis);
        if (editors.length !== 1) return refused('composer_editors:' + editors.length);
        const copies = [...main.querySelectorAll('article')].filter(vis);
        if (copies.length !== 1) return refused('page_copies:' + copies.length);
        const why = copyRefusal(copies[0]);
        if (why) return why;
        return JSON.stringify({url: location.origin + '/' + author + '/status/' + id, text: expectedText,
                               outer_text: expectedText, clicked: false, page_composer: true});
      }
      const targets = articles.filter(a => status(permalink(a))?.[2] === id);
      if (targets.length !== 1) return refused('source_articles:' + targets.length);
      const article = targets[0], link = permalink(article), actual = status(link)[1].toLowerCase();
      if (actual !== author || self.includes(actual)) return refused('source_author');
      const outer = own(article, '[data-testid="tweetText"]')[0]?.innerText || '';
      if (invited && outer.trim() !== expectedText.trim()) return refused('source_text');
      if (standalone) {
        if (articles[0] !== article) return refused('not_first_article');
        if ((!invited && outer.trim().startsWith('@')) || /Replying to|En réponse à/i.test(article.innerText))
          return refused('nested_reply');
        if (articles.slice(1).some(a => self.includes(status(permalink(a))?.[1].toLowerCase())))
          return JSON.stringify({url: link.href, already_replied: true, clicked: false});
      }
      const buttons = own(article, '[data-testid="reply"]');
      if (buttons.length !== 1) return refused('reply_button:' + buttons.length);
      if (composing) {
        const editors = [...document.querySelectorAll('[role="dialog"] [data-testid="tweetTextarea_0"]')];
        if (editors.length !== 1) return refused('composer_editors:' + editors.length);
        const dialog = editors[0].closest('[role="dialog"]');
        const copies = [...dialog.querySelectorAll('article')].filter(a => a.closest('[role="dialog"]') === dialog);
        if (copies.length !== 1) return refused('dialog_copies:' + copies.length);
        const why = copyRefusal(copies[0]);
        if (why) return why;
      }
      if (click) buttons[0].click();
      const source = [...article.querySelectorAll('[data-testid="tweetText"]')]
        .map(el => el.innerText || '').join('\n');
      const videos = own(article, 'video');
      const mediaId = videos.length === 1 ? (videos[0].poster || '').match(/\/(?:ext_tw_video_thumb|amplify_video_thumb)\/(\d+)\//)?.[1] || '' : '';
      return JSON.stringify({url: link.href, text: source, outer_text: outer, clicked: click,
                             has_video: videos.length === 1, media_id: mediaId});
    })()""".replace("__TARGET__", json.dumps(sid)).replace("__AUTHOR__", json.dumps(expected))
    js = js.replace("__CLICK__", json.dumps(click)).replace("__SELF__", json.dumps(sorted(self_handles)))
    js = js.replace("__STANDALONE__", json.dumps(account.current().standalone_replies_only))
    js = js.replace("__INVITED__", json.dumps(invited_only)).replace("__EXPECTED_TEXT__", json.dumps(expected_text))
    js = js.replace("__COMPOSING__", json.dumps(composing))
    try:
        for attempt in range(2):
            opened = json.loads(safari._run_js(js.replace("__EXPAND__", json.dumps(attempt == 0)), 10, log_prefix="[REPLY]") or "null")
            if opened != "expand_parent":
                break
            time.sleep(1)
    except (TypeError, ValueError):
        log.info("[REPLY] Source DOM did not identify one exact original/composer parent: %s", url)
        return False
    if isinstance(opened, str) and opened.startswith("refused"):
        log.info("[REPLY] Source DOM refused (%s)%s: %s", opened.partition(":")[2] or "unlabeled",
                 " while composing" if composing else "", url)
        if opened.partition(":")[2].startswith("copy_text") and expected_text:
            trimmed = expected_text.strip()
            log.info("[REPLY] Expected source len=%d tail=%r", len(trimmed), trimmed[-60:])
        if composing and opened.partition(":")[2].startswith("composer_editors"):
            # A reply-restricted parent never opens a dialog; remember the
            # exact status for a day so rediscovery stops burning cycles.
            # Disposable process memory, never a claim or a permanent record.
            while len(_no_composer) > 200:
                del _no_composer[min(_no_composer, key=_no_composer.get)]
            _no_composer[sid] = time.monotonic()
        return False
    if not (isinstance(opened, dict) and isinstance(opened.get("url"), str)
            and x_urls.status_id(opened["url"]) == sid
            and x_urls.author(opened["url"]) == expected):
        return False
    if opened.get("page_composer"):
        seen = _recent(_click_reads, sid)
        if seen is None:
            log.info("[REPLY] X's reply page is open, but this post was not verified at the click; draft left unsent: %s", url)
            return False
        opened = {**opened, "has_video": seen[1], "media_id": seen[2]}
    if opened.get("already_replied") is True:
        if on_answered is not None:
            on_answered()
        return False
    if invited_only:
        from ..guards import reply_intent
        outer = opened.get("outer_text") or ""
        reply_intent.remember_opt_out(url, outer)
        why = ("missing full source" if not expected_text else
               "source text changed after drafting" if outer.strip() != expected_text.strip() else
               reply_intent.source_refusal(url, outer))
        if why:
            log.info("[REPLY] Source refused (%s): %s", why, url)
            return False
    from ..guards import reply_selection
    why = (reply_selection.page_refusal(url, opened.get("outer_text") or "", opened)
           if reply_selection.enabled() else
           "" if account.engagement_allowed(opened.get("text") or "", url=url) else "outside the engagement niche")
    if not why and not counted and not _reply_engagement_ok(url):
        why = "below the required observed likes"
    if why:
        # 2026-11-25: this refusal was silent; a live test could not tell which rule had fired.
        log.info("[REPLY] Opened source refused (%s): %s", why, url)
    if click and opened.get("clicked") is True and not why:
        _remember(_click_reads, sid, (time.monotonic(), opened.get("has_video"), opened.get("media_id")))
    return opened.get("clicked") is click and not why


def _attach_gif(query: str) -> bool:
    """Pick the first result of X's own GIF search in the open composer.

    Verified live on an empty draft (2026-11-25): the toolbar's gifSearchButton
    opens the picker, gifSearchSearchInput takes the query, a click on a
    gifSearchGifImage result attaches it and returns focus to the editor.
    Any failure closes the picker and leaves the text draft as it was."""
    dialog = '[role="dialog"]'
    try:
        opened = safari._run_js(r"""(()=>{const e=document.querySelectorAll('[role="dialog"] [data-testid="tweetTextarea_0"]');
          const b=document.querySelector('[role="dialog"] [data-testid="gifSearchButton"]');
          if(e.length!==1||!b||b.getAttribute('aria-disabled')==='true')return 'no';b.click();return 'ok'})()""", 8, log_prefix="[REPLY]")
        if opened != "ok":
            return False
        time.sleep(2)
        typed = safari._run_js(r"""(()=>{const i=document.querySelector('[data-testid="gifSearchSearchInput"]');if(!i)return 'no';
          const set=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;i.focus();set.call(i,__QUERY__);
          i.dispatchEvent(new Event('input',{bubbles:true}));return 'ok'})()""".replace("__QUERY__", json.dumps(query)), 8, log_prefix="[REPLY]")
        picked = "no"
        if typed == "ok":
            time.sleep(4)
            picked = safari._run_js(r"""(()=>{const i=document.querySelector('[data-testid="gifSearchSearchInput"]');
              const g=[...document.querySelectorAll('[data-testid="gifSearchGifImage"]')];
              if(!i||i.value!==__QUERY__||!g.length)return 'no';(g[0].closest('[role="button"]')||g[0]).click();return 'ok'})()"""
                                    .replace("__QUERY__", json.dumps(query)), 8, log_prefix="[REPLY]")
        if picked == "ok":
            time.sleep(3)
        state = json.loads(safari._run_js(r"""JSON.stringify((()=>{const d='__DIALOG__';
          const picker=!!document.querySelector('[data-testid="gifSearchSearchInput"]');
          if(picker)document.querySelector(d+' [data-testid="app-bar-back"], '+d+' [data-testid="app-bar-close"]')?.click();
          const editors=document.querySelectorAll(d+' [data-testid="tweetTextarea_0"]');
          if(editors.length===1)editors[0].focus();
          return {picker, editors:editors.length, attached:!!document.querySelector(d+' [data-testid="attachments"] img, '+d+' [data-testid="attachments"] video')};})())"""
                                          .replace("__DIALOG__", dialog), 8, log_prefix="[REPLY]") or "{}")
        return bool(picked == "ok" and not state.get("picker") and state.get("editors") == 1 and state.get("attached"))
    except (TypeError, ValueError):
        return False


@reply_activity()
def reply_to_tweet(tweet_url: str, reply_text: str, *, debate_turn: bool = False,
                   on_refused=None, expected_text: str = "", gif_query: str = "") -> WriteOutcome:
    """Verify the parent and any required like before composing and submitting.

    Returns SHIPPED only when the reply actually shipped, DRY_RUN on a dry
    run, REFUSED when Reply admission or the replied store refuses
    it, FAILED when the page does not open or a Safari step before the
    submit fails (the claim is then released), UNCONFIRMED when
    the submit keystroke fails. Only SHIPPED is truthy.
    Raises StateUnreadable when the ledger or the replied store cannot be
    read: nothing ships until the file is repaired.

    Reply admission (src/guards/reply_admission.py) owns every rule: Blocked
    account, own post, one Reply per post, Debate turn cap, spacing, and the
    final text. It runs once under the Safari lock, which also records the
    Reply, so no other thread can take the last Debate turn or the spacing
    slot between the check and the write. `debate_turn=True` marks an answer
    to someone who answered the account (CONTEXT.md). `on_refused`, when
    given, receives the Refusal of a Reply admission refusal, dry run
    included, so the caller can drop a post admission refused for good.

    ⛔ CALLERS MUST NOT write the replied store before calling this — the
    claim below REFUSES anything already in it. Bug 2026-06-07: five bots
    "locked the URL in BEFORE posting" (direct_reply/_reply_to_tweets,
    early_bird, mega_watch, reply_bot, roast) → the chokepoint saw their own
    premark and silently skipped 100% of their replies since 2026-06-05
    17:46, while their unconditional log_reply() calls kept writing phantom
    rows into engagement_log (the "941 replies" day was mostly fiction;
    bot.log 'Reply posted!' said 140). The claim happens here, right before
    the Safari write; a dry run never claims, so the store only ever holds
    Replies that shipped, were visibly pre-existing, or whose submission was uncertain."""
    from ..guards import action_guard, active_hours, replied_store, reply_admission, reply_budget
    # Set by an admitting verdict: the exact text to send, and its author.
    admitted_text = author = ""
    submitted_at = None
    own_url = ""

    def admit():
        from . import x_urls
        held = _no_composer.get(x_urls.status_id(tweet_url))
        if held is not None and time.monotonic() - held <= _NO_COMPOSER_TTL_SECONDS:
            log.info("[REPLY] Reply dialog would not open for this parent earlier; "
                     "skipping it for a day: %s", tweet_url)
            return WriteOutcome.REFUSED
        if settings.get("REPLY_INVITED_ONLY"):
            from ..guards import reply_intent
            if not expected_text or reply_intent.source_refusal(tweet_url, expected_text):
                return WriteOutcome.REFUSED
        # Not a second admission rule: _safari_lock raises OutsideActiveHours on
        # entry, so Overnight is turned into the refusal callers expect before
        # the lock. judge_reply still judges Waking hours under it.
        if not active_hours.may_reply():
            log.info(f"[REPLY] Overnight or stop requested — skipping: {tweet_url}")
            return WriteOutcome.REFUSED
        return None

    def judge():
        nonlocal admitted_text, author
        verdict = reply_admission.judge_reply(tweet_url, reply_text, debate_turn=debate_turn)
        if not verdict:
            log.info(f"[REPLY] not admitted ({verdict.refusal.value}: {verdict.reason}): "
                     f"{tweet_url} {(reply_text or '')[:120]!r}")
            if on_refused is not None:
                on_refused(verdict.refusal)
            return WriteOutcome.REFUSED
        admitted_text, author = verdict.text, verdict.author
        return None

    def claim():
        # ONE reply per tweet, EVER (operator 2026-06-05). claim() checks
        # and marks under one lock; admission already read the store, this
        # is the atomic word on it. A dry run never gets here.
        if not replied_store.claim(tweet_url):
            log.info(f"[REPLY] already replied to this tweet (chokepoint dedup) — skipping: {tweet_url}")
            return WriteOutcome.REFUSED
        return None

    def steps():
        nonlocal submitted_at, own_url
        # A pre-submit failure releases the claim unless the page proves
        # that this conversation already has an answer from us.
        sent = False
        answered_before = False

        def remember_answered():
            nonlocal answered_before
            answered_before = True

        target_options = {"expected_text": expected_text} if settings.get("REPLY_INVITED_ONLY") else {}

        try:
            # Make sure Safari is focused first
            if not _activate_or_abort(tweet_url):
                return WriteOutcome.FAILED
            time.sleep(0.5)

            log.info(f"Opening tweet: {tweet_url}")
            if not _open_or_abort(tweet_url, "REPLY"):
                return WriteOutcome.FAILED
            # Sleeps trimmed 2026-06-09 (operator: "BOT REALLY SLOW... ACCELERATE"):
            # 22s of fixed waits/reply → ~15s. Page load keeps the biggest margin.
            time.sleep(6)

            # Make sure Safari is in front
            if not _activate_or_abort(tweet_url):
                return WriteOutcome.FAILED
            time.sleep(0.5)

            if not _reply_target(tweet_url, on_answered=remember_answered, **target_options):
                log.info("[REPLY] Opened target is self, nested, already answered or unverifiable: %s", tweet_url)
                return WriteOutcome.REFUSED
            # Authorize only this parent's required like, after admission,
            # the permanent claim and the actual standalone-page verification.
            from ..guards import reply_parent_like
            if ((not settings.get("REPLY_INVITED_ONLY") or settings.get("REPLY_REQUIRE_PARENT_LIKE"))
                    and reply_parent_like.wanted(tweet_url)):
                token = _REPLY_LIKE_PARENT.set(tweet_url)
                try:
                    with reply_parent_like.scope(tweet_url, expected_text):
                        liked = _ensure_parent_liked(tweet_url)
                finally:
                    _REPLY_LIKE_PARENT.reset(token)
                if not liked:
                    log.info("[REPLY] Parent like not confirmed; leaving Reply unsent: %s", tweet_url)
                    return WriteOutcome.REFUSED
                log.info("[REPLY] Parent like confirmed: %s", tweet_url)
                time.sleep(1)

            log.info("Clicking reply...")
            if not _reply_target(tweet_url, click=True, on_answered=remember_answered, **target_options):
                log.info(f"[REPLY] Reply target changed or its button is unreadable: {tweet_url}")
                return WriteOutcome.REFUSED
            time.sleep(3)  # Wait for reply box to open

            # Paste the reply (clipboard handles accents correctly)
            log.info("Pasting reply...")
            if not _paste_or_abort(admitted_text, "REPLY"):
                return WriteOutcome.FAILED
            time.sleep(2)  # Wait for paste to complete
            if gif_query:
                # Operator, 2026-11-25: "ideally add a GIF". Best effort: the Reply ships without one.
                log.info("[REPLY] GIF %s: %r", "attached" if _attach_gif(gif_query) else "not attached", gif_query)
                if not _post_ready():
                    log.info("[REPLY] The Post button stayed disabled after the GIF; leaving the draft unsent.")
                    return WriteOutcome.FAILED

            log.info("Submitting reply...")
            require_active()  # last point where a stop still means nothing sent
            if settings.get("REPLY_INVITED_ONLY") and not _reply_target(
                    tweet_url, on_answered=remember_answered, expected_text=expected_text, composing=True):
                log.info("[REPLY] Invitation or exact source changed; leaving draft unsent.")
                return WriteOutcome.REFUSED
            startup = reply_admission.judge_startup()
            if not startup:
                log.info("[REPLY] Startup video is not confirmed; leaving the prepared Reply unsent.")
                if on_refused is not None:
                    on_refused(startup.refusal)
                return WriteOutcome.REFUSED
            if not _reply_engagement_ok(tweet_url):
                log.info("[REPLY] Parent no longer has the required observed likes; leaving draft unsent.")
                return WriteOutcome.REFUSED
            from ..guards import watch_curation
            from ..core import account
            from ..core import coach_picks
            if (watch_curation.fast() and account.watched_url(tweet_url) and not watch_curation.fresh(tweet_url)
                    and not coach_picks.picked(tweet_url)):      # a coach pick has no two-minute window (2026-12-07)
                log.info("[REPLY] Watched source missed its first-minute window; leaving draft unsent.")
                return WriteOutcome.REFUSED
            from ..guards import reply_selection
            if why := reply_selection.freshness_refusal(tweet_url):
                log.info("[REPLY] Source expired before submission: %s", why)
                if on_refused is not None:
                    on_refused(reply_admission.Refusal.STALE_CANDIDATE)
                return WriteOutcome.REFUSED
            # From here X may hold the reply: a failed submit keeps the claim
            # so the tweet never gets a second one.
            if why := reply_budget.begin(tweet_url, admitted_text):
                log.info("[REPLY] Submission refused: %s", why)
                return WriteOutcome.REFUSED
            sent = True
            submitted_at = active_hours.now_local()
            if not _submit_or_abort("REPLY", target=tweet_url):
                return WriteOutcome.UNCONFIRMED
            time.sleep(2)  # Wait for submission
            if settings.get("REPLY_INVITED_ONLY"):
                from . import reply_metrics
                # A successful keystroke is not a publication receipt. Keep the
                # permanent/uncertain claim if the exact recent own status is absent.
                for attempt in range(3):
                    try:
                        own_url = reply_metrics.capture(admitted_text, since=submitted_at, parent=tweet_url)
                    except Exception:
                        log.exception("[REPLY] Could not read the submitted Reply receipt")
                        return WriteOutcome.UNCONFIRMED
                    if own_url:
                        break
                    if attempt < 2:
                        time.sleep(2)
                if not own_url:
                    log.warning("[REPLY] Submission outcome uncertain: no exact own-status receipt for %s; no automatic resend.", tweet_url)
                    return WriteOutcome.UNCONFIRMED
                log.info("[REPLY] Confirmed %s", own_url)
            log.info("Reply posted!")
            return WriteOutcome.SHIPPED
        finally:
            if not sent and not answered_before:
                replied_store.release(tweet_url)

    def rows():
        return [(action_guard.REPLY, tweet_url)] + (
            [(action_guard.DEBATE_TURN, author)] if debate_turn else [])

    def after_record():
        nonlocal own_url
        try:
            reply_budget.confirmed(tweet_url)
        except Exception:
            log.exception("[REPLY] Receipt saved; submission remains conservatively pending")
        # Passive bookkeeping only, after the confirmed ledger row. Neither a
        # missing URL nor a failed analytics write can undo a shipped outcome.
        from ..core import reply_feedback
        from . import reply_metrics
        try:
            if not own_url:
                own_url = reply_metrics.capture(admitted_text, since=submitted_at, parent=tweet_url)
        except Exception:
            log.info("[REPLY-FEEDBACK] Published URL not visible for %s", tweet_url)
        try:
            reply_feedback.record_confirmed(tweet_url, admitted_text, own_url, now=submitted_at)
            from ..guards import meme_repost_store
            meme_repost_store.note_reply(x_urls.canonical_status_url(tweet_url))
        except Exception:
            log.exception("[REPLY-FEEDBACK] Could not save shipped Reply %s", tweet_url)

    # Admission needs the lock, so a dry run stops under it; it never claims.
    return confirmed_write.run(
        "REPLY", WriteOutcome, would=lambda: f"reply to {tweet_url}: {admitted_text[:160]!r}",
        rows=rows, before_lock=(admit,), under_lock=(judge, confirmed_write.DRY_RUN_EXIT, claim),
        steps=steps, after_record=after_record)


def read_share_post(tweet_url: str) -> dict:
    """Read an exact video post before its review; {} when unreadable."""
    from ..guards import video_share_store
    from . import repost_page
    url = x_urls.canonical_status_url(tweet_url)
    if config.dry_run() or not settings.get("VIDEO_SHARE_ENABLED") or not video_share_store.eligible(url):
        return {}
    with safari._safari_lock:
        try:
            if not _open_or_abort(url, "VIDEO-SHARE"):
                return {}
            time.sleep(4)
            return repost_page.read(url, "meme_read")
        finally:
            safari.close_front_tab()


def _share_receipt(take: str, since) -> str:
    """Our own profile's newest posts: the one carrying exactly these words, posted since `since`."""
    from datetime import datetime, timedelta
    from ..core import account
    try:
        if not safari.open_url(config.BOT_PROFILE_URL):
            return ""
        time.sleep(6)
        rows = json.loads(safari._run_js(r"""JSON.stringify([...document.querySelectorAll('article')].slice(0,8).map(a=>{
          const l=[...a.querySelectorAll('a[href*="/status/"]')].find(x=>x.querySelector('time'));
          return {href:l?l.href:'',at:l?l.querySelector('time').getAttribute('datetime'):'',
                  text:a.querySelector('[data-testid="tweetText"]')?.innerText||''};}))""", 10, log_prefix="[VIDEO-SHARE]") or "[]")
    except (TypeError, ValueError):
        return ""
    words = re.findall(r"\w+", take)
    for row in rows if isinstance(rows, list) else []:
        url = x_urls.canonical_status_url(row.get("href", "")) if isinstance(row, dict) else ""
        try:
            posted = datetime.fromisoformat(str(row.get("at", "")).replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            continue
        if (url and x_urls.author(url) in account.own_handles() and posted >= since - timedelta(seconds=60)
                and re.findall(r"\w+", row.get("text", "")) == words):
            return url
    return ""


def post_video_share(tweet_url: str, take: str, media_id: str, source_text: str) -> WriteOutcome:
    """Post another account's video through its own Post Video menu, with our take.

    Verified live without submitting (2026-11-25): a right-click on the player
    offers "Post Video"; it opens /compose/post with the clip attached beside
    postVideoRemove and the editor focused. SHIPPED needs an exact own-status receipt."""
    from ..guards import action_guard, active_hours, content_guard, video_share_store
    from ..video import repost_review
    from . import repost_page
    url = x_urls.canonical_status_url(tweet_url)
    claimed = sent = False

    def admit():
        if not url or not repost_review.take_ok(take) or not media_id.isdigit():
            return WriteOutcome.REFUSED
        ok, why = content_guard.validate(take, kind="original", short_title=True)
        why = why if not ok else video_share_store.refusal(url, media_id)
        if not why and not active_hours.is_active():
            why = "outside Waking hours"
        if why:
            log.info("[VIDEO-SHARE] not admitted (%s): %s", why, url)
            return WriteOutcome.REFUSED
        return None

    def claim():
        nonlocal claimed
        claimed = video_share_store.claim(url, take, media_id)
        return None if claimed else WriteOutcome.REFUSED

    def steps():
        nonlocal sent
        try:
            if not _activate_or_abort(url) or not _open_or_abort(url, "VIDEO-SHARE"):
                return WriteOutcome.FAILED
            time.sleep(6)
            page = repost_page.read(url, "meme_read")
            if (not page or x_urls.canonical_status_url(page.get("url", "")) != url or page.get("media_id") != media_id
                    or page.get("has_video") is not True or page.get("text") != source_text):
                log.info("[VIDEO-SHARE] Source changed since its review; nothing posted: %s", url)
                return WriteOutcome.REFUSED
            opened = safari._run_js(r"""(()=>{const id=__ID__;
              const article=[...document.querySelectorAll('article')].find(a=>[...a.querySelectorAll('a[href]')].some(l=>l.querySelector('time')&&l.pathname.endsWith('/status/'+id)));
              const videos=article?[...article.querySelectorAll('video')].filter(v=>!v.closest('[data-testid="quoteTweet"], div[role="link"]')):[];
              if(videos.length!==1)return 'videos:'+videos.length;
              const r=videos[0].getBoundingClientRect();videos[0].scrollIntoView({block:'center'});
              const b=videos[0].getBoundingClientRect();
              const o={bubbles:true,cancelable:true,composed:true,view:window,clientX:b.left+b.width/2,clientY:b.top+b.height/2,button:2,buttons:2};
              const t=document.elementFromPoint(o.clientX,o.clientY)||videos[0];
              if(!article.contains(t))return 'covered';
              for(const n of ['pointerdown','mousedown','contextmenu','pointerup','mouseup'])
                t.dispatchEvent(new (n.startsWith('pointer')?PointerEvent:MouseEvent)(n,o));
              return 'ok'})()""".replace("__ID__", json.dumps(x_urls.status_id(url))), 10, log_prefix="[VIDEO-SHARE]")
            if opened != "ok":
                log.info("[VIDEO-SHARE] Video menu did not open (%s): %s", opened, url)
                return WriteOutcome.FAILED
            time.sleep(1.5)
            clicked = safari._run_js(r"""(()=>{const m=[...document.querySelectorAll('[role="menuitem"]')]
              .filter(e=>/^Post Video$/i.test((e.innerText||'').trim()));if(m.length!==1)return 'items:'+m.length;m[0].click();return 'ok'})()""",
                                     10, log_prefix="[VIDEO-SHARE]")
            if clicked != "ok":
                log.info("[VIDEO-SHARE] No single Post Video item (%s): %s", clicked, url)
                return WriteOutcome.FAILED
            time.sleep(4)
            composer = r"""JSON.stringify((()=>{const e=[...document.querySelectorAll('[role="dialog"] [data-testid="tweetTextarea_0"]')];
              const d=e.length===1?e[0].closest('[role="dialog"]'):null;
              // The clip shows as a video in quoteVideoSlot or as a thumbnail under attachments,
              // always beside postVideoRemove; its media ID is in the thumbnail address either way.
              const ids=d&&d.querySelector('[data-testid="postVideoRemove"]')?[...d.querySelectorAll('video,img')]
                .map(m=>((m.poster||m.src||'').match(/\/(?:ext_tw_video_thumb|amplify_video_thumb)\/(\d+)\//)||[])[1]).filter(Boolean):[];
              const v=[...new Set(ids)];
              return {route:location.pathname,editors:e.length,videos:v.length,poster:v.length===1?'/'+v[0]+'/':'',
                      text:(e[0]?.innerText||'').replace(/\s+/g,' ').trim()};})())"""
            def composed(text):
                try:
                    state = json.loads(safari._run_js(composer, 10, log_prefix="[VIDEO-SHARE]") or "{}")
                except (TypeError, ValueError):
                    return False
                return (state.get("route") in ("/compose/post", "/compose/tweet") and state.get("editors") == 1
                        and state.get("videos") == 1 and f"/{media_id}/" in state.get("poster", "")
                        # X draws an emoji as an image, so the editor's text holds the words only
                        # (first live test: "Superhero carpool chaos 😂" never matched itself).
                        and re.findall(r"\w+", state.get("text", "")) == re.findall(r"\w+", text))
            if not composed(""):
                log.info("[VIDEO-SHARE] Composer does not hold exactly this video; nothing posted: %s", url)
                return WriteOutcome.FAILED
            if not _paste_or_abort(take, "VIDEO-SHARE"):
                return WriteOutcome.FAILED
            time.sleep(2)
            require_active()  # last point where a stop still means nothing sent
            if not composed(" ".join(take.split())) or video_share_store.refusal(own=url):
                log.info("[VIDEO-SHARE] Draft or window changed before submit; nothing posted: %s", url)
                return WriteOutcome.REFUSED
            sent = True
            since = active_hours.now_local()
            if not _submit_or_abort("VIDEO-SHARE", target=url):
                return WriteOutcome.UNCONFIRMED
            time.sleep(4)
            # The composer returns to the source page, where the new post never shows (first live
            # share, 2026-11-25: posted, yet "uncertain"). The receipt is on our own profile.
            for attempt in range(3):
                receipt = _share_receipt(take, since)
                if receipt:
                    log.info("[VIDEO-SHARE] Confirmed %s", receipt)
                    return WriteOutcome.SHIPPED
                time.sleep(4)
            log.warning("[VIDEO-SHARE] Submission outcome uncertain for %s; no automatic resend.", url)
            return WriteOutcome.UNCONFIRMED
        finally:
            if claimed and not sent:
                video_share_store.settle(url, shipped=False)

    return confirmed_write.run(
        "VIDEO_SHARE", WriteOutcome, would=lambda: f"post the video of {url} with {take!r}",
        rows=lambda: [(action_guard.VIDEO_SHARE, url)],
        before_lock=(admit, confirmed_write.DRY_RUN_EXIT), under_lock=(claim,),
        steps=steps, after_record=lambda: video_share_store.settle(url, shipped=True))


_STUDIO_POSTS = r"""(() => JSON.stringify([...document.querySelectorAll('article[data-testid="tweet"]')].slice(0, 10).map(a => {
  const own = e => e?.closest('article[data-testid="tweet"]') === a && !e.closest('[data-testid="quoteTweet"], div[role="link"]');
  const stamp = [...a.querySelectorAll('time')].find(own);
  const link = stamp?.closest('a[href*="/status/"]');
  const body = [...a.querySelectorAll('[data-testid="tweetText"]')].find(own);
  return {url: link ? link.href : '', at: stamp ? stamp.getAttribute('datetime') : '',
          words: ((body?.innerText || '').match(/[\p{L}\p{N}_]+/gu) || []),
          video: [...a.querySelectorAll('video')].some(own),
          sources: [...a.querySelectorAll('a[href*="/status/"]')].filter(e => !own(e)).map(e => e.href),
          // 2026-12-04, first live clip: X draws the quoted post as a div[role=link] with no status
          // link inside; its author's @handle is what identifies it.
          quoted: [...a.querySelectorAll('[data-testid="quoteTweet"], div[role="link"]')]
            .flatMap(q => (q.innerText.match(/@[A-Za-z0-9_]{1,15}/g) || []).map(h => h.slice(1).toLowerCase()))};
})))()"""


def _unlinked(words: list) -> list:
    """X draws a bare domain in a caption as a link ("redothat.ai" reads "https://redothat.ai"):
    the scheme it adds is not one of the caption's words (2026-12-05, the first face-swap post)."""
    return [w for w in words if w.casefold() not in ("https", "http")]


def _studio_receipt(caption: str, since, *, quote: str = "", video: bool = False, replies: bool = False) -> str:
    """Our newest own post carrying exactly the caption's words, posted since `since`.

    The caption's words lead the post's text: X hides the quoted status link when it turns the
    post into a quote, and draws emoji as images, so only letters and digits are compared. A reply
    (`replies`) is looked for on the profile's Replies tab."""
    from datetime import datetime, timedelta
    from ..core import account
    from . import grok_imagine
    wanted = grok_imagine.words(caption)
    for attempt in range(5):
        require_active()
        if attempt in (0, 2):
            page = config.BOT_PROFILE_URL.rstrip("/") + ("/with_replies" if replies else "")
            safari._run_js("location.href=" + json.dumps(page) + "; 'studio-receipt';", 8)
            time.sleep(6)
        try:
            rows = json.loads(safari._run_js(_STUDIO_POSTS, 10, log_prefix="[STUDIO]") or "[]")
        except (TypeError, ValueError):
            rows = []
        for row in rows if isinstance(rows, list) else []:
            url = x_urls.canonical_status_url(row.get("url", "")) if isinstance(row, dict) else ""
            try:
                posted = datetime.fromisoformat(str(row.get("at", "")).replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                continue
            quoted = {x_urls.canonical_status_url(u) for u in row.get("sources", [])}
            quoted_by = set(row.get("quoted", []))
            if (url and x_urls.author(url) in account.own_handles() and posted >= since - timedelta(seconds=60)
                    and _unlinked(row.get("words", []))[:len(wanted)] == wanted and (not video or row.get("video"))
                    and (not quote or quote in quoted or x_urls.author(quote) in quoted_by
                         or "status" in row.get("words", []))):
                return url
        time.sleep(3)
    return ""


_SWAP_TAG = re.compile(r"\(([^()]{2,40}?) version\)", re.I)
_CREDIT_LINE = re.compile(r"^[ \t]*made with @grok\b.*$", re.I | re.M)


def _studio_frame(caption: str) -> tuple:
    """What every studio caption of a series repeats: the Account's `caption_frame` words (creative.toml) and the
    cast's names in the caption, with their parts. The near-duplicate check reads a caption without them.

    2026-12-06, 22:20: a 7/10 WoW Forever episode was refused as a near-duplicate of the 10:26 one: they shared
    only the series' "POV: Elon and Optimus just ... in WoW Forever"."""
    try:
        from ..creative import config as creative_config
        cfg = creative_config.load()
        frame = list(cfg.caption_frame)
        cast = [person for person, _label in cfg.faceswap_profiles]
    except Exception:
        frame, cast = [], []
    names = [person for person in cast if person and person.casefold() in (caption or "").casefold()]
    parts = [part for name in names for part in name.split() if len(part) >= 3]
    return tuple(frame + names + parts)


def _swap_frame(caption: str) -> tuple:
    """What every face-swap caption repeats: the "(Donald Trump version)" tag, the cast's names and their
    parts, and the credit line. The near-duplicate check reads a caption without them.

    2026-12-06: captions name the person inside the sentence since 07:15, so every Trump caption shared the
    name and the credit with the last Trump swap: an 8/10 remake was set aside twice at 08:48."""
    found = list(_SWAP_TAG.finditer(caption or ""))
    names = [m.group(1).strip() for m in found]
    try:
        from ..creative import config as creative_config
        cast = [person for person, _label in creative_config.load().faceswap_profiles]
    except Exception:
        cast = []
    names += [person for person in cast if person and person.casefold() in (caption or "").casefold()]
    parts = [part for name in names for part in name.split() if len(part) >= 3]
    return tuple([m.group(0) for m in found] + names + parts + _CREDIT_LINE.findall(caption or ""))


def faceswap_refusal(path, caption: str, source: str) -> str:
    """Why post_faceswap would refuse this remake now; "" when it would try it. The chokepoint asks it
    again at the post. The caller asks it first to set a refused remake aside, so it never holds the
    others (2026-12-06: one refused remake held the queue from 23:11 to 06:50)."""
    from pathlib import Path
    from ..core import reply_wording
    from ..guards import active_hours, content_guard, creative_store, respect_list
    caption = reply_wording.apply(_scrub_metadata_leaks(" ".join(str(caption).split())), kind="original")
    source = (x_urls.canonical_status_url(source) or str(source).strip()) if source else ""
    why = creative_store.refusal("faceswap", source)
    if not why and not source:
        why = "a face swap names the clip it remakes"
    if not why and not caption:
        why = "empty caption"
    if not why and not Path(path).is_file():
        why = "clip file missing"
    if not why:
        ok, reason = content_guard.validate(caption, kind="original", short_title=True)
        why = "" if ok else reason
    if not why and respect_list.scrub_text_or_skip(caption)[1]:
        why = "respect list"
    if not why and content_guard.is_duplicate(caption, frame=_swap_frame(caption)):
        why = "near-duplicate of a recent post"
    if not why and not active_hours.is_active():
        why = "outside Waking hours"
    return why


def post_faceswap(path, caption: str, source: str) -> WriteOutcome:
    """A face-swap remake of a viral clip (Operator, 2026-12-05), uploaded from disk with our caption.

    The claim in creative_store (kind `faceswap`, source = the clip it remakes) comes before any
    browser step and is kept once the Post click may have happened; SHIPPED needs our own status
    on the profile with the caption's words and a video."""
    from pathlib import Path
    from ..core import reply_wording
    from ..core.state_errors import StateUnreadable
    from ..guards import action_guard, active_hours, content_guard, creative_store, respect_list
    from ..guards.active_hours import OutsideActiveHours
    from ..video import config as video_config
    from . import grok_imagine, safari_video
    # The Operator, 2026-12-08, 08:52: "when you post a ReDoThat please jump a line with \\n when you write made with
    # grok and ReDoThat": spaces are tidied line by line; the caption's own line breaks stay.
    caption = "\n".join(" ".join(line.split()) for line in str(caption).splitlines())
    caption = re.sub(r"\n{3,}", "\n\n", caption).strip()
    caption = reply_wording.apply(_scrub_metadata_leaks(caption), kind="original")
    source = (x_urls.canonical_status_url(source) or str(source).strip()) if source else ""
    state = {"ident": "", "sent": False, "url": "", "composer": None}

    def admit():
        why = faceswap_refusal(path, caption, source)
        if why:
            log.info("[FACESWAP] Post not admitted (%s): %r", why, caption[:120])
            return WriteOutcome.REFUSED
        return None

    def claim():
        state["ident"] = creative_store.claim("faceswap", source, caption, str(path))
        return None if state["ident"] else WriteOutcome.REFUSED

    def steps():
        try:
            composer = state["composer"] = safari_video.Composer(path, caption, video_config.load(), check=require_active)
            composer.prepare(studio=True)
            require_active()  # the last point where a stop still means nothing sent
            if not composer.ready(check=False):
                return WriteOutcome.REFUSED
            since = active_hours.now_local()
            state["sent"] = True
            if not composer.click_post():
                state["sent"] = False
                return WriteOutcome.FAILED
            time.sleep(6)
            state["url"] = _studio_receipt(caption, since, video=True)
            return WriteOutcome.SHIPPED if state["url"] else WriteOutcome.UNCONFIRMED
        except (OutsideActiveHours, StateUnreadable):
            raise
        except Exception as exc:
            log.info("[FACESWAP] Post step failed (%s: %s)", type(exc).__name__, exc)
            return WriteOutcome.UNCONFIRMED if state["sent"] else WriteOutcome.FAILED
        finally:
            try:
                if not state["sent"] and state["composer"] is not None:
                    state["composer"].close()
                grok_imagine.close_tab_on("x.com", "twitter.com")
            except Exception:
                log.exception("[FACESWAP] Tab cleanup failed")

    try:
        outcome = confirmed_write.run(
            "FACESWAP", WriteOutcome, would=lambda: f"post a face swap {caption!r} remaking {source}",
            rows=lambda: [(action_guard.CREATIVE, source or None)],
            before_lock=(admit, confirmed_write.DRY_RUN_EXIT), under_lock=(admit, claim),
            steps=steps, after_record=lambda: creative_store.settle(state["ident"], shipped=True, url=state["url"]),
            close_tab=False)
    finally:
        if state["ident"] and not state["sent"]:
            creative_store.settle(state["ident"], shipped=False, sent=False)
    if outcome:
        log.info("[FACESWAP] Confirmed %s", state["url"])
        content_guard.note_posted(caption)
        _record_posted(caption)
        _register_own_original(state["url"])
    elif outcome is WriteOutcome.UNCONFIRMED:
        log.warning("[FACESWAP] Outcome uncertain; claim kept, never resent.")
    return outcome


# The open page's address and its interstitial, not the timeline. A post's words are not a warning.
_BANGER_WARNING = r"""(() => {
  const box = document.querySelector('[data-testid="empty_state"]');
  const alerts = [...document.querySelectorAll('[role="alert"]')].slice(0, 3).map(el => el.innerText || '');
  return JSON.stringify({href: location.href, text: [box ? box.innerText : '', ...alerts].join('\n').slice(0, 400)});
})()"""


def _banger_warning() -> str:
    """Why the open X page is an account interstitial. Empty on an ordinary page."""
    from ..banger.safety import warning_reason
    try:
        raw = safari._run_js(_BANGER_WARNING, 8, log_prefix="[BANGER]") or ""
        data = json.loads(raw)
    except (OSError, TypeError, ValueError):
        return ""
    if not isinstance(data, dict):
        return ""
    return warning_reason(str(data.get("href") or ""), str(data.get("text") or ""))


def banger_receipt(caption: str, since) -> tuple[str, str]:
    """Whether the profile shows this caption on a video posted since `since`.

    Returns ('found', url), ('absent', '') or ('unreadable', ''). Takes the Safari lock and posts
    nothing. Raises AccountWarning when X shows an account interstitial.
    """
    from datetime import datetime, timedelta
    from ..banger.safety import AccountWarning, warning_reason
    from ..core import account
    from . import grok_imagine
    wanted = grok_imagine.words(caption)
    handle = account.current().handle
    loaded = False
    with safari._safari_lock:
        try:
            for _attempt in range(3):
                require_active()
                if not safari.open_url(f"https://x.com/{handle}"):
                    time.sleep(2)
                    continue
                time.sleep(4)
                reason = _banger_warning()
                if reason:
                    raise AccountWarning(reason)
                try:
                    info = json.loads(safari._run_js(
                        "JSON.stringify({host:location.hostname,href:location.href,"
                        "profile:!!document.querySelector('[data-testid=\"UserName\"], [data-testid=\"primaryColumn\"]')})",
                        8, log_prefix="[BANGER]") or "{}")
                except (TypeError, ValueError):
                    info = {}
                host = str(info.get("host") or "")
                href = str(info.get("href") or "")
                if host not in {"x.com", "www.x.com", "twitter.com", "www.twitter.com"} or not info.get("profile"):
                    time.sleep(2)
                    continue
                if warning_reason(href, ""):
                    raise AccountWarning(warning_reason(href, ""))
                try:
                    rows = json.loads(safari._run_js(_STUDIO_POSTS, 10, log_prefix="[BANGER]") or "[]")
                except (TypeError, ValueError):
                    time.sleep(2)
                    continue
                if not isinstance(rows, list):
                    time.sleep(2)
                    continue
                loaded = True
                for row in rows:
                    url = x_urls.canonical_status_url(row.get("url", "")) if isinstance(row, dict) else ""
                    try:
                        posted = datetime.fromisoformat(str(row.get("at", "")).replace("Z", "+00:00"))
                    except (ValueError, AttributeError, TypeError):
                        continue
                    if (url and x_urls.author(url) in account.own_handles()
                            and posted >= since - timedelta(seconds=60)
                            and _unlinked(row.get("words", []))[:len(wanted)] == wanted
                            and row.get("video")):
                        return "found", url
                time.sleep(2)
        finally:
            try:
                safari.close_front_tab()
            except Exception:
                log.info("[BANGER] Profile tab was left open")
    return ("absent" if loaded else "unreadable"), ""


def post_banger(store, root, row: dict, now) -> WriteOutcome:
    """Upload one checked factory video with the caption the queue supplied.

    The caption is not rewritten. The claim is kept when the click may have landed: an uncertain
    upload is checked on the profile before it is tried again, and a second uncertain one is not
    sent a third time. An account warning pauses the factory and does not count as a failed post.
    """
    import uuid
    from pathlib import Path
    from types import SimpleNamespace
    from ..banger import notify, paths
    from ..banger.rules import caption_problem, collapse
    from ..banger.safety import AccountWarning
    from ..core.state_errors import StateUnreadable
    from ..guards import action_guard, active_hours, content_guard
    from ..guards.active_hours import OutsideActiveHours
    from ..video.security import AccessError
    from . import safari_video
    video_id = str(row.get("id") or "")
    path = Path(str(row.get("path") or ""))
    caption = collapse(row.get("caption") or "")
    state = {"sent": False, "claimed": False, "url": "", "composer": None, "refuse": ""}
    limits = SimpleNamespace(max_download_bytes=200_000_000, browser_upload_seconds=180)

    def admit():
        if not settings.get("BANGER_FACTORY_ENABLED"):
            return WriteOutcome.REFUSED
        why = "" if path.is_file() else "file missing"
        if not why:
            from ..banger.policy import load_policy
            why = caption_problem(caption, str(row.get("creator") or ""), load_policy())
        if not why and content_guard.is_duplicate(caption):
            why = "near-duplicate of a recent post"
        if why:
            state["refuse"] = why
            log.info("[BANGER] Post not admitted (%s): %s", why, video_id)
            return WriteOutcome.REFUSED
        return None

    def claim():
        if store.claim(video_id, uuid.uuid4().hex, now.isoformat()):
            state["claimed"] = True
            return None
        log.info("[BANGER] %s is already claimed", video_id)
        return WriteOutcome.REFUSED

    def steps():
        try:
            composer = state["composer"] = safari_video.Composer(
                path, caption, limits, check=require_active)
            composer.prepare(studio=True)
            reason = _banger_warning()
            if reason:
                raise AccountWarning(reason)
            require_active()
            if not composer.ready(check=False):
                return WriteOutcome.FAILED
            since = active_hours.now_local()
            state["sent"] = True
            if not composer.click_post():
                state["sent"] = False
                return WriteOutcome.FAILED
            time.sleep(6)
            state["url"] = _studio_receipt(caption, since, video=True)
            return WriteOutcome.SHIPPED if state["url"] else WriteOutcome.UNCONFIRMED
        except AccountWarning:
            raise
        except AccessError as exc:
            reason = _banger_warning()
            if reason:
                raise AccountWarning(reason) from exc
            log.info("[BANGER] Composer did not open (%s)", exc)
            return WriteOutcome.UNCONFIRMED if state["sent"] else WriteOutcome.FAILED
        except (OutsideActiveHours, StateUnreadable):
            raise
        except Exception as exc:
            log.info("[BANGER] Post step failed (%s: %s)", type(exc).__name__, exc)
            return WriteOutcome.UNCONFIRMED if state["sent"] else WriteOutcome.FAILED
        finally:
            try:
                if not state["sent"] and state["composer"] is not None:
                    state["composer"].close()
            except Exception:
                log.info("[BANGER] Composer cleanup failed")

    def after_record():
        store.update(video_id, status="published", x_url=state["url"], x_post_id=x_urls.status_id(state["url"]),
                     published_at=now.isoformat(), error="", claim_token="")

    try:
        outcome = confirmed_write.run(
            "BANGER", WriteOutcome, would=lambda: f"post factory video {video_id} {caption!r}",
            rows=lambda: [(action_guard.BANGER, video_id)],
            before_lock=(admit, confirmed_write.DRY_RUN_EXIT), under_lock=(admit, claim),
            steps=steps, after_record=after_record, close_tab=True)
    except AccountWarning as exc:
        if state["claimed"] and not state["sent"]:
            store.update(video_id, status="ready", claim_token="", error=str(exc)[:500])
        paths.pause(root, str(exc))
        notify.alert(store, root, "account_warning", str(exc), day=now.date().isoformat())
        try:
            safari.close_front_tab()
        except Exception:
            log.info("[BANGER] Warning page was left open")
        return WriteOutcome.REFUSED
    except (OutsideActiveHours, StateUnreadable):
        if state["claimed"] and not state["sent"]:
            store.update(video_id, status="ready", claim_token="", error="")
        raise
    if outcome:
        log.info("[BANGER] Confirmed %s", state["url"])
        content_guard.note_posted(caption)
        _record_posted(caption)
        _register_own_original(state["url"])
        return outcome
    if outcome is WriteOutcome.UNCONFIRMED:
        store.update(video_id, status="uncertain", error="upload was uncertain")
        log.warning("[BANGER] Upload of %s was uncertain. The profile is checked before another try.", video_id)
        return outcome
    if outcome is WriteOutcome.FAILED and state["claimed"]:
        _banger_failed(store, root, video_id, now, "composer did not send")
        return outcome
    if state["refuse"]:
        status = "failed" if state["refuse"] == "file missing" else "skipped"
        if state["claimed"]:
            store.update(video_id, status=status, claim_token="", error=state["refuse"])
        else:
            store.update(video_id, status=status, error=state["refuse"])
    return outcome


def _banger_failed(store, root, video_id: str, now, detail: str) -> None:
    """A send that did not happen goes back to ready. Three in a day pause the factory."""
    from ..banger import notify, paths
    store.update(video_id, status="ready", claim_token="", error=detail[:500])
    store.event("publish_failed", detail, video_id, at=now.isoformat())
    day = now.date().isoformat()
    if store.count_events("publish_failed", day) >= 3 and not paths.paused_reason(root):
        paths.pause(root, "repeated publishing failures")
        notify.alert(store, root, "publish_failures",
                     "Publishing failed three times today. The factory is paused.", day=day)


def post_creative(kind: str, caption: str, *, prompt: str = "", seconds: int = 10, aspect: str = "16:9",
                  quote_url: str = "", slot: str = "", credit: str = "", grok_post: str = "",
                  grok_files=(), coach_href: str = "", page: str = "", lines: bool = False) -> WriteOutcome:
    """A studio post (Operator, 2026-12-04): a Grok Imagine clip, or a short take quoting AI news.

    `life` (2026-12-05) is a short everyday-life post of the persona, text only, typed in X's own
    composer.

    `imagine` and `watch` make the clip on grok.com/imagine and hand it to X with Grok's own
    "Post to X" button, so the post carries the Grok Imagine credit; a `quote_url` at the end of
    the caption makes it a quote of that post. `news` quotes `quote_url` through its own Quote
    menu with the caption as our take. The claim in creative_store comes before any browser step
    and is kept once the Post click may have happened: SHIPPED needs our own status on the profile.

    `grok_post` (2026-12-05) is a clip already made and upscaled to 60 fps by the Agent: it is opened
    and handed to X as it is, with `grok_files` the video ids X may name its file after.

    `coach` (2026-12-09, the Operator: "follow everything the coach says we should do", "just click on like click on
    reply etc") is a text post or a credited quote of the coach's post ideas: `coach_href` is its own Post or Quote
    button (x.com/intent/post?text=...&url=...), pressed on the coach's grok.com `page`; X's composer must hold
    exactly its text (and the quoted post's link). A text the Account rewords (SI for AI) opens the same kind of link
    with our words. `lines` keeps the caption's line breaks, as the coach wrote them.
    """
    from ..core import account, reply_wording
    from ..core.state_errors import StateUnreadable
    from ..guards import action_guard, active_hours, content_guard, creative_store, respect_list
    from ..guards.active_hours import OutsideActiveHours
    from . import grok_imagine, repost_page
    lines = lines or kind == "coach"
    if lines:
        rows = [" ".join(row.split()) for row in str(caption).strip().splitlines()]
        caption = re.sub(r"\n{3,}", "\n\n", "\n".join(
            reply_wording.apply(_scrub_metadata_leaks(row), kind="original") if row else "" for row in rows)).strip()
    else:
        caption = reply_wording.apply(_scrub_metadata_leaks(" ".join(str(caption).split())), kind="original")
    quote = x_urls.canonical_status_url(quote_url) if quote_url else ""
    imagine = kind in ("imagine", "watch")
    credit = " ".join(str(credit or "").split()) if imagine else ""
    coach_query = urllib.parse.parse_qs(urllib.parse.urlsplit(coach_href or "").query)
    coach_quote = (coach_query.get("url") or [""])[0]
    # The credit line ("Made with @grok @imagine") follows the caption on its own line, and the
    # quoted status URL comes last so X shows that post under ours.
    # The watched author's clip is a reply to his post, never a quote (Operator, 2026-12-06: "for Elon i dont
    # want a quote retweet grok imagine, i just want a reply on his post with grok imagine").
    reply_to = quote if kind == "watch" else ""
    text = (caption + (("\n\n" if "\n\n" in caption else "\n") + credit if credit else "")
            + (" " + quote if imagine and quote and not reply_to else ""))
    state = {"ident": "", "sent": False, "grok": "", "url": ""}

    def admit():
        why = creative_store.refusal(kind, quote)
        if not why and quote_url and not quote:
            why = "quoted source is not an exact status URL"
        if not why and imagine and not str(prompt).strip():
            why = "Grok Imagine prompt missing"
        if not why and kind == "news" and not quote:
            why = "a news take quotes its source"
        if not why and kind == "life" and (quote or "http" in caption):
            why = "an everyday story carries no link"
        if not why and kind == "coach":
            parsed = urllib.parse.urlsplit(coach_href or "")
            if (parsed.scheme != "https" or parsed.netloc not in ("x.com", "twitter.com") or parsed.path != "/intent/post"
                    or not coach_query.get("text") or coach_query.get("in_reply_to")):
                why = "a coach post is made through the coach's own Post or Quote button"
            elif (x_urls.canonical_status_url(coach_quote) if coach_quote else "") != quote:
                why = "the coach's button quotes another post"
            elif "http" in caption:
                why = "the coach's text carries no link of its own"
        if not why and not caption:
            why = "empty caption"
        if not why:
            ok, reason = content_guard.validate(caption, kind="original", short_title=True)
            why = "" if ok else reason
        if not why and respect_list.scrub_text_or_skip(caption)[1]:
            why = "respect list"
        if not why and content_guard.is_duplicate(caption, frame=_studio_frame(caption)):
            why = "near-duplicate of a recent post"
        if not why and not active_hours.is_active():
            why = "outside Waking hours"
        if why:
            log.info("[STUDIO] %s not admitted (%s): %r", kind, why, caption[:120])
            return WriteOutcome.REFUSED
        return None

    def claim():
        state["ident"] = creative_store.claim(kind, quote, caption, str(prompt), slot)
        return None if state["ident"] else WriteOutcome.REFUSED

    def imagine_steps():
        try:
            if grok_post:
                page = grok_imagine.open_post(grok_post)
                # The page may stand at the conversation's address (2026-12-05); the clip shown must be ours.
                if not page.get("main") or grok_post not in (page.get("post"), page["main"].get("id")):
                    raise grok_imagine.ImagineError("the rendered clip did not open")
                clip = {"post_id": page["post"], "url": f"{grok_imagine.PAGE}/post/{grok_post}"}
            else:
                clip = grok_imagine.generate(prompt, seconds=seconds, aspect=aspect)
        except grok_imagine.ImagineError as exc:
            log.info("[STUDIO] Grok Imagine produced nothing (%s); nothing posted.", exc)
            return WriteOutcome.FAILED
        state["grok"] = clip["url"]
        creative_store.note_grok(state["ident"], clip["url"])
        try:
            if reply_to:
                grok_imagine.reply_with_clip(grok_post or clip["post_id"], reply_to, account.current().handle,
                                             files=tuple(grok_files) if grok_post else ())
            elif grok_post:
                grok_imagine.share_to_x(clip["post_id"], account.current().handle, files=tuple(grok_files))
            else:
                grok_imagine.share_to_x(clip["post_id"], account.current().handle)
        except grok_imagine.ImagineError as exc:
            log.info("[STUDIO] The clip never reached a ready X composer (%s); nothing posted.", exc)
            return WriteOutcome.FAILED
        if not _activate_or_abort(clip["url"]) or not grok_imagine.focus_editor() or not _paste_or_abort(text, "STUDIO"):
            return WriteOutcome.FAILED
        time.sleep(2)
        view = grok_imagine.composer()
        require_active()  # the last point where a stop still means nothing sent
        if view.get("words") != grok_imagine.words(text) or not view.get("media_ready") or view.get("uploading"):
            log.info("[STUDIO] Draft or ceiling changed before Post; nothing posted (words=%s).", view.get("words"))
            return WriteOutcome.REFUSED
        since = active_hours.now_local()
        state["sent"] = True
        if not grok_imagine.click_post():
            state["sent"] = False
            log.info("[STUDIO] Post button unavailable; nothing posted.")
            return WriteOutcome.FAILED
        time.sleep(5)
        state["url"] = (_studio_receipt(caption, since, video=True, replies=True) if reply_to
                        else _studio_receipt(caption, since, quote=quote, video=True))
        return WriteOutcome.SHIPPED if state["url"] else WriteOutcome.UNCONFIRMED

    def news_steps():
        if not _activate_or_abort(quote) or not _open_or_abort(quote, "STUDIO"):
            return WriteOutcome.FAILED
        time.sleep(5)
        if repost_page.read(quote, "open_quote").get("state") != "menu_opened":
            log.info("[STUDIO] Quote menu did not open; nothing posted: %s", quote)
            return WriteOutcome.FAILED
        time.sleep(1)
        if repost_page.read(quote, "quote").get("state") != "quote_opened":
            log.info("[STUDIO] Quote composer did not open; nothing posted: %s", quote)
            return WriteOutcome.FAILED
        time.sleep(2.5)
        if not grok_imagine.focus_editor() or not _paste_or_abort(caption, "STUDIO"):
            return WriteOutcome.FAILED
        time.sleep(1.5)
        view = grok_imagine.composer()
        # The quote card in X's composer carries no link (verified live, 2026-12-04): the quoted
        # author's @handle under "Quote", on the exact status page whose Quote menu we opened.
        bound = safari._run_js(
            "(() => { const all=[...document.querySelectorAll('[role=\"dialog\"]')].filter(e=>e.getClientRects().length);"
            " const inner=all.filter(d=>!all.some(o=>o!==d&&d.contains(o)));"
            " const ds=inner.filter(d=>d.querySelector('[data-testid^=\"tweetTextarea_\"][contenteditable=\"true\"]'));"
            " if(ds.length!==1) return 'no'; const t=ds[0].innerText.toLowerCase(); const q=t.indexOf('\\nquote\\n');"
            " return q>=0 && t.slice(q).includes('@'+%s+'\\n') ? 'ok' : 'no'; })()"
            % json.dumps(x_urls.author(quote)), 8, log_prefix="[STUDIO]") == "ok"
        require_active()
        if view.get("words") != grok_imagine.words(caption) or not bound or not view.get("post_enabled"):
            log.info("[STUDIO] Quote draft does not hold exactly our take and source; nothing posted.")
            return WriteOutcome.REFUSED
        since = active_hours.now_local()
        state["sent"] = True
        if not grok_imagine.click_post():
            state["sent"] = False
            return WriteOutcome.FAILED
        time.sleep(4)
        state["url"] = _studio_receipt(caption, since, quote=quote)
        return WriteOutcome.SHIPPED if state["url"] else WriteOutcome.UNCONFIRMED

    def coach_steps():
        # The coach's own button when our words are its words; reworded (SI for AI), the same link with ours.
        same = grok_imagine.words(" ".join(coach_query["text"][0].split())) == grok_imagine.words(caption)
        link = coach_href.strip() if same else "https://x.com/intent/post?" + urllib.parse.urlencode(
            {"text": caption, **({"url": coach_quote} if coach_quote else {})}, quote_via=urllib.parse.quote)
        if not _open_coach(link, coach_href.strip() if same else "", page):
            return WriteOutcome.FAILED
        wanted = [w.casefold() for w in grok_imagine.words(caption + (" " + coach_quote if coach_quote else ""))]
        view = {}
        for _ in range(16):
            time.sleep(1.5)
            view = grok_imagine.composer()
            if (view.get("dialogs") == 1 and view.get("editor") and view.get("post_enabled")
                    and [w.casefold() for w in view.get("words", [])] == wanted and not view.get("replying")
                    and not view.get("video") and not view.get("files")):
                break
        else:
            log.info("[STUDIO] The coach's %s button never showed one composer holding its text (%s); nothing posted.",
                     "Quote" if quote else "Post", {k: view.get(k) for k in ("dialogs", "post_enabled", "replying")})
            return WriteOutcome.FAILED if not view.get("dialogs") else WriteOutcome.REFUSED
        if view.get("account", "").casefold() not in ("", "/" + config.BOT_HANDLE.casefold()):
            log.info("[STUDIO] The composer is signed in to another account; nothing posted.")
            return WriteOutcome.REFUSED
        require_active()  # the last point where a stop still means nothing sent
        since = active_hours.now_local()
        state["sent"] = True
        if not grok_imagine.click_post():
            state["sent"] = False
            return WriteOutcome.FAILED
        time.sleep(4)
        state["url"] = _studio_receipt(caption, since, quote=quote)
        return WriteOutcome.SHIPPED if state["url"] else WriteOutcome.UNCONFIRMED

    def life_steps():
        if not _open_or_abort("https://x.com/compose/post", "STUDIO"):
            return WriteOutcome.FAILED
        time.sleep(4)
        if not grok_imagine.focus_editor() or not _paste_or_abort(caption, "STUDIO"):
            return WriteOutcome.FAILED
        time.sleep(1.5)
        view = grok_imagine.composer()
        require_active()
        if (view.get("words") != grok_imagine.words(caption) or not view.get("post_enabled")
                or view.get("video") or view.get("files")):
            log.info("[STUDIO] Story draft does not hold exactly our text; nothing posted (words=%s).", view.get("words"))
            return WriteOutcome.REFUSED
        since = active_hours.now_local()
        state["sent"] = True
        if not grok_imagine.click_post():
            state["sent"] = False
            return WriteOutcome.FAILED
        time.sleep(4)
        state["url"] = _studio_receipt(caption, since)
        return WriteOutcome.SHIPPED if state["url"] else WriteOutcome.UNCONFIRMED

    def steps():
        try:
            outcome = (imagine_steps() if imagine else life_steps() if kind == "life"
                       else coach_steps() if kind == "coach" else news_steps())
        except (OutsideActiveHours, StateUnreadable):
            raise
        except Exception:
            log.exception("[STUDIO] %s step failed", kind)
            outcome = WriteOutcome.UNCONFIRMED if state["sent"] else WriteOutcome.FAILED
        finally:
            try:
                if not state["sent"]:
                    grok_imagine.discard_composer()
                grok_imagine.close_tab_on("x.com", "twitter.com")
                grok_imagine.close_tab_on("grok.com/imagine")
            except Exception:
                log.exception("[STUDIO] Tab cleanup failed")
        if outcome:
            log.info("[STUDIO] Confirmed %s %s%s", kind, state["url"], f" (Grok: {state['grok']})" if state["grok"] else "")
        elif outcome is WriteOutcome.UNCONFIRMED:
            log.warning("[STUDIO] %s outcome uncertain; claim kept, never resent.", kind)
        return outcome

    def settle_failed():
        if state["ident"] and not state["sent"]:
            creative_store.settle(state["ident"], shipped=False, sent=False)

    try:
        outcome = confirmed_write.run(
            "CREATIVE", WriteOutcome, would=lambda: f"post a {kind} studio post {caption!r}" + (f" quoting {quote}" if quote else ""),
            rows=lambda: [(action_guard.CREATIVE, quote or None)],
            before_lock=(admit, confirmed_write.DRY_RUN_EXIT), under_lock=(admit, claim),
            steps=steps, after_record=lambda: creative_store.settle(state["ident"], shipped=True, url=state["url"], grok=state["grok"]),
            close_tab=False)
    finally:
        settle_failed()
    if outcome:
        content_guard.note_posted(caption)
        _record_posted(caption)
        _register_own_original(state["url"])
    return outcome


def _comment_target(url: str, *, click: bool = False, expected_text: str = "", composing: bool = False,
                    tab: str = "", answered: list | None = None) -> dict:
    """See `_comment_page`. X draws the comment before our post above it: a page read while the
    parent is not drawn yet is read again, up to four times (2026-12-05: every comment on our
    best post of the night was refused 'comment_position' on that first read)."""
    for attempt in range(4):
        page = _comment_page(url, click=click, expected_text=expected_text, composing=composing, tab=tab,
                             answered=answered)
        if not page.get("parent_not_drawn"):
            return page
        time.sleep(3)
    log.info("[THANKS] Our post never appeared above the comment: %s", url)
    return {}


def _comment_page(url: str, *, click: bool = False, expected_text: str = "", composing: bool = False,
                  tab: str = "", answered: list | None = None) -> dict:
    """Prove that `url` is a first-level comment directly under a post of ours that
    starts its thread, not yet answered, and optionally click its Reply button.

    Returns the comment and parent text, `{"already_replied": True}` when one
    of our Replies is already visible below it, or {} on anything else."""
    from ..core import account
    sid, expected = x_urls.status_id(url), x_urls.author(url)
    self_handles = account.own_handles()
    if not sid or not expected or expected in self_handles:
        return {}
    js = r"""(() => {
      const id = __TARGET__, author = __AUTHOR__, click = __CLICK__, self = __SELF__;
      const expectedText = __EXPECTED_TEXT__, composing = __COMPOSING__;
      const refused = why => JSON.stringify({refused: why});
      const articles = [...document.querySelectorAll('article')].filter(a => !a.closest('[role="dialog"]'));
      const own = (article, selector) => [...article.querySelectorAll(selector)]
        .filter(el => el.closest('article') === article
          && !el.closest('[data-testid="quoteTweet"], div[role="link"]'));
      const status = link => link?.pathname.match(/^\/([A-Za-z0-9_]{1,15})\/status\/(\d+)(?:\/history)?\/?$/);
      const permalink = article => own(article, 'a[href]').find(l => status(l) && l.querySelector('time'));
      const who = article => (status(permalink(article))?.[1] || '').toLowerCase();
      const body = article => own(article, '[data-testid="tweetText"]')[0]?.innerText || '';
      const page = location.pathname.match(/^\/([A-Za-z0-9_]{1,15})\/status\/(\d+)\/?$/);
      const composeRoute = composing && /^\/compose\/(?:post|tweet)\/?$/.test(location.pathname);
      if (!composeRoute && (!page || page[2] !== id || page[1].toLowerCase() !== author)) return refused('route');
      // 2026-12-16, from 12:00: X's Reply button opens /compose/post as a page of its own, no longer a dialog
      // over the thread, so the comment's place under our post cannot be read here: it was, by the read that
      // clicked Reply in this same write. The page must hold one reply box and one copy of this author's comment.
      if (composeRoute && !document.querySelectorAll('[role="dialog"]').length) {
        const vis = e => !!e && e.getClientRects().length > 0;
        const main = document.querySelectorAll('main[role="main"]')[0] || document;
        const editors = [...main.querySelectorAll('[data-testid="tweetTextarea_0"]')].filter(vis);
        if (editors.length !== 1) return refused('composer_editors:' + editors.length);
        const copies = [...main.querySelectorAll('article')].filter(vis);
        if (copies.length !== 1) return refused('page_copies:' + copies.length);
        const authors = own(copies[0], 'a[href]').filter(l => !l.closest('[data-testid="tweetText"]'))
          .map(l => l.pathname.match(/^\/([A-Za-z0-9_]{1,15})\/?$/)?.[1].toLowerCase()).filter(Boolean);
        if (!authors.includes(author)) return refused('copy_author');
        return JSON.stringify({page_composer: true, url: location.origin + '/' + author + '/status/' + id});
      }
      const matches = articles.filter(a => status(permalink(a))?.[2] === id);
      const index = articles.indexOf(matches[0]);
      // 2026-12-16, 18:19: a comment directly under our post was refused 'comment_position': the hidden reader had
      // our post on the page and not yet the comment. A comment not drawn yet is read again, like its parent.
      if (!matches.length) return refused('parent_not_drawn');
      if (matches.length !== 1 || index < 1) return refused(index === 0 ? 'parent_not_drawn' : 'comment_position');
      const article = articles[index], parent = articles[index - 1];
      if (who(article) !== author || self.includes(author)) return refused('comment_author');
      if (!self.includes(who(parent))) return refused('parent_not_ours');
      // Operator, 2026-11-25: "never respond to a response to our response ... reply to replies
      // only if the reply is the first reply to the thread". The comment must be the second
      // post on its page, directly under a post of ours that starts the thread: nothing under
      // one of our Replies in someone else's thread, nothing deeper in our own.
      if (index !== 1) return refused('not_first_level');
      if (/Replying to|En réponse à/i.test(parent.innerText) || body(parent).trim().startsWith('@'))
        return refused('parent_is_a_reply');
      if (articles.slice(index + 1).some(a => self.includes(who(a))))
        return JSON.stringify({already_replied: true});
      const text = body(article);
      if (expectedText !== null && text.trim() !== expectedText.trim()) return refused('comment_text');
      const buttons = own(article, '[data-testid="reply"]');
      if (buttons.length !== 1) return refused('reply_button:' + buttons.length);
      if (composing) {
        const editors = [...document.querySelectorAll('[role="dialog"] [data-testid="tweetTextarea_0"]')];
        if (editors.length !== 1) return refused('composer_editors:' + editors.length);
        const dialog = editors[0].closest('[role="dialog"]');
        const copies = [...dialog.querySelectorAll('article')].filter(a => a.closest('[role="dialog"]') === dialog);
        if (copies.length !== 1) return refused('dialog_copies:' + copies.length);
        const authors = own(copies[0], 'a[href]').filter(l => !l.closest('[data-testid="tweetText"]'))
          .map(l => l.pathname.match(/^\/([A-Za-z0-9_]{1,15})\/?$/)?.[1].toLowerCase()).filter(Boolean);
        if (!authors.includes(author)) return refused('copy_author');
      }
      if (click) buttons[0].click();
      return JSON.stringify({url: permalink(article).href, text, parent_text: body(parent),
                             parent_url: permalink(parent).href, clicked: click});
    })()""".replace("__TARGET__", json.dumps(sid)).replace("__AUTHOR__", json.dumps(expected))
    js = js.replace("__CLICK__", json.dumps(click)).replace("__SELF__", json.dumps(sorted(self_handles)))
    js = js.replace("__EXPECTED_TEXT__", json.dumps(expected_text if click or composing else None))
    js = js.replace("__COMPOSING__", json.dumps(composing))
    try:
        raw = safari.run_js_in_tab(js, tab, 10) if tab else safari._run_js(js, 10, log_prefix="[THANKS]")
        page = json.loads(raw or "null")
    except (TypeError, ValueError):
        return {}
    if not isinstance(page, dict):
        return {}
    if answered is not None and page.get("refused") not in ("parent_not_drawn", "route"):
        answered.append(True)   # the page itself gave its verdict
    if page.get("refused") == "parent_not_drawn":
        return {"parent_not_drawn": True}
    if page.get("refused"):
        log.info("[THANKS] Comment page refused (%s)%s: %s", page["refused"], " while composing" if composing else "", url)
        # Operator, 2026-12-04: a reply to one of our own Replies, or a deeper turn under our post,
        # is never answered; the thank-you job hearts it instead. Both refusals come after the
        # check that the post right above it is ours.
        if not click and not composing and page["refused"] in ("not_first_level", "parent_is_a_reply"):
            return {"follow_up": True}
        return {}
    if page.get("already_replied") is True:
        return {"already_replied": True}
    if page.get("page_composer"):
        if composing and _recent(_comment_clicks, sid) is not None:
            return page
        log.info("[THANKS] X's reply page is open, but this comment was not verified at the click; draft left unsent: %s", url)
        return {}
    if (x_urls.status_id(page.get("url", "")) != sid or x_urls.author(page.get("url", "")) != expected
            or x_urls.author(page.get("parent_url", "")) not in self_handles or page.get("clicked") is not click):
        return {}
    if click:
        _remember(_comment_clicks, sid, time.monotonic())
    return page


_HEART = r"""(() => {
  const id = __TARGET__, author = __AUTHOR__, self = __SELF__, click = __CLICK__;
  const articles = [...document.querySelectorAll('article')].filter(a => !a.closest('[role="dialog"]'));
  const own = (article, selector) => [...article.querySelectorAll(selector)]
    .filter(el => el.closest('article') === article && !el.closest('[data-testid="quoteTweet"], div[role="link"]'));
  const status = link => link?.pathname.match(/^\/([A-Za-z0-9_]{1,15})\/status\/(\d+)(?:\/history)?\/?$/);
  const permalink = article => own(article, 'a[href]').find(l => status(l) && l.querySelector('time'));
  const who = article => (status(permalink(article))?.[1] || '').toLowerCase();
  const matches = articles.filter(a => status(permalink(a))?.[2] === id);
  const index = articles.indexOf(matches[0]);
  if (matches.length !== 1 || index < 1) return 'position';
  const article = articles[index];
  if (who(article) !== author || self.includes(author)) return 'author';
  if (!self.includes(who(articles[index - 1]))) return 'parent_not_ours';
  if (own(article, '[data-testid="unlike"]').length) return 'already_liked';
  const likes = own(article, '[data-testid="like"]');
  if (likes.length !== 1) return 'button';
  if (click) likes[0].click();
  return click ? 'clicked' : 'ready';
})()"""


def _heart_script(target: str, *, click: bool) -> str:
    from ..core import account
    js = _HEART.replace("__TARGET__", json.dumps(x_urls.status_id(target))).replace("__AUTHOR__", json.dumps(x_urls.author(target)))
    return js.replace("__SELF__", json.dumps(sorted(account.own_handles()))).replace("__CLICK__", json.dumps(click))


def heart_follow_up(url: str) -> LikeOutcome:
    """Like a reply whose direct parent is one of our posts; it is never answered.

    Operator, 2026-12-04: "reply to my followers responses but only 1 time per thread ... we post
    something they reply on it we reply on their reply then if they reply we just heart it", and
    "never reply more than 1 time on a reply thread". The page proves the post right above this
    reply is ours before the click; LIKED needs the page to show it liked."""
    from ..core import account
    from ..guards import action_guard, active_hours, reply_admission, review_store
    target = x_urls.canonical_status_url(url)
    author = x_urls.author(target)

    def admit():
        if not target or not author or author in account.own_handles():
            return LikeOutcome.FAILED
        if reply_admission.is_blocked_account(author) or review_store.opted_out(author):
            return LikeOutcome.BLOCKED
        if _already_liked(target):
            return LikeOutcome.ALREADY_LIKED
        if not settings.get("THANKS_HEART_FOLLOW_UPS") or not active_hours.may_reply():
            return LikeOutcome.REFUSED
        return None

    def steps():
        if not safari.open_url(target):
            return LikeOutcome.FAILED
        time.sleep(5)
        state = safari._run_js(_heart_script(target, click=False), 10, log_prefix="[HEART]")
        if state == "already_liked":
            _mark_liked(target)
            return LikeOutcome.ALREADY_LIKED
        if state != "ready":
            log.info("[HEART] Not a reply to one of ours (%s); nothing clicked: %s", state or "unreadable", target)
            return LikeOutcome.REFUSED
        if safari._run_js(_heart_script(target, click=True), 10, log_prefix="[HEART]") != "clicked":
            return LikeOutcome.FAILED
        time.sleep(1.2)
        if safari._run_js(_heart_script(target, click=False), 10, log_prefix="[HEART]") != "already_liked":
            log.info("[HEART] Clicked like on %s but the page does not show it liked.", target)
            return LikeOutcome.UNCONFIRMED
        _mark_liked(target)
        log.info("[HEART] Liked the follow-up %s", target)
        return LikeOutcome.LIKED

    return confirmed_write.run(
        "HEART", LikeOutcome, would=lambda: f"heart the follow-up {target}",
        rows=lambda: [(action_guard.LIKE, target)],
        before_lock=(admit, confirmed_write.DRY_RUN_EXIT), under_lock=(admit,), steps=steps)


def read_comment(url: str) -> dict:
    """Open a comment's page and return it with our post above it; {} when it is not one.

    2026-12-09: in a hidden tab first (the reader, `safari.background_tab`): from 21:25 to 21:55 the comment pass took
    16 to 18 of X's 100 app loads every ten minutes, most of them comments that turned out not to sit under our post.
    A page the hidden tab read gives the verdict; only a page it could not read goes to the front tab."""
    from ..core import config as core_config
    if core_config.dry_run():
        return {}
    if settings.get("X_BACKGROUND_READS"):
        answered = []
        with safari.background_tab(url) as opened:
            if opened:
                time.sleep(2)
                page = _comment_target(url, tab=url, answered=answered)
                if page or answered:
                    return page
    with safari._safari_lock:
        try:
            if not safari.open_url(url):
                return {}
            time.sleep(6)
            return _comment_target(url)
        finally:
            safari.close_front_tab()


# The coach's Like link (x.com/intent/like?tweet_id=ID) shows the post under a "Like / Cancel" sheet (read live in a
# hidden tab, 2026-12-08, 22:40: confirmationSheetConfirm "Like", confirmationSheetCancel); the post's own article
# shows `unlike` once liked. Nothing is clicked before that post is on the page.
_COACH_LIKE = r"""(() => { const sid = %s, click = %s;
  const vis = e => !!e && e.getClientRects().length > 0;
  const art = [...document.querySelectorAll('article')].find(a => a.querySelector('a[href*="/status/' + sid + '"] time'));
  if (!art) return 'loading';
  if (art.querySelector('[data-testid="unlike"]')) return 'liked';
  const confirm = [...document.querySelectorAll('[data-testid="confirmationSheetConfirm"]')].filter(vis);
  if (confirm.length !== 1) return 'no_sheet';
  if ((confirm[0].innerText || '').trim().toLowerCase() !== 'like') return 'other_sheet';
  if (!click) return 'ready';
  confirm[0].click(); return 'clicked'; })()"""


def coach_link(href: str, kind: str, status_url: str) -> str:
    """The coach's own Like or Reply link for exactly this status (x.com, the intent path, this status ID); "" else."""
    sid = x_urls.status_id(x_urls.canonical_status_url(status_url or "") or "")
    parsed = urllib.parse.urlsplit((href or "").strip())
    query = urllib.parse.parse_qs(parsed.query)
    if not sid or parsed.scheme != "https" or parsed.hostname not in ("x.com", "twitter.com"):
        return ""
    if kind == "like" and parsed.path == "/intent/like" and (query.get("tweet_id") or [""])[0] == sid:
        return href.strip().replace("https://twitter.com/", "https://x.com/", 1)
    if kind == "reply" and parsed.path == "/intent/post" and (query.get("in_reply_to") or [""])[0] == sid:
        return href.strip().replace("https://twitter.com/", "https://x.com/", 1)
    if kind == "repost" and parsed.path == "/intent/retweet" and (query.get("tweet_id") or [""])[0] == sid:
        return href.strip().replace("https://twitter.com/", "https://x.com/", 1)
    return ""


# The same comment is listed report after report: the newest report's button is pressed, the last one on the page
# (2026-12-09, 10:54: the first one, in an older report, scrolled the page up and the newest reports left it).
_CLICK_COACH = r"""(() => {
  const want = HREF;
  const all = [...document.querySelectorAll('a[href]')].filter(e => e.getAttribute('href') === want);
  const a = all[all.length - 1];
  if (!a) return 'none';
  a.scrollIntoView({block: 'center'});
  a.click();
  return 'clicked';
})()"""


def _button_name(href: str) -> str:
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(href).query)
    if "/intent/like" in href:
        return "Like"
    if "/intent/retweet" in href:
        return "Repost"
    if query.get("in_reply_to"):
        return "Reply"
    return "Quote" if query.get("url") else "Post"


def _open_coach(link: str, button: str, page: str) -> bool:
    """X's page for the coach's action, opened by pressing the coach's own button on its grok.com page (the Operator,
    2026-12-09: "do not do it yourself just click on like click on reply etc", "those are buttons on the page bro").
    Read live: a click opens X's page in a new tab, made the current one. A button the page does not show (its link
    rewritten for our wording, or the page moved on): the same link is opened instead."""
    if page and button:
        from . import page_loads
        if not page_loads.take(button, "coach button"):      # the button opens X's page in a new tab: an app load
            return False
        before = safari._run_js("location.href", 5, log_prefix="[COACH]") or ""
        if safari.run_js_in_coach_page(_CLICK_COACH.replace("HREF", json.dumps(button)), page, 15) == "clicked":
            deadline = time.monotonic() + 12
            while time.monotonic() < deadline:
                time.sleep(1)
                now = safari._run_js("location.href", 5, log_prefix="[COACH]") or ""
                if now != before and now.startswith("https://x.com/"):
                    log.info("[COACH] Pressed the coach's %s button: %s", _button_name(button), now[:120])
                    return True
            log.info("[COACH] The coach's button opened no X page in 12 s: %s", button[:120])
            return False
        log.info("[COACH] The coach page shows no such button; its link is opened instead: %s", button[:120])
    return _open_or_abort(link, "COACH")


def coach_like(status_url: str, like_href: str, *, page: str = "") -> LikeOutcome:
    """Like a post or a comment through the coach's own Like link.

    The Operator, 2026-12-08: "all you have to do is to click on like and erply with coach", "its not the same i
    want to use the coach links". The link opens X's like sheet over the post; the bot presses its Like button,
    and LIKED needs the post itself to show the like. Blocked accounts, opt-outs and the like ceilings still apply."""
    from ..core import account, courtesy
    from ..guards import action_guard, active_hours, reply_admission, review_store
    target = x_urls.canonical_status_url(status_url or "")
    sid, author = x_urls.status_id(target or ""), x_urls.author(target or "")
    link = coach_link(like_href, "like", target or "")

    def admit():
        if not target or not link or not author or author in account.own_handles():
            return LikeOutcome.FAILED
        if reply_admission.is_blocked_account(author) or review_store.opted_out(author):
            return LikeOutcome.BLOCKED
        if _already_liked(target):
            return LikeOutcome.ALREADY_LIKED
        if not active_hours.may_reply():
            return LikeOutcome.REFUSED
        ok, why = action_guard.can_post(action_guard.LIKE, target=target)
        if not ok:
            log.info("[COACH] Like refused (%s): %s", why, target)
            return LikeOutcome.REFUSED
        return None

    def read(click=False):
        return safari._run_js(_COACH_LIKE % (json.dumps(sid), "true" if click else "false"), 10, log_prefix="[COACH]")

    def steps():
        if not _open_coach(link, (like_href or "").strip(), page):
            return LikeOutcome.FAILED
        state = ""
        # 2026-12-08, 23:19: for a minute X drew the like page after the 15 s this waited; four likes failed.
        for _ in range(16):
            time.sleep(1.5)
            state = read()
            if state in ("liked", "ready", "other_sheet"):
                break
        if state == "liked":
            _mark_liked(target)
            return LikeOutcome.ALREADY_LIKED
        if state != "ready":
            log.info("[COACH] The coach's Like link showed no Like button for the post (%s): %s", state or "unreadable", target)
            return LikeOutcome.FAILED
        if read(click=True) != "clicked":
            return LikeOutcome.FAILED
        for _ in range(5):
            time.sleep(1.2)
            if read() == "liked":
                _mark_liked(target)
                log.info("[COACH] Liked through the coach's link: %s", target)
                return LikeOutcome.LIKED
        log.info("[COACH] Pressed Like on the coach's link but the post does not show it liked: %s", target)
        return LikeOutcome.UNCONFIRMED

    # 2026-12-08, 22:50: the restricted-Replies gate of confirmed_write.run reads this allowance before any guard:
    # granted inside a guard, every coach Like was refused "this X action is disabled". It covers this one status.
    if target and link:
        courtesy.allow(target, ("like",))
    return confirmed_write.run(
        "LIKE", LikeOutcome, would=lambda: f"like {target} through the coach's link",
        rows=lambda: [(action_guard.LIKE, target)],
        before_lock=(admit, confirmed_write.DRY_RUN_EXIT), under_lock=(admit,), steps=steps)


# Read live, 2026-12-09: X's repost link shows the post under a "Welcome! Now you can repost that." sheet whose
# confirmationSheetConfirm says "Repost"; a reposted post shows "unretweet".
_COACH_REPOST = r"""(() => { const sid = %s, click = %s;
  const vis = e => !!e && e.getClientRects().length > 0;
  const art = [...document.querySelectorAll('article')].find(a => a.querySelector('a[href*="/status/' + sid + '"] time'));
  if (!art) return 'loading';
  if (art.querySelector('[data-testid="unretweet"]')) return 'reposted';
  const confirm = [...document.querySelectorAll('[data-testid="confirmationSheetConfirm"]')].filter(vis);
  if (confirm.length !== 1) return 'no_sheet';
  if ((confirm[0].innerText || '').trim().toLowerCase() !== 'repost') return 'other_sheet';
  if (!click) return 'ready';
  confirm[0].click(); return 'clicked'; })()"""
_POST_TEXT = r"""(() => { const sid = %s;
  const art = [...document.querySelectorAll('article')].find(a => a.querySelector('a[href*="/status/' + sid + '"] time'));
  return art ? ((art.querySelector('[data-testid="tweetText"]') || {}).innerText || '') : ''; })()"""


def coach_repost(status_url: str, repost_href: str, *, page: str = "") -> WriteOutcome:
    """Repost a post through the coach's own Repost button (the Operator, 2026-12-09: "follow everything the coach
    says we should do"; its reports list REPOST actions). X's repost sheet is confirmed and SHIPPED needs the post to
    show it reposted; a post already reposted is never pressed (a second press would undo it). Blocked accounts,
    opt-outs and the studio's excluded topics still refuse it."""
    from ..core import account, courtesy
    from ..creative import config as creative_config
    from ..guards import action_guard, active_hours, reply_admission, review_store
    target = x_urls.canonical_status_url(status_url or "")
    sid, author = x_urls.status_id(target or ""), x_urls.author(target or "")
    link = coach_link(repost_href, "repost", target or "")

    def admit():
        if not target or not link or not author or author in account.own_handles():
            return WriteOutcome.FAILED
        if reply_admission.is_blocked_account(author) or review_store.opted_out(author) or not active_hours.may_reply():
            return WriteOutcome.REFUSED
        ok, why = action_guard.can_post(action_guard.WATCH_REPOST, target=target)
        if not ok:
            log.info("[COACH] Repost refused (%s): %s", why, target)
            return WriteOutcome.REFUSED
        return None

    def read(click=False):
        return safari._run_js(_COACH_REPOST % (json.dumps(sid), "true" if click else "false"), 10, log_prefix="[COACH]")

    def steps():
        if not _open_coach(link, (repost_href or "").strip(), page):
            return WriteOutcome.FAILED
        state = ""
        for _ in range(16):
            time.sleep(1.5)
            state = read()
            if state in ("reposted", "ready", "other_sheet"):
                break
        if state == "reposted":
            log.info("[COACH] Already reposted: %s", target)
            return WriteOutcome.REFUSED
        if state != "ready":
            log.info("[COACH] The coach's Repost link showed no Repost button (%s): %s", state or "unreadable", target)
            return WriteOutcome.FAILED
        text = safari._run_js(_POST_TEXT % json.dumps(sid), 10, log_prefix="[COACH]") or ""
        try:
            excluded = creative_config.load().excluded.search(text)
        except Exception:
            excluded = None
        if excluded:
            log.info("[COACH] Not reposted (excluded word %r): %s", excluded.group(0), target)
            return WriteOutcome.REFUSED
        if read(click=True) != "clicked":
            return WriteOutcome.FAILED
        for _ in range(5):
            time.sleep(1.2)
            if read() == "reposted":
                log.info("[COACH] Reposted through the coach's link: %s", target)
                return WriteOutcome.SHIPPED
        log.info("[COACH] Pressed Repost on the coach's link but the post does not show it reposted: %s", target)
        return WriteOutcome.UNCONFIRMED

    if target and link:
        courtesy.allow(target, ("like", "repost"))
    return confirmed_write.run(
        "REPOST", WriteOutcome, would=lambda: f"repost {target} through the coach's link",
        rows=lambda: [(action_guard.WATCH_REPOST, target)],
        before_lock=(admit, confirmed_write.DRY_RUN_EXIT), under_lock=(admit,), steps=steps)


@reply_activity()
def coach_comment_refusal(status_url: str) -> str:
    """Why a comment the coach lists is liked only, "" when it is answered (2026-12-10, Benoit: "dont reply on thread
    where people reply to your reply and we go to infinite loop"): it is answered only when its page shows it directly
    under a post of ours that starts the thread (`read_comment`); a reply to one of our Replies, a deeper turn, a
    comment already answered, a page that cannot be read or a comment of emoji alone is liked only (the comment pass
    answers that one with emoji, 2026-12-13: the coach's line has words). The coach job asks before it takes a Reply slot (2026-12-12, 19:19-19:25:
    three comments each waited 51 to 80 s for the Reply spacing, then were liked only, the slot sent nothing)."""
    from ..guards import content_guard
    target = x_urls.canonical_status_url(status_url or "")
    found = read_comment(target) if target else {}
    if found.get("url") and found.get("parent_url") and not content_guard.wordless(found.get("text", "x")):
        return ""
    why = ("a comment of emoji alone, answered with emoji by the comment pass" if found.get("url") and found.get("parent_url")
           else "a reply to one of our Replies or a deeper turn" if found.get("follow_up")
           else "already answered" if found.get("already_replied")
           else "not shown directly under one of our posts")
    log.info("[COACH] Comment not answered (%s); liked only: %s", why, target)
    return why


def coach_reply(status_url: str, reply_href: str, *, comment: bool, recent: tuple = (), page: str = "",
                checked: bool = False) -> WriteOutcome:
    """Answer a post or a comment through the coach's own Reply link.

    The Operator, 2026-12-08: "you click on reply it will reply the person you will just have to click submit", "i
    want to use the coach links". The link opens X's reply box already holding the coach's line under that post
    (read live, 22:40: "Replying to @SuddenlyJon", the line in the editor, tweetButton "Reply"). The line passes the
    Reply admission first (`judge_thanks(coach=True)` for a comment on our posts, `judge_reply` for a post); when
    the Account's wording changes it (SI for AI), the same link is opened with the admitted line. The reply box must
    answer this post's author and hold exactly that line; SHIPPED only with our own-status receipt; the Replied store
    claims the post for ever."""
    from ..guards import action_guard, active_hours, replied_store, reply_admission, reply_budget
    from . import grok_imagine
    target = x_urls.canonical_status_url(status_url or "")
    sid, author = x_urls.status_id(target or ""), x_urls.author(target or "")
    link = coach_link(reply_href, "reply", target or "")
    line = " ".join((urllib.parse.parse_qs(urllib.parse.urlsplit(link).query).get("text") or [""])[0].split())
    admitted = {"text": "", "author": author, "link": link}
    submitted_at = None

    def admit():
        if not target or not link or not line or not active_hours.may_reply():
            return WriteOutcome.REFUSED
        return None

    def first_level():
        """A comment the coach lists is answered only when `coach_comment_refusal` finds nothing against it (the like
        came first); `checked`, the caller asked already, just before."""
        if not comment or checked:
            return None
        return WriteOutcome.REFUSED if coach_comment_refusal(target) else None

    def judge():
        verdict = (reply_admission.judge_thanks(target, line, recent, coach=True) if comment
                   else reply_admission.judge_reply(target, line, coach=True))
        if not verdict:
            log.info("[COACH] Reply not admitted (%s: %s): %s %r", verdict.refusal.value, verdict.reason, target, line[:80])
            return WriteOutcome.REFUSED
        admitted["text"] = verdict.text or line
        admitted["author"] = verdict.author or author
        if " ".join(admitted["text"].split()) != line:
            admitted["link"] = "https://x.com/intent/post?" + urllib.parse.urlencode(
                {"text": admitted["text"], "in_reply_to": sid})
        return None

    def claim():
        if not replied_store.claim(target):
            return WriteOutcome.REFUSED
        return None

    def steps():
        nonlocal submitted_at
        sent = False
        try:
            button = (reply_href or "").strip() if admitted["link"] == link else ""   # reworded: its own link
            if not _activate_or_abort(target) or not _open_coach(admitted["link"], button, page):
                return WriteOutcome.FAILED
            wanted = grok_imagine.words(admitted["text"])
            view = {}
            for _ in range(16):
                time.sleep(1.5)
                view = grok_imagine.composer()
                if (view.get("dialogs") == 1 and view.get("editor") and view.get("post_enabled")
                        and view.get("words") == wanted and author.casefold() in view.get("replying", [])):
                    break
            else:
                log.info("[COACH] The coach's Reply link never showed one reply box to @%s holding the line (%s): %s",
                         author, {k: view.get(k) for k in ("dialogs", "replying", "post_enabled")}, target)
                # 2026-12-08, 23:33: a page X never drew is tried again (FAILED); a box to someone else is REFUSED.
                return WriteOutcome.FAILED if not view.get("dialogs") else WriteOutcome.REFUSED
            if view.get("account", "").casefold() not in ("", "/" + config.BOT_HANDLE.casefold()):
                log.info("[COACH] The reply box is signed in to another account; nothing sent: %s", target)
                return WriteOutcome.REFUSED
            if not grok_imagine.focus_editor():
                return WriteOutcome.REFUSED
            require_active()  # last point where a stop still means nothing sent
            if why := reply_budget.begin(target, admitted["text"], thanks=comment, coach=True):
                log.info("[COACH] Submission refused: %s", why)
                return WriteOutcome.REFUSED
            sent = True
            submitted_at = active_hours.now_local()
            if not _submit_or_abort("COACH", target=target):
                return WriteOutcome.UNCONFIRMED
            time.sleep(2)
            from . import reply_metrics
            for attempt in range(3):
                try:
                    receipt = reply_metrics.capture(admitted["text"], since=submitted_at, parent=target)
                except Exception:
                    log.exception("[COACH] Could not read the submitted Reply receipt")
                    return WriteOutcome.UNCONFIRMED
                if receipt:
                    log.info("[COACH] Replied through the coach's link: %s -> %s", target, receipt)
                    return WriteOutcome.SHIPPED
                if attempt < 2:
                    time.sleep(2)
            log.warning("[COACH] Submission outcome uncertain: no own-status receipt for %s; no automatic resend.", target)
            return WriteOutcome.UNCONFIRMED
        finally:
            if not sent:
                replied_store.release(target)

    def after_record():
        try:
            reply_budget.confirmed(target)
        except Exception:
            log.exception("[COACH] Receipt saved; submission remains conservatively pending")

    return confirmed_write.run(
        "REPLY", WriteOutcome, would=lambda: f"answer {target} through the coach's link: {admitted['text'] or line!r}",
        rows=lambda: [(action_guard.REPLY, target)] + ([(action_guard.DEBATE_TURN, admitted["author"])] if comment else []),
        # The Operator, 2026-11-29: "dont reply to posts already replied or if i replied manually with my phone". A
        # hidden read of the post before each coach Reply cost one of X's 100 app loads a quarter of an hour for every
        # Reply (about 360 on 2026-12-09) and caught four; Replies sent from the phone are read on our Replies tab every
        # ten minutes (`manual_replies`) into the Replied store, which `judge` refuses.
        before_lock=(admit, first_level), under_lock=(judge, confirmed_write.DRY_RUN_EXIT, claim),
        steps=steps, after_record=after_record)


@reply_activity()
def thank_commenter(comment_url: str, reply_text: str, *, expected_text: str, recent: tuple = (),
                    coach: bool = False) -> WriteOutcome:
    """One short Reply under a comment on one of our posts (Operator, 2026-11-25).

    `coach`: the line is the Operator's coach's ready Reply (2026-12-08), held to the ordinary Reply length.
    `reply_admission.judge_thanks` owns the rules; the Replied store claims the
    comment for ever, the ledger gets a Reply row and a Debate turn for the
    commenter. SHIPPED only with an exact own-status receipt."""
    from ..guards import action_guard, active_hours, replied_store, content_guard, reply_admission, reply_budget
    admitted_text = author = ""
    submitted_at = None
    liked_here = False

    def admit():
        if not active_hours.may_reply():
            return WriteOutcome.REFUSED
        return None

    def judge():
        nonlocal admitted_text, author
        verdict = reply_admission.judge_thanks(comment_url, reply_text, recent, coach=coach,
                                               emoji=content_guard.wordless(expected_text))
        if not verdict:
            log.info("[THANKS] not admitted (%s: %s): %s %r", verdict.refusal.value, verdict.reason,
                     comment_url, (reply_text or "")[:80])
            return WriteOutcome.REFUSED
        admitted_text, author = verdict.text, verdict.author
        return None

    def claim():
        if not replied_store.claim(comment_url):
            return WriteOutcome.REFUSED
        return None

    def steps():
        nonlocal submitted_at
        sent = answered_before = False
        try:
            if not _activate_or_abort(comment_url) or not _open_or_abort(comment_url, "THANKS"):
                return WriteOutcome.FAILED
            time.sleep(6)
            if not _activate_or_abort(comment_url):
                return WriteOutcome.FAILED
            # The Operator, 2026-12-06: "when you reply to someone replying to us on Twitter, like their responses
            # first before replying"; 2026-12-07: "you forget to like replies before replying ... Always like first".
            if not _like_comment_first(comment_url):
                return WriteOutcome.REFUSED
            page = _comment_target(comment_url, click=True, expected_text=expected_text)
            if page.get("already_replied"):
                answered_before = True
                return WriteOutcome.REFUSED
            if not page:
                return WriteOutcome.REFUSED
            time.sleep(3)
            if not _paste_or_abort(admitted_text, "THANKS"):
                return WriteOutcome.FAILED
            time.sleep(2)
            require_active()  # last point where a stop still means nothing sent
            if not _comment_target(comment_url, expected_text=expected_text, composing=True).get("url"):
                log.info("[THANKS] Comment or composer changed; leaving the draft unsent: %s", comment_url)
                return WriteOutcome.REFUSED
            if why := reply_budget.begin(comment_url, admitted_text, thanks=True):
                log.info("[THANKS] Submission refused: %s", why)
                return WriteOutcome.REFUSED
            sent = True
            submitted_at = active_hours.now_local()
            if not _submit_or_abort("THANKS", target=comment_url):
                return WriteOutcome.UNCONFIRMED
            time.sleep(2)
            from . import reply_metrics
            for attempt in range(3):
                try:
                    receipt = reply_metrics.capture(admitted_text, since=submitted_at, parent=comment_url)
                except Exception:
                    log.exception("[THANKS] Could not read the submitted Reply receipt")
                    return WriteOutcome.UNCONFIRMED
                if receipt:
                    log.info("[THANKS] Confirmed %s", receipt)
                    return WriteOutcome.SHIPPED
                if attempt < 2:
                    time.sleep(2)
            log.warning("[THANKS] Submission outcome uncertain: no own-status receipt for %s; no automatic resend.", comment_url)
            return WriteOutcome.UNCONFIRMED
        finally:
            if not sent and not answered_before:
                replied_store.release(comment_url)

    def after_record():
        try:
            reply_budget.confirmed(comment_url)
        except Exception:
            log.exception("[THANKS] Receipt saved; submission remains conservatively pending")

    def _like_comment_first(url: str) -> bool:
        """The comment's own like, confirmed on its page, before the answer; an existing like needs no click."""
        nonlocal liked_here
        state = safari._run_js(_heart_script(url, click=False), 10, log_prefix="[THANKS]")
        if state == "ready":
            if safari._run_js(_heart_script(url, click=True), 10, log_prefix="[THANKS]") == "clicked":
                time.sleep(1.2)
                state = safari._run_js(_heart_script(url, click=False), 10, log_prefix="[THANKS]")
                liked_here = state == "already_liked"
        if state != "already_liked":
            log.info("[THANKS] Comment like not confirmed (%s); leaving the answer unsent: %s", state or "unreadable", url)
            return False
        _mark_liked(url)
        return True

    return confirmed_write.run(
        "REPLY", WriteOutcome, would=lambda: f"thank the commenter at {comment_url}: {admitted_text!r}",
        rows=lambda: [(action_guard.REPLY, comment_url), (action_guard.DEBATE_TURN, author)]
        + ([(action_guard.LIKE, comment_url)] if liked_here else []),
        before_lock=(admit,), under_lock=(judge, confirmed_write.DRY_RUN_EXIT, claim),
        steps=steps, after_record=after_record)


class FollowOutcome(Enum):
    """What `follow_account` did. Truthy only for FOLLOWED, so a caller that
    tests the result counts only the follows that shipped. The refusals
    name their cause (CONTEXT.md: Follow refusal): TOO_SOON and CAP_REACHED
    concern the follow budget and leave the handle for a later cycle,
    BLOCKED, QUALITY_REJECTED and REFUSED are about the handle. An unreadable
    whitelist is no outcome: `follow_account` raises StateUnreadable before
    the profile opens, dry run included, and the job stops. ALREADY_FOLLOWED:
    the profile showed it followed, and it joined the followed accounts.
    DRY_RUN: a dry-run ledger row, nothing clicked."""
    FOLLOWED = "followed"
    ALREADY_FOLLOWED = "already_followed"
    BLOCKED = "blocked"
    TOO_SOON = "too_soon"
    CAP_REACHED = "cap_reached"
    QUALITY_REJECTED = "quality_rejected"
    REFUSED = "refused"
    FAILED = "failed"
    DRY_RUN = "dry_run"

    def __bool__(self):
        return self is FollowOutcome.FOLLOWED

    @property
    def is_budget_refusal(self) -> bool:
        """A refusal on the account's follow budget, not on the handle: the
        cycle ends and the handle stays for a later one."""
        return self in (FollowOutcome.TOO_SOON, FollowOutcome.CAP_REACHED)


_REFUSED = {follow_policy.Refusal.BLOCKED_ACCOUNT: FollowOutcome.BLOCKED,
            follow_policy.Refusal.TOO_SOON: FollowOutcome.TOO_SOON,
            follow_policy.Refusal.CAP_REACHED: FollowOutcome.CAP_REACHED,
            follow_policy.Refusal.QUALITY_REJECTED: FollowOutcome.QUALITY_REJECTED,
            follow_policy.Refusal.POLICY: FollowOutcome.REFUSED}


def follow_account(username: str) -> FollowOutcome:
    """Visit a user's profile and click the Follow button.

    The follow policy establishes the handle's relation with the account
    itself (follow_policy.relation): a caller declares none, and a
    Blocked account or a Stranger is refused before the profile opens,
    whoever asks.

    Returns FOLLOWED only when the JS click actually fired (best-effort
    signal); the ledger row, the following count and the followed accounts
    are then updated here. ALREADY_FOLLOWED adds the handle to the followed
    accounts and writes no ledger row. A refusal names its cause, FAILED
    means the profile did not open or no Follow button was clicked, DRY_RUN
    that nothing was opened.
    Raises StateUnreadable, with nothing opened or recorded, while
    the whitelist or the action ledger cannot be read before the profile
    opens.

    ⛔ Callers never add a handle to the followed accounts themselves: this
    function does, for a follow that shipped or was found done.
    """
    from ..guards import action_guard
    from ..core import config as _cfg

    username = (username or "").strip().lstrip("@")

    def refused(verdict) -> FollowOutcome:
        log.info(f"[FOLLOW] policy refuses @{username} ({verdict.refusal.value}: {verdict.reason}).")
        return _REFUSED[verdict.refusal]

    def admit():
        verdict = follow_policy.judge(username)
        return None if verdict else refused(verdict)

    def pause():
        action_guard.jitter_sleep(_cfg.FOLLOW_ACTION_JITTER_SECONDS)

    def steps():
        profile_url = f"https://x.com/{username}"
        log.info(f"[FOLLOW] Visiting profile: {profile_url}")
        if not _open_or_abort(profile_url, "FOLLOW"):
            return FollowOutcome.FAILED
        time.sleep(5)

        # Quality gate (operator 2026-06-12: no more trash follows) — reads
        # the page we're already on, refuses BEFORE the click.
        verdict = follow_policy.judge_profile(username, scraper._scrape_profile_quality)
        if not verdict:
            return refused(verdict)

        # 2026-06-05 fix: the old inline-quoted JS errored on every attempt
        # ("Could not follow @X via JS" 100% of the time) — quote-escaping
        # broke under osascript, and even when it ran, only the exact text
        # 'Follow' inside placementTracking matched (X moved to
        # data-testid="<id>-follow" buttons + localized labels). Now: temp-file
        # JS (no quote hell), 3 selector strategies, and a REAL status return
        # so we only record a follow when the click actually fired.
        follow_js = """
        (function() {
            var btn = document.querySelector('button[data-testid$="-follow"]');
            if (!btn) {
                var all = document.querySelectorAll('button[aria-label], [role="button"][aria-label]');
                for (var i = 0; i < all.length; i++) {
                    var al = all[i].getAttribute('aria-label') || '';
                    if (/^(Follow|Suivre) @/i.test(al)) { btn = all[i]; break; }
                }
            }
            if (!btn) {
                var btns = document.querySelectorAll('[data-testid="placementTracking"] [role="button"], main [role="button"]');
                for (var j = 0; j < btns.length; j++) {
                    var t = (btns[j].textContent || '').trim();
                    if (t === 'Follow' || t === 'Suivre') { btn = btns[j]; break; }
                }
            }
            if (!btn) {
                if (document.querySelector('button[data-testid$="-unfollow"]')) return 'ALREADY';
                return 'NO_BTN';
            }
            btn.click();
            return 'CLICKED';
        })()
        """
        status = safari._run_js(follow_js, 15, log_prefix="[FOLLOW]", activate=True)
        if status == "CLICKED":
            time.sleep(2)
            log.info(f"[FOLLOW] Followed @{username}!")
            return FollowOutcome.FOLLOWED
        if status == "ALREADY":
            # Recorded here, or the jobs would visit this profile each cycle.
            log.info(f"[FOLLOW] Already following @{username}.")
            follow_policy.record_followed(username)
            return FollowOutcome.ALREADY_FOLLOWED
        log.info(f"[FOLLOW] Could not follow @{username} (status={status or 'JS_FAIL'}), skipping.")
        return FollowOutcome.FAILED

    def after_record():
        follow_policy.record_followed(username)
        follow_policy.adjust_following(+1)

    return confirmed_write.run(
        "FOLLOW", FollowOutcome, would=lambda: f"follow @{username}.",
        rows=lambda: [(action_guard.FOLLOW, username)],
        before_lock=(admit, confirmed_write.DRY_RUN_EXIT, pause), steps=steps,
        after_record=after_record)


def _like_posts_on_page(count: int, wanted, page_ok=lambda page: True,
                        outcomes: list | None = None, deadline: float | None = None) -> list[LikeOutcome]:
    """Like up to `count` posts of the open page, in page order, whose
    status URL `wanted` accepts, never our own. Every like goes through
    `like_tweet` with the post's URL; the walk stops at the first FAILED or
    UNCONFIRMED, and starts no like once `time.monotonic()` reaches
    `deadline`. Outcomes are appended to `outcomes` as they come, so a
    caller keeps them when a stop raises mid-walk. [FAILED] when the page
    cannot be listed or `page_ok` refuses its URL."""
    from . import x_urls
    outcomes = [] if outcomes is None else outcomes
    listing = _page_posts("list")
    page = listing.get("page") or ""
    if not isinstance(listing.get("posts"), list) or not page_ok(page):
        log.info(f"[LIKE] Could not list the expected posts on {page or 'the open page'}; nothing clicked.")
        outcomes.append(LikeOutcome.FAILED)
        return outcomes
    handled = 0
    for url in listing["posts"]:
        if handled >= count:
            break
        if (not isinstance(url, str) or not x_urls.status_id(url)
                or scraper.is_own_post({"url": url}) or not wanted(url)):
            continue
        if deadline is not None and time.monotonic() >= deadline:
            log.info("[LIKE] Cycle time is up; no more likes on this page.")
            break
        outcome = like_tweet(url)
        outcomes.append(outcome)
        handled += 1
        if outcome in (LikeOutcome.FAILED, LikeOutcome.UNCONFIRMED):
            break
    return outcomes


def like_summary(outcomes: list[LikeOutcome]) -> str:
    # A walk opens nothing on a dry run, so it never meets DRY_RUN.
    return ", ".join(f"{sum(o is kind for o in outcomes)} {kind.value}" for kind in LikeOutcome
                     if kind is not LikeOutcome.DRY_RUN)


def like_search_posts(url: str, count: int, seconds: float,
                      outcomes: list | None = None) -> list[LikeOutcome]:
    """Open the X search `url`, scroll, and like up to `count` of the posts
    it lists, never our own, each through `like_tweet`. No like starts once
    `seconds` have passed since the Safari lock was taken, and nothing is
    clicked unless the open tab is a search page. Outcomes are appended to
    `outcomes` as they come, so a caller keeps them when a stop raises
    mid-walk; the tab is closed even then. A page that does not open adds
    FAILED and clicks nothing. DRY_RUN opens nothing."""
    from ..core import config as _cfg
    outcomes = [] if outcomes is None else outcomes
    if _cfg.dry_run():
        log.info(f"[LIKE][DRY_RUN] would like up to {count} posts of {url}.")
        return outcomes
    with safari._safari_lock:
        deadline = time.monotonic() + seconds
        log.info(f"[LIKE] Opening search: {url}")
        opened = _open_or_abort(url, "LIKE")
        try:
            if not opened:
                outcomes.append(LikeOutcome.FAILED)
                return outcomes
            time.sleep(7)
            # Scroll twice to populate ~20-30 articles.
            safari._scroll_page()
            time.sleep(1)
            safari._scroll_page()
            time.sleep(1)
            _like_posts_on_page(
                count, lambda post: True,
                page_ok=lambda page: urllib.parse.urlparse(page).path == "/search",
                outcomes=outcomes, deadline=deadline)
        finally:
            safari.close_front_tab()
    return outcomes


def visit_profile_and_like(username: str, like_count: int = 2) -> list[LikeOutcome]:
    """Visit a user's profile and like up to `like_count` of the posts it
    shows, their own only (reposts of others are skipped). Returns one
    LikeOutcome per post handled, [FAILED] when the profile does not open;
    `like_count=0` and DRY_RUN open nothing.

    Gated by `_profile_visit_allowed` (2026-06-07 home/search-only mandate):
    likes to Engagers happen when we meet them on feeds/search, not by
    visiting their profile."""
    if not scraper._profile_visit_allowed(username):
        log.info(f"[LIKE] profile visit blocked (home/search-only mandate): @{username}")
        return []
    if like_count <= 0:
        return []
    from ..core import config as _cfg
    from . import x_urls
    if _cfg.dry_run():
        log.info(f"[LIKE][DRY_RUN] would like up to {like_count} posts of @{username}.")
        return []
    handle = username.strip().lstrip("@").lower()
    with safari._safari_lock:
        profile_url = f"https://x.com/{username}"
        log.info(f"Visiting profile: {profile_url}")
        opened = _open_or_abort(profile_url, "LIKE")
        try:
            if not opened:
                return [LikeOutcome.FAILED]
            time.sleep(5)
            outcomes = _like_posts_on_page(like_count, lambda url: x_urls.author(url) == handle)
            log.info(f"[LIKE] @{username}: {like_summary(outcomes)}.")
            time.sleep(1)
            return outcomes
        finally:
            safari.close_front_tab()


def pin_own_tweet(tweet_url: str) -> WriteOutcome:
    """Pin one of our own tweets to the profile via the More menu.

    Best-effort. X's tweet-action menu DOM is stable but the wording of the
    'Pin' item varies (FR: 'Épingler à votre profil' / EN: 'Pin to your
    profile'). We click via JS by matching either string. Returns SHIPPED and
    writes a ledger row only when the menu item was clicked and the confirm
    dialog's button was clicked; no row otherwise: FAILED before the Pin
    click (the page not opening included), UNCONFIRMED after it, a missing
    confirm dialog included. DRY_RUN
    writes a dry-run ledger row and returns DRY_RUN.

    Note: X surfaces a confirmation modal on first pin per session; we
    handle it by clicking the confirm button (data-testid="confirmationSheetConfirm").
    """
    from ..guards import action_guard

    js_code = """
    (function() {
        var article = document.querySelector('article[data-testid="tweet"]');
        if (!article) return 'NO_ARTICLE';
        var moreBtn = article.querySelector('[data-testid="caret"]');
        if (!moreBtn) return 'NO_MORE_BTN';
        moreBtn.click();
        return 'MORE_CLICKED';
    })()
    """
    js_pin_item = """
    (function() {
        var menuItems = document.querySelectorAll('[role="menuitem"]');
        for (var i = 0; i < menuItems.length; i++) {
            var t = (menuItems[i].textContent || '').trim().toLowerCase();
            if (t.indexOf('pin to your profile') !== -1 ||
                t.indexOf('épingler à votre profil') !== -1 ||
                t.indexOf('epingler a votre profil') !== -1) {
                menuItems[i].click();
                return 'PIN_CLICKED';
            }
            // Older variant: "Pin"
            if (t === 'pin' || t === 'épingler' || t === 'epingler') {
                menuItems[i].click();
                return 'PIN_CLICKED';
            }
        }
        return 'PIN_NOT_FOUND_' + menuItems.length;
    })()
    """
    js_confirm = """
    (function() {
        var btn = document.querySelector('[data-testid="confirmationSheetConfirm"]');
        if (btn) { btn.click(); return 'CONFIRMED'; }
        return 'NO_CONFIRM';
    })()
    """

    def _exec_js(js: str, timeout_s: int = 15) -> str:
        return safari._run_js(js, timeout_s, log_prefix="[PIN]", activate=True)

    def steps():
        log.info(f"[PIN] Opening tweet to pin: {tweet_url}")
        if not _open_or_abort(tweet_url, "PIN"):
            return WriteOutcome.FAILED
        time.sleep(7)

        step1 = _exec_js(js_code)
        log.info(f"[PIN] More-menu open: {step1}")
        if step1 != "MORE_CLICKED":
            return WriteOutcome.FAILED
        time.sleep(1.2)

        step2 = _exec_js(js_pin_item)
        log.info(f"[PIN] Pin item click: {step2}")
        if step2 != "PIN_CLICKED":
            return WriteOutcome.FAILED
        time.sleep(1.5)

        step3 = _exec_js(js_confirm)
        log.info(f"[PIN] Confirm modal: {step3}")
        if step3 == "NO_CONFIRM":
            log.info(f"[PIN] No confirm dialog after the Pin click; not counted as a pin: {tweet_url}")
        # Whether the confirm modal appeared or not, we leave the page.
        time.sleep(1)
        return WriteOutcome.SHIPPED if step3 == "CONFIRMED" else WriteOutcome.UNCONFIRMED

    return confirmed_write.run(
        "PIN", WriteOutcome, would=lambda: f"pin {tweet_url}.",
        rows=lambda: [(action_guard.PIN, tweet_url)],
        before_lock=(confirmed_write.DRY_RUN_EXIT,), steps=steps)


def like_own_tweet_replies() -> list[LikeOutcome]:
    """Visit own profile, open latest tweet, and like the replies under it,
    never our own posts, to build loyalty. Returns one LikeOutcome per post
    handled, [FAILED] when the profile does not open; DRY_RUN opens nothing."""
    from ..core import config as _cfg
    if _cfg.dry_run():
        log.info("[NOTIFY][DRY_RUN] would like replies on our latest tweet.")
        return []
    # Cooled down 8→3 (operator 2026-06-15: too many likes tripped the
    # automation flag). Liking our own engagers is the most defensible
    # like, but fewer is calmer. NOTIFY_LIKE_REPLIES_COUNT.
    _n_like = max(0, settings.get("NOTIFY_LIKE_REPLIES_COUNT"))
    if _n_like == 0:
        return []
    with safari._safari_lock:
        log.info("[NOTIFY] Opening own profile...")
        opened = _open_or_abort(_cfg.BOT_PROFILE_URL, "NOTIFY")
        try:
            if not opened:
                return [LikeOutcome.FAILED]
            time.sleep(5)
            log.info("[NOTIFY] Opening latest tweet...")
            safari._navigate_to_first_tweet()
            time.sleep(4)
            log.info(f"[NOTIFY] Liking up to {_n_like} replies...")
            # Off our own status page, "not ours" would match any post.
            outcomes = _like_posts_on_page(_n_like, lambda url: True,
                                           page_ok=lambda page: scraper.is_own_post({"url": page}))
            log.info(f"[NOTIFY] Replies: {like_summary(outcomes)}.")
            time.sleep(2)
            return outcomes
        finally:
            safari.close_front_tab()



_DELETE_STEP = r"""(() => {
  const id = %s, step = %s;
  const art = [...document.querySelectorAll('article[data-testid="tweet"]')].find(a => {
    const t = a.querySelector('time[datetime]'); const l = t && t.closest('a[href*="/status/"]');
    return l && (l.getAttribute('href') || '').endsWith('/status/' + id); });
  if (step === 'caret') {
    if (!art) return 'no_post';
    const c = art.querySelector('[data-testid="caret"]'); if (!c) return 'no_caret'; c.click(); return 'ok'; }
  if (step === 'menu') {
    const m = [...document.querySelectorAll('[role="menuitem"]')].find(e => e.innerText.trim() === 'Delete');
    if (!m) return 'no_delete'; m.click(); return 'ok'; }
  if (step === 'confirm') {
    const b = document.querySelector('[data-testid="confirmationSheetConfirm"]');
    if (!b) return 'no_confirm'; b.click(); return 'ok'; }
  if (step === 'gone') {
    const t = document.body.innerText;
    return art ? 'present' : (/doesn.t exist|was deleted|post is unavailable/i.test(t) ? 'gone' : 'unknown'); }
  return 'bad_step';
})()"""


def delete_own_post(url: str) -> WriteOutcome:
    """Delete one of the bot's own new posts (Operator, 2026-12-05: "if it does less than 1000 views
    in 8hours, delete it"). Only a post creative_store confirmed as ours, made after the rule
    started; the post is found by its status ID and its own menu is used, never a shortcut."""
    from ..core import account
    from ..guards import action_guard, active_hours, post_cleanup_store
    url = x_urls.canonical_status_url(url)
    sid = x_urls.status_id(url) if url else ""
    state = {"confirmed": False}

    def admit():
        why = ("not a status URL" if not sid
               else "not our post" if x_urls.author(url) not in account.own_handles()
               else "not a post the bot made after the view rule started" if not post_cleanup_store.eligible(url)
               else "outside Waking hours" if not active_hours.is_active() else "")
        if why:
            log.info("[DELETE] Refused (%s): %s", why, url)
            return WriteOutcome.REFUSED
        return None

    def run_step(step):
        return safari._run_js(_DELETE_STEP % (json.dumps(sid), json.dumps(step)), 8, log_prefix="[DELETE]")

    def steps():
        if not safari.open_url(url):
            return WriteOutcome.FAILED
        time.sleep(5)
        for step in ("caret", "menu"):
            answer = run_step(step)
            if answer != "ok":
                log.info("[DELETE] %s step: %s", step, answer)
                return WriteOutcome.FAILED
            time.sleep(1.5)
        require_active()
        if run_step("confirm") != "ok":
            return WriteOutcome.FAILED
        state["confirmed"] = True
        time.sleep(3)
        safari.open_url(url)
        time.sleep(5)
        gone = run_step("gone")
        log.info("[DELETE] After the delete the status page reads: %s", gone)
        return WriteOutcome.SHIPPED if gone == "gone" else WriteOutcome.UNCONFIRMED

    return confirmed_write.run(
        "DELETE", WriteOutcome, would=lambda: f"delete our post {url}",
        rows=lambda: [(action_guard.DELETE, url)],
        before_lock=(admit, confirmed_write.DRY_RUN_EXIT), under_lock=(admit,), steps=steps)
