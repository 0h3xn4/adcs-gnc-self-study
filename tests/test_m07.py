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
from scipy.linalg import expm
from scipy.optimize import brentq, linprog
from scipy.spatial.transform import Rotation as Rot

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


# ---- independent checks of the remaining drill generators (AUD-03) -----------

def _each(gen, n=100, seed=0):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        yield gen(rng)


def _accepts(p, ref):
    """A learner who computes ``ref`` from the printed prompt is marked correct."""
    from gnclab import answers
    return answers.matches(np.asarray(ref, dtype=float), p.answer, p.atol, p.rtol,
                           p.sign_ambiguous)


def _after(text, key):
    return _nums(text.split(key, 1)[1])[0]


def _int_matrix(text):
    rows = re.findall(r"\[([-+0-9., ]+)\]", text)
    return np.array([[float(x) for x in r.split(",")] for r in rows])


def _cstep(f, x, h=1e-30):
    return f(x + 1j * h).imag / h


def test_pendulum_jacobian_drill_vs_complex_step():
    for p in _each(m07.g_pendulum_jacobian):
        L, c = _after(p.prompt, "L = "), _after(p.prompt, "c = ")
        th0 = np.pi if "upright" in p.prompt else 0.0
        assert _accepts(p, _cstep(lambda th: -(9.81 / L) * np.sin(th) - c * 0.0, th0))


def _cartpole_accels(M, m, L, th, thd, u, g=9.81):
    """Lagrange equations of the cart-pole, solved for [p_ddot, theta_ddot]."""
    mass = np.array([[M + m, m * L * np.cos(th)], [m * L * np.cos(th), m * L * L]])
    rhs = np.array([u + m * L * np.sin(th) * thd ** 2, m * g * L * np.sin(th)])
    det = mass[0, 0] * mass[1, 1] - mass[0, 1] * mass[1, 0]
    return np.array([(rhs[0] * mass[1, 1] - mass[0, 1] * rhs[1]) / det,
                     (mass[0, 0] * rhs[1] - mass[1, 0] * rhs[0]) / det])


def test_cartpole_entry_drill_vs_lagrange_complex_step():
    for p in _each(m07.g_cartpole_entry):
        M, m, L = _after(p.prompt, "M = "), _after(p.prompt, "m = "), _after(p.prompt, "L = ")
        if "A[3,2]" in p.prompt:
            ref = _cstep(lambda th: _cartpole_accels(M, m, L, th, 0.0, 0.0)[0], 0.0)
        elif "A[4,2]" in p.prompt:
            ref = _cstep(lambda th: _cartpole_accels(M, m, L, th, 0.0, 0.0)[1], 0.0)
        else:
            ref = _cstep(lambda u: _cartpole_accels(M, m, L, 0.0, 0.0, u)[1], 0.0)
        assert _accepts(p, ref)


def test_eig_max_real_drill_vs_characteristic_roots():
    for p in _each(m07.g_eig_max_real):
        A = _int_matrix(p.prompt)
        roots = np.roots([1, -(A[0, 0] + A[1, 1]), A[0, 0] * A[1, 1] - A[0, 1] * A[1, 0]])
        assert _accepts(p, roots.real.max())


def test_spectral_radius_drill_vs_power_growth():
    for p in _each(m07.g_spectral_radius):
        A = _int_matrix(p.prompt)
        roots = np.roots([1, -(A[0, 0] + A[1, 1]), A[0, 0] * A[1, 1] - A[0, 1] * A[1, 0]])
        assert _accepts(p, np.abs(roots).max())
        # the norm of A^k grows or shrinks like rho^k
        k = 400
        growth = np.linalg.norm(np.linalg.matrix_power(A, k), 2) ** (1 / k)
        assert growth == pytest.approx(np.abs(roots).max(), rel=0.03, abs=1e-3)


def _second_order_step(zeta, wn):
    A = np.array([[0, 1.0], [-wn * wn, -2 * zeta * wn]])
    B, C = np.array([0, wn * wn]), np.array([1.0, 0])
    Ainv = np.linalg.inv(A)
    return lambda t: C @ Ainv @ (expm(A * t) - np.eye(2)) @ B


def _first_peak(zeta, wn):
    from scipy.optimize import minimize_scalar
    y = _second_order_step(zeta, wn)
    t = np.linspace(0, 10 / (zeta * wn), 800)
    ys = np.array([y(tk) for tk in t])
    k = int(np.argmax(np.r_[False, (ys[1:-1] > ys[:-2]) & (ys[1:-1] >= ys[2:]), False]))
    res = minimize_scalar(lambda s: -y(s), bounds=(t[k - 1], t[k + 1]), method="bounded",
                          options={"xatol": 1e-12})
    return res.x, -res.fun


def test_peak_time_drill_vs_step_response():
    for p in _each(m07.g_peak_time, n=20):
        zeta, wn = _after(p.prompt, "zeta = "), _after(p.prompt, "wn = ")
        assert _accepts(p, _first_peak(zeta, wn)[0])


def test_zeta_from_overshoot_drill_vs_step_response():
    for p in _each(m07.g_zeta_from_overshoot, n=16):
        os_ = _nums(p.prompt)[1] / 100
        z = brentq(lambda z: _first_peak(z, 1.0)[1] - 1 - os_, 0.05, 0.95, xtol=1e-10)
        assert _accepts(p, z)


def test_pi_zero_drill_vs_control():
    for p in _each(m07.g_pi_zero):
        kp, ki = _after(p.prompt, "kp = "), _after(p.prompt, "ki = ")
        assert _accepts(p, control.zeros(control.tf([kp, ki], [1, 0]))[0].real)


def test_dfilter_drills_vs_frequency_response_and_sympy():
    for p in _each(m07.g_dfilter):
        kd, tau = _after(p.prompt, "kd = ") if "kd = " in p.prompt else None, _after(p.prompt, "tau = ")
        if "high frequency" in p.prompt:
            D = control.tf([kd, 0], [tau, 1])
            assert _accepts(p, abs(D(1j * 1e9)))
        else:
            dt = _after(p.prompt, "dt = ")
            z, k = sp.symbols("z k")
            s = (1 - 1 / z) / dt                          # backward Euler
            num, den = sp.fraction(sp.together(k * s / (tau * s + 1)))
            den = sp.Poly(sp.expand(den), z).all_coeffs()  # den(z) = d1 z + d0
            # D_k d1 + D_{k-1} d0 = ... so a = -d0 / d1
            assert _accepts(p, float(-den[1] / den[0]))


def test_delay_margin_drill_vs_loop_phase():
    for p in _each(m07.g_delay_margin):
        pm, wgc = _nums(p.prompt)[:2]
        # a loop k/(s(s+a)) with exactly this phase margin and crossover
        a = wgc * np.tan(np.radians(pm))
        k = wgc * np.hypot(wgc, a)
        L = control.tf([k], [1, a, 0])
        gm, pm_c, _, wgc_c = control.margin(L)
        assert pm_c == pytest.approx(pm, rel=1e-6) and wgc_c == pytest.approx(wgc, rel=1e-6)
        # extra delay T turns the phase at crossover by -wgc T; find where it reaches -180 deg
        T = brentq(lambda T: np.angle(L(1j * wgc)) - wgc * T + np.pi, 0, 10, xtol=1e-14)
        assert _accepts(p, T)


def test_tustin_pole_drill_vs_control_c2d():
    for p in _each(m07.g_tustin_pole):
        a, T = _after(p.prompt, "s = -"), _after(p.prompt, "T = ")
        method = "tustin" if "Tustin" in p.prompt else "zoh"
        sysd = control.c2d(control.tf([1], [1, a]), T, method=method)
        assert _accepts(p, control.poles(sysd)[0].real)


def test_prewarp_drill_vs_bilinear_map():
    for p in _each(m07.g_prewarp):
        T, wd = _after(p.prompt, "T = "), _after(p.prompt, "w_d = ")
        z = np.exp(1j * wd * T)
        s = 2 / T * (z - 1) / (z + 1)
        assert abs(s.real) < 1e-9
        assert _accepts(p, s.imag)


def test_char_poly_drill_vs_numpy_poly():
    for p in _each(m07.g_char_poly):
        assert _accepts(p, np.poly(_int_matrix(p.prompt))[1:])


def test_dc_gain_drill_vs_control():
    for p in _each(m07.g_dc_gain):
        A = _int_matrix(p.prompt.split("B =")[0])
        B = np.array(_nums(p.prompt.split("B =")[1].split("]")[0]))[:, None]
        C = np.array(_nums(p.prompt.split("C =")[1].split("]")[0]))[None, :]
        D = _after(p.prompt, "D = ")
        assert _accepts(p, control.dcgain(control.ss(A, B, C, D)))


def test_ctrb_det_drill_vs_control():
    for p in _each(m07.g_ctrb_det):
        A = _int_matrix(p.prompt.split("B =")[0])
        B = np.array(_nums(p.prompt.split("B =")[1].split("]")[0]))[:, None]
        assert _accepts(p, np.linalg.det(control.ctrb(A, B)))


def _poles(wn, zeta):
    return np.roots([1, 2 * zeta * wn, wn * wn])


def test_companion_K_drill_vs_ackermann():
    for p in _each(m07.g_companion_K):
        A = _int_matrix(p.prompt.split("B =")[0])
        wn, zeta = _after(p.prompt, "wn = "), _after(p.prompt, "zeta = ")
        K = control.acker(A, np.array([[0.0], [1.0]]), _poles(wn, zeta))
        assert _accepts(p, np.asarray(K).ravel())


def test_observer_double_int_drill_vs_ackermann():
    A, C = np.array([[0, 1.0], [0, 0]]), np.array([[1.0, 0]])
    for p in _each(m07.g_observer_double_int):
        pole = -_after(p.prompt, "s = -")
        L = control.acker(A.T, C.T, [pole, pole]).T
        assert _accepts(p, np.asarray(L).ravel())


def test_separation_drill_vs_full_closed_loop():
    for p in _each(m07.g_separation):
        n = int(_after(p.prompt, "n = "))
        pc = _nums(p.prompt.split("eig(A - BK) = ")[1].split("]")[0])
        po = _nums(p.prompt.split("eig(A - LC) = ")[1].split("]")[0])
        A = np.diag(np.ones(n - 1), 1)                  # chain of integrators
        A[-1] = np.arange(1, n + 1) * 0.1               # with some feedback
        B = np.eye(n)[:, [-1]]
        C = np.eye(n)[[0]]
        K = np.atleast_2d(control.acker(A, B, pc))
        L = np.atleast_2d(control.acker(A.T, C.T, po)).T
        closed = np.block([[A, -B @ K], [L @ C, A - B @ K - L @ C]])
        eig = np.linalg.eigvals(closed)
        assert _accepts(p, eig.real.max())


def test_pd_gains_drill_vs_linearised_quaternion_loop():
    for p in _each(m07.g_pd_gains):
        J, wn, zeta = _after(p.prompt, "J = "), _after(p.prompt, "wn = "), _after(p.prompt, "zeta = ")
        stiff = _cstep(lambda th: np.sin(th / 2), 0.0)   # d(dq_v)/d(angle)
        # J s^2 + Kd s + Kp stiff = J (s^2 + 2 zeta wn s + wn^2)
        target = J * np.poly(_poles(wn, zeta)).real
        assert _accepts(p, [target[2] / stiff, target[1]])


def test_pd_torque_sign_drill_vs_short_rotation_vector():
    for p in _each(m07.g_pd_torque_sign):
        q = np.array(_nums(p.prompt.split("q = [")[1].split("]")[0]))
        Kp = _after(p.prompt, "Kp = ")
        rv = Rot.from_quat(q).as_rotvec()               # scipy: the short way, angle <= pi
        ang = np.linalg.norm(rv)
        # M&C dq = q (q_ref = identity); torque pushes back along the short rotation
        assert _accepts(p, -Kp * np.sin(ang / 2) * rv / ang)


def test_hysteresis_drill_vs_schmitt_trigger():
    for p in _each(m07.g_hysteresis):
        delta = _after(p.prompt, "delta = ")
        h = _after(p.prompt, "h_prev = ")
        dq4 = _after(p.prompt, "dq4 = ")
        if h > 0 and dq4 < -delta:
            new = -1.0
        elif h < 0 and dq4 > delta:
            new = 1.0
        else:
            new = h
        assert _accepts(p, new)


def test_gyro_term_drill_vs_component_formula():
    for p in _each(m07.g_gyro_term):
        J1, J2, J3 = _nums(p.prompt.split("diag(")[1].split("]")[0])
        w1, w2, w3 = _nums(p.prompt.split("omega = ")[1].split("]")[0])
        assert _accepts(p, [(J3 - J2) * w2 * w3, (J1 - J3) * w3 * w1, (J2 - J1) * w1 * w2])


def test_torque_saturation_drill_vs_scale_search():
    for p in _each(m07.g_torque_saturation):
        tau = np.array(_nums(p.prompt.split("tau = ")[1].split("]")[0]))
        tmax = _after(p.prompt, "<= ")
        s = brentq(lambda s: np.linalg.norm(s * tau) - tmax, 0, 1, xtol=1e-14)
        assert _accepts(p, s * tau)


def _cascade_zeta(wi, k):
    outer = control.feedback(control.tf([wi * k], [1, wi, 0]))
    _, a1, a0 = np.ravel(outer.den[0][0]) / np.ravel(outer.den[0][0])[0]
    return a1 / (2 * np.sqrt(a0))      # zeta of s^2 + 2 zeta wn s + wn^2 (> 1: overdamped)


def test_cascade_zeta_drill_vs_control_damp():
    for p in _each(m07.g_cascade_zeta):
        wi = _after(p.prompt, "wi = ")
        if "Give the damping ratio" in p.prompt:
            assert _accepts(p, _cascade_zeta(wi, _after(p.prompt, "k = ")))
        else:
            z = _after(p.prompt, "zeta = ")
            assert _accepts(p, brentq(lambda k: _cascade_zeta(wi, k) - z, wi / 100, 10 * wi,
                                      xtol=1e-12))


def test_hover_drill_vs_mixer_geometry():
    for p in _each(m07.g_hover):
        m = _after(p.prompt, "mass ")
        T = np.linalg.solve(_ref_mixer(0.15, 0.02), [m * 9.81, 0, 0, 0])
        assert np.allclose(T, T[0])
        assert _accepts(p, T[0])
