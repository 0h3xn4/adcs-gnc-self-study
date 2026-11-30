"""Grader m06.L1 - Extended Kalman filter.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.linalg import expm
from scipy.stats import chi2

from graders.m06._support import arr, fmt, pair, rand_spd, wrap, ws

RNG = np.random.default_rng(601)


def _h(x, s):
    d = np.asarray(x[:2]) - np.asarray(s)
    return np.array([np.hypot(*d), np.arctan2(d[1], d[0])])


def _fd_jac(x, s, eps=1e-6):
    J = np.zeros((2, 4))
    for i in range(4):
        e = np.zeros(4)
        e[i] = eps * max(1.0, abs(x[i]))
        J[:, i] = wrap(_h(x + e, s) - _h(x - e, s)) / (2 * e[i])
    return J


def _van_loan(dt, q):
    A = np.zeros((4, 4))
    A[0, 2] = A[1, 3] = 1.0
    G = np.zeros((4, 2))
    G[2, 0] = G[3, 1] = 1.0
    M = np.block([[-A, G @ (q * np.eye(2)) @ G.T], [np.zeros((4, 4)), A.T]]) * dt
    E = expm(M)
    F = E[4:, 4:].T
    return F, F @ E[:4, 4:]


def _info_update(x, P, nu, H, R):
    Pn = np.linalg.inv(np.linalg.inv(P) + H.T @ np.linalg.solve(R, H))
    return x + Pn @ H.T @ np.linalg.solve(R, nu), Pn


def _rand_point(rng):
    s = rng.uniform(-50, 50, 2)
    rho, ang = rng.uniform(5, 500), rng.uniform(-np.pi, np.pi)
    x = np.r_[s + rho * np.array([np.cos(ang), np.sin(ang)]), rng.uniform(-10, 10, 2)]
    return x, s


def test_rb_measure():
    """rb_measure gives range and bearing in all four quadrants"""
    for _ in range(300):
        x, s = _rand_point(RNG)
        got = arr(ws.rb_measure(x, s), (2,), "rb_measure")
        exp = _h(x, s)
        if abs(got[0] - exp[0]) > 1e-9 * exp[0]:
            hint = "  Range is measured from the sensor, not from the origin." \
                if np.isclose(got[0], np.hypot(*x[:2])) else ""
            pytest.fail(f"x = {fmt(x)}, sensor = {fmt(s)}: range {got[0]:.4f}, expected "
                        f"{exp[0]:.4f}.{hint}", pytrace=False)
        if abs(wrap(got[1] - exp[1])) > 1e-9:
            d = x[:2] - s
            hint = ""
            if np.isclose(wrap(got[1] - np.arctan(d[1] / d[0])), 0, atol=1e-9):
                hint = "  The quadrant is lost (two-argument arctangent?)."
            elif np.isclose(wrap(got[1] - np.arctan2(d[0], d[1])), 0, atol=1e-9):
                hint = "  The angle is measured from the y axis."
            pytest.fail(f"x = {fmt(x)}, sensor = {fmt(s)}: bearing {got[1]:.4f}, expected "
                        f"{exp[1]:.4f} rad.{hint}", pytrace=False)
        if not -np.pi <= got[1] < np.pi + 1e-12:
            pytest.fail(f"bearing {got[1]:.4f} is outside [-pi, pi)", pytrace=False)


def test_rb_jacobian_fd():
    """rb_jacobian matches finite differences of h"""
    for _ in range(300):
        x, s = _rand_point(RNG)
        got = arr(ws.rb_jacobian(x, s), (2, 4), "rb_jacobian")
        J = _fd_jac(x, s)
        if not np.allclose(got, J, rtol=1e-5, atol=1e-7 / max(1.0, np.hypot(*(x[:2] - s)))):
            hint = ""
            if np.allclose(got[1], -J[1], rtol=1e-5, atol=1e-9):
                hint = "  The bearing row has the wrong sign."
            elif np.allclose(got[0], J[0], rtol=1e-5) and not np.allclose(got[1], J[1], rtol=1e-5):
                hint = "  The range row is right; the bearing row is wrong."
            elif np.allclose(got[:, :2], J[:, :2], rtol=1e-5):
                hint = "  The velocity columns must be zero."
            pytest.fail(f"x = {fmt(x)}, sensor = {fmt(s)}: wrong H.{hint}\n got {fmt(got)}\n "
                        f"finite differences {fmt(J)}", pytrace=False)


def test_cv_model():
    """cv_model gives the exact F and Q (checked with the Van Loan method)"""
    for dt, q in [(1.0, 0.1), (0.1, 2.0), (2.5, 0.01), (0.01, 50.0)]:
        F, Q = pair(ws.cv_model(dt, q), [(4, 4), (4, 4)], "cv_model")
        Fr, Qr = _van_loan(dt, q)
        if not np.allclose(F, Fr, atol=1e-12):
            hint = "  It is the transpose." if np.allclose(F, Fr.T) else ""
            pytest.fail(f"dt = {dt}: F is wrong.{hint}", pytrace=False)
        if not np.allclose(Q, Qr, rtol=1e-9, atol=1e-14):
            hint = ""
            if np.allclose(Q, q * dt * np.diag([0, 0, 1, 1]), rtol=1e-9):
                hint = "  Only the velocity noise is there; noise also reaches position during dt."
            elif np.allclose(Q, Qr / q, rtol=1e-9):
                hint = "  The spectral density q is missing."
            elif not np.allclose(Q, Q.T):
                hint = "  Q is not symmetric."
            pytest.fail(f"dt = {dt}, q = {q}: Q is wrong.{hint}\n got {fmt(Q)}\n expected "
                        f"{fmt(Qr)}", pytrace=False)


def test_rb_innovation_wraps():
    """rb_innovation wraps the bearing difference into [-pi, pi)"""
    s = np.array([0.0, 0.0])
    for _ in range(200):
        ang = np.pi - RNG.uniform(1e-3, 0.05)
        rho = RNG.uniform(50, 500)
        x = np.array([rho * np.cos(ang), rho * np.sin(ang), 1.0, 1.0])
        dz = RNG.normal(0, 0.05, 2) * [5.0, 1.0]
        z = _h(x, s) + dz
        z[1] = wrap(z[1])
        got = arr(ws.rb_innovation(z, x, s), (2,), "rb_innovation")
        if not np.allclose(got, dz, atol=1e-9):
            hint = "  The bearing difference is not wrapped." if abs(got[1]) > 6 else ""
            pytest.fail(f"bearing near 180 deg: got {fmt(got)}, expected {fmt(dz)}.{hint}",
                        pytrace=False)


def test_ekf_predict():
    """ekf_predict: mean through f, covariance through F"""
    def f(x):
        return np.array([x[0] + 0.1 * x[1], x[1] - 0.1 * 9.81 * np.sin(x[0])])
    for _ in range(100):
        x = RNG.uniform(-2, 2, 2)
        F = np.array([[1.0, 0.1], [-0.981 * np.cos(x[0]), 1.0]])
        P, Q = rand_spd(2, RNG, 0.1), rand_spd(2, RNG, 1e-3)
        xp, Pp = pair(ws.ekf_predict(x, P, f, F, Q), [(2,), (2, 2)], "ekf_predict")
        if not np.allclose(xp, f(x), atol=1e-12):
            hint = "  It equals F @ x; the mean goes through the nonlinear f." \
                if np.allclose(xp, F @ x) else ""
            pytest.fail(f"wrong predicted state.{hint}", pytrace=False)
        if not np.allclose(Pp, F @ P @ F.T + Q, atol=1e-12):
            hint = "  Q is missing." if np.allclose(Pp, F @ P @ F.T) else ""
            pytest.fail(f"wrong predicted covariance.{hint}", pytrace=False)
        if not np.array_equal(Pp, Pp.T):
            pytest.fail("P_pred is not exactly symmetric", pytrace=False)


def test_ekf_update_reference():
    """ekf_update equals the information-form update"""
    for _ in range(200):
        n, m = 4, int(RNG.integers(1, 4))
        x, P = RNG.normal(size=n), rand_spd(n, RNG)
        H, R, nu = RNG.normal(size=(m, n)), rand_spd(m, RNG, 0.5), RNG.normal(size=m)
        xu, Pu = pair(ws.ekf_update(x, P, nu, H, R), [(n,), (n, n)], "ekf_update")
        xr, Pr = _info_update(x, P, nu, H, R)
        if not np.allclose(xu, xr, rtol=1e-8, atol=1e-10):
            hint = "  The correction has the wrong sign." if np.allclose(xu - x, -(xr - x)) else ""
            pytest.fail(f"updated state is wrong (m = {m}).{hint}", pytrace=False)
        if not np.allclose(Pu, Pr, rtol=1e-8, atol=1e-10):
            pytest.fail(f"updated covariance is wrong (m = {m}).", pytrace=False)


def test_ekf_update_accurate_sensor():
    """ekf_update keeps P symmetric and positive definite with a very accurate sensor"""
    for _ in range(100):
        P = np.diag([1e8, 1e8, 1e2, 1e2])
        P[0, 2] = P[2, 0] = P[1, 3] = P[3, 1] = 0.9e5
        H = np.hstack([np.eye(2), np.zeros((2, 2))]) + 1e-3 * RNG.normal(size=(2, 4))
        R = 1e-8 * np.eye(2)
        _, Pu = pair(ws.ekf_update(np.zeros(4), P, RNG.normal(size=2), H, R),
                     [(4,), (4, 4)], "ekf_update")
        if not np.allclose(Pu, Pu.T, rtol=0, atol=1e-12 * np.abs(Pu).max()):
            pytest.fail("P_upd is not symmetric", pytrace=False)
        ev = np.linalg.eigvalsh(0.5 * (Pu + Pu.T))
        if ev.min() <= 0:
            pytest.fail(f"P_upd has eigenvalue {ev.min():.2e} <= 0 (prior variance 1e8, "
                        "sensor variance 1e-8)", pytrace=False)


# ---- the full filter ---------------------------------------------------------

def _simulate(rng, n, dt, q, R, sensor, x_start):
    Fr, Qr = _van_loan(dt, q)
    L = np.linalg.cholesky(Qr)
    xs, zs = [], []
    x = x_start.copy()
    for k in range(n):
        if k > 0:
            x = Fr @ x + L @ rng.normal(size=4)
        z = _h(x, sensor) + np.sqrt(np.diag(R)) * rng.normal(size=2)
        z[1] = wrap(z[1])
        xs.append(x)
        zs.append(z)
    return np.array(xs), np.array(zs)


def test_run_rb_ekf_first_step():
    """run_rb_ekf updates with zs[0] before the first prediction"""
    sensor, R = np.zeros(2), np.diag([5.0 ** 2, np.radians(0.5) ** 2])
    x0, P0 = np.array([800.0, 300.0, -5.0, 2.0]), np.diag([50.0 ** 2] * 2 + [5.0 ** 2] * 2)
    _, zs = _simulate(np.random.default_rng(1), 3, 1.0, 0.05, R, sensor, x0)
    xs, Ps = pair(ws.run_rb_ekf(x0, P0, zs, 1.0, 0.05, R, sensor), [(3, 4), (3, 4, 4)],
                  "run_rb_ekf")
    d = zs[0] - _h(x0, sensor)
    d[1] = wrap(d[1])
    Hd = _fd_jac(x0, sensor)
    x_exp, P_exp = _info_update(x0, P0, d, Hd, R)
    if not (np.allclose(xs[0], x_exp, rtol=1e-5, atol=1e-4) and np.allclose(Ps[0], P_exp, rtol=1e-4)):
        pytest.fail("xs[0], Ps[0] are not the update of (x0, P0) with zs[0]", pytrace=False)


def test_run_rb_ekf_consistent():
    """run_rb_ekf tracks a target and is consistent (NEES, 40-run Monte Carlo)"""
    rng = np.random.default_rng(611)
    sensor, dt, q, n, M = np.zeros(2), 1.0, 0.05, 80, 40
    R = np.diag([5.0 ** 2, np.radians(0.5) ** 2])
    P0 = np.diag([50.0 ** 2] * 2 + [5.0 ** 2] * 2)
    nees = np.zeros((M, n))
    for i in range(M):
        start = np.array([900.0, 400.0, -8.0, 3.0])
        truth, zs = _simulate(rng, n, dt, q, R, sensor, start)
        x0 = truth[0] + np.sqrt(np.diag(P0)) * rng.normal(size=4)
        xs, Ps = pair(ws.run_rb_ekf(x0, P0, zs, dt, q, R, sensor), [(n, 4), (n, 4, 4)],
                      "run_rb_ekf")
        e = truth - xs
        nees[i] = np.einsum("ki,kij,kj->k", e, np.linalg.inv(Ps), e)
    avg = nees.mean(axis=0)[5:]
    lo, hi = chi2.ppf([0.005, 0.995], 4 * M) / M
    inside = np.mean((avg > lo) & (avg < hi))
    if inside < 0.85:
        side = "too large: the filter is overconfident" if np.median(avg) > hi else \
            "too small: the filter is too pessimistic" if np.median(avg) < lo else "erratic"
        pytest.fail(f"average NEES inside the 99% chi-square band at only {100 * inside:.0f}% "
                    f"of the steps (median {np.median(avg):.2f}, band {lo:.2f}..{hi:.2f}): "
                    f"{side}.", pytrace=False)


def test_run_rb_ekf_bearing_crossing():
    """run_rb_ekf keeps track when the bearing crosses +/-180 deg"""
    rng = np.random.default_rng(612)
    sensor, dt, q, n = np.array([100.0, 0.0]), 1.0, 0.01, 60
    R = np.diag([2.0 ** 2, np.radians(0.3) ** 2])
    P0 = np.diag([20.0 ** 2] * 2 + [3.0 ** 2] * 2)
    for _ in range(5):
        truth, zs = _simulate(rng, n, dt, q, R, sensor, np.array([-300.0, 150.0, 0.0, -5.0]))
        x0 = truth[0] + np.sqrt(np.diag(P0)) * rng.normal(size=4)
        xs, Ps = pair(ws.run_rb_ekf(x0, P0, zs, dt, q, R, sensor), [(n, 4), (n, 4, 4)],
                      "run_rb_ekf")
        err = np.linalg.norm(truth[:, :2] - xs[:, :2], axis=1)
        if err[25:].max() > 15.0:
            k = int(np.argmax(err > 15.0))
            pytest.fail(f"position error {err.max():.0f} m (first above 15 m at step {k}); "
                        "the target crosses the bearing +/-180 deg line at about step 30",
                        pytrace=False)
