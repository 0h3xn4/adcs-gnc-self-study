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
        assert (root / lesson.notebook).with_suffix(".md").exists(), lesson.notebook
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
    stub = (root / M08.extra["workspace"]).read_text()
    for lesson in M08.lessons:
        used = set(re.findall(r"ws\.(\w+)\(", (root / lesson.grader).read_text()))
        for name in used:
            assert f"def {name}(" in stub, name
