"""Self-tests of the gnclab tool (not of your workspace code).

SPOILER WARNING: these tests check drill answers and derivation targets
against independent references.
"""

import datetime as dt

import numpy as np
import pytest
import sympy as sp
from scipy.spatial.transform import Rotation as Rot

from gnclab import answers, content, notebooks, state
import importlib
derive = importlib.import_module("gnclab.derive")

M01 = content.module("m01")


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


# ---- answers ---------------------------------------------------------------

@pytest.mark.parametrize("text,value", [
    ("0.5", [0.5]), ("sqrt(2)/2", [np.sqrt(2) / 2]), ("[1, 2, 3]", [1, 2, 3]),
    ("1 2 3", [1, 2, 3]), ("cos(30*deg)", [np.sqrt(3) / 2]), ("2^3", [8.0]),
    ("-0.1; 0.2", [-0.1, 0.2]),
])
def test_parse(text, value):
    assert np.allclose(answers.parse(text), value)


def test_parse_rejects_garbage():
    with pytest.raises(answers.AnswerError):
        answers.parse("foo(")


def test_sign_ambiguous():
    q = np.array([0.1, 0.2, 0.3, np.sqrt(1 - 0.14)])
    assert answers.matches(-q, q, sign_ambiguous=True)
    assert not answers.matches(-q, q)


# ---- drills ----------------------------------------------------------------

@pytest.mark.parametrize("cid", list(M01.concepts))
def test_generators_produce_valid_problems(cid):
    rng = np.random.default_rng(1)
    for gen in M01.concepts[cid].generators:
        for _ in range(50):
            p = gen(rng)
            assert p.prompt and p.why
            assert np.all(np.isfinite(np.atleast_1d(p.answer)))


def test_elementary_entry_matches_textbook_matrices():
    """The scipy-based helper must reproduce the textbook passive R1, R2, R3."""
    from gnclab.content.m01 import _A_elem
    a = 0.4
    c, s = np.cos(a), np.sin(a)
    R1 = np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    R2 = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    R3 = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    for k, R in enumerate([R1, R2, R3]):
        assert np.allclose(_A_elem(k, a), R)


def test_quat_product_answer_obeys_composition():
    from gnclab.content.m01 import _A_q, g_quat_product
    rng = np.random.default_rng(2)
    for _ in range(100):
        p = g_quat_product(rng)
        q = np.array([float(x) for x in p.prompt.split("q = [")[1].split("]")[0].split(",")])
        r = np.array([float(x) for x in p.prompt.split("p = [")[1].split("]")[0].split(",")])
        assert np.allclose(_A_q(p.answer / np.linalg.norm(p.answer)),
                           _A_q(q / np.linalg.norm(q)) @ _A_q(r / np.linalg.norm(r)), atol=1e-3)


def test_drill_session_updates_queue(monkeypatch):
    from gnclab import drills
    replies = iter(["0 0 0 0", "0"])
    right, total = drills.run_concepts(["m01.quat-def", "m01.euler321"], seed=0,
                                       input_fn=lambda _: next(replies))
    assert (right, total) == (0, 2)
    st = state.load()
    assert st["concepts"]["m01.quat-def"]["box"] == 1


# ---- review queue ----------------------------------------------------------

def test_leitner_schedule():
    day = dt.date(2026, 1, 1)
    e = state.record_concept("x", True, day)
    assert e["box"] == 1 and e["due"] == "2026-01-02"
    day2 = day + dt.timedelta(days=1)
    e = state.record_concept("x", True, day2)
    assert e["box"] == 2 and e["due"] == "2026-01-05"
    e = state.record_concept("x", False, day)
    assert e["box"] == 1 and e["due"] == "2026-01-02"
    assert state.due_concepts(dt.date(2026, 1, 2)) == ["x"]
    assert state.due_concepts(dt.date(2026, 1, 1)) == []


# ---- derivation targets against independent references ---------------------

def _check_target(did, reference, n=40, seed=3):
    item = content.derivation(did)
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}), "numpy")
    rng = np.random.default_rng(seed)
    for _ in range(n):
        pt = item.sampler(rng)
        assert np.isclose(f(*[pt[s] for s in item.symbols]), reference(pt), atol=1e-10), did


def test_D1_trace():
    _check_target("m01.D1", lambda p: np.trace(Rot.from_rotvec([0.3, 0.4, np.sqrt(0.75)] * np.array(
        [1, 1, 1]) / np.linalg.norm([0.3, 0.4, np.sqrt(0.75)]) * p["phi"]).as_matrix()))


def test_D2_euler_element():
    _check_target("m01.D2", lambda p: Rot.from_euler(
        "ZYX", [p["psi"], p["theta"], p["phi"]]).as_matrix().T[1, 0])


def test_D3_yaw_rate():
    def ref(p):
        # numerical yaw rate from the DCM kinematics dA/dt = -[w x] A
        from scipy.linalg import expm
        w = np.array([p["w1"], p["w2"], p["w3"]])
        wx = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
        A = Rot.from_euler("ZYX", [0.2, p["theta"], p["phi"]]).as_matrix().T
        h = 1e-6
        yaw = [Rot.from_matrix((expm(-wx * s) @ A).T).as_euler("ZYX")[0] for s in (h, -h)]
        return (yaw[0] - yaw[1]) / (2 * h)
    item = content.derivation("m01.D3")
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}))
    rng = np.random.default_rng(4)
    for _ in range(30):
        p = item.sampler(rng)
        assert np.isclose(f(*[p[s] for s in item.symbols]), ref(p), rtol=1e-5, atol=1e-6)


def test_D4_quat_element():
    _check_target("m01.D4", lambda p: Rot.from_quat(
        [p["q1"], p["q2"], p["q3"], p["q4"]]).as_matrix().T[0, 1])


def test_D5_series():
    t = sp.Symbol("dth")
    series = sp.series(sp.cos(t / 2), t, 0, 3).removeO()
    assert derive.is_correct("m01.D5", str(series))


def test_D6_q4_rate():
    def ref(p):
        q = np.array([p["q1"], p["q2"], p["q3"], p["q4"]])
        w = np.array([p["w1"], p["w2"], p["w3"]])
        h = 1e-6
        def step(s):
            r = Rot.from_quat(q).as_matrix().T
            wx = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
            from scipy.linalg import expm
            qn = Rot.from_matrix((expm(-wx * s) @ r).T).as_quat()
            return qn if qn @ q > 0 else -qn
        return (step(h)[3] - step(-h)[3]) / (2 * h)
    item = content.derivation("m01.D6")
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}))
    rng = np.random.default_rng(5)
    for _ in range(30):
        p = item.sampler(rng)
        assert np.isclose(f(*[p[s] for s in item.symbols]), ref(p), atol=1e-7)


def test_derive_accepts_equivalent_forms_and_rejects_wrong():
    assert derive.is_correct("m01.D1", "3 - 4*sin(phi/2)**2")
    assert derive.is_correct("m01.D4", "2*q1*q2 + 2*q3*q4")
    assert not derive.is_correct("m01.D4", "2*(q1*q2 - q3*q4)")
    with pytest.raises(ValueError):
        derive.is_correct("m01.D1", "theta")


# ---- content integrity -------------------------------------------------------

def test_lessons_reference_existing_files():
    from gnclab.paths import repo_root
    for lesson in M01.lessons:
        assert (repo_root() / lesson.grader).exists(), lesson.grader
        assert (repo_root() / lesson.source).exists(), lesson.notebook
        for c in lesson.concepts:
            assert c in M01.concepts
    assert (repo_root() / M01.project).exists()


def test_notebook_conversion():
    nb = notebooks.md_to_notebook("# T\n\ntext\n\n```python\nx = 1\n```\n\nmore\n")
    kinds = [c.cell_type for c in nb.cells[1:]]       # cell 0: autoreload (AUD-12)
    assert kinds == ["markdown", "code", "markdown"]
    assert nb.cells[2].source == "x = 1"


def test_next_steps_on_fresh_state():
    from gnclab.progress import next_steps
    steps = next_steps()
    assert "m01.L1" in steps[0]


def test_cli_records_exam_and_interview():
    from gnclab.cli import main
    assert main(["exam-log", "m01", "7.5", "--kind", "oral", "--notes", "x"]) == 0
    state.record_interview("m01.i01", 2, 30.0)
    st = state.load()
    assert st["exams"][-1]["score"] == 7.5
    assert st["interview"]["m01.i01"]["scores"] == [2]


def test_reset_needs_confirmation(tmp_path, monkeypatch):
    from gnclab.cli import main
    state.record_concept("m01.quat-def", True)
    assert main(["reset"]) == 1
    assert state.load()["concepts"]
    monkeypatch.setenv("GNCLAB_ROOT", str(tmp_path))  # keep the real PROGRESS.md
    assert main(["reset", "--yes"]) == 0
    assert state.load()["concepts"] == {}


def test_cli_derive_accepts_leading_minus():
    from gnclab.cli import main
    assert main(["derive", "m01.D6", "-(q1*w1 + q2*w2 + q3*w3)/2"]) == 0
    assert main(["derive", "m01.D6", "-", "(q1*w1", "+", "q2*w2", "+", "q3*w3)/2"]) == 0


def test_lab_files_exist():
    from gnclab.paths import repo_root
    for mod in content.MODULES.values():
        if mod.hardware.endswith(".md"):   # a lab brief; free text is also allowed
            assert (repo_root() / mod.hardware).exists(), mod.hardware
