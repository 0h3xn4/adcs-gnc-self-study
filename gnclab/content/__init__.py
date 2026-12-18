"""Curriculum registry.

Every file ``gnclab/content/mNN.py`` that defines ``MODULE`` is registered
automatically, in module-number order. The exam's statement questions of a
module are in ``gnclab/content/checks/mNN.py`` (``CHECKS``).
"""

from __future__ import annotations

import difflib
import importlib
import pkgutil
import re

from gnclab.model import Concept, ConceptCheck, Derivation, Lesson, Module


def _add_checks(module: Module) -> None:
    try:
        checks = importlib.import_module(f"{__name__}.checks.{module.id}").CHECKS
    except ModuleNotFoundError as exc:
        if exc.name != f"{__name__}.checks.{module.id}":
            raise
        return
    module.checks = {c.id: c for c in checks}


def _discover() -> dict[str, Module]:
    found = []
    for info in pkgutil.iter_modules(__path__):
        if re.fullmatch(r"m\d\d", info.name):
            mod = importlib.import_module(f"{__name__}.{info.name}")
            if hasattr(mod, "MODULE"):
                _add_checks(mod.MODULE)
                found.append(mod.MODULE)
    return {m.id: m for m in sorted(found, key=lambda m: m.id)}


MODULES: dict[str, Module] = _discover()


class UnknownId(LookupError):
    """An id (module, lesson, concept or derivation) that the course does not have.

    The message names the closest known ids. The command line prints it as
    one line; in a notebook it is a normal exception.
    """

    def __str__(self) -> str:
        return str(self.args[0]) if self.args else ""


def normalize_id(text: str) -> str:
    """Accept case and padding slips: ``M1.l1`` -> ``m01.L1``, ``m3.d2`` -> ``m03.D2``."""
    text = text.strip()
    m = re.fullmatch(r"[mM](\d{1,2})(?:\.(.*))?", text)
    if not m:
        return text
    mid = f"m{int(m.group(1)):02d}"
    rest = m.group(2)
    if rest is None:
        return mid
    kind = re.fullmatch(r"([lLdDcC])(\d+)", rest)
    if kind:
        return f"{mid}.{kind.group(1).upper()}{int(kind.group(2))}"
    return f"{mid}.{rest.lower()}"


def _unknown(kind: str, given: str, known: list[str]) -> UnknownId:
    key = normalize_id(given)
    mid = key.split(".")[0]
    same = [k for k in known if k.split(".")[0] == mid] if "." in key else []
    close = difflib.get_close_matches(key, same or known, n=3, cutoff=0.6)
    if close:
        hint = f" Did you mean {', '.join(close)}?"
    elif same and len(same) <= 15:
        hint = f" Known in {mid}: {', '.join(same)}."
    elif kind == "module":
        hint = f" Known: {', '.join(known)}."
    elif kind == "lesson":
        hint = " Run `gnclab status` to see the lesson ids."
    else:
        hint = ""
    return UnknownId(f"Unknown {kind} {given!r}.{hint}")


def module(mid: str) -> Module:
    key = normalize_id(mid)
    if key in MODULES:
        return MODULES[key]
    raise _unknown("module", mid, list(MODULES))


def all_lessons() -> list[Lesson]:
    return [lesson for m in MODULES.values() for lesson in m.lessons]


def lesson(lid: str) -> Lesson:
    key = normalize_id(lid)
    for item in all_lessons():
        if item.id == key:
            return item
    if key in MODULES:
        ids = ", ".join(item.id for item in MODULES[key].lessons)
        raise UnknownId(f"{lid!r} is a module. Give one of its lessons: {ids}.")
    raise _unknown("lesson", lid, [item.id for item in all_lessons()])


def has_concept(cid: str) -> bool:
    return any(cid in m.concepts for m in MODULES.values())


def has_derivation(did: str) -> bool:
    return any(did in m.derivations for m in MODULES.values())


def concept(cid: str) -> Concept:
    key = normalize_id(cid)
    for m in MODULES.values():
        if key in m.concepts:
            return m.concepts[key]
    raise _unknown("concept", cid, [c for m in MODULES.values() for c in m.concepts])


def derivation(did: str) -> Derivation:
    key = normalize_id(did)
    for m in MODULES.values():
        if key in m.derivations:
            return m.derivations[key]
    raise _unknown("derivation", did, [d for m in MODULES.values() for d in m.derivations])


def check(cid: str) -> ConceptCheck:
    key = normalize_id(cid)
    for m in MODULES.values():
        if key in m.checks:
            return m.checks[key]
    raise _unknown("exam question", cid, [c for m in MODULES.values() for c in m.checks])


def module_of(item_id: str) -> Module:
    return module(item_id.split(".")[0])
