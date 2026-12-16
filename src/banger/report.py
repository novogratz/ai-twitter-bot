"""The 19:30 file. It is not an interruption."""
from pathlib import Path

from ..x import x_urls


def render(day: str, videos: list[dict], metrics) -> str:
    """One day's report. `metrics` is None when the profile could not be read."""
    received = [row for row in videos if row.get("status") != ""]
    published = [row for row in videos if row.get("status") == "published"]
    failed = [row for row in videos if row.get("status") in {"failed", "skipped"}]
    by_url = {}
    if isinstance(metrics, list):
        for row in metrics:
            url = x_urls.canonical_status_url(row.get("url", ""))
            if url:
                by_url[url] = row
    lines = [
        f"# Banger Factory {day}",
        "",
        f"Received: {len(received)}",
        f"Published: {len(published)}",
        f"Failed or skipped: {len(failed)}",
        "",
        "## Published",
    ]
    if not published:
        lines.append("None.")
    ranked = []
    for row in published:
        url = x_urls.canonical_status_url(row.get("x_url") or "")
        metric = by_url.get(url, {})
        views, likes, reposts = metric.get("views"), metric.get("likes"), metric.get("reposts")
        lines.append(
            f"- {url or '(no link)'} · views { _num(views) } · likes { _num(likes) } · reposts { _num(reposts) }"
            f" · {row.get('id')}")
        ranked.append((views is not None, views or 0, likes or 0, url or row.get("id")))
    lines += ["", "## Highest performing"]
    if not published:
        lines.append("None.")
    elif not isinstance(metrics, list):
        lines.append("Counters were unread.")
    elif published and not by_url:
        lines.append("Profile read returned no posts.")
    else:
        best = max(ranked)
        lines.append(best[3] if best[0] or best[2] else "No view count was readable.")
    lines += ["", "## Failed or skipped"]
    if not failed:
        lines.append("None.")
    for row in failed:
        lines.append(f"- {row.get('id')}: {row.get('status')} — {row.get('error') or 'no detail'}")
    issues = [row for row in videos if row.get("status") in {"failed", "uncertain"}]
    lines += ["", "## Needs attention"]
    if not issues:
        lines.append("None.")
    for row in issues:
        lines.append(f"- {row.get('id')}: {row.get('error') or row.get('status')}")
    if metrics is None:
        lines += ["", "Counters were unread."]
    elif isinstance(metrics, list) and published and not by_url:
        lines += ["", "Profile read returned no posts."]
    lines.append("")
    return "\n".join(lines)


def write(root: Path, day: str, videos: list[dict], metrics) -> Path:
    path = Path(root) / "logs" / f"{day}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(day, videos, metrics), encoding="utf-8")
    return path


def _num(value) -> str:
    return "unread" if value is None else str(value)
