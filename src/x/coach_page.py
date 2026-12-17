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
          && /\(Toronto time\)|[AP]M Toronto\b/.test(e.innerText || '') && /intent\/(post|like)/.test(e.innerHTML || '')) doc = e;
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
# 2026-12-13, 09:15: the coach's header became "@thesimaximalist · 9:07 AM Toronto" ("... (Toronto time)" before); the
# job waited for the old wording and read no report from 09:15 to 10:05. Both are a report's header.
_HEADER = re.compile(r"· \d{1,2}:\d{2} ?[AP]M (?:\(Toronto time\)|Toronto\b)")


def has_header(text: str) -> bool:
    """Whether `text` holds a coach report's header, in either wording."""
    return bool(_HEADER.search(text or ""))


def last_header(text: str) -> int:
    """Where the last report header in `text` starts, -1 without one."""
    found = list(_HEADER.finditer(text or ""))
    return found[-1].start() if found else -1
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


# 2026-12-09: the Operator opened the coach on grok.com (grok.com/bot/<id>, the same bot as the X chat): that page
# draws the whole conversation, every report with its Reply and Like buttons (links to X's intent pages), and shows
# "Working" while the coach is still writing. The bot reads it there and presses those buttons.
_READ_GROK = r"""(() => {
  const out = [];
  const block = new Set(['DIV', 'P', 'LI', 'BR', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'SECTION', 'ARTICLE', 'UL', 'OL',
                         'TR', 'PRE', 'BLOCKQUOTE']);
  const walk = node => {
    for (const c of node.childNodes) {
      if (c.nodeType === 3) { out.push(c.textContent); continue; }
      if (c.nodeType !== 1 || ['STYLE', 'SCRIPT', 'NOSCRIPT', 'svg', 'SVG', 'BUTTON'].includes(c.tagName)) continue;
      if (c.tagName === 'A') { out.push(' [[' + (c.innerText || '').trim() + '|' + (c.getAttribute('href') || '') + ']] '); continue; }
      if (c.shadowRoot) walk(c.shadowRoot);
      walk(c);
      if (block.has(c.tagName)) out.push('\n');
    }
  };
  walk(document.body);
  return JSON.stringify({url: location.href, text: out.join('').replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n')});
})()"""
_page = {"head": "", "since": 0.0}
# The page draws a window of the conversation: scrolled up, the newest reports leave it (2026-12-09, 10:54: a read
# found the 9:22 AM report last). Every read first scrolls the conversation to its end.
_GROK_BOTTOM = r"""(() => {
  let moved = 0;
  for (const e of document.querySelectorAll('*')) {
    if (e.scrollHeight > e.clientHeight + 40 && /(auto|scroll)/.test(getComputedStyle(e).overflowY)) {
      e.scrollTop = e.scrollHeight; moved += 1;
    }
  }
  const down = [...document.querySelectorAll('button')].find(b => /scroll to bottom/i.test(b.getAttribute('aria-label') || b.innerText || ''));
  if (down) { down.click(); moved += 1; }
  return String(moved);
})()"""


def is_grok(url: str) -> bool:
    return (url or "").startswith("https://grok.com/bot/")


def _grok_text(page: str) -> str:
    for _ in range(2):
        safari.run_js_in_coach_page(_GROK_BOTTOM, page, 10)
        time.sleep(2)
    try:
        data = json.loads(safari.run_js_in_coach_page(_READ_GROK, page, 40) or "{}")
    except (TypeError, ValueError):
        return ""
    return data.get("text", "") if isinstance(data, dict) else ""


def read_grok(page: str, *, wait: int = 40) -> str:
    """The coach's conversation on its grok.com page with inline [[label|href]] links; "" when it never showed.
    A missing page is opened in a tab of its own at the end of the front window; a page that showed no new report for
    40 minutes is reloaded (reports come every half hour)."""
    require_active()
    # 2026-12-16, 21:20: a coach page too slow to answer in 10 s ("") was taken for a missing one and opened again:
    # four copies by the evening, each at 70% of a core, the swap full, and X pages timing out (1 Reply in the hour).
    # Only a Safari that shows no such tab opens one.
    if safari.run_js_in_coach_page("location.href", page, 10) == "__no_tab__":
        safari.open_background_tab(page)
        time.sleep(8)
    deadline = time.monotonic() + wait
    text = ""
    while True:
        text = _grok_text(page)
        if has_header(text) or time.monotonic() >= deadline:
            break
        time.sleep(3)
    heads = _HEADER.findall(text)
    head = heads[-1] if heads else ""
    if head != _page["head"]:
        _page.update(head=head, since=time.monotonic())
    elif head and time.monotonic() - _page["since"] > 40 * 60 and not writing(text):
        log.info("[COACH] No new report on the coach page for 40 minutes; reloading it.")
        safari.run_js_in_coach_page("location.reload(); 'ok'", page, 10)
        time.sleep(10)
        text = _grok_text(page) or text
        _page["since"] = time.monotonic()
    return text if has_header(text) else ""


def writing(text: str) -> bool:
    """The coach is still writing: its grok.com page shows "Working" after the newest message."""
    import re as _re
    return bool(_re.search(r"\n\s*Working\s*\n", (text or "")[-6000:]))


def document_only(text: str) -> bool:
    """The newest report in the chat is a document card, its text and links not in the chat itself."""
    at = last_header(text)
    rest = text[at:] if at >= 0 else ""
    return bool(rest) and "report.md" in rest and "[[" not in rest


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
        if "/file/" in str(page.get("url", "")) and not document_only(text) and last_header(text) >= 0 and "[[" in text[last_header(text):]:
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
                if has_header(seen) or "x.com/intent/" in seen:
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
            safari.close_front_tab(only=safari.origin(url))
