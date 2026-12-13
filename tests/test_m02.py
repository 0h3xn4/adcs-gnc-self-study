"""Self-tests of the Module 2 content (not of your workspace code).

SPOILER WARNING: these tests check drill answers and derivation targets
against independent references (eigen-solvers, simulation, point-mass sums).
"""

import importlib
import re

import numpy as np
import pytest
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.spatial.transform import Rotation as Rot

from gnclab import content

derive = importlib.import_module("gnclab.derive")
M02 = content.module("m02")
MU = 3.986004418e14


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _nums(text):
    return [float(x) for x in re.findall(r"[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?", text)]


def _bracket(text, key):
    return np.array([float(x) for x in text.split(key)[1].split("[")[1].split("]")[0].split(",")])


# ---- drills -----------------------------------------------------------------

@pytest.mark.parametrize("cid", list(M02.concepts))
def test_generators_produce_valid_problems(cid):
    rng = np.random.default_rng(1)
    for gen in M02.concepts[cid].generators:
        for _ in range(100):
            p = gen(rng)
            assert p.prompt and p.why
            assert np.all(np.isfinite(np.atleast_1d(p.answer)))


def _w_dot_sim(I, w, h, tau):
    """d(omega)/dt from conservation of inertial momentum, by a finite difference."""
    # H_N(t) = A^T (I w + h) + tau_N t must stay consistent; solve for w_dot numerically:
    # find w_dot such that d/dt[A^T (I w + h)] = A^T tau, with dA/dt = -[w x] A at A = I3.
    eps = 1e-6
    wx = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    def HN(s, wd):
        A = expm(-wx * s)
        return A.T @ (I @ (w + s * wd) + h)
    # HN is affine in wd: build the linear system from unit vectors
    base = (HN(eps, np.zeros(3)) - HN(-eps, np.zeros(3))) / (2 * eps)
    cols = [((HN(eps, e) - HN(-eps, e)) / (2 * eps)) - base for e in np.eye(3)]
    return np.linalg.solve(np.column_stack(cols), tau - base)


def test_omega_dot_drill_matches_momentum_balance():
    from gnclab.content.m02 import g_omega_dot
    rng = np.random.default_rng(3)
    for _ in range(50):
        p = g_omega_dot(rng)
        Id = _bracket(p.prompt, "I = diag")
        w = _bracket(p.prompt, "omega =")
        h = _bracket(p.prompt, "h =") if "h =" in p.prompt else np.zeros(3)
        tau = _bracket(p.prompt, "torque")
        k = int(p.prompt.split("d(omega_")[1][0]) - 1
        assert np.isclose(p.answer, _w_dot_sim(np.diag(Id), w, h, tau)[k], atol=1e-6)


def test_polhode_drill_matches_simulation():
    from gnclab.content.m02 import g_polhode
    rng = np.random.default_rng(4)
    for _ in range(15):
        p = g_polhode(rng)
        Id = _bracket(p.prompt, "diag")
        w0 = _bracket(p.prompt, "omega =")
        a = (Id[[1, 2, 0]] - Id[[2, 0, 1]]) / Id
        T = 200 / np.linalg.norm(w0)
        sol = solve_ivp(lambda t, w: a * w[[1, 2, 0]] * w[[2, 0, 1]], (0, T), w0, rtol=1e-9,
                        atol=1e-12, t_eval=np.linspace(0, T, 4000))
        keeps = [i for i in range(3) if np.all(np.sign(sol.y[i]) == np.sign(w0[i]))]
        assert keeps == [int(p.answer) - 1], p.prompt


def test_stability_drills_match_linearisation():
    from gnclab.content.m02 import g_spin_frequency, g_unstable_axis
    rng = np.random.default_rng(5)
    for _ in range(30):
        p = g_unstable_axis(rng)
        Id = _bracket(p.prompt, "diag")
        ax = int(p.answer) - 1
        w0 = np.zeros(3)
        w0[ax] = 1.0
        J = np.column_stack([(_euler(Id, w0 + 1e-6 * e) - _euler(Id, w0 - 1e-6 * e)) / 2e-6
                             for e in np.eye(3)])
        assert np.max(np.real(np.linalg.eigvals(J))) > 1e-3
        p = g_spin_frequency(rng)
        Id = _bracket(p.prompt, "diag")
        Om = float(p.prompt.split("spin ")[1].split(" rad/s")[0])
        ax = int(p.prompt.split("about axis ")[1][0]) - 1
        w0 = np.zeros(3)
        w0[ax] = Om
        J = np.column_stack([(_euler(Id, w0 + 1e-6 * e) - _euler(Id, w0 - 1e-6 * e)) / 2e-6
                             for e in np.eye(3)])
        assert np.isclose(np.abs(np.imag(np.linalg.eigvals(J))).max(), p.answer, rtol=1e-5)


def _euler(Id, w):
    return -np.cross(w, Id * w) / Id


def test_axisym_drills_match_simulation():
    from gnclab.content.m02 import g_nutation_angle, g_nutation_rate, g_precession_rate
    rng = np.random.default_rng(6)
    for _ in range(5):
        p = g_nutation_rate(rng)
        It, Ia = _nums(p.prompt.split("It = ")[1])[0], _nums(p.prompt.split("Ia = ")[1])[0]
        w3 = _nums(p.prompt.split("omega3 = ")[1])[0]
        w0 = np.array([0.1, 0.0, w3])
        sol = _sim(It, Ia, w0, 10.0)
        rate = np.polyfit(sol.t, np.unwrap(np.arctan2(sol.y[5], sol.y[4])), 1)[0]
        assert np.isclose(rate, p.answer, rtol=1e-6)
        for gen in (g_precession_rate, g_nutation_angle):
            p = gen(rng)
            It, Ia = _nums(p.prompt.split("It = ")[1])[0], _nums(p.prompt.split("Ia = ")[1])[0]
            w0 = _bracket(p.prompt, "omega =")
            sol = _sim(It, Ia, w0, 20.0)
            hN = np.array([It, It, Ia]) * w0          # q0 = identity, so H_N = H_B(0)
            hN /= np.linalg.norm(hN)
            b3 = np.array([Rot.from_quat(sol.y[:4, k]).as_matrix().T[2] for k in range(len(sol.t))])
            if gen is g_nutation_angle:
                assert np.isclose(np.degrees(np.arccos(b3[5] @ hN)), p.answer, atol=1e-5)
            else:
                e1 = np.cross(hN, [1.0, 0, 0])
                e1 /= np.linalg.norm(e1)
                e2 = np.cross(hN, e1)
                rate = np.polyfit(sol.t, np.unwrap(np.arctan2(b3 @ e2, b3 @ e1)), 1)[0]
                assert np.isclose(rate, p.answer, rtol=1e-6)


def _sim(It, Ia, w0, T):
    I = np.array([It, It, Ia])
    def f(t, x):
        q, w = x[:4], x[4:]
        qd = 0.5 * np.r_[q[3] * w - np.cross(w, q[:3]), -w @ q[:3]]
        return np.r_[qd, -np.cross(w, I * w) / I]
    return solve_ivp(f, (0, T), np.r_[0, 0, 0, 1.0, w0], method="DOP853", rtol=1e-12, atol=1e-12,
                     t_eval=np.linspace(0, T, 200))


def _cloud_torque(m, p, r):
    rp = r + p
    F = -MU * m[:, None] * rp / np.linalg.norm(rp, axis=1)[:, None] ** 3
    return np.cross(p, F).sum(axis=0)


def _dumbbell_cloud(Id):
    """Six point masses on the axes with principal moments Id (about the origin)."""
    # mass m_k at +-d_k e_k gives I_ii = sum_{k != i} 2 m_k d_k^2; with d = 1: solve for m.
    Mmat = np.array([[0, 2, 2], [2, 0, 2], [2, 2, 0]], dtype=float)
    m = np.linalg.solve(Mmat, Id)
    assert np.all(m > 0)
    pts = np.vstack([np.eye(3), -np.eye(3)])
    return np.r_[m, m], pts


def test_gg_drill_matches_point_masses():
    from gnclab.content.m02 import g_gg_vector
    rng = np.random.default_rng(7)
    n_ok = 0
    for _ in range(60):
        p = g_gg_vector(rng)
        Id = _bracket(p.prompt, "I = diag")
        if not (Id.max() < Id.sum() - Id.max()):
            continue                                  # needs positive point masses
        n = _bracket(p.prompt, "n =")
        alt = _nums(p.prompt.split("altitude ")[1])[0]
        R = 6378137.0 + alt * 1e3
        k = int(p.prompt.split("component ")[1][0]) - 1
        m, pts = _dumbbell_cloud(Id)
        tau = _cloud_torque(m, pts, R * n)
        # the printed n is unit only to 3 decimals, so allow that rounding
        assert np.isclose(tau[k] * 1e6, p.answer, rtol=3e-3, atol=2e-3), p.prompt
        n_ok += 1
    assert n_ok > 10


def test_step_drill_obeys_error_model():
    from gnclab.content.m02 import g_step_tol
    rng = np.random.default_rng(8)
    for _ in range(50):
        p = g_step_tol(rng)
        order = {"RK4": 4, "Heun (RK2)": 2, "forward Euler": 1}[p.prompt.split(" with dt")[0]]
        dt = _nums(p.prompt.split("dt = ")[1])[0]
        err = float(p.prompt.split("error of ")[1].split(".\n")[0])
        tol = float(p.prompt.split("error of ")[2].split("?")[0])
        assert np.isclose(err * (p.answer / dt) ** order, tol, rtol=1e-9)


# ---- derivation targets against independent references ------------------------

def _target_fn(did):
    item = content.derivation(did)
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}), "numpy")
    return item, lambda pt: f(*[pt[s] for s in item.symbols])


def _check(did, reference, n=20, seed=3, **tol):
    item, f = _target_fn(did)
    rng = np.random.default_rng(seed)
    for _ in range(n):
        pt = item.sampler(rng)
        assert np.isclose(f(pt), reference(pt), **tol), (did, pt)


def test_D1_cylinder_end():
    def ref(p):
        # Gauss quadrature over the cylinder (axis 3, from 0 to L); axis 1 through the end centre
        xr, wr = np.polynomial.legendre.leggauss(8)
        xz, wz = np.polynomial.legendre.leggauss(4)
        rr = (xr + 1) / 2 * p["r"]
        zz = (xz + 1) / 2 * p["L"]
        th = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        R, Z, TH = np.meshgrid(rr, zz, th, indexing="ij")
        W = np.einsum("i,j,k->ijk", wr * p["r"] / 2 * rr, wz * p["L"] / 2, np.full(16, 2 * np.pi / 16))
        y = R * np.sin(TH)
        rho = p["m"] / (np.pi * p["r"] ** 2 * p["L"])
        return rho * np.sum(W * (y ** 2 + Z ** 2))
    _check("m02.D1", ref, rtol=1e-10)


def test_D2_block_moment():
    _check("m02.D2", lambda p: np.linalg.eigvalsh([[p["a"], p["c"]], [p["c"], p["b"]]])[1],
           rtol=1e-10)


def test_D3_linearised_spin():
    def ref(p):
        I = np.array([p["I1"], p["I2"], p["I3"]])
        w0 = np.array([p["W"], 0, 0])
        J = np.column_stack([(_euler(I, w0 + 1e-6 * e) - _euler(I, w0 - 1e-6 * e)) / 2e-6
                             for e in np.eye(3)])
        lam = sorted(np.linalg.eigvals(J), key=abs)[1:]
        return np.real(lam[0] * lam[1])
    _check("m02.D3", ref, rtol=1e-5, atol=1e-7)


def test_D4_wheel_coupling():
    def ref(p):
        I = np.diag([p["I1"], p["I2"], p["I3"]])
        w = np.array([p["w1"], p["w2"], p["w3"]])
        h = np.array([p["h1"], p["h2"], p["h3"]])
        return _w_dot_sim(I, w, h, np.zeros(3))[0]
    _check("m02.D4", ref, rtol=1e-6, atol=1e-8)


def test_D5_D6_axisym():
    rng = np.random.default_rng(9)
    _, f5 = _target_fn("m02.D5")
    _, f6 = _target_fn("m02.D6")
    for _ in range(4):
        It, Ia = rng.uniform(2, 20, 2)
        w0 = np.array([rng.uniform(0.05, 0.4), 0.0, rng.uniform(-1, 1)])
        sol = _sim(It, Ia, w0, 15.0)
        lam = np.polyfit(sol.t, np.unwrap(np.arctan2(sol.y[5], sol.y[4])), 1)[0]
        assert np.isclose(f5({"It": It, "Ia": Ia, "w3": w0[2]}), lam, rtol=1e-6)
        hN = np.array([It, It, Ia]) * w0
        hN /= np.linalg.norm(hN)
        b3 = np.array([Rot.from_quat(sol.y[:4, k]).as_matrix().T[2] for k in range(len(sol.t))])
        e1 = np.cross(hN, [0, 1.0, 0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(hN, e1)
        rate = np.polyfit(sol.t, np.unwrap(np.arctan2(b3 @ e2, b3 @ e1)), 1)[0]
        assert np.isclose(f6({"It": It, "Ia": Ia, "wt": w0[0], "w3": w0[2]}), rate, rtol=1e-6)


def test_D7_gravity_gradient():
    def ref(p):
        Id = np.array([p["I1"], p["I2"], p["I3"]])
        n = np.array([p["n1"], p["n2"], p["n3"]])
        # Same physics from a point-mass cloud: the first-order torque is linear in mu/R^3 and in
        # I, so evaluate a valid cloud at large R and scale (removes the triangle restriction).
        # The torque is also linear in the masses, so the difference of the two clouds is the
        # torque of the mass difference. Computing it directly avoids subtracting two large,
        # nearly equal torques: that cancellation left errors near the 1e-5 tolerance and made
        # the test fail on some CI runners. With R = 1e6 the higher-order terms are ~1e-12
        # relative and the rounding error is ~1e-8.
        base = np.array([1000.0, 1000.0, 1000.0])
        out = 0.0
        for k in range(3):
            I_k = base.copy()
            I_k[k] += Id[k]
            m, pts = _dumbbell_cloud(I_k)
            m0, _ = _dumbbell_cloud(base)
            R = 1e6
            t = _cloud_torque(m - m0, pts, R * n)
            out += t[0] * R ** 3 / MU
        return out * p["mu"] / p["R"] ** 3
    _check("m02.D7", ref, rtol=1e-5, atol=1e-12)


def test_D8_rk4_amplification():
    z = sp.Symbol("z")
    # one RK4 step on x' = z x (h = 1), done symbolically from the stage formulas
    f = lambda x: z * x  # noqa: E731
    k1 = f(1)
    k2 = f(1 + k1 / 2)
    k3 = f(1 + k2 / 2)
    k4 = f(1 + k3)
    amp = sp.expand(1 + (k1 + 2 * k2 + 2 * k3 + k4) / 6)
    assert derive.is_correct("m02.D8", str(amp))
    assert not derive.is_correct("m02.D8", "1 + z + z**2/2 + z**3/6")


def test_derive_accepts_equivalent_forms_and_rejects_wrong():
    assert derive.is_correct("m02.D5", "Ia*w3/It - w3")
    assert not derive.is_correct("m02.D5", "(It - Ia)*w3/It")
    assert derive.is_correct("m02.D1", "m*(3*r**2 + 4*L**2)/12")
    assert not derive.is_correct("m02.D1", "m*(3*r**2 + L**2)/12")
    assert not derive.is_correct("m02.D6", "sqrt(It**2*wt**2 + Ia**2*w3**2)/Ia")
    assert not derive.is_correct("m02.D7", "3*mu/R**3*(I2 - I3)*n2*n3")


# ---- content integrity ---------------------------------------------------------------

def test_lessons_reference_existing_files():
    from gnclab.paths import repo_root
    root = repo_root()
    for lesson in M02.lessons:
        assert (root / lesson.grader).exists(), lesson.grader
        assert (root / lesson.source).exists(), lesson.notebook
        for c in lesson.concepts:
            assert c in M02.concepts
    assert (root / M02.project).exists()
    assert (root / M02.extra["workspace"]).exists()
    lesson_ids = {l.id for l in M02.lessons}
    assert all(d.lesson in lesson_ids for d in M02.derivations.values())
    used = {c for l in M02.lessons for c in l.concepts}
    assert used == set(M02.concepts)
    assert 10 <= len(M02.interview) <= 12


def test_lessons_mention_their_derivations():
    from gnclab.paths import repo_root
    for d in M02.derivations.values():
        lesson = next(l for l in M02.lessons if l.id == d.lesson)
        text = (repo_root() / lesson.source).read_text(encoding="utf-8")
        assert f'derive("{d.id}"' in text, d.id


def test_workspace_stub_defines_graded_functions():
    import ast
    from gnclab.paths import repo_root
    tree = ast.parse((repo_root() / M02.extra["workspace"]).read_text(encoding="utf-8"))
    defined = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    for lesson in M02.lessons:
        used = set(re.findall(r"ws\.(\w+)\(", (repo_root() / lesson.grader).read_text(encoding="utf-8")))
        assert used <= defined, used - defined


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


def _cloud_inertia(m, pts, origin=np.zeros(3)):
    r = pts - origin
    return sum(mk * ((rk @ rk) * np.eye(3) - np.outer(rk, rk)) for mk, rk in zip(m, r))


def test_parallel_axis_drill_vs_point_masses():
    from gnclab.content.m02 import g_parallel_axis
    n_ok = 0
    for p in _each(g_parallel_axis, n=200):
        mass = _nums(p.prompt)[0]
        Id = _bracket(p.prompt, "diag")
        r = _bracket(p.prompt, "r =")
        i, j = [int(x) - 1 for x in re.findall(r"row (\d), column (\d)", p.prompt)[0]]
        if not (Id.max() < Id.sum() - Id.max()):
            continue
        m, pts = _dumbbell_cloud(Id)
        scale = np.sqrt(2 * m.sum() / mass)      # spread the six points out so they weigh less
        m, pts = m / scale ** 2, pts * scale
        m = np.r_[m, mass - m.sum()]             # the rest of the mass sits at the CM
        pts = np.vstack([pts, np.zeros(3)])
        assert np.allclose(_cloud_inertia(m, pts), np.diag(Id))
        assert _accepts(p, _cloud_inertia(m, pts + r)[i, j])
        n_ok += 1
    assert n_ok > 50


def test_composite_cm_drill_vs_point_masses():
    from gnclab.content.m02 import g_composite_cm
    for p in _each(g_composite_cm):
        (m1, I1), (m2, I2) = [map(float, x) for x in re.findall(
            r"(\d+) kg, I22 about its own CM = (\d+)", p.prompt)]
        d = float(re.search(r"(\d+) m apart", p.prompt).group(1))
        # each part: two half masses at +-s on axis 3 give I22 = m s^2 about its own CM
        s1, s2 = np.sqrt(I1 / m1), np.sqrt(I2 / m2)
        pts = np.array([[0, 0, s1], [0, 0, -s1], [d, 0, s2], [d, 0, -s2]])
        m = np.array([m1, m1, m2, m2]) / 2
        cm = m @ pts / m.sum()
        assert _accepts(p, _cloud_inertia(m, pts, cm)[1, 1])


def test_rotate_inertia_drill_vs_scipy():
    from gnclab.content.m02 import g_rotate_inertia
    for p in _each(g_rotate_inertia):
        Id = _bracket(p.prompt, "diag")
        ang = _nums(p.prompt.split("rotated by")[1])[0]
        i, j = [int(x) - 1 for x in re.findall(r"row (\d), column (\d)", p.prompt)[0]]
        A_BN = Rot.from_euler("z", ang, degrees=True).as_matrix().T
        assert _accepts(p, (A_BN @ np.diag(Id) @ A_BN.T)[i, j])


def test_principal_moment_drill_vs_closed_form():
    from gnclab.content.m02 import g_principal_moment
    for p in _each(g_principal_moment):
        a, c, _, _, b = _nums(p.prompt)[:5]
        mid, rad = (a + b) / 2, np.hypot((a - b) / 2, c)
        assert _accepts(p, mid + rad if "larger" in p.prompt else mid - rad)


def test_triangle_drill_vs_flat_plate():
    from gnclab.content.m02 import g_triangle
    rng = np.random.default_rng(1)
    for p in _each(g_triangle, n=50):
        a, b = _nums(p.prompt)[:2]
        # a flat plate in the 1-2 plane reaches the bound ...
        m, pts = np.ones(2), np.array([[np.sqrt(b), 0, 0], [0, np.sqrt(a), 0]])
        I = _cloud_inertia(m, pts)
        assert np.allclose([I[0, 0], I[1, 1]], [a, b])
        assert _accepts(p, I[2, 2])
        # ... and no body with mass off the plane exceeds it
        for _ in range(20):
            pts = rng.normal(size=(5, 3))
            I = np.linalg.eigvalsh(_cloud_inertia(np.ones(5), pts))
            assert I[2] <= I[0] + I[1] + 1e-12


def test_energy_drill_vs_point_masses():
    from gnclab.content.m02 import g_energy
    n_ok = 0
    for p in _each(g_energy, n=200):
        Id = _bracket(p.prompt, "diag")
        w = _bracket(p.prompt, "omega =")
        if not (Id.max() < Id.sum() - Id.max()):
            continue
        m, pts = _dumbbell_cloud(Id)
        vel = np.cross(w, pts)
        if "kinetic energy" in p.prompt:
            ref = 0.5 * np.sum(m * np.sum(vel ** 2, axis=1))
        else:
            ref = np.linalg.norm(np.sum(m[:, None] * np.cross(pts, vel), axis=0))
        assert _accepts(p, ref)
        n_ok += 1
    assert n_ok > 50


def test_dissipation_axis_drill_vs_minimum_energy():
    from gnclab.content.m02 import g_dissipation_axis
    for p in _each(g_dissipation_axis, n=50):
        Id = _bracket(p.prompt, "diag")
        H = 10.0
        energies = [0.5 * (H / I) ** 2 * I for I in Id]     # spin about each axis, same |H|
        assert _accepts(p, np.argmin(energies) + 1)


def test_nutation_period_drill_vs_simulation():
    from gnclab.content.m02 import g_nutation_period
    for p in _each(g_nutation_period, n=5, seed=6):
        It = _nums(p.prompt.split("It = ")[1])[0]
        Ia = _nums(p.prompt.split("Ia = ")[1])[0]
        w3 = _nums(p.prompt.split("omega3 = ")[1])[0]
        sol = _sim(It, Ia, np.array([0.1, 0.0, w3]), 10.0)
        rate = np.polyfit(sol.t, np.unwrap(np.arctan2(sol.y[5], sol.y[4])), 1)[0]
        assert _accepts(p, 2 * np.pi / abs(rate))


def test_gyro_stiffness_drill_vs_momentum_change():
    from gnclab.content.m02 import g_gyro_stiffness
    dt = 1e-3
    for p in _each(g_gyro_stiffness):
        Ia = _nums(p.prompt.split("Ia = ")[1])[0]
        rpm = _nums(p.prompt.split("spins at ")[1])[0]
        tau = _nums(p.prompt.split("torque of ")[1])[0]
        H0 = np.array([0, 0, Ia * rpm / 60 * 2 * np.pi])
        H1 = H0 + np.array([tau, 0, 0]) * dt             # dH/dt = tau
        turn = np.arctan2(np.linalg.norm(np.cross(H0, H1)), H0 @ H1)
        assert _accepts(p, np.degrees(turn / dt))


def test_richardson_drill_vs_solved_error_model():
    from gnclab.content.m02 import g_richardson
    for p in _each(g_richardson):
        order, xc, xf = _nums(p.prompt)[:3]
        # x_h = x + C h^p and x_h/2 = x + C (h/2)^p with h = 1: solve for x and C
        x, C = np.linalg.solve([[1, 1], [1, 0.5 ** order]], [xc, xf])
        assert _accepts(p, abs(xf - x))


def test_gg_pitch_drill_vs_point_masses():
    from gnclab.content.m02 import g_gg_pitch
    for p in _each(g_gg_pitch, n=60):
        alt, R_E, I1, I3, th = [_nums(p.prompt.split(k)[1])[0] for k in
                                ("at ", "R_E = ", "I1 = ", "I3 = ", "tilted by ")]
        I2 = max(I1, I3)                                 # any valid I2: it does not enter
        m, pts = _dumbbell_cloud(np.array([I1, I2, I3]))
        n_B = np.array([np.sin(np.radians(th)), 0, np.cos(np.radians(th))])
        tau = _cloud_torque(m, pts, (R_E + alt) * 1e3 * n_B)
        assert _accepts(p, np.linalg.norm(tau) * 1e6)
