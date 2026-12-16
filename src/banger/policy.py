"""The Account's banger.toml: cast, slots, and the words a caption must already contain."""
import tomllib
from dataclasses import dataclass
from datetime import time
from pathlib import Path


@dataclass(frozen=True)
class Person:
    name: str
    aliases: tuple[str, ...]
    priority: int


@dataclass(frozen=True)
class Policy:
    timezone: str = "America/Toronto"
    task_name: str = ""
    task_id: str = ""
    slots: tuple[time, ...] = ()
    window_start: time = time(7, 0)
    window_end: time = time(19, 0)
    publish_until: time = time(19, 30)
    intake_start: time = time(6, 0)
    report_at: time = time(19, 30)
    disclosures: tuple[str, ...] = ()
    blocked_creators: tuple[str, ...] = ()
    cast: tuple[Person, ...] = ()
    max_caption_chars: int = 500
    missing: bool = False


def _clock(value, fallback: time | None) -> time | None:
    text = str(value or "").strip()
    parts = text.split(":")
    if len(parts) != 2 or not all(part.isdigit() for part in parts):
        return fallback
    try:
        return time(int(parts[0]), int(parts[1]))
    except ValueError:
        return fallback


def load_policy(folder: Path | None = None) -> Policy:
    """Read banger.toml beside account.toml. A missing file publishes nothing."""
    if folder is None:
        from ..core import account
        folder = Path(account.current().folder)
    path = Path(folder) / "banger.toml"
    if not path.is_file():
        return Policy(missing=True)
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return Policy(missing=True)
    if not isinstance(data, dict):
        return Policy(missing=True)
    cast = []
    for index, row in enumerate(data.get("cast") or []):
        if not isinstance(row, dict) or not str(row.get("name") or "").strip():
            continue
        aliases = tuple(str(alias).strip() for alias in (row.get("aliases") or []) if str(alias).strip())
        name = str(row["name"]).strip()
        cast.append(Person(name, aliases or (name,), index))
    slots = tuple(parsed for item in (data.get("slots") or []) if (parsed := _clock(item, None)) is not None)
    return Policy(
        timezone=str(data.get("timezone") or "America/Toronto"),
        task_name=str(data.get("task_name") or ""),
        task_id=str(data.get("task_id") or ""),
        slots=slots,
        window_start=_clock(data.get("window_start"), time(7, 0)),
        window_end=_clock(data.get("window_end"), time(19, 0)),
        publish_until=_clock(data.get("publish_until"), time(19, 30)),
        intake_start=_clock(data.get("intake_start"), time(6, 0)),
        report_at=_clock(data.get("report_at"), time(19, 30)),
        disclosures=tuple(str(item).strip() for item in (data.get("disclosures") or []) if str(item).strip()),
        blocked_creators=tuple(str(item).strip() for item in (data.get("blocked_creators") or []) if str(item).strip()),
        cast=tuple(cast),
        max_caption_chars=_caption_cap(data.get("max_caption_chars")),
        missing=not cast,
    )


def _caption_cap(value) -> int:
    try:
        return int(value or 500)
    except (TypeError, ValueError):
        return 500
