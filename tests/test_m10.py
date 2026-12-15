"""Self-tests of Module 10 content (not of your workspace code).

SPOILER WARNING: these tests check drill answers and derivation targets
against independent references.
"""

import importlib
import inspect
import re

import numpy as np
import pytest
import sympy as sp
from scipy import stats
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation as Rot

from gnclab import content
from gnclab.paths import repo_root

derive = importlib.import_module("gnclab.derive")
M10 = content.module("m10")
G = 9.81
_NUM = r"(-?\d+(?:\.\d+)?(?:e-?\d+)?)"


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _val(text, before):
    m = re.search(re.escape(before) + r"\s*" + _NUM, text)
    assert m, (before, text)
    return float(m.group(1))


def _list(text, before):
    m = re.search(re.escape(before) + r"\s*\[([^\]]*)\]", text)
    assert m, (before, text)
    return np.array([float(x) for x in m.group(1).split(",")])


def _support():
    return importlib.import_module("graders.m10._support")


def _wrench_by_cross_products(f, arm, c_tau):
    """Thrust and torque from r_i x F_i (independent of the content mixer)."""
    S = _support()
    return S.ref_wrench(f, {"arm": arm, "c_tau": c_tau})


# ---- drills ----------------------------------------------------------------

@pytest.mark.parametrize("cid", list(M10.concepts))
def test_generators_produce_valid_problems(cid):
    rng = np.random.default_rng(10)
    for gen in M10.concepts[cid].generators:
        for _ in range(200):
            p = gen(rng)
            assert p.prompt and p.why
            assert np.all(np.isfinite(np.atleast_1d(p.answer)))


def test_rotor_torque_drill():
    from gnclab.content.m10 import g_rotor_torque
    rng = np.random.default_rng(1)
    for _ in range(100):
        p = g_rotor_torque(rng)
        arm, c = _val(p.prompt, "arm ="), _val(p.prompt, "c_tau =")
        f = _list(p.prompt, "f =")
        T, tau = _wrench_by_cross_products(f, arm, c)
        k = ["roll", "pitch", "yaw"].index(re.search(r"Give the (\w+)", p.prompt).group(1))
        assert np.isclose(p.answer, tau[k], atol=1e-12)


def test_allocation_drill():
    from gnclab.content.m10 import g_allocation
    rng = np.random.default_rng(2)
    for _ in range(100):
        p = g_allocation(rng)
        arm, c, T = _val(p.prompt, "arm ="), _val(p.prompt, "c_tau ="), _val(p.prompt, "T =")
        tau = _list(p.prompt, "[L, M, N] =")
        i = int(re.search(r"rotor (\d)", p.prompt.split("Give")[1]).group(1)) - 1
        cols = [np.concatenate([[_wrench_by_cross_products(e, arm, c)[0]],
                                _wrench_by_cross_products(e, arm, c)[1]]) for e in np.eye(4)]
        f = np.linalg.solve(np.column_stack(cols), np.concatenate([[T], tau]))
        assert np.isclose(p.answer, f[i], atol=1e-10)


def test_tilt_drill_force_balance():
    from gnclab.content.m10 import g_tilt_for_accel
    rng = np.random.default_rng(3)
    for _ in range(100):
        p = g_tilt_for_accel(rng)
        a = _val(p.prompt, "horizontally at")
        if "tilt angle" in p.prompt:
            th = np.radians(p.answer)
            # thrust/m = g / cos(th) holds altitude; horizontal part must be a
            assert np.isclose(G / np.cos(th) * np.sin(th), a, rtol=1e-4)
        else:
            m = _val(p.prompt, "A")
            T = p.answer
            assert np.isclose(np.sqrt((T / m) ** 2 - G ** 2), a, rtol=1e-6)


def test_specific_force_drill_with_6dof_model():
    from gnclab.content.m10 import g_specific_force
    S = _support()
    rng = np.random.default_rng(4)
    for _ in range(50):
        p = g_specific_force(rng)
        m, T = _val(p.prompt, "mass"), _val(p.prompt, "total thrust")
        par = S.params()
        par["m"] = m
        q = S.rand_quats(1, rng)[0]
        y = S.to_dcm_state(np.concatenate([np.zeros(6), q, rng.uniform(-1, 1, 3)]))
        vdot = S.dcm_rhs(par, np.full(4, T / 4))(0, y)[3:6]
        f_B = S.ref_A(q) @ (vdot - G * S.E3)
        assert np.allclose(f_B, [0, 0, p.answer], atol=1e-9)


def test_euler_equation_drill_conserves_momentum():
    """With the drill's omega_dot, d/dt (A^T J omega) equals A^T tau (finite difference)."""
    from gnclab.content.m10 import g_euler_equation
    rng = np.random.default_rng(5)
    for _ in range(30):
        p = g_euler_equation(rng)
        J = np.diag(_list(p.prompt, "J = diag(") * 1e-3)
        w, tau = _list(p.prompt, "omega ="), _list(p.prompt, "tau =")
        Ji = np.linalg.inv(J)

        def rhs(t, y):
            A, om = y[:9].reshape(3, 3), y[9:]
            wx = np.array([[0, -om[2], om[1]], [om[2], 0, -om[0]], [-om[1], om[0], 0]])
            return np.concatenate([(-wx @ A).ravel(), Ji @ (tau - np.cross(om, J @ om))])
        h = 1e-5
        sol = solve_ivp(rhs, (0, h), np.concatenate([np.eye(3).ravel(), w]), rtol=1e-12, atol=1e-14)
        H1 = sol.y[:9, -1].reshape(3, 3).T @ J @ sol.y[9:, -1]
        dH = (H1 - J @ w) / h
        assert np.allclose(dH, tau, atol=2e-6)
        assert np.allclose(p.answer, (sol.y[9:, -1] - w) / h, rtol=1e-3, atol=1e-2)


def test_pd_drill():
    from gnclab.content.m10 import g_pd_gains
    import control
    rng = np.random.default_rng(6)
    for _ in range(40):
        p = g_pd_gains(rng)
        wn, z = _val(p.prompt, "omega_n ="), _val(p.prompt, "zeta =")
        if "Give kp" in p.prompt:
            kp, kd = p.answer, 2 * z * wn
        else:
            kp, kd = wn ** 2, p.answer
        wn_got, z_got, _ = control.damp(control.tf([1], [1, kd, kp]), doprint=False)
        assert np.isclose(wn_got[0], wn, rtol=1e-9) and np.isclose(z_got[0], z, rtol=1e-9)


def _vertical_steady_error(g, delta, kp, kd=None):
    kd = kd if kd is not None else 2 * np.sqrt(kp)

    def rhs(t, y):
        z, v = y
        a_z = kp * (0 - z) - kd * v
        T = 1.0 * (g - a_z)                  # nominal mass 1
        return [v, g - T / (1 + delta)]
    sol = solve_ivp(rhs, (0, 200 / np.sqrt(kp)), [0, 0], rtol=1e-11, atol=1e-13)
    return sol.y[0, -1]


def test_mass_error_drill_and_D3():
    from gnclab.content.m10 import g_mass_error
    rng = np.random.default_rng(7)
    for _ in range(20):
        p = g_mass_error(rng)
        m = re.search(r"m \(1 ([+-]) (\d\.\d+)\)", p.prompt)
        d = float(m.group(2)) * (1 if m.group(1) == "+" else -1)
        kp = _val(p.prompt, "kp =")
        assert np.isclose(p.answer, _vertical_steady_error(G, d, kp), atol=1e-6)
    _check_target("m10.D3", lambda q: _vertical_steady_error(q["g"], q["delta"], q["kp"]),
                  n=10, atol=1e-6)


def _cf_steady_roll_error(k, b_rad, rate, steps=None):
    S = _support()
    dt = 1 / rate
    q = np.array([0, 0, 0, 1.0])
    steps = steps or int(60 / k) + 200
    for _ in range(steps):
        q = S.ref_cf_step(q, [b_rad, 0, 0], [0, 0, -G], dt, k)
    return abs(2 * np.arctan2(q[0], q[3]))


def test_cf_drills_by_simulation():
    from gnclab.content.m10 import g_cf_bias, g_cf_time_constant
    rng = np.random.default_rng(8)
    for _ in range(6):
        p = g_cf_bias(rng)
        k, rate, b = _val(p.prompt, "k ="), _val(p.prompt, "filter (gnc.h) at"), _val(p.prompt, "bias of")
        got = np.degrees(_cf_steady_roll_error(k, np.radians(b), rate))
        assert np.isclose(p.answer, got, rtol=1e-3)
    S = _support()
    for _ in range(6):
        p = g_cf_time_constant(rng)
        k, rate = _val(p.prompt, "k ="), _val(p.prompt, "at")
        q_true = np.array([np.sin(0.01), 0, 0, np.cos(0.01)])
        f_B = S.ref_A(q_true) @ np.array([0, 0, -G])
        q = np.array([0, 0, 0, 1.0])
        n = int(round(p.answer * rate))
        for _ in range(n):
            q = S.ref_cf_step(q, np.zeros(3), f_B, 1 / rate, k)
        ratio = S.angle_between(q, q_true) / 0.02
        assert np.isclose(ratio, np.exp(-n / rate / p.answer), rtol=0.02)


def test_D4_cf_bias_target():
    item = content.derivation("m10.D4")
    f = sp.lambdify([sp.Symbol(s, real=True) for s in item.symbols], sp.sympify(item.target))
    for k, b, dt in [(0.02, 1e-3, 0.004), (0.005, 2e-4, 0.002), (0.1, 5e-3, 0.01)]:
        got = _cf_steady_roll_error(k, b, 1 / dt)
        assert np.isclose(f(k, b, dt), got, rtol=1e-3)


def test_pid_drills_match_grader_reference():
    from gnclab.content.m10 import g_pid_integrator, g_pid_output
    S = _support()
    rng = np.random.default_rng(9)
    n_sat = 0
    for gen, idx in [(g_pid_output, 0), (g_pid_integrator, 1)]:
        for _ in range(200):
            p = gen(rng)
            v = {k: _val(p.prompt, k + " =") for k in
                 ("kp", "ki", "kd", "i_lim", "u_lim", "dt", "integ", "prev_meas", "omega", "omega_cmd")}
            g = {k: np.full(3, v[k]) for k in ("kp", "ki", "kd", "i_lim", "u_lim")}
            tau, integ, _ = S.ref_pid_step(np.full(3, v["integ"]), np.full(3, v["prev_meas"]), g,
                                           np.full(3, v["omega"]), np.full(3, v["omega_cmd"]), v["dt"])
            ref = tau[0] if idx == 0 else integ[0]
            assert np.isclose(p.answer, ref, atol=1e-12)
            n_sat += abs(tau[0]) >= v["u_lim"] - 1e-12
    assert n_sat > 20      # the drill exercises saturation


def test_float_spacing_drill():
    from gnclab.content.m10 import g_float_spacing
    rng = np.random.default_rng(10)
    for _ in range(30):
        p = g_float_spacing(rng)
        t = np.float32(_val(p.prompt, "After") * 3600)
        assert np.isclose(p.answer, float(np.nextafter(t, np.float32(np.inf)) - t), rtol=0)


def test_norm_newton_drill_and_D5():
    from gnclab.content.m10 import g_norm_newton
    rng = np.random.default_rng(11)
    for _ in range(30):
        p = g_norm_newton(rng)
        s = _val(p.prompt, "|q|^2 = s =")
        q = np.array([0, 0, 0, np.sqrt(s)])
        q = q * (1.5 - 0.5 * q @ q)
        assert np.isclose(p.answer, np.linalg.norm(q), atol=1e-12)
    s = sp.Symbol("s")
    assert derive.is_correct("m10.D5", str(sp.series(1 / sp.sqrt(s), s, 1, 2).removeO()))


def test_success_run_drills():
    from gnclab.content.m10 import g_success_run, g_zero_fail_bound
    rng = np.random.default_rng(12)
    for _ in range(40):
        p = g_success_run(rng)
        pr = _val(p.prompt, "at least")
        c = _val(p.prompt, "with") / 100
        n = int(p.answer)
        assert stats.binom.sf(n - 1, n, pr) <= 1 - c + 1e-12 < stats.binom.sf(n - 2, n - 1, pr)
        p = g_zero_fail_bound(rng)
        n, c = _val(p.prompt, ""), _val(p.prompt, "lower") / 100
        assert np.isclose(p.answer, stats.beta.ppf(1 - c, n, 1), rtol=1e-9)


def test_wilson_drill_and_D8():
    from gnclab.content.m10 import g_wilson
    rng = np.random.default_rng(13)
    for _ in range(40):
        p = g_wilson(rng)
        k, n = _val(p.prompt, ""), _val(p.prompt, "passes in")
        z = stats.norm.isf(0.025)
        ph = k / n
        roots = np.sort(np.roots([1 + z * z / n, -(2 * ph + z * z / n), ph * ph]).real)
        assert np.isclose(p.answer, roots[0] if "lower" in p.prompt else roots[1], atol=1e-5)

    def centre(q):
        ph = q["k"] / q["n"]
        return np.roots([1 + q["z"] ** 2 / q["n"], -(2 * ph + q["z"] ** 2 / q["n"]), ph * ph]).real.mean()
    _check_target("m10.D8", centre)


def test_dispersion_drills():
    from gnclab.content.m10 import g_three_sigma, g_uniform_std
    rng = np.random.default_rng(14)
    for _ in range(30):
        p = g_uniform_std(rng)
        b = _val(p.prompt, "+/-")
        assert np.isclose(p.answer, stats.uniform(-b, 2 * b).std())
        p = g_three_sigma(rng)
        n, k = _val(p.prompt, "In a"), _val(p.prompt, "+/-")
        assert np.isclose(p.answer, n * (stats.norm.cdf(-k) + stats.norm.sf(k)))


# ---- derivation targets against independent references ---------------------

def _check_target(did, reference, n=30, seed=3, atol=1e-9):
    item = content.derivation(did)
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}), "numpy")
    rng = np.random.default_rng(seed)
    for _ in range(n):
        pt = item.sampler(rng)
        assert np.isclose(f(*[pt[s] for s in item.symbols]), reference(pt), rtol=1e-7, atol=atol), did


def test_D1_roll_torque():
    _check_target("m10.D1", lambda q: _wrench_by_cross_products(
        [q["f1"], q["f2"], q["f3"], q["f4"]], q["l"], 0.01)[1][0])


def test_D2_tilted_hover_acceleration():
    def ref(q):
        A = Rot.from_euler("ZYX", [0.0, q["theta"], 0.0]).as_matrix().T
        a = q["g"] * np.array([0, 0, 1.0]) + A.T @ np.array([0, 0, -q["g"] / np.cos(q["theta"])])
        assert abs(a[2]) < 1e-9
        return a[0]
    _check_target("m10.D2", ref)


def test_D6_integrator_transfer_function():
    def ref(q):
        # impulse response of integ_k = integ_{k-1} + ki e_k dt, evaluated as sum h_n z^-n
        h0 = q["ki"] * q["dt"]
        z = q["z"]
        n = np.arange(0, 400)
        return np.sum(h0 * z ** (-n.astype(float)))
    _check_target("m10.D6", ref, atol=1e-12)


def test_D7_success_run():
    _check_target("m10.D7", lambda q: np.log(1 - q["C"]) / np.log(q["R"]))
    C, R = sp.symbols("C R", real=True)
    n = sp.sympify(content.derivation("m10.D7").target, locals={"C": C, "R": R})
    assert int(np.ceil(float(n.subs({C: 0.9, R: 0.99})))) == 230


def test_derive_rejects_wrong_forms():
    assert derive.is_correct("m10.D1", "(f2 + f3 - f1 - f4)*l*sqrt(2)/2")
    assert not derive.is_correct("m10.D1", "l*(f1 - f2 - f3 + f4)/sqrt(2)")
    assert not derive.is_correct("m10.D2", "g*tan(theta)")
    assert not derive.is_correct("m10.D6", "ki*dt/(z - 1)")


# ---- content integrity -------------------------------------------------------

def test_files_exist():
    root = repo_root()
    for lesson in M10.lessons:
        assert (root / lesson.grader).exists(), lesson.grader
        assert (root / lesson.source).exists(), lesson.notebook
        for c in lesson.concepts:
            assert c in M10.concepts
    for path in [M10.project, M10.hardware, M10.extra["workspace"], "workspace/m10_c/gnc.c",
                 "workspace/m10_c/gnc.h"]:
        assert (root / path).exists(), path
    lessons_with_derivations = {d.lesson for d in M10.derivations.values()}
    assert lessons_with_derivations == {lesson.id for lesson in M10.lessons}


def test_contract_header_copies_are_identical():
    root = repo_root()
    assert ((root / "workspace/m10_c/gnc.h").read_text(encoding="utf-8")
            == (root / "graders/m10/gnc.h").read_text(encoding="utf-8"))


def test_workspace_stub_raises_not_implemented():
    ws = importlib.import_module("gnclab.stubs.m10_sixdof")
    given = {"default_params", "default_scenario"}
    for name, fn in inspect.getmembers(ws, inspect.isfunction):
        if fn.__module__ != ws.__name__ or name in given:
            continue
        src = inspect.getsource(fn)
        assert "raise NotImplementedError" in src, name
    sc = ws.default_scenario()
    assert sc["plant"]["m"] == ws.default_params()["m"]


def test_lesson_text_mentions_c_files():
    text = (repo_root() / "lessons/m10/L3_flight_code_c.md").read_text(encoding="utf-8")
    assert "workspace/m10_c/gnc.c" in text and "workspace/m10_c/gnc.h" in text


# ---- independent checks of the remaining drill generators (AUD-03) -----------

def test_hover_thrust_drill_vs_wrench_balance():
    from gnclab import answers
    from gnclab.content.m10 import g_hover_thrust
    rng = np.random.default_rng(0)
    for _ in range(100):
        p = g_hover_thrust(rng)
        m = _val(p.prompt, "mass")
        weight = m * 9.81
        # equal rotor thrusts with zero torque: solve the wrench balance by cross products
        f = np.full(4, weight / 4)
        total, torque = _wrench_by_cross_products(f, 0.12, 0.016)
        assert np.isclose(total, weight) and np.allclose(torque, 0)
        if "thrust-to-weight" in p.prompt:
            fmax = _val(p.prompt, "maximum thrust")
            ref = _wrench_by_cross_products(np.full(4, fmax), 0.12, 0.016)[0] / weight
        else:
            ref = f[0]
        assert answers.matches(np.asarray(ref, dtype=float), p.answer, p.atol, p.rtol)


def test_norm_newton_drill_does_not_give_away_D5():
    """The drill uses the D5 result but never states it (prompt or why)."""
    from gnclab.content.m10 import g_norm_newton
    rng = np.random.default_rng(13)
    for _ in range(10):
        p = g_norm_newton(rng)
        text = (p.prompt + " " + p.why).replace(" ", "")
        for leak in ("(3-s)/2", "(3-|q|^2)/2", "1.5-0.5", "3/2eps^2"):
            assert leak not in text
