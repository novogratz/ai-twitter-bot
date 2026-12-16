"""Publishing claims one video, and an uncertain upload is checked before it is tried again."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from src.banger import paths
from src.banger.job import _reconcile
from src.banger.store import Store
from src.video.security import AccessError
from src.x.confirmed_write import WriteOutcome, _admit
from src.x.twitter_client import post_banger

CAPTION = "Northline shows Elon Musk parking the rocket, and it is an AI parody."
WHEN = datetime(2026, 12, 14, 11, 0, tzinfo=ZoneInfo("America/Toronto"))


def _row(video, video_id="clip-1", **extra):
    row = {
        "id": video_id, "day": "2026-12-14", "filename": f"{video_id}.mp4", "path": str(video),
        "caption": CAPTION, "creator": "Northline", "status": "ready",
        "source_url": f"https://example.com/{video_id}", "original_post_id": video_id,
        "sha256": video_id * 8, "scheduled_at": WHEN.isoformat(),
    }
    row.update(extra)
    return row


class _Composer:
    def __init__(self, path, caption, cfg, *, check=lambda: None):
        self.mode = _Composer.mode
        self.closed = False
        check()

    def prepare(self, *, studio=False):
        if self.mode == "access":
            raise AccessError("composer did not open")

    def ready(self, *, check=True):
        return True

    def click_post(self):
        return True

    def close(self):
        self.closed = True


def _wire(monkeypatch, mode, receipt=""):
    _Composer.mode = mode
    monkeypatch.setattr("src.x.safari_video.Composer", _Composer)
    monkeypatch.setattr("src.x.twitter_client.time.sleep", lambda *_: None)
    monkeypatch.setattr("src.x.safari.close_front_tab", lambda *a, **k: None)
    monkeypatch.setattr(
        "src.x.twitter_client._banger_warning",
        lambda: "X account access warning" if mode == "warning" else "")
    monkeypatch.setattr("src.x.twitter_client._studio_receipt", lambda *a, **k: receipt)


def test_a_missing_file_fails_without_counting_as_a_publish_failure(tmp_path, monkeypatch, settings_override):
    settings_override(BANGER_FACTORY_ENABLED=True, REPLY_INVITED_ONLY=True, DRY_RUN=False)
    _wire(monkeypatch, "access")
    store = Store(tmp_path)
    store.insert_video(_row(tmp_path / "missing.mp4"))
    outcome = post_banger(store, tmp_path, store.get("clip-1"), WHEN)
    stored = store.get("clip-1")
    assert outcome is WriteOutcome.REFUSED
    assert stored["status"] == "failed" and stored["error"] == "file missing"
    assert store.count_events("publish_failed", "2026-12-14") == 0
    assert paths.paused_reason(tmp_path) == ""


def test_one_composer_failure_returns_the_video_and_three_pause(tmp_path, monkeypatch, settings_override):
    settings_override(BANGER_FACTORY_ENABLED=True, REPLY_INVITED_ONLY=True, DRY_RUN=False)
    _wire(monkeypatch, "access")
    video = tmp_path / "clip-1.mp4"
    video.write_bytes(b"mp4")
    store = Store(tmp_path)
    store.insert_video(_row(video))
    assert post_banger(store, tmp_path, store.get("clip-1"), WHEN) is WriteOutcome.FAILED
    once = store.get("clip-1")
    assert once["status"] == "ready" and once["claim_token"] == ""
    assert store.count_events("publish_failed", "2026-12-14") == 1
    assert paths.paused_reason(tmp_path) == ""
    post_banger(store, tmp_path, store.get("clip-1"), WHEN)
    assert post_banger(store, tmp_path, store.get("clip-1"), WHEN) is WriteOutcome.FAILED
    assert store.count_events("publish_failed", "2026-12-14") == 3
    assert store.get("clip-1")["status"] == "ready"
    assert "repeated" in paths.paused_reason(tmp_path)


def test_an_uncertain_upload_is_held_and_not_paused(tmp_path, monkeypatch, settings_override):
    settings_override(BANGER_FACTORY_ENABLED=True, REPLY_INVITED_ONLY=True, DRY_RUN=False)
    _wire(monkeypatch, "send", receipt="")
    video = tmp_path / "clip-1.mp4"
    video.write_bytes(b"mp4")
    store = Store(tmp_path)
    store.insert_video(_row(video))
    assert post_banger(store, tmp_path, store.get("clip-1"), WHEN) is WriteOutcome.UNCONFIRMED
    stored = store.get("clip-1")
    assert stored["status"] == "uncertain"
    assert stored["retry_count"] == 0 and stored["claim_token"]
    assert stored["error"] == "upload was uncertain"
    assert paths.paused_reason(tmp_path) == ""
    assert store.count_events("publish_failed", "2026-12-14") == 0


def test_an_account_warning_pauses_without_counting_a_failure(tmp_path, monkeypatch, settings_override):
    settings_override(BANGER_FACTORY_ENABLED=True, REPLY_INVITED_ONLY=True, DRY_RUN=False)
    _wire(monkeypatch, "warning")
    video = tmp_path / "clip-1.mp4"
    video.write_bytes(b"mp4")
    store = Store(tmp_path)
    store.insert_video(_row(video))
    assert post_banger(store, tmp_path, store.get("clip-1"), WHEN) is WriteOutcome.REFUSED
    stored = store.get("clip-1")
    assert stored["status"] == "ready" and stored["claim_token"] == ""
    assert "warning" in paths.paused_reason(tmp_path).casefold()
    assert store.count_events("publish_failed", "2026-12-14") == 0


def test_the_write_gate_admits_a_factory_video_only_when_the_factory_is_on(settings_override):
    settings_override(REPLY_INVITED_ONLY=True, BANGER_FACTORY_ENABLED=False, REPLY_REVIEW_ONLY=False)
    assert _admit("BANGER", WriteOutcome, lambda: "post", lambda: [], ()) is WriteOutcome.REFUSED
    settings_override(BANGER_FACTORY_ENABLED=True)
    assert _admit("BANGER", WriteOutcome, lambda: "post", lambda: [], ()) is None
    settings_override(REPLY_REVIEW_ONLY=True)
    assert _admit("BANGER", WriteOutcome, lambda: "post", lambda: [], ()) is WriteOutcome.REFUSED


def test_a_factory_post_is_outside_the_eight_post_ceiling(memory_ledger):
    from src.guards import action_guard
    action_guard.record(action_guard.BANGER, "clip-1")
    action_guard.record(action_guard.POST, "post-1")
    assert action_guard.count_today(action_guard.BANGER) == 1
    assert action_guard.profile_count_today() == 1


def _uncertain(store, video_id, *, retry):
    store.insert_video(_row(store.root / f"{video_id}.mp4", video_id, status="uncertain", retry_count=retry))
    store.update(video_id, claim_token="held", updated_at=(WHEN - timedelta(minutes=5)).isoformat())


def test_a_missed_receipt_is_confirmed_and_a_second_miss_pauses(tmp_path, monkeypatch, memory_ledger):
    monkeypatch.setattr("src.guards.content_guard.note_posted", lambda text: None)
    monkeypatch.setattr("src.x.twitter_client._record_posted", lambda text: None)
    monkeypatch.setattr("src.x.twitter_client._register_own_original", lambda url: None)
    store = Store(tmp_path)
    _uncertain(store, "found-one", retry=0)
    monkeypatch.setattr(
        "src.x.twitter_client.banger_receipt",
        lambda caption, since: ("found", "https://x.com/i/status/2129000000000000001"))
    _reconcile(store, tmp_path, WHEN)
    found = store.get("found-one")
    assert found["status"] == "published" and found["x_post_id"]
    assert paths.paused_reason(tmp_path) == ""

    calls = {"n": 0}

    def absent(caption, since):
        calls["n"] += 1
        return "absent", ""

    monkeypatch.setattr("src.x.twitter_client.banger_receipt", absent)
    _uncertain(store, "retry-one", retry=0)
    _reconcile(store, tmp_path, WHEN)
    assert store.get("retry-one")["status"] == "ready"
    assert store.get("retry-one")["retry_count"] == 1
    assert paths.paused_reason(tmp_path) == ""

    store.update("retry-one", status="uncertain", retry_count=1, claim_token="held")
    _reconcile(store, tmp_path, WHEN)
    assert store.get("retry-one")["status"] == "uncertain"
    assert "uncertain" in paths.paused_reason(tmp_path)

    store.update("retry-one", status="skipped")
    _uncertain(store, "unread", retry=0)
    monkeypatch.setattr("src.x.twitter_client.banger_receipt", lambda caption, since: ("unreadable", ""))
    # Reconcile runs on the next cycle only while publishing is not paused.
    paths.resume(tmp_path)
    _reconcile(store, tmp_path, WHEN)
    assert store.get("unread")["status"] == "uncertain"
    assert paths.paused_reason(tmp_path) == ""
    assert calls["n"] == 2
