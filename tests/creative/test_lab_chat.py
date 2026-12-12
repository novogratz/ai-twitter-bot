"""The lab group's messages (src/creative/lab_chat.py)."""
import io
from pathlib import Path

from src.creative import lab_chat


def test_a_document_sent_in_the_group_is_kept_and_saved_for_the_agent(settings_override, monkeypatch):
    """2026-12-12, 17:44: Benoit sent Kaia's two guides as documents without a caption ("give it the whole file"); the
    poller kept only messages with text, so both were dropped and the offset moved past them for good."""
    settings_override(TELEGRAM_FACESWAP_TOKEN="1:abc")
    lab_chat.STATE.write({"chat": -100, "offset": 0, "inbox": [], "requests": [], "ideas": []})
    guide = {"file_id": "F1", "file_name": "guide replacing a person.md", "file_size": 12}
    big = {"file_id": "F2", "file_name": "clip.mp4", "file_size": 80_000_000}
    updates = [{"update_id": 1, "message": {"message_id": 1677, "chat": {"id": -100, "type": "group"},
                                            "from": {"first_name": "Benoit"}, "document": guide}},
               {"update_id": 2, "message": {"message_id": 1679, "chat": {"id": -100, "type": "group"},
                                            "from": {"first_name": "Benoit"}, "document": big}}]
    calls = []

    def call(method, fields=None, **k):
        calls.append(method)
        return updates if method == "getUpdates" else {"file_path": "documents/file_1.md"} if method == "getFile" else {}

    monkeypatch.setattr(lab_chat, "_call", call)
    monkeypatch.setattr(lab_chat.urllib.request, "urlopen", lambda url, timeout=60: io.BytesIO(b"# Guide\nRegenerate."))
    fresh = lab_chat.poll()
    assert [row["id"] for row in fresh] == [1677, 1679]
    saved = fresh[0]["file"]
    assert saved["name"] == "guide replacing a person.md" and Path(saved["path"]).read_bytes() == b"# Guide\nRegenerate."
    assert "path" not in fresh[1]["file"] and fresh[1]["file"]["file_id"] == "F2"   # too big: kept, never downloaded
    assert calls.count("getFile") == 1
    assert [row["id"] for row in lab_chat.STATE.read()["inbox"]] == [1677, 1679]
