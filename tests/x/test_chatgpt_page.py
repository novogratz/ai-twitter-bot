"""ChatGPT draws the opening still of a Grok Imagine clip in its own Safari tab (Operator, 2026-12-06:
"use chat gpt to generate pictures first to help you", "dont forget to use chat gpt to generate photos")."""
import base64
import json

import pytest

from src.x import chatgpt_page

PNG = base64.b64encode(b"\x89PNG fake image bytes" * 50).decode()


class FakeTab:
    """The ChatGPT tab as the module reads it: a new chat, the prompt, Send, then a picture or a refusal."""

    def __init__(self, picture=True):
        self.picture, self.sent, self.typed, self.scripts = picture, False, "", []

    def __call__(self, js, timeout=20):
        self.scripts.append(js)
        if js == "'ok'":
            return "ok"
        if js.startswith("location.href"):
            return "ok"
        if js == chatgpt_page._COMPOSER:
            return json.dumps({"path": "/", "composer": True, "signed": True, "images": 0})
        if "insertText" in js:
            self.typed = js
            return "typed"
        if js == chatgpt_page._SEND:
            self.sent = True
            return "sent"
        if js == chatgpt_page._RESULT:
            if self.picture:
                return json.dumps({"path": "/c/1", "image": "1672x941", "busy": False, "said": ""})
            return json.dumps({"path": "/c/1", "image": "", "busy": False, "said": "I can't create images of that."})
        if js == chatgpt_page._GRAB:
            return "fetching"
        if "window.__still === null" in js:
            return str(len(PNG))
        if js.startswith("window.__still.slice("):
            start, end = (int(x) for x in js[len("window.__still.slice("):-1].split(", "))
            return PNG[start:end]
        return "ok"


@pytest.fixture
def quiet(monkeypatch):
    now = [0.0]
    monkeypatch.setattr(chatgpt_page.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(chatgpt_page.time, "sleep", lambda s: now.__setitem__(0, now[0] + s))
    monkeypatch.setattr(chatgpt_page, "require_active", lambda: None)
    monkeypatch.setattr(chatgpt_page, "_to_jpeg", lambda raw, out: out.write_bytes(raw.read_bytes()) or True)


def test_a_still_is_drawn_in_a_new_chat_and_saved(quiet, monkeypatch, tmp_path):
    tab = FakeTab()
    monkeypatch.setattr(chatgpt_page, "_tab_js", tab)
    path = chatgpt_page.make_still("Create one photorealistic cinematic still image, 16:9 landscape: a scene.", tmp_path)
    assert path.suffix == ".jpg" and path.read_bytes() == base64.b64decode(PNG)
    assert tab.sent and "photorealistic cinematic still" in tab.typed
    assert any(js.startswith("location.href") for js in tab.scripts)        # always a new chat


def test_a_refusal_raises_with_chatgpts_own_words(quiet, monkeypatch, tmp_path):
    monkeypatch.setattr(chatgpt_page, "_tab_js", FakeTab(picture=False))
    with pytest.raises(chatgpt_page.ChatGPTError, match="can't create images"):
        chatgpt_page.make_still("Create one photorealistic cinematic still image, 16:9 landscape: a scene.", tmp_path)
    assert not list(tmp_path.glob("still-*"))
