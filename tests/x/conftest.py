"""The browser-layer write tests fake Safari step by step. The dialog check after Cmd+Return (2026-12-06) reads
"closed" for them, as when X takes the post at once; a test marked `real_composer_check` runs the real one."""
import pytest

from src.x import twitter_client


def pytest_configure(config):
    config.addinivalue_line("markers", "real_composer_check: run twitter_client's real composer check after Cmd+Return")


@pytest.fixture(autouse=True)
def _composer_taken(request, monkeypatch):
    if request.node.get_closest_marker("real_composer_check") is None:
        monkeypatch.setattr(twitter_client, "_composer_left", lambda *, click: "closed")
