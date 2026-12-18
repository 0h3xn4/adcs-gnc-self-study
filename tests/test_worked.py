"""Worked examples with fading (DID-06).

SPOILER WARNING: this file checks worked-example steps.
"""

import re
from pathlib import Path

import numpy as np
import pytest

from gnclab import answers, content, worked

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("lesson_id", worked.lessons())
def test_every_step_with_a_value_accepts_its_own_value(lesson_id):
    for seed in range(100):
        ex = worked.example(lesson_id, seed)
        assert ex.lesson == lesson_id and ex.concept in content.module(lesson_id[:3]).concepts
        assert ex.source and ex.steps
        valued = [s for s in ex.steps if s.value is not None]
        assert len(valued) >= 2, "two fading rounds need two steps with a value"
        for s in valued:
            assert s.ask
            assert answers.matches(np.atleast_1d(s.value), s.value, s.atol, s.rtol)


@pytest.mark.parametrize("lesson_id", worked.lessons())
def test_worked_examples_show_no_derivation_target(lesson_id):
    module = content.module(lesson_id[:3])
    targets = [d.target for d in module.derivations.values()]
    for seed in range(30):
        text = worked.full_text(worked.example(lesson_id, seed))
        for t in targets:
            assert t not in text and t.replace("*", "") not in text
        assert "trace" not in text.lower()


def test_the_composition_example_uses_the_printed_numbers():
    ex = worked.example("m01.L1", 7)
    rows = [np.array(answers.parse(r)) for r in re.findall(r"^\s+(\[.*\])$", ex.problem, re.M)]
    i, j = (int(x) - 1 for x in re.search(r"row (\d), column (\d)", ex.problem).groups())
    col = ex.steps[1].value
    assert np.isclose(rows[i] @ col, ex.steps[2].value, atol=1e-9)


def test_fading_hides_one_more_step_each_round():
    ex = worked.example("m01.L3", 1)
    assert worked.hidden_steps(ex, 1) == [3]
    assert worked.hidden_steps(ex, 2) == [2, 3]
    assert ex.steps[0].value is None        # the relation is always shown


def test_run_checks_each_hidden_step(capsys):
    rng_seed = 5
    rng = np.random.default_rng(rng_seed)
    seeds = [int(rng.integers(1, 2**31)) for _ in range(2)]
    exs = [worked.example("m01.L4", s) for s in seeds]
    values = [exs[0].steps[3].value, exs[1].steps[2].value, 1.0]   # last one wrong

    def typed(_):
        v = values.pop(0)
        return " ".join(str(x) for x in np.atleast_1d(v))

    assert worked.run("m01.L4", seed=rng_seed, input_fn=typed) == 2
    out = capsys.readouterr().out
    assert out.count("✓ correct.") == 2 and out.count("✗ not this value.") == 1
    assert "gnclab drill m01.integration" in out
    assert "Classic RK4 is a fourth-order method" in out


def test_run_without_keyboard_input_stops_cleanly(capsys):
    def no_stdin(_):
        raise NotImplementedError("no stdin")

    assert worked.run("m01.L1", input_fn=no_stdin) == 0
    assert "Stopped." in capsys.readouterr().out


def test_lessons_without_an_example_say_so():
    with pytest.raises(content.UnknownId, match="no worked example"):
        worked.example("m01.L2")


def test_each_example_has_one_cell_in_its_lesson_before_the_quick_check():
    found = {}
    for page in sorted((ROOT / "lessons").glob("m*/L*.md")):
        text = page.read_text(encoding="utf-8")
        for lid in re.findall(r"""worked_example\(\s*["']([^"']+)["']""", text):
            found[lid] = page
            concept = worked.example(lid, 0).concept
            quick = re.search(rf"""try_it\([^)]*["']{re.escape(concept)}["']""", text)
            assert quick and text.index(f'worked_example("{lid}")') < quick.start()
    assert sorted(found) == worked.lessons()


def test_cli_lists_and_runs(capsys, monkeypatch, tmp_path):
    from gnclab import cli
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path / "prog"))
    assert cli.main(["worked"]) == 0
    assert "m01.L1, m01.L3, m01.L4" in capsys.readouterr().out
    monkeypatch.setattr("builtins.input", lambda _: "q")
    cli.main(["worked", "m01.L3", "--seed", "2"])
    out = capsys.readouterr().out
    assert "Worked example: quaternion from axis and angle" in out and "Stopped." in out


def test_book_prints_the_full_example_and_the_command():
    from gnclab import book
    module = content.module("m01")
    idx = [lsn.id for lsn in module.lessons].index("m01.L3")
    md = book.lesson_md(module, idx, ROOT / "build-unused", figures=False)
    assert "Worked example: quaternion from axis and angle" in md
    assert "`gnclab worked m01.L3`" in md
    assert "worked_example(" not in md
    assert "**Worked 1.3** *(your turn 1 of 2" in md               # printed fading rounds
