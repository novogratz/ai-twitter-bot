"""The dry run stays in a temporary folder and does not open Safari."""
from pathlib import Path

from src.banger import dry_run, media


def test_dry_run_does_not_open_safari_or_the_factory_folder(monkeypatch, capsys):
    home = Path.home() / "BangerFactory"
    existed = home.exists()

    def factory_root():
        raise AssertionError("dry run touched the factory folder")

    def safari(*_args, **_kwargs):
        raise AssertionError("dry run opened Safari")

    monkeypatch.setattr("src.banger.paths.factory_root", factory_root)
    monkeypatch.setattr("src.x.safari.open_url", safari)
    monkeypatch.setattr("src.x.safari.open_background_tab", safari)
    monkeypatch.setattr("src.x.safari._run_js", safari)
    monkeypatch.setattr("src.x.safari.close_front_tab", safari)
    code = dry_run.run(repair=False)
    out = capsys.readouterr().out
    assert "Safari was not opened. No post will be sent." in out
    assert "no post sent" in out
    assert "Account handle:" in out
    if media.tool("ffmpeg"):
        assert code == 0, out
    else:
        assert code == 1
        assert "ffmpeg was not found" in out
    if not existed:
        assert not home.exists()
