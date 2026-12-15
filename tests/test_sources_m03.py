"""Source-audit fixes for Module 3 (SRC-M03-01 to -10, SRC-X-01).

SPOILER WARNING: this file names derivation targets of Module 3.
"""

import re
from collections import Counter
from pathlib import Path

import numpy as np

from gnclab.content import m03

ROOT = Path(__file__).resolve().parents[1]


def _norm(s: str) -> str:
    s = s.replace("**", "^")
    return re.sub(r"[\s*()\[\]{}_]", "", s)


# Drill text must not give a derivation result in any algebraic form (SRC-X-01).
LEAKS = {
    m03.g_visviva_speed: ["mu(2/r-1/a)", "2/r-1/a"],                 # D1
    m03.g_sma_from_rv: ["2/r-v^2/mu", "2/r-1/a"],                    # D1 solved for a
    m03.g_E_from_nu: ["tan(E/2)=", "tan(nu/2)", "(1-e)/(1+e)"],      # D5
    m03.g_nu_from_E: ["tan(nu/2)=", "tan(E/2)", "(1+e)/(1-e)"],      # D5 inverted
    m03.g_newton_step: ["1-ecosE", "/(1-ecos"],                      # D6
    m03.g_geodetic: ["(1-e^2)+h", "N(1-e^2)"],                       # D8
}


def test_drills_do_not_state_a_derivation_result():
    for gen, leaks in LEAKS.items():
        rng = np.random.default_rng(1)
        for _ in range(5):
            p = gen(rng)
            text = _norm(p.prompt + " " + p.why)
            for leak in leaks:
                assert _norm(leak) not in text, (gen.__name__, leak)


def test_drills_point_to_the_derivation_they_use():
    uses = {m03.g_visviva_speed: "D1", m03.g_sma_from_rv: "D1", m03.g_E_from_nu: "D5",
            m03.g_nu_from_E: "D5", m03.g_newton_step: "D6", m03.g_geodetic: "D8"}
    for gen, d in uses.items():
        p = gen(np.random.default_rng(2))
        assert f"m03.{d}" in p.prompt + p.why, gen.__name__


def test_exam_statements_are_unambiguous():
    src = (ROOT / "gnclab/content/checks/m03.py").read_text()
    # SRC-M03-01: the old elevation statement had two defensible keys
    assert "The local 'up' direction for elevation angles is the ellipsoid normal." not in src
    # SRC-M03-02: GMST depends on UT1 only in the IAU-82 model
    assert '"GMST is computed from UT1, not from TT."' not in src
    assert "IAU-82" in src


def test_iss_label_is_gone():
    for f in ("graders/m03/test_l1_two_body.py", "gnclab/viz_m03.py"):
        assert "ISS" not in (ROOT / f).read_text(), f


def test_project_names_only_read_sources():
    assert "Curtis" not in (ROOT / "projects/m03_two_body_propagator.md").read_text()


def test_claims_table_numbers_are_unique():
    rows = re.findall(r"^\| (\d+) \|", (ROOT / "sources/m03.md").read_text(), re.M)
    dup = [n for n, k in Counter(rows).items() if k > 1]
    assert not dup, dup


def test_lesson_wording_fixes():
    l1 = (ROOT / "lessons/m03/L1_two_body.md").read_text()
    l2 = (ROOT / "lessons/m03/L2_orbital_elements.md").read_text()
    l4 = (ROOT / "lessons/m03/L4_frames_and_time.md").read_text()
    assert "constant\noffset becomes an along-track error" in l1   # SRC-M03-04
    assert "just below $2\\pi$" not in l2               # SRC-M03-08
    assert "M&C write" in l4                           # SRC-M03-10
    # SRC-M03-03: exact f is not cited to M&C p. 34
    assert "1/298.257223563 (M&C" not in l4


def test_interview_start_value_location():
    """SRC-M03-06: M +/- e is in Vallado 2.2.5, not on the Hybrid Solutions pages."""
    src = (ROOT / "gnclab/content/m03.py").read_text()
    assert "algorithm in 2.2.5 starts at M +/- e" in src
    assert "M +/- e or a series start (pp. 74-77)" not in src
