"""Follow the Operator's coach: answer the posts it picks, hand its post ideas to the studio.

Operator, 2026-12-04: "there is a SI maximalist coach tab in X.com in grok bots, please follow what
the bot says as well, do the things bot says we should do on top of your flow", "every 30 minutes we
get instructions it will need to follow those instructions", "but again do your own stuff as well".

The coach (a Grok bot in X chat) posts a report every half hour: about six big posts to answer, each
with a ready Reply, and two post ideas. This job reads the newest report, answers each picked post
with the coach's line through the ordinary Reply pipeline (exact full source, one Reply per post for
ever, one per author a day, spacing, the daily ceiling and the final text rules all still apply), and
passes the ideas to the studio. A coach pick lifts only the AI-topic requirement and the like floor
for that exact post (core.coach_picks). Heads-ups are logged for the Operator, never acted on.
"""
import re
import time
import urllib.parse
from datetime import timedelta

from ..core import coach_picks, settings, work_priority
from ..core.logger import log
from ..guards import active_hours
from ..x import coach_page, twitter_client, x_urls
from . import reply_pipeline

_HEADER = re.compile(r"@([A-Za-z0-9_]{1,15}) · (\d{1,2}:\d{2} ?[AP]M) \(Toronto time\)")
_LINK = re.compile(r"\[\[([^|\]]*)\|([^\]]*)\]\]")
JOB = reply_pipeline.Job("coach", "COACH", reply_call=None)
MAX_PICK_AGE_HOURS = 4
_state = {"report": "", "read_at": -1e9}


def latest_report(text: str) -> tuple:
    """(clock of the newest report, its text up to the end of the chat); ("", "") when none."""
    matches = list(_HEADER.finditer(text or ""))
    if not matches:
        return "", ""
    last = matches[-1]
    return last.group(2).replace(" ", ""), text[last.start():]


def reply_actions(report: str) -> list:
    """[{"url", "text"}] for every "Reply" link whose post is linked in the same report."""
    links = _LINK.findall(report or "")
    posts = {}
    for _, href in links:
        url = x_urls.canonical_status_url(href.strip())
        if url:
            posts[x_urls.status_id(url)] = url
    actions, seen = [], set()
    for label, href in links:
        if label.strip().lower() != "reply":
            continue
        parsed = urllib.parse.urlsplit(href.strip())
        if parsed.scheme != "https" or parsed.hostname not in ("x.com", "twitter.com") or parsed.path != "/intent/post":
            continue
        query = urllib.parse.parse_qs(parsed.query)
        sid = (query.get("in_reply_to") or [""])[0]
        text = " ".join((query.get("text") or [""])[0].split())
        url = posts.get(sid)
        age = x_urls.age(url) if url else None
        # A report rendered from an older stretch of the chat must not send yesterday's picks.
        if age is None or not timedelta(0) <= age <= timedelta(hours=MAX_PICK_AGE_HOURS):
            continue
        if sid.isdigit() and url and text and sid not in seen:
            seen.add(sid)
            actions.append({"url": url, "text": text})
    return actions


def ideas_text(report: str) -> str:
    """The report for the studio: ready captions spelled out, other links dropped."""
    def link(match):
        label, href = match.group(1).strip(), match.group(2).strip()
        parsed = urllib.parse.urlsplit(href)
        if label.lower().startswith("post it") and parsed.path == "/intent/post":
            caption = (urllib.parse.parse_qs(parsed.query).get("text") or [""])[0]
            return f" (ready caption: {caption!r})"
        return ""
    lines = [line.strip() for line in _LINK.sub(link, report or "").splitlines()]
    # Operator, 2026-12-05: "Follow more the grok bot except the one where he says post less or reply
    # less": advice to slow down never reaches the studio.
    return "\n".join(line for line in lines if line and not SLOW_DOWN.search(line))[:5000]


SLOW_DOWN = re.compile(
    r"\b(?:post|posting|reply|replying|replies|tweet|tweeting)\w*\s+(?:less|fewer|slower)\b|\b(?:fewer|less)\s+"
    r"(?:posts?|replies|tweets?|content)\b|\bslow (?:it )?down\b|\bbreathe\b|\bcut back\b|\bhold off\b|\bundo\b"
    r"|\btake a break\b|\bpause\b|\bspac(?:e|ing) (?:out|them)\b|\btoo (?:many|much|spammy|often)\b", re.I)


def warnings(report: str) -> list:
    return [line.strip() for line in (report or "").splitlines()
            if "heads-up" in line.lower() or line.strip().startswith("🛡")][:4]


def run_coach_cycle():
    """Read the coach every COACH_READ_MINUTES; act once per new report."""
    url = settings.get("COACH_CHAT_URL").strip()
    if not url or not active_hours.may_reply():
        return 0
    if time.monotonic() - _state["read_at"] < settings.get("COACH_READ_MINUTES") * 60:
        return 0
    _state["read_at"] = time.monotonic()
    with work_priority.scope(work_priority.REPLY):
        text = coach_page.read(url)
    clock, report = latest_report(text)
    if not report:
        log.info("[COACH] No report readable in the coach chat.")
        return 0
    from ..creative import ideas
    ideas.offer(ideas_text(report))
    if clock == _state["report"]:
        return 0
    _state["report"] = clock
    for line in warnings(report):
        log.warning("[COACH] %s", line[:300])
    actions = reply_actions(report)[:settings.get("COACH_REPLIES_PER_REPORT")]
    candidates = []
    from ..guards import replied_store
    replied = replied_store.load_replied()
    answered = 0
    for action in actions:
        coach_picks.pick(action["url"])
        # 2026-12-07: the coach names the same posts report after report; each was opened (about 8 s of Safari)
        # only for the pipeline to refuse it as already answered, 7 of 8 picks a report at noon.
        if action["url"] in replied:
            answered += 1
            continue
        with work_priority.scope(work_priority.REPLY):
            page = twitter_client.read_reply_source(action["url"])
        if not page or not page.get("text"):
            log.info("[COACH] Picked post unreadable: %s", action["url"])
            continue
        candidates.append(reply_pipeline.Candidate(action["url"], page["text"], f"COACH/{x_urls.author(action['url'])}",
                                                   coach=action["text"], likes=page.get("likes"), views=page.get("views")))
    cycle = reply_pipeline.Cycle()
    shipped = reply_pipeline.run(JOB, candidates, cycle, max_generations=len(candidates)) if candidates else 0
    log.info("[COACH] Report %s: %d picks, %d answered; %d answered before, not opened; refusals=%s", clock,
             len(actions), shipped, answered, dict(cycle.refusals))
    return shipped
