"""Drills and the spaced-repetition review queue.

A drill is a short numeric problem with new random numbers each time. You
may use paper and a calculator (or a Python shell), but not your workspace
code: the point is to know the relations, not to call your functions.

Type ``skip`` to pass a problem without a score (the concept keeps its place
in the review queue), and ``q`` to stop. Ctrl-C and Ctrl-D also stop. Every
answer is saved when you give it.
"""

from __future__ import annotations

import datetime as dt
import time

import numpy as np

from gnclab import answers, content, sections, state
from gnclab.model import Concept, Problem


SKIP = {"skip", "?"}
QUIT = {"q", "quit", "exit"}


class Stop(Exception):
    """The learner stopped the drill (q, Ctrl-C or end of input)."""


def _ask(problem: Problem, concept: Concept, input_fn=None,
         info: dict | None = None) -> bool | None:
    """Ask one problem. True = right, False = wrong, None = skipped (not scored).

    ``info`` (if given) receives the answer text and the seconds taken (DID-23 log)."""
    input_fn = input_fn or input
    print(f"\n── {concept.title} ──")
    print(problem.prompt)
    size = np.atleast_1d(problem.answer).size
    each = " for each component" if size > 1 else ""
    print(f"  (accepted: {answers.tolerance_text(problem.atol, problem.rtol, problem.unit)}{each})")
    start = time.monotonic()
    while True:
        try:
            text = input_fn("answer> ")
        except (EOFError, KeyboardInterrupt):
            raise Stop from None
        word = text.strip().lower()
        if word in QUIT:
            raise Stop
        if word in SKIP:
            given = None
            break
        try:
            given = answers.parse(text)
        except answers.AnswerError as exc:
            print(f"  ({exc}. Type a number or a vector like 0.1, 0.2, 0.3; "
                  "'skip' passes without a score, 'q' stops.)")
            continue
        if given.size == size:
            break
        print(f"  (give {size} number{'s' if size > 1 else ''}; you gave {given.size})")
    ok = None if given is None else answers.matches(
        given, problem.answer, problem.atol, problem.rtol, problem.sign_ambiguous,
        problem.period)
    secs = time.monotonic() - start
    if info is not None:
        info.update(given=text.strip()[:200], seconds=round(secs, 1))
    unit = f" {problem.unit}" if problem.unit else ""
    extra = "  (or its negative)" if problem.sign_ambiguous else ""
    shown = answers.fmt(problem.answer, problem.atol, problem.rtol)
    if ok:
        print(f"  ✓ correct ({secs:.0f} s)")
    elif ok is None:
        print(f"  – skipped, not scored. The answer was {shown}{unit}{extra}")
    else:
        print(f"  ✗ expected {shown}{unit}{extra}")
    print(f"  why: {problem.why}")
    return ok


def _days(due: str) -> str:
    n = (dt.date.fromisoformat(due) - state.today()).days
    return "tomorrow" if n == 1 else ("today" if n <= 0 else f"in {n} days")


def next_step(concept_id: str, ok: bool, entry: dict, due_before: str | None) -> str:
    """The next step after one scored drill answer (DID-13, DID-15). About the task only."""
    when = f"{entry['due']} ({_days(entry['due'])})"
    if not ok:
        return (f"Wrong answers are part of practice. next: re-read "
                f"{sections.reread(concept_id)}; this concept comes back {_days(entry['due'])}.")
    if due_before == entry["due"]:
        return (f"next: its review date stays {when}. A correct answer moves it up only on "
                "that day.")
    return f"next: this concept comes back on {when}."


def run_concepts(concept_ids: list[str], rounds: int = 1, seed: int | None = None,
                 input_fn=None, source: str = "drill") -> tuple[int, int]:
    """Drill the concepts. Returns (right, scored); skipped problems are not scored.

    Stops early on ``q``, Ctrl-C or end of input; the answers given so far
    are already saved.
    """
    rng = np.random.default_rng(seed)
    right = total = skipped = 0
    try:
        for _ in range(rounds):
            for cid in concept_ids:
                concept = content.concept(cid)
                kind = int(rng.integers(0, len(concept.generators)))
                info: dict = {}
                ok = _ask(concept.generators[kind](rng), concept, input_fn, info)
                if ok is None:
                    skipped += 1
                    print(f"  next: re-read {sections.reread(concept.id)}, then try again.")
                    continue
                before = state.load()["concepts"].get(concept.id, {}).get("due")
                entry = state.record_concept(concept.id, ok, source=source, kind=kind, **info)
                print("  " + next_step(concept.id, ok, entry, before))
                right += ok
                total += 1
    except Stop:
        print(f"\nStopped. {total} answer(s) saved.")
    if skipped:
        print(f"\n{skipped} problem(s) skipped, not scored.")
    return right, total


def drill(target: str, rounds: int = 1, seed: int | None = None) -> None:
    """Drill every concept of a lesson (m01.L1) or a module (m01)."""
    key = content.normalize_id(target)
    if "." in key and not key.split(".")[1].startswith("L"):
        ids = [content.concept(key).id]
    elif "." in key:
        ids = content.lesson(key).concepts
    else:
        ids = list(content.module(key).concepts)
    right, total = run_concepts(ids, rounds, seed)
    print(f"\nScore: {right}/{total}. Missed concepts come back tomorrow in `gnclab review`.")


def try_it(*concept_ids: str, seed: int | None = None, input_fn=None) -> tuple[int, int]:
    """Quick check after a part of a lesson: one problem for each concept (DID-04).

    Use it in a lesson notebook: ``from gnclab import try_it; try_it("m01.elementary")``.
    You get the answer and the reason after each problem. Answers count as drill answers
    (review queue), the same as ``gnclab drill``.
    """
    ids = [content.concept(c).id for c in concept_ids]
    ask = input_fn or input

    def read(prompt: str) -> str:
        try:
            return ask(prompt)
        except NotImplementedError:   # a notebook run without a front end (no keyboard input)
            print(f"\n(No keyboard input here. In a terminal: gnclab drill {ids[0]})")
            raise Stop from None

    print(f"Quick check: {len(ids)} problem{'s' if len(ids) > 1 else ''} on the part that you "
          "just read. Paper and a calculator are fine. Type skip to see the answer, q to stop.")
    right, total = run_concepts(ids, 1, seed, read, source="quick")
    if total:
        print(f"\n{right}/{total} right. Wrong answers are part of learning: "
              "these concepts come back in your review.")
    return right, total


def known_due(day=None) -> tuple[list[str], list[str]]:
    """Due concept ids, split into (known, unknown to this version of the course)."""
    due = state.due_concepts(day)
    return ([c for c in due if content.has_concept(c)],
            [c for c in due if not content.has_concept(c)])


def interleave(concept_ids: list[str]) -> list[str]:
    """Mix the review (DID-11): the next problem comes from another lesson where possible.

    Keeps the given order (oldest due first) as far as it can: each step takes the first
    remaining concept whose lesson differs from the lesson of the one before. A lesson that
    holds more than half of the rest goes first, so its concepts do not pile up at the end.
    """
    lesson_of = {c: les.id for mod in content.MODULES.values() for les in mod.lessons
                 for c in les.concepts}
    left, out = list(concept_ids), []
    while left:
        prev = lesson_of.get(out[-1]) if out else None
        count: dict[str | None, int] = {}
        for c in left:
            count[lesson_of.get(c)] = count.get(lesson_of.get(c), 0) + 1
        big = next((les for les, n in count.items() if les != prev and 2 * n > len(left)), None)
        k = next((i for i, c in enumerate(left)
                  if lesson_of.get(c) != prev and (big is None or lesson_of.get(c) == big)), 0)
        out.append(left.pop(k))
    return out


def review(limit: int = 15, seed: int | None = None) -> None:
    due, gone = known_due()
    due = interleave(due)
    derivs = [d for d in state.due_derivations() if content.has_derivation(d)]
    if gone:
        print(f"Skipped {len(gone)} concept id(s) from your progress file that this "
              f"version of the course does not have: {', '.join(gone)}.")
    if not due and not derivs:
        print("Nothing is due. Good. Run `gnclab next` for new work.")
        return
    if due:
        if len(due) > limit:
            print(f"{limit} of {len(due)} due concepts now (the rest: run `gnclab review` "
                  "again, or use -n).")
        else:
            print(f"{len(due)} concept(s) due for review.")
        print("(Why reviews come back later and feel hard: `gnclab why`.)")
        from gnclab.reflect import notes_for
        for lid, note in notes_for(due[:limit]):
            print(f"  Your note on {lid} ({note['date']}): {note['text']}")
        right, total = run_concepts(due[:limit], 1, seed, source="review")
        print(f"\nReview score: {right}/{total}.")
    if derivs:
        print(f"\nDerive again on paper ({len(derivs)} due), then check your result:")
        for d in derivs:
            print(f"  gnclab derive {d}   ({content.derivation(d).lesson})")

def prerequisites(lesson_id: str) -> list[str]:
    """The drill concepts that a lesson builds on (DID-03), from earlier lessons."""
    from gnclab.content.prereq import PREREQS
    return list(PREREQS.get(content.lesson(lesson_id).id, ()))


def recall(lesson_id: str, seed: int | None = None, input_fn=None) -> tuple[int, int]:
    """Recall first (DID-03): one problem for each concept that the lesson builds on.

    Use it at the top of a lesson notebook: ``from gnclab import recall; recall("m01.L2")``.
    The answers count as drill answers (review queue).
    """
    ids = prerequisites(lesson_id)
    if not ids:
        print(f"{content.lesson(lesson_id).id} starts a new subject: nothing to recall first.")
        return 0, 0
    ask = input_fn or input

    def read(prompt: str) -> str:
        try:
            return ask(prompt)
        except NotImplementedError:   # a notebook run without a front end (no keyboard input)
            print(f"\n(No keyboard input here. In a terminal: gnclab recall {lesson_id})")
            raise Stop from None

    print(f"Recall first: {len(ids)} problem{'s' if len(ids) > 1 else ''} from earlier lessons "
          "that this lesson builds on. Answer from memory; type skip to see the answer.")
    right, total = run_concepts(ids, 1, seed, read, source="recall")
    if total:
        print(f"\n{right}/{total} right. A wrong answer here is a sign to look back at that "
              "lesson part first.")
    return right, total


def entry(lesson_id: str, seed: int | None = None, input_fn=None) -> tuple[int, int]:
    """Entry test (DID-07): one problem per concept of a lesson, before you read it.

    A full pass does the lesson's drill step (the answers are drill answers), so the next
    step moves on to the code exercise; the code stays required (later modules use it).
    """
    lesson = content.lesson(lesson_id)
    ids = list(lesson.concepts)
    print(f"Entry test for {lesson.id} {lesson.title}: {len(ids)} problems, one per concept, "
          "about 5 min. Know it already? A full pass does the drill step of this lesson.")
    right, total = run_concepts(ids, 1, seed, input_fn, source="entry")
    if total == len(ids) and right == total:
        print(f"\nEntry test passed. The drill step of {lesson.id} is done; read only the parts "
              f"that you need. The code exercise stays: `gnclab check {lesson.id}` (later "
              "modules use this code).")
    else:
        print(f"\n{right}/{len(ids)} right. Read the lesson: wrong answers are part of "
              "practice, and these concepts come back in your review.")
    return right, total


def pretest(lesson_id: str, seed: int | None = None, input_fn=None) -> bool | None:
    """Try before you read (DID-12): one problem of the lesson's first concept, before the
    lesson. Not scored and not recorded; the answer and the reason come at once."""
    lesson = content.lesson(lesson_id)
    if not lesson.concepts:
        print(f"{lesson.id} has no drill problems.")
        return None
    concept = content.concept(lesson.concepts[0])
    rng = np.random.default_rng(seed)
    print(f"Try before you read ({lesson.id}): one problem, not scored and not recorded. "
          "A guess is fine: trying first helps you notice what the lesson answers.")
    try:
        ok = _ask(concept.generators[int(rng.integers(0, len(concept.generators)))](rng),
                  concept, input_fn)
    except Stop:
        print("\nStopped.")
        return None
    print(f"\nNow read {lesson.id}: {lesson.notebook}.")
    return ok
