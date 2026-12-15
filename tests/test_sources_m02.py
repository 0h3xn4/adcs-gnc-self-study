"""Source-audit fixes for Module 2 (SRC-M02-01 to -08, SRC-X-01).

SPOILER WARNING: this file names derivation targets and exam keys of Module 2.
"""

import re
from pathlib import Path

import numpy as np

from gnclab.content import m02
from gnclab.content.checks import m02 as checks

ROOT = Path(__file__).resolve().parents[1]
L2 = (ROOT / "lessons/m02/L2_euler_equations.md").read_text(encoding="utf-8")
L4 = (ROOT / "lessons/m02/L4_numerics.md").read_text(encoding="utf-8")
PROJECT = (ROOT / "projects/m02_tumbling_simulator.md").read_text(encoding="utf-8")
SOURCES = (ROOT / "sources/m02.md").read_text(encoding="utf-8")


def _norm(s: str) -> str:
    s = s.replace("**", "^")
    return re.sub(r"[\s*()\[\]{}\\]", "", s)


def _check(cid):
    return next(c for c in checks.CHECKS if c.id == cid)


def _interview(qid):
    return next(q for q in m02.INTERVIEW if q.id == qid)


def test_drills_do_not_state_a_derivation_result():
    """SRC-X-01: no drill prompt or why line gives a D target, in any spacing or bracket form."""
    targets = {d: _norm(x.target) for d, x in m02.DERIVATIONS.items()}
    for concept in m02.CONCEPTS.values():
        for gen in concept.generators:
            rng = np.random.default_rng(3)
            for _ in range(20):
                p = gen(rng)
                text = _norm(p.prompt + " " + p.why)
                for d, t in targets.items():
                    assert t not in text, (gen.__name__, d)
    # the gravity-gradient component formula in any index order
    p = m02.g_gg_vector(np.random.default_rng(0))
    assert "I3-I2n2n3" not in _norm(p.why)
    assert "D7" in p.prompt + p.why


def test_energy_drift_rule_matches_rk4():
    """SRC-M02-01/-03: a correct RK4 has an energy drift that can shrink faster than 16x."""
    assert "it should shrink by about $2^4 = 16$" not in L4
    assert "at least" in L4 and "2^5" in L4
    i11 = " ".join(_interview("m02.i11").key_points)
    assert "drift should drop by about 16 per halving" not in i11
    assert "at least" in i11
    assert "Convergence slopes within ±0.3 of 4" not in PROJECT
    assert "Drift should shrink ~16× per halving" not in SOURCES


def test_exam_statements_are_unambiguous():
    texts7 = [s for _, s in _check("m02.C7").statements]
    assert not any("cut the drift by about a factor of 16" in s for s in texts7)   # SRC-M02-02
    texts3 = [s for _, s in _check("m02.C3").statements]
    assert not any("Newton" in s for s in texts3)                                    # SRC-M02-04
    texts4 = [s for _, s in _check("m02.C4").statements]
    assert any("along the path of H_B" in s for s in texts4)                         # SRC-M02-07
    for c in checks.CHECKS:
        keys = [k for k, _ in c.statements]
        assert keys.count(True) >= 2 and keys.count(False) >= 2, c.id


def test_wheel_equation_cites_problem_3_8():
    """SRC-M02-05: the course wheel form and the equivalence are in M&C Problem 3.8, p. 120."""
    block = L2[L2.index("### Reaction wheels"):L2.index("### Two invariants")]
    assert "(M&C §3.3.5.1). $\\dot{\\mathbf h}$" not in block
    assert "Both forms describe the same motion (M&C §3.3.5.1)" not in block
    assert block.count("Problem 3.8, p. 120") >= 2
    p = m02.g_omega_dot(np.random.default_rng(0))
    assert "Problem 3.8" in p.why
    i01 = " ".join(_interview("m02.i01").key_points)
    assert "Problem 3.8" in i01 and "(Newton's third law;" not in i01


def test_j2_row_and_step_orders():
    row59 = next(r for r in SOURCES.splitlines() if r.startswith("| 59 |"))         # SRC-M02-06
    assert "same to 8 digits" not in row59
    assert "inside back cover" in row59 and "Eq. 8-23" in row59  # the course J2 = -sqrt(5) Cbar20
    rng = np.random.default_rng(0)
    for _ in range(30):                                                              # SRC-M02-08
        p = m02.g_step_tol(rng)
        assert "Heun" not in p.prompt
        assert "Vallado" in p.why
