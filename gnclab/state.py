"""Learner progress: lesson results, derivations, and the review queue.

The state lives in ``progress/state.json``. Every event is also appended to
``progress/log.jsonl``, so the examiner (Claude) and you can see the history.

The review queue is a Leitner system. Each concept sits in a box. A correct
answer moves the concept one box up, so the next review comes later. A wrong
answer moves it back to box 1 (review tomorrow).
"""

from __future__ import annotations

import datetime as dt
import json
from typing import Any

from gnclab.paths import progress_dir

# Days until the next review for each box. Box 0 means "new / due now".
INTERVALS = [0, 1, 3, 7, 16, 35, 80]


def today() -> dt.date:
    return dt.date.today()


def _state_path():
    return progress_dir() / "state.json"


def _log_path():
    return progress_dir() / "log.jsonl"


def _empty() -> dict[str, Any]:
    return {
        "version": 1,
        "concepts": {},
        "lessons": {},
        "derivations": {},
        "interview": {},
        "exams": [],
    }


def load() -> dict[str, Any]:
    path = _state_path()
    if not path.exists():
        return _empty()
    data = json.loads(path.read_text(encoding="utf-8"))
    for key, value in _empty().items():
        data.setdefault(key, value)
    return data


def save(state: dict[str, Any]) -> None:
    path = _state_path()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def log_event(event_type: str, **fields: Any) -> None:
    """Append one event. ``time`` is local time with its UTC offset;
    ``version`` is the gnclab version that made the event."""
    from gnclab import __version__
    event = {"time": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
             "event": event_type, "version": __version__}
    event.update(fields)
    with _log_path().open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(event, sort_keys=True) + "\n")


# --------------------------------------------------------------------------
# Review queue
# --------------------------------------------------------------------------

def record_concept(concept: str, correct: bool, day: dt.date | None = None) -> dict[str, Any]:
    """Update the Leitner box of a concept after one drill answer."""
    day = day or today()
    state = load()
    entry = state["concepts"].setdefault(
        concept, {"box": 0, "due": day.isoformat(), "right": 0, "wrong": 0}
    )
    if correct:
        entry["box"] = min(entry["box"] + 1, len(INTERVALS) - 1)
        entry["right"] += 1
    else:
        entry["box"] = 1
        entry["wrong"] += 1
    entry["due"] = (day + dt.timedelta(days=INTERVALS[entry["box"]])).isoformat()
    entry["last"] = day.isoformat()
    save(state)
    log_event("drill", concept=concept, correct=correct, box=entry["box"])
    return entry


def due_concepts(day: dt.date | None = None) -> list[str]:
    """Concepts already in the queue whose review date has come."""
    day = day or today()
    state = load()
    due = [
        (entry["due"], cid)
        for cid, entry in state["concepts"].items()
        if dt.date.fromisoformat(entry["due"]) <= day
    ]
    return [cid for _, cid in sorted(due)]


# --------------------------------------------------------------------------
# Lessons, derivations, interviews, exams
# --------------------------------------------------------------------------

def record_grader(lesson: str, passed: int, total: int) -> None:
    state = load()
    entry = state["lessons"].setdefault(lesson, {})
    entry["grader"] = {"passed": passed, "total": total, "date": today().isoformat()}
    if passed == total and total > 0:
        entry.setdefault("grader_done", today().isoformat())
    save(state)
    log_event("grader", lesson=lesson, passed=passed, total=total)


def record_derivation(item: str, correct: bool) -> None:
    state = load()
    entry = state["derivations"].setdefault(item, {"tries": 0})
    entry["tries"] += 1
    if correct:
        entry.setdefault("done", today().isoformat())
    save(state)
    log_event("derivation", item=item, correct=correct)


def record_interview(qid: str, score: int, seconds: float) -> None:
    state = load()
    entry = state["interview"].setdefault(qid, {"scores": []})
    entry["scores"].append(score)
    entry["last"] = today().isoformat()
    save(state)
    log_event("interview", question=qid, score=score, seconds=round(seconds))


def record_exam(module: str, score: float, kind: str, notes: str) -> None:
    state = load()
    state["exams"].append(
        {"module": module, "kind": kind, "score": score, "notes": notes,
         "date": today().isoformat()}
    )
    save(state)
    log_event("exam", module=module, kind=kind, score=score, notes=notes)
