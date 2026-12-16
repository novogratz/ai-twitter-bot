"""One factory turn: reconcile, post one due video, import, check, or look for the ZIP."""
import uuid
from datetime import datetime, time, timedelta
from pathlib import Path

from ..core import settings
from ..core.logger import log
from ..guards import active_hours
from . import chatgpt, intake, media, notify, paths, report, schedule
from .policy import load_policy
from .rules import publish_refusal
from .store import Store

_HELD = {"imported", "repairing", "ready", "publishing", "published", "uncertain"}
_QUIET = {"not due", "too soon after the last post", "paused", "daily cap", "not ready", "past the publishing window"}


def decide(*, paused, uncertain, due, inbox, needs_qc, fetch_due, report_due) -> str:
    """The one thing this turn does. Publishing waits for an uncertain upload to be checked."""
    if uncertain and not paused:
        return "reconcile"
    if due and not paused:
        return "publish"
    if inbox:
        return "import"
    if needs_qc:
        return "qc"
    if report_due:
        return "report"
    if not paused and fetch_due:
        return "fetch"
    if paused:
        return "paused"
    return "idle"


def run_banger_cycle() -> None:
    if not settings.get("BANGER_FACTORY_ENABLED"):
        return
    try:
        _cycle()
    except Exception:
        log.exception("[BANGER] Cycle failed")


def _cycle() -> None:
    now = active_hours.now_local()
    policy = load_policy()
    if policy.missing:
        log.info("[BANGER] No cast is configured, so nothing will be posted.")
        return
    root = paths.ensure()
    store = Store(root)
    paused = paths.paused_reason(root)
    day = now.date().isoformat()
    uncertain = store.has_status("uncertain") or store.has_status("publishing")
    inbox = _inbox(root, store)
    needs_qc = store.one("imported") is not None or store.one("repairing") is not None
    action = decide(
        paused=bool(paused), uncertain=uncertain, due=_due(store, policy, now) is not None,
        inbox=bool(inbox), needs_qc=needs_qc, fetch_due=_fetch_due(store, policy, now),
        report_due=_report_due(store, policy, now))
    if action == "reconcile":
        _reconcile(store, root, now)
    elif action == "publish":
        _reslot(store, policy, now)
        row = _due(store, policy, now)
        if row:
            _publish(store, root, policy, row, now)
    elif action == "import":
        _import_inbox(store, root, policy, inbox, now)
    elif action == "qc":
        _qc(store, root)
    elif action == "report":
        _write_report(store, root, now)
    elif action == "fetch":
        _fetch(store, root, now)
    elif action == "paused":
        _hourly(store, "pause_logged", now, "[BANGER] Paused (%s).", paused)
    else:
        _hourly(store, "idle_logged", now, "[BANGER] Idle.")
    if now.time() >= time(8, 0) and store.meta_get("imported_day") != day:
        notify.alert(store, root, "missing_queue", "Today's banger queue has not arrived.", day=day)


def _due(store: Store, policy, now: datetime):
    if store.has_status("publishing", "uncertain"):
        return None
    per_day = settings.get("BANGER_PER_DAY")
    gap = settings.get("BANGER_MIN_GAP_MINUTES")
    in_flight = store.count_status(now.date().isoformat(), "published", "publishing", "uncertain")
    last = store.last_published_at()
    paused = paths.paused_reason(store.root)
    for row in store.for_day(now.date().isoformat()):
        if row.get("status") != "ready":
            continue
        if publish_refusal(row, now=now, paused=paused, in_flight=in_flight, last_published=last,
                           min_gap_minutes=gap, per_day=per_day, publish_until=policy.publish_until):
            continue
        if not Path(row.get("path") or "").is_file():
            continue
        return row
    return None


def _reslot(store: Store, policy, now: datetime) -> None:
    grace = settings.get("BANGER_LATE_GRACE_MINUTES")
    rows = store.for_day(now.date().isoformat())
    overdue = []
    taken = []
    for row in rows:
        moment = _moment(row.get("scheduled_at"), now)
        if row.get("status") == "ready" and moment and moment + timedelta(minutes=grace) < now:
            overdue.append(row)
        elif moment and row.get("status") in _HELD:
            taken.append(moment)
    if not overdue:
        return
    items = [{"id": row["id"], "when": None, "priority": row.get("priority") or 0, "seq": index}
             for index, row in enumerate(overdue)]
    for ident, moment, reason in schedule.place(
            items, now=now, day=now.date(), slots=policy.slots,
            window_start=policy.window_start, window_end=policy.window_end,
            grace_minutes=grace, min_gap_minutes=settings.get("BANGER_MIN_GAP_MINUTES"), taken=taken):
        if moment:
            store.update(ident, scheduled_at=moment.isoformat(), error="")
        else:
            store.update(ident, status="skipped", error=reason or "no slot left in the window")


def _publish(store: Store, root: Path, policy, row: dict, now: datetime) -> None:
    from ..x.twitter_client import post_banger
    path = Path(row["path"])
    if not path.is_file():
        store.update(row["id"], status="failed", error="file missing")
        _park(path, root / "failed")
        return
    why = publish_refusal(
        row, now=now, paused=paths.paused_reason(root),
        in_flight=store.count_status(now.date().isoformat(), "published", "publishing", "uncertain"),
        last_published=store.last_published_at(), min_gap_minutes=settings.get("BANGER_MIN_GAP_MINUTES"),
        per_day=settings.get("BANGER_PER_DAY"), publish_until=policy.publish_until)
    if why in _QUIET:
        if why == "past the publishing window":
            store.update(row["id"], status="skipped", error=why)
        return
    if why:
        store.update(row["id"], status="skipped", error=why)
        return
    post_banger(store, root, row, now)


def _import_inbox(store, root, policy, zips, now) -> None:
    for path in zips:
        if time_young(path):
            continue
        result = intake.import_zip(
            path, root, policy, store, today=now.date(), now=now,
            grace_minutes=settings.get("BANGER_LATE_GRACE_MINUTES"),
            min_gap_minutes=settings.get("BANGER_MIN_GAP_MINUTES"))
        if result.get("status") == "accepted":
            store.meta_set("imported_day", now.date().isoformat())
        elif result.get("status") == "rejected":
            chatgpt.ignore_downloaded(store, path.name)
        return


def _qc(store: Store, root: Path) -> None:
    row = store.one("repairing") or store.one("imported")
    if not row:
        return
    path = Path(row.get("path") or "")
    if not path.is_file():
        store.update(row["id"], status="failed", error="file missing")
        return
    if path.stat().st_size > media.MAX_BYTES:
        store.update(row["id"], status="failed", error="file is too large")
        _park(path, root / "failed")
        return
    facts = media.probe(path)
    decode = media.decode_errors(path) if facts else ""
    verdict, reason = media.assess(facts, decode)
    if verdict == "repair":
        store.update(row["id"], status="repairing")
        size = media.target_size(int(facts.get("width") or 0), int(facts.get("height") or 0))
        dest = root / "processing" / f"{row['id']}-60.mp4"
        error = media.repair(path, dest, size[0], size[1], has_audio=bool(facts.get("has_audio"))) if size else "no target size"
        if error or not dest.is_file():
            store.update(row["id"], status="failed", error=error or "repair failed")
            _park(path, root / "failed")
            return
        path = dest
        facts = media.probe(path)
        decode = media.decode_errors(path) if facts else ""
        verdict, reason = media.assess(facts, decode)
    if verdict != "pass":
        store.update(row["id"], status="failed", error=reason or "quality check failed")
        _park(path, root / "failed")
        return
    digest = media.sha256(path)
    fingerprint = media.fingerprint(path, float(facts.get("duration") or 0))
    why = store.duplicate_reason(
        sha256=digest, source_url=row.get("source_url") or "",
        original_post_id=row.get("original_post_id") or "", fingerprint=fingerprint, except_id=row["id"])
    ready = root / "ready" / f"{row['id']}.mp4"
    ready.parent.mkdir(parents=True, exist_ok=True)
    if ready.exists():
        ready.unlink()
    path.replace(ready)
    if why:
        store.set_media(row["id"], status="skipped", error=why, path=str(ready), sha256=digest,
                        fingerprint=fingerprint, width=facts.get("width"), height=facts.get("height"),
                        fps=facts.get("fps"), duration=facts.get("duration"))
        _park(ready, root / "failed")
        return
    store.set_media(row["id"], status="ready", error="", path=str(ready), sha256=digest,
                    fingerprint=fingerprint, width=facts.get("width"), height=facts.get("height"),
                    fps=facts.get("fps"), duration=facts.get("duration"))
    log.info("[BANGER] Ready %s", row["id"])


def _fetch(store, root, now) -> None:
    result = chatgpt.fetch_daily(store, root, now=now)
    if result == "signed-out":
        notify.alert(store, root, "chatgpt_signed_out",
                     "ChatGPT is signed out in Safari. The morning ZIP was not downloaded.",
                     day=now.date().isoformat())


def _reconcile(store: Store, root: Path, now: datetime) -> None:
    row = store.one("uncertain")
    if not row:
        pending = store.one("publishing")
        if not pending:
            return
        updated = _moment(pending.get("updated_at"), now)
        if updated and now - updated < timedelta(minutes=3):
            log.info("[BANGER] A video is still uploading.")
            return
        row = pending
    from ..banger.safety import AccountWarning
    from ..guards import action_guard, content_guard
    from ..x.twitter_client import _record_posted, _register_own_original, banger_receipt
    since = _moment(row.get("updated_at"), now) or now
    try:
        state, url = banger_receipt(row.get("caption") or "", since - timedelta(minutes=15))
    except AccountWarning as exc:
        store.update(row["id"], status="uncertain", error=str(exc)[:500])
        paths.pause(root, str(exc))
        notify.alert(store, root, "account_warning", str(exc), day=now.date().isoformat())
        return
    if state == "found" and url:
        store.update(row["id"], status="published", x_url=url, x_post_id=_status_id(url),
                     published_at=now.isoformat(), error="")
        action_guard.record(action_guard.BANGER, row["id"])
        content_guard.note_posted(row.get("caption") or "")
        _record_posted(row.get("caption") or "")
        _register_own_original(url)
        log.info("[BANGER] Confirmed %s", url)
        return
    if state == "unreadable":
        log.info("[BANGER] The profile could not be read. %s stays uncertain.", row["id"])
        return
    if int(row.get("retry_count") or 0) < 1:
        store.update(row["id"], status="ready", retry_count=1, claim_token="", error="")
        log.info("[BANGER] %s was not on the profile. It will be tried once more.", row["id"])
        return
    store.update(row["id"], error="second upload was uncertain")
    paths.pause(root, "second upload was uncertain")
    notify.alert(store, root, "uncertain_upload",
                 f"A second upload of {row['id']} was uncertain. Publishing is paused.",
                 day=now.date().isoformat())


def _write_report(store: Store, root: Path, now: datetime) -> None:
    day = now.date().isoformat()
    metrics = None
    try:
        from ..x.reply_metrics import own_posts_today
        metrics = own_posts_today()
    except Exception:
        log.info("[BANGER] Profile counters were unread")
        metrics = None
    report.write(root, day, store.for_day(day), metrics)
    store.meta_set("report_day", day)
    log.info("[BANGER] Wrote the daily report.")


def _fetch_due(store: Store, policy, now: datetime) -> bool:
    if now.time() < policy.intake_start:
        return False
    if store.meta_get("imported_day") == now.date().isoformat():
        return False
    previous = _moment(store.meta_get("chatgpt_check_at"), now)
    if previous and now < previous + timedelta(minutes=settings.get("BANGER_CHECK_MINUTES")):
        return False
    return True


def _report_due(store: Store, policy, now: datetime) -> bool:
    return now.time() >= policy.report_at and store.meta_get("report_day") != now.date().isoformat()


def _inbox(root: Path, store: Store) -> list[Path]:
    folder = root / "inbox"
    if not folder.is_dir():
        return []
    found = []
    for path in sorted(folder.glob("*.zip")):
        known = store.zip_row(media.sha256(path))
        if known and known.get("status") in {"accepted", "rejected", "failed"}:
            continue
        found.append(path)
    return found


def _hourly(store: Store, key: str, now: datetime, message: str, *args) -> None:
    stamp = now.strftime("%Y-%m-%dT%H")
    if store.meta_get(key) == stamp:
        return
    store.meta_set(key, stamp)
    log.info(message, *args)


def _moment(value, now: datetime):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=now.tzinfo)
    return parsed.astimezone(now.tzinfo)


def _status_id(url: str) -> str:
    from ..x import x_urls
    return x_urls.status_id(url)


def _park(path: Path, folder: Path) -> None:
    if not path.is_file():
        return
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / path.name
    if dest.resolve() == path.resolve():
        return
    if dest.exists():
        dest.unlink()
    path.replace(dest)


def time_young(path: Path) -> bool:
    try:
        return path.stat().st_mtime > datetime.now().timestamp() - 2
    except OSError:
        return True


def new_claim() -> str:
    return uuid.uuid4().hex
