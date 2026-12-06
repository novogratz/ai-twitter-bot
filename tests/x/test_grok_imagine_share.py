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


def test_an_agent_clip_is_recognized_by_its_video_file_name(monkeypatch):
    """2026-12-05: X names an Agent clip's file after its video, not after its post."""
    monkeypatch.setattr(grok_imagine, "require_active", lambda: None)
    monkeypatch.setattr(grok_imagine.time, "sleep", lambda s: None)
    monkeypatch.setattr(grok_imagine, "state", lambda: {"post": "2cbdaa15-7d72-47a3-9b23-65a630f12bd8"})
    monkeypatch.setattr(grok_imagine, "_click", lambda label: label == "Post to X")
    monkeypatch.setattr(grok_imagine, "_wait", lambda *a, **k: True)
    ready = {"dialogs": 1, "editor": True, "files": ["1a06087b.mp4"], "media_ready": True, "uploading": False,
             "post_enabled": True, "account": "/thesimaximalist"}
    monkeypatch.setattr(grok_imagine, "composer", lambda: ready)
    view = grok_imagine.share_to_x("2cbdaa15-7d72-47a3-9b23-65a630f12bd8", "thesimaximalist",
                                   files=("1a06087b-7a41-497e-8deb-6601bdc03bcf",), timeout=5)
    assert view is ready
    with pytest.raises(grok_imagine.ImagineError, match="never held"):
        grok_imagine.share_to_x("2cbdaa15-7d72-47a3-9b23-65a630f12bd8", "thesimaximalist", timeout=0)


def test_a_measured_agent_video_is_never_swapped_for_the_pages_other_cut(monkeypatch):
    """2026-12-05: only the video measured at 60 fps may reach X, never the 24 fps cut of the same page."""
    monkeypatch.setattr(grok_imagine, "require_active", lambda: None)
    monkeypatch.setattr(grok_imagine.time, "sleep", lambda s: None)
    monkeypatch.setattr(grok_imagine, "state", lambda: {"post": "2cbdaa15-7d72-47a3-9b23-65a630f12bd8"})
    monkeypatch.setattr(grok_imagine, "_click", lambda label: label == "Post to X")
    monkeypatch.setattr(grok_imagine, "_wait", lambda *a, **k: True)
    other_cut = {"dialogs": 1, "editor": True, "files": ["2cbdaa15.mp4"], "media_ready": True, "uploading": False,
                 "post_enabled": True, "account": "/thesimaximalist"}
    monkeypatch.setattr(grok_imagine, "composer", lambda: other_cut)
    with pytest.raises(grok_imagine.ImagineError, match="never held"):
        grok_imagine.share_to_x("2cbdaa15-7d72-47a3-9b23-65a630f12bd8", "thesimaximalist",
                                files=("97237565-ec6d-47c8-a034-56e16c4043d7",), timeout=0)


def test_agent_mode_is_clicked_again_when_the_first_click_is_lost(monkeypatch):
    """2026-12-05, 14:26: the first click on Agent came before the page answered clicks, and no clip started."""
    monkeypatch.setattr(grok_imagine, "require_active", lambda: None)
    now = [0.0]
    monkeypatch.setattr(grok_imagine.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(grok_imagine.time, "sleep", lambda s: now.__setitem__(0, now[0] + s))
    monkeypatch.setattr(grok_imagine.safari, "open_url", lambda url: True)
    page = {"host": "grok.com", "editor": True, "signed_in": True, "agent": False, "submit": True, "post": ""}
    clicks = []

    def click(label):
        clicks.append(label)
        if label == "Agent" and clicks.count("Agent") == 2:
            page["agent"] = True
        if label == "Submit":
            page["post"] = "2cbdaa15-7d72-47a3-9b23-65a630f12bd8"
        return True
    monkeypatch.setattr(grok_imagine, "_click", click)
    monkeypatch.setattr(grok_imagine, "state", lambda: dict(page))
    monkeypatch.setattr(grok_imagine, "_type_prompt", lambda prompt: None)
    started = grok_imagine.agent_submit("A clip")
    assert started["post_id"] == "2cbdaa15-7d72-47a3-9b23-65a630f12bd8" and clicks.count("Agent") == 2

    page.update(agent=False, post="")
    monkeypatch.setattr(grok_imagine, "_click", lambda label: True)              # never switches: no clip starts
    with pytest.raises(grok_imagine.ImagineError, match="Agent mode could not be switched on"):
        grok_imagine.agent_submit("A clip")


def test_a_clip_reply_opens_xs_reply_composer_under_the_post_with_the_clip(monkeypatch):
    """2026-12-06, verified live without posting: x.com/intent/post with in_reply_to and externalMedia opens
    "Replying to @elonmusk" with "<id>.mp4: Ready" and "Made with AI"."""
    monkeypatch.setattr(grok_imagine, "require_active", lambda: None)
    monkeypatch.setattr(grok_imagine.time, "sleep", lambda s: None)
    opened = []
    monkeypatch.setattr(grok_imagine.safari, "open_url", lambda url: opened.append(url) or True)
    ready = {"dialogs": 1, "editor": True, "files": ["ac587dd1.mp4"], "media_ready": True, "uploading": False,
             "post_enabled": True, "account": "/thesimaximalist", "replying": ["elonmusk", "tetsuoai"]}
    monkeypatch.setattr(grok_imagine, "composer", lambda: ready)
    view = grok_imagine.reply_with_clip("ac587dd1-599d-4884-8475-c7c801ed2a3c",
                                        "https://x.com/elonmusk/status/2129509012643238270", "thesimaximalist", timeout=5)
    assert view is ready
    assert opened == ["https://x.com/intent/post?in_reply_to=2129509012643238270&externalMedia="
                      "https%3A%2F%2Fgrok.com%2Fimagine%2Fpost%2Fac587dd1-599d-4884-8475-c7c801ed2a3c"]
    monkeypatch.setattr(grok_imagine, "composer", lambda: {**ready, "replying": []})
    with pytest.raises(grok_imagine.ImagineError, match="as a reply to @elonmusk"):
        grok_imagine.reply_with_clip("ac587dd1-599d-4884-8475-c7c801ed2a3c",
                                     "https://x.com/elonmusk/status/2129509012643238270", "thesimaximalist", timeout=0)


def test_the_opening_still_goes_in_through_the_image_input(monkeypatch, tmp_path):
    """Verified live on 2026-12-06: in Agent mode the page's image input takes the still, and the composer then
    shows a "Remove image" button."""
    still = tmp_path / "still-1.jpg"
    still.write_bytes(b"\xff\xd8 fake jpeg" * 100)
    monkeypatch.setattr(grok_imagine, "require_active", lambda: None)
    monkeypatch.setattr(grok_imagine.time, "sleep", lambda s: None)
    monkeypatch.setattr(grok_imagine.safari, "open_url", lambda url: True)
    page = {"host": "grok.com", "editor": True, "signed_in": True, "agent": True, "submit": True, "post": "", "image": False}
    scripts = []

    def run_js(js, timeout=10, **kw):
        scripts.append(js)
        if "input[type=file]" in js and "/image/" in js:
            page["image"] = True
            return "set"
        return "ok"
    monkeypatch.setattr(grok_imagine.safari, "_run_js", run_js)

    def click(label):
        if label == "Submit":
            page["post"] = "2cbdaa15-7d72-47a3-9b23-65a630f12bd8"
        return True
    monkeypatch.setattr(grok_imagine, "_click", click)
    monkeypatch.setattr(grok_imagine, "state", lambda: dict(page))
    monkeypatch.setattr(grok_imagine, "_type_prompt", lambda prompt: None)
    started = grok_imagine.agent_submit("A clip", image=still)
    assert started["post_id"] and page["image"] and any("image/jpeg" in js for js in scripts)


def test_a_submit_ignored_while_the_photo_uploads_is_clicked_once_more(monkeypatch, tmp_path):
    """2026-12-06: with a photo attached, five starts in nine sat 60 s on an enabled Submit, the prompt still in the
    editor; the ones that worked reached their post page within three seconds."""
    monkeypatch.setattr(grok_imagine, "require_active", lambda: None)
    monkeypatch.setattr(grok_imagine.time, "sleep", lambda s: None)
    page = {"post": "", "editor_text": "Make one clip", "submit": True}
    clicks, waits = [], []

    def wait(check, seconds, what):
        waits.append(seconds)
        value = check()
        if value:
            return value
        raise grok_imagine.ImagineError(f"{what} not reached within {seconds} s")
    monkeypatch.setattr(grok_imagine, "_wait", wait)
    monkeypatch.setattr(grok_imagine, "state", lambda: dict(page))

    def click(label):
        clicks.append(label)
        page["post"] = "2cbdaa15-7d72-47a3-9b23-65a630f12bd8"
        return True
    monkeypatch.setattr(grok_imagine, "_click", click)
    assert grok_imagine._second_submit() == "2cbdaa15-7d72-47a3-9b23-65a630f12bd8"
    assert clicks == ["Submit"] and waits == [20, 40]

    clicks.clear()
    page.update(post="", editor_text="")                # Grok took the request: no second click
    monkeypatch.setattr(grok_imagine, "_wait", lambda check, seconds, what: (_ for _ in ()).throw(
        grok_imagine.ImagineError("not reached")))
    try:
        grok_imagine._second_submit()
    except grok_imagine.ImagineError:
        pass
    assert clicks == []
