"""Manual Replies: posts we already answered by hand join the Replied store.

Operator, 2026-11-29: "dont reply to posts already replied or if i replied
manually with my phone already". Every Reply path already refuses a post in
the Replied store before generation; this job reads our profile's Replies tab
and adds the post above each of our Replies, so a Reply sent from the phone
closes its post for the bot too. The page check at the Reply click remains.
"""
from ..core.logger import log
from ..guards import replied_store
from ..x import scraper


def sync_manual_replies():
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
