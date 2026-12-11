"""Self-tests of Module 5 content (not of your workspace code).

SPOILER WARNING: these tests check drill answers and derivation targets
against independent references.
"""

import importlib
import re

import numpy as np
import pytest
import scipy.linalg as sla
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar

from gnclab import content

derive = importlib.import_module("gnclab.derive")
M05 = content.module("m05")
C = importlib.import_module("gnclab.content.m05")


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _after(text, key):
    m = re.search(re.escape(key) + r"\s*=\s*([-+]?\d+\.?\d*)", text)
    assert m, (key, text)
    return float(m.group(1))


def _matrix(text):
    rows = re.findall(r"\[([-+0-9., ]+)\]", text)
    return [np.array([float(x) for x in r.split(",")]) for r in rows]


# ---- drills -------------------------------------------------------------------

@pytest.mark.parametrize("cid", list(M05.concepts))
def test_generators_produce_valid_problems(cid):
    rng = np.random.default_rng(1)
    for gen in M05.concepts[cid].generators:
        for _ in range(200):
            p = gen(rng)
            assert p.prompt and p.why
            assert np.all(np.isfinite(np.atleast_1d(p.answer)))


def test_lin_var_monte_carlo():
    rng = np.random.default_rng(2)
    for _ in range(5):
        p = C.g_lin_var(rng)
        s1, s2, rho = _after(p.prompt, "s1"), _after(p.prompt, "s2"), _after(p.prompt, "rho")
        a, b = [float(x) for x in re.findall(r"y = ([-+]?\d+)\*x1 \+ ([-+]?\d+)\*x2", p.prompt)[0]]
        P = np.array([[s1 ** 2, rho * s1 * s2], [rho * s1 * s2, s2 ** 2]])
        X = rng.multivariate_normal([0, 0], P, 400_000)
        assert np.isclose(np.var(a * X[:, 0] + b * X[:, 1]), p.answer, rtol=0.02)


def test_chol_entry_matches_scipy():
    rng = np.random.default_rng(3)
    for _ in range(50):
        p = C.g_chol_entry(rng)
        P = np.array(_matrix(p.prompt)[:2])
        L = sla.cholesky(P, lower=True)
        ref = L[1, 0] if "L21" in p.prompt.splitlines()[-1] else L[1, 1]
        assert np.isclose(p.answer, ref)


def test_fuse_two_matches_lstsq():
    rng = np.random.default_rng(4)
    for _ in range(50):
        p = C.g_fuse_two(rng)
        y1, s1, y2, s2 = [float(x) for x in re.findall(
            r"y1 = ([-\d.]+) \(sigma ([\d.]+)\), y2 = ([-\d.]+) \(sigma ([\d.]+)\)", p.prompt)[0]]
        A = np.array([[1 / s1], [1 / s2]])
        x, *_ = sla.lstsq(A, np.array([y1 / s1, y2 / s2]))
        assert np.isclose(p.answer, x[0])


def test_scalar_update_matches_information_form():
    rng = np.random.default_rng(5)
    for _ in range(50):
        p = C.g_scalar_update(rng)
        x, var, z, r = (_after(p.prompt, "x_hat"), _after(p.prompt, "variance p"),
                        _after(p.prompt, "z"), _after(p.prompt, "variance r"))
        info = 1 / var + 1 / r
        assert np.allclose(p.answer, [(x / var + z / r) / info, 1 / info])


def test_scalar_gain_minimises_variance():
    rng = np.random.default_rng(6)
    for _ in range(30):
        p = C.g_scalar_gain(rng)
        pv, h, r = _after(p.prompt, "p"), _after(p.prompt, "h"), _after(p.prompt, "r")
        res = minimize_scalar(lambda k: (1 - k * h) ** 2 * pv + k * k * r, bounds=(-5, 5),
                              method="bounded", options={"xatol": 1e-10})
        assert np.isclose(p.answer, res.x, atol=1e-6)


def _lyap(A, GQG, dt):
    n = A.shape[0]
    sol = solve_ivp(lambda _, y: (A @ y.reshape(n, n) + y.reshape(n, n) @ A.T + GQG).ravel(),
                    (0, dt), np.zeros(n * n), rtol=1e-12, atol=1e-14)
    return sol.y[:, -1].reshape(n, n)


def test_cv_qd_matches_ode():
    rng = np.random.default_rng(7)
    A = np.array([[0.0, 1.0], [0.0, 0.0]])
    for _ in range(20):
        p = C.g_cv_qd(rng)
        q = _after(p.prompt, "q")
        dt = _after(p.prompt, "dt")
        i, j = [int(x) - 1 for x in re.findall(r"element \((\d),(\d)\)", p.prompt)[0]]
        Q = _lyap(A, np.array([[0, 0], [0, q]]), dt)
        assert np.isclose(p.answer, Q[i, j], rtol=1e-8)


def test_gauss_markov_matches_ode():
    rng = np.random.default_rng(8)
    for _ in range(20):
        p = C.g_gm(rng)
        tau, sigma, dt = _after(p.prompt, "tau"), _after(p.prompt, "sigma"), _after(p.prompt, "dt")
        qd = _lyap(np.array([[-1 / tau]]), np.array([[2 * sigma ** 2 / tau]]), dt)[0, 0]
        assert np.allclose(p.answer, [np.exp(-dt / tau), qd], rtol=1e-7)


def test_zoh_scalar_matches_scipy():
    from scipy.signal import cont2discrete
    rng = np.random.default_rng(9)
    for _ in range(20):
        p = C.g_zoh_scalar(rng)
        a, b, dt = _after(p.prompt, "a"), _after(p.prompt, "b"), _after(p.prompt, "dt")
        Ad, Bd, *_ = cont2discrete((np.array([[a]]), np.array([[b]]), np.eye(1), np.zeros((1, 1))), dt, method="zoh")
        assert np.allclose(p.answer, [Ad[0, 0], Bd[0, 0]])


def test_nees_2d_matches_cholesky():
    rng = np.random.default_rng(10)
    for _ in range(30):
        p = C.g_nees_2d(rng)
        rows = _matrix(p.prompt)
        e, P = rows[0], np.array(rows[1:3])
        w = sla.solve_triangular(sla.cholesky(P, lower=True), e, lower=True)
        assert np.isclose(p.answer, w @ w)


def test_riccati_matches_dare():
    rng = np.random.default_rng(11)
    for _ in range(30):
        p = C.g_riccati(rng)
        q, r = _after(p.prompt, "q"), _after(p.prompt, "r")
        Pm = sla.solve_discrete_are(np.eye(1), np.eye(1), np.array([[q]]), np.array([[r]]))[0, 0]
        ref = Pm if "PRIOR" in p.prompt else Pm / (Pm + r)
        assert np.isclose(p.answer, ref, rtol=1e-9)


def test_obs_rank_cases_match_matrices():
    dt = 1.0
    F1 = np.array([[1.0, dt], [0.0, 1.0]])
    F2 = np.kron(F1, np.eye(2))
    Fa = np.array([[1.0, dt, dt * dt / 2], [0.0, 1.0, dt], [0.0, 0.0, 1.0]])
    mats = [
        (F1, [[1, 0]]), (F1, [[0, 1]]), (F2, [[1, 0, 0, 0]]), (F2, [[1, 0, 0, 0], [0, 1, 0, 0]]),
        (np.array([[1.0, -dt], [0.0, 1.0]]), [[1, 0]]), (np.eye(2), [[1, 1]]),
        (Fa, [[1, 0, 0]]), (Fa, [[0, 0, 1]]),
    ]
    import control
    assert len(mats) == len(C._OBS_CASES)
    for (F, H), (_, rank) in zip(mats, C._OBS_CASES):
        assert np.linalg.matrix_rank(control.obsv(F, np.array(H, dtype=float))) == rank


def test_rts_scalar_matches_batch():
    """One backward RTS step equals the conditional variance from a joint Gaussian."""
    rng = np.random.default_rng(12)
    for _ in range(30):
        p = C.g_rts_scalar(rng)
        f, q = _after(p.prompt, "F"), _after(p.prompt, "Q")
        pk = float(re.findall(r"Filtered variance at k: (\d+\.?\d*)", p.prompt)[0])
        psn = float(re.findall(r"Smoothed variance at k\+1: (\d+\.?\d*)", p.prompt)[0])
        # joint of (x_k, x_k+1) given data to k: [[pk, f pk], [f pk, f^2 pk + q]]
        Pj = np.array([[pk, f * pk], [f * pk, f * f * pk + q]])
        G = Pj[0, 1] / Pj[1, 1]
        cond = Pj[0, 0] - G * Pj[0, 1]
        assert np.isclose(p.answer, cond + G * G * psn)


# ---- derivation targets against independent references ------------------------

def _target(did):
    item = content.derivation(did)
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}), "numpy")
    return item, f


def _check(did, ref, n=30, seed=3, rtol=1e-9):
    item, f = _target(did)
    rng = np.random.default_rng(seed)
    for _ in range(n):
        pt = item.sampler(rng)
        assert np.isclose(f(*[pt[s] for s in item.symbols]), ref(pt), rtol=rtol, atol=1e-12), did


def test_D1_linear_variance():
    def ref(p):
        P = np.array([[p["s1"] ** 2, p["rho"] * p["s1"] * p["s2"]],
                      [p["rho"] * p["s1"] * p["s2"], p["s2"] ** 2]])
        c = np.array([p["a"], p["b"]])
        return c @ P @ c
    _check("m05.D1", ref)


def test_D2_fusion():
    def ref(p):
        A = np.array([[1 / np.sqrt(p["r1"])], [1 / np.sqrt(p["r2"])]])
        y = np.array([p["y1"] / np.sqrt(p["r1"]), p["y2"] / np.sqrt(p["r2"])])
        return sla.lstsq(A, y)[0][0]
    _check("m05.D2", ref)


def test_D3_optimal_gain():
    def ref(p):
        res = minimize_scalar(lambda k: (1 - k * p["h"]) ** 2 * p["p"] + k * k * p["r"],
                              bounds=(-20, 20), method="bounded", options={"xatol": 1e-12})
        return res.x
    _check("m05.D3", ref, rtol=1e-6)


def test_D4_any_gain_monte_carlo():
    def ref(p):
        T = np.array([[1 - p["k"] * p["h"], -p["k"]]])
        return (T @ np.diag([p["p"], p["r"]]) @ T.T)[0, 0]
    _check("m05.D4", ref)
    # and one Monte Carlo point
    rng = np.random.default_rng(0)
    e, v = rng.normal(0, np.sqrt(2.0), 1_000_000), rng.normal(0, np.sqrt(0.5), 1_000_000)
    k, h = 0.3, 1.5
    _, f = _target("m05.D4")
    assert np.isclose(np.var(e - k * (h * e + v)), f(2.0, 0.5, h, k), rtol=0.01)


def test_D5_cv_position_variance():
    A = np.array([[0.0, 1.0], [0.0, 0.0]])
    _check("m05.D5", lambda p: _lyap(A, np.array([[0, 0], [0, p["q"]]]), p["dt"])[0, 0],
           n=10, rtol=1e-7)


def test_D6_gauss_markov():
    _check("m05.D6", lambda p: _lyap(np.array([[-1 / p["tau"]]]), np.array([[p["qc"]]]),
                                     p["dt"])[0, 0], n=10, rtol=1e-7)


def test_D7_steady_state():
    _check("m05.D7", lambda p: sla.solve_discrete_are(
        np.eye(1), np.eye(1), np.array([[p["q"]]]), np.array([[p["r"]]]))[0, 0], rtol=1e-7)


def test_derive_accepts_equivalent_forms_and_rejects_wrong():
    assert derive.is_correct("m05.D2", "y1 + r1*(y2 - y1)/(r1 + r2)")
    assert derive.is_correct("m05.D6", "qc*tau*(1 - exp(-dt/tau)**2)/2")
    assert not derive.is_correct("m05.D5", "q*dt**4/4")
    assert not derive.is_correct("m05.D6", "qc*dt")
    assert not derive.is_correct("m05.D7", "(q - sqrt(q**2 + 4*q*r))/2")


# ---- content integrity -----------------------------------------------------------

def test_files_exist_and_ids_are_consistent():
    from gnclab.paths import repo_root
    root = repo_root()
    for lesson in M05.lessons:
        assert lesson.id.startswith("m05.L")
        assert (root / lesson.grader).exists(), lesson.grader
        assert (root / lesson.notebook).with_suffix(".md").exists(), lesson.notebook
        for c in lesson.concepts:
            assert c in M05.concepts
    for d in M05.derivations.values():
        assert d.lesson in {lesson.id for lesson in M05.lessons}
    assert (root / M05.project).exists()
    assert (root / M05.hardware).exists()
    assert (root / M05.extra["workspace"]).exists()
    assert 6 <= len(M05.derivations) <= 8
    assert 10 <= len(M05.interview) <= 12
    assert all(len(q.key_points) >= 3 for q in M05.interview)


def test_lessons_mention_their_derivations():
    from gnclab.paths import repo_root
    for d in M05.derivations.values():
        lesson = next(item for item in M05.lessons if item.id == d.lesson)
        text = (repo_root() / lesson.notebook).with_suffix(".md").read_text()
        assert f'derive("{d.id}"' in text, d.id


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


def _nums(text):
    return [float(x) for x in re.findall(r"[-+]?\d+\.?\d*(?:e[-+]?\d+)?", text)]


def _ij(prompt):
    return [int(x) - 1 for x in re.findall(r"element \((\d),(\d)\)", prompt)[0]]


def test_transform_elem_drill_vs_eigen_sum():
    from gnclab.content.m05 import g_transform_elem
    for p in _each(g_transform_elem):
        rows = _matrix(p.prompt)
        P, A = np.array(rows[:2]), np.array(rows[2:4])
        lam, U = np.linalg.eigh(P)
        cov = sum(l * np.outer(A @ u, A @ u) for l, u in zip(lam, U.T))
        i, j = _ij(p.prompt)
        assert _accepts(p, cov[i, j])


def test_sample_drill_vs_triangular_solve():
    from gnclab.content.m05 import g_sample
    for p in _each(g_sample):
        m = np.array(_nums(p.prompt.split("m = ")[1].split("]")[0]))
        L = np.array(_matrix(p.prompt.split("L =")[1])[:2])
        z = np.array(_nums(p.prompt.split("z = ")[1].split("]")[0]))
        x = np.array(p.answer)
        assert np.allclose(sla.solve_triangular(L, x - m, lower=True), z, atol=1e-9)
        assert _accepts(p, x)


def test_mean_std_drill_vs_weight_vector():
    from gnclab.content.m05 import g_mean_std
    for p in _each(g_mean_std):
        n, s = _nums(p.prompt)[:2]
        w = np.full(int(n), 1 / n)
        assert _accepts(p, np.sqrt(w @ (s ** 2 * np.eye(int(n))) @ w))


def test_line_slope_var_drill_vs_closed_form():
    from gnclab.content.m05 import g_line_slope_var
    for p in _each(g_line_slope_var):
        t = np.array(_nums(p.prompt.split("t = [")[1].split("]")[0]))
        s = _nums(p.prompt.split("deviation")[1])[0]
        assert _accepts(p, s ** 2 / np.sum((t - t.mean()) ** 2))


def test_cond_square_drill_vs_exact_eigenvalues():
    from gnclab.content.m05 import g_cond_square
    U = sp.Matrix([[3, -4], [4, 3]]) / 5                 # exact rotation (3-4-5)
    for p in _each(g_cond_square, n=20):
        k = int(re.search(r"1e(\d)", p.prompt).group(1))
        H = U * sp.diag(1, sp.Rational(1, 10 ** k)) * U.T
        assert sp.Abs(sp.log(max(H.singular_values()) / min(H.singular_values()), 10) - k) == 0
        ev = list((H.T * H).eigenvals())
        assert _accepts(p, float(sp.log(max(ev) / min(ev), 10)))


def test_cv_predict_drill_vs_scalar_algebra():
    from gnclab.content.m05 import g_cv_predict
    for p in _each(g_cv_predict):
        dt = _nums(p.prompt.split("with dt = ")[1])[0]
        (p11, p12), (_, p22) = _matrix(p.prompt.split("P =")[1])[:2]
        # position' = position + dt velocity, velocity' = velocity
        ref = {(0, 0): p11 + 2 * dt * p12 + dt * dt * p22, (0, 1): p12 + dt * p22}
        assert _accepts(p, ref[tuple(_ij(p.prompt))])


def test_joseph_scalar_drill_vs_error_propagation():
    from gnclab.content.m05 import g_joseph_scalar
    for p in _each(g_joseph_scalar):
        pp, r, k = [_after(p.prompt, key) for key in ("variance p", "r", "k")]
        # posterior error = (1 - k) * prior error - k * measurement noise (independent)
        a = np.array([1 - k, -k])
        assert _accepts(p, a @ np.diag([pp, r]) @ a)


def test_random_constant_drill_vs_recursive_filter():
    from gnclab.content.m05 import g_random_constant
    for p in _each(g_random_constant):
        P, r = _after(p.prompt, "P0"), _after(p.prompt, "R")
        n = int(_nums(p.prompt.split("after ")[1])[0])
        for _ in range(n):
            K = P / (P + r)
            P = (1 - K) * P
        assert _accepts(p, P)


def test_gm_qc_drill_vs_lyapunov():
    from scipy.optimize import brentq
    from gnclab.content.m05 import g_gm_qc
    for p in _each(g_gm_qc):
        tau = _after(p.prompt, "tau")
        sigma = _nums(p.prompt.split("of x is")[1])[0]

        def stationary_var(q):
            return sla.solve_continuous_lyapunov(np.array([[-1 / tau]]), -np.array([[q]]))[0, 0]

        assert _accepts(p, brentq(lambda q: stationary_var(q) - sigma ** 2, 1e-12, 1e6, xtol=1e-14))


def test_arw_drill_vs_random_walk_growth():
    from scipy.optimize import brentq
    from gnclab.content.m05 import g_arw
    for p in _each(g_arw):
        N = _nums(p.prompt.split("N = ")[1])[0]
        f = _nums(p.prompt.split("at ")[1])[0]
        T = 3600.0                                       # after 1 h, the angle std is N deg

        def angle_std(sig):                              # sum of T*f samples, each sig/f deg
            return np.sqrt(T * f) * sig / f

        assert _accepts(p, brentq(lambda s: angle_std(s) - N, 1e-9, 1e3, xtol=1e-14))


def test_rrw_drill_vs_summed_steps():
    from gnclab.content.m05 import g_rrw
    for p in _each(g_rrw):
        K = _nums(p.prompt.split("K = ")[1])[0]
        T = _nums(p.prompt.split("after ")[1])[0]
        dt = 1 / 3600                                    # 1 s steps, in hours
        steps = int(round(T / dt))
        assert _accepts(p, np.sqrt(steps * K ** 2 * dt))


def test_nees_dof_drill_vs_chi2():
    from scipy import stats
    from gnclab.content.m05 import g_nees_dof
    for p in _each(g_nees_dof):
        n, runs = [int(x) for x in _nums(p.prompt)[:2]]
        if "SUM" in p.prompt:
            ref = sum(stats.chi2(n).mean() for _ in range(runs))   # dof of a chi2 = its mean
        else:
            ref = stats.chi2(n * runs).mean() / runs
        assert _accepts(p, ref)


_OBS_MODELS = {
    "1-D constant velocity [p, v]; you measure p.": ([[0, 1], [0, 0]], [[1, 0]]),
    "1-D constant velocity [p, v]; you measure v only.": ([[0, 1], [0, 0]], [[0, 1]]),
    "2-D constant velocity [x, y, vx, vy]; you measure x only.":
        ([[0, 0, 1, 0], [0, 0, 0, 1], [0] * 4, [0] * 4], [[1, 0, 0, 0]]),
    "2-D constant velocity [x, y, vx, vy]; you measure x and y.":
        ([[0, 0, 1, 0], [0, 0, 0, 1], [0] * 4, [0] * 4], [[1, 0, 0, 0], [0, 1, 0, 0]]),
    "Angle and gyro bias [theta, b], dtheta/dt = w_meas - b; you measure theta.":
        ([[0, -1], [0, 0]], [[1, 0]]),
    "Two constants [a, b]; you measure only their sum a + b.": ([[0, 0], [0, 0]], [[1, 1]]),
    "1-D constant acceleration [p, v, a]; you measure p.":
        ([[0, 1, 0], [0, 0, 1], [0, 0, 0]], [[1, 0, 0]]),
    "1-D constant acceleration [p, v, a]; you measure a only.":
        ([[0, 1, 0], [0, 0, 1], [0, 0, 0]], [[0, 0, 1]]),
}


def test_obs_rank_drill_vs_observability_matrix():
    from gnclab.content.m05 import g_obs_rank
    seen = set()
    for p in _each(g_obs_rank):
        text = p.prompt.splitlines()[0]
        A, C = [np.array(x, dtype=float) for x in _OBS_MODELS[text]]
        O = np.vstack([C @ np.linalg.matrix_power(A, k) for k in range(A.shape[0])])
        assert _accepts(p, np.linalg.matrix_rank(O))
        seen.add(text)
    assert seen == set(_OBS_MODELS)
