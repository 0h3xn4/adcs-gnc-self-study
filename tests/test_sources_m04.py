"""Source-audit regressions for Module 4 (findings SRC-M04, SRC-X-01, SRC-X-04).

SPOILER WARNING: these tests name drill generators and exam statements.
"""

import re
from pathlib import Path

import numpy as np
import pytest

from gnclab import content
from gnclab.content import m04
from gnclab.content.checks import m04 as checks_m04

ROOT = Path(__file__).resolve().parents[1]


def _strict(text: str) -> str:
    """Ignore spaces, backslashes, '*', brackets, and '**' vs '^'."""
    text = text.replace("**", "^")
    return re.sub(r"[\s\\*()\[\]{}]", "", text)


def _read(*parts: str) -> str:
    return (ROOT.joinpath(*parts)).read_text(encoding="utf-8")


@pytest.mark.parametrize("gen, target, old", [
    (m04.g_da_per_rev, "m04.D6", "sqrt(mu a) / B"),
    (m04.g_lifetime_H, "m04.D7", "B H / (rho0 sqrt(mu a0))"),
    (m04.g_raan_rate, "m04.D3", "(3/2) n J2"),
    (m04.g_ss_incl, "m04.D4", "(3/2) n J2"),
    (m04.g_elevation, "m04.D8", "tan(el) ="),
])
def test_drill_uses_the_learners_derivation(gen, target, old):
    """SRC-X-01: the drill points to the learner's own result and never prints it."""
    goal = _strict(content.MODULES["m04"].derivations[target].target)
    for seed in range(20):
        p = gen(np.random.default_rng(seed))
        assert goal not in _strict(p.prompt + p.why)
        assert old not in p.prompt + p.why
        assert target in p.prompt


def test_no_m04_drill_states_any_derivation_result():
    module = content.MODULES["m04"]
    goals = {d: _strict(x.target) for d, x in module.derivations.items()}
    for concept in module.concepts.values():
        for gen in concept.generators:
            for seed in range(10):
                p = gen(np.random.default_rng(seed))
                text = _strict(p.prompt + p.why)
                for d, goal in goals.items():
                    assert goal not in text, f"{gen.__name__} states {d}"


def test_frozen_drill_avoids_the_critical_inclination():
    """SRC-M04-04: e_f = -(J3/2J2)(R/a) sin i is not defined where d(argp)/dt of J2 vanishes."""
    crit = np.degrees(np.arccos(np.sqrt(0.2)))
    for seed in range(300):
        p = m04.g_frozen_e(np.random.default_rng(seed))
        i = float(p.prompt.split("i = ")[1].split()[0])
        assert abs(i - crit) > 5 and abs(i - (180 - crit)) > 5, i


def _c2():
    return next(c for c in checks_m04.CHECKS if c.id == "m04.C2")


def test_mean_versus_osculating_statement_follows_vallado_p650():
    """SRC-M04-01: at first order the input choice changes a rate only at order J2^2."""
    stmts = dict((s, k) for k, s in _c2().statements)
    assert "Secular-rate formulas give the right answer with osculating elements as input." \
        not in stmts
    hits = [k for s, k in stmts.items() if "osculating instead of mean" in s and "J2^2" in s]
    assert hits == [True]


def test_c2_general_statements_are_qualified():
    """SRC-M04-03: node/apsides drift and the km swing of a hold only in general / inclined."""
    texts = [s for _k, s in _c2().statements]
    assert "The node and the line of apsides drift secularly." not in texts
    assert "The osculating semi-major axis oscillates by kilometres in LEO." not in texts
    assert any(s.startswith("In general, the node and the line of apsides") for s in texts)
    assert any("51.6 deg" in s and "osculating semi-major axis" in s for s in texts)


def test_interview_node_rate_range_matches_eq_9_37():
    """SRC-M04-02: -(3/2) n J2 (R/a)^2 at 1200 km and 300 km, e = 0, in deg/day."""
    ends = []
    for h in (1200e3, 300e3):
        a = m04.R_E + h
        ends.append(np.degrees(-1.5 * m04._n(a) * m04.J2 * (m04.R_E / a) ** 2) * 86400)
    text = f"about {round(ends[0] * 2) / 2:.1f} to {round(ends[1] * 2) / 2:.1f} deg/day"
    i01 = next(q for q in m04.INTERVIEW if q.id == "m04.i01")
    assert any(text in k for k in i01.key_points), text
    assert "computed −5.5 to −8.5" in _read("sources", "m04.md")


def test_frozen_phase_space_condition_and_lab_jump_wording():
    """SRC-M04-05 and SRC-M04-06."""
    l2 = _read("lessons", "m04", "L2_secular_j2.md")
    flat = re.sub(r"\s+", " ", l2)
    assert "If you start away from the fixed point" not in flat
    assert "for starting values close to the frozen values, the mean eccentricity" in flat
    assert "If you start close to the frozen point" in flat
    lab = _read("labs", "m04_imu_logging_allan.md")
    assert "single jump mimics white noise" not in re.sub(r"\s+", " ", lab).lower()
    assert "single spike in the rate" in re.sub(r"\s+", " ", lab)


def test_density_contract_says_extrapolate():
    """SRC-M04-07: the contract matches the grader at 90 km (first band's formula)."""
    for text in (_read("workspace", "m04_perturbations.py"),
                 _read("gnclab", "stubs", "m04_perturbations.py"),
                 _read("lessons", "m04", "L3_drag.md")):
        flat = re.sub(r"[\s#]+", " ", text)
        assert "Below the first row use the first row;" not in flat
        assert "Below the first row, use the first row." not in flat
        assert "extrapolate" in flat
    from graders.m04._support import ATMO, ref_density
    h0, rho0, H = ATMO[0]
    assert np.isclose(ref_density(90e3), rho0 * np.exp(10e3 / H))


def test_citation_slips():
    """SRC-M04-08, SRC-X-04, SRC-M04-09."""
    l1 = _read("lessons", "m04", "L1_cowell_and_j2.md")
    l2 = _read("lessons", "m04", "L2_secular_j2.md")
    ws = _read("workspace", "m04_perturbations.py")
    for text in (l1, l2, ws):
        assert "p. 1108" not in text
    assert "§3.2.1" not in l1
    assert "inside back cover" in l1 and "Eq. 8-23" in l1
    src = _read("sources", "m04.md")
    row = {int(m.group(1)): m.group(0) for m in re.finditer(r"^\| (\d+) \|.*$", src, re.M)}
    assert "Eq. 8-3, p. 525" in row[5]
    assert "Eq. 8-28, p. 551" in row[45]
    assert "§3.2, p. 132" in row[2]
