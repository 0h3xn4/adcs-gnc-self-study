"""Tool tests of the offline module exam (`gnclab exam`, gnclab/exam.py).

SPOILER WARNING: these tests use the exam answers.
"""

from __future__ import annotations

import re

import numpy as np
import pytest

from gnclab import cli, content, exam, progress, state
from gnclab.model import Module


def _right(q: exam.Question) -> str:
    """A correct answer for a question (tests only)."""
    if q.kind == "drill":
        return ", ".join(repr(float(x)) for x in np.atleast_1d(q._secret.answer))
    if q.kind == "derive":
        return content.derivation(q.id).target
    return "".join("T" if t else "F" for t in q._secret)


def _wrong(q: exam.Question) -> str:
    if q.kind == "drill":
        return ", ".join(repr(float(x) * 3 + 7) for x in np.atleast_1d(q._secret.answer))
    if q.kind == "derive":
        return "12345"
    return "".join("F" if t else "T" for t in q._secret)


# ---- the question bank --------------------------------------------------------

@pytest.mark.parametrize("mod", content.MODULES.values(), ids=lambda m: m.id)
def test_every_module_has_enough_valid_statement_sets(mod: Module):
    assert len(mod.checks) >= 2 * exam.CHECKS
    lessons = {les.id for les in mod.lessons}
    assert {c.lesson for c in mod.checks.values()} == lessons, "every lesson has a set"
    texts = set()
    for cid, c in mod.checks.items():
        assert re.fullmatch(rf"{mod.id}\.C\d+", cid) and c.id == cid
        assert c.lesson in lessons
        trues = sum(t for t, _ in c.statements)
        assert trues >= 2 and len(c.statements) - trues >= 2, cid
        for _, text in c.statements:
            assert text.endswith(".") and len(text) > 15, (cid, text)
            assert text not in texts, f"duplicate statement {text!r}"
            texts.add(text)
        assert c.topic and c.stem


@pytest.mark.parametrize("mod", content.MODULES.values(), ids=lambda m: m.id)
def test_every_module_has_enough_drills_and_derivations(mod: Module):
    assert len(mod.concepts) >= exam.DRILLS
    assert len(mod.derivations) >= exam.DERIVATIONS


def test_no_statement_states_a_derivation_target():
    """The exam also asks the derivations: a statement must not give one away."""
    for mod in content.MODULES.values():
        targets = {d.target.replace(" ", "") for d in mod.derivations.values()}
        for c in mod.checks.values():
            for _, text in c.statements:
                flat = text.replace(" ", "")
                assert not any(t in flat for t in targets if len(t) > 4), (c.id, text)


def test_check_ids_resolve():
    assert content.check("M1.c1").id == "m01.C1"
    with pytest.raises(content.UnknownId):
        content.check("m01.C99")


# ---- building an exam -----------------------------------------------------------

@pytest.mark.parametrize("mid", list(content.MODULES))
def test_exam_has_the_documented_mix(mid):
    qs = exam.build(mid, st={}, seed=3)
    kinds = [q.kind for q in qs]
    assert len(qs) == exam.DRILLS + exam.DERIVATIONS + exam.CHECKS == 10
    assert kinds.count("drill") == exam.DRILLS
    assert kinds.count("derive") == exam.DERIVATIONS
    assert kinds.count("check") == exam.CHECKS
    assert [q.n for q in qs] == list(range(1, 11))
    assert len({q.id for q in qs if q.kind != "drill"}) == exam.DERIVATIONS + exam.CHECKS
    for q in qs:
        if q.kind == "check":
            truths = q._secret
            assert len(q.statements) == exam.STATEMENTS == len(truths)
            assert any(truths) and not all(truths)


def test_same_seed_same_exam_and_different_seeds_differ():
    a = [(q.kind, q.id, q.prompt, tuple(q.statements)) for q in exam.build("m03", st={}, seed=5)]
    b = [(q.kind, q.id, q.prompt, tuple(q.statements)) for q in exam.build("m03", st={}, seed=5)]
    c = [(q.kind, q.id, q.prompt, tuple(q.statements)) for q in exam.build("m03", st={}, seed=6)]
    assert a == b and a != c


def test_weak_concepts_are_always_asked():
    mod = content.module("m05")
    ids = list(mod.concepts)
    st = {"concepts": {cid: {"box": 4, "right": 9, "wrong": 0} for cid in ids}}
    weak = [ids[3], ids[11]]
    for cid in weak:
        st["concepts"][cid] = {"box": 1, "right": 1, "wrong": 6}
    for seed in range(20):
        drilled = {q.id for q in exam.build("m05", st=st, seed=seed) if q.kind == "drill"}
        assert set(weak) <= drilled


def test_statement_sets_come_from_different_lessons():
    for seed in range(20):
        lessons = [q.lesson for q in exam.build("m01", st={}, seed=seed) if q.kind == "check"]
        assert len(set(lessons)) == exam.CHECKS


def test_public_view_holds_no_answer():
    for q in exam.build("m02", st={}, seed=1):
        pub = q.public()
        assert "_secret" not in pub and set(pub) == {
            "n", "kind", "id", "prompt", "hint", "size", "statements"}
        if q.kind == "derive":
            assert content.derivation(q.id).target not in str(pub)


# ---- grading ------------------------------------------------------------------

def test_grading_right_wrong_and_unknown():
    for q in exam.build("m01", st={}, seed=11):
        assert exam.grade(q, _right(q)) == exam.POINTS, (q.kind, q.id)
        assert exam.grade(q, _wrong(q)) == 0, (q.kind, q.id)
        assert exam.grade(q, "?") == 0
        assert exam.grade(q, "I don't know") == 0


def test_statement_set_partial_credit():
    q = next(q for q in exam.build("m04", st={}, seed=2) if q.kind == "check")
    marks = ["T" if t else "F" for t in q._secret]
    assert exam.grade(q, " ".join(marks)) == 2
    one_off = marks.copy()
    one_off[0] = "F" if marks[0] == "T" else "T"
    assert exam.grade(q, "".join(one_off)) == 1
    unknown = marks.copy()
    unknown[2] = "?"
    assert exam.grade(q, ",".join(unknown).lower()) == 1
    two_off = one_off.copy()
    two_off[1] = "F" if marks[1] == "T" else "T"
    assert exam.grade(q, "".join(two_off)) == 0


@pytest.mark.parametrize("text", ["TF", "TFTFT", "TXFF", "maybe"])
def test_unreadable_statement_marks_are_asked_again(text):
    q = next(q for q in exam.build("m04", st={}, seed=2) if q.kind == "check")
    with pytest.raises(exam.Unreadable):
        exam.grade(q, text)


def test_unreadable_numbers_and_expressions_are_asked_again():
    qs = exam.build("m01", st={}, seed=4)
    drill = next(q for q in qs if q.kind == "drill")
    with pytest.raises(exam.Unreadable):
        exam.grade(drill, "one point two")
    with pytest.raises(exam.Unreadable):
        exam.grade(drill, ", ".join(["1"] * (drill.size + 1)))
    derive = next(q for q in qs if q.kind == "derive")
    with pytest.raises(exam.Unreadable):
        exam.grade(derive, "sin(")
    with pytest.raises(exam.Unreadable):
        exam.grade(derive, "nosuchsymbol + 1")
    with pytest.raises(exam.Unreadable):
        exam.grade(derive, "")


def test_exact_derivations_refuse_decimals_unscored():
    d = next(d for m in content.MODULES.values() for d in m.derivations.values()
             if d.mode == "exact")
    q = exam._derivation(content.module_of(d.id), d.id)
    with pytest.raises(exam.Unreadable, match="exact"):
        exam.grade(q, f"0.5 + 0.1*{d.symbols[0]}")


def test_score_rounding_matches_the_app():
    assert exam.score_of(14, 20) == 7.0
    assert exam.score_of(13, 20) == 6.5
    assert exam.score_of(1, 16) == 0.6      # 0.625 -> 0.6 (JS Math.round(6.25) = 6)
    assert exam.score_of(3, 16) == 1.9      # 1.875 -> 1.9
    assert exam.score_of(0, 0) == 0.0


# ---- result, recording and the gate ----------------------------------------------

def _finish_lessons(mid):
    for lesson in content.module(mid).lessons:
        state.record_grader(lesson.id, 5, 5)
        for d in content.module(mid).derivations.values():
            if d.lesson == lesson.id:
                state.record_derivation(d.id, True)
        for c in lesson.concepts:
            state.record_concept(c, True)


def _answers(qs, good: int):
    """Right answers for the first ``good`` questions, wrong for the rest."""
    return iter([_right(q) if i < good else _wrong(q) for i, q in enumerate(qs)])


def test_a_passed_exam_opens_the_next_module(capsys):
    _finish_lessons("m01")
    assert "gnclab exam m01" in "\n".join(progress.next_steps())
    qs = exam.build("m01", seed=21)
    answers = _answers(qs, 7)
    res = exam.run("m01", seed=21, input_fn=lambda _: next(answers))
    assert res["score"] == 7.0 and res["passed"]
    st = state.load()
    entry = st["exams"][-1]
    assert entry["kind"] == "exam" and entry["score"] == 7.0 and entry["format"] == exam.FORMAT
    assert entry["points"] == 14 and entry["most"] == 20
    assert state.exam_passed(st, "m01")
    assert "m02.L1" in "\n".join(progress.next_steps())
    out = capsys.readouterr().out
    assert "PASS" in out


def test_a_failed_exam_keeps_the_module_closed_and_names_gaps(capsys):
    _finish_lessons("m01")
    qs = exam.build("m01", seed=22)
    answers = _answers(qs, 6)
    res = exam.run("m01", seed=22, input_fn=lambda _: next(answers))
    assert res["score"] == 6.0 and not res["passed"]
    missed = [q for q in qs[6:]]
    assert res["gaps"] == list(dict.fromkeys(q.topic for q in missed))
    assert state.load()["exams"][-1]["notes"] == ", ".join(res["gaps"])
    text = "\n".join(progress.next_steps())
    assert "m02.L1" not in text and "gnclab exam m01" in text and "6.0/10" in text
    out = capsys.readouterr().out
    assert "Not passed" in out and "Re-read" in out


def test_no_feedback_before_the_end(capsys):
    qs = exam.build("m02", seed=8)
    answers = _answers(qs, 5)
    printed_before_end = []

    def answer(_):
        printed_before_end.append(capsys.readouterr().out)
        return next(answers)

    exam.run("m02", seed=8, input_fn=answer)
    during = "".join(printed_before_end)
    for word in ("✓", "✗", "correct", "expected", "why:", "/2", "/10 ("):
        assert word not in during
    for q in qs:
        if q.kind == "drill":
            assert exam.answers.fmt(q._secret.answer, q._secret.atol, q._secret.rtol) not in during


def test_stopping_records_nothing(capsys):
    calls = iter(["?", "q"])
    assert exam.run("m01", seed=1, input_fn=lambda _: next(calls)) is None
    assert state.load()["exams"] == []
    assert "Nothing is recorded" in capsys.readouterr().out


def test_end_of_input_records_nothing():
    def eof(_):
        raise EOFError
    assert exam.run("m01", seed=1, input_fn=eof) is None
    assert state.load()["exams"] == []


def test_unreadable_answer_is_asked_again_without_a_score(capsys):
    qs = exam.build("m06", seed=9)
    first = qs[0]
    answers = iter(["%%%"] + [_right(q) for q in qs])
    res = exam.run("m06", seed=9, input_fn=lambda _: next(answers), save=False)
    assert res["score"] == 10.0
    assert "Not scored; try again" in capsys.readouterr().out
    assert first.n == 1


@pytest.mark.parametrize("kind,opens", [("exam", True), ("oral", True), ("written", True),
                                        ("project", False), ("mock-interview", False),
                                        ("derivation", False)])
def test_gate_kinds(kind, opens):
    state.record_exam("m01", 9.0, kind, "")
    assert state.exam_passed(state.load(), "m01") is opens


def test_status_shows_the_offline_exam():
    state.record_exam("m01", 6.5, "exam", "gimbal lock")
    block = progress.status_text().split("Module m02")[0]
    assert "Module exam: FAIL" in block
    state.record_exam("m01", 8.5, "exam", "")
    block = progress.status_text().split("Module m02")[0]
    assert "Module exam: PASS, best 8.5/10" in block


def test_cli_exam_command(monkeypatch, capsys):
    qs = exam.build("m07", seed=31)
    answers = _answers(qs, 10)
    monkeypatch.setattr("builtins.input", lambda _="": next(answers))
    assert cli.main(["exam", "m7", "--seed", "31"]) == 0
    assert state.load()["exams"][-1]["score"] == 10.0
    answers = _answers(qs, 0)
    assert cli.main(["exam", "m07", "--seed", "31"]) == 1
    assert "Unknown module" in _cli_error(capsys, ["exam", "m42"])


def _cli_error(capsys, argv):
    with pytest.raises(SystemExit):
        cli.main(argv)
    return capsys.readouterr().err


def test_next_steps_need_no_claude():
    _finish_lessons("m01")
    text = "\n".join(progress.next_steps())
    assert "/examine" not in text and "Claude" not in text
