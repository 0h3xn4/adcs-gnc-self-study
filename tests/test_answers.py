"""Self-tests of the drill answer checker over every drill generator.

SPOILER WARNING: these tests generate drill problems and use their answers.

They check the checker, not one formula: a wrong relation (a missing
factor of 2, a lost square root, a wrong power of ten) must never be
marked correct, and the "expected" value the tool prints must itself be
accepted.
"""

import re

import numpy as np
import pytest

from gnclab import answers, content, drills
from gnclab.paths import repo_root

GENERATORS = [
    pytest.param(cid, gen, id=f"{cid}:{gen.__name__}")
    for m in content.MODULES.values()
    for cid, c in m.concepts.items()
    for gen in c.generators
]

DRAWS = 200
ZERO = 1e-9  # a truth below this (relative to the answer size) is zero by design


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _draws(gen, seed=11):
    rng = np.random.default_rng(seed)
    for _ in range(DRAWS):
        p = gen(rng)
        yield p, np.atleast_1d(np.asarray(p.answer, dtype=float))


def _ok(p, given):
    return answers.matches(given, p.answer, p.atol, p.rtol, p.sign_ambiguous)


@pytest.mark.parametrize("cid,gen", GENERATORS)
def test_wrong_magnitudes_fail(cid, gen):
    """AUD-01: 0, 0.5x, 2x and 10x the true answer are never accepted.

    A draw whose truth lies within a few ``atol`` of zero is zero at the
    precision the prompt states, so a wrong factor cannot be seen there.
    Such draws may happen by chance (an angle near 0), but never often:
    a tolerance that swallows the answer in many draws is the AUD-01 bug.
    """
    inside = 0
    for p, t in _draws(gen):
        size = float(np.max(np.abs(t)))
        if size < ZERO:
            continue
        if size <= 3 * float(np.max(p.atol)):
            inside += 1
            continue
        for factor in (0.0, 0.5, 2.0, 10.0):
            assert not _ok(p, factor * t), (factor, p.prompt)
    assert inside <= 0.02 * DRAWS, f"{inside}/{DRAWS} answers are inside the absolute tolerance"


@pytest.mark.parametrize("cid,gen", GENERATORS)
def test_exact_answer_and_zero_components_pass(cid, gen):
    """The truth passes, and typing 0 for a component that is zero passes."""
    for p, t in _draws(gen):
        assert _ok(p, t), p.prompt
        scale = max(1.0, float(np.max(np.abs(t))))
        cleaned = np.where(np.abs(t) < ZERO * scale, 0.0, t)
        assert _ok(p, cleaned), p.prompt


@pytest.mark.parametrize("cid,gen", GENERATORS)
def test_printed_expected_value_passes(cid, gen):
    """AUD-13: the "expected" value printed after a miss is itself accepted."""
    for p, t in _draws(gen):
        shown = answers.fmt(p.answer, p.atol, p.rtol)
        assert _ok(p, answers.parse(shown)), (shown, p.prompt)


def test_fmt_keeps_small_values():
    # 2e-05 must not print as 0.0000
    assert answers.parse(answers.fmt(2e-5, 0.0, 2e-3))[0] == pytest.approx(2e-5, rel=1e-3)
    assert answers.parse(answers.fmt(2451545.123456, 2e-5, 0.0))[0] == pytest.approx(
        2451545.123456, abs=2e-6)


def test_relative_tolerance_is_the_default():
    assert answers.matches(1.001e-4, 1e-4)
    assert not answers.matches(2e-4, 1e-4)
    assert not answers.matches(0.0, 1e-4)


def test_tolerance_text():
    assert answers.tolerance_text(0.0, 2e-3) == "within 0.2 % of the answer"
    assert answers.tolerance_text(0.05, 0.0, "deg") == "within ±0.05 deg"
    assert answers.tolerance_text(1e-3, 1e-3, "m/s") == "within 0.1 % of the answer + 0.001 m/s"


def _session(monkeypatch, capsys, reply):
    p = content.module("m03").concepts["m03.julian-date"].generators[0](np.random.default_rng(5))
    monkeypatch.setattr(drills.state, "record_concept", lambda *a, **k: None)
    concept = content.concept("m03.julian-date")
    drills._ask(p, concept, input_fn=lambda _: reply)
    return p, capsys.readouterr().out


def test_prompt_states_the_precision(monkeypatch, capsys):
    """AUD-13: the required precision is shown before the learner answers."""
    p, out = _session(monkeypatch, capsys, "skip")
    before_answer = out.split("skipped")[0]
    assert answers.tolerance_text(p.atol, p.rtol, p.unit) in before_answer


def test_miss_shows_value_that_passes(monkeypatch, capsys):
    p, out = _session(monkeypatch, capsys, "0")
    shown = out.split("expected ")[1].split()[0]
    assert _ok(p, answers.parse(shown))


@pytest.mark.parametrize("cid,gen", GENERATORS)
def test_every_generator_has_an_independent_check(cid, gen):
    """AUD-03: each generator is named in a test of its module.

    The test must recompute the answer by an independent method (another
    formula, scipy, python-control, simulation) from the printed prompt.
    "Prompt not empty, answer finite" is not a check.
    """
    mid = cid.split(".")[0]
    files = [repo_root() / "tests" / f"test_{mid}.py"]
    if mid == "m01":
        files.append(repo_root() / "tests" / "test_tool.py")
    text = "\n".join(f.read_text(encoding="utf-8") for f in files if f.exists())
    assert re.search(rf"\b{gen.__name__}\b", text), (
        f"{cid}: no test in {', '.join(f.name for f in files)} names {gen.__name__}")
