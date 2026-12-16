"""Place posts on the day's slots. A late queue moves forward; it never bunches up."""
from datetime import datetime, time, timedelta


def place(items, *, now: datetime, day, slots: tuple[time, ...], window_start: time, window_end: time,
          grace_minutes: int, min_gap_minutes: int, taken: list[datetime] | None = None) -> list[tuple[str, datetime | None, str]]:
    """Keep a time that still fits. Put the rest, highest priority first, on free slots.

    `items` are dicts: id, when (datetime or None), priority (0 is first), seq.
    A post that cannot take a slot is returned with no time and a reason.
    """
    zone = now.tzinfo
    earliest = now - timedelta(minutes=grace_minutes)
    window_open = datetime.combine(day, window_start, zone)
    window_close = datetime.combine(day, window_end, zone)
    used = list(taken or [])

    def fits(moment: datetime) -> bool:
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=zone)
        if moment < max(earliest, window_open) or moment > window_close:
            return False
        return all(abs((moment - other).total_seconds()) >= min_gap_minutes * 60 - 1 for other in used)

    ordered = sorted(items, key=lambda item: item["seq"])
    placed: dict[str, datetime] = {}
    rest = []
    for item in ordered:
        when = item.get("when")
        if when is not None and when.astimezone(zone).date() == day and fits(when.astimezone(zone)):
            moment = when.astimezone(zone)
            placed[item["id"]] = moment
            used.append(moment)
        else:
            rest.append(item)
    free = [datetime.combine(day, slot, zone) for slot in slots]
    reasons: dict[str, str] = {}
    for item in sorted(rest, key=lambda item: (item["priority"], item["seq"])):
        chosen = next((moment for moment in free if fits(moment)), None)
        if chosen is None:
            reasons[item["id"]] = "no slot left in the window"
            continue
        placed[item["id"]] = chosen
        used.append(chosen)
    return [(item["id"], placed.get(item["id"]), reasons.get(item["id"], "")) for item in ordered]
