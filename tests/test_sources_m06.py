"""Source-audit regression tests for Module 6 (findings SRC-M06-01 to -11, SRC-X-01).

SPOILER WARNING: this file names derivation targets and exam statement texts.
Do not read it while you study Module 6.
"""

import re

import numpy as np
import pytest

from gnclab import content
from gnclab.content.checks import m06 as checks_m06
from gnclab.paths import repo_root

M06 = content.module("m06")
ROOT = repo_root()


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


_ALIASES = {"sigma_v": "sv", "sigma_u": "su", "sigma1": "s1", "sigma2": "s2"}


def _strict(text: str) -> str:
    """Spaces, '*', brackets and backslashes ignored; '**' read as '^'; symbol aliases."""
    text = text.replace("**", "^")
    for long, short in _ALIASES.items():
        text = text.replace(long, short)
    return re.sub(r"[\s*()\[\]{}\\]", "", text)


def _targets():
    return {d.id: _strict(d.target) for d in M06.derivations.values()}


def test_no_m06_drill_text_states_a_derivation_target():
    """SRC-X-01: drill prompts and why lines say "your Dn result", never the target."""
    targets = _targets()
    for concept in M06.concepts.values():
        for gen in concept.generators:
            rng = np.random.default_rng(5)
            for _ in range(20):
                p = gen(rng)
                text = _strict(p.prompt + p.why)
                for did, t in targets.items():
                    assert t not in text, f"{concept.id} ({gen.__name__}) states {did}"


def test_no_m06_interview_key_point_states_a_derivation_target():
    """`gnclab interview` prints the key points: they must not give a derivation target."""
    targets = _targets()
    for q in M06.interview:
        text = _strict(" ".join(q.key_points))
        for did, t in targets.items():
            assert t not in text, f"{q.id} states {did}"


def test_allan_drills_do_not_name_the_rrw_read_point():
    """L2 leaves the tau at which K is read to D4; drills and i04 must not give it."""
    rng = np.random.default_rng(3)
    for _ in range(20):
        p = M06.concepts["m06.allan"].generators[1](rng)
        assert "3 s" not in p.why
    i04 = next(q for q in M06.interview if q.id == "m06.i04")
    assert not any("3 s" in kp for kp in i04.key_points)


_REMOVED = [
    "bias instability",                       # SRC-M06-01: term taught by no source read
    "few clusters remain",                    # SRC-M06-04: unsourced reliability claim
    "grows without bound",                    # SRC-M06-03: unsourced, condition missing
    "check the conventions first",            # SRC-M06-05: practice advice as an exam key
    "should be checked against finite differences",   # SRC-M06-05
]


def test_unsourced_exam_keys_are_gone():
    texts = [s for c in checks_m06.CHECKS for _, s in c.statements]
    texts += [kp for q in M06.interview for kp in q.key_points]
    joined = " ".join(texts).lower()
    for phrase in _REMOVED:
        assert phrase not in joined, phrase


def test_nis_statement_is_specific():
    """SRC-M06-02: the chi-square(m) key holds for a consistent linear KF, stated as such."""
    c6 = next(c for c in checks_m06.CHECKS if c.id == "m06.C6")
    nis = [s for k, s in c6.statements if "NIS" in s and "chi-square" in s]
    assert nis and all("consistent" in s and "linear" in s for s in nis)


def test_statement_sets_keep_two_true_and_two_false():
    for c in checks_m06.CHECKS:
        keys = [k for k, _ in c.statements]
        assert keys.count(True) >= 2 and keys.count(False) >= 2, c.id


def _read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def test_lesson_and_stub_corrections():
    l1, l2 = _read("lessons/m06/L1_ekf.md"), _read("lessons/m06/L2_sensor_models.md")
    l3, l4 = _read("lessons/m06/L3_wahba.md"), _read("lessons/m06/L4_mekf.md")
    # SRC-M06-06: MEKF history is in Markley et al. 2005, Sec. III.C
    assert "§III.C" in l4 and "§II.C" not in l4.replace("§III.C", "")
    assert "§II.C" not in _read("sources/m06.md").replace("§III.C", "")
    # SRC-M06-07: the QUEST measurement model is not isotropic noise
    assert "isotropic noise $\\sigma_i$ (the QUEST" not in l3
    stub = _read("gnclab/stubs/m06_nav.py")
    assert "isotropic noise of\n    standard deviation sigma (n,) rad (QUEST" not in stub
    assert stub == _read("workspace/m06_nav.py")
    # SRC-M06-08: M&C do not call local fields a constant offset
    assert "constant offset $\\mathbf b_{hi}$" not in l2
    # SRC-M06-09: the drills do not compute the along-line-of-sight spread
    assert "compute both effects" not in l1
    # SRC-M06-05: finite-difference test is a course instruction, not "always"
    assert "Always\ntest it against" not in l1
    # SRC-M06-10: 30 deg is a 1-sigma draw per axis, not the error size
    assert "from a 30 deg initial error" not in l4
    # SRC-M06-11: the 2-DOF NIS count needs normalised vectors
    for rel, key in (("projects/m06_attitude_estimator.md", "**2**"),
                     ("labs/m06_mekf_on_drone.md", "2 DOF")):
        text = _read(rel)
        assert key in text, rel
        at = text.index(key)
        assert "normalised" in text[at - 300:at + 100], rel
