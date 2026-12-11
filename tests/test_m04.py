"""Self-tests of the gnclab tool for Module 4 (not of your workspace code).

SPOILER WARNING: these tests check drill answers and derivation targets
against independent numerical references (numerical orbit averaging with
Lagrange's equations, numerical gradients, numerical propagation, the
`sgp4` library).
"""

import importlib
import re

import numpy as np
import pytest
import sympy as sp
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from gnclab import content

derive = importlib.import_module("gnclab.derive")
C = importlib.import_module("gnclab.content.m04")
M04 = content.module("m04")

MU, R_E, J2, J3 = C.MU, C.R_E, C.J2, C.J3
D2R = np.pi / 180


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _nums(text):
    return [float(x) for x in re.findall(r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?", text)]


# ---- independent machinery ---------------------------------------------------

def _potential(r, j2=J2, j3=0.0, mu=MU, R=R_E):
    """Disturbing potential of J2 (and J3), a = +grad, plain numpy."""
    rn = np.linalg.norm(r, axis=-1)
    s = r[..., 2] / rn
    p2 = 0.5 * (3 * s ** 2 - 1)
    p3 = 0.5 * (5 * s ** 3 - 3 * s)
    return -(mu / rn) * (j2 * (R / rn) ** 2 * p2 + j3 * (R / rn) ** 3 * p3)


def _num_grad(f, r, h=10.0):
    return np.array([(f(r + h * np.eye(3)[k]) - f(r - h * np.eye(3)[k])) / (2 * h) for k in range(3)])


def _orbit_points(a, e, i, w, n=2048):
    M = np.linspace(0, 2 * np.pi, n, endpoint=False)
    E = M.copy()
    for _ in range(60):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E)
    cw, sw, ci, si = np.cos(w), np.sin(w), np.cos(i), np.sin(i)
    return np.stack([cw * x - sw * y, ci * (sw * x + cw * y), si * (sw * x + cw * y)], -1)


def _Rbar(a, e, i, w=0.3, **kw):
    """Orbit average (over mean anomaly) of the disturbing potential."""
    return _potential(_orbit_points(a, e, i, w), **kw).mean()


def _lagrange_rates(a, e, i, w=0.3, **kw):
    """dRAAN/dt and dargp/dt from Lagrange's equations, numerical derivatives."""
    n = np.sqrt(MU / a ** 3)
    eta = np.sqrt(1 - e * e)
    hi, he = 1e-5, 1e-6
    dRi = (_Rbar(a, e, i + hi, w, **kw) - _Rbar(a, e, i - hi, w, **kw)) / (2 * hi)
    dRe = (_Rbar(a, e + he, i, w, **kw) - _Rbar(a, e - he, i, w, **kw)) / (2 * he)
    raan = dRi / (n * a * a * eta * np.sin(i))
    argp = eta / (n * a * a * e) * dRe - np.cos(i) / (n * a * a * eta * np.sin(i)) * dRi
    return raan, argp


def _decay_rate_numerical(h, B):
    """da/dt of a circular orbit from a two-body + drag propagation (non-rotating air)."""
    a0 = R_E + h

    def f(t, y):
        r, v = y[:3], y[3:]
        rho = C._density(np.linalg.norm(r) - R_E)
        return np.concatenate([v, -MU * r / np.linalg.norm(r) ** 3
                               - 0.5 * rho / B * np.linalg.norm(v) * v])

    v0 = np.sqrt(MU / a0)
    t = np.linspace(0, 43200.0, 300)
    sol = solve_ivp(f, (0, t[-1]), [a0, 0, 0, 0, v0 * np.cos(0.9), v0 * np.sin(0.9)],
                    method="DOP853", t_eval=t, rtol=1e-11, atol=1e-6)
    r = np.linalg.norm(sol.y[:3], axis=0)
    v2 = (sol.y[3:] ** 2).sum(0)
    a = -MU / (2 * (v2 / 2 - MU / r))
    return np.polyfit(t, a - a0, 2)[1]


# ---- drills --------------------------------------------------------------------

@pytest.mark.parametrize("cid", list(M04.concepts))
def test_generators_produce_valid_problems(cid):
    rng = np.random.default_rng(1)
    for gen in M04.concepts[cid].generators:
        for _ in range(200):
            p = gen(rng)
            assert p.prompt and p.why
            assert np.all(np.isfinite(np.atleast_1d(p.answer)))


def test_j2_accel_drills_against_numerical_gradient():
    rng = np.random.default_rng(2)
    for _ in range(30):
        p = C.g_j2_equator(rng)
        h = _nums(p.prompt)[0]
        r = np.array([R_E + h * 1e3, 0, 0])
        assert np.isclose(p.answer, np.linalg.norm(_num_grad(_potential, r)) * 1e3, rtol=1e-6)
        p = C.g_j2_radial(rng)
        h, lat = _nums(p.prompt)[0], _nums(p.prompt.split("latitude")[1])[0]
        rv = (R_E + h * 1e3) * np.array([np.cos(lat * D2R), 0, np.sin(lat * D2R)])
        radial = _num_grad(_potential, rv) @ rv / np.linalg.norm(rv)
        assert np.isclose(p.answer, radial * 1e3, rtol=1e-6, atol=1e-9)


def test_j2_energy_drill_is_minus_potential():
    rng = np.random.default_rng(3)
    for _ in range(30):
        p = C.g_j2_energy_term(rng)
        h, lat = _nums(p.prompt)[0], _nums(p.prompt.split("latitude")[1])[0]
        rv = (R_E + h * 1e3) * np.array([np.cos(lat * D2R), 0, np.sin(lat * D2R)])
        assert np.isclose(p.answer, -_potential(rv) / 1e3, rtol=1e-9, atol=1e-9)


def test_conserved_drill_points_at_hz():
    rng = np.random.default_rng(4)
    for _ in range(20):
        p = C.g_conserved(rng)
        line = [ln for ln in p.prompt.splitlines() if ln.strip().startswith(f"{int(p.answer)}:")][0]
        assert "h_z" in line


def test_rate_drills_against_lagrange_averaging():
    rng = np.random.default_rng(5)
    for _ in range(8):
        p = C.g_raan_rate(rng)
        h, e, i = _nums(p.prompt)[0:3]
        raan, _ = _lagrange_rates(R_E + h * 1e3, max(e, 1e-6), i * D2R)
        assert np.isclose(p.answer, raan / D2R * 86400, rtol=1e-4)
        p = C.g_argp_rate(rng)
        h, e, i = _nums(p.prompt)[0:3]
        _, argp = _lagrange_rates(R_E + h * 1e3, e, i * D2R)
        assert np.isclose(p.answer, argp / D2R * 86400, rtol=1e-4, atol=1e-6)


def test_sun_sync_drill_against_lagrange():
    rng = np.random.default_rng(6)
    for _ in range(5):
        p = C.g_ss_incl(rng)
        a = R_E + _nums(p.prompt)[0] * 1e3
        raan, _ = _lagrange_rates(a, 1e-4, p.answer * D2R)
        assert np.isclose(raan, 2 * np.pi / (365.2421897 * 86400), rtol=1e-5)
    assert np.isclose(C.SUN_RATE_DEG_DAY, 0.9856, atol=1e-4)


def test_critical_inclination_against_lagrange():
    a = R_E + 1000e3
    root = brentq(lambda i: _lagrange_rates(a, 0.1, i)[1], 50 * D2R, 80 * D2R, xtol=1e-12)
    p = C.g_critical(np.random.default_rng(0))
    assert np.isclose(p.answer, root / D2R, atol=1e-4) or np.isclose(p.answer, 180 - root / D2R, atol=1e-4)


def test_frozen_eccentricity_against_lagrange_j2_j3():
    """The frozen e from the drill makes the averaged J2+J3 apsidal rate vanish at argp = 90 deg."""
    rng = np.random.default_rng(7)
    for _ in range(3):
        p = C.g_frozen_e(rng)
        h, i = _nums(p.prompt.split("R_E +")[1])[0], _nums(p.prompt.split("i =")[1])[0]
        a = R_E + h * 1e3
        e_root = brentq(lambda e: _lagrange_rates(a, e, i * D2R, w=np.pi / 2, j3=J3)[1],
                        2e-4, 5e-3, xtol=1e-10)
        assert np.isclose(p.answer, e_root * 1e3, rtol=0.02)


def test_density_drill_and_table_helper():
    rng = np.random.default_rng(8)
    for _ in range(50):
        p = C.g_density(rng)
        h = _nums(p.prompt.split("at h =")[1])[0]
        scale = float(p.prompt.split("units of")[1].split()[0])
        assert np.isclose(p.answer * scale, C._density(h * 1e3), rtol=1e-12)
    for h0, rho0, H in C.ATMO:
        assert np.isclose(C._density(h0), rho0, rtol=1e-12)
    from graders.m04._support import ATMO
    assert np.array_equal(ATMO, C.ATMO)
    ws = importlib.import_module("workspace.m04_perturbations")
    assert np.array_equal(ws.ATMO_TABLE, C.ATMO)


def test_drag_drills():
    rng = np.random.default_rng(9)
    for _ in range(20):
        p = C.g_vrel(rng)
        h = _nums(p.prompt)[0]
        r = np.array([R_E + h * 1e3, 0, 0])
        sgn = -1 if "retrograde" in p.prompt else 1
        v = np.array([0, sgn * np.sqrt(MU / r[0]), 0])
        assert np.isclose(p.answer, np.linalg.norm(v - np.cross([0, 0, C.OMEGA_E], r)), rtol=1e-12)


def test_decay_drill_against_propagation():
    rng = np.random.default_rng(10)
    p = C.g_da_per_rev(rng)
    h, rho, B = _nums(p.prompt)[0], _nums(p.prompt.split("rho =")[1])[0], _nums(p.prompt.split("B =")[1])[0]
    a = R_E + h * 1e3
    T = 2 * np.pi * np.sqrt(a ** 3 / MU)
    rate = _decay_rate_numerical(h * 1e3, B) * rho / C._density(h * 1e3)
    assert np.isclose(p.answer, -rate * T, rtol=0.01)


def test_lifetime_drill_against_quadrature():
    rng = np.random.default_rng(11)
    for _ in range(10):
        p = C.g_lifetime_H(rng)
        rho0, h0, H, B = (_nums(p.prompt.split(k)[1])[0] for k in ("rho0 =", "h0 =", "H =", "B ="))
        a0 = R_E + h0 * 1e3
        life = quad(lambda a: B / (rho0 * np.exp(-(a - a0) / (H * 1e3)) * np.sqrt(MU * a0)),
                    a0 - 40 * H * 1e3, a0)[0]
        assert np.isclose(p.answer, life / 86400, rtol=1e-6)


def test_tle_drills_against_sgp4():
    from sgp4.api import Satrec
    rng = np.random.default_rng(12)
    for _ in range(50):
        p = C.g_checksum(rng)
        line = p.prompt.splitlines()[1][:68]
        digits = sum(int(c) for c in line if c.isdigit()) + line.count("-")
        assert p.answer == digits % 10
        p = C.g_bstar(rng)
        field = p.prompt.split("'")[1]
        l1 = "1 25544U 98067A   08264.51782528 -.00002182  00000-0 " + field + " 0  292"
        l1 += str((sum(int(c) for c in l1 if c.isdigit()) + l1.count("-")) % 10)
        l2 = "2 25544  51.6416 247.4627 0006703 130.5360 325.0288 15.72125391563537"
        assert np.isclose(p.answer * 1e-6, Satrec.twoline2rv(l1, l2).bstar, rtol=1e-9)
        p = C.g_tle_sma(rng)
        n = _nums(p.prompt)[0] * 2 * np.pi / 86400
        assert np.isclose(p.answer * 1e3, (MU / n ** 2) ** (1 / 3), rtol=1e-12)


def _elev_vector(r, R, g):
    st = np.array([R, 0.0, 0.0])
    sat = r * np.array([np.cos(g), np.sin(g), 0.0])
    d = sat - st
    return np.arcsin(d @ st / (np.linalg.norm(d) * R))


def test_ground_drills_against_vector_geometry():
    rng = np.random.default_rng(13)
    for _ in range(30):
        p = C.g_elevation(rng)
        h, g = _nums(p.prompt)[1], _nums(p.prompt)[2]
        assert np.isclose(p.answer, _elev_vector(R_E + h * 1e3, R_E, g * D2R) / D2R, atol=1e-9)
        p = C.g_coverage(rng)
        h, eps = _nums(p.prompt)[0], _nums(p.prompt)[1]
        g = brentq(lambda x: _elev_vector(R_E + h * 1e3, R_E, x) - eps * D2R, 1e-6, 1.5)
        assert np.isclose(p.answer, g / D2R, atol=1e-7)
        p = C.g_longitude(rng)
        gm, ra = _nums(p.prompt)[0], _nums(p.prompt)[1]
        assert np.isclose(np.exp(1j * p.answer * D2R), np.exp(1j * (ra - gm) * D2R))
        assert -180 <= p.answer <= 180


# ---- derivation targets ----------------------------------------------------------

def _target_fn(did):
    item = content.derivation(did)
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    return item, sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}), "numpy")


def test_D1_against_numerical_gradient():
    item, f = _target_fn("m04.D1")
    rng = np.random.default_rng(20)
    for _ in range(30):
        p = item.sampler(rng)
        r = np.array([p["x"], p["y"], p["z"]])
        g = _num_grad(lambda q: _potential(q, j2=p["J2"], mu=p["mu"], R=p["R"]), r, h=1e-6)
        assert np.isclose(f(*[p[s] for s in item.symbols]), g[2], rtol=1e-6, atol=1e-9)


def test_D2_energy_conserved_along_trajectory():
    item, f = _target_fn("m04.D2")
    mu, J2_, R = 1.0, 0.05, 1.0

    def acc(r):
        return -mu * r / np.linalg.norm(r) ** 3 + _num_grad(
            lambda q: _potential(q, j2=J2_, mu=mu, R=R), r, h=1e-6)

    sol = solve_ivp(lambda t, y: np.concatenate([y[3:], acc(y[:3])]), (0, 20),
                    [1.3, 0, 0.3, 0, 0.6, 0.6], method="DOP853", rtol=1e-12, atol=1e-12,
                    t_eval=np.linspace(0, 20, 50))
    E = []
    for y in sol.y.T:
        r = np.linalg.norm(y[:3])
        E.append(0.5 * y[3:] @ y[3:] - mu / r + f(r, y[2], mu, J2_, R))
    assert np.ptp(E) < 1e-8


def test_D3_D4_D5_against_lagrange():
    rng = np.random.default_rng(21)
    item3, f3 = _target_fn("m04.D3")
    for _ in range(5):
        a, e, i = R_E * rng.uniform(1.05, 3), rng.uniform(0.01, 0.6), rng.uniform(0.1, 3.0)
        n = np.sqrt(MU / a ** 3)
        assert np.isclose(f3(n, J2, R_E, a, e, i), _lagrange_rates(a, e, i)[0], rtol=1e-5)
    item4, f4 = _target_fn("m04.D4")
    for _ in range(5):
        a, W = R_E * rng.uniform(1.03, 1.2), rng.uniform(1e-7, 5e-7)
        i = np.arccos(f4(W, a, MU, J2, R_E))
        assert np.isclose(_lagrange_rates(a, 1e-4, i)[0], W, rtol=1e-5)
    item5, f5 = _target_fn("m04.D5")
    for _ in range(5):
        a, i = R_E * rng.uniform(1.05, 2), rng.uniform(0.2, 2.9)
        raan, argp = _lagrange_rates(a, 0.05, i)
        assert np.isclose(f5(i), argp / raan, rtol=1e-4)


def test_D6_against_propagation():
    item, f = _target_fn("m04.D6")
    for h, B in [(300e3, 50.0), (400e3, 10.0)]:
        assert np.isclose(f(C._density(h), MU, R_E + h, B), _decay_rate_numerical(h, B), rtol=0.01)


def test_D7_against_quadrature():
    item, f = _target_fn("m04.D7")
    rng = np.random.default_rng(22)
    for _ in range(10):
        p = item.sampler(rng)
        life = quad(lambda a: p["B"] / (p["rho0"] * np.exp(-(a - p["a0"]) / p["H"])
                                        * np.sqrt(p["mu"] * p["a0"])),
                    p["a0"] - 40 * p["H"], p["a0"])[0]
        assert np.isclose(f(*[p[s] for s in item.symbols]), life, rtol=1e-8)


def test_D8_against_vector_geometry():
    item, f = _target_fn("m04.D8")
    rng = np.random.default_rng(23)
    for _ in range(30):
        p = item.sampler(rng)
        assert np.isclose(f(p["r"], p["R"], p["g"]), _elev_vector(p["r"], p["R"], p["g"]), atol=1e-12)


def test_derive_accepts_targets_and_rejects_wrong():
    for did, item in M04.derivations.items():
        assert derive.is_correct(did, item.target), did
    assert derive.is_correct("m04.D6", "-rho*sqrt(mu)*sqrt(a)/B")
    assert not derive.is_correct("m04.D6", "-rho*sqrt(mu/a)/B")
    assert not derive.is_correct("m04.D3", "-3*n*J2*R**2*cos(i)/(2*a**2)")
    assert not derive.is_correct("m04.D5", "(5*cos(i)**2 - 1)/(2*cos(i))")


# ---- grader references and content integrity ----------------------------------------

def test_grader_fast_rhs_matches_sympy_rhs():
    from graders.m04._support import rand_leo_states, ref_rhs, ref_rhs_fast
    for y in rand_leo_states(50, np.random.default_rng(30)):
        assert np.allclose(ref_rhs_fast(0, y), ref_rhs(0, y), rtol=1e-13, atol=1e-15)


def test_content_integrity():
    from gnclab.paths import repo_root
    root = repo_root()
    assert M04.id == "m04" and len(M04.lessons) == 4
    for lesson in M04.lessons:
        assert (root / lesson.grader).exists(), lesson.grader
        assert (root / lesson.notebook).with_suffix(".md").exists(), lesson.notebook
        assert 2 <= len(lesson.concepts) <= 4
        for c in lesson.concepts:
            assert c in M04.concepts
    assert (root / M04.project).exists()
    assert (root / M04.hardware).exists()
    assert (root / M04.extra["workspace"]).exists()
    assert 6 <= len(M04.derivations) <= 8
    lesson_ids = {lesson.id for lesson in M04.lessons}
    for d in M04.derivations.values():
        assert d.lesson in lesson_ids
        text = (root / content.lesson(d.lesson).notebook).with_suffix(".md").read_text()
        assert d.id in text
    assert 10 <= len(M04.interview) <= 12
    assert all(3 <= len(q.key_points) <= 4 for q in M04.interview)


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


def test_ltan_drift_drill_vs_local_time_of_node():
    from gnclab.content.m04 import g_ltan_drift
    tropical_year = 365.24219                     # days (mean Sun returns to the equinox)

    def ltan_hours(t, rate):
        node = rate * t                           # deg, from the node at t = 0
        sun = 360.0 * t / tropical_year           # mean Sun right ascension, deg
        return 12.0 + (node - sun) / 15.0         # local solar time at the node

    for p in _each(g_ltan_drift):
        rate, days = _nums(p.prompt)[:2]
        dt_min = (ltan_hours(days, rate) - ltan_hours(0.0, rate)) * 60
        assert _accepts(p, dt_min)


def test_scale_height_drill_vs_exponential_fit():
    from scipy.optimize import brentq
    from gnclab.content.m04 import g_scale_height
    for p in _each(g_scale_height):
        fac, dh = _nums(p.prompt)[:2]
        H = brentq(lambda H: np.exp(-dh / H) - 1 / fac, 1.0, 1e4, xtol=1e-12)
        assert _accepts(p, H)


def test_drag_mag_drill_vs_force_over_mass():
    from gnclab.content.m04 import g_drag_mag
    for p in _each(g_drag_mag):
        rho = _nums(p.prompt.split("rho = ")[1])[0]
        v = _nums(p.prompt.split("air ")[1])[0]
        B = _nums(p.prompt.split("A) = ")[1])[0]
        cd, area = 2.2, 1.7                       # any split of B = m / (C_D A)
        mass = B * cd * area
        force = 0.5 * rho * (v * 1e3) ** 2 * cd * area
        assert _accepts(p, force / mass * 1e6)
