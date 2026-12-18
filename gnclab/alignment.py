"""Goal-item alignment report: ``gnclab report alignment`` (didactic audit DID-02).

Each lesson goal should have practice tasks and test items of the same type.
The kinds of items:

- drill (numeric, typed) and derivation (expression, typed): practice in
  the lesson and test items in the module exam, the same type in both;
- code: the lesson's grader, practice only (the exam has no code);
- statements: the exam's true/false statement sets, test only.

The report lists, per goal, its practice and test items and one status:

- ``ok``: a drill or a derivation covers it (practice and test of one type),
- ``types differ``: practice and test items exist, but of different kinds
  (e.g. code practice, true/false test),
- ``no test item`` / ``no practice item`` / ``no item``,

and then the items that are linked to no goal. Only item ids, titles and
topics: never answers or statements.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from gnclab import content
from gnclab.content import goals as goal_table

STATUSES = ("ok", "types differ", "no test item", "no practice item", "no item")


@dataclass
class GoalRow:
    lesson: str
    n: int                                   # goal number in its lesson (1-based)
    text: str
    drills: list[str] = field(default_factory=list)
    derivations: list[str] = field(default_factory=list)
    code: bool = False
    statements: list[str] = field(default_factory=list)

    @property
    def status(self) -> str:
        if self.drills or self.derivations:
            return "ok"
        practice, test = self.code, bool(self.statements)
        if practice and test:
            return "types differ"
        if practice:
            return "no test item"
        if test:
            return "no practice item"
        return "no item"


def _goals_of(item_id: str) -> tuple[int, ...]:
    return goal_table.ITEMS.get(item_id, ())


def rows(module_id: str | None = None) -> tuple[list[GoalRow], list[tuple[str, str, str]]]:
    """(one row per goal, items without a goal as (lesson, item id, title or topic))."""
    out: list[GoalRow] = []
    orphans: list[tuple[str, str, str]] = []
    mods = [content.module(module_id)] if module_id else list(content.MODULES.values())
    for mod in mods:
        for lesson in mod.lessons:
            goal_rows = [GoalRow(lesson.id, i, text) for i, text in enumerate(lesson.objectives, 1)]
            items = ([("drills", cid, mod.concepts[cid].title) for cid in lesson.concepts]
                     + [("derivations", d.id, d.prompt.split(".")[0])
                        for d in mod.derivations.values() if d.lesson == lesson.id]
                     + [("statements", c.id, c.topic)
                        for c in mod.checks.values() if c.lesson == lesson.id])
            for kind, iid, title in items:
                linked = _goals_of(iid)
                if not linked:
                    orphans.append((lesson.id, iid, title))
                for n in linked:
                    getattr(goal_rows[n - 1], kind).append(iid)
            for n in goal_table.GRADERS.get(lesson.id, ()):
                goal_rows[n - 1].code = True
            out.extend(goal_rows)
    return out, orphans


def report(module_id: str | None = None) -> str:
    goal_rows, orphans = rows(module_id)
    lines = ["Goal-item alignment (drill and derivation = the same type in practice and exam;",
             "code = practice only; statements = exam only).", ""]
    current = None
    for r in goal_rows:
        if r.lesson != current:
            current = r.lesson
            lines.append(f"{r.lesson} {content.lesson(r.lesson).title}")
        kinds = []
        if r.drills:
            kinds.append(f"drill {', '.join(i.split('.', 1)[1] for i in r.drills)}")
        if r.derivations:
            kinds.append(f"derive {', '.join(i.split('.', 1)[1] for i in r.derivations)}")
        if r.code:
            kinds.append("code")
        if r.statements:
            kinds.append(f"statements {', '.join(i.split('.', 1)[1] for i in r.statements)}")
        lines.append(f"  {r.n}. [{r.status}] {r.text}")
        lines.append(f"       {'; '.join(kinds) or '(none)'}")
    counts = {s: sum(r.status == s for r in goal_rows) for s in STATUSES}
    lines += ["", "Goals: " + ", ".join(f"{counts[s]} {s}" for s in STATUSES if counts[s]) + "."]
    if orphans:
        lines += ["", f"Items without a goal ({len(orphans)}):"]
        lines += [f"  {lesson} {iid}: {title}" for lesson, iid, title in orphans]
    else:
        lines += ["", "Every item is linked to a goal."]
    return "\n".join(lines)
