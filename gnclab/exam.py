"""The module exam, fully offline: ``gnclab exam <module>``.

No network, no Claude, no other person: the course's own code builds and
grades every question. The phone app (ADCS Academy) runs this same module
in its Python engine, so an exam on the phone and on a computer has the
same questions, the same rules and the same score.

One exam has 10 questions from all lessons of the module, in random order:

- 5 problems with fresh random numbers (the drill generators), aimed first
  at your 2 weakest concepts (low review box, many wrong answers, never
  drilled),
- 2 derivations: you type the final expression, sympy checks it,
- 3 statement sets: a situation and 4 statements, you mark each one true
  or false (the "why", "what breaks if" and transfer part of an exam).

Scoring: a problem or a derivation gives 2 points or 0. A statement set
gives 2 points for 4 of 4 right, 1 point for 3 of 4, else 0. "I don't know"
(``?``) gives 0. Score = points / 20 x 10, one decimal. ``state.PASS_MARK``
(7.0) or more passes the module and opens the next one.

During the exam there is no feedback. The report at the end names the
gaps and the lessons to re-read, never the answers, so the exam stays
useful for the next try. The result is recorded in ``progress/`` with the
kind ``exam``.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np

from gnclab import answers, content, state
from gnclab.model import Module, Problem

DRILLS = 5
DERIVATIONS = 2
CHECKS = 3
STATEMENTS = 4          # statements shown per statement set
POINTS = 2              # most points per question
WEAK = 2                # problems aimed at the weakest concepts
KIND = "exam"           # exam kind in state.json
FORMAT = 1              # exam format, recorded with each result

IDK = {"?", "idk", "skip", "pass", "i don't know", "dont know", "don't know"}
QUIT = {"q", "quit", "exit"}


class Unreadable(ValueError):
    """The answer cannot be read. The learner is asked again; nothing is scored."""


class Stop(Exception):
    """The learner stopped the exam (q, Ctrl-C or end of input)."""


@dataclass
class Question:
    n: int                        # 1-based position in the exam
    kind: str                     # "drill" | "derive" | "check"
    id: str                       # concept, derivation or check id
    topic: str                    # gap name in the report
    lesson: str                   # lesson id to re-read
    prompt: str
    hint: str                     # how to type the answer
    size: int = 1                 # numbers to give (drills)
    statements: list[str] = field(default_factory=list)   # texts shown (checks)
    _secret: Any = field(default=None, repr=False)        # Problem | truths

    def public(self) -> dict:
        """What the learner may see. Never the answer."""
        return {"n": self.n, "kind": self.kind, "id": self.id, "prompt": self.prompt,
                "hint": self.hint, "size": self.size, "statements": list(self.statements)}


# --------------------------------------------------------------------------
# Building an exam
# --------------------------------------------------------------------------

def _weakness(st: dict, cid: str) -> float:
    e = st.get("concepts", {}).get(cid)
    if not e:
        return 1.0
    right, wrong = e.get("right", 0), e.get("wrong", 0)
    return (wrong + 1) / (right + wrong + 2) + (0.5 if e.get("box", 0) <= 1 else 0.0)


def pick_concepts(mod: Module, st: dict, rng: np.random.Generator, n: int = DRILLS) -> list[str]:
    """The 2 weakest concepts first, the rest at random, no repeats while possible."""
    ids = list(mod.concepts)
    shuffled = [ids[i] for i in rng.permutation(len(ids))]
    ranked = sorted(shuffled, key=lambda c: -_weakness(st, c))     # stable: ties stay random
    weak = ranked[:min(WEAK, len(ranked))]
    rest = [ranked[len(weak):][i] for i in rng.permutation(len(ranked) - len(weak))]
    picked = (weak + rest)[:n]
    while len(picked) < n and ids:
        picked.append(ids[int(rng.integers(0, len(ids)))])
    return picked


def pick_checks(mod: Module, rng: np.random.Generator, n: int = CHECKS) -> list[str]:
    """Statement sets from as many different lessons as possible."""
    ids = [list(mod.checks)[i] for i in rng.permutation(len(mod.checks))]
    picked: list[str] = []
    lessons: set[str] = set()
    for cid in ids:
        if len(picked) < n and mod.checks[cid].lesson not in lessons:
            picked.append(cid)
            lessons.add(mod.checks[cid].lesson)
    for cid in ids:
        if len(picked) < n and cid not in picked:
            picked.append(cid)
    return picked


def pick_statements(statements: list[tuple[bool, str]], rng: np.random.Generator,
                    k: int = STATEMENTS) -> list[tuple[bool, str]]:
    """``k`` statements in random order, at least one true and one false."""
    k = min(k, len(statements))
    for _ in range(200):
        idx = rng.choice(len(statements), size=k, replace=False)
        chosen = [statements[i] for i in idx]
        if any(t for t, _ in chosen) and not all(t for t, _ in chosen):
            return chosen
    raise ValueError("a statement set needs at least one true and one false statement")


def _lesson_of_concept(mod: Module, cid: str) -> str:
    return next((les.id for les in mod.lessons if cid in les.concepts), mod.lessons[0].id)


def _drill(mod: Module, cid: str, rng: np.random.Generator) -> Question:
    concept = mod.concepts[cid]
    gen = concept.generators[int(rng.integers(0, len(concept.generators)))]
    p: Problem = gen(rng)
    size = int(np.atleast_1d(p.answer).size)
    each = " for each component" if size > 1 else ""
    hint = f"Accepted: {answers.tolerance_text(p.atol, p.rtol, p.unit)}{each}."
    if size > 1:
        hint += f" Give {size} numbers, e.g. 0.1, 0.2, 0.3."
    return Question(0, "drill", cid, concept.title, _lesson_of_concept(mod, cid), p.prompt,
                    hint, size, _secret=p)


def _derivation(mod: Module, did: str) -> Question:
    d = mod.derivations[did]
    hint = (f"Symbols: {', '.join(d.symbols)}. Python syntax, e.g. 2*sin(phi)**2."
            + (" Checked exactly: use fractions, not decimals." if d.mode == "exact" else ""))
    return Question(0, "derive", did, f"Derivation {did.split('.')[1]}", d.lesson, d.prompt, hint)


def _check(mod: Module, cid: str, rng: np.random.Generator) -> Question:
    c = mod.checks[cid]
    chosen = pick_statements(c.statements, rng)
    hint = (f"Mark each statement true (T) or false (F), in order, e.g. "
            f"{'TF' * (len(chosen) // 2)}{'T' * (len(chosen) % 2)}. Use ? for one you do not know.")
    return Question(0, "check", cid, c.topic, c.lesson, c.stem, hint,
                    statements=[text for _, text in chosen],
                    _secret=[truth for truth, _ in chosen])


def build(module_id: str, st: dict | None = None, seed: int | None = None) -> list[Question]:
    """A new exam of the module. ``st`` is the progress state (to find weak concepts)."""
    mod = content.module(module_id)
    st = state.load() if st is None else st
    rng = np.random.default_rng(seed)
    questions = [_drill(mod, cid, rng) for cid in pick_concepts(mod, st, rng)]
    dids = list(mod.derivations)
    questions += [_derivation(mod, dids[i])
                  for i in rng.permutation(len(dids))[:DERIVATIONS]]
    questions += [_check(mod, cid, rng) for cid in pick_checks(mod, rng)]
    order = rng.permutation(len(questions))
    questions = [questions[i] for i in order]
    for n, q in enumerate(questions, 1):
        q.n = n
    return questions


# --------------------------------------------------------------------------
# Grading
# --------------------------------------------------------------------------

def is_idk(text: str) -> bool:
    return text.strip().lower() in IDK


def _marks(text: str, size: int) -> list[bool | None]:
    cleaned = [ch for ch in text.lower() if not ch.isspace() and ch not in ",;/|-"]
    table = {"t": True, "y": True, "1": True, "f": False, "n": False, "0": False, "?": None}
    if any(ch not in table for ch in cleaned):
        raise Unreadable("Use only T (true), F (false) or ? (do not know), one per statement")
    if len(cleaned) != size:
        raise Unreadable(f"Give {size} marks, one per statement; you gave {len(cleaned)}")
    return [table[ch] for ch in cleaned]


def grade(q: Question, text: str) -> int:
    """Points (0..POINTS) for an answer. Raises ``Unreadable`` if it cannot be read."""
    if is_idk(text):
        return 0
    if not text.strip():
        raise Unreadable("Type an answer, or ? for \"I don't know\"")
    if q.kind == "drill":
        p: Problem = q._secret
        try:
            given = answers.parse(text)
        except answers.AnswerError as exc:
            raise Unreadable(f"{exc}. Type a number or a vector like 0.1, 0.2, 0.3") from None
        if given.size != q.size:
            raise Unreadable(f"Give {q.size} number{'s' if q.size > 1 else ''}; "
                             f"you gave {given.size}")
        ok = answers.matches(given, p.answer, p.atol, p.rtol, p.sign_ambiguous, p.period)
        return POINTS if ok else 0
    if q.kind == "derive":
        return POINTS if _derivation_ok(q.id, text) else 0
    if q.kind == "check":
        marks = _marks(text, len(q._secret))
        right = sum(m is not None and m == t for m, t in zip(marks, q._secret))
        wrong = len(q._secret) - right
        return max(POINTS - wrong, 0)
    raise ValueError(f"unknown question kind {q.kind!r}")


def _derivation_ok(did: str, text: str) -> bool:
    import sympy as sp

    from gnclab import derive, safeparse
    item = content.derivation(did)
    try:
        parsed = derive._parse(text, item.symbols)
    except safeparse.ParseError as exc:
        raise Unreadable(f"Could not read the expression: {exc}") from None
    except (sp.SympifyError, ValueError, TypeError, AttributeError, KeyError) as exc:
        raise Unreadable(f"Could not read the expression ({type(exc).__name__}). "
                         "Check the brackets and the function names") from None
    if item.mode == "exact" and derive._has_decimals(parsed):
        raise Unreadable("This item is checked exactly. Use exact fractions such as z/24, "
                         "not decimals such as 0.0417*z")
    try:
        return derive.is_correct(did, text)
    except Exception:  # noqa: BLE001 - sympy and numpy raise many types
        # The expression was read but cannot be evaluated at the sample points
        # (e.g. it divides by zero there): it is not the expected result.
        return False


# --------------------------------------------------------------------------
# Result
# --------------------------------------------------------------------------

def score_of(points: int, most: int) -> float:
    """0..10, one decimal, halves rounded up (the same as the app)."""
    return math.floor(points / most * 100 + 0.5) / 10 if most else 0.0


def result(module_id: str, questions: list[Question], points: list[int]) -> dict:
    """Score, verdict and report rows. Names gaps and lessons, never answers."""
    mod = content.module(module_id)
    titles = {les.id: les.title for les in mod.lessons}
    sources = {les.id: les.source for les in mod.lessons}
    most = POINTS * len(questions)
    total = int(sum(points))
    score = score_of(total, most)
    rows = [{"n": q.n, "kind": q.kind, "id": q.id, "topic": q.topic, "points": int(p),
             "most": POINTS, "lesson": q.lesson, "lesson_title": titles.get(q.lesson, ""),
             "source": sources.get(q.lesson, "")}
            for q, p in zip(questions, points)]
    gaps = list(dict.fromkeys(r["topic"] for r in rows if r["points"] < POINTS))
    reread = list(dict.fromkeys(r["lesson"] for r in rows if r["points"] < POINTS))
    return {"module": mod.id, "score": score, "points": total, "most": most,
            "passed": score >= state.PASS_MARK, "pass_mark": state.PASS_MARK,
            "rows": rows, "gaps": gaps, "notes": ", ".join(gaps),
            "reread": [{"lesson": lid, "title": titles.get(lid, ""), "source": sources.get(lid, "")}
                       for lid in reread],
            "kind": KIND, "format": FORMAT}


def record(res: dict, seconds: float | None = None) -> None:
    """Save the result in progress/ (kind ``exam``)."""
    extra: dict[str, Any] = {"format": FORMAT, "points": res["points"], "most": res["most"]}
    if seconds is not None:
        extra["seconds"] = round(seconds)
    state.record_exam(res["module"], res["score"], KIND, res["notes"], **extra)
    # after the exam, never during it (DID-10): what was missed comes back sooner
    for row in res["rows"]:
        if row["points"] >= row["most"]:
            continue
        if row["kind"] == "drill":
            state.record_concept(row["id"], False, source="exam")
        elif row["kind"] == "derive":
            state.derive_again(row["id"])


# --------------------------------------------------------------------------
# Command line
# --------------------------------------------------------------------------

_LETTERS = "abcdefgh"


def _read(input_fn: Callable[[str], str]) -> str:
    try:
        text = input_fn("answer> ")
    except (EOFError, KeyboardInterrupt):
        raise Stop from None
    if text.strip().lower() in QUIT:
        raise Stop
    return text


def run(module_id: str, seed: int | None = None, input_fn: Callable[[str], str] | None = None,
        save: bool = True) -> dict | None:
    """Run an exam in the terminal. Returns the result, or None if stopped."""
    input_fn = input_fn or input
    mod = content.module(module_id)
    questions = build(mod.id, seed=seed)
    kinds = {k: sum(q.kind == k for q in questions) for k in ("drill", "derive", "check")}
    print(f"Module {mod.id} exam: {mod.title}\n")
    print(f"{len(questions)} questions: {kinds['drill']} problems with fresh numbers, "
          f"{kinds['derive']} derivations, {kinds['check']} statement sets.")
    print("Paper and a calculator are fine. Notes, lessons and your code are not.")
    print("You get no feedback until the end. Type ? for \"I don't know\" (0 points);")
    print("q stops the exam, and then nothing is recorded.")
    print(f"Pass mark {state.PASS_MARK}/10: a pass opens the next module.")
    points: list[int] = []
    start = time.monotonic()
    try:
        for q in questions:
            label = {"drill": "problem", "derive": "derivation", "check": "statements"}[q.kind]
            print(f"\n── Question {q.n} of {len(questions)} · {label} ──")
            print(q.prompt)
            for letter, text in zip(_LETTERS, q.statements):
                print(f"  {letter}) {text}")
            print(f"  ({q.hint})")
            while True:
                text = _read(input_fn)
                try:
                    points.append(grade(q, text))
                    break
                except Unreadable as exc:
                    print(f"  ({exc}. Not scored; try again.)")
            print("  Noted.")
    except Stop:
        print("\nStopped. Nothing is recorded.")
        return None
    seconds = time.monotonic() - start
    res = result(mod.id, questions, points)
    if save:
        record(res, seconds)
    print(report_text(res, seconds))
    return res


def report_text(res: dict, seconds: float | None = None) -> str:
    lines = ["", f"Module {res['module']} exam: {res['score']}/10 "
             f"({res['points']} of {res['most']} points)"
             + (f", time {seconds / 60:.0f} min" if seconds is not None else ""), ""]
    width = max(len(r["topic"]) for r in res["rows"])
    for r in res["rows"]:
        where = "" if r["points"] == r["most"] else f"  re-read {r['lesson']} {r['lesson_title']}"
        lines.append(f"  {r['n']:2}. {r['topic']:{width}}  {r['points']}/{r['most']}{where}")
    lines.append("")
    if res["passed"]:
        lines.append(f"PASS (pass mark {res['pass_mark']}/10). The next module is open.")
    else:
        lines.append(f"Not passed yet (pass mark {res['pass_mark']}/10). The next module "
                     "stays closed.")
    if res["gaps"]:
        lines.append("Gaps: " + ", ".join(res["gaps"]) + ".")
        lines.append("Re-read: " + "; ".join(f"{x['lesson']} {x['title']} ({x['source']})"
                                              for x in res["reread"]) + ".")
        lines.append(f"Then drill (`gnclab drill {res['module']}`) and take the exam again. "
                     "The answers are not shown, so the next exam stays useful.")
    return "\n".join(lines)
