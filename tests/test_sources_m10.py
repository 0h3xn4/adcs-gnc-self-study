"""Source-audit regressions for Module 10 (findings SRC-M10, SRC-X-01, SRC-V09-02)."""

import re
from pathlib import Path

import numpy as np
import pytest

from gnclab import content
from gnclab.content import m10
from gnclab.content.checks import m10 as checks_m10

ROOT = Path(__file__).resolve().parents[1]


def _strict(text: str) -> str:
    """Ignore spaces, backslashes, '*', brackets, and '**' vs '^'."""
    text = text.replace("**", "^")
    return re.sub(r"[\s\\*()\[\]{}]", "", text)


def _lesson(name: str) -> str:
    return (ROOT / "lessons" / "m10" / name).read_text(encoding="utf-8")


@pytest.mark.parametrize("gen, target", [
    (m10.g_mass_error, "m10.D3"),
    (m10.g_cf_bias, "m10.D4"),
    (m10.g_wilson, "m10.D8"),
])
def test_drill_uses_the_learners_derivation(gen, target):
    """SRC-X-01: the drill points to the learner's own result and never prints it."""
    goal = _strict(content.MODULES["m10"].derivations[target].target)
    for seed in range(20):
        p = gen(np.random.default_rng(seed))
        assert goal not in _strict(p.prompt + p.why)
        assert target in p.prompt


def test_no_m10_drill_states_any_derivation_result():
    module = content.MODULES["m10"]
    goals = {d: _strict(x.target) for d, x in module.derivations.items()}
    for concept in module.concepts.values():
        for gen in concept.generators:
            for seed in range(10):
                p = gen(np.random.default_rng(seed))
                text = _strict(p.prompt + p.why)
                for d, goal in goals.items():
                    assert goal not in text, f"{gen.__name__} states {d}"


def test_specific_force_statements_are_not_ambiguous():
    """SRC-M10-01: no 'steady flight' wording in C2 or in interview i05."""
    c2 = next(c for c in checks_m10.CHECKS if c.id == "m10.C2")
    texts = [s for _key, s in c2.statements]
    assert not any("steady flight" in s for s in texts)
    assert not any(s.startswith("Accelerometer tilt is valid near hover") for s in texts)
    i05 = next(q for q in m10.INTERVIEW if q.id == "m10.i05")
    assert not any("steady flight" in k for k in i05.key_points)


def test_lesson_text_fixes():
    l2, l3, l4 = (_lesson(n) for n in ("L2_closed_loop_sil.md", "L3_flight_code_c.md",
                                       "L4_verification_validation.md"))
    assert "found in many papers" not in l2                           # SRC-M10-02
    assert "(§4.2.2, p. 12)" in l4 and "p. 14)" not in l4             # SRC-M10-03
    cmd = re.search(r"```\n(gcc [^\n]*)\n```", l3).group(1)            # SRC-M10-04
    assert "-fPIC" in cmd.split()
    assert "undefined symbols outside `libm`," not in l3               # SRC-M10-05
    assert "Table 2" not in l4 and "Lesson 2" in l4                    # SRC-V09-02


def test_lesson_compile_flags_match_the_grader():
    """SRC-M10-04: the lesson's command line lists exactly the grader's flags."""
    support = (ROOT / "graders" / "m10" / "_support.py").read_text(encoding="utf-8")
    l3 = _lesson("L3_flight_code_c.md")
    cmd = re.search(r"```\n(gcc [^\n]*)\n```", l3).group(1).split()[1:]
    for flag in cmd:
        assert f'"{flag}"' in support, flag


def test_default_params_docstring_does_not_claim_a_hardware_source():
    """SRC-M10-06: hardware/drone.md does not give the default vehicle's numbers."""
    for path in ("workspace/m10_sixdof.py", "gnclab/stubs/m10_sixdof.py"):
        text = (ROOT / path).read_text(encoding="utf-8")
        assert "5-inch quad of hardware/drone.md" not in text


def test_sources_table_rows():
    """SRC-M10-07 and the rows of the corrected claims."""
    src = (ROOT / "sources" / "m10.md").read_text(encoding="utf-8")
    rows = {int(m.group(1)): m.group(0) for m in re.finditer(r"^\| (\d+) \|.*$", src, re.M)}
    def col(n, i):
        return rows[n].split("|")[i]
    assert "§1.3, p. 6, Def. 1" in col(39, 4) and "§2, Def. 1" not in col(39, 4)
    assert "7 items" not in col(62, 3) and "6 sections" in col(62, 3)
    assert "§4.2.2, p. 12" in col(47, 4)
