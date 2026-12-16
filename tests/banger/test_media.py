"""Picture checks. A repair interpolates. It does not crop, pad, or draw a watermark."""
import subprocess
from pathlib import Path

import pytest

from src.banger import media


def test_repair_args_interpolate_and_do_not_draw():
    command = " ".join(media.repair_args(Path("in.mp4"), Path("out.mp4"), 1920, 1080, has_audio=True))
    assert "minterpolate=fps=60:mi_mode=mci" in command
    assert "scale=1920:1080:flags=lanczos" in command
    assert "drawtext" not in command and "overlay" not in command and "crop" not in command
    silent = " ".join(media.repair_args(Path("in.mp4"), Path("out.mp4"), 1080, 1920, has_audio=False))
    assert " -an " in f" {silent} "


@pytest.fixture
def ffmpeg():
    binary = media.tool("ffmpeg")
    if not binary:
        pytest.skip("ffmpeg is not installed")
    return binary


def _lavfi(binary, dest, source, *, audio, seconds):
    command = [binary, "-y", "-f", "lavfi", "-i", source]
    if audio:
        command += ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-c:a", "aac"]
    else:
        command += ["-an"]
    command += ["-t", str(seconds), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(dest)]
    subprocess.run(command, check=True, capture_output=True, text=True, timeout=60)


def test_a_broadcast_frame_passes_and_a_small_one_does_not(tmp_path, ffmpeg):
    good = tmp_path / "good.mp4"
    bad = tmp_path / "bad.mp4"
    _lavfi(ffmpeg, good, "testsrc=size=1920x1080:rate=60", audio=True, seconds=1)
    _lavfi(ffmpeg, bad, "testsrc=size=320x240:rate=30", audio=False, seconds=1)
    verdict, reason = media.assess(media.probe(good), media.decode_errors(good))
    assert verdict == "pass", reason
    verdict, reason = media.assess(media.probe(bad), "")
    assert verdict == "fail" and "crop" in reason


def test_a_wide_clip_repairs_to_sixty_fps(tmp_path, ffmpeg):
    source = tmp_path / "wide.mp4"
    dest = tmp_path / "wide-60.mp4"
    _lavfi(ffmpeg, source, "testsrc=size=320x180:rate=24", audio=False, seconds=1)
    error = media.repair(source, dest, 1920, 1080, has_audio=False, timeout=120)
    assert error == ""
    verdict, reason = media.assess(media.probe(dest), media.decode_errors(dest))
    assert verdict == "pass", reason
