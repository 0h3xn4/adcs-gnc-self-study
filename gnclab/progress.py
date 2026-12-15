"""Progress summary, the 'what next?' advisor, and PROGRESS.md."""

from __future__ import annotations

from gnclab import content, state
from gnclab.model import Lesson
from gnclab.notebooks import lesson_note
from gnclab.paths import repo_root


def lesson_status(lesson: Lesson, st: dict) -> dict:
    mod = content.module_of(lesson.id)
    ders = [d for d in mod.derivations.values() if d.lesson == lesson.id]
    grader = st["lessons"].get(lesson.id, {})
    return {
        "started": lesson.id in st["lessons"],
        "grader": grader.get("grader"),
        "grader_done": "grader_done" in grader,
        "first_passed": grader.get("first_passed"),
        "regressed": "grader_done" not in grader and "first_passed" in grader,
        "derivations": [(d.id, "done" in st["derivations"].get(d.id, {})) for d in ders],
        "drilled": [(c, st["concepts"].get(c, {}).get("right", 0) > 0) for c in lesson.concepts],
    }


def lesson_done(s: dict) -> bool:
    return s["grader_done"] and all(ok for _, ok in s["derivations"]) and all(
        ok for _, ok in s["drilled"])


def next_steps() -> list[str]:
    st = state.load()
    due = [c for c in state.due_concepts() if content.has_concept(c)]
    steps = []
    if due:
        steps.append(f"Review first: `gnclab review`  ({len(due)} concept(s) due, about "
                     f"{max(2, len(due))} min)")
    for mod in content.MODULES.values():
        for lesson in mod.lessons:
            s = lesson_status(lesson, st)
            if lesson_done(s):
                continue
            if not s["grader_done"]:
                g = s["grader"]
                where = f" — grader at {g['passed']}/{g['total']}" if g else ""
                if s["regressed"]:
                    where += (f". It passed on {s['first_passed']}: a later change broke "
                              "it, and later modules use this code.")
                steps.append(
                    f"{lesson.id} {lesson.title}{where}\n"
                    f"    1. Open {lesson.notebook} ({lesson.minutes_read} min read)."
                    f"{lesson_note(lesson.notebook)}\n"
                    f"    2. Implement the {lesson.id} functions in {mod.extra.get('workspace', 'workspace/')}.\n"
                    f"    3. Run `gnclab check {lesson.id}` until all checks pass.")
            else:
                open_d = [d for d, ok in s["derivations"] if not ok]
                if open_d:
                    steps.append(f"Derive on paper, then check: `gnclab derive {open_d[0]}`"
                                 f" ({len(open_d)} open in {lesson.id})")
                if not all(ok for _, ok in s["drilled"]):
                    steps.append(f"Drill: `gnclab drill {lesson.id}`  (about 10 min)")
            return steps
        if not state.exam_passed(st, mod.id):
            exams = state.gate_exams(st, mod.id)
            if exams:
                last = exams[-1]
                notes = f"\n      Weak points: {last['notes']}" if last.get("notes") else ""
                steps.append(
                    f"Module {mod.id} exam: {last['score']}/10 on {last['date']}. "
                    f"The pass mark is {state.PASS_MARK}/10, so the next module "
                    f"stays closed.{notes}\n"
                    f"    • Re-read the lesson sections for the weak points.\n"
                    f"    • Drill: `gnclab drill {mod.id}`\n"
                    f"    • Exam again: `gnclab exam {mod.id}` (offline, about 40 min)")
                return steps
            lab = f"    • Drone lab: {mod.hardware}\n" if mod.hardware else ""
            steps.append(
                f"Module {mod.id} lessons are done. Now:\n"
                f"    • Portfolio project: {mod.project}\n{lab}"
                f"    • Interview drill: `gnclab interview {mod.id}`\n"
                f"    • Exam: `gnclab exam {mod.id}` (offline, about 40 min; "
                f"pass mark {state.PASS_MARK}/10 opens the next module)")
            return steps
    steps.append("All available modules are done. The next module is on the roadmap "
                 "(docs/roadmap.md).")
    return steps


def _bar(done: int, total: int, width: int = 10) -> str:
    n = 0 if total == 0 else round(width * done / total)
    return "█" * n + "░" * (width - n)


TITLE_WIDTH = 44   # longer lesson titles are shortened with "…" in the terminal table
ROW_FIXED = 51     # terminal columns of a status row without its title (an emoji is 2 columns)


def terminal_width(default: int = 100) -> int:
    """Columns of the terminal (or $COLUMNS); `default` when the output is not a terminal."""
    import shutil
    return max(40, shutil.get_terminal_size((default, 24)).columns)


def _fit(text: str, width: int) -> str:
    return text if len(text) <= width else text[:width - 1].rstrip() + "…"


def status_text(markdown: bool = False, columns: int | None = None) -> str:
    """Progress per module. The terminal table fits `columns` (default: the terminal's width):
    lesson titles are shortened, down to 20 characters, so that a row does not wrap."""
    st = state.load()
    lines = []
    columns = terminal_width() if columns is None else columns
    width = min(max(len(lesson.title) for lesson in content.all_lessons()), TITLE_WIDTH,
                max(20, columns - 1 - ROW_FIXED))
    for mod in content.MODULES.values():
        lines.append(f"## Module {mod.id} — {mod.title}" if markdown else
                     f"Module {mod.id} — {mod.title}")
        if markdown:
            lines += ["", "| Lesson | Grader | Derivations | Drilled |", "| --- | --- | --- | --- |"]
        for lesson in mod.lessons:
            s = lesson_status(lesson, st)
            g = s["grader"]
            grader = f"{g['passed']}/{g['total']}" if g else "–"
            flag = " REGRESSED" if s["regressed"] else ""
            d_done = sum(ok for _, ok in s["derivations"])
            c_done = sum(ok for _, ok in s["drilled"])
            mark = "✅" if lesson_done(s) else ("🟨" if s["started"] or c_done or d_done else "⬜")
            if markdown:
                lines.append(f"| {mark} {lesson.id} {lesson.title} | {grader}{flag} | "
                             f"{d_done}/{len(s['derivations'])} | {c_done}/{len(s['drilled'])} |")
            else:
                lines.append(f"  {mark} {lesson.id:7} {_fit(lesson.title, width):{width}} grader {grader:6} "
                             f"deriv {d_done}/{len(s['derivations'])}  drilled "
                             f"{c_done}/{len(s['drilled'])}")
                if flag:  # on its own line, so that the row keeps its width
                    lines.append(f"{'':13}REGRESSED: these checks passed before; a later change broke them.")
        lines.append("")
        boxes = [st["concepts"].get(c, {}).get("box", 0) for c in mod.concepts]
        strong = sum(b >= 3 for b in boxes)
        lines.append(f"{'**Retention**' if markdown else '  Retention'}: {_bar(strong, len(boxes))} "
                     f"{strong}/{len(boxes)} concepts in box 3 or higher")
        exams = [e for e in st["exams"] if e["module"] == mod.id]
        if exams:
            last = exams[-1]
            lines.append(f"{'**Last exam**' if markdown else '  Last exam'}: {last['kind']} "
                         f"{last['score']}/10 on {last['date']}")
        gate = state.gate_exams(st, mod.id)
        if gate:
            label = "**Module exam**" if markdown else "  Module exam"
            best = max(gate, key=lambda e: e["score"])
            verdict = "PASS" if state.exam_passed(st, mod.id) else "FAIL"
            lines.append(f"{label}: {verdict}, best {best['score']}/10 on {best['date']} "
                         f"(pass mark {state.PASS_MARK}/10)")
        lines.append("")
    due = [c for c in state.due_concepts() if content.has_concept(c)]
    lines.append("Retention: a concept in box 3 or higher is next reviewed in 7 days or more.")
    lines.append(f"Due for review today: {len(due)} concept(s)")
    return "\n".join(lines)


def write_progress_md() -> str:
    from gnclab import __version__
    path = repo_root() / "PROGRESS.md"
    body = (f"# Progress\n\n_Generated by `gnclab status --write` (gnclab {__version__}) "
            f"on {state.today().isoformat()}. Do not edit by hand._\n\n"
            + status_text(markdown=True) + "\n")
    path.write_text(body, encoding="utf-8")
    return str(path)
