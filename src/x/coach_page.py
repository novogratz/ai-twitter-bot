"""Read the Operator's coach: a Grok bot in X chat that posts a game plan every half hour.

Operator, 2026-12-04: "there is a SI maximalist coach tab in X.com in grok bots, please follow what
the bot says as well". Verified live the same day: the chat renders inside shadow roots under
[data-testid="xchatEmbedRoute"]; each report carries "Reply", "Like" and "Post" links per picked
post (x.com/intent/post?text=...&in_reply_to=ID, x.com/intent/like?tweet_id=ID, the status URL)
and "Post it" links for ready post ideas. Read only: nothing here types, and the one click opens
the newest report when the coach sent it as a document (2026-12-08, from 3:15 PM: the chat shows a
"simaximalist-958pm-report.md" card, data-testid "grok-bot-markdown-file-card"; a click opens it at
/file/<id> with the whole report and its links below the chat). From 2026-12-09 a report also comes as
one long chat message: X draws only its last part, so the list is scrolled up until its header shows.
"""
import json
import re
import time

from ..core.logger import log
from ..guards.active_hours import require_active
from . import safari

_READ = r"""(() => {
  const out = [];
  const block = new Set(['DIV', 'P', 'LI', 'BR', 'H1', 'H2', 'H3', 'H4', 'SECTION', 'ARTICLE', 'UL', 'OL']);
  const walk = node => {
    for (const c of node.childNodes) {
      if (c.nodeType === 3) { out.push(c.textContent); continue; }
      if (c.nodeType !== 1 || ['STYLE', 'SCRIPT', 'svg', 'SVG'].includes(c.tagName)) continue;
      if (c.tagName === 'A') { out.push(' [[' + (c.innerText || '').trim() + '|' + (c.getAttribute('href') || '') + ']] '); continue; }
      if (c.shadowRoot) walk(c.shadowRoot);
      walk(c);
      if (block.has(c.tagName)) out.push('\n');
    }
  };
  for (const host of [...document.querySelectorAll('*')].filter(e => e.shadowRoot)) walk(host.shadowRoot);
  const text = out.join('').replace(/[ \t ]+\n/g, '\n').replace(/\n{3,}/g, '\n\n');
  return JSON.stringify({url: location.href, signed_in: !!document.querySelector('[data-testid="AppTabBar_Profile_Link"]'), text});
})()"""


# The chat is a virtualized list (first live read, 2026-12-04, showed yesterday's stretch): scroll
# every scrollable box inside the shadow roots to its end so the newest report is rendered.
_BOTTOM = r"""(() => {
  let moved = 0;
  const walk = root => {
    for (const e of root.querySelectorAll('*')) {
      if (e.shadowRoot) walk(e.shadowRoot);
      if (e.scrollHeight > e.clientHeight + 40 && /(auto|scroll)/.test(getComputedStyle(e).overflowY)) {
        e.scrollTop = e.scrollHeight; moved += 1;
      }
    }
  };
  for (const host of [...document.querySelectorAll('*')].filter(e => e.shadowRoot)) walk(host.shadowRoot);
  window.scrollTo(0, document.body.scrollHeight);
  return String(moved);
})()"""


# The document a click opens is drawn after the chat, in the page's own DOM and its shadow roots alike.
_READ_ALL = r"""(() => {
  const out = [];
  const block = new Set(['DIV', 'P', 'LI', 'BR', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'SECTION', 'ARTICLE', 'UL', 'OL',
                         'TR', 'PRE', 'BLOCKQUOTE']);
  const walk = node => {
    for (const c of node.childNodes) {
      if (c.nodeType === 3) { out.push(c.textContent); continue; }
      if (c.nodeType !== 1 || ['STYLE', 'SCRIPT', 'NOSCRIPT', 'svg', 'SVG'].includes(c.tagName)) continue;
      if (c.tagName === 'A') { out.push(' [[' + (c.innerText || '').trim() + '|' + (c.getAttribute('href') || '') + ']] '); continue; }
      if (c.shadowRoot) walk(c.shadowRoot);
      walk(c);
      if (block.has(c.tagName)) out.push('\n');
    }
  };
  walk(document.body);
  const text = out.join('').replace(/[ \t ]+\n/g, '\n').replace(/\n{3,}/g, '\n\n');
  return JSON.stringify({url: location.href, text});
})()"""

# 2026-12-08, 23:10: the whole page's text held the chat's full history before the document, and the report came back
# cut after 42 of its 253 comments (no big friends, no posts). The document viewer alone holds all of it: the scrolling
# element that shows the report's "(Toronto time)" header and its intent links.
_READ_DOCUMENT = r"""(() => {
  let doc = null;
  const find = root => { for (const e of root.querySelectorAll('*')) {
      if (!doc && e.scrollHeight > e.clientHeight + 200 && !e.getAttribute('data-testid')
          && /\(Toronto time\)/.test(e.innerText || '') && /intent\/(post|like)/.test(e.innerHTML || '')) doc = e;
      if (e.shadowRoot) find(e.shadowRoot); } };
  find(document);
  if (!doc) return JSON.stringify({url: location.href, text: ''});
  const out = [];
  const block = new Set(['DIV', 'P', 'LI', 'BR', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'SECTION', 'ARTICLE', 'UL', 'OL',
                         'TR', 'PRE', 'BLOCKQUOTE']);
  const walk = node => {
    for (const c of node.childNodes) {
      if (c.nodeType === 3) { out.push(c.textContent); continue; }
      if (c.nodeType !== 1 || ['STYLE', 'SCRIPT', 'NOSCRIPT', 'svg', 'SVG'].includes(c.tagName)) continue;
      if (c.tagName === 'A') { out.push(' [[' + (c.innerText || '').trim() + '|' + (c.getAttribute('href') || '') + ']] '); continue; }
      if (c.shadowRoot) walk(c.shadowRoot);
      walk(c);
      if (block.has(c.tagName)) out.push('\n');
    }
  };
  walk(doc);
  return JSON.stringify({url: location.href, text: out.join('').replace(/[ \t\u00a0]+\n/g, '\n').replace(/\n{3,}/g, '\n\n')});
})()"""

_OPEN_DOCUMENT = r"""(() => {
  const cards = [];
  const walk = root => {
    for (const e of root.querySelectorAll('*')) {
      if (e.shadowRoot) walk(e.shadowRoot);
      if (e.getAttribute && e.getAttribute('data-testid') === 'grok-bot-markdown-file-card') cards.push(e);
    }
  };
  walk(document);
  if (!cards.length) return 'none';
  const card = cards[cards.length - 1];
  (card.querySelector('[role=button]') || card).click();
  return 'clicked';
})()"""


# 2026-12-09, 01:34 to 01:56: the newest report was one long chat message (its comments, big friends, Replies and
# 24 post ideas) and X drew only its last 42,860 characters, without the header the job keys a report by, so every
# read found "no report". The chat pins its list to the bottom (scrollTop set alone snapped back within 0.3 s);
# a wheel event up lets it go, as a person's scroll does, and X then draws the older part of the report.
_HEADER = re.compile(r"· \d{1,2}:\d{2} ?[AP]M \(Toronto time\)")
_UP_STEP = 1500
_UP_STEPS = 60
_UP = r"""(() => {
  let sc = null;
  const walk = root => {
    for (const e of root.querySelectorAll('*')) {
      if (sc) return;
      if (e.getAttribute && e.getAttribute('data-testid') === 'dm-message-scroller') { sc = e; return; }
      if (e.shadowRoot) walk(e.shadowRoot);
    }
  };
  walk(document);
  if (!sc) return 'none';
  const before = Math.round(sc.scrollTop);
  sc.dispatchEvent(new WheelEvent('wheel', {deltaY: -STEP, bubbles: true, cancelable: true}));
  sc.scrollTop = Math.max(0, before - STEP);
  return String(before);
})()""".replace("STEP", str(_UP_STEP))
_last = {"tail": "", "text": ""}


def _text() -> str:
    for _ in range(3):
        try:
            page = json.loads(safari._run_js(_READ, 20, log_prefix="[COACH]") or "{}")
            return page.get("text", "") if isinstance(page, dict) else ""
        except (TypeError, ValueError):
            time.sleep(1)
    return ""


def stitch(acc: str, now: str) -> str:
    """`now`, a window X drew higher up the chat, joined onto `acc` where the two overlap; `acc` when they do not.
    A window always starts with the chat's own lines ("Drop to attach", the coach's name), shorter than an anchor."""
    pos, tried = 0, 0
    for line in acc.splitlines(keepends=True):
        if len(line.strip()) >= 20:
            for size in (400, 200, max(len(line), 80)):     # the longest stretch of `acc` that `now` holds once
                block = acc[pos:pos + size]
                if now.count(block) == 1:
                    return now[:now.find(block)] + acc[pos:]
            tried += 1
            if tried >= 12:
                break
        pos += len(line)
    return acc


def _whole_report(text: str) -> str:
    """The chat's text from the newest report's header to its end: the list scrolled up until X draws that header."""
    acc = text
    for step in range(_UP_STEPS):
        if _HEADER.search(acc):
            log.info("[COACH] The newest report's header showed after %d scrolls up (%d characters).", step, len(acc))
            return acc
        before = safari._run_js(_UP, 10, log_prefix="[COACH]")
        if before in ("", "none"):
            break
        time.sleep(1)
        now = _text()
        if now:
            acc = stitch(acc, now)
        if before == "0":
            break
    log.warning("[COACH] No report header in the chat after %d scrolls up.", step + 1)
    return acc


def document_only(text: str) -> bool:
    """The newest report in the chat is a document card, its text and links not in the chat itself."""
    rest = (text or "")[(text or "").rfind("(Toronto time)"):]
    return "(Toronto time)" in rest and "report.md" in rest and "[[" not in rest


def _document() -> str:
    """Open the newest report document from the chat already on screen; its page text, "" when it never showed."""
    if safari._run_js(_OPEN_DOCUMENT, 10, log_prefix="[COACH]") != "clicked":
        return ""
    deadline = time.monotonic() + 25
    while time.monotonic() < deadline:
        time.sleep(3)
        try:
            page = json.loads(safari._run_js(_READ_DOCUMENT, 25, log_prefix="[COACH]") or "{}")
        except (TypeError, ValueError):
            continue
        text = page.get("text", "") if isinstance(page, dict) else ""
        if "/file/" in str(page.get("url", "")) and not document_only(text) and "[[" in text[text.rfind("(Toronto time)"):]:
            return text
    return ""


def read(url: str, *, wait: int = 40) -> str:
    """The coach chat's text with inline [[label|href]] links; "" when it never rendered."""
    require_active()
    with safari._safari_lock:
        try:
            if not safari.open_url(url):
                return ""
            deadline = time.monotonic() + wait
            while time.monotonic() < deadline:
                time.sleep(3)
                try:
                    page = json.loads(safari._run_js(_READ, 15, log_prefix="[COACH]") or "{}")
                except (TypeError, ValueError):
                    page = {}
                # It waits for a report: its header, or the links of a report X draws without its header.
                seen = page.get("text", "") if isinstance(page, dict) else ""
                if "(Toronto time)" in seen or "x.com/intent/" in seen:
                    for _ in range(3):
                        safari._run_js(_BOTTOM, 10, log_prefix="[COACH]")
                        time.sleep(2)
                    text = _text()
                    if text and not _HEADER.search(text) and "x.com/intent/" in text:
                        tail = text[-4000:]
                        if tail == _last["tail"] and _last["text"]:
                            return _last["text"]             # the same chat as the last read: no scrolling again
                        text = _whole_report(text)
                        if _HEADER.search(text):
                            _last.update(tail=tail, text=text)
                        if document_only(text):
                            safari._run_js(_BOTTOM, 10, log_prefix="[COACH]")
                            time.sleep(2)
                    if document_only(text):
                        # 2026-12-08: every report from 3:15 PM was a document; the bot read only its card.
                        return _document() or text
                    return text
            return ""
        finally:
            safari.close_front_tab()
