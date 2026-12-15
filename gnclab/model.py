"""Data types for curriculum content."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np


@dataclass
class Problem:
    """One generated drill problem with fresh random numbers."""

    prompt: str
    answer: np.ndarray | float
    why: str                      # shown after the answer: the governing relation
    # accepted error per component: rtol * |truth| + atol (see answers.matches);
    # relative only by default, set atol only where the truth can be zero
    atol: float | np.ndarray = 0.0
    rtol: float = 2e-3
    sign_ambiguous: bool = False
    unit: str = ""
    # angles that wrap (e.g. 360 for deg): 180 and -179.99 are 0.01 apart
    period: float | None = None


Generator = Callable[[np.random.Generator], Problem]


@dataclass
class Concept:
    id: str
    title: str
    generators: list[Generator]


@dataclass
class Derivation:
    """A hand derivation whose final result is checked with sympy.

    mode "numeric": the answer must equal the target at random sample points
    (any algebraically equivalent form passes).
    mode "exact": ``expand(answer - target)`` must be zero (used for series
    truncations, where the exact function would be a different answer).
    """

    id: str
    lesson: str
    prompt: str
    symbols: list[str]
    target: str
    sampler: Callable[[np.random.Generator], dict[str, float]]
    mode: str = "numeric"


@dataclass
class Lesson:
    id: str
    title: str
    notebook: str                 # built notebook (notebooks/...), relative to repo root
    grader: str                   # pytest file relative to repo root
    concepts: list[str]
    objectives: list[str]
    minutes_read: int = 10

    @property
    def source(self) -> str:
        """Tracked lesson source: notebooks/mXX/LN.ipynb -> lessons/mXX/LN.md."""
        parts = self.notebook.split("/")
        return "/".join(["lessons", *parts[1:]]).removesuffix(".ipynb") + ".md"


@dataclass
class InterviewQuestion:
    id: str
    question: str
    key_points: list[str]
    level: str = "core"           # core | deep


@dataclass
class ConceptCheck:
    """An exam question on understanding: a situation and true/false statements.

    The offline exam (``gnclab exam``) shows a few of the statements (at
    least one true and one false) and the learner marks each one true or
    false. The statements cover the "why" and "what if" part that an oral
    exam asks: conventions, failure modes, design trades, transfer to a new
    situation. ``topic`` names the gap in the exam report; ``lesson`` is the
    lesson to re-read.
    """

    id: str                       # mXX.CN
    lesson: str
    topic: str
    stem: str
    statements: list[tuple[bool, str]]


@dataclass
class Module:
    id: str
    title: str
    summary: str
    lessons: list[Lesson]
    concepts: dict[str, Concept]
    derivations: dict[str, Derivation]
    interview: list[InterviewQuestion]
    project: str                  # path to the module project brief
    weeks: float
    hardware: str = ""
    extra: dict = field(default_factory=dict)
    # exam questions on understanding (gnclab/content/checks/mXX.py)
    checks: dict[str, ConceptCheck] = field(default_factory=dict)
