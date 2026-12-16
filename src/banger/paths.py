"""Factory directories. The operator named ~/BangerFactory; the files are large and stay outside the repo."""
from pathlib import Path

from ..core import settings

FOLDERS = ("inbox", "processing", "ready", "published", "failed", "logs")
PAUSE_NAME = "PAUSED"


def factory_root() -> Path:
    configured = str(settings.get("BANGER_FACTORY_ROOT") or "").strip()
    return Path(configured).expanduser() if configured else Path.home() / "BangerFactory"


def ensure(root: Path | None = None) -> Path:
    base = Path(root) if root is not None else factory_root()
    for name in FOLDERS:
        (base / name).mkdir(parents=True, exist_ok=True)
    return base


def pause_file(root: Path) -> Path:
    return Path(root) / PAUSE_NAME


def paused_reason(root: Path) -> str:
    path = pause_file(root)
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8").strip() or "paused"


def pause(root: Path, reason: str) -> None:
    ensure(root)
    pause_file(root).write_text(reason.strip() + "\n", encoding="utf-8")


def resume(root: Path) -> bool:
    path = pause_file(root)
    if not path.is_file():
        return False
    path.unlink()
    return True
