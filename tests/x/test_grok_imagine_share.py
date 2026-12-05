"""Grok Imagine's own Post to X (2026-12-05: the button moved out of the Post actions menu)."""
import pytest

from src.x import grok_imagine


@pytest.fixture
def page(monkeypatch):
    clicks = []
    monkeypatch.setattr(grok_imagine, "require_active", lambda: None)
    monkeypatch.setattr(grok_imagine.time, "sleep", lambda s: None)
    monkeypatch.setattr(grok_imagine, "state", lambda: {"post": "1e255618"})
    monkeypatch.setattr(grok_imagine, "_wait", lambda *a, **k: (_ for _ in ()).throw(grok_imagine.ImagineError("stop")))
    return clicks


def test_post_to_x_is_clicked_directly_when_it_sits_on_the_post(page, monkeypatch):
    monkeypatch.setattr(grok_imagine, "_click", lambda label: page.append(label) or label == "Post to X")
    with pytest.raises(grok_imagine.ImagineError, match="stop"):
        grok_imagine.share_to_x("1e255618", "thesimaximalist")
    assert page == ["Post to X"]


def test_the_post_actions_menu_is_the_fallback(page, monkeypatch):
    opened = []
    monkeypatch.setattr(grok_imagine, "_click",
                        lambda label: page.append(label) or (label == "Post actions" and not opened.append(1))
                        or (label == "Post to X" and bool(opened)))
    with pytest.raises(grok_imagine.ImagineError, match="stop"):
        grok_imagine.share_to_x("1e255618", "thesimaximalist")
    assert page == ["Post to X", "Post actions", "Post to X"]
