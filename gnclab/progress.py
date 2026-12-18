"""Progress summary, the 'what next?' advisor, and PROGRESS.md."""

from __future__ import annotations

from gnclab import content, state
from gnclab.model import Lesson
from gnclab.notebooks import lesson_note
from gnclab.paths import repo_root

# A concept is "learned" when it was answered correctly again on a review date, at least a day
# after the first correct answer: Leitner box 2 or higher (see state.record_concept). One
# correct answer on the first day only puts it in box 1.
LEARNED_BOX = 2

# Status of a lesson, best first: the words that the terminal, the home screen and the phone
# app show.
#   learned:   practised, and every concept passed again after a delay (LEARNED_BOX);
#   practised: grader passed, derivations done, every concept answered correctly once;
#   started:   some work recorded;  new: nothing recorded.
MARKS = {"learned": "✅", "practised": "🟦", "started": "🟨", "new": "⬜"}


def lesson_status(lesson: Lesson, st: dict) -> dict:
    mod = content.module_of(lesson.id)
    concepts = st["concepts"]
    today = state.today().isoformat()
    ders = [d for d in mod.derivations.values() if d.lesson == lesson.id]
    grader = st["lessons"].get(lesson.id, {})
    return {
        "started": lesson.id in st["lessons"],
        "grader": grader.get("grader"),
        "grader_done": "grader_done" in grader,
        "first_passed": grader.get("first_passed"),
        "regressed": "grader_done" not in grader and "first_passed" in grader,
        "derivations": [(d.id, "done" in st["derivations"].get(d.id, {})) for d in ders],
        "drilled": [(c, concepts.get(c, {}).get("right", 0) > 0) for c in lesson.concepts],
        "learned": [(c, concepts.get(c, {}).get("box", 0) >= LEARNED_BOX) for c in lesson.concepts],
        # any drill answer or derivation try recorded, right or wrong
        "tried": any(c in concepts for c in lesson.concepts)
        or any(st["derivations"].get(d.id, {}).get("tries", 0) for d in ders),
        # concepts of this lesson whose review date has come
        "due": [c for c in lesson.concepts if c in concepts and concepts[c]["due"] <= today],
        # first review date of a concept that is not learned yet (None: none waits)
        "review_on": min((concepts[c]["due"] for c in lesson.concepts if c in concepts
                          and concepts[c].get("box", 0) < LEARNED_BOX), default=None),
    }


def lesson_done(s: dict) -> bool:
    """Practised: grader passed, derivations done, every concept answered correctly once."""
    return s["grader_done"] and all(ok for _, ok in s["derivations"]) and all(
        ok for _, ok in s["drilled"])


def lesson_learned(s: dict) -> bool:
    """Learned: practised, and every concept passed again after a delay."""
    return lesson_done(s) and all(ok for _, ok in s["learned"])


def lesson_mark(s: dict) -> str:
    """"learned", "practised", "started" or "new" (see MARKS)."""
    if lesson_learned(s):
        return "learned"
    if lesson_done(s):
        return "practised"
    if s["started"] or s.get("tried"):
        return "started"
    return "new"


def next_steps() -> list[str]:
    st = state.load()
    due = [c for c in state.due_concepts() if content.has_concept(c)]
    derivs = [d for d in state.due_derivations() if content.has_derivation(d)]
    steps = []
    if due or derivs:
        what = ", ".join(x for x in (f"{len(due)} concept(s)" if due else "",
                                     f"{len(derivs)} derivation(s)" if derivs else "") if x)
        steps.append(f"Review first: `gnclab review`  ({what} due, about "
                     f"{max(2, len(due) + 5 * len(derivs))} min)")
    for mod in content.MODULES.values():
        for lesson in mod.lessons:
            s = lesson_status(lesson, st)
            if lesson_done(s):
                continue
            if s["grader_done"] and state.exam_passed(st, mod.id):
                continue   # the module exam is passed: derivations and drills are not required
            if not s["grader_done"]:
                g = s["grader"]
                where = f" — grader at {g['passed']}/{g['total']}" if g else ""
                if s["regressed"]:
                    where += (f". It passed on {s['first_passed']}: a later change broke "
                              "it, and later modules use this code.")
                known = all(ok for _, ok in s["drilled"]) and bool(s["drilled"])
                read = (f"    1. Open {lesson.notebook}: you passed its drill questions "
                        f"(entry test), so skim the parts that you need."
                        if known else
                        f"    1. Open {lesson.notebook} ({lesson.minutes_read} min read). "
                        f"Know it already? `gnclab entry {lesson.id}` (about 5 min). "
                        f"Or try one problem first: `gnclab pretest {lesson.id}`.")
                steps.append(
                    f"{lesson.id} {lesson.title}{where}\n"
                    f"{read}"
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
                f"Module {mod.id} lessons are practised. Now:\n"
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
            lines += ["", "| Lesson | Grader | Derivations | Drilled | Learned |",
                      "| --- | --- | --- | --- | --- |"]
        for lesson in mod.lessons:
            s = lesson_status(lesson, st)
            g = s["grader"]
            grader = f"{g['passed']}/{g['total']}" if g else "–"
            flag = " REGRESSED" if s["regressed"] else ""
            d_done = sum(ok for _, ok in s["derivations"])
            c_done = sum(ok for _, ok in s["drilled"])
            l_done = sum(ok for _, ok in s["learned"])
            mark = MARKS[lesson_mark(s)]
            if markdown:
                lines.append(f"| {mark} {lesson.id} {lesson.title} | {grader}{flag} | "
                             f"{d_done}/{len(s['derivations'])} | {c_done}/{len(s['drilled'])} | "
                             f"{l_done}/{len(s['learned'])} |")
            else:
                lines.append(f"  {mark} {lesson.id:7} {_fit(lesson.title, width):{width}} grader {grader:6} "
                             f"deriv {d_done}/{len(s['derivations'])}  drilled "
                             f"{c_done}/{len(s['drilled'])}")
                if flag:  # on its own line, so that the row keeps its width
                    lines.append(f"{'':13}REGRESSED: these checks passed before; a later change broke them.")
        lines.append("")
        stats = [lesson_status(lesson, st) for lesson in mod.lessons]
        learned = sum(lesson_learned(x) for x in stats)
        due_in = [lesson.id for lesson, x in zip(mod.lessons, stats) if x["due"]]
        lines.append(f"{'**Learned**' if markdown else '  Learned'}: {learned}/{len(stats)} lessons"
                     + (f" · due for review: {', '.join(due_in)}" if due_in else ""))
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
    lines.append(f"{MARKS['learned']} learned: passed again after a delay of a day or more. "
                 f"{MARKS['practised']} practised:")
    lines.append(f"every step done once, a review is still to come. {MARKS['started']} started. "
                 f"{MARKS['new']} not started.")
    lines.append("Retention: a concept in box 3 or higher is next reviewed in 7 days or more.")
    derivs = [d for d in state.due_derivations() if content.has_derivation(d)]
    from gnclab import goal
    lines.append(goal.text().replace("`", "") if not markdown else goal.text())
    lines.append(f"Due for review today: {len(due)} concept(s)"
                 + (f", {len(derivs)} derivation(s)" if derivs else ""))
    return "\n".join(lines)


def write_progress_md() -> str:
    from gnclab import __version__
    path = repo_root() / "PROGRESS.md"
    body = (f"# Progress\n\n_Generated by `gnclab status --write` (gnclab {__version__}) "
            f"on {state.today().isoformat()}. Do not edit by hand._\n\n"
            + status_text(markdown=True) + "\n")
    path.write_text(body, encoding="utf-8")
    return str(path)
