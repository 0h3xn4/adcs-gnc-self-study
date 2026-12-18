"""Command line input, drills, review, interview and ids (audit low findings).

SPOILER WARNING: some tests build derivation answers from the targets.
"""

from __future__ import annotations

import time

import numpy as np
import pytest
import sympy as sp

from gnclab import answers, content, drills, interview, progress, safeparse, state
from gnclab.cli import main
from gnclab.derive import derive


def _all_problems(seeds=range(8)):
    for mod in content.MODULES.values():
        for concept in mod.concepts.values():
            for gen in concept.generators:
                for seed in seeds:
                    yield gen.__name__, gen(np.random.default_rng(seed))


# ---- AUD-21: ids ------------------------------------------------------------

@pytest.mark.parametrize("given,want", [
    ("m01.L1", "m01.L1"), ("M1.l1", "m01.L1"), (" m01.l2 ", "m01.L2"),
    ("m3.d2", "m03.D2"), ("M01", "m01"), ("m01.Quat-Error", "m01.quat-error"),
])
def test_normalize_id(given, want):
    assert content.normalize_id(given) == want


def test_ids_with_case_slips_are_found():
    assert content.lesson("M1.l3").id == "m01.L3"
    assert content.concept("M01.QUAT-ERROR").id == "m01.quat-error"
    assert content.derivation("m1.d1").id == "m01.D1"
    assert content.module("m1").id == "m01"


def test_unknown_ids_raise_a_normal_exception_with_close_matches():
    with pytest.raises(content.UnknownId, match="m01.quat-error"):
        content.concept("m01.quat-eror")
    with pytest.raises(LookupError):
        content.lesson("m77.L1")
    with pytest.raises(content.UnknownId, match="m01.L1, m01.L2"):
        content.lesson("m01")          # a module where a lesson is needed


def test_cli_unknown_id_is_one_line_not_a_traceback(capsys):
    assert main(["drill", "m01.nonsense"]) == 2
    err = capsys.readouterr().err
    assert err.startswith("gnclab: Unknown concept 'm01.nonsense'.")
    assert "Traceback" not in err and len(err.strip().splitlines()) == 1


def test_review_skips_ids_that_this_version_does_not_have(monkeypatch, capsys):
    state.record_concept("m01.renamed-in-a-later-version", False)
    state.record_concept("m01.quat-def", False)
    later = state.today() + __import__("datetime").timedelta(days=2)
    monkeypatch.setattr(state, "today", lambda: later)
    replies = iter(["q"])
    monkeypatch.setattr("builtins.input", lambda *_: next(replies))
    drills.review()
    out = capsys.readouterr().out
    assert "m01.renamed-in-a-later-version" in out and "Skipped 1 concept id" in out
    assert "1 concept(s) due" in out
    assert "(1 concept(s) due" in progress.next_steps()[0]


# ---- AUD-39: skip does not score ---------------------------------------------

def test_skip_is_not_scored_and_keeps_the_queue(capsys):
    right, total = drills.run_concepts(["m01.quat-def"], input_fn=lambda _: "skip")
    assert (right, total) == (0, 0)
    assert "m01.quat-def" not in state.load()["concepts"]
    assert "skipped, not scored" in capsys.readouterr().out


# ---- AUD-42: stop with q, Ctrl-C or end of input ------------------------------

@pytest.mark.parametrize("stop", ["q", EOFError, KeyboardInterrupt])
def test_drill_stops_and_keeps_saved_answers(stop, capsys):
    calls = iter(["0", stop])

    def reply(_):
        item = next(calls)
        if isinstance(item, type):
            raise item
        return item

    right, total = drills.run_concepts(["m01.euler321", "m01.composition", "m01.gimbal-lock"],
                                       input_fn=reply)
    assert total == 1
    assert "Stopped. 1 answer(s) saved." in capsys.readouterr().out
    assert set(state.load()["concepts"]) == {"m01.euler321"}


def test_cli_ctrl_c_prints_a_line_not_a_traceback(monkeypatch, capsys):
    def interrupt(*_):
        raise KeyboardInterrupt
    monkeypatch.setattr("builtins.input", interrupt)
    assert main(["derive", "m01.D1"]) == 1
    assert "Stopped" in capsys.readouterr().out


def test_interview_q_stops_and_wrong_score_says_what_to_type(monkeypatch, capsys):
    replies = iter(["", "5", "1", "q"])
    monkeypatch.setattr("builtins.input", lambda *_: next(replies))
    interview.run(["m02"], n=2, seconds=60, seed=0)
    out = capsys.readouterr().out
    assert "(type 0, 1 or 2; q stops)" in out
    assert "Stopped. 1 score(s) saved." in out
    assert "/mock-interview m02" in out           # AUD-44: names the drilled module


def test_interview_says_when_time_is_up(monkeypatch, capsys):
    def slow(*_):
        time.sleep(1.3)
        return "2"
    monkeypatch.setattr("builtins.input", slow)
    interview.run(["m01"], n=1, seconds=1, seed=0)
    out = capsys.readouterr().out
    assert "1 s are up" in out and "over time" in out


# ---- AUD-49 and AUD-42: safe parsing, readable messages ------------------------

@pytest.mark.parametrize("text", [
    "__import__('os').system('echo CODE_RAN')",
    "phi.subs(phi, 1)", "(1).real", "lambda: 1", "9^9^9^9", "9**9**9",
    "x" * (safeparse.MAX_LENGTH + 1), "open(phi)",
])
def test_parser_refuses_code_and_huge_powers(text):
    start = time.monotonic()
    with pytest.raises(safeparse.ParseError):
        safeparse.parse(text, {"phi": sp.Symbol("phi"), "sin": sp.sin})
    assert time.monotonic() - start < 2


def test_derive_does_not_run_code(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert derive("m01.D1", "__import__('pathlib').Path('RAN').touch() or phi") is False
    assert not (tmp_path / "RAN").exists()
    assert "Could not read" in capsys.readouterr().out


def test_derive_missing_star_gets_one_line_hint(capsys):
    assert derive("m01.D1", "2 phi") is False
    out = capsys.readouterr().out.strip()
    assert len(out.splitlines()) == 1 and "2*phi" in out and "Sympify" not in out
    assert "m01.D1" not in state.load()["derivations"]


@pytest.mark.parametrize("text,value", [
    ("30 deg", np.pi / 6), ("30deg", np.pi / 6), ("1.5e-3", 1.5e-3), ("-2^2", -4.0),
])
def test_answer_parse_accepts_deg_suffix_and_numbers(text, value):
    assert np.allclose(answers.parse(text), [value])


@pytest.mark.parametrize("text", ["__import__('os')", "x", "sqrt(-1)", "1/0"])
def test_answer_parse_errors_are_answer_errors(text):
    with pytest.raises(answers.AnswerError):
        answers.parse(text)


# ---- AUD-37: decimals in exact mode --------------------------------------------

def test_exact_mode_decimals_get_their_own_message(capsys):
    exact = [d for m in content.MODULES.values() for d in m.derivations.values()
             if d.mode == "exact"]
    assert exact
    for item in exact:
        target = sp.sympify(item.target, locals={n: sp.Symbol(n) for n in item.symbols})
        decimal = str(target.evalf(17))
        if not target.evalf(17).atoms(sp.Float):
            continue
        assert derive(item.id, decimal, record=False) is False
        out = capsys.readouterr().out
        assert "exact fractions" in out and "closed form" not in out


# ---- AUD-34: angles wrap around ---------------------------------------------

def test_matches_with_period_compares_on_the_circle():
    assert answers.matches(180.0, -179.995, atol=0.01, rtol=0.0, period=360)
    assert answers.matches(0.002, 359.995, atol=0.01, rtol=0.0, period=360)
    assert not answers.matches(180.0, -179.995, atol=0.01, rtol=0.0)
    assert not answers.matches(10.0, 190.0, atol=0.01, rtol=0.0, period=360)
    assert answers.matches([-1.0, 180.0], [1.0, 179.995], atol=0.01, rtol=0.0,
                           sign_ambiguous=False, period=360) is False


def test_every_wrapped_angle_drill_sets_a_period():
    missing = sorted({name for name, p in _all_problems()
                      if p.unit == "deg" and ("0..360" in p.prompt or "-180..180" in p.prompt)
                      and p.period != 360})
    assert missing == []


# ---- AUD-47: one index wording ------------------------------------------------

def test_drill_prompts_use_row_column_wording():
    old = sorted({name for name, p in _all_problems(range(3)) if "element (" in p.prompt})
    assert old == []


# ---- AUD-43: options are checked -----------------------------------------------

@pytest.mark.parametrize("argv", [
    ["exam-log", "m99", "5"], ["exam-log", "m01", "42"], ["exam-log", "m01", "-3"],
    ["drill", "-r", "0", "m01.L1"], ["drill", "-r", "-5", "m01.L1"],
    ["review", "-n", "0"], ["interview", "-n", "0"], ["interview", "-t", "-5"],
    ["interview", "m77"], ["lessons", "--module", "m99"],
])
def test_bad_options_are_refused(argv, capsys):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2
    assert state.load()["exams"] == []


def test_exam_log_stores_the_canonical_module_id():
    assert main(["exam-log", "M1", "7.5"]) == 0
    assert state.load()["exams"][-1]["module"] == "m01"


def test_review_says_how_many_are_due_beyond_the_limit(monkeypatch, capsys):
    for cid in list(content.module("m01").concepts)[:4]:
        state.record_concept(cid, False)
    later = state.today() + __import__("datetime").timedelta(days=2)
    monkeypatch.setattr(state, "today", lambda: later)
    monkeypatch.setattr("builtins.input", lambda *_: "q")
    drills.review(limit=2)
    assert "2 of 4 due concepts now" in capsys.readouterr().out


# ---- AUD-46: status columns ----------------------------------------------------

def test_status_columns_line_up():
    rows = [line for line in progress.status_text().splitlines() if " grader " in line]
    assert len({line.index(" grader ") for line in rows}) == 1
    assert max(len(line) for line in rows) <= 120


# ---- AUD-51: reset deletes only gnclab files ------------------------------------

def test_reset_keeps_other_files_and_folders(tmp_path, monkeypatch, capsys):
    from gnclab.paths import progress_dir
    monkeypatch.setenv("GNCLAB_ROOT", str(tmp_path))
    state.record_concept("m01.quat-def", True)
    folder = progress_dir()
    (folder / "my-notes.txt").write_text("keep me", encoding="utf-8")
    (folder / "sub").mkdir()
    (tmp_path / "PROGRESS.md").write_text("x", encoding="utf-8")
    assert main(["reset"]) == 1
    out = capsys.readouterr().out
    assert str(folder) in out and "my-notes.txt" in out
    assert main(["reset", "--yes"]) == 0
    assert (folder / "my-notes.txt").read_text(encoding="utf-8") == "keep me"
    assert (folder / "sub").is_dir()
    assert not (folder / "state.json").exists() and not (folder / "log.jsonl").exists()
    assert not (tmp_path / "PROGRESS.md").exists()


# ---- DID-04: quick check after a part of a lesson ------------------------------------

def test_try_it_asks_one_problem_per_concept_and_records(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import state, try_it
    answers = iter(["skip", "0"])
    right, total = try_it("m01.elementary", "m01.composition", seed=1, input_fn=lambda _: next(answers))
    out = capsys.readouterr().out
    assert "Quick check: 2 problems" in out and out.count("why:") == 2
    assert total == 1 and "part of learning" in out
    assert "m01.composition" in state.load()["concepts"]          # a drill answer
    assert "m01.elementary" not in state.load()["concepts"]       # skipped: not scored


def test_try_it_without_keyboard_input_stops_cleanly(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import try_it

    def no_stdin(_):
        raise NotImplementedError("stdin")
    assert try_it("m01.elementary", input_fn=no_stdin) == (0, 0)
    assert "gnclab drill m01.elementary" in capsys.readouterr().out


def test_every_concept_has_one_quick_check_in_its_lesson():
    """Each concept is asked once in the Read part of its lesson, after a subsection."""
    import re
    from gnclab import content
    from gnclab.paths import repo_root
    for lesson in content.all_lessons():
        text = (repo_root() / lesson.source).read_text(encoding="utf-8")
        read = text.split("\n## Read", 1)[1].split("\n## ", 1)[0]
        asked = [c for args in re.findall(r"try_it\(([^)]*)\)", read)
                 for c in re.findall(r'"([^"]+)"', args)]
        assert sorted(asked) == sorted(lesson.concepts), lesson.id


# ---- DID-13/15: the next step after each drill answer ----------------------------------

def _drill_once(monkeypatch, tmp_path, typed, concept="m01.elementary", seed=1):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import drills
    answers = iter(typed)
    return drills.run_concepts([concept], seed=seed, input_fn=lambda _: next(answers))


def test_a_wrong_answer_names_the_part_to_reread_without_blame(capsys, monkeypatch, tmp_path):
    _drill_once(monkeypatch, tmp_path, ["12345"])
    out = capsys.readouterr().out
    assert "Wrong answers are part of practice." in out
    assert 'next: re-read m01.L1, "Elementary rotations"; this concept comes back tomorrow.' in out


def test_a_correct_answer_names_the_review_date(capsys, monkeypatch, tmp_path):
    import datetime as dt
    import numpy as np
    from gnclab import content, state
    rng = np.random.default_rng(4)
    concept = content.concept("m01.integration")
    p = concept.generators[int(rng.integers(0, len(concept.generators)))](rng)
    _drill_once(monkeypatch, tmp_path, [str(p.answer)], "m01.integration", 4)
    out = capsys.readouterr().out
    assert "✓ correct" in out, out
    due = (state.today() + dt.timedelta(days=state.INTERVALS[1])).isoformat()
    assert f"next: this concept comes back on {due} (tomorrow)." in out
    # the same day again: a correct answer does not move it up
    _drill_once(monkeypatch, tmp_path, [str(p.answer)], "m01.integration", 4)
    assert f"next: its review date stays {due} (tomorrow)." in capsys.readouterr().out


def test_a_skip_points_to_the_part_to_reread(capsys, monkeypatch, tmp_path):
    _drill_once(monkeypatch, tmp_path, ["skip"], "m01.quat-def")
    assert 'next: re-read m01.L3, "Attitude matrix", then try again.' in capsys.readouterr().out


def test_every_concept_has_a_part_to_reread():
    from gnclab import content, sections
    where = sections.concept_sections()
    for mod in content.MODULES.values():
        for les in mod.lessons:
            for cid in les.concepts:
                assert where[cid][0] == les.id and where[cid][1], cid


# ---- DID-11: mixed review order --------------------------------------------------------

def test_review_order_mixes_lessons():
    from gnclab import content
    from gnclab.drills import interleave
    ids = content.lesson("m01.L1").concepts + content.lesson("m01.L3").concepts \
        + content.lesson("m02.L1").concepts
    out = interleave(ids)
    assert sorted(out) == sorted(ids)
    lesson_of = {c: les.id for les in content.all_lessons() for c in les.concepts}
    same = sum(lesson_of[a] == lesson_of[b] for a, b in zip(out, out[1:]))
    assert same == 0, out
    assert out[0] == ids[0]                       # the oldest due stays first
    assert interleave(content.lesson("m01.L1").concepts) == content.lesson("m01.L1").concepts


def test_review_session_uses_the_mixed_order(monkeypatch, tmp_path, capsys):
    import datetime as dt
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import content, drills, state
    day = state.today() - dt.timedelta(days=3)
    for les in ("m01.L1", "m01.L3"):
        for c in content.lesson(les).concepts:
            state.record_concept(c, False, day)
    asked = []
    monkeypatch.setattr(drills, "run_concepts", lambda ids, *a, **k: (asked.extend(ids), (0, 0))[1])
    drills.review(limit=15)
    lesson_of = {c: les.id for les in content.all_lessons() for c in les.concepts}
    assert all(lesson_of[a] != lesson_of[b] for a, b in zip(asked, asked[1:]))


# ---- DID-03: recall first ---------------------------------------------------------------

def test_prerequisites_come_from_earlier_lessons():
    from gnclab import content
    from gnclab.content.prereq import PREREQS
    order = [les.id for les in content.all_lessons()]
    lesson_of = {c: les.id for les in content.all_lessons() for c in les.concepts}
    for lid, cids in PREREQS.items():
        assert lid in order and 1 <= len(cids) <= 2, lid
        for c in cids:
            assert order.index(lesson_of[c]) < order.index(lid), (lid, c)


def test_each_lesson_with_prerequisites_starts_with_recall():
    from gnclab import content
    from gnclab.content.prereq import PREREQS
    from gnclab.paths import repo_root
    for les in content.all_lessons():
        text = (repo_root() / les.source).read_text(encoding="utf-8")
        read = text.index("\n## Read\n")
        first_sub = text.find("\n### ", read)
        has = f'recall("{les.id}")' in text
        assert has == (les.id in PREREQS), les.id
        if has:
            assert read < text.index(f'recall("{les.id}")') < first_sub, les.id


def test_recall_asks_the_prerequisites_and_records(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    import json
    from gnclab import recall, state
    answers = iter(["0", "skip"])
    assert recall("m01.L2", seed=1, input_fn=lambda _: next(answers)) == (0, 1)
    out = capsys.readouterr().out
    assert "Recall first: 2 problems from earlier lessons" in out and "look back" in out
    assert "m01.elementary" in state.load()["concepts"]
    assert json.loads(state._log_path().read_text().splitlines()[-1])["source"] == "recall"


def test_recall_for_a_first_lesson_says_so(capsys):
    from gnclab import recall
    assert recall("m01.L1") == (0, 0)
    assert "nothing to recall" in capsys.readouterr().out


def test_recall_without_keyboard_input_stops_cleanly(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import recall

    def no_stdin(_):
        raise NotImplementedError("stdin")
    assert recall("m01.L3", input_fn=no_stdin) == (0, 0)
    assert "gnclab recall m01.L3" in capsys.readouterr().out


def test_book_shows_a_recall_box():
    from pathlib import Path
    from gnclab import book, content
    module = content.module("m01")
    md = book.lesson_md(module, 1, Path("unused"), figures=False)
    assert "**Recall first.**" in md and "`gnclab recall m01.L2`" in md and "recall(" not in md
    assert "**Recall 1.1** " in md and "**Recall 1.2** " in md     # printed problems


# ---- DID-07: entry test, passed exams, less guidance when strong ------------------------

def _answers_for(lesson_id, seed):
    """The right answers that entry() will ask for, in order (same generator draws)."""
    import numpy as np
    from gnclab import content
    rng = np.random.default_rng(seed)
    out = []
    for cid in content.lesson(lesson_id).concepts:
        c = content.concept(cid)
        p = c.generators[int(rng.integers(0, len(c.generators)))](rng)
        out.append(" ".join(repr(float(x)) for x in np.atleast_1d(p.answer)))
    return out


def test_entry_test_pass_does_the_drill_step(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import content, progress, state
    from gnclab.drills import entry
    typed = iter(_answers_for("m01.L4", 3))
    assert entry("m01.L4", seed=3, input_fn=lambda _: next(typed)) == (2, 2)
    assert "Entry test passed" in capsys.readouterr().out
    s = progress.lesson_status(content.lesson("m01.L4"), state.load())
    assert all(ok for _, ok in s["drilled"])


def test_entry_test_fail_says_read(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab.drills import entry
    entry("m01.L4", seed=3, input_fn=lambda _: "skip")
    assert "0/2 right. Read the lesson" in capsys.readouterr().out


def test_next_step_offers_the_entry_test_then_skim(monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import content, progress, state
    assert "gnclab entry m01.L1" in progress.next_steps()[0]
    for c in content.lesson("m01.L1").concepts:
        state.record_concept(c, True)
    assert "skim the parts that you need" in progress.next_steps()[0]


def test_a_passed_exam_skips_open_derivations_and_drills(monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import content, progress, state
    st = state.load()
    for les in content.module("m01").lessons:
        st["lessons"][les.id] = {"grader": {"passed": 1, "total": 1, "date": "2026-01-01"}}
    state.save(st)
    first = progress.next_steps()[0]
    assert "m01" in first and "m02" not in first            # derivations/drills still asked
    state.record_exam("m01", 9.0, "exam", "")
    steps = "\n".join(progress.next_steps())
    assert "gnclab derive m01" not in steps and "gnclab drill m01" not in steps


def test_worked_example_is_skipped_when_results_are_strong(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import content, state, worked
    st = state.load()
    for c in content.lesson("m01.L3").concepts:
        st["concepts"][c] = {"box": 3, "due": "2099-01-01", "right": 3, "wrong": 0}
    state.save(st)
    assert worked.strong("m01.L3")
    assert worked.run("m01.L3", input_fn=lambda _: "q") == 0
    out = capsys.readouterr().out
    assert "worked example is skipped" in out and "Worked example:" not in out
    worked.run("m01.L3", input_fn=lambda _: "q", show=True)
    assert "Worked example:" in capsys.readouterr().out


# ---- DID-12: try before you read ---------------------------------------------------------

def test_pretest_shows_the_answer_and_records_nothing(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import state
    from gnclab.drills import pretest
    assert pretest("m01.L3", seed=2, input_fn=lambda _: "0, 0, 0, 1") is False
    out = capsys.readouterr().out
    assert "not scored and not recorded" in out and "why:" in out and "Now read m01.L3" in out
    assert state.load()["concepts"] == {} and not state._log_path().exists()
