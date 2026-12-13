"""Manual Replies: posts we already answered by hand join the Replied store.

Operator, 2026-11-29: "dont reply to posts already replied or if i replied
manually with my phone already". Every Reply path already refuses a post in
the Replied store before generation; this job reads our profile's Replies tab
and adds the post above each of our Replies, so a Reply sent from the phone
closes its post for the bot too. The page check at the Reply click remains.
"""
import time

from ..core import work_priority
from ..core.logger import log
from ..guards import replied_store
from ..x import page_loads, scraper

# 2026-12-13, 17:55: at Reply priority the read still met a full budget once (75 of 85, the coach 21 and the Elon
# watch 14 of them): it waits for room as a Reply send does (`reply_pipeline.PAGE_BUDGET_WAIT_SECONDS`), a load leaving
# X's 15-minute window every few seconds, then reads, or finds the tab unreadable as before.
PAGE_BUDGET_WAIT_SECONDS = 150


def _wait_for_page_budget():
    deadline = time.monotonic() + PAGE_BUDGET_WAIT_SECONDS
    while (wait := page_loads.seconds_until_room()) > 0 and time.monotonic() < deadline:
        time.sleep(min(5.0, max(1.0, wait)))


def sync_manual_replies():
    # 2026-12-13: from 13:00 to 17:20 the read came back "unreadable" 25 times in 27. It ran at routine priority, which
    # X's page budget refuses from 55 of 85 loads, and the Reply lanes kept the count above that ("X page waits (60
    # of 85 ...)"); a post Benoit answered from his phone stayed open to the bot. It is one page load every ten
    # minutes, read at Reply priority, as the comment pass reads its pages (2026-12-12).
    with work_priority.scope(work_priority.REPLY):
        _wait_for_page_budget()
        parents = scraper.scrape_own_reply_parents()
    if parents is None:
        log.info("[MANUAL-REPLIES] Replies tab unreadable; nothing recorded.")
        return 0
    known = replied_store.load_replied()
    new = [url for url in parents if url not in known]
    if new:
        replied_store.save_replied(new)
    log.info("[MANUAL-REPLIES] %s answered posts seen on our Replies tab; %s newly recorded.", len(parents), len(new))
    return len(new)
