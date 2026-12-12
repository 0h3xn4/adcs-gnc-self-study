"""All copies of the physical constants agree (AUD-54).

Content and explorers import ``gnclab/constants.py``. Graders, workspace
stubs and tests keep their own copies on purpose; this test reads every
copy and compares it with ``gnclab.constants``.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from gnclab import constants as C

ROOT = Path(__file__).resolve().parents[1]

# local name -> (constants name, factor from the local unit to the SI unit)
NAMES = {
    "MU": ("MU_EARTH", 1.0), "MU_EARTH": ("MU_EARTH", 1.0),
    "RE": ("R_EARTH", 1.0), "R_E": ("R_EARTH", 1.0), "R_EARTH": ("R_EARTH", 1.0),
    "J2": ("J2", 1.0), "OMEGA_E": ("OMEGA_EARTH", 1.0), "W_E": ("OMEGA_EARTH", 1.0),
    "G0": ("G0", 1.0),
    "MU_KM": ("MU_EARTH", 1e9), "MU_EARTH_KM": ("MU_EARTH", 1e9), "R_EARTH_KM": ("R_EARTH", 1e3),
}
# Deliberate local values (not copies of the constant).
OWN_VALUE = {
    ("gnclab/content/m06.py", "G0"): "the drill prompt states g = 9.81 m/s^2",
}
FILES = sorted(
    [*ROOT.glob("gnclab/*.py"), *ROOT.glob("gnclab/content/*.py"), *ROOT.glob("gnclab/stubs/*.py"),
     *ROOT.glob("graders/*/*.py"), *ROOT.glob("tests/*.py")])


def _copies():
    for path in FILES:
        rel = path.relative_to(ROOT).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:                       # module level only
            if not (isinstance(node, ast.Assign) and len(node.targets) == 1
                    and isinstance(node.targets[0], ast.Name)):
                continue
            name = node.targets[0].id
            if name not in NAMES or (rel, name) in OWN_VALUE:
                continue
            try:
                value = ast.literal_eval(node.value)
            except ValueError:
                continue                             # computed from another name
            if isinstance(value, (int, float)):
                yield rel, name, float(value)


COPIES = list(_copies())


def test_copies_are_found():
    files = {rel for rel, _, _ in COPIES}
    assert {"graders/m03/_support.py", "graders/m04/_support.py", "graders/m08/_support.py",
            "gnclab/stubs/m04_perturbations.py"} <= files


@pytest.mark.parametrize("rel,name,value", COPIES, ids=[f"{r}:{n}" for r, n, _ in COPIES])
def test_copy_equals_constants(rel, name, value):
    const, factor = NAMES[name]
    assert value * factor == pytest.approx(getattr(C, const), rel=1e-15), (
        f"{rel}: {name} = {value} differs from gnclab.constants.{const}")


def test_km_values_match_si():
    assert C.MU_EARTH_KM * 1e9 == pytest.approx(C.MU_EARTH, rel=1e-15)
    assert C.R_EARTH_KM * 1e3 == pytest.approx(C.R_EARTH, rel=1e-15)
