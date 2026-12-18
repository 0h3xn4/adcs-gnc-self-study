"""Lesson goals and their items (didactic audit DID-01, DID-02)."""

import re

import pytest

from gnclab import alignment, content
from gnclab.content import goals

LESSONS = list(content.all_lessons())
ALL_ITEMS = {(m.id, i) for m in content.MODULES.values()
             for i in [*m.concepts, *m.derivations, *m.checks]}

# Verbs that a test can measure. "Know", "Use", "Get", "Handle", "Do", "Give", "Recognise",
# "Show" and "Understand" are not in the list (DID-01).
MEASURABLE = {
    "Allocate", "Build", "Calculate", "Combine", "Compute", "Convert", "Convexify", "Decide",
    "Derive", "Design", "Determine", "Discretise", "Draw", "Estimate", "Explain", "Find",
    "Identify", "Implement", "Integrate", "Linearise", "Measure", "Model", "Multiply", "Parse",
    "Predict", "Propagate", "Rotate", "Run", "Search", "Select", "Simulate", "Smooth", "Solve",
    "State", "Target", "Test", "Transform", "Update", "Verify", "Write", "Choose",
}


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda l: l.id)
def test_one_to_three_goals_with_a_measurable_verb(lesson):
    assert 1 <= len(lesson.objectives) <= 3, lesson.objectives
    for goal in lesson.objectives:
        assert goal.split()[0] in MEASURABLE, goal
        assert not re.search(r"\b(know|understand)\b", goal, re.I), goal


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda l: l.id)
def test_lesson_page_lists_the_same_goals(lesson):
    """The "After this lesson you can" list of the lesson page has the goals of the content
    file, in the same order (the page may format symbols as math)."""
    from gnclab.paths import repo_root
    page = (repo_root() / lesson.source).read_text(encoding="utf-8")
    block = page.split("**After this lesson you can:**", 1)[1].split("---", 1)[0]
    listed = re.findall(r"^\d+\. (\S+)", block, re.M)
    assert listed == [g.split()[0] for g in lesson.objectives]


def test_every_item_is_in_the_goal_table():
    in_table = set(goals.ITEMS)
    missing = sorted(i for _, i in ALL_ITEMS if i not in in_table)
    unknown = sorted(in_table - {i for _, i in ALL_ITEMS})
    assert not missing, f"add these items to gnclab/content/goals.py: {missing}"
    assert not unknown, f"not in the course: {unknown}"


def test_goal_numbers_name_goals_of_the_item_lesson():
    lesson_of = {}
    for m in content.MODULES.values():
        for les in m.lessons:
            for c in les.concepts:
                lesson_of[c] = les
        for d in m.derivations.values():
            lesson_of[d.id] = content.lesson(d.lesson)
        for c in m.checks.values():
            lesson_of[c.id] = content.lesson(c.lesson)
    for item, nums in goals.ITEMS.items():
        n_goals = len(lesson_of[item].objectives)
        assert all(1 <= n <= n_goals for n in nums), (item, nums, n_goals)
    for lid, nums in goals.GRADERS.items():
        assert all(1 <= n <= len(content.lesson(lid).objectives) for n in nums), lid
    assert set(goals.GRADERS) == {les.id for les in LESSONS}


def test_report_lists_goals_and_unlinked_items():
    rows, orphans = alignment.rows()
    assert len(rows) == sum(len(les.objectives) for les in LESSONS)
    assert {r.status for r in rows} <= set(alignment.STATUSES)
    text = alignment.report()
    assert "Goals:" in text
    for lesson, iid, _ in orphans:
        assert iid in text
    assert all(goals.ITEMS[iid] == () for _, iid, _ in orphans)


def test_report_shows_no_answers():
    text = alignment.report()
    for m in content.MODULES.values():
        for d in m.derivations.values():
            assert len(d.target) < 4 or d.target not in text, d.id
        for c in m.checks.values():
            for _, statement in c.statements:
                assert statement not in text, c.id


def test_report_command(capsys):
    from gnclab import cli
    assert cli.main(["report", "alignment", "m01"]) == 0
    out = capsys.readouterr().out
    assert "m01.L1" in out and "m02.L1" not in out
