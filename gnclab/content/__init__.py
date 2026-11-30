"""Curriculum registry.

Every file ``gnclab/content/mNN.py`` that defines ``MODULE`` is registered
automatically, in module-number order.
"""

from __future__ import annotations

import importlib
import pkgutil
import re

from gnclab.model import Concept, Derivation, Lesson, Module


def _discover() -> dict[str, Module]:
    found = []
    for info in pkgutil.iter_modules(__path__):
        if re.fullmatch(r"m\d\d", info.name):
            mod = importlib.import_module(f"{__name__}.{info.name}")
            if hasattr(mod, "MODULE"):
                found.append(mod.MODULE)
    return {m.id: m for m in sorted(found, key=lambda m: m.id)}


MODULES: dict[str, Module] = _discover()


def module(mid: str) -> Module:
    try:
        return MODULES[mid]
    except KeyError:
        raise SystemExit(f"Unknown module {mid!r}. Known: {', '.join(MODULES)}") from None


def all_lessons() -> list[Lesson]:
    return [lesson for m in MODULES.values() for lesson in m.lessons]


def lesson(lid: str) -> Lesson:
    for item in all_lessons():
        if item.id == lid:
            return item
    raise SystemExit(f"Unknown lesson {lid!r}. Known: {', '.join(l.id for l in all_lessons())}")


def concept(cid: str) -> Concept:
    for m in MODULES.values():
        if cid in m.concepts:
            return m.concepts[cid]
    raise KeyError(cid)


def derivation(did: str) -> Derivation:
    for m in MODULES.values():
        if did in m.derivations:
            return m.derivations[did]
    raise SystemExit(f"Unknown derivation {did!r}.")


def module_of(item_id: str) -> Module:
    return module(item_id.split(".")[0])
