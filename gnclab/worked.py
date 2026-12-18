"""Worked examples with fading: ``gnclab worked m01.L1`` (didactic audit DID-06).

A worked example shows a problem and every step of its solution. Then the
same kind of problem comes with new numbers and with fewer steps shown: in
round 1 you work out the last step, in round 2 the last two steps (fading).
Then the lesson's full task follows (the quick check and the drill).

Each step is checked with the drill rules (``gnclab.answers``). Fading
rounds are practice: they do not go into the review queue.

The examples are in ``gnclab/content/worked.py`` (SPOILER WARNING there).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from gnclab import answers, content


@dataclass
class Step:
    """One solution step. ``text`` explains the step and states its result;
    ``ask`` is the question when the step is left to the learner. A step
    with ``value`` None (the relation to use) is always shown."""

    text: str
    ask: str
    value: float | np.ndarray | None
    unit: str = ""
    rtol: float = 2e-3
    atol: float = 0.0


@dataclass
class Example:
    lesson: str
    concept: str                  # the drill concept that the full task uses
    title: str
    problem: str
    steps: list[Step] = field(default_factory=list)
    source: str = ""              # where the relations come from


ROUNDS = 2                        # fading rounds after the full example
FULL_SEED = 0                     # the full example is the same every time


def example(lesson_id: str, seed: int | None = None) -> Example:
    from gnclab.content.worked import EXAMPLES
    key = content.lesson(lesson_id).id
    if key not in EXAMPLES:
        raise content.UnknownId(f"{key} has no worked example yet "
                                f"(lessons with one: {', '.join(sorted(EXAMPLES))})")
    return EXAMPLES[key](np.random.default_rng(seed))


def lessons() -> list[str]:
    from gnclab.content.worked import EXAMPLES
    return sorted(EXAMPLES)


def full_text(ex: Example) -> str:
    """The full worked example as text (also used by the textbook)."""
    lines = [f"Worked example: {ex.title}", "", ex.problem, ""]
    lines += [f"Step {k}. {s.text}" for k, s in enumerate(ex.steps, 1)]
    if ex.source:
        lines += ["", f"Source: {ex.source}"]
    return "\n".join(lines)


def hidden_steps(ex: Example, round_no: int) -> list[int]:
    """Indices of the steps left to the learner in fading round ``round_no``:
    the last ``round_no`` steps that have a value."""
    askable = [k for k, s in enumerate(ex.steps) if s.value is not None]
    return askable[-min(round_no, len(askable)):]


class Stop(Exception):
    pass


def _ask_step(step: Step, k: int, input_fn) -> bool | None:
    size = np.atleast_1d(step.value).size
    print(f"Step {k}. {step.ask}")
    print(f"  (accepted: {answers.tolerance_text(step.atol, step.rtol, step.unit)})")
    while True:
        try:
            text = input_fn("step> ")
        except (EOFError, KeyboardInterrupt, NotImplementedError):
            raise Stop from None
        word = text.strip().lower()
        if word in {"q", "quit", "exit"}:
            raise Stop
        if word in {"skip", "?"}:
            ok = None
            break
        try:
            given = answers.parse(text)
        except answers.AnswerError as exc:
            print(f"  ({exc}. Type a number; 'skip' shows the step, 'q' stops.)")
            continue
        if given.size != size:
            print(f"  (give {size} number{'s' if size > 1 else ''}; you gave {given.size})")
            continue
        ok = answers.matches(given, step.value, step.atol, step.rtol)
        break
    mark = "✓ correct." if ok else ("– skipped." if ok is None else "✗ not this value.")
    print(f"  {mark} {step.text}")
    return ok


STRONG_BOX = 3                    # every concept of the lesson at this level: examples hidden


def strong(lesson_id: str) -> bool:
    """True if every concept of the lesson is at Leitner box 3 or higher (DID-07)."""
    from gnclab import state
    concepts = state.load()["concepts"]
    ids = content.lesson(lesson_id).concepts
    return bool(ids) and all(concepts.get(c, {}).get("box", 0) >= STRONG_BOX for c in ids)


def run(lesson_id: str, rounds: int = ROUNDS, seed: int | None = None, input_fn=None,
        show: bool = False) -> int:
    """Show the full example, then ``rounds`` fading rounds. Returns the steps done right.

    Less guidance when results are good (DID-07): if every concept of the lesson is at
    level 3 or higher, the example is skipped unless ``show`` is True."""
    input_fn = input_fn or input
    if not show and strong(lesson_id):
        concept = example(lesson_id, FULL_SEED).concept
        print(f"Your results in {content.lesson(lesson_id).id} are strong (every concept at level "
              f"{STRONG_BOX} or higher), so the worked example is skipped. Do the full task: "
              f"gnclab drill {concept}. To see the example anyway: "
              f"gnclab worked {content.lesson(lesson_id).id} --show")
        return 0
    print(full_text(example(lesson_id, FULL_SEED)))
    rng = np.random.default_rng(seed)
    right = 0
    try:
        for r in range(1, rounds + 1):
            ex = example(lesson_id, int(rng.integers(1, 2**31)))
            hidden = hidden_steps(ex, r)
            n = len(hidden)
            print(f"\n── Your turn {r} of {rounds}: the last {n} step{'s' if n > 1 else ''} ──")
            print(ex.problem)
            for k, s in enumerate(ex.steps, 1):
                if k - 1 in hidden:
                    right += bool(_ask_step(s, k, input_fn))
                else:
                    print(f"Step {k}. {s.text}")
    except Stop:
        print("\nStopped.")
        return right
    concept = example(lesson_id, FULL_SEED).concept
    print(f"\nNow the full task without steps: gnclab drill {concept}. A wrong step is part of "
          "learning; run this again for new numbers.")
    return right
