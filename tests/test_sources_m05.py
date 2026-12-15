"""Source-audit regressions for Module 5 (findings SRC-M05, SRC-X-01, SRC-V05-01).

SPOILER WARNING: these tests name drill generators, exam statements and a
grader case.
"""

import re
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest

from gnclab import content
from gnclab.content import m05
from gnclab.content.checks import m05 as checks_m05

ROOT = Path(__file__).resolve().parents[1]
EPS = np.finfo(float).eps


def _strict(text: str) -> str:
    """Ignore spaces, backslashes, '*', brackets, and '**' vs '^'."""
    text = text.replace("**", "^")
    return re.sub(r"[\s\\*()\[\]{}]", "", text)


def _read(*parts: str) -> str:
    return ROOT.joinpath(*parts).read_text(encoding="utf-8")


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _check(cid):
    return next(c for c in checks_m05.CHECKS if c.id == cid)


def _interview(qid):
    return " ".join(next(q for q in m05.INTERVIEW if q.id == qid).key_points)


# ---- SRC-M05-01: the stiff kf_update case lies above the round-off floor -------

@pytest.mark.parametrize("seed", [5, 6, 7])
def test_stiff_grader_case_is_resolvable_in_double_precision(seed):
    """Smallest true posterior eigenvalue >= 100 x eps |P| for every grader trial."""
    from graders.m05.test_l2_kalman import _stiff_case

    mp.mp.dps = 50
    rng = np.random.default_rng(seed)
    for m in (2, 3):
        for _ in range(10):
            P, H, R = _stiff_case(rng, m)
            Pm, Hm, Rm = (mp.matrix(a.tolist()) for a in (P, H, R))
            lam = min(mp.eigsy((Pm ** -1 + Hm.T * Rm ** -1 * Hm) ** -1)[0])
            assert float(lam) >= 100 * EPS * np.abs(P).max(), (seed, m, float(lam))


def test_kf_update_contract_matches_floating_point():
    ws = _read("workspace", "m05_estimation.py")
    assert ws == _read("gnclab", "stubs", "m05_estimation.py")
    doc = _flat(ws[ws.index("def kf_update"):ws.index("def kalman_filter")])
    assert "R ~ 1e-8" not in doc
    assert "R ~ 1e-4" in doc and "round-off" in doc.lower()
    l2 = _flat(_read("lessons", "m05", "L2_kalman_filter.md"))
    assert "The short form can lose symmetry and definiteness" not in l2
    assert "not impossible" in l2 and "NFBP §5.2.1, p. 42" in l2


# ---- SRC-X-01: drills use the learner's derivation, never print it -------------

@pytest.mark.parametrize("gen, target", [
    (m05.g_lin_var, "m05.D1"),
    (m05.g_scalar_gain, "m05.D3"),
    (m05.g_cv_qd, "m05.D5"),
])
def test_drill_uses_the_learners_derivation(gen, target):
    goal = _strict(content.MODULES["m05"].derivations[target].target)
    for seed in range(20):
        p = gen(np.random.default_rng(seed))
        assert goal not in _strict(p.prompt + p.why)
        assert target in p.prompt + p.why


def test_no_m05_drill_states_any_derivation_result():
    module = content.MODULES["m05"]
    goals = {d: _strict(x.target) for d, x in module.derivations.items()}
    for concept in module.concepts.values():
        for gen in concept.generators:
            for seed in range(10):
                p = gen(np.random.default_rng(seed))
                text = _strict(p.prompt + p.why)
                for d, goal in goals.items():
                    assert goal not in text, f"{gen.__name__} states {d}"


# ---- exam statements (SRC-M05-02 .. 05) ------------------------------------------

def test_exam_statements_follow_the_sources():
    texts = {cid: [s for _k, s in _check(cid).statements]
             for cid in ("m05.C3", "m05.C4", "m05.C5", "m05.C6")}
    assert not any("natural for orbit determination" in s for s in texts["m05.C3"])
    assert not any(s.startswith("Take R from sensor data first") for s in texts["m05.C5"])
    assert "An unobservable state keeps its prior covariance, or it grows with Q." \
        not in texts["m05.C6"]
    assert any("build up during the step" in s for s in texts["m05.C4"])
    for c in checks_m05.CHECKS:
        keys = [k for k, _s in c.statements]
        assert keys.count(True) >= 2 and keys.count(False) >= 2, c.id


# ---- interview key points (SRC-M05-02, 03, 04, 10, 11, 12) -----------------------

def test_interview_key_points_follow_the_sources():
    assert "twice the digits" not in _interview("m05.i06")
    i07 = _interview("m05.i07")
    assert "misses the correlations, e.g." not in i07
    assert _strict("q*dt**3/3") not in _strict(i07)
    assert "Q too small or a model error: the gain goes to zero" not in _interview("m05.i05")
    assert "R from sensor data first" not in _interview("m05.i03")
    assert "Batch is natural for orbit determination" not in _interview("m05.i08")
    assert "Unobservable states keep their prior covariance (or grow with Q)" \
        not in _interview("m05.i09")


# ---- lesson text and citations (SRC-M05-06 .. 09, 13; SRC-V05-01) ----------------

def test_lesson_citations_and_wording():
    l1 = _flat(_read("lessons", "m05", "L1_least_squares.md"))
    l2 = _flat(_read("lessons", "m05", "L2_kalman_filter.md"))
    l4 = _flat(_read("lessons", "m05", "L4_consistency.md"))
    assert "With that choice, $\\hat{\\mathbf x}$ is unbiased" not in l1
    assert "For any weight" in l1
    assert "Theorem 8.4, p. 8-19." not in l2 and "Theorem 8.4, p. 8-18" in l2
    assert "(M&C Table 12.2; NFBP" not in l2
    assert "The grader checks this to $10^{-8}$." not in l2 and "10^{-7}" in l2
    assert "Its covariance is smaller than the filter's" not in l4
    assert "no larger than the filter's" in l4


def test_grader_comment_sigma_level():
    """SRC-M05-14."""
    assert "about 5 sigma bound" not in _read("graders", "m05", "test_l1_least_squares.py")
