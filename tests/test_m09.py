"""Self-tests of Module 9 content (not of your workspace code).

SPOILER WARNING: these tests check drill answers and derivation targets
against independent references.
"""

import re

import numpy as np
import pytest
import sympy as sp
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm

from gnclab import content
import importlib
derive = importlib.import_module("gnclab.derive")

M09 = content.module("m09")
G0 = 9.80665


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


_NUM = r"(-?\d+(?:\.\d+)?)"


def _val(text, before):
    """The number printed right after the literal text `before`."""
    m = re.search(re.escape(before) + r"\s*" + _NUM, text)
    assert m, (before, text)
    return float(m.group(1))


# ---- drills ----------------------------------------------------------------

@pytest.mark.parametrize("cid", list(M09.concepts))
def test_generators_produce_valid_problems(cid):
    rng = np.random.default_rng(9)
    for gen in M09.concepts[cid].generators:
        for _ in range(200):
            p = gen(rng)
            assert p.prompt and p.why
            assert np.all(np.isfinite(np.atleast_1d(p.answer)))


def test_eguid_drill_matches_cubic_reference():
    from gnclab.content.m09 import g_eguid_cmd
    rng = np.random.default_rng(1)
    for _ in range(50):
        p = g_eguid_cmd(rng)
        h, vh, hf, vf = (_val(p.prompt, k) for k in ("h =", "vh =", "h_f =", "vh_f ="))
        g, T = _val(p.prompt, "gravity acceleration"), _val(p.prompt, "t_go =")
        M = np.array([[T ** 2, T ** 3], [2 * T, 3 * T ** 2]])
        c2, _ = np.linalg.solve(M, [hf - h - vh * T, vf - vh])
        assert np.isclose(p.answer, 2 * c2 - g, rtol=1e-9)


def test_eguid_end_drill_matches_cubic_reference():
    from gnclab.content.m09 import g_eguid_end
    rng = np.random.default_rng(2)
    for _ in range(50):
        p = g_eguid_end(rng)
        zem, zev, T = (_val(p.prompt, k) for k in ("ZEM =", "ZEV =", "t_f ="))
        # pick g = 0, v = 0, r = 0 so that ZEM = r_f and ZEV = v_f
        M = np.array([[T ** 2, T ** 3], [2 * T, 3 * T ** 2]])
        c2, c3 = np.linalg.solve(M, [zem, zev])
        assert np.isclose(p.answer, 2 * c2 + 6 * c3 * T, rtol=1e-9)


def test_dv_affine_drill_matches_quadrature():
    from gnclab.content.m09 import g_dv_affine
    rng = np.random.default_rng(3)
    for _ in range(100):
        p = g_dv_affine(rng)
        a0, a1 = _val(p.prompt, "from"), _val(p.prompt, "t = 0 to")
        T = float(re.search(r"m/s\^2 at t = (\d+) s\.", p.prompt).group(1))
        ref = quad(lambda t: abs(a0 + (a1 - a0) * t / T), 0, T, limit=200)[0]
        assert np.isclose(p.answer, ref, rtol=1e-6, atol=1e-8)


def test_zoh_drill_matches_expm():
    from gnclab.content.m09 import g_zoh_pos
    rng = np.random.default_rng(4)
    for _ in range(50):
        p = g_zoh_pos(rng)
        r, v, u, g, dt = (_val(p.prompt, k) for k in ("r_k =", "v_k =", "u_k =", "gravity",
                                                     "dt ="))
        Ac = np.array([[0, 1, 0], [0, 0, 1], [0, 0, 0.0]])
        x = expm(Ac * dt) @ np.array([r, v, u + g])
        assert np.allclose(p.answer, x[:2], atol=1e-9)


def test_gt_round_drill_matches_numeric():
    from gnclab.content.m09 import g_gt_round
    rng = np.random.default_rng(5)
    for _ in range(20):
        p = g_gt_round(rng)
        R, g, V, gam = (_val(p.prompt, k) for k in ("R =", "g =", "V =", "gamma ="))
        h = _val(p.prompt, "h =") * 1e3
        assert np.isclose(p.answer, np.degrees(_gamma_dot_numeric(g, V, R, h, np.radians(gam))),
                          rtol=1e-5, atol=1e-8)


def test_mass_drill_matches_integration():
    from gnclab.content.m09 import g_mass_final
    rng = np.random.default_rng(6)
    for _ in range(20):
        p = g_mass_final(rng)
        isp, m0, s = (_val(p.prompt, k) for k in ("Isp =", "m0 =", "held at"))
        t = _val(p.prompt, "m/s^2 for")
        # dm/dt = -|T| / (Isp g0) with |T| = sigma m
        m = solve_ivp(lambda _, y: -s * y / (isp * G0), (0, t), [m0], rtol=1e-12).y[0, -1]
        assert np.isclose(p.answer, m0 - m, rtol=1e-7)


# ---- derivation targets against independent references ---------------------

def _target_fn(did):
    item = content.derivation(did)
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}), "numpy")
    return item, lambda pt: f(*[pt[s] for s in item.symbols])


def _gamma_dot_numeric(g, V, R, h, gam, dt=1e-3):
    """Central gravity of local magnitude g, thrust along velocity is irrelevant
    to gamma. Integrate a short arc and differentiate gamma numerically."""
    rr = R + h
    mu = g * rr ** 2

    def f(t, y):
        p = y[:2]
        return np.r_[y[2:], -mu * p / np.linalg.norm(p) ** 3]

    def gamma(y):
        p, v = y[:2], y[2:]
        up = p / np.linalg.norm(p)
        return np.arcsin(v @ up / np.linalg.norm(v))

    y0 = np.array([0.0, rr, V * np.cos(gam), V * np.sin(gam)])
    yp = solve_ivp(f, (0, dt), y0, rtol=1e-13, atol=1e-10).y[:, -1]
    ym = solve_ivp(f, (0, -dt), y0, rtol=1e-13, atol=1e-10).y[:, -1]
    return (gamma(yp) - gamma(ym)) / (2 * dt)


def test_D1_round_gamma_dot():
    item, f = _target_fn("m09.D1")
    rng = np.random.default_rng(11)
    for _ in range(30):
        pt = item.sampler(rng)
        pt["gamma"] = np.clip(pt["gamma"], -1.3, 1.3)
        ref = _gamma_dot_numeric(pt["g"], pt["V"], pt["R"], pt["h"], pt["gamma"])
        assert np.isclose(f(pt), ref, rtol=1e-5, atol=1e-9)


def test_D2_linear_tangent_from_costates():
    item, f = _target_fn("m09.D2")
    rng = np.random.default_rng(12)
    for _ in range(30):
        pt = item.sampler(rng)
        p, q, r = pt["p"], pt["q"], pt["r"]
        # costates: l_x = 0, l_h = p, l_vx' = -l_x, l_vh' = -l_h
        lam = solve_ivp(lambda t, y: [0.0, 0.0, -0.0, -y[1]], (0, pt["t"]) if pt["t"] > 0 else (0, 1e-9),
                        [0.0, p, q, r], rtol=1e-12, atol=1e-12).y[:, -1]
        assert np.isclose(f(pt), lam[3] / lam[2], rtol=1e-8, atol=1e-10)


def test_lts_is_minimum_time():
    """Numerical check of the lesson claim: a quadratic tan(theta) program
    optimised for minimum time collapses to the linear tangent law."""
    from scipy.optimize import minimize
    F, m0, isp, g = 15600.0, 4900.0, 311.0, 1.62
    mdot = F / (isp * G0)
    a = lambda t: F / (m0 - mdot * t)

    def fly(k):
        def rhs(t, y):
            th = np.arctan(k[0] - k[1] * t - k[2] * t ** 2 / 1e3)
            return [y[2], y[3], a(t) * np.cos(th), a(t) * np.sin(th) - g]
        return solve_ivp(rhs, (0, k[3]), [0, 0, 0, 0], rtol=1e-10, atol=1e-8).y[:, -1]

    cons = {"type": "eq", "fun": lambda k: (lambda y: [(y[1] - 18000) / 1e4, (y[2] - 1680) / 1e3,
                                                      y[3] / 1e3])(fly(k))}
    res = minimize(lambda k: k[3] / 100, [0.75, 0.0012, 0.0005, 436.0], constraints=[cons],
                   method="SLSQP", options={"ftol": 1e-12, "maxiter": 200})
    assert res.success
    assert abs(res.x[2]) < 2e-3                       # quadratic term vanishes
    assert res.x[3] == pytest.approx(434.78457, abs=0.02)


def _cubic_u0(r, v, rf, vf, g, T, n=4000):
    """Minimum-energy first command by discretised least squares (no formula)."""
    dt = T / n
    k = np.arange(n)
    Mx = np.vstack([dt ** 2 * (n - k - 0.5), dt * np.ones(n)])
    rhs = np.array([rf - (r + v * T + 0.5 * g * T ** 2), vf - (v + g * T)])
    u = Mx.T @ np.linalg.solve(Mx @ Mx.T, rhs)
    return u[0]


def test_D3_energy_optimal():
    item, f = _target_fn("m09.D3")
    rng = np.random.default_rng(13)
    for _ in range(30):
        pt = item.sampler(rng)
        ref = _cubic_u0(pt["r"], pt["v"], pt["rf"], pt["vf"], pt["g"], pt["T"])
        assert np.isclose(f(pt), ref, rtol=2e-3, atol=1e-4 * (1 + abs(ref)))


def test_D4_apollo_quartic():
    item, f = _target_fn("m09.D4")
    rng = np.random.default_rng(14)
    for _ in range(30):
        pt = item.sampler(rng)
        T = pt["T"]
        M = np.array([[T ** 2, T ** 3, T ** 4], [2 * T, 3 * T ** 2, 4 * T ** 3],
                      [2, 6 * T, 12 * T ** 2]])
        c = np.linalg.solve(M, [pt["rf"] - pt["r"] - pt["v"] * T, pt["vf"] - pt["v"], pt["af"]])
        assert np.isclose(f(pt), 2 * c[0], rtol=1e-8, atol=1e-10)


def test_D5_taylor_exact():
    z, z0, rho1 = sp.symbols("z z0 rho1", real=True)
    d = sp.Symbol("d")
    series = sp.series(rho1 * sp.exp(-z0) * sp.exp(-d), d, 0, 3).removeO().subs(d, z - z0)
    assert derive.is_correct("m09.D5", str(series))
    assert not derive.is_correct("m09.D5", "rho1*exp(-z)")


def test_D6_reference_mass():
    item, f = _target_fn("m09.D6")
    rng = np.random.default_rng(16)
    for _ in range(20):
        pt = item.sampler(rng)
        m = solve_ivp(lambda t, y: [-pt["alpha"] * pt["rho2"]], (0, pt["t"] + 1e-12),
                      [pt["m_wet"]], rtol=1e-12).y[0, -1]
        assert np.isclose(f(pt), np.log(m), rtol=1e-10)


def test_derive_accepts_equivalent_forms_and_rejects_wrong():
    assert derive.is_correct("m09.D3", "6*(rf-r)/T**2 - (4*v + 2*vf)/T - g")
    assert not derive.is_correct("m09.D3", "6*(rf-r)/T**2 - (4*v + 2*vf)/T")
    assert derive.is_correct("m09.D1", "(V/(R+h) - g/V)*cos(gamma)")


# ---- content integrity -------------------------------------------------------

def test_files_exist():
    from gnclab.paths import repo_root
    root = repo_root()
    for lesson in M09.lessons:
        assert (root / lesson.grader).exists(), lesson.grader
        assert (root / lesson.notebook).with_suffix(".md").exists(), lesson.notebook
        for c in lesson.concepts:
            assert c in M09.concepts
    assert (root / M09.project).exists()
    assert (root / M09.hardware).exists()
    assert (root / M09.extra["workspace"]).exists()
    lessons = {lesson.id for lesson in M09.lessons}
    assert all(d.lesson in lessons for d in M09.derivations.values())
    assert 10 <= len(M09.interview) <= 12


# ---- independent checks of the remaining drill generators (AUD-03) -----------

m09 = importlib.import_module("gnclab.content.m09")
G0 = 9.80665


def _each(gen, n=100, seed=0):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        yield gen(rng)


def _accepts(p, ref):
    """A learner who computes ``ref`` from the printed prompt is marked correct."""
    from gnclab import answers
    return answers.matches(np.asarray(ref, dtype=float), p.answer, p.atol, p.rtol,
                           p.sign_ambiguous)


def test_gt_rates_drill_vs_velocity_vector_step():
    h = 1e-6
    for p in _each(m09.g_gt_rates):
        V, gam = _val(p.prompt, "V ="), _val(p.prompt, "gamma =")
        a, g = _val(p.prompt, "acceleration"), _val(p.prompt, "g =")
        v = V * np.array([np.cos(np.radians(gam)), np.sin(np.radians(gam))])
        acc = a * v / V + np.array([0.0, -g])       # thrust along v, gravity down
        v1 = v + acc * h
        Vdot = (np.linalg.norm(v1) - V) / h
        gdot = np.degrees(np.arctan2(v1[1], v1[0]) - np.arctan2(v[1], v[0])) / h
        assert _accepts(p, [Vdot, gdot])


def test_lts_angle_drill_vs_pitch_rate_integration():
    for p in _each(m09.g_lts_angle):
        th0, c, t = _val(p.prompt, "theta0 ="), _val(p.prompt, "c ="), _val(p.prompt, "at t =")
        # d(tan theta)/dt = -c  <=>  d(theta)/dt = -c cos^2(theta)
        sol = solve_ivp(lambda s, th: -c * np.cos(th) ** 2, (0, t), [np.radians(th0)],
                        rtol=1e-12, atol=1e-12)
        assert _accepts(p, np.degrees(sol.y[0, -1]))


def test_lts_linear_drill_vs_polyfit():
    for p in _each(m09.g_lts_linear):
        th1 = _val(p.prompt, "pitch")
        th2 = _val(p.prompt, "s and")
        t2 = float(re.findall(r"at t = (\d+) s", p.prompt)[1])
        t3 = float(re.findall(r"at t = (\d+) s", p.prompt)[2])
        line = np.polyfit([0.0, t2], np.tan(np.radians([th1, th2])), 1)
        assert _accepts(p, np.degrees(np.arctan(np.polyval(line, t3))))


def _burn_dv(isp, m0, mf):
    dv, _ = quad(lambda t: isp * G0 / (m0 - t), 0, m0 - mf, epsabs=1e-10, epsrel=1e-12)
    return dv


def test_rocket_eq_drill_vs_burn_integration():
    for p in _each(m09.g_rocket_eq):
        isp, m0, mf = _val(p.prompt, "Isp ="), _val(p.prompt, "initial mass"), _val(p.prompt, "final mass")
        assert _accepts(p, _burn_dv(isp, m0, mf))


def test_gravity_loss_drill_vs_thrust_integration():
    for p in _each(m09.g_gravity_loss):
        F, isp = _val(p.prompt, "thrust"), _val(p.prompt, "Isp =")
        m0, tf, vx = _val(p.prompt, "m0 ="), _val(p.prompt, "burn"), _val(p.prompt, "vx =")
        mdot = F / (isp * G0)
        ideal, _ = quad(lambda t: F / (m0 - mdot * t), 0, tf, epsabs=1e-10, epsrel=1e-12)
        assert _accepts(p, ideal - vx)


def test_zem_drill_vs_coasting_simulation():
    for p in _each(m09.g_zem):
        h, vh, hf, vf = [_val(p.prompt, k) for k in ("h =", "vh =", "h_f =", "vh_f =")]
        g, T = _val(p.prompt, "acceleration"), _val(p.prompt, "t_go =")
        sol = solve_ivp(lambda t, y: [y[1], g], (0, T), [h, vh], rtol=1e-12, atol=1e-12)
        assert _accepts(p, [hf - sol.y[0, -1], vf - sol.y[1, -1]])


def test_hover_dv_drill_vs_thrust_integration():
    for p in _each(m09.g_hover_dv):
        T, g = _val(p.prompt, "for"), _val(p.prompt, "gravity")
        dv, _ = quad(lambda t: g, 0, T)              # thrust acceleration = g all the time
        assert _accepts(p, dv)


def test_sigma_bounds_drill_vs_newton():
    for p in _each(m09.g_sigma_bounds):
        r1, r2 = [float(x) for x in re.findall(r"(\d+) N", p.prompt)[:2]]
        m = _val(p.prompt, "mass")
        assert _accepts(p, np.linalg.solve(np.array([[m]]), [[r1, r2]]).ravel())


def test_taylor_lower_drill_vs_sympy_series():
    z, z0, r = sp.symbols("z z0 rho1")
    series = sp.series(r * sp.exp(-z), z, z0, 3).removeO()
    f = sp.lambdify((r, z0, z), series)
    for p in _each(m09.g_taylor_lower):
        r1, m_ref, m = _val(p.prompt, "rho1 ="), _val(p.prompt, "exp(z0) ="), _val(p.prompt, "exp(z) =")
        assert _accepts(p, f(r1, np.log(m_ref), np.log(m)))


def test_glide_slope_drill_vs_cone_geometry():
    for p in _each(m09.g_glide_slope):
        gs, d = _val(p.prompt, "angle"), _val(p.prompt, "site")
        half_angle = np.radians(90 - gs)             # cone half-angle from the vertical
        assert _accepts(p, d / np.tan(half_angle))
