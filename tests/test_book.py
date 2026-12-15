"""The printable textbook (gnclab/book): content, no spoilers, determinism.

The PDF step (pandoc + XeLaTeX) runs in .github/workflows/book.yml. These
tests check the Markdown that goes into it, so they need no TeX.
"""

from __future__ import annotations

import re

import pytest

from gnclab import book, content


@pytest.fixture(scope="module")
def book_text(tmp_path_factory):
    return book.book_md(tmp_path_factory.mktemp("fig"), figures=False)


@pytest.fixture(scope="module")
def answers_text():
    return book.answers_md()


_norm = book._norm  # ignores spacing, "*", brackets, "_"; reads "**" as "^"


def test_every_module_and_lesson_is_in_the_book(book_text):
    """One chapter per module, one section per lesson, one project per chapter."""
    for module in content.MODULES.values():
        assert f"# {module.title} {{#{module.id}}}" in book_text
        for lesson in module.lessons:
            assert f"{{#{lesson.id.replace('.', '-')}}}" in book_text, lesson.id
    n = len(content.MODULES)
    assert book_text.count("\n## Exercises\n") == n
    assert book_text.count("\n## Chapter project: ") == n


def test_no_notebook_code_for_the_checks(book_text):
    """check()/derive() cells become printed commands."""
    assert "from gnclab import check" not in book_text
    assert "from gnclab import derive" not in book_text
    assert "`gnclab check m01.L1`" in book_text
    assert "`gnclab derive m01.D1 \"<your result>\"`" in book_text


def test_no_derivation_targets_or_interview_key_points(book_text, answers_text):
    """Neither PDF prints what `gnclab derive` and the examiner check against."""
    printed = _norm(book_text + answers_text)
    for module in content.MODULES.values():
        for d in module.derivations.values():
            assert _norm(d.target) not in printed, d.id
        for q in module.interview:
            for point in q.key_points:
                if len(point) > 30:
                    assert _norm(point) not in printed, q.id


def test_answer_booklet_matches_the_exercises(book_text, answers_text):
    """Every numbered exercise has exactly one answer, under the same number."""
    asked = re.findall(r"^\*\*Exercise (\d+\.\d+)\*\*", book_text, re.M)
    answered = re.findall(r"^\*\*(\d+\.\d+)\*\* ", answers_text, re.M)
    assert asked == answered
    total = sum(len(c.generators) for m in content.MODULES.values() for c in m.concepts.values())
    assert len(asked) == total


def test_exercises_are_deterministic():
    """Two builds print the same numbers, so the booklet fits every printed book."""
    for module in content.MODULES.values():
        a = [(e.number, e.problem.prompt) for e in book.exercises(module)]
        b = [(e.number, e.problem.prompt) for e in book.exercises(module)]
        assert a == b


def test_book_has_no_answers(book_text):
    """The answers and the 'why' lines are only in the separate booklet."""
    assert "*Why:*" not in book_text
    module = content.MODULES["m01"]
    for ex in book.exercises(module):
        assert ex.problem.why not in book_text


def test_programming_exercise_shows_the_contracts(book_text):
    """The stub signatures (not code from workspace/) are printed."""
    assert "Function contracts (from `workspace/m01_attitude.py`)" in book_text
    assert "def quat_to_dcm(" in book_text
    assert "NotImplementedError" not in book_text


def test_figures_run_like_notebook_cells(tmp_path, monkeypatch):
    """A later cell can use a name that an earlier cell imported."""
    monkeypatch.setenv("MPLBACKEND", "Agg")
    module = content.MODULES["m01"]
    index = next(i for i, les in enumerate(module.lessons) if les.id == "m01.L2")
    text = book.lesson_md(module, index, tmp_path)
    figs = re.findall(r"!\[(`\w+\(\)`[^\]]*)\]\(fig/([\w-]+\.png)\)", text)
    assert [caption.split("`")[1] for caption, _ in figs] == ["euler_explorer()", "gimbal_lock_rates()"]
    for _caption, name in figs:
        assert (tmp_path / name).stat().st_size > 1000
    assert "default slider settings" in figs[0][0]


def test_md_escape_prints_drill_text_verbatim():
    assert book.md_escape("a*b_c $x$ [1, 2] <x>") == r"a\*b\_c \$x\$ \[1, 2\] \<x\>"


def test_fallback_fonts_leave_math_and_code_alone(monkeypatch):
    """Only prose characters get a fallback font; math and code are unchanged."""
    monkeypatch.setattr(book, "_font_chars",
                        lambda name: set() if "math" not in name else {ord("≤")})
    md = "a ≤ b and ─\n\n$x ≤ y$ `≤`\n\n```text\n─ ≤\n```\n"
    out = book.with_fallback_fonts(md)
    assert out.startswith("a \\gnclabmathfont{≤} b and \\gnclabwidefont{─}")
    assert "$x ≤ y$ `≤`" in out
    assert "```text\n─ ≤\n```" in out


def test_book_workflow_is_pinned_and_runs_after_each_release():
    from pathlib import Path

    wfs = Path(__file__).resolve().parents[1] / ".github" / "workflows"
    wf = (wfs / "book.yml").read_text(encoding="utf-8")
    for line in wf.splitlines():
        if "uses:" in line:
            ref = line.split("@", 1)[1].split()[0]
            assert len(ref) == 40, f"action not pinned to a commit SHA: {line}"
    top = wf.split("jobs:", 1)[0]
    assert "permissions:\n  contents: read" in top
    assert "python -m gnclab.book" in wf
    release = (wfs / "release.yml").read_text(encoding="utf-8")
    job = release.split("\n  textbook:\n", 1)[1]
    assert "uses: ./.github/workflows/book.yml" in job
    assert "tag: ${{ needs.desktop-version.outputs.tag }}" in job


def test_no_drill_text_states_a_derivation_result():
    """`gnclab drill` (and so the answer booklet) never prints a derivation target.

    Spacing, "*", brackets and "**" vs "^" are ignored, and every module's
    targets are checked (a later module's drill must not print an earlier
    module's derivation result either).
    """
    import numpy as np

    targets = {d.id: _norm(d.target) for m in content.MODULES.values()
               for d in m.derivations.values()}
    for module in content.MODULES.values():
        for concept in module.concepts.values():
            for gen in concept.generators:
                rng = np.random.default_rng(5)
                for _ in range(5):
                    p = gen(rng)
                    text = _norm(p.prompt + p.why)
                    for d, t in targets.items():
                        assert t not in text, f"{concept.id} states {d}"


def test_relative_output_folder(tmp_path, monkeypatch):
    """`--out build/book` works: pandoc runs inside the output folder."""
    calls = []
    monkeypatch.setattr(book, "_pandoc", lambda md, pdf, *a: calls.append((md, pdf)))
    monkeypatch.chdir(tmp_path)
    book.build(book.Path("build/book"), figures=False, modules=["m01"])
    assert calls and all(md.is_absolute() and md.exists() for md, _pdf in calls)


def test_book_points_to_the_offline_exam(book_text, answers_text):
    """The module exam needs no Claude: the book names `gnclab exam`, not /examine."""
    assert "`gnclab exam m01`" in book_text and "`gnclab exam <module>`" in book_text
    assert "Review: `/examine" not in book_text
    assert "`/examine`" not in answers_text and "`gnclab exam`" in answers_text
