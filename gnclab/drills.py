"""Drills and the spaced-repetition review queue.

A drill is a short numeric problem with new random numbers each time. You
may use paper and a calculator (or a Python shell), but not your workspace
code: the point is to know the relations, not to call your functions.
"""

from __future__ import annotations

import time

import numpy as np

from gnclab import answers, content, state
from gnclab.model import Concept, Problem


def _ask(problem: Problem, concept: Concept, input_fn=input) -> bool:
    print(f"\n── {concept.title} ──")
    print(problem.prompt)
    size = np.atleast_1d(problem.answer).size
    each = " for each component" if size > 1 else ""
    print(f"  (accepted: {answers.tolerance_text(problem.atol, problem.rtol, problem.unit)}{each})")
    start = time.monotonic()
    while True:
        text = input_fn("answer> ")
        if text.strip().lower() in {"skip", "?"}:
            given = None
            break
        try:
            given = answers.parse(text)
        except answers.AnswerError as exc:
            print(f"  ({exc}; type a number or a vector like 0.1, 0.2, 0.3, or 'skip')")
            continue
        if given.size == size:
            break
        print(f"  (give {size} number{'s' if size > 1 else ''}; you gave {given.size})")
    ok = given is not None and answers.matches(
        given, problem.answer, problem.atol, problem.rtol, problem.sign_ambiguous)
    secs = time.monotonic() - start
    unit = f" {problem.unit}" if problem.unit else ""
    if ok:
        print(f"  ✓ correct ({secs:.0f} s)")
    else:
        extra = "  (or its negative)" if problem.sign_ambiguous else ""
        shown = answers.fmt(problem.answer, problem.atol, problem.rtol)
        print(f"  ✗ expected {shown}{unit}{extra}")
    print(f"  why: {problem.why}")
    return ok


def run_concepts(concept_ids: list[str], rounds: int = 1, seed: int | None = None,
                 input_fn=input) -> tuple[int, int]:
    rng = np.random.default_rng(seed)
    right = total = 0
    for _ in range(rounds):
        for cid in concept_ids:
            concept = content.concept(cid)
            gen = concept.generators[int(rng.integers(0, len(concept.generators)))]
            ok = _ask(gen(rng), concept, input_fn)
            state.record_concept(cid, ok)
            right += ok
            total += 1
    return right, total


def drill(target: str, rounds: int = 1, seed: int | None = None) -> None:
    """Drill every concept of a lesson (m01.L1) or a module (m01)."""
    if "." in target and not target.split(".")[1].startswith("L"):
        ids = [target]
    elif "." in target:
        ids = content.lesson(target).concepts
    else:
        ids = list(content.module(target).concepts)
    right, total = run_concepts(ids, rounds, seed)
    print(f"\nScore: {right}/{total}. Missed concepts come back tomorrow in `gnclab review`.")


def review(limit: int = 15, seed: int | None = None) -> None:
    due = state.due_concepts()
    if not due:
        print("Nothing is due. Good. Run `gnclab next` for new work.")
        return
    due = due[:limit]
    print(f"{len(due)} concept(s) due for review.")
    right, total = run_concepts(due, 1, seed)
    print(f"\nReview score: {right}/{total}.")
