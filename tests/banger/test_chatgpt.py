"""The ChatGPT page is only clicked when the control is a ZIP. Send is never that control."""
from src.banger.chatgpt import LIST_JS, choose_attachment, click_js


def test_the_latest_zip_is_chosen_and_send_is_not():
    items = [
        {"label": "Send", "href": "https://chatgpt.com/evil.zip", "download": "evil.zip"},
        {"label": "older.zip", "href": "https://chatgpt.com/older.zip", "download": "older.zip"},
        {"label": "Download newer.zip", "href": "https://chatgpt.com/newer.zip", "download": "newer.zip"},
    ]
    assert choose_attachment(items)["name"] == "newer.zip"
    assert choose_attachment(items, ignored=[{"name": "newer.zip"}])["name"] == "older.zip"
    assert choose_attachment([items[0]]) is None
    # 2026-12-14, 20:10: the night report's ZIP is a span[role=button], labelled in aria-label, with no href.
    card = {"label": "Download the agent ZIP Download BangerFactory_2026-12-14_1700.zip", "href": "", "download": ""}
    assert choose_attachment([card])["name"] == "BangerFactory_2026-12-14_1700.zip"
    assert '[role="button"]' in LIST_JS and '[role="button"]' in click_js("BangerFactory_2026-12-14_1700.zip")


def test_the_click_script_does_not_read_cookies_and_refuses_send():
    script = click_js("newer.zip")
    assert "document.cookie" not in script and "document.cookie" not in LIST_JS
    assert "send" in script
    assert "newer.zip" in script
    assert "\\\\s" not in script
