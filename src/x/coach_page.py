"""Read the Operator's coach: a Grok bot in X chat that posts a game plan every half hour.

Operator, 2026-12-04: "there is a SI maximalist coach tab in X.com in grok bots, please follow what
the bot says as well". Verified live the same day: the chat renders inside shadow roots under
[data-testid="xchatEmbedRoute"]; each report carries "Reply", "Like" and "Post" links per picked
post (x.com/intent/post?text=...&in_reply_to=ID, x.com/intent/like?tweet_id=ID, the status URL)
and "Post it" links for ready post ideas. Read only: nothing here types or clicks.
"""
import json
import time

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


def read(url: str, *, wait: int = 25) -> str:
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
                if isinstance(page, dict) and len(page.get("text", "")) > 400:
                    for _ in range(3):
                        safari._run_js(_BOTTOM, 10, log_prefix="[COACH]")
                        time.sleep(2)
                    try:
                        page = json.loads(safari._run_js(_READ, 15, log_prefix="[COACH]") or "{}")
                    except (TypeError, ValueError):
                        return ""
                    return page.get("text", "") if isinstance(page, dict) else ""
            return ""
        finally:
            safari.close_front_tab()
