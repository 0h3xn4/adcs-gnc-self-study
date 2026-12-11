"""Lesson and workspace text that must stay consistent with the graders and
with the course conventions (audit AUD-10, AUD-15, AUD-16 and the
conventions link). These check wording only; they hold no answers."""

from __future__ import annotations

import ast
import re

import pytest

from gnclab.paths import repo_root

ROOT = repo_root()
WORKSPACES = sorted((ROOT / "workspace").glob("m*.py"))


def _docstring(path):
    return ast.get_docstring(ast.parse(path.read_text(encoding="utf-8"))) or ""


def _text(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


@pytest.mark.parametrize("path", WORKSPACES, ids=lambda p: p.stem)
def test_workspace_header_links_conventions_page(path):
    assert "docs/conventions.md" in _docstring(path)
    assert (ROOT / "docs" / "conventions.md").is_file()


def _ric_lvlh_lines(text):
    return [ln for ln in text.splitlines() if "RIC" in ln and "LVLH" in ln]


@pytest.mark.parametrize("rel", ["workspace/m08_flightdyn.py", "gnclab/content/m08.py"])
def test_ric_is_not_called_lvlh(rel):
    """AUD-10: the course LVLH (M03 L4, M&C Eq. 2.78) is not RIC."""
    doc = _docstring(ROOT / rel)
    assert not re.search(r"RIC\s*(/|\(|or)\s*LVLH", doc), doc
    assert re.search(r"not the course LVLH", doc, re.I), doc


def test_interview_question_does_not_equate_ric_and_lvlh():
    from gnclab import content
    q = next(q for q in content.module("m03").interview if q.id == "m03.i10")
    assert "(or LVLH)" not in q.question and "LVLH" in q.question


def test_inclination_text_does_not_call_acos_enough():
    """AUD-16: acos loses precision near i = 0 and pi; the lesson must not
    tell the learner that acos is enough."""
    text = _text("lessons/m03/L2_orbital_elements.md")
    assert "That is enough for $i$" not in text
    assert "np.arccos" in text and "full precision" in text


def test_gauss_refinement_text_asks_for_iteration_limit():
    """AUD-15: the plain refinement loop can fail to settle; the lesson must
    ask for a pass limit and for a convergence check."""
    text = _text("lessons/m08/L3_initial_od.md")
    step7 = text[text.index("**Refine.**"):]
    step7 = step7[:step7.index("\n\n---")] if "\n\n---" in step7 else step7
    assert "limit on the number of passes" in step7
    assert "can hang" in step7
    assert "settle" in step7
