"""Grader m05.L2 - Recursive least squares and the linear Kalman filter.

SPOILER WARNING: see graders/README.md.
"""

import numpy as np
import pytest
import scipy.linalg as sla

from graders.m05._support import arr, fmt, pair, rand_spd, relerr, ws

RNG = np.random.default_rng(502)


def _unpack4(result, name):
    if not isinstance(result, (tuple, list)) or len(result) != 4:
        pytest.fail(f"{name} must return a tuple of 4 items", pytrace=False)
    return result


def _info_update(x, P, z, H, R):
    """Independent reference: the information form of the measurement update."""
    Y = np.linalg.inv(P) + H.T @ np.linalg.solve(R, H)
    Pp = np.linalg.inv(Y)
    xp = Pp @ (np.linalg.solve(P, x) + H.T @ np.linalg.solve(R, z))
    return xp, Pp


def test_kf_predict():
    """kf_predict propagates mean and covariance"""
    for n in (1, 2, 4):
        F = RNG.normal(size=(n, n))
        x = RNG.normal(size=n)
        P = rand_spd(n, RNG)
        Q = rand_spd(n, RNG, scale=0.1)
        xn, Pn = pair(ws.kf_predict(x, P, F, Q), "kf_predict")
        xn = arr(xn, (n,), "x")
        Pn = arr(Pn, (n, n), "P")
        if not np.allclose(xn, F @ x, atol=1e-12):
            pytest.fail(f"n = {n}: wrong predicted mean", pytrace=False)
        ref = F @ P @ F.T + Q
        if not np.allclose(Pn, ref, atol=1e-12):
            hint = ""
            if np.allclose(Pn, F.T @ P @ F + Q, atol=1e-12):
                hint = "  The transpose is on the wrong side."
            elif np.allclose(Pn, F @ P @ F.T, atol=1e-12):
                hint = "  Q is missing."
            pytest.fail(f"n = {n}: wrong predicted covariance.{hint}", pytrace=False)


def test_kf_update_matches_information_form():
    """kf_update matches the information-form update (independent reference)"""
    for n, m in [(1, 1), (2, 1), (3, 2), (4, 4), (5, 2)]:
        x = RNG.normal(size=n)
        P = rand_spd(n, RNG, scale=3.0)
        H = RNG.normal(size=(m, n))
        R = rand_spd(m, RNG, scale=0.5)
        z = RNG.normal(size=m)
        xp, Pp, _, _ = _unpack4(ws.kf_update(x, P, z, H, R), "kf_update")
        xp = arr(xp, (n,), "x")
        Pp = arr(Pp, (n, n), "P")
        xr, Pr = _info_update(x, P, z, H, R)
        if not np.allclose(xp, xr, rtol=1e-9, atol=1e-10):
            pytest.fail(f"n = {n}, m = {m}: x_post = {fmt(xp)}, expected {fmt(xr)}", pytrace=False)
        if not np.allclose(Pp, Pr, rtol=1e-8, atol=1e-10):
            pytest.fail(f"n = {n}, m = {m}: wrong posterior covariance", pytrace=False)


def test_kf_update_innovation():
    """kf_update returns the innovation and its covariance S"""
    for n, m in [(2, 1), (3, 2), (4, 3)]:
        x = RNG.normal(size=n)
        P = rand_spd(n, RNG)
        H = RNG.normal(size=(m, n))
        R = rand_spd(m, RNG, scale=0.2)
        z = RNG.normal(size=m)
        _, _, nu, S = _unpack4(ws.kf_update(x, P, z, H, R), "kf_update")
        nu = arr(nu, (m,), "innovation")
        S = arr(S, (m, m), "S")
        if not np.allclose(nu, z - H @ x, atol=1e-12):
            hint = "  The sign is reversed." if np.allclose(nu, H @ x - z) else ""
            pytest.fail(f"wrong innovation.{hint}", pytrace=False)
        if not np.allclose(S, H @ P @ H.T + R, atol=1e-12):
            hint = "  R is missing." if np.allclose(S, H @ P @ H.T) else ""
            pytest.fail(f"wrong innovation covariance S.{hint}", pytrace=False)


def _stiff_case(rng, m, n=3):
    """P ~ 1e8 (condition 1e3), R ~ 1e-4 .. 1e-3, H (m, n) with singular values 1 .. 3.

    Then every eigenvalue of the true posterior is above
    1 / (1e-5 + 3^2 / 1e-4) ~ 1.1e-5, at least 500 times the round-off level
    eps * |P| ~ 2e-8 of a double-precision update. Below that level no update
    form can promise the sign of an eigenvalue (NFBP p. 6, "not impossible"),
    so the test stays above it.
    """
    P = rand_spd(n, rng, scale=1e8, cond=1e3)
    U, _ = np.linalg.qr(rng.normal(size=(m, m)))
    V, _ = np.linalg.qr(rng.normal(size=(n, n)))
    H = U @ np.diag(np.geomspace(3.0, 1.0, m)) @ V[:, :m].T
    R = rand_spd(m, rng, scale=1e-3, cond=10.0)
    return P, H, R


def test_kf_update_symmetric_psd():
    """kf_update keeps P symmetric, positive definite and accurate (stiff case: P ~ 1e8, R ~ 1e-4)"""
    for seed in (5, 6, 7):
        rng = np.random.default_rng(seed)
        for m in (2, 3):
            for _ in range(10):
                P, H, R = _stiff_case(rng, m)
                _, Pp, _, _ = _unpack4(ws.kf_update(np.zeros(3), P, np.zeros(m), H, R),
                                       "kf_update")
                Pp = arr(Pp, (3, 3), "P")
                # A product such as A P A^T is symmetric to ~1e-13 here even without
                # an explicit symmetrisation; with m = n the short form's asymmetry is
                # 1e-7 or more.
                if np.abs(Pp - Pp.T).max() > 1e-10 * np.abs(Pp).max():
                    pytest.fail("posterior P is not symmetric", pytrace=False)
                if np.linalg.eigvalsh(Pp).min() <= 0:
                    pytest.fail("posterior P is not positive definite", pytrace=False)
                # Every state measured (m = n): the information form is an accurate
                # reference (its condition number is below 100). With m < n it is not,
                # so only symmetry and definiteness are checked there.
                if m == 3:
                    err = relerr(Pp, _info_update(np.zeros(3), P, np.zeros(3), H, R)[1])
                    if err > 1e-9:
                        pytest.fail(f"posterior P differs from the reference by a relative "
                                    f"{err:.1e} (every state measured, P ~ 1e8, R ~ 1e-4)",
                                    pytrace=False)


def test_joseph_any_gain():
    """joseph_covariance is the true error covariance for ANY gain (Monte Carlo + closed form)"""
    n, m = 3, 2
    P = np.array([[2.0, 0.3, 0.0], [0.3, 1.0, 0.2], [0.0, 0.2, 0.5]])
    H = np.array([[1.0, 0.0, 1.0], [0.0, 1.0, 0.0]])
    R = np.array([[0.4, 0.1], [0.1, 0.3]])
    K_opt = P @ H.T @ np.linalg.inv(H @ P @ H.T + R)
    for K in [K_opt, 0.5 * K_opt, K_opt + 0.3 * RNG.normal(size=(n, m))]:
        got = arr(ws.joseph_covariance(P, K, H, R), (n, n), "joseph_covariance")
        # error after update: e+ = e - K (H e + v) = [I - K H, -K] [e; v]
        T = np.hstack([np.eye(n) - K @ H, -K])
        ref = T @ sla.block_diag(P, R) @ T.T
        if not np.allclose(got, ref, rtol=1e-10, atol=1e-12):
            hint = ""
            if np.allclose(got, (np.eye(n) - K @ H) @ P, atol=1e-9):
                hint = "  This is the short form; it is right only for the optimal gain."
            pytest.fail(f"wrong covariance for the gain\n{fmt(K)}.{hint}", pytrace=False)
    # Monte Carlo with a sub-optimal gain
    rng = np.random.default_rng(8)
    K = 0.4 * K_opt
    e = rng.multivariate_normal(np.zeros(n), P, 200_000)
    v = rng.multivariate_normal(np.zeros(m), R, 200_000)
    e_post = e - (e @ H.T + v) @ K.T
    emp = np.cov(e_post, rowvar=False)
    got = arr(ws.joseph_covariance(P, K, H, R), (n, n), "joseph_covariance")
    if relerr(got, emp) > 0.03:
        pytest.fail(f"result\n{fmt(got)}\ndiffers from the Monte Carlo covariance\n{fmt(emp)}",
                    pytrace=False)


def _cv(dt):
    F = np.array([[1.0, dt], [0.0, 1.0]])
    return F


def test_kalman_filter_shapes():
    """kalman_filter returns arrays of the documented shapes, with xs[0] = x0"""
    F = _cv(0.5)
    H = np.array([[1.0, 0.0]])
    Q = np.diag([1e-3, 1e-2])
    R = np.array([[0.25]])
    x0, P0 = np.array([0.0, 1.0]), np.diag([1.0, 1.0])
    zs = RNG.normal(size=(12, 1))
    out = ws.kalman_filter(x0, P0, F, Q, H, R, zs)
    xs, Ps, nus, Ss = _unpack4(out, "kalman_filter")
    xs = arr(xs, (13, 2), "xs")
    Ps = arr(Ps, (13, 2, 2), "Ps")
    arr(nus, (12, 1), "innovations")
    arr(Ss, (12, 1, 1), "S")
    if not (np.allclose(xs[0], x0) and np.allclose(Ps[0], P0)):
        pytest.fail("xs[0], Ps[0] must be x0, P0 (no measurement at k = 0)", pytrace=False)
    # first step by hand: predict, then update with zs[0]
    xp, Pp = F @ x0, F @ P0 @ F.T + Q
    x1, P1 = _info_update(xp, Pp, zs[0], H, R)
    if not (np.allclose(xs[1], x1, atol=1e-10) and np.allclose(Ps[1], P1, atol=1e-10)):
        pytest.fail("xs[1], Ps[1] are not predict-then-update with zs[0]. "
                    "zs[0] belongs to t = dt.", pytrace=False)


def test_kalman_filter_equals_batch_wls():
    """with Q = 0, the Kalman filter equals batch weighted least squares at every step"""
    rng = np.random.default_rng(12)
    n, N = 3, 25
    F = sla.expm(0.2 * np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [-0.5, -0.2, -0.3]]))
    H = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    R = np.array([[0.3, 0.05], [0.05, 0.2]])
    x0, P0 = rng.normal(size=n), rand_spd(n, rng, scale=4.0)
    x_true = x0 + np.linalg.cholesky(P0) @ rng.standard_normal(n)
    zs = []
    x = x_true.copy()
    for _ in range(N):
        x = F @ x
        zs.append(H @ x + np.linalg.cholesky(R) @ rng.standard_normal(2))
    zs = np.array(zs)
    xs, Ps, _, _ = _unpack4(ws.kalman_filter(x0, P0, F, np.zeros((n, n)), H, R, zs),
                            "kalman_filter")
    xs = arr(xs, (N + 1, n), "xs")
    Ps = arr(Ps, (N + 1, n, n), "Ps")
    # batch: estimate x(0) from the prior and z_1..z_k, then map to step k
    Rinv = np.linalg.inv(R)
    Y = np.linalg.inv(P0)
    b = Y @ x0
    Fk = np.eye(n)
    for k in range(1, N + 1):
        Fk = F @ Fk
        Hk = H @ Fk
        Y = Y + Hk.T @ Rinv @ Hk
        b = b + Hk.T @ Rinv @ zs[k - 1]
        P0k = np.linalg.inv(Y)
        x_ref = Fk @ P0k @ b
        P_ref = Fk @ P0k @ Fk.T
        if relerr(xs[k], x_ref) > 1e-8 or relerr(Ps[k], P_ref) > 1e-7:
            pytest.fail(f"step k = {k}: filter and batch least squares differ "
                        f"(x: {fmt(xs[k])} vs {fmt(x_ref)})", pytrace=False)


def test_kalman_filter_steady_state():
    """the posterior covariance converges to the Riccati (DARE) steady state"""
    dt = 0.1
    F = _cv(dt)
    q = 0.5
    Q = q * np.array([[dt ** 3 / 3, dt ** 2 / 2], [dt ** 2 / 2, dt]])
    H = np.array([[1.0, 0.0]])
    R = np.array([[0.04]])
    zs = np.zeros((400, 1))
    _, Ps, _, Ss = _unpack4(ws.kalman_filter(np.zeros(2), np.diag([100.0, 100.0]), F, Q, H, R, zs),
                            "kalman_filter")
    Ps = arr(Ps, (401, 2, 2), "Ps")
    Pm = sla.solve_discrete_are(F.T, H.T, Q, R)          # steady prior covariance
    Pplus = Pm - Pm @ H.T @ np.linalg.solve(H @ Pm @ H.T + R, H @ Pm)
    if relerr(Ps[-1], Pplus) > 1e-6:
        pytest.fail(f"final P\n{fmt(Ps[-1])}\ndiffers from the steady state\n{fmt(Pplus)}",
                    pytrace=False)
    Ss = arr(Ss, (400, 1, 1), "S")
    if relerr(Ss[-1], H @ Pm @ H.T + R) > 1e-6:
        pytest.fail("the final S does not match the steady state", pytrace=False)
