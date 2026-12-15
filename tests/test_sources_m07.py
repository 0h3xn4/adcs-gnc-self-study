"""Source-audit regression tests for Module 7 (findings SRC-M07-01..07, SRC-X-01).

SPOILER WARNING: this file names derivation results of Module 7 so that it can
check that drills do not print them. Do not read it while you study Module 7.
"""

import re

import numpy as np
import pytest

from gnclab import content
from gnclab.content.checks import m07 as checks
from gnclab.content import m07
from gnclab.paths import repo_root

M07 = content.module("m07")
LESSONS = repo_root() / "lessons" / "m07"


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _norm(text: str) -> str:
    """Ignore spaces, '*', brackets and backslashes; read '**' as '^'."""
    text = text.replace("**", "^")
    return re.sub(r"[\s*()\[\]{}\\]", "", text)


# Forms of the m07 derivation results (and of their key last step) that a drill
# prompt or why line must not print.
_FORBIDDEN = {
    "m07.D1": ["(M + m) g theta", "(M + m) g/(M L)", "(M+m)*g/(M*L)"],
    "m07.D2": ["exp(-zeta pi / sqrt(1 - zeta^2))", "exp(-pi zeta / sqrt(1 - zeta^2))",
               "-ln Mp / sqrt(pi^2 + ln^2 Mp)"],
    "m07.D4": ["(1 + sT/2)/(1 - sT/2)", "(2 - aT)/(2 + aT)", "(1 - aT/2)/(1 + aT/2)"],
    "m07.D5": ["sqrt(a^2 + b^2 q/r)", "2aP - b^2 P^2/r + q"],
    "m07.D6": ["Kd / sqrt(2 J Kp)", "sqrt(Kp/(2J))", "(Kp/2) dtheta", "J s^2 + Kd s + Kp/2",
               "stiffness is Kp/2", "Kd = 2 zeta wn J", "Kp = 2 J wn^2"],
    "m07.D8": ["sqrt(wi/(4k))", "wi/(4 zeta^2)", "s^2 + wi s + k wi", "sqrt(k wi)"],
}


def _drill_texts(n=40):
    for concept in M07.concepts.values():
        for gen in concept.generators:
            rng = np.random.default_rng(11)
            for _ in range(n):
                p = gen(rng)
                yield concept.id, gen.__name__, p


def test_no_m07_drill_prints_a_derivation_result():
    """SRC-X-01: drill prompts and why lines refer to the learner's own Dn result."""
    targets = {d: _norm(der.target) for d, der in M07.derivations.items()}
    forbidden = {d: [_norm(f) for f in fs] for d, fs in _FORBIDDEN.items()}
    for cid, name, p in _drill_texts():
        text = _norm(p.prompt + p.why)
        for d, t in targets.items():
            assert t not in text, f"{name} ({cid}) states {d}"
        for d, fs in forbidden.items():
            for f in fs:
                assert f not in text, f"{name} ({cid}) states a form of {d}: {f}"


@pytest.mark.parametrize("gen, dn", [
    (m07.g_scalar_lqr, "m07.D5"), (m07.g_pd_zeta, "m07.D6"), (m07.g_pd_gains, "m07.D6"),
    (m07.g_cascade_zeta, "m07.D8"), (m07.g_overshoot, "m07.D2"),
    (m07.g_zeta_from_overshoot, "m07.D2"),
])
def test_rewritten_drills_point_to_the_derivation(gen, dn):
    """The rewritten drills stay answerable: they name the derivation to use."""
    rng = np.random.default_rng(2)
    for _ in range(20):
        p = gen(rng)
        assert dn in p.prompt + p.why


def _statements(cid):
    return [s for _key, s in next(c for c in checks.CHECKS if c.id == cid).statements]


def test_c1_no_final_check_claim():
    """SRC-M07-01: hardware tests come after the nonlinear simulation."""
    assert not any("final check" in s for s in _statements("m07.C1"))


def test_c2_delay_margin_statement_has_its_conditions():
    """SRC-M07-02: one gain crossover, phase margin in radians (FBS p. 10-17)."""
    s = [s for s in _statements("m07.C2") if "delay margin" in s and "phase margin" in s]
    assert s and all("one gain crossover" in x and "radians" in x for x in s)
    i02 = next(q for q in m07.INTERVIEW if q.id == "m07.i02")
    point = next(k for k in i02.key_points if "delay margin" in k)
    assert "one gain crossover" in point and "rad" in point


def test_c6_no_usual_priority_claim():
    """SRC-M07-03: the yaw-first order is the module's allocator, not a general practice."""
    assert not any("usual" in s for s in _statements("m07.C6"))


def test_lesson_citations():
    def read(name):
        return " ".join((LESSONS / name).read_text(encoding="utf-8").split())

    l3, l4, l5 = (read(n) for n in ("L3_state_feedback.md", "L4_attitude_control.md",
                                    "L5_cascade_allocation.md"))
    # SRC-M07-04: FBS Theorem 7.3 gives existence, not uniqueness.
    assert "is unique (FBS Theorem 7.3)" not in l3
    assert "uniquely defined" in l3
    # SRC-M07-05: Kashyap & Lessard state a unique stabilising P >= 0, not P > 0.
    assert "unique positive definite solution of this kind" not in l3
    assert "P \\succeq 0" in l3
    # SRC-M07-06: FBS states disturbance reduction for the velocity loop only.
    assert "says both for the current and velocity loops" not in l5
    # SRC-M07-07: lesson and workspace docstring agree on delta = 0.
    assert "\\delta = 0" in l4


def test_checks_keep_two_true_and_two_false():
    for c in checks.CHECKS:
        keys = [k for k, _ in c.statements]
        assert keys.count(True) >= 2 and keys.count(False) >= 2, c.id
