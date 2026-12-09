"""2026-12-09, 16:02: the coach's pick of @cb_doge came back "unreadable" twice (two X page loads each): the post was
edited, and X's time link of an edited post is /<author>/status/<id>/history. Every page script took only
/status/<id> as a post's permalink, so edited posts were dropped by the feed and search scraper and refused by the
source, Reply and comment reads."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = ["src/x/repost_page.py", "src/x/scraper.py", "src/x/twitter_client.py", "src/replies/review.py"]
EDITED = "/cb_doge/status/2130753546941506030/history"


def _js_regexes(text):
    """The regex literals of the page scripts that read a post's link (not the page's own address)."""
    for match in re.finditer(r"(link\??\.pathname|\bh)\.match\((/\^?(?:\\\\?/|[^/\n])*?status(?:\\\\?/|[^/\n])*?/)\)", text):
        literal = match.group(2)[1:-1].replace("\\\\", "\\")
        yield match.group(0), re.compile(literal.replace("\\/", "/"))


def test_every_permalink_reader_takes_an_edited_post():
    found = 0
    for name in FILES:
        for source, pattern in _js_regexes((ROOT / name).read_text()):
            found += 1
            assert pattern.search(EDITED), f"{name}: {source} refuses an edited post's link"
            assert pattern.search("/cb_doge/status/2130753546941506030")
    assert found >= 7


def test_an_edited_post_keeps_its_plain_address():
    scraper = (ROOT / "src/x/scraper.py").read_text()
    assert scraper.count(".replace(/\\\\/history$/, '')") == 1 and scraper.count(".replace(/\\/history$/, '')") == 1
    assert "url: 'https://x.com/' + status(link)[1] + '/status/' + status(link)[2]" in (ROOT / "src/x/repost_page.py").read_text()
