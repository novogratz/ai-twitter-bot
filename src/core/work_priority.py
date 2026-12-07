"""Cooperative priority at transaction boundaries; never interrupt a browser write."""
from contextlib import contextmanager
from contextvars import ContextVar
from itertools import count
import threading
import time

WATCH_REPLY = -1  # already prepared first-minute Reply; active browser owners still finish
WATCH = 0
REPLY = 1
BACKGROUND = 2
_priority = ContextVar("work_priority", default=BACKGROUND)
_job = ContextVar("work_job", default="other")


def current_priority():
    """Priority of this transaction, including any more urgent outer scope."""
    return _priority.get()


@contextmanager
def scope(priority):
    token = _priority.set(min(priority, _priority.get()))
    try:
        yield
    finally:
        _priority.reset(token)


def current_job():
    """The scheduled job this work belongs to, for the browser's time report."""
    return _job.get()


@contextmanager
def job(label):
    token = _job.set(label)
    try:
        yield
    finally:
        _job.reset(token)


class Usage:
    """How long each job held a shared resource and waited for it, summed over a window and reported when
    the window ends (2026-12-05: about ten Replies an hour while a dozen jobs shared Safari; the report
    shows which job takes its time)."""
    def __init__(self, name, every=600.0, report=None, clock=time.monotonic):
        self._name, self._every, self._report, self._clock = name, every, report, clock
        self._guard = threading.Lock()
        self._since = clock()
        self._rows = {}

    def add(self, label, *, held=None, waited=None):
        message = None
        with self._guard:
            row = self._rows.setdefault(label, {"held": 0.0, "holds": 0, "waited": 0.0, "waits": 0})
            if held is not None:
                row["held"] += held
                row["holds"] += 1
            if waited is not None:
                row["waited"] += waited
                row["waits"] += 1
            now = self._clock()
            if now - self._since >= self._every:
                message, self._since, self._rows = self._summary(now - self._since), now, {}
        if message and self._report:
            self._report(message)

    def snapshot(self):
        with self._guard:
            return {label: dict(row) for label, row in self._rows.items()}

    def _summary(self, window):
        window = max(window, 1e-9)
        rows = sorted(self._rows.items(), key=lambda item: -item[1]["held"])
        parts = []
        for label, row in rows:
            share = f"{label} {100 * row['held'] / window:.0f}% ({row['holds']}x"
            parts.append(share + (f", waits {row['waited'] / row['waits']:.0f}s avg)" if row["waits"] else ")"))
        busy = sum(row["held"] for _, row in rows)
        return (f"[{self._name}] last {window / 60:.0f} min: " + ", ".join(parts)
                + f"; free {max(0.0, 100 - 100 * busy / window):.0f}%")


# 2026-12-07: routine work that has waited this long competes as Reply work, in its order of arrival, so Reply
# preparation at Reply priority never starves the routine jobs (face-swap searches, reports, cleanups, scans).
AGE_SECONDS = 90.0


class PriorityLock:
    """Reentrant lock, ordered by priority then arrival, with cancellable waits.

    The owner finishes its transaction. Newly queued urgent work goes before
    routine waiters, without stealing the current page or exposing a composer.
    A routine waiter that has waited AGE_SECONDS ranks as Reply work.
    """
    def __init__(self, check=lambda: None, usage=None):
        self._usage = usage
        self._label, self._start = "", None
        self._condition = threading.Condition()
        self._owner = None
        self._depth = 0
        self._waiters = []
        self._sequence = count()
        self._check = check

    def acquire(self, timeout=-1):
        ident = threading.get_ident()
        asked = time.monotonic()
        deadline = asked + timeout if timeout >= 0 else None
        with self._condition:
            self._check()
            if self._owner == ident:
                self._depth += 1
                return True
            ticket = (_priority.get(), next(self._sequence), asked)
            self._waiters.append(ticket)
            try:
                while self._owner is not None or ticket != self._first():
                    self._check()
                    remaining = None if deadline is None else deadline - time.monotonic()
                    if remaining is not None and remaining <= 0:
                        return False
                    self._condition.wait(min(1.0, remaining) if remaining is not None else 1.0)
                self._check()
                self._owner, self._depth = ident, 1
                self._label, self._start = _job.get(), time.monotonic()
            finally:
                self._waiters.remove(ticket)
                self._condition.notify_all()
        if self._usage:
            self._usage.add(self._label, waited=self._start - asked)
        return True

    def _first(self):
        """The waiter served next: priority then arrival, a routine waiter aged into Reply rank."""
        now = time.monotonic()
        def rank(ticket):
            priority, sequence, asked = ticket
            if priority >= BACKGROUND and now - asked >= AGE_SECONDS:
                priority = REPLY
            return priority, sequence
        return min(self._waiters, key=rank)

    def release(self):
        with self._condition:
            if self._owner != threading.get_ident():
                raise RuntimeError("cannot release another worker's transaction")
            self._depth -= 1
            held = None
            if not self._depth:
                self._owner = None
                if self._start is not None:
                    held, label, self._start = time.monotonic() - self._start, self._label, None
                self._condition.notify_all()
        if held is not None and self._usage:
            self._usage.add(label, held=held)

    def yield_to_urgent(self):
        """Only for an idle spacing wait, never for a browser transaction."""
        with self._condition:
            if (self._owner != threading.get_ident() or self._depth != 1
                    or not any(priority < _priority.get() for priority, *_ in self._waiters)):
                return False
            self.release()
        self.acquire()
        return True

    def owned(self):
        with self._condition:
            return self._owner == threading.get_ident()

    def pending(self):
        """Read-only queue depth for contention telemetry."""
        with self._condition:
            return len(self._waiters) + int(self._owner is not None)

    def __enter__(self):
        self.acquire()
        return self

    def __exit__(self, *exc):
        self.release()
