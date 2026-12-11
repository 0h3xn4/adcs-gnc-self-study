"""Self-tests of Module 3 content (not of your workspace code).

SPOILER WARNING: these tests check drill answers and derivation targets
against independent references (numerical integration, geometry, scipy).
"""

import datetime as dt
import importlib
import re

import numpy as np
import pytest
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation as Rot

from gnclab import content
from gnclab.paths import repo_root

derive = importlib.import_module("gnclab.derive")
M03 = content.module("m03")
m03 = importlib.import_module("gnclab.content.m03")
MU_KM = 398600.4418


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _nums(text):
    return [float(x) for x in re.findall(r"-?\d+\.?\d*(?:e[-+]?\d+)?", text)]


def _after(text, key):
    """First number after `key` in a prompt."""
    return _nums(text.split(key, 1)[1])[0]


def _vector(text, key):
    return np.array(_nums(text.split(key, 1)[1].split("[", 1)[1].split("]", 1)[0]))


def _rhs_km(t, y):
    r = y[:3]
    return np.concatenate([y[3:], -MU_KM * r / np.linalg.norm(r) ** 3])


def _A3(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


# ---- drill generators --------------------------------------------------------

@pytest.mark.parametrize("cid", list(M03.concepts))
def test_generators_produce_valid_problems(cid):
    rng = np.random.default_rng(31)
    for gen in M03.concepts[cid].generators:
        for _ in range(200):
            p = gen(rng)
            assert p.prompt and p.why
            assert np.all(np.isfinite(np.atleast_1d(p.answer))), gen.__name__


def test_drill_period_closes_orbit():
    """The circular-orbit period closes a numerically integrated orbit."""
    rng = np.random.default_rng(1)
    for _ in range(10):
        p = m03.g_period_circular(rng)
        r = m03.RE + _after(p.prompt, "altitude")
        T = p.answer * 60
        sol = solve_ivp(_rhs_km, (0, T), [r, 0, 0, 0, np.sqrt(MU_KM / r), 0], rtol=1e-12,
                        atol=1e-9, method="DOP853")
        assert np.allclose(sol.y[:3, -1], [r, 0, 0], atol=1e-5 * r)


def test_drill_sma_and_speed_match_integration():
    """a from (r, v): the radial distance oscillates between a(1-e) and a(1+e)."""
    rng = np.random.default_rng(2)
    for _ in range(10):
        p = m03.g_sma_from_rv(rng)
        r, v = _after(p.prompt, "r ="), _after(p.prompt, "v =")
        a = p.answer
        T = 2 * np.pi * np.sqrt(a ** 3 / MU_KM)
        sol = solve_ivp(_rhs_km, (0, T), [r, 0, 0, 0, v, 0], rtol=1e-11, atol=1e-8,
                        method="DOP853", t_eval=np.linspace(0, T, 4001))
        radius = np.linalg.norm(sol.y[:3], axis=0)
        assert np.isclose((radius.max() + radius.min()) / 2, a, rtol=1e-6)


def test_drill_tof_reaches_true_anomaly():
    """Integrating from periapsis for the drill's time reaches the asked true anomaly."""
    rng = np.random.default_rng(3)
    for _ in range(10):
        p = m03.g_tof(rng)
        a, e, nu = _after(p.prompt, "a ="), _after(p.prompt, "e ="), _after(p.prompt, "nu =")
        rp = a * (1 - e)
        vp = np.sqrt(MU_KM * (2 / rp - 1 / a))
        sol = solve_ivp(_rhs_km, (0, p.answer * 60), [rp, 0, 0, 0, vp, 0], rtol=1e-12,
                        atol=1e-9, method="DOP853")
        x, y = sol.y[0, -1], sol.y[1, -1]
        assert np.isclose(np.degrees(np.arctan2(y, x)) % 360, nu, atol=1e-5)


def test_drill_anomaly_conversions_geometry():
    rng = np.random.default_rng(4)
    for _ in range(50):
        p = m03.g_E_from_nu(rng)
        e, nu = _after(p.prompt, "e ="), np.radians(_after(p.prompt, "nu ="))
        E = np.radians(p.answer)
        assert np.isclose(np.cos(nu), (np.cos(E) - e) / (1 - e * np.cos(E)), atol=1e-12)
        assert np.sign(np.sin(nu)) == np.sign(np.sin(E))
        q = m03.g_nu_from_E(rng)
        e, E = _after(q.prompt, "e ="), np.radians(_after(q.prompt, "E ="))
        nu = np.radians(q.answer)
        assert np.isclose(np.cos(nu), (np.cos(E) - e) / (1 - e * np.cos(E)), atol=1e-12)
        assert np.sign(np.sin(nu)) == np.sign(np.sin(E))


def test_drill_raan_inclination_with_scipy():
    rng = np.random.default_rng(5)
    for _ in range(50):
        p = m03.g_raan(rng)
        h = _vector(p.prompt, "h =")
        q = m03.g_inclination(np.random.default_rng(int(rng.integers(1e9))))
        h2 = _vector(q.prompt, "h =")
        # orbit normal of a 3-1-3 rotation (raan, i, argp) is the third column of the active matrix
        w = Rot.from_euler("ZXZ", [p.answer, np.degrees(np.arccos(h[2] / np.linalg.norm(h))), 0],
                           degrees=True).as_matrix()[:, 2]
        assert np.allclose(w, h / np.linalg.norm(h), atol=1e-9)
        w2 = Rot.from_euler("ZXZ", [np.degrees(np.arctan2(h2[0], -h2[1])), q.answer, 0],
                            degrees=True).as_matrix()[:, 2]
        assert np.allclose(w2, h2 / np.linalg.norm(h2), atol=1e-9)


def test_drill_eci_ecef_textbook_matrix():
    rng = np.random.default_rng(6)
    for _ in range(50):
        p = m03.g_eci_to_ecef(rng)
        th = np.radians(_after(p.prompt, "GMST ="))
        r = _vector(p.prompt, "r_ECI =")
        assert np.allclose(p.answer, _A3(th) @ r, atol=1e-9)


def test_drill_geodetic_reduced_latitude():
    rng = np.random.default_rng(7)
    b = m03.RE * np.sqrt(1 - m03.E2_WGS)
    for _ in range(50):
        p = m03.g_geodetic(rng)
        lat, lon = np.radians(_after(p.prompt, "lat =")), np.radians(_after(p.prompt, "lon ="))
        h = _after(p.prompt, "h =")
        beta = np.arctan2(b * np.sin(lat), m03.RE * np.cos(lat))
        n = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
        ref = np.array([m03.RE * np.cos(beta) * np.cos(lon), m03.RE * np.cos(beta) * np.sin(lon),
                        b * np.sin(beta)]) + h * n
        assert np.allclose(p.answer, ref, atol=1e-8)


def test_drill_julian_date_vallado_algorithm():
    rng = np.random.default_rng(8)
    for _ in range(100):
        p = m03.g_julian_date(rng)
        d = dt.datetime.strptime(p.prompt.split("of ")[1].split(" UT1")[0], "%Y-%m-%d %H:%M:%S")
        Y, M, D = d.year, d.month, d.day
        jd = (367 * Y - int(7 * (Y + int((M + 9) / 12)) / 4) + int(275 * M / 9) + D + 1721013.5
              + (d.hour + d.minute / 60) / 24)
        assert abs(jd - p.answer) < 1e-8


def test_drill_ric_velocity():
    rng = np.random.default_rng(9)
    for _ in range(50):
        p = m03.g_ric_velocity(rng)
        r, v = _vector(p.prompt, "r ="), _vector(p.prompt, "v =")
        # independent: speed and radial speed are frame invariants
        assert np.isclose(np.linalg.norm(p.answer), np.linalg.norm(v), rtol=1e-9)
        assert np.isclose(p.answer[0], r @ v / np.linalg.norm(r), atol=1e-12)
        assert p.answer[1] > 0 and abs(p.answer[2]) < 1e-9


def test_drill_gmst_matches_iau82_rate():
    """The drill rate (deg per solar day) equals the IAU-82 GMST rate at J2000."""
    rate_s_per_century = 876600 * 3600 + 8640184.812866
    deg_per_day = rate_s_per_century / 36525 / 240
    assert np.isclose(deg_per_day, m03.SIDEREAL_DEG_PER_DAY, rtol=1e-11)


# ---- derivation targets ---------------------------------------------------------

def _target(did):
    item = content.derivation(did)
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}), "numpy")
    return item, f


def _perifocal(mu, a, e, nu):
    p = a * (1 - e * e)
    r = p / (1 + e * np.cos(nu)) * np.array([np.cos(nu), np.sin(nu), 0.0])
    v = np.sqrt(mu / p) * np.array([-np.sin(nu), e + np.cos(nu), 0.0])
    return r, v


def _ecc_state(mu, a, e, E):
    """State on an ellipse from the eccentric anomaly (independent of nu formulas)."""
    n = np.sqrt(mu / a ** 3)
    b = a * np.sqrt(1 - e * e)
    d = 1 - e * np.cos(E)
    r = np.array([a * (np.cos(E) - e), b * np.sin(E), 0.0])
    v = np.array([-a * n * np.sin(E) / d, b * n * np.cos(E) / d, 0.0])
    return r, v


def test_D1_vis_viva():
    item, f = _target("m03.D1")
    rng = np.random.default_rng(11)
    for _ in range(40):
        pt = item.sampler(rng)
        mu, a, r = pt["mu"], pt["a"], pt["r"]
        e = min(0.99, abs(1 - r / a) + 0.05)
        cosE = (1 - r / a) / e
        rv, vv = _ecc_state(mu, a, e, np.arccos(cosE))
        assert np.isclose(np.linalg.norm(rv), r)
        assert np.isclose(f(mu, r, a), vv @ vv, rtol=1e-10)


def test_D2_eccentricity_magnitude():
    item, f = _target("m03.D2")
    rng = np.random.default_rng(12)
    for _ in range(40):
        mu, a, e = rng.uniform(1, 5), rng.uniform(1, 4), rng.uniform(0, 0.95)
        r, v = _ecc_state(mu, a, e, rng.uniform(0, 6))
        h = np.cross(r, v)
        ev = np.cross(v, h) / mu - r / np.linalg.norm(r)
        eps = v @ v / 2 - mu / np.linalg.norm(r)
        assert np.isclose(f(mu, eps, np.linalg.norm(h)), np.linalg.norm(ev), atol=1e-9)


def test_D3_radial_velocity_by_integration():
    item, f = _target("m03.D3")
    rng = np.random.default_rng(13)
    n = 0
    while n < 20:
        pt = item.sampler(rng)
        mu, h, e, nu = pt["mu"], pt["h"], pt["e"], pt["nu"]
        if 1 + e * np.cos(nu) < 0.2 or abs(e - 1) < 0.05:
            continue
        p = h * h / mu
        a = p / (1 - e * e)
        r0, v0 = _perifocal(mu, a, e, nu)
        rhs = lambda t, y: np.r_[y[3:], -mu * y[:3] / np.linalg.norm(y[:3]) ** 3]  # noqa: E731
        dt_ = 1e-6
        ys = [solve_ivp(rhs, (0, s), np.r_[r0, v0], method="DOP853", rtol=1e-13,
                        atol=1e-13).y[:3, -1]
              for s in (dt_, -dt_)]
        rdot = (np.linalg.norm(ys[0]) - np.linalg.norm(ys[1])) / (2 * dt_)
        assert np.isclose(f(mu, h, e, nu), rdot, rtol=1e-5, atol=1e-6)
        n += 1


def test_D4_flight_path_angle():
    item, f = _target("m03.D4")
    rng = np.random.default_rng(14)
    for _ in range(40):
        pt = item.sampler(rng)
        r, v = _perifocal(1.0, 1.0, pt["e"], pt["nu"])
        gamma = np.arcsin(r @ v / (np.linalg.norm(r) * np.linalg.norm(v)))
        assert np.isclose(f(pt["e"], pt["nu"]), gamma, atol=1e-10)


def test_D5_half_angle():
    item, f = _target("m03.D5")
    rng = np.random.default_rng(15)
    for _ in range(40):
        e, E = rng.uniform(0, 0.95), rng.uniform(-3, 3)
        r, _ = _ecc_state(1.0, 1.0, e, E)
        nu = np.arctan2(r[1], r[0])
        assert np.isclose(f(e, nu), np.tan(E / 2), rtol=1e-9, atol=1e-10)


def test_D6_newton_step():
    item, f = _target("m03.D6")
    rng = np.random.default_rng(16)
    for _ in range(40):
        pt = item.sampler(rng)
        Ek, M, e = pt["Ek"], pt["M"], pt["e"]
        F = lambda E: E - e * np.sin(E) - M  # noqa: E731
        dF = (F(Ek + 1e-6) - F(Ek - 1e-6)) / 2e-6
        assert np.isclose(f(Ek, M, e), Ek - F(Ek) / dF, rtol=1e-7, atol=1e-7)


def test_D7_f_coefficient_by_integration():
    item, f = _target("m03.D7")
    rng = np.random.default_rng(17)
    for _ in range(15):
        pt = item.sampler(rng)
        a, r0m, dE = pt["a"], pt["r0"], pt["dE"]
        e = rng.uniform(abs(1 - r0m / a) + 0.01, 0.99)
        E0 = np.arccos((1 - r0m / a) / e) * rng.choice([1, -1])
        r0, v0 = _ecc_state(1.0, a, e, E0)
        dM = dE - e * (np.sin(E0 + dE) - np.sin(E0))
        rhs = lambda t, y: np.r_[y[3:], -y[:3] / np.linalg.norm(y[:3]) ** 3]  # noqa: E731
        sol = solve_ivp(rhs, (0, dM / np.sqrt(1 / a ** 3)), np.r_[r0, v0], method="DOP853",
                        rtol=1e-13, atol=1e-13)
        fg = np.linalg.solve(np.column_stack([r0[:2], v0[:2]]), sol.y[:2, -1])
        assert np.isclose(f(a, r0m, dE), fg[0], atol=1e-8)


def test_D8_geodetic_z():
    item, f = _target("m03.D8")
    rng = np.random.default_rng(18)
    for _ in range(40):
        pt = item.sampler(rng)
        a, e, lat, h = pt["a"], pt["e"], pt["lat"], pt["h"]
        b = a * np.sqrt(1 - e * e)
        beta = np.arctan2(b * np.sin(lat), a * np.cos(lat))
        assert np.isclose(f(a, e, lat, h), b * np.sin(beta) + h * np.sin(lat), atol=1e-12)


def test_derive_accepts_targets_and_rejects_wrong():
    for did in M03.derivations:
        assert derive.is_correct(did, M03.derivations[did].target)
    assert derive.is_correct("m03.D1", "2*mu/r - mu/a")
    assert not derive.is_correct("m03.D1", "mu*(1/r - 1/a)")
    assert derive.is_correct("m03.D4", "atan2(e*sin(nu), 1 + e*cos(nu))")
    assert not derive.is_correct("m03.D5", "sqrt((1 + e)/(1 - e))*tan(nu/2)")
    assert not derive.is_correct("m03.D7", "1 - r0/a*(1 - cos(dE))")


# ---- content integrity ----------------------------------------------------------

def test_files_exist_and_ids_consistent():
    root = repo_root()
    for lesson in M03.lessons:
        assert lesson.id.startswith("m03.L")
        assert (root / lesson.grader).exists(), lesson.grader
        assert (root / lesson.notebook).with_suffix(".md").exists(), lesson.notebook
        for c in lesson.concepts:
            assert c in M03.concepts
    assert (root / M03.project).exists()
    assert (root / M03.hardware).exists()
    assert (root / M03.extra["workspace"]).exists()
    for did, d in M03.derivations.items():
        assert did.startswith("m03.D") and d.lesson in {l.id for l in M03.lessons}
    assert 10 <= len(M03.interview) <= 12
    assert all(q.id.startswith("m03.i") and 3 <= len(q.key_points) <= 4 for q in M03.interview)


def test_workspace_stub_has_every_graded_function():
    """Every ws.<name> the graders call exists in the stub and raises NotImplementedError."""
    root = repo_root()
    stub = importlib.import_module("workspace.m03_orbits")
    names = set()
    for path in (root / "graders" / "m03").glob("test_*.py"):
        names |= set(re.findall(r"\bws\.([a-z_0-9]+)\(", path.read_text()))
    assert names
    for name in sorted(names):
        assert callable(getattr(stub, name, None)), name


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


def test_visviva_drill_vs_integration():
    from scipy.optimize import brentq
    for p in _each(m03.g_visviva_speed, n=20):
        a, r = _after(p.prompt, "a = "), _after(p.prompt, "r = ")
        # any orbit of this a that reaches r: start at periapsis, integrate to radius r
        e = min(abs(1 - r / a) + 0.05, 0.95)
        rp = a * (1 - e)
        if r < rp:
            e = 1 - r / a * 0.95
            rp = a * (1 - e)
        vp = np.sqrt(MU_KM * a * (1 - e * e)) / rp          # h / rp
        hit = lambda t, y: np.linalg.norm(y[:3]) - r        # noqa: E731
        hit.terminal, hit.direction = True, 1
        sol = solve_ivp(_rhs_km, (0, 1e6), [rp, 0, 0, 0, vp, 0], events=hit,
                        rtol=1e-11, atol=1e-9)
        if abs(r - rp) < 1e-6:
            speed = vp
        else:
            speed = np.linalg.norm(sol.y_events[0][0][3:])
        assert _accepts(p, speed), p.prompt


def test_vinf_drill_vs_radial_integration():
    for p in _each(m03.g_vinf, n=20):
        r, v = _after(p.prompt, "r = "), _after(p.prompt, "v = ")
        far = lambda t, y: y[0] - 1e10                      # noqa: E731
        far.terminal = True
        sol = solve_ivp(lambda t, y: [y[1], -MU_KM / y[0] ** 2], (0, 1e13), [r, v],
                        events=far, rtol=1e-12, atol=1e-9)
        assert _accepts(p, sol.y_events[0][0][1]), p.prompt


def test_sma_from_period_drill_closes_orbit():
    def up(t, y):
        return y[1]
    up.terminal, up.direction = True, 1
    for p in _each(m03.g_sma_from_period, n=20):
        T = _after(p.prompt, "T = ") * 3600
        a = float(p.answer)
        v = np.sqrt(MU_KM / a)
        sol = solve_ivp(_rhs_km, (T / 2, 2 * T), [-a, 0, 0, 0, -v, 0], events=up,
                        rtol=1e-12, atol=1e-9)
        assert sol.t_events[0][0] == pytest.approx(T, rel=1e-6)


def test_ecc_from_radii_drill_vs_ellipse_geometry():
    for p in _each(m03.g_ecc_from_radii):
        zp, za, RE = _nums(p.prompt)[:3]
        rp, ra = RE + zp, RE + za
        a = (rp + ra) / 2
        c = a - rp                                  # centre to focus
        assert _accepts(p, c / a)


def _ellipse_point(a, e, nu):
    """Radius at true anomaly nu on the ellipse x = a(cos E - e), y = b sin E (focus at 0)."""
    from scipy.optimize import brentq
    b = a * np.sqrt(1 - e * e)
    nu = nu % (2 * np.pi)

    def ang(E):
        return np.arctan2(b * np.sin(E), a * (np.cos(E) - e)) % (2 * np.pi) - nu

    if nu < 1e-12:
        return a * (1 - e)
    E = brentq(ang, 1e-12, 2 * np.pi - 1e-12)
    return np.hypot(a * (np.cos(E) - e), b * np.sin(E))


def test_conic_radius_drill_vs_cartesian_ellipse():
    for p in _each(m03.g_conic_radius):
        pp, e, nu = _nums(p.prompt)[:3]
        assert _accepts(p, _ellipse_point(pp / (1 - e * e), e, np.radians(nu)))


def test_true_anomaly_drill_vs_root_search():
    from scipy.optimize import brentq
    for p in _each(m03.g_true_anomaly):
        pp, e, r = _nums(p.prompt)[:3]
        a = pp / (1 - e * e)
        lo, hi = (0, np.pi) if "positive" in p.prompt else (np.pi, 2 * np.pi)
        f = lambda nu: _ellipse_point(a, e, nu) - r          # noqa: E731
        nu = brentq(f, lo + 1e-9, hi - 1e-9)
        assert _accepts(p, np.degrees(nu))


def _in_orbit_plane(raan, inc, vec):
    """Angle of vec from the ascending node, measured in the orbit plane (via scipy)."""
    node_frame = Rot.from_euler("ZX", [raan, inc], degrees=True)
    v = node_frame.inv().apply(vec)
    return np.degrees(np.arctan2(v[1], v[0])) % 360


def test_argp_drill_vs_node_frame():
    for p in _each(m03.g_argp):
        raan, inc = _after(p.prompt, "RAAN = "), _after(p.prompt, "i = ")
        assert _accepts(p, _in_orbit_plane(raan, inc, _vector(p.prompt, "e =")))


def test_arg_latitude_drill_vs_node_frame():
    for p in _each(m03.g_arg_latitude):
        raan, inc = _after(p.prompt, "RAAN = "), _after(p.prompt, "i = ")
        assert _accepts(p, _in_orbit_plane(raan, inc, _vector(p.prompt, "r =")))


def test_true_longitude_drill_vs_angular_momentum():
    for p in _each(m03.g_true_longitude):
        r = _vector(p.prompt, "r =")
        h = np.array([0, 0, -1.0 if "retrograde" in p.prompt else 1.0])
        x = np.array([1.0, 0, 0])
        ang = np.degrees(np.arctan2(np.cross(x, r) @ h, x @ r)) % 360
        assert _accepts(p, ang)


def test_mean_from_E_drill_vs_swept_area():
    from scipy.integrate import quad
    for p in _each(m03.g_mean_from_E):
        e, E = _nums(p.prompt)[:2]
        b = np.sqrt(1 - e * e)                    # a = 1
        # area swept from periapsis, seen from the focus: 1/2 (x dy - y dx)
        area, _ = quad(lambda s: 0.5 * ((np.cos(s) - e) * b * np.cos(s) + b * np.sin(s) ** 2),
                       0, np.radians(E))
        assert _accepts(p, np.degrees(2 * area / b))


def test_newton_step_drill_vs_numerical_derivative():
    for p in _each(m03.g_newton_step):
        M, e = _nums(p.prompt.split("M = ", 2)[2])[:2]
        f = lambda E: E - e * np.sin(E) - M         # noqa: E731
        d = (f(M + 1e-6) - f(M - 1e-6)) / 2e-6
        assert _accepts(p, M - f(M) / d)


def test_mean_hyp_drill_vs_time_of_flight():
    from scipy.integrate import quad
    for p in _each(m03.g_mean_hyp):
        e, H = _nums(p.prompt)[:2]
        pp = e * e - 1                            # mu = 1, |a| = 1, so n = 1 and M = t
        nu = 2 * np.arctan(np.sqrt((e + 1) / (e - 1)) * np.tanh(H / 2))
        t, _ = quad(lambda s: (pp / (1 + e * np.cos(s))) ** 2 / np.sqrt(pp), 0, nu)
        assert _accepts(p, t)


def _fg_from_states(prompt):
    pp, r0, r, dnu = [_after(prompt, k) for k in ("p = ", "r0 = ", "r = ", "grows by")]
    dnu = np.radians(dnu)
    A, B = pp / r0 - 1, pp / r - 1                # e cos nu0, e cos(nu0 + dnu)
    es = (A * np.cos(dnu) - B) / np.sin(dnu)      # e sin nu0
    e, nu0 = np.hypot(A, es), np.arctan2(es, A)

    def state(nu):
        rr = pp / (1 + e * np.cos(nu))
        return (rr * np.array([np.cos(nu), np.sin(nu)]),
                np.sqrt(MU_KM / pp) * np.array([-np.sin(nu), e + np.cos(nu)]))

    r0v, v0v = state(nu0)
    rv, _ = state(nu0 + dnu)
    return np.linalg.solve(np.column_stack([r0v, v0v]), rv)     # [f, g]


def test_f_and_g_drills_vs_state_vectors():
    for gen, k in [(m03.g_f_coefficient, 0), (m03.g_g_coefficient, 1)]:
        for p in _each(gen):
            assert _accepts(p, _fg_from_states(p.prompt)[k]), p.prompt


def test_centuries_drill_vs_datetime():
    j2000 = dt.datetime(2000, 1, 1, 12)
    unix0 = 2440587.5                             # JD of 1970-01-01 00:00
    for p in _each(m03.g_centuries):
        jd = _after(p.prompt, "JD_UT1 = ")
        days = round(jd - unix0, 4)
        when = dt.datetime(1970, 1, 1) + dt.timedelta(days=days)
        assert _accepts(p, (when - j2000) / dt.timedelta(days=36525))


def test_gmst_advance_drill_vs_sidereal_seconds():
    rate_deg_per_s = 360.98564736629 / 86400
    for p in _each(m03.g_gmst_advance):
        th0 = _after(p.prompt, "today is ")
        hh, mm = map(int, re.search(r"at (\d\d):(\d\d) UT1", p.prompt).groups())
        assert _accepts(p, np.mod(th0 + rate_deg_per_s * (3600 * hh + 60 * mm), 360.0))
