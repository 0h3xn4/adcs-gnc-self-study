"""Learner progress: lesson results, derivations, and the review queue.

The state lives in ``progress/state.json``. Every event is also appended to
``progress/log.jsonl``, so you (and an optional examiner) can see the history.
Each save keeps the previous state in ``progress/state.json.bak``. A lock
file (``progress/state.lock``) stops a notebook and a terminal from
overwriting each other's updates.

The review queue is a Leitner system. Each concept sits in a box. A correct
answer on or after the review date moves the concept one box up, so the
next review comes later. A correct answer before the review date counts as
practice: the box stays. A wrong answer moves it back to box 1 (review
tomorrow).

A lesson's ``grader_done`` is the date of the latest grader run, if that run
passed. A failed run removes it. ``first_passed`` keeps the date of the first
passing run (format version 2; version 1 kept the first date in
``grader_done`` and never removed it).
"""

from __future__ import annotations

import contextlib
import datetime as dt
import json
import os
import shutil
import time
from pathlib import Path
from typing import Any, Iterator

from gnclab.paths import progress_dir

# Days until the next review for each box. Box 0 means "new / due now".
INTERVALS = [0, 1, 3, 7, 16, 35, 80]

# Exam score (0..10) that opens the next module. The offline exam
# (gnclab/exam.py, `gnclab exam`), the phone app and the optional Claude
# examiner skill (.claude/skills/examine/SKILL.md) use the same mark; a test
# checks the skill.
PASS_MARK = 7.0

# Exam kinds that can open the next module:
# - "exam": the offline exam (`gnclab exam`, or the Exams tab of the phone app),
# - "oral": the optional oral exam in Claude Code (`/examine`),
# - "written": the phone app's written exam before the offline exam (format 1)
#   replaced it; kept so that a pass already earned stays a pass.
# "project", "mock-interview" and "derivation" results never open a module.
GATE_KINDS = ("exam", "oral", "written")

# Format of state.json. load() migrates older formats.
STATE_VERSION = 2

# A lock older than this (seconds) is left over from a stopped process.
_STALE_LOCK = 30.0
_LOCK_TIMEOUT = 15.0

# On Windows a file that is being deleted, or that another process has
# open, refuses to be created or replaced for a moment with
# PermissionError (WinError 5). There, that error means "busy, retry".
_WINDOWS = os.name == "nt"


class StateFileError(RuntimeError):
    """state.json cannot be used (damaged, newer format, or locked)."""


def today() -> dt.date:
    return dt.date.today()


def _state_path() -> Path:
    return progress_dir() / "state.json"


def _log_path() -> Path:
    return progress_dir() / "log.jsonl"


def _empty() -> dict[str, Any]:
    return {
        "version": STATE_VERSION,
        "concepts": {},
        "lessons": {},
        "derivations": {},
        "interview": {},
        "exams": [],
    }


def _damaged(path: Path, reason: str) -> StateFileError:
    return StateFileError(
        f"{path} is damaged ({reason}). No command can use it until it is "
        "repaired. Your answers are not lost:\n"
        f"  - {path.name}.bak in the same folder is the state before the last save.\n"
        "  - log.jsonl in the same folder lists every recorded event.\n"
        f"To recover, repair {path.name} in a text editor, or replace it with "
        f"a copy of {path.name}.bak.")


def _migrate(data: dict[str, Any], path: Path) -> dict[str, Any]:
    version = data.get("version", 1)
    if not isinstance(version, int) or version > STATE_VERSION:
        raise StateFileError(
            f"{path} has format version {version!r}, which a newer gnclab wrote. "
            f"This gnclab reads up to version {STATE_VERSION}. Update gnclab "
            "(git pull, then pip install -e .).")
    if version < 2:
        # Keep the original file unchanged before the format changes.
        backup = path.with_name(f"state.v{version}.json.bak")
        if not backup.exists():
            shutil.copyfile(path, backup)
        for entry in data.get("lessons", {}).values():
            if "grader_done" not in entry:
                continue
            entry.setdefault("first_passed", entry["grader_done"])
            g = entry.get("grader")
            if g and g.get("total", 0) > 0 and g.get("passed") == g.get("total"):
                entry["grader_done"] = g.get("date", entry["grader_done"])
            else:
                del entry["grader_done"]
        data["version"] = 2
    return data


def load() -> dict[str, Any]:
    path = _state_path()
    if not path.exists():
        return _empty()
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise _damaged(path, f"not UTF-8 text: {exc.reason}") from None
    if any(line.startswith(("<<<<<<<", ">>>>>>>")) for line in text.splitlines()):
        raise _damaged(path, "it contains git merge conflict markers <<<<<<< and >>>>>>>; "
                             "keep one side, or join the two sides by hand")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise _damaged(path, f"invalid JSON at line {exc.lineno}, column {exc.colno}: "
                             f"{exc.msg}") from None
    if not isinstance(data, dict):
        raise _damaged(path, "the top level is not a JSON object")
    data = _migrate(data, path)
    for key, value in _empty().items():
        data.setdefault(key, value)
    return data


def save(state: dict[str, Any]) -> None:
    path = _state_path()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if path.exists():
        shutil.copyfile(path, path.with_name(path.name + ".bak"))
    deadline = time.monotonic() + 2.0
    while True:
        try:
            tmp.replace(path)
            return
        except PermissionError:
            # Windows: a reader (a notebook, gnclab status) has state.json open.
            if not _WINDOWS or time.monotonic() > deadline:
                raise
            time.sleep(0.01)


@contextlib.contextmanager
def _lock() -> Iterator[None]:
    """Hold ``progress/state.lock`` while the state is read, changed and saved."""
    path = progress_dir() / "state.lock"
    deadline = time.monotonic() + _LOCK_TIMEOUT
    while True:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except (FileExistsError, PermissionError) as exc:
            # Windows: PermissionError while the last holder deletes the lock.
            if isinstance(exc, PermissionError) and not _WINDOWS:
                raise
            try:
                age = time.time() - path.stat().st_mtime
            except FileNotFoundError:
                continue
            except PermissionError:
                if not _WINDOWS:
                    raise
                age = 0.0
            if age > _STALE_LOCK:
                path.unlink(missing_ok=True)
                continue
            if time.monotonic() > deadline:
                raise StateFileError(
                    f"{path} is held by another gnclab process (a notebook or a "
                    "terminal). Wait for it to finish, then try again. If no other "
                    f"gnclab runs, delete {path}.") from None
            time.sleep(0.005)
        else:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(str(os.getpid()))
            break
    try:
        yield
    finally:
        path.unlink(missing_ok=True)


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

def record_concept(concept: str, correct: bool, day: dt.date | None = None,
                   **detail: Any) -> dict[str, Any]:
    """Update the Leitner box of a concept after one drill answer.

    A correct answer moves the concept up one box only if its review date
    has come. Because every box from 1 up waits at least one day, this
    promotes a concept by at most one box per day.

    ``detail`` goes into the log only (DID-23): ``source`` (drill, review,
    quick, exam), ``kind`` (problem generator), ``given`` (the answer text),
    ``seconds``. The log also gets ``was_due`` and ``box_before``.
    """
    day = day or today()
    with _lock():
        state = load()
        entry = state["concepts"].setdefault(
            concept, {"box": 0, "due": day.isoformat(), "right": 0, "wrong": 0}
        )
        box_before = entry["box"]
        was_due = dt.date.fromisoformat(entry["due"]) <= day
        if correct:
            entry["right"] += 1
            if dt.date.fromisoformat(entry["due"]) <= day:
                entry["box"] = min(entry["box"] + 1, len(INTERVALS) - 1)
                entry["due"] = (day + dt.timedelta(days=INTERVALS[entry["box"]])).isoformat()
        else:
            entry["box"] = 1
            entry["wrong"] += 1
            entry["due"] = (day + dt.timedelta(days=INTERVALS[1])).isoformat()
        entry["last"] = day.isoformat()
        save(state)
        log_event("drill", concept=concept, correct=correct, box=entry["box"],
                  box_before=box_before, was_due=was_due, **detail)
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
    """Record a grader run. ``grader_done`` follows the latest run.

    A run with no checks (``total == 0``) says nothing about the code, so it
    does not change ``grader_done``.
    """
    from gnclab import __version__
    with _lock():
        state = load()
        entry = state["lessons"].setdefault(lesson, {})
        entry["grader"] = {"passed": passed, "total": total, "date": today().isoformat(),
                           "version": __version__}
        if total > 0 and passed == total:
            entry["grader_done"] = today().isoformat()
            entry.setdefault("first_passed", today().isoformat())
        elif total > 0:
            entry.pop("grader_done", None)
        save(state)
        log_event("grader", lesson=lesson, passed=passed, total=total)


def record_derivation(item: str, correct: bool, day: dt.date | None = None) -> None:
    """Record one try of a hand derivation.

    Spaced review (DID-10): a solved derivation gets a Leitner ``box`` and a
    ``due`` date, with the same intervals as the drill concepts. A correct try
    on or after the due date moves it up one box; a wrong try of a solved
    derivation sets it back to box 1. Before the first correct try nothing
    is scheduled. Entries from older versions (no box) wait until the next try.
    """
    day = day or today()
    with _lock():
        state = load()
        entry = state["derivations"].setdefault(item, {"tries": 0})
        entry["tries"] += 1
        if correct:
            entry.setdefault("done", day.isoformat())
            if dt.date.fromisoformat(entry.get("due", day.isoformat())) <= day:
                entry["box"] = min(int(entry.get("box", 0)) + 1, len(INTERVALS) - 1)
                entry["due"] = (day + dt.timedelta(days=INTERVALS[entry["box"]])).isoformat()
        elif "done" in entry:
            _back_to_box_1(entry, day)
        save(state)
        log_event("derivation", item=item, correct=correct, box=entry.get("box"))


def _back_to_box_1(entry: dict[str, Any], day: dt.date) -> None:
    entry["box"] = 1
    entry["due"] = (day + dt.timedelta(days=INTERVALS[1])).isoformat()


def derive_again(item: str, day: dt.date | None = None) -> None:
    """After a failed exam question (DID-10): the derivation comes back tomorrow."""
    day = day or today()
    with _lock():
        state = load()
        _back_to_box_1(state["derivations"].setdefault(item, {"tries": 0}), day)
        save(state)
        log_event("derivation-again", item=item)


def due_derivations(day: dt.date | None = None) -> list[str]:
    """Derivations whose review date has come (oldest first)."""
    day = day or today()
    due = [(e["due"], d) for d, e in load()["derivations"].items()
           if "due" in e and dt.date.fromisoformat(e["due"]) <= day]
    return [d for _, d in sorted(due)]


def record_interview(qid: str, score: int, seconds: float) -> None:
    with _lock():
        state = load()
        entry = state["interview"].setdefault(qid, {"scores": []})
        entry["scores"].append(score)
        entry["last"] = today().isoformat()
        save(state)
        log_event("interview", question=qid, score=score, seconds=round(seconds))


def record_exam(module: str, score: float, kind: str, notes: str, **extra: Any) -> None:
    """Record an exam result. ``extra`` (e.g. the exam format) is stored with it."""
    with _lock():
        state = load()
        entry = {"module": module, "kind": kind, "score": score, "notes": notes,
                 "date": today().isoformat()}
        entry.update(extra)
        state["exams"].append(entry)
        save(state)
        log_event("exam", module=module, kind=kind, score=score, notes=notes, **extra)


def gate_exams(state: dict[str, Any], module: str) -> list[dict[str, Any]]:
    """The module's exams that can open the next module (``GATE_KINDS``), oldest first."""
    return [e for e in state["exams"]
            if e.get("module") == module and e.get("kind", "oral") in GATE_KINDS]


def oral_exams(state: dict[str, Any], module: str) -> list[dict[str, Any]]:
    """The module's oral exams (Claude Code ``/examine``), oldest first."""
    return [e for e in state["exams"]
            if e.get("module") == module and e.get("kind", "oral") == "oral"]


def exam_passed(state: dict[str, Any], module: str) -> bool:
    """True if an exam of a ``GATE_KINDS`` kind scored at least ``PASS_MARK``."""
    return any(e["score"] >= PASS_MARK for e in gate_exams(state, module))
