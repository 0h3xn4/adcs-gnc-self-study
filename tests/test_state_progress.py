"""Self-tests of the progress state, the review queue and `gnclab next`.

Audit findings AUD-04 (review queue), AUD-05 (exam gate), AUD-11 (grader
regression) and AUD-20 (damaged or concurrent state.json).
"""

import datetime as dt
import json
import os
import re
import threading
from pathlib import Path

import pytest

from gnclab import content, progress, state

REPO = Path(__file__).resolve().parents[1]
DAY = dt.date(2026, 1, 1)


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _state_file(tmp_path):
    return tmp_path / "state.json"


# ---- AUD-04: promote only when due, at most one box per day -----------------

def test_two_correct_answers_on_one_day_give_box_1():
    state.record_concept("x", True, DAY)
    e = state.record_concept("x", True, DAY)
    assert e["box"] == 1 and e["due"] == "2026-01-02"
    assert e["right"] == 2


def test_six_correct_answers_in_one_sitting_stay_in_box_1():
    for _ in range(6):
        e = state.record_concept("x", True, DAY)
    assert e["box"] == 1


def test_promotion_follows_the_due_dates():
    state.record_concept("x", True, DAY)                              # box 1, due 01-02
    e = state.record_concept("x", True, DAY + dt.timedelta(days=1))   # due: box 2
    assert e["box"] == 2 and e["due"] == "2026-01-05"
    e = state.record_concept("x", True, DAY + dt.timedelta(days=2))   # early: no change
    assert e["box"] == 2 and e["due"] == "2026-01-05"
    e = state.record_concept("x", True, DAY + dt.timedelta(days=4))   # due: box 3
    assert e["box"] == 3 and e["due"] == "2026-01-12"


def test_wrong_answer_resets_and_a_same_day_retry_does_not_promote():
    state.record_concept("x", True, DAY)
    state.record_concept("x", True, DAY + dt.timedelta(days=1))       # box 2
    e = state.record_concept("x", False, DAY + dt.timedelta(days=4))
    assert e["box"] == 1 and e["due"] == "2026-01-06"
    e = state.record_concept("x", True, DAY + dt.timedelta(days=4))
    assert e["box"] == 1 and e["due"] == "2026-01-06"


def test_retention_is_zero_after_one_sitting():
    mod = content.module("m01")
    for cid in mod.concepts:
        for _ in range(6):
            state.record_concept(cid, True)
    text = progress.status_text()
    block = text.split("Module m02")[0]
    assert f"0/{len(mod.concepts)} concepts in box 3 or higher" in block
    assert "≥ 1 week" not in text


# ---- AUD-05: gate the next module on an oral exam >= pass mark ---------------

def _finish_lessons(module_id):
    """Write a state in which every lesson of the module is done."""
    st = state.load()
    mod = content.module(module_id)
    today = state.today().isoformat()
    for lesson in mod.lessons:
        st["lessons"][lesson.id] = {
            "grader": {"passed": 3, "total": 3, "date": today},
            "grader_done": today, "first_passed": today}
        for cid in lesson.concepts:
            st["concepts"][cid] = {"box": 1, "due": "2999-01-01", "right": 1, "wrong": 0}
    for d in mod.derivations.values():
        st["derivations"][d.id] = {"tries": 1, "done": today}
    state.save(st)


def _next_text():
    return "\n".join(progress.next_steps())


def test_no_exam_keeps_the_module_open():
    _finish_lessons("m01")
    text = _next_text()
    assert "gnclab exam m01" in text and "m02.L1" not in text


def test_failed_oral_exam_does_not_open_the_next_module():
    _finish_lessons("m01")
    state.record_exam("m01", 1.5, "oral", "double cover")
    text = _next_text()
    assert "m02.L1" not in text
    assert "gnclab exam m01" in text
    assert "1.5/10" in text and "7.0" in text


def test_other_exam_kinds_do_not_open_the_next_module():
    _finish_lessons("m01")
    state.record_exam("m01", 9.0, "project", "")
    state.record_exam("m01", 9.0, "mock-interview", "")
    assert "m02.L1" not in _next_text()


@pytest.mark.parametrize("score", [7.0, 9.5])
def test_passed_oral_exam_opens_the_next_module(score):
    _finish_lessons("m01")
    state.record_exam("m01", 5.0, "oral", "")
    state.record_exam("m01", score, "oral", "")
    assert "m02.L1" in _next_text()


def test_status_shows_pass_or_fail():
    state.record_exam("m01", 6.9, "oral", "")
    block = progress.status_text().split("Module m02")[0]
    assert "FAIL" in block and "PASS" not in block
    state.record_exam("m01", 8.0, "oral", "")
    block = progress.status_text().split("Module m02")[0]
    assert "PASS" in block
    md = progress.status_text(markdown=True).split("Module m02")[0]
    assert "PASS" in md


def test_examiner_skill_uses_the_same_pass_mark():
    skill = (REPO / ".claude" / "skills" / "examine" / "SKILL.md").read_text(encoding="utf-8")
    marks = re.findall(r"Pass mark:\s*([0-9]+(?:\.[0-9]+)?)", skill)
    assert marks and all(float(m) == state.PASS_MARK for m in marks)


# ---- AUD-11: grader_done means "latest run passed" ---------------------------

def test_grader_regression_clears_done():
    state.record_grader("m01.L1", 10, 10)
    state.record_grader("m01.L1", 3, 10)
    lesson = content.lesson("m01.L1")
    s = progress.lesson_status(lesson, state.load())
    assert not s["grader_done"]
    assert s["regressed"]
    assert not progress.lesson_done(s)
    text = _next_text()
    assert "m01.L1" in text and "3/10" in text and "passed" in text
    assert "REGRESSED" in progress.status_text()


def test_grader_pass_after_regression_is_done_again():
    state.record_grader("m01.L1", 10, 10)
    state.record_grader("m01.L1", 3, 10)
    state.record_grader("m01.L1", 10, 10)
    s = progress.lesson_status(content.lesson("m01.L1"), state.load())
    assert s["grader_done"] and not s["regressed"]


def test_grader_run_that_ran_nothing_changes_nothing():
    state.record_grader("m01.L1", 10, 10)
    state.record_grader("m01.L1", 0, 0)
    s = progress.lesson_status(content.lesson("m01.L1"), state.load())
    assert s["grader_done"]


def test_grader_records_the_version():
    from gnclab import __version__
    state.record_grader("m01.L1", 1, 2)
    assert state.load()["lessons"]["m01.L1"]["grader"]["version"] == __version__


def _v1_state():
    return {
        "version": 1, "concepts": {}, "derivations": {}, "interview": {}, "exams": [],
        "lessons": {
            "m01.L1": {"grader": {"passed": 3, "total": 10, "date": "2026-02-01"},
                       "grader_done": "2026-01-15"},
            "m01.L2": {"grader": {"passed": 8, "total": 8, "date": "2026-02-02"},
                       "grader_done": "2026-01-20"},
            "m01.L3": {"grader": {"passed": 1, "total": 5, "date": "2026-02-03"}},
        },
    }


def test_version_1_state_is_migrated(tmp_path):
    raw = json.dumps(_v1_state(), indent=2)
    _state_file(tmp_path).write_text(raw, encoding="utf-8")
    st = state.load()
    assert st["version"] == state.STATE_VERSION == 2
    l1, l2, l3 = (st["lessons"][k] for k in ("m01.L1", "m01.L2", "m01.L3"))
    assert "grader_done" not in l1 and l1["first_passed"] == "2026-01-15"
    assert l2["grader_done"] == "2026-02-02" and l2["first_passed"] == "2026-01-20"
    assert "grader_done" not in l3 and "first_passed" not in l3
    # The original file is kept unchanged as a backup.
    assert (tmp_path / "state.v1.json.bak").read_text(encoding="utf-8") == raw
    assert _state_file(tmp_path).read_text(encoding="utf-8") == raw
    state.record_grader("m01.L3", 5, 5)
    assert json.loads(_state_file(tmp_path).read_text(encoding="utf-8"))["version"] == 2
    assert (tmp_path / "state.v1.json.bak").read_text(encoding="utf-8") == raw


def test_newer_state_format_is_refused(tmp_path):
    _state_file(tmp_path).write_text(json.dumps({"version": 99}), encoding="utf-8")
    with pytest.raises(state.StateFileError, match="newer"):
        state.load()


# ---- AUD-20: damaged state.json, backup, concurrent writes --------------------

def test_truncated_state_gives_a_clear_error(tmp_path):
    state.record_concept("x", True, DAY)
    path = _state_file(tmp_path)
    path.write_text(path.read_text(encoding="utf-8")[:20], encoding="utf-8")
    with pytest.raises(state.StateFileError) as exc:
        state.load()
    msg = str(exc.value)
    assert str(path) in msg and "state.json.bak" in msg and "log.jsonl" in msg


def test_merge_conflict_is_named(tmp_path):
    _state_file(tmp_path).write_text(
        '{\n<<<<<<< HEAD\n "version": 2\n=======\n "version": 1\n>>>>>>> other\n}\n',
        encoding="utf-8")
    with pytest.raises(state.StateFileError, match="merge conflict"):
        state.load()


@pytest.mark.parametrize("cmd", [["next"], ["status"], ["review"]])
def test_cli_reports_a_damaged_state_without_traceback(tmp_path, capsys, cmd):
    from gnclab.cli import main
    _state_file(tmp_path).write_text("{not json", encoding="utf-8")
    assert main(cmd) == 2
    err = capsys.readouterr().err
    assert "state.json" in err and "Traceback" not in err


def test_save_keeps_the_previous_state(tmp_path):
    state.record_concept("a", True, DAY)
    first = _state_file(tmp_path).read_text(encoding="utf-8")
    state.record_concept("b", True, DAY)
    assert (tmp_path / "state.json.bak").read_text(encoding="utf-8") == first


def test_concurrent_writers_lose_no_update():
    n_threads, n_each = 4, 25
    barrier = threading.Barrier(n_threads)
    errors = []

    def work():
        try:
            barrier.wait()
            for _ in range(n_each):
                state.record_derivation("m01.D1", False)
        except Exception as exc:   # pragma: no cover - reported below
            errors.append(exc)

    threads = [threading.Thread(target=work) for _ in range(n_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert not errors
    assert state.load()["derivations"]["m01.D1"]["tries"] == n_threads * n_each


def test_stale_lock_is_removed(tmp_path):
    import os
    import time
    lock = tmp_path / "state.lock"
    lock.write_text("12345", encoding="utf-8")
    old = time.time() - 3600
    os.utime(lock, (old, old))
    state.record_concept("x", True, DAY)
    assert state.load()["concepts"]["x"]["box"] == 1
    assert not lock.exists()


def test_windows_busy_lock_and_state_file_are_retried(monkeypatch):
    """On Windows, creating the lock while its last holder deletes it, or
    replacing state.json while a reader has it open, raises PermissionError
    for a moment. The save must wait and succeed, not fail."""
    monkeypatch.setattr(state, "_WINDOWS", True)
    real_open, real_replace = os.open, Path.replace
    busy = {"open": 2, "replace": 2}

    def flaky_open(path, *args, **kw):
        if str(path).endswith("state.lock") and busy["open"]:
            busy["open"] -= 1
            raise PermissionError(13, "Permission denied")
        return real_open(path, *args, **kw)

    def flaky_replace(self, target):
        if busy["replace"]:
            busy["replace"] -= 1
            raise PermissionError(13, "Permission denied")
        return real_replace(self, target)

    monkeypatch.setattr(state.os, "open", flaky_open)
    monkeypatch.setattr(Path, "replace", flaky_replace)
    state.record_derivation("m01.D1", False)
    assert busy == {"open": 0, "replace": 0}
    assert state.load()["derivations"]["m01.D1"]["tries"] == 1


def test_permission_error_is_not_retried_elsewhere(monkeypatch):
    monkeypatch.setattr(state, "_WINDOWS", False)

    def denied(path, *args, **kw):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(state.os, "open", denied)
    with pytest.raises(PermissionError):
        state.record_derivation("m01.D1", False)


# ---- VIS-40: terminal output fits an 80-column terminal ----------------------------

def _columns(line: str) -> int:
    import unicodedata
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in line)


@pytest.mark.parametrize("columns", [80, 100])
def test_status_fits_the_terminal(columns):
    state.record_grader("m01.L1", 10, 10)
    state.record_grader("m01.L1", 3, 10)            # a REGRESSED row is the widest
    lines = progress.status_text(columns=columns).splitlines()
    assert max(_columns(line) for line in lines) <= columns
    assert "REGRESSED" in "\n".join(lines)


def test_next_wraps_under_the_text(capsys, monkeypatch):
    from gnclab import cli
    state.record_grader("m01.L1", 10, 10)
    state.record_grader("m01.L1", 3, 10)            # its reason line is about 150 characters
    monkeypatch.setenv("COLUMNS", "80")
    cli.main(["next"])
    lines = capsys.readouterr().out.splitlines()
    assert max(_columns(line) for line in lines) <= 80
    reason = next(i for i, line in enumerate(lines) if "a later change" in line or "m01.L1 Frames" in line)
    assert lines[reason].startswith(("1. ", "2. ")) and lines[reason + 1].startswith("   ")


# ---- DID-17: a lesson is learned only after a pass after a delay ------------------------

def _practise_l1(day):
    """Grader passed, derivations done, every m01.L1 concept right once, all on ``day``."""
    lesson = content.lesson("m01.L1")
    state.record_grader(lesson.id, 3, 3)
    st = state.load()
    for d in content.module("m01").derivations.values():
        if d.lesson == lesson.id:
            st["derivations"][d.id] = {"tries": 1, "done": day.isoformat()}
    state.save(st)
    for cid in lesson.concepts:
        state.record_concept(cid, True, day)
    return lesson


def test_one_sitting_gives_practised_not_learned(monkeypatch):
    monkeypatch.setattr(state, "today", lambda: DAY)
    lesson = _practise_l1(DAY)
    for _ in range(3):                                    # more answers on the same day
        for cid in lesson.concepts:
            state.record_concept(cid, True, DAY)
    s = progress.lesson_status(lesson, state.load())
    assert progress.lesson_done(s) and not progress.lesson_learned(s)
    assert progress.lesson_mark(s) == "practised"
    assert s["due"] == [] and s["review_on"] == "2026-01-02"
    block = progress.status_text().split("Module m02")[0]
    assert "Learned: 0/4 lessons" in block and "🟦 m01.L1" in block


def test_pass_on_the_review_day_gives_learned(monkeypatch):
    lesson = _practise_l1(DAY)
    later = DAY + dt.timedelta(days=1)
    monkeypatch.setattr(state, "today", lambda: later)
    s = progress.lesson_status(lesson, state.load())
    assert s["due"] == lesson.concepts                    # shown as due, not as learned
    assert "due for review: m01.L1" in progress.status_text()
    for cid in lesson.concepts:
        state.record_concept(cid, True, later)
    s = progress.lesson_status(lesson, state.load())
    assert progress.lesson_mark(s) == "learned" and s["due"] == [] and s["review_on"] is None
    assert "Learned: 1/4 lessons" in progress.status_text().split("Module m02")[0]
    md = progress.status_text(markdown=True)
    assert "| Learned |" in md and "✅ m01.L1" in md


def test_a_wrong_review_answer_takes_learned_away(monkeypatch):
    lesson = _practise_l1(DAY)
    later = DAY + dt.timedelta(days=1)
    for cid in lesson.concepts:
        state.record_concept(cid, True, later)
    state.record_concept(lesson.concepts[0], False, DAY + dt.timedelta(days=4))
    monkeypatch.setattr(state, "today", lambda: DAY + dt.timedelta(days=4))
    s = progress.lesson_status(lesson, state.load())
    assert progress.lesson_mark(s) == "practised" and s["review_on"] == "2026-01-06"


def test_marks_started_and_new():
    s = progress.lesson_status(content.lesson("m01.L2"), state.load())
    assert progress.lesson_mark(s) == "new"
    state.record_concept("m01.euler321", False)
    s = progress.lesson_status(content.lesson("m01.L2"), state.load())
    assert progress.lesson_mark(s) == "started"


# ---- DID-10: derivations and exam misses come back -------------------------------------

def test_a_solved_derivation_gets_a_review_date(monkeypatch, tmp_path):
    import datetime as dt
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import state
    d0 = dt.date(2026, 3, 1)
    state.record_derivation("m01.D1", False, d0)              # not solved yet: nothing scheduled
    assert "due" not in state.load()["derivations"]["m01.D1"]
    state.record_derivation("m01.D1", True, d0)
    e = state.load()["derivations"]["m01.D1"]
    assert (e["box"], e["due"], e["done"]) == (1, "2026-03-02", "2026-03-01")
    assert state.due_derivations(d0) == [] and state.due_derivations(dt.date(2026, 3, 2)) == ["m01.D1"]
    state.record_derivation("m01.D1", True, dt.date(2026, 3, 2))
    assert state.load()["derivations"]["m01.D1"]["box"] == 2
    state.record_derivation("m01.D1", False, dt.date(2026, 3, 6))   # wrong review: box 1
    e = state.load()["derivations"]["m01.D1"]
    assert (e["box"], e["due"], e["done"]) == (1, "2026-03-07", "2026-03-01")


def test_old_derivation_entries_still_load_and_are_not_due(monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import state
    st = state.load()
    st["derivations"]["m01.D1"] = {"tries": 2, "done": "2026-01-01"}
    state.save(st)
    assert state.due_derivations() == []


def test_exam_misses_come_back_sooner(monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import exam, state
    rows = [{"kind": "drill", "id": "m01.elementary", "points": 0, "most": 1},
            {"kind": "drill", "id": "m01.composition", "points": 1, "most": 1},
            {"kind": "derive", "id": "m01.D1", "points": 0, "most": 1},
            {"kind": "check", "id": "m01.C1", "points": 0, "most": 1}]
    exam.record({"module": "m01", "score": 2.0, "notes": "", "points": 1, "most": 4, "rows": rows})
    st = state.load()
    assert st["concepts"]["m01.elementary"]["box"] == 1 and "m01.composition" not in st["concepts"]
    assert st["derivations"]["m01.D1"]["box"] == 1
    assert "m01.D1" not in state.due_derivations()             # tomorrow, not today
    assert len(st["exams"]) == 1


def test_review_lists_due_derivations(monkeypatch, tmp_path, capsys):
    import datetime as dt
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import drills, progress, state
    state.derive_again("m01.D4", state.today() - dt.timedelta(days=2))
    drills.review()
    out = capsys.readouterr().out
    assert "Derive again on paper (1 due)" in out and "gnclab derive m01.D4   (m01.L3)" in out
    assert "1 derivation(s) due" in progress.next_steps()[0]
