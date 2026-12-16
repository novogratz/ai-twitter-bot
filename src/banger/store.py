"""SQLite memory of every video the factory has seen. One lock around writes, never around ffmpeg or Safari."""
import fcntl
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS videos (
    id TEXT PRIMARY KEY,
    day TEXT NOT NULL,
    filename TEXT NOT NULL DEFAULT '',
    path TEXT NOT NULL DEFAULT '',
    caption TEXT NOT NULL DEFAULT '',
    creator TEXT NOT NULL DEFAULT '',
    source_url TEXT NOT NULL DEFAULT '',
    original_post_id TEXT NOT NULL DEFAULT '',
    duration REAL,
    width INTEGER,
    height INTEGER,
    fps REAL,
    x_check TEXT NOT NULL DEFAULT '',
    sha256 TEXT NOT NULL DEFAULT '',
    fingerprint TEXT NOT NULL DEFAULT '',
    scheduled_at TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL,
    x_post_id TEXT NOT NULL DEFAULT '',
    x_url TEXT NOT NULL DEFAULT '',
    published_at TEXT NOT NULL DEFAULT '',
    retry_count INTEGER NOT NULL DEFAULT 0,
    error TEXT NOT NULL DEFAULT '',
    priority INTEGER NOT NULL DEFAULT 0,
    claim_token TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS files (
    sha256 TEXT PRIMARY KEY,
    video_id TEXT NOT NULL,
    source_url TEXT NOT NULL DEFAULT '',
    original_post_id TEXT NOT NULL DEFAULT '',
    fingerprint TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS zips (
    sha256 TEXT PRIMARY KEY,
    name TEXT NOT NULL DEFAULT '',
    day TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT '',
    at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    at TEXT NOT NULL,
    video_id TEXT NOT NULL DEFAULT '',
    kind TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS videos_status ON videos(status);
CREATE INDEX IF NOT EXISTS videos_day ON videos(day);
"""

FINGERPRINT_BITS = 256
FINGERPRINT_DISTANCE = 20
_VIDEO_FIELDS = {
    "day", "filename", "path", "caption", "creator", "source_url", "original_post_id",
    "duration", "width", "height", "fps", "x_check", "sha256", "fingerprint", "scheduled_at",
    "status", "x_post_id", "x_url", "published_at", "retry_count", "error", "priority",
    "claim_token", "updated_at",
}


def hamming(left: str, right: str) -> int:
    """Bits that differ. A different length is not a match."""
    if not left or not right or len(left) != len(right):
        return FINGERPRINT_BITS + 1
    try:
        return (int(left, 16) ^ int(right, 16)).bit_count()
    except ValueError:
        return FINGERPRINT_BITS + 1


class Store:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.path = self.root / "state.db"
        self.lock_path = self.root / "state.lock"

    @contextmanager
    def locked(self):
        self.root.mkdir(parents=True, exist_ok=True)
        handle = open(self.lock_path, "a+")
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        conn = sqlite3.connect(self.path, timeout=30)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.executescript(SCHEMA)
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.commit()
        except Exception:
            try:
                conn.rollback()
            except sqlite3.Error:
                pass
            raise
        finally:
            conn.close()
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
            handle.close()

    def meta_get(self, key: str) -> str:
        with self.locked() as conn:
            row = conn.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
            return row["value"] if row else ""

    def meta_set(self, key: str, value: str) -> None:
        with self.locked() as conn:
            conn.execute("INSERT INTO meta(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                         (key, value))

    def event(self, kind: str, detail: str = "", video_id: str = "", at: str = "") -> None:
        with self.locked() as conn:
            conn.execute("INSERT INTO events(at, video_id, kind, detail) VALUES(?, ?, ?, ?)",
                         (at or datetime.now().astimezone().isoformat(), video_id, kind, detail[:500]))

    def count_events(self, kind: str, day: str) -> int:
        with self.locked() as conn:
            row = conn.execute("SELECT COUNT(*) AS n FROM events WHERE kind=? AND at LIKE ?",
                               (kind, day + "%")).fetchone()
            return int(row["n"])

    def zip_status(self, digest: str) -> str:
        with self.locked() as conn:
            row = conn.execute("SELECT status FROM zips WHERE sha256=?", (digest,)).fetchone()
            return row["status"] if row else ""

    def remember_zip(self, digest: str, name: str, day: str, status: str, detail: str = "") -> None:
        with self.locked() as conn:
            conn.execute(
                "INSERT INTO zips(sha256, name, day, status, detail, at) VALUES(?, ?, ?, ?, ?, ?)"
                " ON CONFLICT(sha256) DO UPDATE SET status=excluded.status, detail=excluded.detail, at=excluded.at",
                (digest, name, day, status, detail[:500], datetime.now().astimezone().isoformat()))

    def duplicate_reason(self, *, sha256: str = "", source_url: str = "", original_post_id: str = "",
                         fingerprint: str = "", except_id: str = "") -> str:
        with self.locked() as conn:
            return _duplicate(conn, sha256=sha256, source_url=source_url,
                              original_post_id=original_post_id, fingerprint=fingerprint, except_id=except_id)

    def insert_video(self, row: dict) -> bool:
        """Insert one video. False when its id is already stored (a restarted import)."""
        with self.locked() as conn:
            if conn.execute("SELECT 1 FROM videos WHERE id=?", (row["id"],)).fetchone():
                return False
            why = _duplicate(conn, sha256=row.get("sha256", ""), source_url=row.get("source_url", ""),
                             original_post_id=row.get("original_post_id", ""), fingerprint=row.get("fingerprint", ""),
                             except_id=row["id"])
            if why and row.get("status") != "skipped":
                row = {**row, "status": "skipped", "error": why}
            now = row.get("updated_at") or datetime.now().astimezone().isoformat()
            conn.execute(
                """INSERT INTO videos(id, day, filename, path, caption, creator, source_url, original_post_id,
                   duration, width, height, fps, x_check, sha256, fingerprint, scheduled_at, status,
                   retry_count, error, priority, updated_at)
                   VALUES(:id, :day, :filename, :path, :caption, :creator, :source_url, :original_post_id,
                   :duration, :width, :height, :fps, :x_check, :sha256, :fingerprint, :scheduled_at, :status,
                   :retry_count, :error, :priority, :updated_at)""",
                {**_blank(row), "updated_at": now})
            if row.get("sha256"):
                conn.execute(
                    "INSERT OR IGNORE INTO files(sha256, video_id, source_url, original_post_id, fingerprint) VALUES(?, ?, ?, ?, ?)",
                    (row["sha256"], row["id"], row.get("source_url", ""), row.get("original_post_id", ""),
                     row.get("fingerprint", "")))
            conn.execute("INSERT INTO events(at, video_id, kind, detail) VALUES(?, ?, ?, ?)",
                         (now, row["id"], "import", row.get("status", "")))
            return True

    def get(self, video_id: str) -> dict | None:
        with self.locked() as conn:
            row = conn.execute("SELECT * FROM videos WHERE id=?", (video_id,)).fetchone()
            return dict(row) if row else None

    def for_day(self, day: str) -> list[dict]:
        with self.locked() as conn:
            return [dict(row) for row in conn.execute(
                "SELECT * FROM videos WHERE day=? ORDER BY scheduled_at, priority, id", (day,))]

    def one(self, status: str) -> dict | None:
        with self.locked() as conn:
            row = conn.execute(
                "SELECT * FROM videos WHERE status=? ORDER BY scheduled_at, priority, id LIMIT 1", (status,)).fetchone()
            return dict(row) if row else None

    def has_status(self, *statuses: str) -> bool:
        with self.locked() as conn:
            marks = ",".join("?" for _ in statuses)
            row = conn.execute(f"SELECT 1 FROM videos WHERE status IN ({marks}) LIMIT 1", statuses).fetchone()
            return row is not None

    def count_status(self, day: str, *statuses: str) -> int:
        with self.locked() as conn:
            marks = ",".join("?" for _ in statuses)
            row = conn.execute(
                f"SELECT COUNT(*) AS n FROM videos WHERE day=? AND status IN ({marks})", (day, *statuses)).fetchone()
            return int(row["n"])

    def last_published_at(self) -> str:
        with self.locked() as conn:
            row = conn.execute(
                "SELECT published_at FROM videos WHERE status='published' AND published_at!='' ORDER BY published_at DESC LIMIT 1"
            ).fetchone()
            return row["published_at"] if row else ""

    def claim(self, video_id: str, token: str, at: str) -> bool:
        with self.locked() as conn:
            busy = conn.execute(
                "SELECT 1 FROM videos WHERE status IN ('publishing', 'uncertain') AND id!=?", (video_id,)).fetchone()
            if busy:
                return False
            cur = conn.execute(
                "UPDATE videos SET status='publishing', claim_token=?, updated_at=? WHERE id=? AND status='ready'",
                (token, at, video_id))
            return cur.rowcount == 1

    def update(self, video_id: str, **fields) -> None:
        if not fields:
            return
        unknown = set(fields) - _VIDEO_FIELDS
        if unknown:
            raise ValueError(f"unknown video field: {sorted(unknown)}")
        fields["updated_at"] = fields.get("updated_at") or datetime.now().astimezone().isoformat()
        keys = [key for key in fields if key != "id"]
        assignments = ", ".join(f"{key}=?" for key in keys)
        with self.locked() as conn:
            conn.execute(f"UPDATE videos SET {assignments} WHERE id=?", (*[fields[key] for key in keys], video_id))

    def set_media(self, video_id: str, **fields) -> None:
        self.update(video_id, **fields)
        with self.locked() as conn:
            row = conn.execute(
                "SELECT sha256, source_url, original_post_id, fingerprint FROM videos WHERE id=?", (video_id,)).fetchone()
            if not row or not row["sha256"]:
                return
            conn.execute(
                """INSERT INTO files(sha256, video_id, source_url, original_post_id, fingerprint)
                   VALUES(?, ?, ?, ?, ?)
                   ON CONFLICT(sha256) DO UPDATE SET fingerprint=excluded.fingerprint, video_id=excluded.video_id""",
                (row["sha256"], video_id, row["source_url"], row["original_post_id"], row["fingerprint"]))

    def zip_row(self, digest: str) -> dict | None:
        with self.locked() as conn:
            row = conn.execute("SELECT * FROM zips WHERE sha256=?", (digest,)).fetchone()
            return dict(row) if row else None

    def ignored_attachments(self) -> list[dict]:
        raw = self.meta_get("ignored_attachments") or "[]"
        try:
            value = json.loads(raw)
        except ValueError:
            return []
        return value if isinstance(value, list) else []

    def remember_attachment(self, name: str, href: str = "") -> None:
        items = self.ignored_attachments()
        items.append({"name": name, "href": href})
        self.meta_set("ignored_attachments", json.dumps(items[-50:]))


def _blank(row: dict) -> dict:
    base = {
        "filename": "", "path": "", "caption": "", "creator": "", "source_url": "", "original_post_id": "",
        "duration": None, "width": None, "height": None, "fps": None, "x_check": "", "sha256": "",
        "fingerprint": "", "scheduled_at": "", "retry_count": 0, "error": "", "priority": 0,
    }
    base.update(row)
    return base


def _duplicate(conn, *, sha256: str, source_url: str, original_post_id: str, fingerprint: str,
               except_id: str = "") -> str:
    if sha256:
        row = conn.execute("SELECT video_id FROM files WHERE sha256=?", (sha256,)).fetchone()
        if row and row["video_id"] != except_id:
            return "duplicate file"
    if source_url:
        row = conn.execute(
            "SELECT video_id FROM files WHERE source_url=? AND source_url!=''", (source_url,)).fetchone()
        if row and row["video_id"] != except_id:
            return "duplicate source"
    if original_post_id:
        row = conn.execute(
            "SELECT video_id FROM files WHERE original_post_id=? AND original_post_id!=''",
            (original_post_id,)).fetchone()
        if row and row["video_id"] != except_id:
            return "duplicate source post"
    if fingerprint:
        for row in conn.execute("SELECT video_id, fingerprint FROM files WHERE fingerprint!=''"):
            if row["video_id"] == except_id:
                continue
            if hamming(fingerprint, row["fingerprint"]) <= FINGERPRINT_DISTANCE:
                return "duplicate footage"
    return ""
