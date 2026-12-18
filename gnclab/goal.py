"""A weekly study goal in minutes (DID-19): ``gnclab goal 120``.

The goal is an optional field ``goal`` in ``progress/state.json``
(``{"minutes_per_week": 120, "set": "2026-12-18"}``). Progress toward it is
counted from the recorded active time in ``progress/log.jsonl``: the seconds of
each drill answer (drills, reviews, quick checks, recall, entry tests) and of
each exam, from Monday of this week. Time spent reading or coding is not
recorded, so the count is a lower bound.
"""

from __future__ import annotations

import datetime as dt
import json

from gnclab import state


def get() -> int:
    """The weekly goal in minutes (0: none)."""
    return int(state.load().get("goal", {}).get("minutes_per_week", 0))


def set_goal(minutes: int) -> None:
    with state._lock():
        st = state.load()
        if minutes > 0:
            st["goal"] = {"minutes_per_week": int(minutes), "set": state.today().isoformat()}
        else:
            st.pop("goal", None)
        state.save(st)
        state.log_event("goal", minutes_per_week=int(minutes))


def week_start(day: dt.date | None = None) -> dt.date:
    day = day or state.today()
    return day - dt.timedelta(days=day.weekday())


def minutes_this_week(day: dt.date | None = None) -> int:
    """Recorded active minutes from Monday of this week to ``day``."""
    start = week_start(day)
    path = state._log_path()
    if not path.is_file():
        return 0
    secs = 0.0
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            ev = json.loads(line)
            when = dt.datetime.fromisoformat(ev["time"]).date()
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            continue
        if when < start or ev.get("event") not in {"drill", "exam"}:
            continue
        try:
            secs += min(float(ev.get("seconds", 0) or 0), 3 * 3600)
        except (TypeError, ValueError):
            continue
    return int(secs // 60)


def text() -> str:
    goal = get()
    done = minutes_this_week()
    if not goal:
        return f"This week: {done} min practised. Set a weekly goal: `gnclab goal 120`"
    left = max(goal - done, 0)
    tail = f"{left} min to go." if left else "Goal reached."
    return f"This week: {done} of {goal} min practised (drills, exams). {tail}"
