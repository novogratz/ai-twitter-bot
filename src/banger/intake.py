"""Unpack one ZIP. A bad queue never becomes a post, and a crash can retry the same ZIP."""
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

from ..core.logger import log
from . import media, schedule
from .manifest import parse_queue
from .paths import ensure

_HELD = {"imported", "repairing", "ready", "publishing", "published", "uncertain"}
_DONE = {"accepted", "rejected", "failed"}


def import_zip(path: Path, root: Path, policy, store, *, today, now: datetime,
               grace_minutes: int, min_gap_minutes: int) -> dict:
    """Import `path` once. Returns a status dict. Does not post."""
    path = Path(path)
    root = ensure(root)
    if not path.is_file():
        return {"status": "missing", "detail": "zip missing"}
    digest = media.sha256(path)
    known = store.zip_row(digest)
    if known and known.get("status") in _DONE:
        return {"status": "already", "detail": known.get("status") or "", "day": known.get("day") or ""}
    if not zipfile.is_zipfile(path):
        _park(path, root / "failed")
        store.remember_zip(digest, path.name, today.isoformat(), "failed", "not a zip")
        return {"status": "failed", "detail": "not a zip"}
    try:
        with zipfile.ZipFile(path) as archive:
            mp4s, queue_info = _members(archive)
            if queue_info is None:
                store.remember_zip(digest, path.name, today.isoformat(), "rejected", "no queue.json")
                _park(path, root / "failed")
                return {"status": "rejected", "detail": "no queue.json"}
            raw = archive.read(queue_info)
            posts, skipped, error = parse_queue(raw, today=today, policy=policy, filenames=set(mp4s))
            if error:
                store.remember_zip(digest, path.name, today.isoformat(), "rejected", error)
                _park(path, root / "failed")
                log.info("[BANGER] Queue rejected (%s): %s", error, path.name)
                return {"status": "rejected", "detail": error, "skipped": skipped}
            taken = _taken(store, today, now)
            # parse_queue stores the manifest time as scheduled_at. place() reads when.
            items = [{
                "id": post["id"], "when": post.get("scheduled_at"),
                "priority": post["priority"], "seq": post["seq"],
            } for post in posts]
            placed = schedule.place(
                items, now=now, day=today, slots=policy.slots,
                window_start=policy.window_start, window_end=policy.window_end,
                grace_minutes=grace_minutes, min_gap_minutes=min_gap_minutes, taken=taken)
            by_id = {post["id"]: post for post in posts}
            imported = 0
            for ident, moment, reason in placed:
                if store.get(ident):
                    continue
                post = by_id[ident]
                info = mp4s[post["filename"]]
                dest = root / "processing" / f"{ident}.mp4"
                _extract(archive, info, dest)
                digest_file = media.sha256(dest)
                status = "imported" if moment and not reason else "skipped"
                row = {
                    "id": ident, "day": today.isoformat(), "filename": post["filename"],
                    "path": str(dest), "caption": post["caption"], "creator": post["creator"],
                    "source_url": post["source_url"], "original_post_id": post["original_post_id"],
                    "duration": post["duration"], "width": post["width"], "height": post["height"],
                    "fps": post["fps"], "x_check": post["x_check"], "sha256": digest_file,
                    "scheduled_at": moment.isoformat() if moment else "",
                    "status": status, "error": reason or "", "priority": post["priority"],
                }
                if not store.insert_video(row):
                    continue
                imported += 1
                stored = store.get(ident)
                if stored and stored.get("status") == "skipped":
                    _park(dest, root / "failed")
            for ident, reason in skipped:
                store.insert_video({
                    "id": ident, "day": today.isoformat(), "filename": "", "status": "skipped",
                    "error": reason, "caption": "", "creator": "",
                })
    except zipfile.BadZipFile:
        store.remember_zip(digest, path.name, today.isoformat(), "failed", "unreadable zip")
        _park(path, root / "failed")
        return {"status": "failed", "detail": "unreadable zip"}
    store.remember_zip(digest, path.name, today.isoformat(), "accepted", "")
    _park(path, root / "published")
    log.info("[BANGER] Imported %s video(s) from %s", imported, path.name)
    return {"status": "accepted", "detail": "", "day": today.isoformat(), "imported": imported, "skipped": skipped}


def _members(archive: zipfile.ZipFile):
    mp4s = {}
    queue = None
    for info in archive.infolist():
        if info.is_dir():
            continue
        name = info.filename.replace("\\", "/")
        parts = [part for part in name.split("/") if part and part != "."]
        if not parts or any(part == ".." for part in parts) or name.startswith("/"):
            continue
        if len(parts) > 2:
            continue
        base = parts[-1]
        if base.lower() == "queue.json" and queue is None:
            queue = info
        elif base.lower().endswith(".mp4") and base not in mp4s:
            mp4s[base] = info
    return mp4s, queue


def _extract(archive: zipfile.ZipFile, info: zipfile.ZipInfo, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    temporary = dest.with_suffix(dest.suffix + ".part")
    with archive.open(info) as source, temporary.open("wb") as target:
        shutil.copyfileobj(source, target)
    temporary.replace(dest)


def _taken(store, today, now: datetime) -> list:
    taken = []
    for row in store.for_day(today.isoformat()):
        if row.get("status") not in _HELD or not row.get("scheduled_at"):
            continue
        try:
            moment = datetime.fromisoformat(row["scheduled_at"])
        except ValueError:
            continue
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=now.tzinfo)
        taken.append(moment.astimezone(now.tzinfo))
    return taken


def _park(path: Path, folder: Path) -> None:
    if not path.is_file():
        return
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / path.name
    if dest.exists():
        dest = folder / f"{path.stem}-{media.sha256(path)[:8]}{path.suffix}"
    shutil.move(str(path), str(dest))
