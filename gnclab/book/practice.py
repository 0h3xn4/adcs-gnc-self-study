"""Printed practice of the textbook (didactic audit of the book, DID-B01 to DID-B07).

The course's learning steps, as fixed-seed problems on paper, with their answers
in the answer booklet:

* **Entry test** at the start of each chapter: one problem per concept, grouped
  by section. All right in a section: skim it (DID-B07).
* **Recall first** at the top of a section: the concepts that it builds on
  (``gnclab/content/prereq.py``, DID-B02).
* **Check** after each text segment: where the lesson page has a quick check
  (``try_it``), one problem per concept (DID-B01).
* **Worked** fading rounds after a full worked example: new numbers, the last
  step and then the last two steps left blank (DID-B03).
* **Review** at the end of each chapter: this chapter again (a day later) and
  concepts from 1, 2, 4 and 8 chapters back, interleaved (DID-B04).

Every problem is a drill generator of the course with a seed from its label, so
every build prints the same numbers and the booklet always matches. Answers are
the drill's own value and "why" line (as ``gnclab drill`` prints them after an
attempt), so the book adds no facts.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np

from gnclab import content
from gnclab.model import Module, Problem

_FENCE = re.compile(r"^```(\w*)\s*$")
_TRY = re.compile(r"""try_it\(([^)]*)\)""")
_ID = re.compile(r"""["']([^"']+)["']""")

# Chapters back that a chapter's mixed review takes concepts from, and how many
# (expanding gaps: 1, 2, 4, 8 chapters).
REVIEW_BACK = {1: 3, 2: 2, 4: 1, 8: 1}
FADING_SEEDS = (11, 12)      # worked example rounds 1 and 2 (the full example: seed 0)


def _rng(*parts: str) -> np.random.Generator:
    digest = hashlib.sha256(":".join(("gnclab-book", *parts)).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "little"))


def chapter_number(module: Module) -> int:
    return int(module.id[1:])


def _problem(kind: str, key: str, concept_id: str) -> Problem:
    """One problem of a concept: a generator and its numbers both from the seed."""
    rng = _rng(kind, key, concept_id)
    gens = content.concept(concept_id).generators
    return gens[int(rng.integers(0, len(gens)))](rng)


@dataclass
class Item:
    """One printed problem with its answer in the booklet."""

    label: str            # "Check 1.3"
    kind: str             # entry, recall, check, review
    lesson: str           # the section it stands in ("" for chapter-level items)
    concept: str
    problem: Problem


@dataclass
class Fading:
    """One fading round of a worked example."""

    label: str
    lesson: str
    round_no: int
    example: object       # gnclab.worked.Example
    hidden: list[int]


@dataclass
class ChapterPractice:
    entry: list[Item] = field(default_factory=list)
    recall: dict[str, list[Item]] = field(default_factory=dict)          # lesson -> items
    checks: dict[str, list[list[Item]]] = field(default_factory=dict)    # lesson -> groups
    fading: dict[str, list[Fading]] = field(default_factory=dict)        # lesson -> rounds
    review: list[Item] = field(default_factory=list)
    order: dict[str, list[Item | Fading]] = field(default_factory=dict)  # lesson -> page order
    cells: dict[str, list[list[Item | Fading]]] = field(default_factory=dict)  # per page cell

    def in_text(self, lesson_id: str) -> list[Item | Fading]:
        """The section's printed items in page order."""
        return list(self.order.get(lesson_id, []))


_CELLS = (("recall", re.compile(r"""\brecall\(\s*["']""")),
          ("worked", re.compile(r"""\bworked_example\(\s*["']""")),
          ("check", _TRY))


def page_cells(lesson_source: str) -> list[tuple[str, list[str]]]:
    """The learning-step cells of a lesson page in page order: ("recall", []),
    ("worked", []) or ("check", [concept ids]). The book prints each of them."""
    from gnclab.paths import repo_root
    lines = (repo_root() / lesson_source).read_text(encoding="utf-8").splitlines()
    cells: list[tuple[str, list[str]]] = []
    section = ""
    i = 0
    while i < len(lines):
        if lines[i].startswith("## "):
            section = lines[i][3:].strip()
        if _FENCE.match(lines[i]):
            body = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i])
                i += 1
            code = "\n".join(body)
            kind = cell_kind(code) if section != "Drill it" else None
            if kind:
                ids = ([c for args in _TRY.findall(code) for c in _ID.findall(args)]
                       if kind == "check" else [])
                cells.append((kind, ids))
        i += 1
    return cells


_IMPORT = {"recall": "recall", "worked": "worked_example", "check": "try_it"}


def cell_kind(code: str) -> str | None:
    """"recall", "worked" or "check" for a learning-step cell, else None."""
    for kind, pat in _CELLS:
        if pat.search(code) and f"from gnclab import {_IMPORT[kind]}" in code:
            return kind
    return None


def _interleave(groups: list[list[str]]) -> list[str]:
    """Round robin over the groups: neighbours come from different chapters."""
    out: list[str] = []
    k = 0
    while any(k < len(g) for g in groups):
        out += [g[k] for g in groups if k < len(g)]
        k += 1
    return out


def _pick(module: Module, n: int, key: str) -> list[str]:
    """``n`` concepts of a module, from different lessons where possible."""
    rng = _rng("review-pick", key, module.id)
    lessons = [list(les.concepts) for les in module.lessons if les.concepts]
    order = [int(i) for i in rng.permutation(len(lessons))]
    picked: list[str] = []
    for idx in order[:n]:
        cands = lessons[idx]
        picked.append(cands[int(rng.integers(0, len(cands)))])
    return picked


def review_concepts(module: Module) -> list[str]:
    """The concepts of a chapter's mixed review, interleaved."""
    mods = list(content.MODULES.values())
    pos = next(i for i, m in enumerate(mods) if m.id == module.id)
    groups = [_pick(module, len(module.lessons), module.id)]
    for back, n in REVIEW_BACK.items():
        if pos - back >= 0:
            groups.append(_pick(mods[pos - back], n, module.id))
    return _interleave(groups)


@lru_cache(maxsize=None)
def chapter(module_id: str) -> ChapterPractice:
    from gnclab import worked
    from gnclab.content.prereq import PREREQS

    module = content.module(module_id)
    ch = chapter_number(module)
    cp = ChapterPractice()
    counters: dict[str, int] = {}

    def label(kind: str, name: str) -> str:
        counters[kind] = counters.get(kind, 0) + 1
        return f"{name} {ch}.{counters[kind]}"

    for lesson in module.lessons:
        for cid in lesson.concepts:
            cp.entry.append(Item(label("entry", "Entry"), "entry", lesson.id, cid,
                                 _problem("entry", lesson.id, cid)))
    for lesson in module.lessons:
        order: list[Item | Fading] = []
        cells: list[list[Item | Fading]] = []
        cp.checks[lesson.id] = []
        for g, (kind, ids) in enumerate(page_cells(lesson.source)):
            if kind == "recall":
                items = [Item(label("recall", "Recall"), "recall", lesson.id, cid,
                              _problem("recall", lesson.id, cid))
                         for cid in PREREQS.get(lesson.id, ())]
                cp.recall[lesson.id] = items
                order += items
                cells.append(list(items))
            elif kind == "worked" and lesson.id in worked.lessons():
                rounds = []
                for r, seed in enumerate(FADING_SEEDS, 1):
                    ex = worked.example(lesson.id, seed)
                    rounds.append(Fading(label("worked", "Worked"), lesson.id, r, ex,
                                         worked.hidden_steps(ex, r)))
                cp.fading[lesson.id] = rounds
                order += rounds
                cells.append(list(rounds))
            elif kind == "check":
                group = [Item(label("check", "Check"), "check", lesson.id, cid,
                              _problem("check", f"{lesson.id}#{g}", cid)) for cid in ids]
                cp.checks[lesson.id].append(group)
                order += group
                cells.append(list(group))
            else:
                cells.append([])
        cp.order[lesson.id] = order
        cp.cells[lesson.id] = cells
    for cid in review_concepts(module):
        cp.review.append(Item(label("review", "Review"), "review", "", cid,
                              _problem("review", module.id, cid)))
    return cp


# --------------------------------------------------------------------------
# Where a concept is taught (the booklet's "next step")

def section_number(lesson_id: str) -> str:
    for module in content.MODULES.values():
        for i, lesson in enumerate(module.lessons):
            if lesson.id == lesson_id:
                return f"{chapter_number(module)}.{i + 1}"
    return lesson_id


def where_taught(concept_id: str) -> str:
    """'Section 1.1, "Elementary rotations"' (the Read part with its quick check)."""
    from gnclab import sections
    lesson_id, heading = sections.concept_sections().get(concept_id, ("", ""))
    if not lesson_id:
        lesson_id = next((les.id for m in content.MODULES.values() for les in m.lessons
                          if concept_id in les.concepts), "")
    if not lesson_id:
        return ""
    where = f"Section {section_number(lesson_id)}"
    return f"{where}, “{heading}”" if heading else where


def where_list(concept_ids: list[str]) -> str:
    """'Section 1.1 (“A”, “B”) and Section 1.3 (“C”)' for several concepts."""
    from gnclab import sections
    by_section: dict[str, list[str]] = {}
    for cid in concept_ids:
        lesson_id, heading = sections.concept_sections().get(cid, ("", ""))
        if not lesson_id:
            lesson_id = next((les.id for m in content.MODULES.values() for les in m.lessons
                              if cid in les.concepts), "")
        if not lesson_id:
            continue
        heads = by_section.setdefault(f"Section {section_number(lesson_id)}", [])
        if heading and f"“{heading}”" not in heads:
            heads.append(f"“{heading}”")
    parts = [f"{sec} ({', '.join(h)})" if h else sec for sec, h in by_section.items()]
    return " and ".join(parts)
