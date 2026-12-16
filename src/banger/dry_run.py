"""Check the factory without Safari and without ~/BangerFactory. Nothing is posted."""
import json
import subprocess
import tempfile
import zipfile
from datetime import datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from ..core import config, settings
from . import media, schedule
from .intake import import_zip
from .policy import load_policy
from .rules import caption_problem
from .store import Store


def run(*, repair: bool = True) -> int:
    """Validate the cast, a sample queue, dedup and, when ffmpeg is installed, the picture.

    Uses a temporary folder. Does not open Safari and does not publish.
    """
    problems = []
    handle = config.BOT_HANDLE
    print(f"Account handle: {handle}")
    chat = str(settings.get("BANGER_CHATGPT_CHAT") or "").strip()
    print("ChatGPT conversation: " + ("set" if chat.startswith("https://chatgpt.com/") else "not set"))
    print("Safari was not opened. No post will be sent.")
    policy = load_policy()
    if policy.missing:
        print("No cast is configured, so nothing would be posted.")
        print("no post sent")
        return 1
    zone = ZoneInfo(policy.timezone or "America/Toronto")
    today = datetime.now(zone).date()
    ten = datetime.combine(today, time(10, 0), zone)
    items = [
        {"id": "seven", "when": datetime.combine(today, time(7, 0), zone), "priority": 2, "seq": 0},
        {"id": "eight", "when": datetime.combine(today, time(8, 20), zone), "priority": 1, "seq": 1},
        {"id": "nine", "when": datetime.combine(today, time(9, 40), zone), "priority": 0, "seq": 2},
    ]
    placed = dict((ident, moment) for ident, moment, _reason in schedule.place(
        items, now=ten, day=today, slots=policy.slots, window_start=policy.window_start,
        window_end=policy.window_end, grace_minutes=15, min_gap_minutes=20))
    nine = placed.get("nine")
    print(f"At 10:00 the 09:40 post moves to {nine.strftime('%H:%M') if nine else 'nowhere'}.")
    if nine is None or (nine.hour, nine.minute) != (11, 0):
        problems.append("a late queue did not keep the 11:00 slot for the highest priority")
    with tempfile.TemporaryDirectory(prefix="banger-dry-") as tmp:
        root = Path(tmp)
        store = Store(root)
        first = root / "one.bin"
        first.write_bytes(b"same-bytes")
        digest = media.sha256(first)
        store.insert_video({
            "id": "kept", "day": today.isoformat(), "filename": "one.mp4", "path": str(first),
            "caption": "kept", "creator": "kept", "sha256": digest, "status": "imported",
            "source_url": "https://example.com/kept", "original_post_id": "kept-1",
        })
        again = store.insert_video({
            "id": "copy", "day": today.isoformat(), "filename": "two.mp4", "path": str(first),
            "caption": "copy", "creator": "copy", "sha256": digest, "status": "imported",
            "source_url": "https://example.com/other", "original_post_id": "other-1",
        })
        stored = store.get("copy")
        if not again or not stored or stored.get("status") != "skipped":
            problems.append("a repeated file hash was imported as new")
        else:
            print("A repeated file hash is skipped.")
        if store.duplicate_reason(sha256=digest, except_id="kept"):
            problems.append("a video was treated as a duplicate of itself")
        else:
            print("A video is not a duplicate of itself.")
        person = policy.cast[0].name
        caption = f"Northline shows {person} parking the rocket, and it is an AI parody."
        why = caption_problem(caption, "Northline", policy)
        if why:
            problems.append(f"sample caption was refused ({why})")
        else:
            print("Sample caption keeps the creator and the AI disclosure.")
        binary = media.tool("ffmpeg")
        if not binary:
            problems.append("media QC was skipped: ffmpeg was not found")
            print("Media QC was skipped: ffmpeg was not found.")
        else:
            good = root / "good.mp4"
            bad = root / "bad.mp4"
            _lavfi(binary, good, "testsrc=size=1920x1080:rate=60", audio=True, seconds=1)
            _lavfi(binary, bad, "testsrc=size=320x240:rate=30", audio=False, seconds=1)
            passed, reason = _assess(good)
            if passed != "pass":
                problems.append(f"a 1920x1080 60 fps file did not pass ({reason})")
            else:
                print("1920x1080 at 60 fps passes.")
            failed, reason = _assess(bad)
            if failed == "pass":
                problems.append("a 320x240 file passed")
            else:
                print(f"320x240 is refused ({reason}).")
            args = " ".join(media.repair_args(bad, root / "out.mp4", 1920, 1080, has_audio=False))
            if "minterpolate" not in args or "drawtext" in args or "overlay" in args:
                problems.append("the repair command is not a plain scale and interpolation")
            else:
                print("Repair scales and interpolates. It does not draw a watermark.")
            if repair:
                source = root / "wide.mp4"
                _lavfi(binary, source, "testsrc=size=320x180:rate=24", audio=False, seconds=1)
                dest = root / "wide-60.mp4"
                error = media.repair(source, dest, 1920, 1080, has_audio=False, timeout=120)
                verdict, reason = _assess(dest) if not error and dest.is_file() else ("fail", error or "repair failed")
                if verdict != "pass":
                    problems.append(f"the short repair did not reach 60 fps ({reason})")
                else:
                    print("A 320x180 clip repairs to 1920x1080 at 60 fps.")
            if passed == "pass" and not why:
                _import_sample(root, store, policy, good, caption, today, ten)
    for problem in problems:
        print(f"Problem: {problem}")
    print("no post sent")
    return 1 if problems else 0


def _assess(path: Path) -> tuple[str, str]:
    facts = media.probe(path)
    decode = media.decode_errors(path) if facts else ""
    return media.assess(facts, decode)


def _lavfi(binary: str, dest: Path, source: str, *, audio: bool, seconds: float) -> None:
    command = [binary, "-y", "-f", "lavfi", "-i", source]
    if audio:
        command += ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-c:a", "aac"]
    else:
        command += ["-an"]
    command += ["-t", str(seconds), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(dest)]
    subprocess.run(command, check=True, capture_output=True, text=True, timeout=60)


def _import_sample(root: Path, store: Store, policy, video: Path, caption: str, today, now: datetime) -> None:
    queue = {
        "date": today.isoformat(),
        "timezone": policy.timezone,
        "posts": [{
            "id": "sample-1",
            "scheduled_at": (now + timedelta(hours=1)).isoformat(),
            "filename": "good.mp4",
            "caption": caption,
            "creator": "Northline",
            "source_url": "https://example.com/sample-1",
            "original_post_id": "sample-1",
            "duration": 1,
            "width": 1920,
            "height": 1080,
            "fps": 60,
            "x_check": {"on_x": False},
        }],
    }
    archive = root / "inbox-sample.zip"
    with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr("queue.json", json.dumps(queue))
        handle.write(video, "good.mp4")
    result = import_zip(archive, root, policy, store, today=today, now=now, grace_minutes=15, min_gap_minutes=20)
    print(f"Sample queue import: {result.get('status')} ({result.get('imported', 0)} video).")
