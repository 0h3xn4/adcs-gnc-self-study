"""Self-tests of Module 7 content (not of your workspace code).

SPOILER WARNING: these tests check drill answers and derivation targets
against independent references (python-control, scipy, complex-step
derivatives, linear programming).
"""

import importlib
import re

import control
import numpy as np
import pytest
import sympy as sp
from scipy.linalg import solve_continuous_are
from scipy.optimize import brentq, linprog

from gnclab import content
from gnclab.paths import repo_root

derive = importlib.import_module("gnclab.derive")
m07 = importlib.import_module("gnclab.content.m07")
M07 = content.module("m07")


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _nums(text):
    return [float(x) for x in re.findall(r"[-+]?\d+\.?\d*(?:e[-+]?\d+)?", text)]


def _ref_mixer(l, k):
    """Mixer from r x F and the reaction torque (independent of content._mixer)."""
    d = l / np.sqrt(2)
    pos = np.array([[d, d, 0], [-d, -d, 0], [d, -d, 0], [-d, d, 0]])
    spin = [np.array([0, 0, -1.0]), np.array([0, 0, -1.0]), np.array([0, 0, 1.0]), np.array([0, 0, 1.0])]
    M = np.zeros((4, 4))
    for i in range(4):
        M[0, i] = 1.0
        M[1:, i] = np.cross(pos[i], [0, 0, -1.0]) - k * spin[i]
    return M


# ---- drills ------------------------------------------------------------------

@pytest.mark.parametrize("cid", list(M07.concepts))
def test_generators_produce_valid_problems(cid):
    rng = np.random.default_rng(1)
    for gen in M07.concepts[cid].generators:
        for _ in range(200):
            p = gen(rng)
            assert p.prompt and p.why
            a = np.atleast_1d(p.answer)
            assert np.all(np.isfinite(a))
            assert np.all(np.asarray(p.atol) >= 0) and p.rtol >= 0
            assert np.any(np.asarray(p.atol) > 0) or p.rtol > 0


def test_content_mixer_matches_geometry():
    for l, k in [(0.1, 0.01), (0.125, 0.016), (0.2, 0.02)]:
        assert np.allclose(m07._mixer(l, k), _ref_mixer(l, k))


def test_gain_margin_drill_vs_control():
    rng = np.random.default_rng(3)
    for _ in range(100):
        p = m07.g_gain_margin(rng)
        K, a, b = _nums(p.prompt.split("=", 1)[1])[:3]
        L = control.tf([K], np.polymul([1, 0], np.polymul([1, a], [1, b])))
        gm, _, wpc, _ = control.margin(L)
        ref = gm if "gain margin" in p.prompt else wpc
        assert np.isclose(p.answer, ref, rtol=1e-6)


def test_scalar_lqr_drill_vs_care():
    rng = np.random.default_rng(4)
    for _ in range(100):
        p = m07.g_scalar_lqr(rng)
        mt = re.search(r"x' = (\S+) x \+ (\S+) u, cost ∫ \((\S+) x\^2 \+ (\S+) u\^2\)", p.prompt)
        a, b, q, r = (float(v) for v in mt.groups())
        P = solve_continuous_are([[a]], [[b]], [[q]], [[r]])[0, 0]
        K = b * P / r
        ref = K if "Give K" in p.prompt else a - b * K
        assert np.isclose(p.answer, ref, rtol=1e-9), p.prompt


def test_pd_drills_vs_closed_loop_eigenvalues():
    rng = np.random.default_rng(5)
    for _ in range(100):
        p = m07.g_pd_zeta(rng)
        J, Kp, Kd = _nums(p.prompt.split("J =")[1])[0], _nums(p.prompt.split("Kp =")[1])[0], \
            _nums(p.prompt.split("Kd =")[1])[0]
        # one axis, exact dq_v = sin(phi/2); linearise by complex step
        h = 1e-30
        A = np.array([[0, 1.0], [-Kp * (np.sin((0 + 1j * h) / 2)).imag / h / J, -Kd / J]])
        a1, a0 = -np.trace(A), np.linalg.det(A)
        ref = a1 / (2 * np.sqrt(a0)) if "damping" in p.prompt else np.sqrt(a0)
        assert np.isclose(p.answer, ref, rtol=1e-9)


def test_mixer_drill_vs_geometry():
    rng = np.random.default_rng(6)
    for _ in range(100):
        p = m07.g_mixer_motor(rng)
        tail = p.prompt.split("l = ")[1]
        l, k = _nums(tail)[:2]
        T = _nums(tail.split("T = ")[1])[0]
        tau = np.array(_nums(tail.split("tau = [")[1].split("]")[0]))
        i = int(_nums(tail.split("motor ")[-1])[0]) - 1
        assert np.isclose(p.answer, np.linalg.solve(_ref_mixer(l, k), np.r_[T, tau])[i], atol=1e-12)


def test_yaw_scale_drill_vs_linprog():
    rng = np.random.default_rng(7)
    for _ in range(40):
        p = m07.g_yaw_scale(rng)
        T = _nums(p.prompt.split("Command T = ")[1])[0]
        tau = np.array(_nums(p.prompt.split("tau = [")[1].split("]")[0]))
        Mi = np.linalg.inv(_ref_mixer(0.125, 0.016))
        base, dv = Mi @ np.r_[T, tau[:2], 0], Mi @ np.r_[0, 0, 0, tau[2]]
        res = linprog([-1.0], A_ub=np.r_[dv, -dv].reshape(-1, 1),
                      b_ub=np.r_[5.0 - base, base - 0.5], bounds=[(0, 1)])
        assert np.isclose(p.answer, res.x[0], atol=1e-7)


def test_overshoot_drill_vs_simulation():
    rng = np.random.default_rng(8)
    for _ in range(10):
        p = m07.g_overshoot(rng)
        zeta = _nums(p.prompt.split("zeta =")[1])[0]
        t = np.linspace(0, 30 / zeta, 200001)
        y = np.squeeze(control.step_response(control.tf([1], [1, 2 * zeta, 1]), t).outputs)
        assert np.isclose(p.answer, 100 * (y.max() - 1), atol=1e-3)


# ---- derivation targets against independent references -----------------------

def _target(did):
    item = content.derivation(did)
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}), "numpy")
    return item, f


def _check(did, reference, n=30, seed=11, rtol=1e-7):
    item, f = _target(did)
    rng = np.random.default_rng(seed)
    for _ in range(n):
        pt = item.sampler(rng)
        assert np.isclose(f(*[pt[s] for s in item.symbols]), reference(pt), rtol=rtol, atol=1e-10), did


def test_D1_cartpole_complex_step():
    def ref(p):
        M, m, L, g = p["M"], p["m"], p["L"], p["g"]
        h = 1e-30
        th = 1j * h
        Mm = np.array([[M + m, m * L * np.cos(th)], [m * L * np.cos(th), m * L ** 2]])
        rhs = np.array([0.0, m * g * L * np.sin(th)])
        return np.linalg.solve(Mm, rhs)[1].imag / h
    _check("m07.D1", ref)


def test_D2_overshoot_simulated():
    def ref(p):
        z = p["zeta"]
        t = np.linspace(0, 20 / z, 400001)
        y = np.squeeze(control.step_response(control.tf([1], [1, 2 * z, 1]), t).outputs)
        return y.max() - 1
    _check("m07.D2", ref, n=8, rtol=1e-4)


def test_D3_crossover_root():
    _check("m07.D3", lambda p: brentq(
        lambda w: abs(p["wn"] ** 2 / (1j * w * (1j * w + 2 * p["zeta"] * p["wn"]))) - 1,
        1e-6, 1e4, xtol=1e-14, rtol=1e-14))


def test_D4_tustin_control():
    def ref(p):
        d = control.c2d(control.tf([1], [1, p["a"]]), p["T"], "tustin")
        return float(np.real(d.poles()[0]))
    _check("m07.D4", ref)


def test_D5_care():
    _check("m07.D5", lambda p: p["b"] * solve_continuous_are(
        [[p["a"]]], [[p["b"]]], [[p["q"]]], [[p["r"]]])[0, 0] / p["r"])


def test_D6_linearised_quaternion_pd():
    def ref(p):
        h = 1e-30
        kq = (np.sin((1j * h) / 2)).imag / h            # d(dq_v)/d(phi) at 0
        a1, a0 = p["Kd"] / p["J"], p["Kp"] * kq / p["J"]
        return a1 / (2 * np.sqrt(a0))
    _check("m07.D6", ref)


def test_D7_mixer_inverse():
    _check("m07.D7", lambda p: np.linalg.solve(_ref_mixer(p["l"], p["k"]),
                                               [p["T"], p["tx"], p["ty"], p["tz"]])[0])


def test_D8_cascade_closed_loop():
    def ref(p):
        s = control.tf("s")
        T = control.feedback(p["k"] * p["wi"] / (s + p["wi"]) / s, 1)
        den = np.asarray(T.den[0][0], float)
        den = den / den[0]
        return den[1] / (2 * np.sqrt(den[2]))
    _check("m07.D8", ref)


def test_derive_accepts_equivalent_and_rejects_wrong():
    assert derive.is_correct("m07.D6", "Kd/(2*sqrt(J*Kp/2))")
    assert not derive.is_correct("m07.D6", "Kd/(2*sqrt(J*Kp))")
    assert derive.is_correct("m07.D4", "(1 - a*T/2)/(1 + a*T/2)")
    assert not derive.is_correct("m07.D4", "exp(-a*T)")
    assert not derive.is_correct("m07.D7", "T/4 + sqrt(2)*(tx - ty)/(4*l) + tz/(4*k)")


# ---- content integrity ---------------------------------------------------------

def test_files_exist_and_ids_consistent():
    root = repo_root()
    assert len(M07.lessons) == 5
    for lesson in M07.lessons:
        assert (root / lesson.grader).exists(), lesson.grader
        assert (root / lesson.notebook).with_suffix(".md").exists(), lesson.notebook
        assert 2 <= len(lesson.concepts) <= 4
        for c in lesson.concepts:
            assert c in M07.concepts
        assert any(d.lesson == lesson.id for d in M07.derivations.values()), lesson.id
    assert (root / M07.project).exists()
    assert (root / M07.hardware).exists()
    assert (root / M07.extra["workspace"]).exists()
    assert 6 <= len(M07.derivations) <= 8
    assert 10 <= len(M07.interview) <= 12
    for q in M07.interview:
        assert 3 <= len(q.key_points) <= 4


def test_workspace_stub_lists_every_graded_function():
    text = (repo_root() / M07.extra["workspace"]).read_text()
    for name in ["linearize", "cartpole_linear", "is_stable", "ss_to_tf", "step_metrics", "PID",
                 "loop_margins", "sensitivity_peak", "discretize", "ctrb", "place_siso", "lqr",
                 "lqr_cost", "lqi", "observer_gain", "observer_closed_loop", "quat_pd_torque",
                 "hysteresis_sign", "saturate_torque", "simulate_attitude", "cascade_tfs",
                 "tune_cascade", "mixer_matrix", "allocate"]:
        assert re.search(rf"^(def|class) {name}\b", text, re.M), name
    assert "import control" not in text.replace("`import control`", "")
