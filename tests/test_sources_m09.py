"""Source-audit regressions for Module 9 (findings SRC-M09, SRC-X-01, SRC-X-05).

SPOILER WARNING: this file calls the drill generators and reads derivation targets.
"""

import importlib.util
import re
from pathlib import Path

import numpy as np

from gnclab import content
from gnclab.content import m09
from gnclab.content.checks import m09 as checks_m09

ROOT = Path(__file__).resolve().parents[1]
G_MOON = 1.62  # the flat-Moon gravity of the drill (m/s^2)


def _strict(text: str) -> str:
    """Ignore spaces, backslashes, '*', brackets, and '**' vs '^'."""
    text = text.replace("**", "^")
    return re.sub(r"[\s\\*()\[\]{}]", "", text)


def _lesson(name: str) -> str:
    return (ROOT / "lessons" / "m09" / name).read_text(encoding="utf-8")


def _gravity_loss_case(p):
    m = re.search(r"thrust (\d+) N, Isp = (\d+) s, m0 = (\d+) kg, burn (\d+) s", p.prompt)
    v = re.search(r"vx = (\d+) m/s", p.prompt)
    assert m and v, p.prompt
    F, isp, m0, tf = (float(x) for x in m.groups())
    return F, isp, m0, tf, float(v.group(1))


def test_gravity_loss_drill_is_physically_possible():
    """SRC-M09-01: with vh = 0 at start and end, the thrust must give vx and cancel
    g t_f, so the ideal delta-v is at least sqrt(vx^2 + (g t_f)^2)."""
    rng = np.random.default_rng(1)
    for _ in range(4000):
        p = m09.g_gravity_loss(rng)
        F, isp, m0, tf, vx = _gravity_loss_case(p)
        mdot = F / (isp * 9.80665)
        assert m0 - mdot * tf > 0.2 * m0, p.prompt
        dv = isp * 9.80665 * np.log(m0 / (m0 - mdot * tf))
        bound = np.hypot(vx, G_MOON * tf)
        assert dv >= bound + 10.0, p.prompt
        assert p.answer > 0 and abs(p.answer - (dv - vx)) < 1e-6
        assert 1400 <= vx <= 1900, p.prompt


def test_gravity_loss_prompt_states_the_vertical_end_conditions():
    """SRC-M09-01: the learner can see that the vertical speed is 0 at both ends."""
    p = m09.g_gravity_loss(np.random.default_rng(0))
    assert "vertical speed is 0 at the start and at the end" in p.prompt
    assert f"g = {G_MOON}" in p.prompt


def test_round_turn_drill_uses_the_learners_d1():
    """SRC-X-01: g_gt_round points to the learner's own D1 result and never prints it."""
    goal = _strict(content.MODULES["m09"].derivations["m09.D1"].target)
    for seed in range(20):
        p = m09.g_gt_round(np.random.default_rng(seed))
        assert goal not in _strict(p.prompt + p.why)
        assert "g/V-V/R+h" not in _strict(p.prompt + p.why)
        assert "m09.D1" in p.prompt


def test_no_m09_drill_states_any_derivation_result():
    """SRC-X-01, stricter comparison than tests/test_book.py."""
    module = content.MODULES["m09"]
    targets = {d.id: _strict(d.target) for d in module.derivations.values()}
    for concept in module.concepts.values():
        for gen in concept.generators:
            for seed in range(10):
                p = gen(np.random.default_rng(seed))
                text = _strict(p.prompt + p.why)
                for did, t in targets.items():
                    assert t not in text, f"{gen.__name__} states {did}"


def test_round_turn_moon_radius_is_vallado_table_d3():
    """SRC-X-05: Moon radius 1738.0 km as in Vallado Table D-3 and lesson L1."""
    seen = False
    for seed in range(40):
        p = m09.g_gt_round(np.random.default_rng(seed))
        if "Moon" in p.prompt:
            seen = True
            assert "R = 1738000 m" in p.prompt
    assert seen
    assert "R = 1738$ km" in _lesson("L1_ascent_guidance.md")


def test_lts_extrapolation_drill_states_free_downrange():
    """SRC-M09-09: the linear tangent law needs a free downrange."""
    p = m09.g_lts_linear(np.random.default_rng(0))
    assert "free downrange" in p.prompt


def test_c5_socp_statement_names_the_taylor_step():
    """SRC-M09-03: the change of variables alone does not give an SOCP."""
    c5 = next(c for c in checks_m09.CHECKS if c.id == "m09.C5")
    socp = [s for _key, s in c5.statements if "second-order cone" in s]
    assert socp and all("Taylor" in s for s in socp)


def test_primer_vector_naming_is_not_used():
    """SRC-M09-08: the sources disagree on the sign of the primer vector."""
    c2 = next(c for c in checks_m09.CHECKS if c.id == "m09.C2")
    assert not any("primer" in s for _key, s in c2.statements)
    assert all("primer" not in kp for q in m09.INTERVIEW for kp in q.key_points)
    assert "primer" not in _lesson("L1_ascent_guidance.md")


def test_grader_tmin_is_the_tutorial_value():
    """SRC-M09-04: Malyuta Tutorial Eq. 108d prints rho_min = 4.971 kN."""
    spec = importlib.util.spec_from_file_location(
        "_m09_support", ROOT / "graders" / "m09" / "_support.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.MARS["T_min"] == 4971.0
    assert "4971" in _lesson("L3_convex_descent.md")


def test_l2_names_the_everett_sign_note():
    """SRC-M09-02: Everett & Iyer Eqs. 3, 4, 9 as printed have sign errors."""
    l2 = _lesson("L2_polynomial_descent.md")
    assert "printed signs differ" in l2 and "sources/m09.md" in l2
    src = (ROOT / "sources" / "m09.md").read_text(encoding="utf-8")
    assert "r0 and r_f swapped" in src


def test_l3_flags_the_tutorial_notation():
    """SRC-M09-07: the Tutorial's sigma is our Gamma, its xi is our sigma."""
    l3 = _lesson("L3_convex_descent.md")
    assert r"$\xi$" in l3
