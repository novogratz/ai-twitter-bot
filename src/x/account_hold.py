"""X asked the account to log in or confirm who it is: the bot stops touching X until the Operator restarts it.

2026-12-16, Benoit: "we got flag as a bot i received the notification on my phone ... to authenticate again". Only the
address of X's own pages counts, never the text of a post. Nothing here answers X's check: the Operator does, by hand,
and starts the bot again."""
import re
import threading

from ..core.logger import log

_CHECK = re.compile(r"^https://(?:www\.|mobile\.)?(?:x|twitter)\.com/(?:account/access|i/flow/login|login|logout|account/login_challenge)\b", re.I)
_lock = threading.Lock()
_held = {"why": ""}


def held() -> str:
    return _held["why"]


def look() -> str:
    """Read the addresses of Safari's tabs; hold the bot when one is X's login or account check."""
    from . import safari
    if _held["why"]:
        return _held["why"]
    for _, url, _current in safari._front_tabs():
        if _CHECK.match(url or ""):
            with _lock:
                _held["why"] = url.split("?", 1)[0]
            log.error("[ACCOUNT] X asks to log in or verify the account (%s). Everything on X stops until it is done "
                      "by hand and the bot is started again.", _held["why"])
            break
    return _held["why"]


def reset() -> None:
    with _lock:
        _held["why"] = ""
