"""Transaction ordering, reentrancy and cancellation under contention."""
from concurrent.futures import ThreadPoolExecutor
import threading
import time

import pytest

from src.core import work_priority as priority


def queued(lock, count):
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        with lock._condition:
            if len(lock._waiters) == count:
                return
        time.sleep(.001)
    pytest.fail("worker did not queue")


def test_priority_then_fifo_without_interrupting_the_owner():
    lock, order = priority.PriorityLock(), []
    def run(label, rank):
        with priority.scope(rank), lock:
            order.append(label)
    with ThreadPoolExecutor(4) as pool:
        with lock:
            a = pool.submit(run, "scan", priority.BACKGROUND)
            queued(lock, 1)
            b = pool.submit(run, "reply", priority.REPLY)
            queued(lock, 2)
            c = pool.submit(run, "watch1", priority.WATCH)
            queued(lock, 3)
            d = pool.submit(run, "watch2", priority.WATCH)
            queued(lock, 4)
            with lock:  # recovery and parent likes nest under a browser owner
                assert order == []
        for task in (a, b, c, d):
            task.result(2)
    assert order == ["watch1", "watch2", "reply", "scan"]


def test_idle_spacing_owner_can_yield_to_urgent_work():
    lock, order = priority.PriorityLock(), []
    def urgent():
        with priority.scope(priority.WATCH), lock:
            order.append("urgent")
    with ThreadPoolExecutor(1) as pool:
        with priority.scope(priority.REPLY), lock:
            task = pool.submit(urgent)
            queued(lock, 1)
            assert lock.yield_to_urgent()
            order.append("resumed")
        task.result(2)
    assert order == ["urgent", "resumed"]


def test_cancelled_and_timed_out_waiters_leave_no_phantom_priority():
    stop = threading.Event()
    def check():
        if stop.is_set():
            raise RuntimeError("stopped")
    lock = priority.PriorityLock(check)
    with ThreadPoolExecutor(1) as pool:
        with lock:
            timed = pool.submit(lock.acquire, .01)
            assert timed.result(2) is False
            task = pool.submit(lock.acquire)
            queued(lock, 1)
            stop.set()
            with lock._condition:
                lock._condition.notify_all()
            with pytest.raises(RuntimeError, match="stopped"):
                task.result(2)
            assert lock._waiters == []
    stop.clear()
    with lock:
        assert lock.owned()


def test_priority_context_restores_after_failure():
    with pytest.raises(ValueError):
        with priority.scope(priority.WATCH):
            assert priority._priority.get() == priority.WATCH
            raise ValueError()
    assert priority._priority.get() == priority.BACKGROUND


def test_prepared_watched_reply_precedes_queued_secondary_actions_without_preempting_owner():
    lock, order = priority.PriorityLock(), []
    def run(label, rank):
        with priority.scope(rank), lock:
            order.append(label)
    with ThreadPoolExecutor(2) as pool:
        with priority.scope(priority.WATCH), lock:
            secondary = pool.submit(run, "like/repost", priority.WATCH)
            queued(lock, 1)
            reply = pool.submit(run, "prepared reply", priority.WATCH_REPLY)
            queued(lock, 2)
            assert order == []
            order.append("active browser transaction finished")
        reply.result(2)
        secondary.result(2)
    assert order == ["active browser transaction finished", "prepared reply", "like/repost"]


def test_usage_reports_each_jobs_share_of_safaris_time_when_the_window_ends():
    """2026-12-05: Replies starved while a dozen jobs shared Safari; the report says which job takes it."""
    now, said = [0.0], []
    usage = priority.Usage("SAFARI", every=600, report=said.append, clock=lambda: now[0])
    usage.add("priority_watch", waited=1.0)
    now[0] = 100
    usage.add("priority_watch", held=150.0)
    usage.add("direct_reply", waited=40.0)
    assert not said
    now[0] = 600
    usage.add("direct_reply", held=60.0)
    assert said == ["[SAFARI] last 10 min: priority_watch 25% (1x, waits 1s avg), "
                    "direct_reply 10% (1x, waits 40s avg); free 65%"]
    assert usage.snapshot() == {}


def test_the_lock_counts_one_hold_per_transaction_under_its_jobs_label():
    usage = priority.Usage("SAFARI", every=3600)
    lock = priority.PriorityLock(usage=usage)
    with priority.job("studio"):
        with lock:
            with lock:
                pass
    with lock:
        pass
    rows = usage.snapshot()
    assert rows["studio"]["holds"] == 1 and rows["studio"]["waits"] == 1
    assert rows["other"]["holds"] == 1


def test_a_wrapped_job_names_its_safari_time(monkeypatch):
    from src.core import health
    seen = []
    health.wrap_job(lambda: seen.append(priority.current_job()), "growth", safari_health=False)()
    assert seen == ["growth"] and priority.current_job() == "other"


def test_a_routine_waiter_that_waited_long_enough_goes_before_later_reply_work(monkeypatch):
    """2026-12-07: Reply source reads moved to Reply priority; routine work (face-swap searches, reports, cleanups)
    must still get its turn instead of waiting behind every Reply."""
    monkeypatch.setattr(priority, "AGE_SECONDS", 0.2)
    lock, order = priority.PriorityLock(), []
    def run(label, rank):
        with priority.scope(rank), lock:
            order.append(label)
    with ThreadPoolExecutor(3) as pool:
        with lock:
            a = pool.submit(run, "scan", priority.BACKGROUND)
            queued(lock, 1)
            time.sleep(0.3)                                  # the routine waiter has aged
            b = pool.submit(run, "reply", priority.REPLY)
            queued(lock, 2)
            c = pool.submit(run, "watch", priority.WATCH)
            queued(lock, 3)
        for task in (a, b, c):
            task.result(2)
    assert order == ["watch", "scan", "reply"]            # watched work still first; then arrival order


def test_a_fresh_routine_waiter_still_goes_after_reply_work(monkeypatch):
    monkeypatch.setattr(priority, "AGE_SECONDS", 60)
    lock, order = priority.PriorityLock(), []
    def run(label, rank):
        with priority.scope(rank), lock:
            order.append(label)
    with ThreadPoolExecutor(2) as pool:
        with lock:
            a = pool.submit(run, "scan", priority.BACKGROUND)
            queued(lock, 1)
            b = pool.submit(run, "reply", priority.REPLY)
            queued(lock, 2)
        for task in (a, b):
            task.result(2)
    assert order == ["reply", "scan"]
