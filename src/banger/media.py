"""FFprobe the file that will be posted, and repair only by scaling and real motion interpolation."""
import hashlib
import shutil
import subprocess
from pathlib import Path

TARGET = {(1920, 1080), (1080, 1920)}
ASPECTS = (16 / 9, 9 / 16)
MIN_FPS = 59.94
MAX_FPS = 60.1
MIN_SECONDS = 0.5
MAX_SECONDS = 140
MAX_BYTES = 200_000_000


def tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    for folder in ("/opt/homebrew/bin", "/usr/local/bin"):
        path = Path(folder) / name
        if path.is_file():
            return str(path)
    return ""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def probe(path: Path) -> dict:
    """Streams and container tags. Empty when ffprobe cannot read the file."""
    binary = tool("ffprobe")
    if not binary:
        return {}
    done = subprocess.run(
        [binary, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True, text=True, timeout=60)
    if done.returncode != 0 or not done.stdout.strip():
        return {}
    import json
    try:
        data = json.loads(done.stdout)
    except ValueError:
        return {}
    video = next((stream for stream in data.get("streams") or [] if stream.get("codec_type") == "video"), None)
    audio = next((stream for stream in data.get("streams") or [] if stream.get("codec_type") == "audio"), None)
    if not video:
        return {}
    tags = {}
    for source in (data.get("format") or {}, video, audio or {}):
        for key, value in (source.get("tags") or {}).items():
            tags[str(key)] = str(value)
    return {
        "width": int(video.get("width") or 0),
        "height": int(video.get("height") or 0),
        "fps": _rate(video.get("avg_frame_rate") or video.get("r_frame_rate")),
        "codec": str(video.get("codec_name") or ""),
        "audio": str(audio.get("codec_name") or "") if audio else "",
        "has_audio": audio is not None,
        "duration": _duration(data, video),
        "tags": tags,
    }


def target_size(width: int, height: int) -> tuple[int, int] | None:
    """Exact 16:9 or 9:16 frame size. Anything else would need a crop or a pad, which we will not do."""
    if width <= 0 or height <= 0:
        return None
    ratio = width / height
    if abs(ratio - ASPECTS[0]) <= 0.02:
        return 1920, 1080
    if abs(ratio - ASPECTS[1]) <= 0.02:
        return 1080, 1920
    return None


def decode_errors(path: Path) -> str:
    """ffmpeg's own error lines while reading every frame. Empty when the file decodes."""
    binary = tool("ffmpeg")
    if not binary:
        return "ffmpeg is not installed"
    done = subprocess.run(
        [binary, "-v", "error", "-i", str(path), "-f", "null", "-"],
        capture_output=True, text=True, timeout=180)
    text = (done.stderr or "").strip()
    if done.returncode != 0:
        return text[:300] or "ffmpeg could not read the file"
    return text[:300]


def assess(facts: dict, decode: str) -> tuple[str, str]:
    """'pass', 'repair', or 'fail', and the reason a fail or a repair names."""
    if not facts:
        return "fail", "ffprobe could not read the file"
    if _watermark(facts.get("tags") or {}):
        return "fail", "container tag names a watermark"
    duration = float(facts.get("duration") or 0)
    if not MIN_SECONDS <= duration <= MAX_SECONDS:
        return "fail", "duration is outside the posting range"
    if decode:
        return "fail", "corrupted frames or broken audio"
    size = target_size(int(facts.get("width") or 0), int(facts.get("height") or 0))
    if size is None:
        return "fail", "aspect would need a crop or a pad"
    problems = []
    if (facts.get("width"), facts.get("height")) not in TARGET:
        problems.append("frame size")
    fps = float(facts.get("fps") or 0)
    if not MIN_FPS <= fps <= MAX_FPS:
        problems.append("frame rate")
    if facts.get("codec") != "h264":
        problems.append("video codec")
    if facts.get("has_audio") and facts.get("audio") != "aac":
        problems.append("audio codec")
    if not problems:
        return "pass", ""
    return "repair", ", ".join(problems)


def repair_args(source: Path, dest: Path, width: int, height: int, *, has_audio: bool) -> list[str]:
    """Scale with Lanczos and interpolate to 60 fps. No crop, no pad, no drawn text, no watermark."""
    binary = tool("ffmpeg") or "ffmpeg"
    video = f"scale={width}:{height}:flags=lanczos,minterpolate=fps=60:mi_mode=mci"
    command = [binary, "-y", "-i", str(source), "-vf", video, "-c:v", "libx264", "-pix_fmt", "yuv420p"]
    if has_audio:
        command += ["-c:a", "aac", "-b:a", "192k"]
    else:
        command += ["-an"]
    command += ["-movflags", "+faststart", str(dest)]
    return command


def repair(source: Path, dest: Path, width: int, height: int, *, has_audio: bool, timeout: int = 180) -> str:
    """Run the repair. Empty on success, otherwise ffmpeg's error. The command never draws a watermark."""
    command = repair_args(source, dest, width, height, has_audio=has_audio)
    joined = " ".join(command)
    if "drawtext" in joined or "overlay" in joined:
        return "repair command would alter the picture"
    done = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    if done.returncode != 0 or not dest.is_file():
        return (done.stderr or "repair failed").strip()[:300]
    return ""


def fingerprint(path: Path, duration: float) -> str:
    """Four 8x8 average hashes, 256 bits. Empty when a frame cannot be read. Not a face print."""
    binary = tool("ffmpeg")
    if not binary or duration <= 0:
        return ""
    bits = []
    for frac in (0.10, 0.35, 0.60, 0.85):
        done = subprocess.run(
            [binary, "-v", "error", "-ss", f"{max(0.0, duration * frac):.3f}", "-i", str(path),
             "-frames:v", "1", "-vf", "scale=8:8,format=gray", "-f", "rawvideo", "-"],
            capture_output=True, timeout=30)
        raw = done.stdout
        if done.returncode != 0 or len(raw) < 64:
            return ""
        average = sum(raw[:64]) / 64
        bits.extend(1 if byte >= average else 0 for byte in raw[:64])
    value = 0
    for bit in bits:
        value = (value << 1) | bit
    return f"{value:064x}"


def _rate(value) -> float:
    text = str(value or "")
    if "/" in text:
        num, den = text.split("/", 1)
        try:
            return float(num) / float(den) if float(den) else 0.0
        except ValueError:
            return 0.0
    try:
        return float(text)
    except ValueError:
        return 0.0


def _duration(data: dict, video: dict) -> float:
    for source in (data.get("format") or {}, video):
        try:
            return float(source.get("duration") or 0)
        except (TypeError, ValueError):
            continue
    return 0.0


def _watermark(tags: dict) -> bool:
    return any("watermark" in f"{key} {value}".casefold() for key, value in tags.items())
