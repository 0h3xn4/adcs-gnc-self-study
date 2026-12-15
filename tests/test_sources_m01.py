"""Source-audit regressions for Module 1 (findings SRC-M01, SRC-X-01).

SPOILER WARNING: these tests read derivation targets and exam keys.
"""

import re
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as Rot

from gnclab import answers, content
from gnclab.content import m01
from gnclab.content.checks import m01 as checks_m01

ROOT = Path(__file__).resolve().parents[1]


def _strict(text: str) -> str:
    """Ignore spaces, backslashes, '*', brackets, and '**' vs '^'."""
    text = text.replace("**", "^")
    return re.sub(r"[\s\\*()\[\]{}]", "", text)


def _read(*parts: str) -> str:
    return ROOT.joinpath(*parts).read_text(encoding="utf-8")


def _flat(text: str) -> str:
    return " ".join(text.split())


def _check(cid: str):
    return next(c for c in checks_m01.CHECKS if c.id == cid)


def test_principal_angle_drill_uses_the_learners_d1():
    """SRC-X-01: the drill points to the learner's own D1 result and never prints it."""
    goal = _strict(content.MODULES["m01"].derivations["m01.D1"].target)
    for seed in range(20):
        p = m01.g_principal_angle(np.random.default_rng(seed))
        text = p.prompt + p.why
        assert goal not in _strict(text)
        assert "acos" not in text and "arccos" not in text
        assert "m01.D1" in p.prompt


def test_no_m01_drill_states_any_derivation_result():
    module = content.MODULES["m01"]
    goals = {d: _strict(x.target) for d, x in module.derivations.items()}
    for concept in module.concepts.values():
        for gen in concept.generators:
            for seed in range(10):
                p = gen(np.random.default_rng(seed))
                text = _strict(p.prompt + p.why)
                for d, goal in goals.items():
                    assert goal not in text, f"{gen.__name__} states {d}"


def test_small_angle_drill_accepts_the_exact_rotation_vector():
    """SRC-M01-13: over the whole angle range, the exact vector is also accepted."""
    rng = np.random.default_rng(1)
    for _ in range(2000):
        p = m01.g_small_angle(rng)
        dq = np.array([float(x) for x in re.findall(r"[-+]?\d+\.\d+", p.prompt)[:4]])
        exact = Rot.from_quat(dq).as_rotvec()
        assert answers.matches(exact, p.answer, p.atol, p.rtol, p.sign_ambiguous)
        assert not answers.matches(dq[:3], p.answer, p.atol, p.rtol, p.sign_ambiguous)


def test_integrator_why_marks_the_euler_order_as_inference():
    """SRC-M01-12: Vallado states the global order for RK4 only."""
    for seed in range(10):
        why = m01.g_integrator_order(np.random.default_rng(seed)).why
        assert "Eq. 8-5" in why and "follows" in why


def test_exam_statements_are_unambiguous():
    """SRC-M01-02, SRC-M01-03."""
    c5 = [s for _k, s in _check("m01.C5").statements]
    assert "Hamilton and M&C quaternions differ only in where the scalar is stored." not in c5
    assert any("conventions differ only in where" in s for s in c5)
    assert "about one coordinate axis" in _check("m01.C3").stem
    for check in checks_m01.CHECKS:
        keys = [k for k, _s in check.statements]
        assert keys.count(True) >= 2 and keys.count(False) >= 2, check.id


def test_lesson_text_follows_the_sources():
    """SRC-M01-01, -04, -08, -09, -10, -11, -14."""
    l1, l2, l3, l4 = (_flat(_read("lessons", "m01", name)) for name in (
        "L1_frames_and_dcms.md", "L2_euler_angles.md", "L3_quaternions.md",
        "L4_kinematics.md"))
    assert "between an estimate (or actual)" not in l3
    assert "Eqs. 2.179, 6.11" in l3
    assert "when mixing them (p. 37)" not in l3 and "(p. 38)" in l3
    assert "only fails at 180 deg" not in l3 and "loses accuracy near it" in l3
    assert "does not take the shortest path" not in l3
    assert "not guaranteed to take the shortest path" in l3
    assert "course rule" in l4
    assert "atan2" in l2.split("There are 12 valid sequences")[0].split("Ranges:")[1]
    assert "The grader tests both cases." in l1


def test_stub_contract_matches_the_sources():
    """SRC-M01-08, -14: the stub and the workspace copy agree and state the contract."""
    stub = _read("gnclab", "stubs", "m01_attitude.py")
    assert stub == _read("workspace", "m01_attitude.py")
    assert "atan2" in stub.split("def dcm_to_euler321")[1].split('"""')[1]
    assert "relative" in stub.split("def dcm_to_axis_angle")[1].split('"""')[1]


def test_grader_hint_names_the_rate_direction():
    """SRC-M01-15."""
    text = _read("graders", "m01", "test_l4_kinematics.py")
    assert "check which frame omega is in" not in text
    assert "B relative to N" in text


def test_l1_grader_checks_the_tiny_angle_itself():
    """SRC-M01-14: 'the grader tests both cases' covers the small-angle precision point."""
    text = _read("graders", "m01", "test_l1_frames.py")
    assert "phi_true=phi" in text


def test_sources_table_locations():
    """SRC-M01-04 to -07."""
    src = _read("sources", "m01.md")
    rows = {m.group(1): m.group(0) for m in re.finditer(r"^\| (\d+) \|.*$", src, re.M)}
    assert "Solà p. 38" in rows["50"]
    assert "§6.2.2" in rows["61"] and "§6.2.2" in rows["68"]
    d6 = next(line for line in src.splitlines() if line.startswith("| D6"))
    assert "§7.2, Eq. (7.6b)" in d6
    assert "Heun" not in src
