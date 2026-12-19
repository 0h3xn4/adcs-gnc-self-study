"""Worked examples with fading: ``gnclab worked m01.L1`` (didactic audit DID-06).

A worked example shows a problem and every step of its solution. Then the
same kind of problem comes with new numbers and with fewer steps shown: in
round 1 you work out the last step, in round 2 the last two steps (fading).
Then the lesson's full task follows (the quick check and the drill).

Every example has the same layout, so the eye always finds the same parts:
Given, Find, numbered steps (a short title, the work in short lines, the
result after an arrow), Answer, Source. ``full_text`` lays it out for the
terminal, notebooks and the textbook; ``as_dict`` gives the same parts to
an app that lays them out itself.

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
    """One solution step, in three parts: a short ``title`` (what the step
    does), the ``work`` (a few short lines: the rule and the inputs), and the
    ``result``. ``note`` is one optional line after the result (a check or a
    caution). ``ask`` is the question when the step is left to the learner.
    A step with ``value`` None (a relation to use) is always shown."""

    title: str
    result: str
    ask: str = ""
    value: float | np.ndarray | None = None
    work: list[str] = field(default_factory=list)
    note: str = ""
    unit: str = ""
    rtol: float = 2e-3
    atol: float = 0.0

    @property
    def text(self) -> str:
        """The step on one line (the answer booklet uses it)."""
        parts = [*self.work, f"{RESULT} {self.result}", self.note]
        return " ".join(p for p in parts if p)


@dataclass
class Given:
    """One given quantity: ``name = value``. ``value`` is text or a matrix
    (2-D array, printed with ``digits`` decimals); ``note`` says what it is."""

    name: str
    value: str | np.ndarray
    note: str = ""
    digits: int = 4

    def rows(self) -> list[list[str]]:
        """The matrix entries as text, row by row (only for a matrix)."""
        return [[f"{float(v):+.{self.digits}f}" for v in row] for row in np.atleast_2d(self.value)]

    @property
    def is_matrix(self) -> bool:
        return isinstance(self.value, np.ndarray) and self.value.ndim == 2


@dataclass
class Example:
    """A solved problem: what is given, what to find, the steps, the answer."""

    lesson: str
    concept: str                  # the drill concept that the full task uses
    title: str
    given: list[Given]
    find: str
    answer: str                   # the final result, shown after the last step
    steps: list[Step] = field(default_factory=list)
    source: str = ""              # where the relations come from

    @property
    def problem(self) -> str:
        """The task as text: the Given and Find lines."""
        return "\n".join(_problem_lines(self))


ROUNDS = 2                        # fading rounds after the full example
FULL_SEED = 0                     # the full example is the same every time
RESULT = "→"                      # marks the result of a step
_INDENT = 8                       # step text starts in this column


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


# ---------------------------------------------------------------- plain text

def _label(word: str, lines: list[str]) -> list[str]:
    """Put ``word`` in the left column of the first line; indent the others."""
    pad = " " * _INDENT
    return [(word.ljust(_INDENT) if k == 0 else pad) + line for k, line in enumerate(lines)]


def _given_lines(g: Given) -> list[str]:
    note = f"   ({g.note})" if g.note else ""
    head = f"{g.name} = " if g.name else ""
    if not g.is_matrix:
        return [f"{head}{g.value}{note}"]
    rows = g.rows()
    width = max(len(x) for row in rows for x in row)
    lines = ["[ " + "  ".join(x.rjust(width) for x in row) + " ]" for row in rows]
    pad = " " * len(head)
    return [(head if k == 0 else pad) + line + (note if k == 0 else "")
            for k, line in enumerate(lines)]


def _problem_lines(ex: Example) -> list[str]:
    given = [line for g in ex.given for line in _given_lines(g)]
    return _label("Given", given) + _label("Find", [ex.find])


def step_lines(step: Step, n: int, *, asked: bool = False, blank: bool = False) -> list[str]:
    """One step as text lines. ``asked``: the question instead of the solution;
    ``blank``: with a line to write the answer on (paper)."""
    if asked:
        unit = f" ({step.unit})" if blank and step.unit else ""
        body = [f"Your turn: {step.ask}{unit}"] + (["Answer: ______________________"] if blank else [])
    else:
        body = [*step.work, f"{RESULT} {step.result}"] + ([step.note] if step.note else [])
    return _label(f"Step {n}", [step.title]) + _label("", body)


def solution_lines(step: Step) -> list[str]:
    """The work and the result of a step (after the learner answered it)."""
    body = [*step.work, f"{RESULT} {step.result}"] + ([step.note] if step.note else [])
    return _label("", body)


def full_text(ex: Example) -> str:
    """The full worked example as text (terminal, notebook and textbook)."""
    lines = [f"Worked example: {ex.title}", "", *_problem_lines(ex)]
    for k, s in enumerate(ex.steps, 1):
        lines += ["", *step_lines(s, k)]
    lines += ["", *_label("Answer", [ex.answer])]
    if ex.source:
        lines += _label("Source", [ex.source])
    return "\n".join(lines)


def round_text(ex: Example, hidden: list[int], *, blank: bool = False) -> str:
    """A fading round as text: the steps in ``hidden`` are questions (``blank``:
    with a line to write the answer on)."""
    lines = _problem_lines(ex)
    for k, s in enumerate(ex.steps):
        lines += ["", *step_lines(s, k + 1, asked=k in hidden, blank=blank)]
    return "\n".join(lines)


# ---------------------------------------------------------------- data for an app

def as_dict(ex: Example, hidden: list[int] = ()) -> dict:
    """The example as plain data (JSON) for a page that lays it out itself.

    Steps in ``hidden`` carry the question (``ask``, ``size``, ``accepted``)
    instead of the solution, and the answer is left out if any step is hidden."""
    given = []
    for g in ex.given:
        item = {"name": g.name, "note": g.note}
        if g.is_matrix:
            item["matrix"] = g.rows()
        else:
            item["value"] = str(g.value)
        given.append(item)
    steps = []
    for k, s in enumerate(ex.steps):
        d = {"n": k + 1, "title": s.title}
        if k in hidden:
            d.update(ask=s.ask, size=int(np.atleast_1d(s.value).size),
                     accepted=answers.tolerance_text(s.atol, s.rtol, s.unit))
        else:
            d.update(step_solution(s))
        steps.append(d)
    return {"lesson": ex.lesson, "concept": ex.concept, "title": ex.title, "given": given,
            "find": ex.find, "steps": steps, "answer": None if hidden else ex.answer,
            "source": ex.source}


def step_solution(step: Step) -> dict:
    """The solution part of a step as plain data."""
    return {"work": list(step.work), "result": step.result, "note": step.note}


def hidden_steps(ex: Example, round_no: int) -> list[int]:
    """Indices of the steps left to the learner in fading round ``round_no``:
    the last ``round_no`` steps that have a value."""
    askable = [k for k, s in enumerate(ex.steps) if s.value is not None]
    return askable[-min(round_no, len(askable)):]


class Stop(Exception):
    pass


def _ask_step(step: Step, k: int, input_fn) -> bool | None:
    size = np.atleast_1d(step.value).size
    print("\n".join(step_lines(step, k, asked=True)))
    pad = " " * _INDENT
    print(f"{pad}(accepted: {answers.tolerance_text(step.atol, step.rtol, step.unit)})")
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
            print(f"{pad}({exc}. Type a number; 'skip' shows the step, 'q' stops.)")
            continue
        if given.size != size:
            print(f"{pad}(give {size} number{'s' if size > 1 else ''}; you gave {given.size})")
            continue
        ok = answers.matches(given, step.value, step.atol, step.rtol)
        break
    mark = "✓ correct." if ok else ("– skipped." if ok is None else "✗ not this value.")
    print(pad + mark)
    print("\n".join(solution_lines(step)))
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
            last = "the last step" if n == 1 else f"the last {n} steps"
            print(f"\n── Your turn {r} of {rounds}: {last} ──")
            print("\n".join(_problem_lines(ex)))
            for k, s in enumerate(ex.steps, 1):
                print()
                if k - 1 in hidden:
                    right += bool(_ask_step(s, k, input_fn))
                else:
                    print("\n".join(step_lines(s, k)))
    except Stop:
        print("\nStopped.")
        return right
    concept = example(lesson_id, FULL_SEED).concept
    print(f"\nNow the full task without steps: gnclab drill {concept}. A wrong step is part of "
          "learning; run this again for new numbers.")
    return right
