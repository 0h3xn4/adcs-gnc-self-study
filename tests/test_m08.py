"""Self-tests of the gnclab tool for Module 8 (not of your workspace code).

SPOILER WARNING: these tests check drill answers and derivation targets
against independent references (numerical integration, matrix
exponentials, finite differences, optimisation).
"""

import importlib
import re

import numpy as np
import pytest
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import minimize

from gnclab import content

derive = importlib.import_module("gnclab.derive")
M08 = content.module("m08")
MU = 3.986004418e14


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _cw_A(n):
    A = np.zeros((6, 6))
    A[:3, 3:] = np.eye(3)
    A[3, 0], A[3, 4], A[4, 3], A[5, 2] = 3 * n ** 2, 2 * n, -2 * n, -n ** 2
    return A


def _f2b(_, y, mu=MU):
    return np.concatenate([y[3:], -mu * y[:3] / np.linalg.norm(y[:3]) ** 3])


def _prop(r, v, t, mu=MU):
    s = solve_ivp(_f2b, (0, t), np.concatenate([r, v]), args=(mu,), rtol=1e-12, atol=1e-9,
                  method="DOP853")
    return s.y[:3, -1], s.y[3:, -1]


# ---- drills ----------------------------------------------------------------

@pytest.mark.parametrize("cid", list(M08.concepts))
def test_generators_produce_valid_problems(cid):
    rng = np.random.default_rng(1)
    for gen in M08.concepts[cid].generators:
        for _ in range(200):
            p = gen(rng)
            assert p.prompt and p.why
            assert np.all(np.isfinite(np.atleast_1d(p.answer)))


def _numbers(text):
    return [float(x) for x in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", text)]


def test_hohmann_drill_by_propagation():
    """Total Hohmann delta-v from the drill equals a propagated two-burn transfer."""
    from gnclab.content.m08 import g_hohmann_total
    rng = np.random.default_rng(3)
    for _ in range(5):
        p = g_hohmann_total(rng)
        h1, h2 = _numbers(p.prompt)[:2]
        r1, r2 = 6378137.0 + h1 * 1e3, 6378137.0 + h2 * 1e3
        vc1 = np.sqrt(MU / r1)
        # find the first burn by shooting: apoapsis must reach r2
        from scipy.optimize import brentq

        def apo(dv):
            v = vc1 + dv
            a = 1 / (2 / r1 - v ** 2 / MU)
            return 2 * a - r1 - r2
        dv1 = brentq(apo, 0, (np.sqrt(2) - 1) * vc1 * 0.999)
        at = (r1 + r2) / 2
        r_end, v_end = _prop(np.array([r1, 0, 0]), np.array([0, vc1 + dv1, 0]),
                             np.pi * np.sqrt(at ** 3 / MU))
        dv2 = np.sqrt(MU / r2) - np.linalg.norm(v_end)
        assert np.isclose(p.answer, dv1 + dv2, rtol=1e-6)


def test_phasing_drift_drill_matches_expm():
    from gnclab.content.m08 import g_phasing_drift
    rng = np.random.default_rng(4)
    n = 1.1e-3
    for _ in range(20):
        p = g_phasing_drift(rng)
        dh = _numbers(p.prompt)[0]
        x0 = -dh if "BELOW" in p.prompt else dh
        x = expm(_cw_A(n) * 2 * np.pi / n) @ np.array([x0, 0, 0, 0, -1.5 * n * x0, 0])
        assert np.isclose(p.answer, x[1], rtol=1e-9)


def test_cross_track_drill_matches_expm():
    from gnclab.content.m08 import g_cross_track
    rng = np.random.default_rng(5)
    for _ in range(20):
        p = g_cross_track(rng)
        z0 = float(re.search(r"z0 = (-?[\d.]+)", p.prompt).group(1))
        zd = float(re.search(r"zdot0 = (-?[\d.]+)", p.prompt).group(1))
        frac = float(p.prompt.split("after ")[1].split(" of")[0])
        n = 0.0011
        x = expm(_cw_A(n) * frac * 2 * np.pi / n) @ np.array([0, 0, z0, 0, 0, zd])
        assert np.isclose(p.answer, x[2], atol=1e-6)


def test_exec_sigma_drill_matches_monte_carlo():
    from gnclab.content.m08 import g_exec_sigma
    p = g_exec_sigma(np.random.default_rng(6))
    dv = float(re.search(r"\|dv\| = ([\d.]+)", p.prompt).group(1))
    sm = float(re.search(r"1-sigma ([\d.]+) %", p.prompt).group(1))
    sa = float(re.search(r"1-sigma\s+([\d.]+) deg", p.prompt).group(1))
    rng = np.random.default_rng(0)
    N = 200000
    d = np.array([1.0, 0, 0])
    err = (dv * (1 + rng.normal(0, sm / 100, N)))[:, None] * (
        d + np.column_stack([np.zeros(N), rng.normal(0, np.radians(sa), (N, 2))])) - dv * d
    assert np.isclose(p.answer, np.sqrt(np.mean(np.sum(err ** 2, axis=1))), rtol=1e-2)


def test_zero_failure_drill_is_binomial():
    from gnclab.content.m08 import g_zero_fail
    rng = np.random.default_rng(7)
    for _ in range(30):
        p = g_zero_fail(rng)
        pf, c = _numbers(p.prompt)[:2]
        c /= 100
        n = int(p.answer)
        assert (1 - pf) ** n <= 1 - c < (1 - pf) ** (n - 1)


# ---- derivation targets against independent references ---------------------

def _target(did):
    item = content.derivation(did)
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}), "numpy")
    return item, f


def test_D1_hohmann_by_propagation():
    item, f = _target("m08.D1")
    rng = np.random.default_rng(1)
    for _ in range(5):
        p = item.sampler(rng)
        r1, r2 = p["r1"], p["r2"]
        vc = np.sqrt(MU / r1)
        dv = f(MU, r1, r2)
        at = (r1 + r2) / 2
        r_end, _ = _prop(np.array([r1, 0, 0]), np.array([0, vc + dv, 0]),
                         np.pi * np.sqrt(at ** 3 / MU))
        assert np.isclose(np.linalg.norm(r_end), r2, rtol=1e-8)


def test_D2_amin_by_optimisation():
    """Minimise a over all empty-focus positions (2a = r1 + |r1 - F| = r2 + |r2 - F|)."""
    item, f = _target("m08.D2")
    rng = np.random.default_rng(2)
    for _ in range(10):
        p = item.sampler(rng)
        P1 = p["r1"] * np.array([1.0, 0.0])
        P2 = p["r2"] * np.array([np.cos(p["dth"]), np.sin(p["dth"])])

        def two_a(F):
            return max(p["r1"] + np.linalg.norm(P1 - F), p["r2"] + np.linalg.norm(P2 - F))
        best = min(minimize(two_a, x0, method="Nelder-Mead",
                            options={"xatol": 1e-12, "fatol": 1e-12, "maxiter": 20000}).fun
                   for x0 in [(P1 + P2) / 2, P1, P2, np.zeros(2)])
        assert np.isclose(f(p["r1"], p["r2"], p["dth"]), best / 2, rtol=1e-6)


def test_D3_stumpff_series():
    w = sp.Symbol("w", positive=True)
    series = sp.series((1 - sp.cos(w)) / w ** 2, w, 0, 6).removeO()
    z = sp.Symbol("z")
    assert derive.is_correct("m08.D3", str(sp.expand(series.subs(w, sp.sqrt(z)))))
    assert not derive.is_correct("m08.D3", "(1 - cos(sqrt(z)))/z")


def test_D4_f_series_against_propagation():
    """f from integrated orbits differs from the target by O(tau^3)."""
    item, f = _target("m08.D4")
    r0 = np.array([7000e3, 0.0, 0.0])
    v0 = np.array([0.0, 7000.0, 2000.0])
    errs = []
    for tau in (20.0, 40.0):
        r, _ = _prop(r0, v0, tau)
        # r = f r0 + g v0: least squares for (f, g)
        fg = np.linalg.lstsq(np.column_stack([r0, v0]), r, rcond=None)[0]
        errs.append(abs(fg[0] - f(MU, np.linalg.norm(r0), tau)))
    assert errs[1] / errs[0] > 6     # third order: ratio 8 for doubled tau
    assert errs[0] < 1e-8


def test_D5_gravity_gradient_fd():
    item, f = _target("m08.D5")
    rng = np.random.default_rng(5)
    for _ in range(20):
        p = item.sampler(rng)
        r = np.array([p["x"], p["y"], p["z"]])
        h = 1e-6

        def ax(x):
            rr = np.array([x, r[1], r[2]])
            return -p["mu"] * x / np.linalg.norm(rr) ** 3
        assert np.isclose(f(p["mu"], *r), (ax(r[0] + h) - ax(r[0] - h)) / (2 * h), atol=1e-6)


def test_D6_range_rate_partial_fd():
    item, f = _target("m08.D6")
    rng = np.random.default_rng(6)
    for _ in range(20):
        p = item.sampler(rng)
        d = np.array([p["dx"], p["dy"], p["dz"]])
        v = np.array([p["dvx"], p["dvy"], p["dvz"]])
        h = 1e-6

        def rr(dx):
            dd = np.array([dx, d[1], d[2]])
            return dd @ v / np.linalg.norm(dd)
        assert np.isclose(f(*d, *v), (rr(d[0] + h) - rr(d[0] - h)) / (2 * h), atol=1e-6)


def test_D7_cw_x_against_expm():
    item, f = _target("m08.D7")
    rng = np.random.default_rng(7)
    for _ in range(20):
        p = item.sampler(rng)
        x = expm(_cw_A(p["n"]) * p["t"]) @ np.array([p["x0"], 0.3, 0.2, p["vx0"], p["vy0"], 0.1])
        assert np.isclose(f(p["n"], p["t"], p["x0"], p["vx0"], p["vy0"]), x[0], atol=1e-9)


def test_D8_drift_free_against_expm():
    item, f = _target("m08.D8")
    rng = np.random.default_rng(8)
    for _ in range(20):
        p = item.sampler(rng)
        n, x0 = p["n"], p["x0"]
        T = 2 * np.pi / n
        x = expm(_cw_A(n) * T) @ np.array([x0, 0, 0, 0.0, f(n, x0), 0])
        assert abs(x[1]) < 1e-6 * max(1.0, abs(x0))
        x_bad = expm(_cw_A(n) * T) @ np.array([x0, 0, 0, 0.0, -1.5 * n * x0, 0])
        assert abs(x_bad[1]) > 1.0


def test_derive_accepts_equivalent_forms():
    assert derive.is_correct("m08.D1", "sqrt(2*mu*r2/(r1*(r1+r2))) - sqrt(mu/r1)")
    assert not derive.is_correct("m08.D1", "sqrt(mu/r2) - sqrt(2*mu*r1/(r2*(r1+r2)))")
    assert derive.is_correct("m08.D4", "1 - tau**2*mu/(2*r**3)")
    assert derive.is_correct("m08.D8", "-2*x0*n")


# ---- content integrity -------------------------------------------------------

def test_lessons_reference_existing_files():
    from gnclab.paths import repo_root
    root = repo_root()
    assert len(M08.lessons) == 5
    for lesson in M08.lessons:
        assert (root / lesson.grader).exists(), lesson.grader
        assert (root / lesson.source).exists(), lesson.notebook
        for c in lesson.concepts:
            assert c in M08.concepts
    assert (root / M08.project).exists()
    assert (root / M08.extra["workspace"]).exists()
    for d in M08.derivations.values():
        assert d.lesson in {l.id for l in M08.lessons}
    assert 6 <= len(M08.derivations) <= 8
    assert 10 <= len(M08.interview) <= 12


def test_every_lesson_has_a_derivation_and_concepts():
    for lesson in M08.lessons:
        assert 2 <= len(lesson.concepts) <= 4
        assert any(d.lesson == lesson.id for d in M08.derivations.values())


def test_workspace_stub_names_match_graders():
    """Every ws.<name> used by a grader exists in the workspace stub."""
    from gnclab.paths import repo_root
    root = repo_root()
    stub = (root / M08.extra["workspace"]).read_text(encoding="utf-8")
    for lesson in M08.lessons:
        used = set(re.findall(r"ws\.(\w+)\(", (root / lesson.grader).read_text(encoding="utf-8")))
        for name in used:
            assert f"def {name}(" in stub, name


# ---- independent checks of the remaining drill generators (AUD-03) -----------

G0 = 9.80665
MU_KM = 398600.4418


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
    return _numbers(text.split(key, 1)[1])[0]


def _bracket(text, key):
    return np.array(_numbers(text.split(key, 1)[1].split("[", 1)[1].split("]", 1)[0]))


def _burn_dv(isp, m0, mf):
    """Integrate a = Isp g0 mdot / m over a constant-flow burn (mdot = 1 kg/s)."""
    from scipy.integrate import quad
    dv, _ = quad(lambda t: isp * G0 / (m0 - t), 0, m0 - mf, epsabs=1e-10, epsrel=1e-12)
    return dv


def test_rocket_dv_drill_vs_burn_integration():
    from gnclab.content.m08 import g_rocket_dv
    for p in _each(g_rocket_dv):
        isp, m0, mf = _after(p.prompt, "Isp = "), _after(p.prompt, "from "), _after(p.prompt, "down to ")
        assert _accepts(p, _burn_dv(isp, m0, mf))


def test_prop_mass_drill_vs_burn_integration():
    from scipy.optimize import brentq
    from gnclab.content.m08 import g_prop_mass
    for p in _each(g_prop_mass):
        m0, isp, dv = _after(p.prompt, "of "), _after(p.prompt, "Isp = "), _after(p.prompt, "needs a ")
        mp = brentq(lambda mp: _burn_dv(isp, m0, m0 - mp) - dv, 1e-9, m0 * 0.999, xtol=1e-12)
        assert _accepts(p, mp)


def test_hohmann_tof_drill_by_propagation():
    from gnclab.content.m08 import g_hohmann_tof
    RE = 6378.137
    for p in _each(g_hohmann_tof, n=20):
        h1, h2 = _after(p.prompt, "from "), _after(p.prompt, "to ")
        r1, r2 = RE + h1, RE + h2
        vp = np.sqrt(2 * MU_KM * r2 / (r1 * (r1 + r2)))  # reaches r2 at apogee

        def apogee(t, y):
            return y[:3] @ y[3:] if t > 1 else 1.0
        apogee.terminal, apogee.direction = True, -1
        sol = solve_ivp(lambda t, y: _f2b(t, y, MU_KM), (0, 1e7), [r1, 0, 0, 0, vp, 0],
                        events=apogee, rtol=1e-12, atol=1e-9)
        assert np.linalg.norm(sol.y_events[0][0][:3]) == pytest.approx(r2, rel=1e-6)
        assert _accepts(p, sol.t_events[0][0] / 60)


def _rot_z(v, ang):
    c, s = np.cos(ang), np.sin(ang)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ v


def test_pure_plane_change_drill_vs_velocity_vectors():
    from gnclab.content.m08 import g_pure_plane_change
    for p in _each(g_pure_plane_change):
        h, di = _after(p.prompt, "at "), _after(p.prompt, "change of ")
        v = np.sqrt(MU / (6378137.0 + h * 1e3))
        v1 = np.array([v, 0, 0])
        v2 = v * np.array([np.cos(np.radians(di)), 0, np.sin(np.radians(di))])
        assert _accepts(p, np.linalg.norm(v2 - v1))


def test_combined_burn_drill_vs_velocity_vectors():
    from gnclab.content.m08 import g_combined_burn
    for p in _each(g_combined_burn):
        v1, v2, di = _after(p.prompt, "speed "), _after(p.prompt, "GEO speed "), _after(p.prompt, "remove ")
        a = np.radians(di)
        dv = v2 * np.array([np.cos(a), 0, np.sin(a)]) - np.array([v1, 0, 0])
        assert _accepts(p, np.linalg.norm(dv))


def test_transfer_angle_drill_vs_polar_angles():
    from gnclab.content.m08 import g_transfer_angle
    for p in _each(g_transfer_angle):
        r1, r2 = _bracket(p.prompt, "r1 ="), _bracket(p.prompt, "r2 =")
        a1, a2 = np.degrees(np.arctan2(r1[1], r1[0])), np.degrees(np.arctan2(r2[1], r2[0]))
        swept = (a2 - a1) % 360 if "PROGRADE" in p.prompt else (a1 - a2) % 360
        assert _accepts(p, swept)


def test_amin_drill_vs_empty_focus_search():
    from scipy.optimize import minimize as smin
    from gnclab.content.m08 import g_amin
    for p in _each(g_amin, n=40):
        r1, r2, dth = _after(p.prompt, "|r1| = "), _after(p.prompt, "|r2| = "), _after(p.prompt, "angle ")
        P1 = np.array([r1, 0.0])
        P2 = r2 * np.array([np.cos(np.radians(dth)), np.sin(np.radians(dth))])
        # an ellipse with one focus at 0 through P1 and P2: 2a = r1 + |P1 - F2| = r2 + |P2 - F2|
        cons = {"type": "eq", "fun": lambda F: (r1 + np.linalg.norm(P1 - F))
                - (r2 + np.linalg.norm(P2 - F))}
        best = smin(lambda F: (r1 + np.linalg.norm(P1 - F)) / 2, (P1 + P2) / 2,
                    constraints=[cons], method="SLSQP", options={"ftol": 1e-13, "maxiter": 500})
        assert _accepts(p, best.fun)


def test_c3_drill_vs_escape_integration():
    from scipy.optimize import brentq
    from gnclab.content.m08 import g_c3
    for p in _each(g_c3, n=15):
        h, c3 = _after(p.prompt, "at "), _after(p.prompt, "C3 = ")
        r = 6378.137 + h
        vc = np.sqrt(MU_KM / r)

        def far_speed_sq(dv):
            far = lambda t, y: y[0] - 1e9           # noqa: E731
            far.terminal = True
            sol = solve_ivp(lambda t, y: [y[1], -MU_KM / y[0] ** 2], (0, 1e12), [r, vc + dv],
                            events=far, rtol=1e-12, atol=1e-9)
            if not len(sol.y_events[0]):
                return -1.0                         # bound orbit: never gets far
            return sol.y_events[0][0][1] ** 2

        assert _accepts(p, brentq(lambda dv: far_speed_sq(dv) - c3, 2.5, 6.0, xtol=1e-10))


def test_lagrange_g_drill_vs_series_of_circular_orbit():
    from gnclab.content.m08 import g_lagrange_g
    t, n = sp.symbols("tau n", positive=True)
    series = sp.series(sp.sin(n * t) / n, t, 0, 4).removeO()   # exact g of a circular orbit
    g3 = sp.lambdify((t, n), series)
    for p in _each(g_lagrange_g):
        r, tau = _after(p.prompt, "|r2| = "), _after(p.prompt, "tau = ")
        assert _accepts(p, g3(tau, np.sqrt(MU_KM / r ** 3)))


def test_coplanar_drill_vs_projection():
    from gnclab.content.m08 import g_coplanar
    for p in _each(g_coplanar):
        r1, r2, r3 = _bracket(p.prompt, "r1 ="), _bracket(p.prompt, "r2 ="), _bracket(p.prompt, "r3 =")
        n = np.cross(r2, r3)
        n /= np.linalg.norm(n)
        out = r1 @ n
        in_plane = np.linalg.norm(r1 - out * n)
        assert _accepts(p, np.degrees(np.arctan2(out, in_plane)))


def test_weighted_mean_drill_vs_batch_least_squares():
    from gnclab.content.m08 import g_weighted_mean
    for p in _each(g_weighted_mean):
        n = int(_after(p.prompt, "gives "))
        s1, s2 = _after(p.prompt, "sigma = "), _after(p.prompt.split("Sensor B")[1], "sigma = ")
        H = np.ones((n + 1, 1))
        W = np.diag([1 / s1 ** 2] * n + [1 / s2 ** 2])
        assert _accepts(p, np.sqrt(np.linalg.inv(H.T @ W @ H)[0, 0]))


def test_range_rate_drill_vs_finite_difference():
    from gnclab.content.m08 import g_range_rate
    h = 1e-4
    for p in _each(g_range_rate):
        d, dv = _bracket(p.prompt, "position"), _bracket(p.prompt, "velocity")
        rate = (np.linalg.norm(d + dv * h) - np.linalg.norm(d - dv * h)) / (2 * h)
        assert _accepts(p, rate)


def test_mc_std_err_drill_vs_binomial():
    from scipy import stats
    from gnclab.content.m08 import g_mc_std_err
    for p in _each(g_mc_std_err):
        k, N = [int(x) for x in _numbers(p.prompt)[:2]]
        assert _accepts(p, stats.binom(N, k / N).std() / N)


def test_radec_drill_vs_scipy_rotation():
    from scipy.spatial.transform import Rotation as Rot
    from gnclab.content.m08 import g_radec
    for p in _each(g_radec):
        ra, dec = _after(p.prompt, "ascension "), _after(p.prompt, "declination ")
        u = Rot.from_euler("ZY", [ra, -dec], degrees=True).apply([1.0, 0, 0])
        assert _accepts(p, u)


def test_stm_compose_drill_vs_sequential_propagation():
    from gnclab.content.m08 import g_stm_compose
    for p in _each(g_stm_compose):
        nums = _numbers(p.prompt.split("Phi(t1, t0) = ")[1])
        A, B = np.array(nums[:4]).reshape(2, 2), np.array(nums[4 + 2:4 + 6]).reshape(2, 2)
        i, j = [int(x) - 1 for x in re.findall(r"row (\d), column (\d)", p.prompt)[0]]
        x0 = np.eye(2)[j]                        # propagate column j: t0 -> t1 -> t2
        x2 = B.dot(A.dot(x0))
        assert _accepts(p, x2[i])
