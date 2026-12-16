"""The factory database refuses a file, a source, or footage it already has."""
from src.banger.store import Store


def _row(video_id, **extra):
    row = {
        "id": video_id, "day": "2026-12-14", "filename": f"{video_id}.mp4", "path": f"/tmp/{video_id}.mp4",
        "caption": video_id, "creator": "Northline", "status": "imported",
        "source_url": f"https://example.com/{video_id}", "original_post_id": video_id,
        "sha256": video_id * 8, "fingerprint": "",
    }
    row.update(extra)
    return row


def test_a_hash_a_source_and_close_footage_are_duplicates_but_a_video_is_not_its_own(tmp_path):
    store = Store(tmp_path)
    fingerprint = "0" * 64
    close = "0" * 63 + "1"
    assert store.insert_video(_row("one", fingerprint=fingerprint))
    assert store.duplicate_reason(sha256="one" * 8, except_id="one") == ""
    assert store.duplicate_reason(sha256="one" * 8) == "duplicate file"
    assert store.duplicate_reason(source_url="https://example.com/one") == "duplicate source"
    assert store.duplicate_reason(original_post_id="one") == "duplicate source post"
    assert store.duplicate_reason(fingerprint=close) == "duplicate footage"
    assert store.duplicate_reason(fingerprint="") == ""
    assert store.insert_video(_row("two", sha256="one" * 8, source_url="https://example.com/two",
                                  original_post_id="two"))
    stored = store.get("two")
    assert stored["status"] == "skipped" and stored["error"] == "duplicate file"


def test_the_same_zip_is_remembered_and_a_second_claim_fails(tmp_path):
    store = Store(tmp_path)
    store.remember_zip("abc", "day.zip", "2026-12-14", "accepted")
    assert store.zip_row("abc")["status"] == "accepted"
    store.remember_zip("abc", "day.zip", "2026-12-14", "accepted")
    assert store.insert_video(_row("ready-one", status="ready"))
    assert store.insert_video(_row("ready-two", status="ready", sha256="b" * 64,
                                  source_url="https://example.com/ready-two", original_post_id="ready-two"))
    assert store.claim("ready-one", "token", "2026-12-14T11:00:00-05:00")
    assert not store.claim("ready-two", "other", "2026-12-14T11:01:00-05:00")
    assert store.get("ready-one")["status"] == "publishing"


def test_a_rejected_download_is_ignored_by_the_page_control_that_saved_it(tmp_path):
    from src.banger.chatgpt import ignore_downloaded, note_download
    store = Store(tmp_path)
    note_download(store, "morning.zip", "https://chatgpt.com/file.zip", "morning-2.zip")
    ignore_downloaded(store, "morning-2.zip")
    ignored = store.ignored_attachments()
    assert ignored[-1]["name"] == "morning.zip"
    assert ignored[-1]["href"] == "https://chatgpt.com/file.zip"
