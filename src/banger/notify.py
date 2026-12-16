"""Interrupt only for a real problem. A normal post is a line in the daily report, not a message."""
from datetime import datetime
from pathlib import Path

from ..core.logger import log


def alert(store, root: Path, kind: str, text: str, *, day: str) -> bool:
    """One notice per kind per day. False when that notice was already sent."""
    key = f"alert:{kind}:{day}"
    if store.meta_get(key):
        return False
    store.meta_set(key, "1")
    path = Path(root) / "logs" / "alerts.log"
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"{stamp} {kind}: {text}\n")
    log.warning("[BANGER] %s", text)
    try:
        from ..creative import lab_chat
        if lab_chat.enabled():
            lab_chat.say(f"Banger Factory: {text}")
    except Exception:
        log.info("[BANGER] The alert could not be sent on Telegram")
    return True
