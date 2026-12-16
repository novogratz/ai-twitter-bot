"""Start, stop and inspect the factory without touching the reply bot.

    bin/banger.sh status
    bin/banger.sh pause [reason]
    bin/banger.sh resume
    bin/banger.sh dry-run
"""
import argparse
from collections import Counter

from ..core import settings
from ..guards import active_hours
from . import paths
from .store import Store


def status(root=None) -> int:
    """Print whether the factory is on, paused, and what today holds. Never prints the chat URL."""
    base = paths.ensure(root)
    store = Store(base)
    chat = str(settings.get("BANGER_CHATGPT_CHAT") or "").strip()
    day = active_hours.now_local().date().isoformat()
    counts = Counter(row.get("status") or "" for row in store.for_day(day))
    reason = paths.paused_reason(base)
    print(f"enabled: {bool(settings.get('BANGER_FACTORY_ENABLED'))}")
    print(f"paused: {reason or 'no'}")
    print(f"imported_day: {store.meta_get('imported_day') or 'none'}")
    print("today: " + (", ".join(f"{name} {count}" for name, count in sorted(counts.items())) or "none"))
    print("chat: " + ("set" if chat.startswith("https://chatgpt.com/") else "not set"))
    print(f"root: {base}")
    return 0


def pause(reason: str, root=None) -> int:
    base = paths.ensure(root)
    paths.pause(base, reason)
    print(f"paused: {reason}")
    return 0


def resume(root=None) -> int:
    base = paths.ensure(root)
    print("resumed" if paths.resume(base) else "was not paused")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="banger")
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("status")
    paused = commands.add_parser("pause")
    paused.add_argument("reason", nargs="?", default="paused by the operator")
    commands.add_parser("resume")
    commands.add_parser("dry-run")
    args = parser.parse_args(argv)
    if args.cmd == "status":
        return status()
    if args.cmd == "pause":
        return pause(args.reason)
    if args.cmd == "resume":
        return resume()
    from .dry_run import run
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
