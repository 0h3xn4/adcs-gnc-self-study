"""Drills and the spaced-repetition review queue.

A drill is a short numeric problem with new random numbers each time. You
may use paper and a calculator (or a Python shell), but not your workspace
code: the point is to know the relations, not to call your functions.

Type ``skip`` to pass a problem without a score (the concept keeps its place
in the review queue), and ``q`` to stop. Ctrl-C and Ctrl-D also stop. Every
answer is saved when you give it.
"""

from __future__ import annotations

import time

import numpy as np

from gnclab import answers, content, state
from gnclab.model import Concept, Problem


SKIP = {"skip", "?"}
QUIT = {"q", "quit", "exit"}


class Stop(Exception):
    """The learner stopped the drill (q, Ctrl-C or end of input)."""


def _ask(problem: Problem, concept: Concept, input_fn=None) -> bool | None:
    """Ask one problem. True = right, False = wrong, None = skipped (not scored)."""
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


def run_concepts(concept_ids: list[str], rounds: int = 1, seed: int | None = None,
                 input_fn=None) -> tuple[int, int]:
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
                gen = concept.generators[int(rng.integers(0, len(concept.generators)))]
                ok = _ask(gen(rng), concept, input_fn)
                if ok is None:
                    skipped += 1
                    continue
                state.record_concept(concept.id, ok)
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
    right, total = run_concepts(ids, 1, seed, read)
    if total:
        print(f"\n{right}/{total} right. Wrong answers are part of learning: "
              "these concepts come back in your review.")
    return right, total


def known_due(day=None) -> tuple[list[str], list[str]]:
    """Due concept ids, split into (known, unknown to this version of the course)."""
    due = state.due_concepts(day)
    return ([c for c in due if content.has_concept(c)],
            [c for c in due if not content.has_concept(c)])


def review(limit: int = 15, seed: int | None = None) -> None:
    due, gone = known_due()
    if gone:
        print(f"Skipped {len(gone)} concept id(s) from your progress file that this "
              f"version of the course does not have: {', '.join(gone)}.")
    if not due:
        print("Nothing is due. Good. Run `gnclab next` for new work.")
        return
    if len(due) > limit:
        print(f"{limit} of {len(due)} due concepts now (the rest: run `gnclab review` again, "
              "or use -n).")
    else:
        print(f"{len(due)} concept(s) due for review.")
    right, total = run_concepts(due[:limit], 1, seed)
    print(f"\nReview score: {right}/{total}.")
