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


def test_a_photo_sent_in_the_group_is_saved_at_its_largest_size(settings_override, monkeypatch):
    """2026-12-13, 06:46: Benoit sent Trump's multi-view reference sheet as a photo with a caption; the caption was
    kept in the inbox and the picture was dropped."""
    settings_override(TELEGRAM_FACESWAP_TOKEN="1:abc")
    lab_chat.STATE.write({"chat": -100, "offset": 0, "inbox": [], "requests": [], "ideas": []})
    sizes = [{"file_id": "small", "width": 90, "height": 60, "file_size": 1_000},
             {"file_id": "large", "width": 1280, "height": 853, "file_size": 200_000},
             {"file_id": "medium", "width": 320, "height": 213, "file_size": 20_000}]
    updates = [{"update_id": 1, "message": {"message_id": 1806, "chat": {"id": -100, "type": "group"},
                                            "from": {"first_name": "Benoit"}, "photo": sizes,
                                            "caption": "Trump: multi-view reference sheet (all angles)."}}]
    asked = []

    def call(method, fields=None, **k):
        if method == "getFile":
            asked.append(fields["file_id"])
            return {"file_path": "photos/file_9.jpg"}
        return updates if method == "getUpdates" else {}

    monkeypatch.setattr(lab_chat, "_call", call)
    monkeypatch.setattr(lab_chat.urllib.request, "urlopen", lambda url, timeout=60: io.BytesIO(b"\xff\xd8sheet"))
    [row] = lab_chat.poll()
    assert row["text"] == "Trump: multi-view reference sheet (all angles)."
    assert asked == ["large"]
    assert Path(row["file"]["path"]).name == "1806-photo.jpg"
    assert Path(row["file"]["path"]).read_bytes() == b"\xff\xd8sheet"


def _channel(monkeypatch, settings_override, text, title="channel_post"):
    settings_override(TELEGRAM_FACESWAP_TOKEN="1:abc")
    lab_chat.STATE.write({"chat": -100, "offset": 0, "inbox": [], "requests": [], "ideas": []})
    post = {"message_id": 5, "chat": {"id": -100, "type": "channel"}, "text": text}
    monkeypatch.setattr(lab_chat, "_call", lambda method, fields=None, **k: [{"update_id": 1, title: post}]
                        if method == "getUpdates" else {})


def test_a_post_in_the_operators_private_channel_is_his_message(settings_override, monkeypatch):
    """2026-12-16: he writes in a channel, whose posts carry no sender; the bot read groups only and never answered."""
    _channel(monkeypatch, settings_override, "What are you doing")
    (row,) = lab_chat.poll()
    assert row["text"] == "What are you doing" and lab_chat.is_operator(row)
    assert lab_chat.STATE.read()["offset"] == 2


def test_pause_from_the_phone_stops_the_bot_and_a_sentence_does_not(settings_override, monkeypatch):
    from src.creative import faceswap
    stopped, said = [], []
    monkeypatch.setattr(faceswap, "_pause_for_operator", lambda: stopped.append(1))
    monkeypatch.setattr(faceswap, "_lab_answer", lambda message: "ok")
    monkeypatch.setattr(lab_chat, "say", lambda text: said.append(text) or True)
    for text, count in (("pause bot", 1), ("Stop", 2), ("please pause the bot now", 3), ("stop repeating people", 3)):
        _channel(monkeypatch, settings_override, text)
        faceswap.run_lab_chat_cycle()
        assert len(stopped) == count, text
    assert said == ["ok"]
