"""Self-tests of Module 6 content (not of your workspace code).

SPOILER WARNING: these tests check drill answers and derivation targets
against independent references (scipy, finite differences, Van Loan,
Monte Carlo).
"""

import importlib
import inspect
import re

import numpy as np
import pytest
import sympy as sp
from scipy.integrate import quad
from scipy.linalg import expm
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot

from gnclab import content
from gnclab.paths import repo_root

derive = importlib.import_module("gnclab.derive")
m06 = importlib.import_module("gnclab.content.m06")
M06 = content.module("m06")


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _nums(text):
    return [float(x) for x in re.findall(r"[-+]?\d+\.?\d*(?:e[-+]?\d+)?", text)]


def _vec_after(text, key):
    return np.array(_nums(text.split(key, 1)[1].split("]", 1)[0]))


def _A_q(q):
    return Rot.from_quat(q).as_matrix().T


# ---- drills ------------------------------------------------------------------

@pytest.mark.parametrize("cid", list(M06.concepts))
def test_generators_produce_valid_problems(cid):
    rng = np.random.default_rng(1)
    for gen in M06.concepts[cid].generators:
        for _ in range(200):
            p = gen(rng)
            assert p.prompt and p.why
            a = np.atleast_1d(p.answer)
            assert np.all(np.isfinite(a))
            assert np.all(np.asarray(p.atol) >= 0) and p.rtol >= 0
            assert np.any(np.asarray(p.atol) > 0) or p.rtol > 0


def test_bearing_row_against_finite_differences():
    rng = np.random.default_rng(2)
    for _ in range(100):
        p = m06.g_bearing_row(rng)
        s, tgt = _vec_after(p.prompt, "s = ["), _vec_after(p.prompt, "p = [")
        h = 1e-6
        fd = [(np.arctan2(*(tgt + h * e - s)[::-1]) - np.arctan2(*(tgt - h * e - s)[::-1])) / (2 * h)
              for e in np.eye(2)]
        assert np.allclose(p.answer, 1000 * np.array(fd), rtol=1e-6)


def test_range_row_against_finite_differences():
    rng = np.random.default_rng(3)
    for _ in range(100):
        p = m06.g_range_row(rng)
        s, tgt = _vec_after(p.prompt, "s = ["), _vec_after(p.prompt, "p = [")
        h = 1e-6
        fd = [(np.linalg.norm(tgt + h * e - s) - np.linalg.norm(tgt - h * e - s)) / (2 * h)
              for e in np.eye(2)]
        assert np.allclose(p.answer, fd, rtol=1e-6)


def _gauss_expect(fn, s):
    return quad(lambda t: fn(t) * np.exp(-t ** 2 / (2 * s ** 2)) / np.sqrt(2 * np.pi * s ** 2),
                -12 * s, 12 * s)[0]


def _polar_inputs(text):
    r = float(re.search(r"r = (\d+) m", text).group(1))
    sd = float(re.search(r"N\(0, \((\d+) deg\)", text).group(1))
    return r, sd


def test_polar_drills_against_quadrature():
    rng = np.random.default_rng(4)
    for _ in range(50):
        p = m06.g_polar_mean_bias(rng)
        r, sd = _polar_inputs(p.prompt)
        s = np.radians(sd)
        assert np.isclose(p.answer, r * _gauss_expect(np.cos, s) - r, rtol=1e-8)
        p = m06.g_polar_y_std(rng)
        r, sd = _polar_inputs(p.prompt)
        s = np.radians(sd)
        true = r * np.sqrt(_gauss_expect(lambda t: np.sin(t) ** 2, s))
        assert np.isclose(p.answer, true if "TRUE" in p.prompt else r * s, rtol=1e-8)


def _van_loan(F, GQG, dt):
    n = len(F)
    E = expm(np.block([[-F, GQG], [np.zeros((n, n)), F.T]]) * dt)
    Phi = E[n:, n:].T
    return Phi, Phi @ E[:n, n:]


def test_cv_q_against_van_loan():
    rng = np.random.default_rng(5)
    for _ in range(60):
        p = m06.g_cv_q(rng)
        q = float(re.search(r"q = ([\d.]+) m", p.prompt).group(1))
        dt = float(re.search(r"dt = ([\d.]+) s", p.prompt).group(1))
        _, Qd = _van_loan(np.array([[0.0, 1.0], [0.0, 0.0]]), np.diag([0.0, q]), dt)
        idx = {"Q[px, px]": (0, 0), "Q[px, vx]": (0, 1), "Q[vx, vx]": (1, 1)}
        key = re.search(r"Q\[\w+, \w+\]", p.prompt).group(0)
        assert np.isclose(p.answer, Qd[idx[key]], rtol=1e-9)


def test_scalar_update_against_information_form():
    rng = np.random.default_rng(6)
    for _ in range(100):
        p = m06.g_scalar_update(rng)
        xp, sp_, z, sm = [_nums(p.prompt)[i] for i in (0, 1, 3, 4)]
        P = 1 / (1 / sp_ ** 2 + 1 / sm ** 2)
        x = P * (xp / sp_ ** 2 + z / sm ** 2)
        assert np.isclose(p.answer, x if "estimate" in p.prompt else np.sqrt(P), atol=1e-9)


def test_accel_reading_against_scipy():
    rng = np.random.default_rng(7)
    for _ in range(100):
        p = m06.g_accel_reading(rng)
        pitch, roll = re.findall(r"pitch (-?\d+) deg, roll (-?\d+) deg", p.prompt)[0]
        A = Rot.from_euler("ZYX", [rng.uniform(-180, 180), float(pitch), float(roll)],
                           degrees=True).as_matrix().T
        assert np.allclose(p.answer, A @ (np.zeros(3) - [0, 0, 9.81]), atol=1e-9)


def test_accel_tilt_against_least_squares():
    rng = np.random.default_rng(8)
    for _ in range(60):
        p = m06.g_accel_tilt(rng)
        f = _vec_after(p.prompt, "f_B = [")

        def res(x):
            A = Rot.from_euler("ZYX", [0.0, x[0], x[1]], degrees=True).as_matrix().T
            return -A @ [0, 0, 9.81] - f
        sol = least_squares(res, [0.0, 0.0], bounds=([-89, -179], [89, 179]))
        ref = sol.x[1] if "roll" in p.prompt else sol.x[0]
        assert abs(p.answer - ref) < 1e-3


def test_K_parts_against_quadratic_form():
    rng = np.random.default_rng(9)
    for _ in range(50):
        p = m06.g_K_parts(rng)
        B = np.array(_nums(p.prompt.split("r_i^T:", 1)[1].split("Give")[0])).reshape(3, 3)
        if "vector z" in p.prompt:
            K = np.zeros((4, 4))
            K[:3, :3] = B + B.T - np.trace(B) * np.eye(3)
            K[:3, 3] = K[3, :3] = p.answer
            K[3, 3] = np.trace(B)
            for q in rng.normal(size=(10, 4)):
                q /= np.linalg.norm(q)
                assert np.isclose(q @ K @ q, np.trace(_A_q(q) @ B.T), atol=1e-12)
        else:
            assert np.isclose(p.answer, np.trace(B))


def test_wahba_loss_identity():
    rng = np.random.default_rng(10)
    for _ in range(50):
        w = rng.uniform(0.1, 1, 3)
        r = rng.normal(size=(3, 3))
        r /= np.linalg.norm(r, axis=1, keepdims=True)
        A = _A_q(Rot.random(random_state=rng).as_quat())
        b = r @ A.T + 0.01 * rng.normal(size=(3, 3))
        b /= np.linalg.norm(b, axis=1, keepdims=True)
        R, _ = Rot.align_vectors(b, r, weights=w)
        loss = 0.5 * np.sum(w * np.sum((b - r @ R.as_matrix().T) ** 2, axis=1))
        B = (w[:, None] * b).T @ r
        assert np.isclose(loss, w.sum() - np.trace(R.as_matrix() @ B.T), atol=1e-12)


def _mc_two_vectors(s1, s2, n=4000, seed=0):
    rng = np.random.default_rng(seed)
    r = np.eye(3)[:2]
    errs = []
    for _ in range(n):
        b = r + np.array([s1, s2])[:, None] * rng.normal(size=(2, 3))
        b /= np.linalg.norm(b, axis=1, keepdims=True)
        R, _ = Rot.align_vectors(b, r, weights=[1 / s1 ** 2, 1 / s2 ** 2])
        errs.append(R.inv().as_rotvec())
    return np.var(errs, axis=0)


def test_two_vector_drill_against_monte_carlo():
    var = _mc_two_vectors(0.002, 0.006)
    s1, s2 = 0.002, 0.006
    assert np.allclose(np.sqrt(var), [s2, s1, s1 * s2 / np.hypot(s1, s2)], rtol=0.06)
    rng = np.random.default_rng(11)
    for _ in range(50):
        p = m06.g_two_vectors(rng)
        assert p.answer > 0


def test_1axis_prop_against_van_loan():
    rng = np.random.default_rng(12)
    for _ in range(60):
        p = m06.g_1axis_prop(rng)
        pt, pb, ptb, dt, sv, su = [float(re.search(k + r" = (-?[\d.]+)", p.prompt).group(1))
                                   for k in ("P_theta", "P_beta", "P_theta_beta", "dt",
                                             "sigma_v", "sigma_u")]
        Phi, Qd = _van_loan(np.array([[0.0, -1.0], [0.0, 0.0]]), np.diag([sv ** 2, su ** 2]), dt)
        P = Phi @ np.array([[pt, ptb], [ptb, pb]]) @ Phi.T + Qd
        assert np.isclose(p.answer, P[0, 0], rtol=1e-9)


def test_bias_cross_against_van_loan():
    rng = np.random.default_rng(13)
    for _ in range(30):
        p = m06.g_bias_cross(rng)
        pb = float(re.search(r"P_beta = ([\d.]+)", p.prompt).group(1))
        dt = float(re.search(r"dt = ([\d.]+) s", p.prompt).group(1))
        Phi, _ = _van_loan(np.array([[0.0, -1.0], [0.0, 0.0]]), np.zeros((2, 2)), dt)
        P = Phi @ np.diag([0.0, pb]) @ Phi.T
        assert np.isclose(p.answer, P[0, 1])


def test_meas_jacobian_drill_against_finite_differences():
    rng = np.random.default_rng(14)
    for _ in range(50):
        p = m06.g_meas_jacobian(rng)
        bh = _vec_after(p.prompt, "r = [")
        row = int(re.search(r"Give row (\d)", p.prompt).group(1)) - 1
        h = 1e-6
        # b(dtheta) = A(dq) bh with A(dq) passive = Rot.from_rotvec(dtheta).as_matrix().T
        J = np.column_stack([(Rot.from_rotvec(h * e).as_matrix().T @ bh -
                              Rot.from_rotvec(-h * e).as_matrix().T @ bh) / (2 * h)
                             for e in np.eye(3)])
        assert np.allclose(p.answer, J[row], atol=1e-8)


def test_reset_dq_close_to_exact_rotation():
    rng = np.random.default_rng(15)
    for _ in range(50):
        p = m06.g_reset_dq(rng)
        dth = _vec_after(p.prompt, "dtheta = [")
        assert np.allclose(p.answer, Rot.from_rotvec(dth).as_quat(), atol=2e-3)
        assert np.isclose(np.linalg.norm(p.answer), 1.0)


def test_nees_drills():
    rng = np.random.default_rng(16)
    for _ in range(30):
        p = m06.g_nees_bounds(rng)
        M = int(_nums(p.prompt)[0])
        n = int(re.search(r"a (\d+)-state", p.prompt).group(1))
        sims = np.random.default_rng(0).chisquare(n * M, 200000) / M
        assert np.allclose(p.answer, np.quantile(sims, [0.025, 0.975]), rtol=5e-3)


def _ut_ref(fn, mu, var, a, b, k):
    """Direct scalar unscented transform (independent code)."""
    lam = a ** 2 * (1 + k) - 1
    c = np.sqrt((1 + lam) * var)
    X = np.array([mu, mu + c, mu - c])
    Wm = np.array([lam / (1 + lam), 0.5 / (1 + lam), 0.5 / (1 + lam)])
    Wc = Wm + np.array([1 - a ** 2 + b, 0, 0])
    Y = fn(X)
    ym = Wm @ Y
    return ym, Wc @ (Y - ym) ** 2


def test_ut_drills_against_direct_transform():
    rng = np.random.default_rng(17)
    for _ in range(100):
        p = m06.g_ut_scalar_var(rng)
        mu, s = re.search(r"N\((-?[\d.]+), ([\d.]+)\^2\)", p.prompt).groups()
        a, b, k = [float(x) for x in re.search(
            r"alpha = (-?[\d.]+), beta = (-?[\d.]+), kappa = (-?[\d.]+)", p.prompt).groups()]
        ym, yv = _ut_ref(lambda x: x ** 2, float(mu), float(s) ** 2, a, b, k)
        assert np.isclose(p.answer, ym if "mean" in p.prompt else yv, atol=1e-9)


def test_ut_weights_reproduce_moments():
    rng = np.random.default_rng(18)
    for _ in range(100):
        p = m06.g_ut_weights(rng)
        n = int(re.search(r"n = (\d+)", p.prompt).group(1))
        lam, Wm0, Wc0, Wi = p.answer
        assert np.isclose(Wm0 + 2 * n * Wi, 1.0)
        P = np.diag(rng.uniform(0.5, 2, n))
        S = np.linalg.cholesky((n + lam) * P)
        D = np.hstack([S, -S])
        assert np.allclose(Wi * D @ D.T, P)
        a, b = [float(x) for x in re.search(r"alpha = ([\d.]+), beta = ([\d.]+)", p.prompt).groups()]
        assert np.isclose(Wc0 - Wm0, 1 - a ** 2 + b)


def test_allan_drills_consistent_with_laws():
    rng = np.random.default_rng(19)
    for _ in range(50):
        p = m06.g_allan_white_read(rng)
        tau, s = _nums(p.prompt.split("sigma(", 1)[1])[:2]
        assert np.isclose(np.sqrt(p.answer ** 2 / tau), s)
        p = m06.g_allan_rrw_read(rng)
        tau, s = _nums(p.prompt.split("sigma(", 1)[1])[:2]
        assert np.isclose(np.sqrt(p.answer ** 2 * tau / 3), s)


def test_gyro_unit_drills():
    rng = np.random.default_rng(20)
    for _ in range(50):
        p = m06.g_arw_convert(rng)
        arw = _nums(p.prompt)[0]
        rad_per_sqrt_h = p.answer * 1e-6 * np.sqrt(3600.0)
        assert np.isclose(np.degrees(rad_per_sqrt_h), arw)
        p = m06.g_sample_std(rng)
        sv, f = _nums(p.prompt)[:2]
        # samples of std sigma at rate f, summed times dt, give an angle random walk of
        # variance sv^2 t: check by simulation
        walks = np.cumsum(np.random.default_rng(1).normal(size=(2000, 200)) * p.answer / f, axis=1)
        assert np.isclose(np.var(walks[:, -1]) / (200 / f), sv ** 2, rtol=0.1)


def test_bearing_innovation_wraps():
    rng = np.random.default_rng(21)
    for _ in range(100):
        p = m06.g_bearing_innovation(rng)
        z, h = _nums(p.prompt)[:2]
        assert -180 <= p.answer < 180
        assert np.isclose(np.cos(np.radians(p.answer)), np.cos(np.radians(z - h)))
        assert abs(p.answer) < 25


# ---- derivation targets against independent references -------------------------

def _target(did):
    item = content.derivation(did)
    syms = [sp.Symbol(s, real=True) for s in item.symbols]
    f = sp.lambdify(syms, sp.sympify(item.target, locals={s.name: s for s in syms}), "numpy")
    return item, lambda pt: f(*[pt[s] for s in item.symbols])


def _check(did, reference, n=30, seed=3, rtol=1e-6, atol=1e-12):
    item, f = _target(did)
    rng = np.random.default_rng(seed)
    for _ in range(n):
        pt = item.sampler(rng)
        assert np.isclose(f(pt), reference(pt), rtol=rtol, atol=atol), (did, pt)


def test_D1_bearing_derivative():
    def ref(p):
        h = 1e-6 * max(1, abs(p["dx"]))
        return (np.arctan2(p["dy"], p["dx"] + h) - np.arctan2(p["dy"], p["dx"] - h)) / (2 * h)
    _check("m06.D1", ref)


def test_D2_cv_position_noise():
    def ref(p):
        _, Qd = _van_loan(np.array([[0.0, 1.0], [0.0, 0.0]]), np.diag([0.0, p["q"]]), p["dt"])
        return Qd[0, 0]
    _check("m06.D2", ref, rtol=1e-8)


def _avar(y, m):
    c = np.r_[0.0, np.cumsum(y)]
    avg = (c[m:] - c[:-m]) / m
    return 0.5 * np.mean((avg[m:] - avg[:-m]) ** 2)


def test_D3_white_noise_allan_variance():
    _, f = _target("m06.D3")
    dt, N = 0.01, 2e-3
    y = N / np.sqrt(dt) * np.random.default_rng(0).normal(size=400000)
    for m in (10, 100, 300):
        assert np.isclose(f({"N": N, "tau": m * dt}), _avar(y, m), rtol=0.05)


def test_D4_random_walk_allan_variance():
    _, f = _target("m06.D4")
    dt, K, m = 0.01, 3e-4, 300
    vals = [_avar(np.cumsum(K * np.sqrt(dt) * np.random.default_rng(s).normal(size=200000)), m)
            for s in range(20)]
    assert np.isclose(f({"K": K, "tau": m * dt}), np.mean(vals), rtol=0.05)


def test_D5_two_vector_variance():
    _, f = _target("m06.D5")
    s1, s2 = 0.003, 0.008
    var = _mc_two_vectors(s1, s2, seed=1)
    assert np.isclose(f({"s1": s1, "s2": s2}), var[2], rtol=0.06)


def test_D6_mekf_process_noise():
    def ref(p):
        _, Qd = _van_loan(np.array([[0.0, -1.0], [0.0, 0.0]]),
                          np.diag([p["sv"] ** 2, p["su"] ** 2]), p["dt"])
        return Qd[0, 0]
    _check("m06.D6", ref, rtol=1e-7, atol=1e-20)


def test_D7_measurement_jacobian():
    def ref(p):
        bh = np.array([p["b1"], p["b2"], p["b3"]])
        h = 1e-6
        e = np.array([0.0, h, 0.0])
        return ((Rot.from_rotvec(e).as_matrix().T @ bh)[0] -
                (Rot.from_rotvec(-e).as_matrix().T @ bh)[0]) / (2 * h)
    _check("m06.D7", ref, atol=1e-8)


def test_D8_ut_variance():
    def ref(p):
        return _ut_ref(lambda x: x ** 2, 0.0, p["s"] ** 2, p["alpha"], p["beta"], p["kappa"])[1]
    _check("m06.D8", ref, rtol=1e-9)
    # and the exact Gaussian value is recovered for beta = 2, kappa = 0
    _, f = _target("m06.D8")
    assert np.isclose(f({"s": 1.3, "alpha": 0.4, "beta": 2.0, "kappa": 0.0}), 2 * 1.3 ** 4)


def test_derive_accepts_equivalent_forms_and_rejects_wrong():
    assert derive.is_correct("m06.D1", "-dy/(dx*dx + dy*dy)")
    assert not derive.is_correct("m06.D1", "dy/(dx**2 + dy**2)")
    assert derive.is_correct("m06.D5", "1/(1/s1**2 + 1/s2**2)")
    assert not derive.is_correct("m06.D7", "b3")
    assert not derive.is_correct("m06.D6", "sv**2*dt + su**2*dt**3/2")


# ---- content integrity ----------------------------------------------------------

def test_lessons_reference_existing_files():
    root = repo_root()
    for lesson in M06.lessons:
        assert lesson.id.startswith("m06.L")
        assert (root / lesson.grader).exists(), lesson.grader
        assert (root / lesson.source).exists(), lesson.notebook
        assert 2 <= len(lesson.concepts) <= 4
        for c in lesson.concepts:
            assert c in M06.concepts
    assert (root / M06.project).exists()
    assert (root / M06.hardware).exists()
    assert (root / M06.extra["workspace"]).exists()
    assert len(M06.lessons) == 5


def test_ids_and_bank_sizes():
    assert all(c.startswith("m06.") for c in M06.concepts)
    assert all(d.startswith("m06.D") for d in M06.derivations)
    assert 6 <= len(M06.derivations) <= 8
    lesson_ids = {l.id for l in M06.lessons}
    assert {d.lesson for d in M06.derivations.values()} == lesson_ids
    assert 10 <= len(M06.interview) <= 12
    for q in M06.interview:
        assert q.id.startswith("m06.i") and 3 <= len(q.key_points) <= 4


def test_graders_only_call_stub_functions():
    stub = importlib.import_module("gnclab.stubs.m06_nav")
    names = {n for n, f in inspect.getmembers(stub, inspect.isfunction)
             if f.__module__ == stub.__name__}
    used = set()
    for path in (repo_root() / "graders" / "m06").glob("test_*.py"):
        used |= set(re.findall(r"\bws\.(\w+)\(", path.read_text(encoding="utf-8")))
    assert used and used <= names, used - names


def test_stub_functions_raise_not_implemented():
    stub = importlib.import_module("gnclab.stubs.m06_nav")
    for name, fn in inspect.getmembers(stub, inspect.isfunction):
        if fn.__module__ != stub.__name__:
            continue
        args = [None] * len(inspect.signature(fn).parameters)
        with pytest.raises(NotImplementedError):
            fn(*args)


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


def test_angle_rw_drill_vs_summed_steps():
    for p in _each(m06.g_angle_rw):
        arw = _nums(p.prompt.split("ARW ")[1])[0]
        t_h = _nums(p.prompt.split("for ")[1])[0]
        dt = 1.0                                          # s
        rate_psd = (arw / 60.0) ** 2                      # (deg/s)^2 per Hz, from deg/sqrt(h)
        steps = int(round(t_h * 3600 / dt))
        assert _accepts(p, np.sqrt(steps * rate_psd * dt))


def _davenport_K(w, b, r):
    B = sum(wi * np.outer(bi, ri) for wi, bi, ri in zip(w, b, r))
    z = np.array([B[1, 2] - B[2, 1], B[2, 0] - B[0, 2], B[0, 1] - B[1, 0]])
    S = B + B.T
    return np.block([[S - np.trace(B) * np.eye(3), z[:, None]], [z[None, :], np.trace(B)]])


def test_wahba_loss_drill_vs_direct_minimisation():
    rng = np.random.default_rng(4)
    # the relation L_min = sum w - lambda_max, checked by minimising the loss directly
    for _ in range(10):
        n = int(rng.integers(2, 5))
        w = rng.uniform(0.1, 1.0, n)
        r = rng.normal(size=(n, 3))
        r /= np.linalg.norm(r, axis=1)[:, None]
        A_true = Rot.random(random_state=int(rng.integers(1e6))).as_matrix()
        b = (A_true @ r.T).T + 0.05 * rng.normal(size=(n, 3))
        b /= np.linalg.norm(b, axis=1)[:, None]

        def loss(x):
            A = Rot.from_rotvec(x).as_matrix()
            return 0.5 * sum(wi * np.sum((bi - A @ ri) ** 2) for wi, bi, ri in zip(w, b, r))

        x0 = Rot.from_matrix(A_true).as_rotvec()
        best = least_squares(lambda x: [np.sqrt(2 * loss(x))], x0, xtol=1e-14, ftol=1e-14)
        lam = np.linalg.eigvalsh(_davenport_K(w, b, r))[-1]
        assert loss(best.x) == pytest.approx(w.sum() - lam, abs=1e-8)
    for p in _each(m06.g_wahba_loss):
        w = _vec_after(p.prompt, "w =")
        lam = _nums(p.prompt.split("K is ")[1])[0]
        assert _accepts(p, w.sum() - lam)


def test_nees_value_drill_vs_linear_solve():
    for p in _each(m06.g_nees_value):
        e = _vec_after(p.prompt, "e =")
        s = _vec_after(p.prompt, "deviations")
        P = np.diag(s ** 2)
        assert _accepts(p, e @ np.linalg.solve(P, e))
