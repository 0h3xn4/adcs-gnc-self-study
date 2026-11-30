"""Grader m06.L5 - Unscented Kalman filter.  SPOILER WARNING: see graders/README.md.

Independent references: exact Gaussian moments of linear and quadratic
functions, and the linear Kalman filter (information form).
"""

import numpy as np
import pytest
from scipy.stats import chi2

from graders.m06._support import fmt, pair, rand_spd, ws

RNG = np.random.default_rng(605)
PARAMS = [(1.0, 0.0, 2.0), (1e-3, 2.0, 0.0), (0.5, 2.0, 1.0), (1.0, 2.0, 0.0)]


def _sp(x, P, a, b, k):
    n = len(x)
    return pair(ws.sigma_points(x, P, a, b, k), [(2 * n + 1, n), (2 * n + 1,), (2 * n + 1,)],
                "sigma_points")


def _ut(fn, x, P, a, b, k, m):
    return pair(ws.unscented_transform(fn, x, P, a, b, k), [(m,), (m, m), (len(x), m)],
                "unscented_transform")


def _ref_sp(x, P, a, b, k):
    n = len(x)
    lam = a ** 2 * (n + k) - n
    S = np.linalg.cholesky((n + lam) * P)
    X = np.vstack([x] + [x + S[:, i] for i in range(n)] + [x - S[:, i] for i in range(n)])
    Wm = np.r_[lam / (n + lam), np.full(2 * n, 0.5 / (n + lam))]
    Wc = Wm.copy()
    Wc[0] += 1 - a ** 2 + b
    return X, Wm, Wc


def test_sigma_points_reference():
    """sigma_points: points and weights in the specified order"""
    for a, b, k in PARAMS:
        for n in (1, 2, 4, 6):
            x, P = RNG.normal(size=n), rand_spd(n, RNG)
            X, Wm, Wc = _sp(x, P, a, b, k)
            Xr, Wmr, Wcr = _ref_sp(x, P, a, b, k)
            if not np.allclose(Wm, Wmr, rtol=1e-10):
                pytest.fail(f"n = {n}, alpha = {a}, beta = {b}, kappa = {k}: Wm = {fmt(Wm)}, "
                            f"expected {fmt(Wmr)}", pytrace=False)
            if not np.allclose(Wc, Wcr, rtol=1e-10):
                hint = "  Wc[0] equals Wm[0]." if np.isclose(Wc[0], Wm[0]) else ""
                pytest.fail(f"n = {n}, alpha = {a}, beta = {b}, kappa = {k}: Wc[0] = {Wc[0]:.6g}, "
                            f"expected {Wcr[0]:.6g}.{hint}", pytrace=False)
            if not np.allclose(X, Xr, rtol=1e-10, atol=1e-10 * np.abs(Xr).max()):
                hint = ""
                if np.allclose(X[0], x) and n > 1:
                    L = np.linalg.cholesky((n + a ** 2 * (n + k) - n) * P)
                    if np.allclose(X[1:n + 1], x + L, rtol=1e-10):
                        hint = "  The ROWS of L are used; the columns are specified."
                pytest.fail(f"n = {n}, alpha = {a}, kappa = {k}: sigma points differ from the "
                            f"specification.{hint}", pytrace=False)


def test_sigma_points_moments():
    """sigma_points reproduce the mean and covariance"""
    for a, b, k in PARAMS:
        x, P = RNG.normal(size=5), rand_spd(5, RNG)
        X, Wm, _ = _sp(x, P, a, b, k)
        if abs(Wm.sum() - 1) > 1e-9:
            pytest.fail(f"sum(Wm) = {Wm.sum():.6f}, expected 1", pytrace=False)
        if not np.allclose(Wm @ X, x, rtol=1e-7, atol=1e-7):
            pytest.fail(f"alpha = {a}: weighted mean of the points is not x", pytrace=False)
        D = X - x
        if not np.allclose((Wm[:, None] * D).T @ D, P, rtol=1e-7, atol=1e-7):
            pytest.fail(f"alpha = {a}, kappa = {k}: weighted spread of the points is not P",
                        pytrace=False)


def test_ut_linear_exact():
    """unscented_transform is exact for linear functions"""
    for a, b, k in PARAMS:
        for n, m in [(1, 1), (3, 2), (5, 4)]:
            x, P = RNG.normal(size=n), rand_spd(n, RNG)
            M, c = RNG.normal(size=(m, n)), RNG.normal(size=m)
            y, Pyy, Pxy = _ut(lambda s: M @ s + c, x, P, a, b, k, m)
            tol = dict(rtol=1e-6, atol=1e-6)
            if not np.allclose(y, M @ x + c, **tol):
                pytest.fail(f"n = {n}, m = {m}, alpha = {a}: wrong mean", pytrace=False)
            if not np.allclose(Pyy, M @ P @ M.T, **tol):
                pytest.fail(f"n = {n}, m = {m}, alpha = {a}: wrong P_yy", pytrace=False)
            if not np.allclose(Pxy, P @ M.T, **tol):
                hint = "  It is transposed." if np.allclose(Pxy.T, M @ P, **tol) and n == m else ""
                pytest.fail(f"n = {n}, m = {m}, alpha = {a}: wrong P_xy.{hint}", pytrace=False)


def test_ut_quadratic_mean_exact():
    """unscented_transform: exact mean for quadratic functions"""
    for a, b, k in PARAMS:
        n = 4
        x, P = RNG.normal(size=n), rand_spd(n, RNG, 0.3)
        Ms = [(lambda G: G + G.T)(RNG.normal(size=(n, n))) for _ in range(2)]
        c = RNG.normal(size=(2, n))

        def fn(s):
            return np.array([s @ Ms[i] @ s + c[i] @ s for i in range(2)])

        y, _, _ = _ut(fn, x, P, a, b, k, 2)
        exp = np.array([x @ Ms[i] @ x + np.trace(Ms[i] @ P) + c[i] @ x for i in range(2)])
        if not np.allclose(y, exp, rtol=1e-6, atol=1e-6):
            hint = "  It equals fn(mean): the spread is ignored." if np.allclose(y, fn(x)) else ""
            pytest.fail(f"alpha = {a}, kappa = {k}: mean {fmt(y)}, exact {fmt(exp)}.{hint}",
                        pytrace=False)


def test_ut_scalar_quadratic_covariance():
    """unscented_transform: y = x^2, variance and cross-covariance match Gaussian moments"""
    for mu, s in [(0.0, 1.0), (1.5, 0.4), (-2.0, 1.2)]:
        exact_var = 4 * mu ** 2 * s ** 2 + 2 * s ** 4
        for a, b, k in [(1.0, 0.0, 2.0), (0.5, 2.0, 0.0), (1.0, 1.0, 1.0)]:
            y, Pyy, Pxy = _ut(lambda v: v ** 2, np.array([mu]), np.array([[s ** 2]]), a, b, k, 1)
            if abs(Pxy[0, 0] - 2 * mu * s ** 2) > 1e-6:
                pytest.fail(f"mu = {mu}, sigma = {s}: P_xy = {Pxy[0, 0]:.5f}, exact "
                            f"{2 * mu * s ** 2:.5f}", pytrace=False)
            if abs(Pyy[0, 0] - exact_var) > 1e-6 * max(1, exact_var):
                hint = ""
                lam = a ** 2 * (1 + k) - 1
                if abs(Pyy[0, 0] - (exact_var - (1 - a ** 2 + b) * s ** 4)) < 1e-6:
                    hint = "  The covariance uses Wm, not Wc."
                pytest.fail(f"mu = {mu}, sigma = {s}, alpha = {a}, beta = {b}, kappa = {k} "
                            f"(lambda = {lam:g}): var = {Pyy[0, 0]:.5f}, exact {exact_var:.5f}."
                            f"{hint}", pytrace=False)


def _info_update(x, P, nu, H, R):
    Pn = np.linalg.inv(np.linalg.inv(P) + H.T @ np.linalg.solve(R, H))
    return x + Pn @ H.T @ np.linalg.solve(R, nu), Pn


def _ukf(x, P, z, h, R, a, b, k, n=4):
    return pair(ws.ukf_update(x, P, z, h, R, a, b, k), [(n,), (n, n)], "ukf_update")


def test_ukf_update_linear_equals_kf():
    """ukf_update equals the Kalman filter for a linear measurement"""
    for a, b, k in PARAMS[:1] + PARAMS[2:]:
        x, P = RNG.normal(size=4), rand_spd(4, RNG)
        H, R = RNG.normal(size=(2, 4)), rand_spd(2, RNG, 0.2)
        z = RNG.normal(size=2)
        xu, Pu = _ukf(x, P, z, lambda s: H @ s, R, a, b, k)
        xr, Pr = _info_update(x, P, z - H @ x, H, R)
        if not np.allclose(xu, xr, rtol=1e-7, atol=1e-7):
            pytest.fail(f"alpha = {a}: updated state differs from the Kalman filter", pytrace=False)
        if not np.allclose(Pu, Pr, rtol=1e-7, atol=1e-7):
            pytest.fail(f"alpha = {a}: updated covariance differs from the Kalman filter",
                        pytrace=False)
        if not np.allclose(Pu, Pu.T, atol=1e-12):
            pytest.fail("updated P is not symmetric", pytrace=False)


def _h(x, s=np.zeros(2)):
    d = x[:2] - s
    return np.array([np.hypot(*d), np.arctan2(d[1], d[0])])


def _ref_ukf(x, P, z, R, a, b, k):
    X, Wm, Wc = _ref_sp(x, P, a, b, k)
    Z = np.array([_h(s) for s in X])
    zp = Wm @ Z
    S = (Wc[:, None] * (Z - zp)).T @ (Z - zp) + R
    C = (Wc[:, None] * (X - x)).T @ (Z - zp)
    K = C @ np.linalg.inv(S)
    return x + K @ (z - zp), P - K @ S @ K.T


def test_ukf_update_range_bearing():
    """ukf_update on the range/bearing example matches the reference"""
    for a, b, k in [(1.0, 2.0, 0.0), (0.5, 2.0, 0.0), (1.0, 0.0, -1.0)]:
        for _ in range(30):
            x = np.r_[RNG.uniform(100, 400), RNG.uniform(-300, 300), RNG.normal(0, 3, 2)]
            P = np.diag([40.0 ** 2, 40.0 ** 2, 4.0, 4.0])
            R = np.diag([3.0 ** 2, np.radians(1.0) ** 2])
            z = _h(x) + np.sqrt(np.diag(R)) * RNG.normal(size=2)
            xu, Pu = _ukf(x, P, z, _h, R, a, b, k)
            xr, Pr = _ref_ukf(x, P, z, R, a, b, k)
            if not (np.allclose(xu, xr, rtol=1e-8, atol=1e-8) and
                    np.allclose(Pu, Pr, rtol=1e-8, atol=1e-8)):
                pytest.fail(f"alpha = {a}, beta = {b}, kappa = {k}: result differs from the "
                            f"reference (state error {np.abs(xu - xr).max():.2e})",
                            pytrace=False)


def test_ukf_tracker_consistent():
    """UKF tracker at close range is consistent (NEES, 40-run Monte Carlo)"""
    rng = np.random.default_rng(615)
    dt, q, n, M = 1.0, 0.05, 40, 40
    F = np.eye(4)
    F[0, 2] = F[1, 3] = dt
    Q = q * np.array([[dt ** 3 / 3, 0, dt ** 2 / 2, 0], [0, dt ** 3 / 3, 0, dt ** 2 / 2],
                      [dt ** 2 / 2, 0, dt, 0], [0, dt ** 2 / 2, 0, dt]])
    L = np.linalg.cholesky(Q)
    R = np.diag([2.0 ** 2, np.radians(3.0) ** 2])
    P0 = np.diag([30.0 ** 2, 30.0 ** 2, 2.0 ** 2, 2.0 ** 2])
    nees = np.zeros((M, n))
    for i in range(M):
        xt = np.array([150.0, 20.0, -2.0, 1.0])
        x, P = xt + np.sqrt(np.diag(P0)) * rng.normal(size=4), P0.copy()
        for k in range(n):
            if k > 0:
                xt = F @ xt + L @ rng.normal(size=4)
                x, P = F @ x, F @ P @ F.T + Q
            z = _h(xt) + np.sqrt(np.diag(R)) * rng.normal(size=2)
            x, P = _ukf(x, P, z, _h, R, 1.0, 2.0, 0.0)
            e = xt - x
            nees[i, k] = e @ np.linalg.solve(P, e)
    avg = nees.mean(axis=0)
    lo, hi = chi2.ppf([0.005, 0.995], 4 * M) / M
    inside = np.mean((avg > lo) & (avg < hi))
    if inside < 0.8:
        pytest.fail(f"average NEES inside the 99% band at {100 * inside:.0f}% of the steps "
                    f"(median {np.median(avg):.2f}, band {lo:.2f}..{hi:.2f})", pytrace=False)

