"""A ZIP is unpacked only under the factory folder, and a manifest time that still fits is kept."""
import json
import zipfile
from datetime import datetime
from zoneinfo import ZoneInfo

from src.banger.intake import import_zip
from src.banger.policy import load_policy
from src.banger.store import Store

CAPTION = "Northline shows Elon Musk parking the rocket, and it is an AI parody."


def _post(video_id, filename, when):
    return {
        "id": video_id,
        "scheduled_at": when.isoformat(),
        "filename": filename,
        "caption": CAPTION,
        "creator": "Northline",
        "source_url": f"https://example.com/{video_id}",
        "original_post_id": video_id,
        "duration": 1,
        "width": 1920,
        "height": 1080,
        "fps": 60,
        "x_check": {"on_x": False},
    }


def test_a_path_in_the_zip_cannot_escape_and_a_fitting_time_is_kept(tmp_path):
    zone = ZoneInfo("America/Toronto")
    now = datetime(2026, 12, 14, 10, 0, tzinfo=zone)
    today = now.date()
    root = tmp_path / "factory"
    archive = tmp_path / "morning.zip"
    afternoon = datetime(2026, 12, 14, 15, 0, tzinfo=zone)
    morning = datetime(2026, 12, 14, 7, 0, tzinfo=zone)
    queue = {
        "date": today.isoformat(),
        "timezone": "America/Toronto",
        "posts": [
            _post("afternoon", "afternoon.mp4", afternoon),
            _post("morning", "morning.mp4", morning),
        ],
    }
    with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr(zipfile.ZipInfo("../outside.mp4"), b"evil-bytes")
        handle.writestr(zipfile.ZipInfo("/tmp/absolute.mp4"), b"evil-bytes")
        handle.writestr("afternoon.mp4", b"afternoon-bytes")
        handle.writestr("morning.mp4", b"morning-bytes")
        handle.writestr("queue.json", json.dumps(queue))
    result = import_zip(
        archive, root, load_policy(), Store(root), today=today, now=now,
        grace_minutes=15, min_gap_minutes=20)
    assert result["status"] == "accepted"
    assert result["imported"] == 2
    assert not (tmp_path / "outside.mp4").exists()
    assert not (root / "outside.mp4").exists()
    escaped = [path for path in tmp_path.rglob("*.mp4") if path.read_bytes() == b"evil-bytes"]
    assert escaped == []
    store = Store(root)
    kept = store.get("afternoon")
    moved = store.get("morning")
    assert kept["status"] == "imported"
    assert datetime.fromisoformat(kept["scheduled_at"]) == afternoon
    assert (root / "processing" / "afternoon.mp4").read_bytes() == b"afternoon-bytes"
    assert moved["status"] == "imported"
    assert (datetime.fromisoformat(moved["scheduled_at"]).hour,
            datetime.fromisoformat(moved["scheduled_at"]).minute) == (11, 0)
