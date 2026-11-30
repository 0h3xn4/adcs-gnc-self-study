"""Grader m05.L4 - Tuning, consistency, observability and smoothing.

SPOILER WARNING: see graders/README.md.
"""

import control
import numpy as np
import pytest
import scipy.linalg as sla
from scipy.special import gammaincinv

from graders.m05._support import arr, fmt, pair, rand_spd, relerr, ws

RNG = np.random.default_rng(504)


def _chi2_ppf(p, k):
    """Independent chi-square quantile via the inverse regularised gamma function."""
    return 2.0 * gammaincinv(k / 2.0, p)


def test_nees_single():
    """nees gives e^T P^-1 e for one error vector"""
    for n in (1, 2, 3, 6):
        P = rand_spd(n, RNG, scale=5.0, cond=1e4)
        e = RNG.normal(size=n)
        got = float(arr(ws.nees(e, P), (), "nees"))
        L = np.linalg.cholesky(P)
        w = sla.solve_triangular(L, e, lower=True)
        ref = float(w @ w)
        if abs(got - ref) > 1e-9 * max(ref, 1.0):
            hint = ""
            if abs(got - e @ P @ e) < 1e-9 * max(abs(e @ P @ e), 1.0):
                hint = "  This is e^T P e."
            elif abs(got - ref / n) < 1e-9 * ref:
                hint = "  It is divided by the dimension."
            pytest.fail(f"n = {n}: nees = {got:.6g}, expected {ref:.6g}.{hint}", pytrace=False)


def test_nees_batch():
    """nees works on stacks of errors and covariances (shape (N, n) and (N, n, n))"""
    N, n = 50, 3
    Ps = np.array([rand_spd(n, RNG) for _ in range(N)])
    es = RNG.normal(size=(N, n))
    got = arr(ws.nees(es, Ps), (N,), "nees")
    ref = np.array([e @ np.linalg.solve(P, e) for e, P in zip(es, Ps)])
    if not np.allclose(got, ref, rtol=1e-9):
        pytest.fail("batched nees differs from the one-by-one values", pytrace=False)


def test_nees_distribution():
    """nees of errors drawn from N(0, P) has mean n and variance 2n (Monte Carlo)"""
    rng = np.random.default_rng(14)
    for n in (2, 4):
        P = rand_spd(n, rng, scale=3.0, cond=100.0)
        e = rng.multivariate_normal(np.zeros(n), P, 40_000)
        vals = arr(ws.nees(e, np.broadcast_to(P, (40_000, n, n))), (40_000,), "nees")
        if abs(vals.mean() - n) > 0.05 * n or abs(vals.var() - 2 * n) > 0.1 * 2 * n:
            pytest.fail(f"n = {n}: mean {vals.mean():.3f} and variance {vals.var():.3f}; "
                        f"a chi-square with {n} dof has {n} and {2 * n}", pytrace=False)


def test_chi2_bounds():
    """chi2_bounds gives the two-sided acceptance interval of the average NEES/NIS"""
    for dof, runs, alpha in [(1, 1, 0.05), (2, 100, 0.05), (4, 50, 0.01), (6, 20, 0.05),
                             (3, 1, 0.1)]:
        lo, hi = pair(ws.chi2_bounds(dof, runs, alpha), "chi2_bounds")
        k = dof * runs
        ref = (_chi2_ppf(alpha / 2, k) / runs, _chi2_ppf(1 - alpha / 2, k) / runs)
        if not (np.isclose(float(lo), ref[0], rtol=1e-8) and np.isclose(float(hi), ref[1], rtol=1e-8)):
            hint = ""
            if np.isclose(float(lo), _chi2_ppf(alpha / 2, dof), rtol=1e-6):
                hint = "  The number of runs is not used."
            elif np.isclose(float(lo), _chi2_ppf(alpha / 2, k), rtol=1e-6):
                hint = "  These are bounds on the SUM, not on the average."
            elif np.isclose(float(lo), _chi2_ppf(alpha, k) / runs, rtol=1e-6):
                hint = "  alpha is not split between the two tails."
            pytest.fail(f"dof = {dof}, runs = {runs}, alpha = {alpha}: got ({float(lo):.4f}, "
                        f"{float(hi):.4f}), expected ({ref[0]:.4f}, {ref[1]:.4f}).{hint}",
                        pytrace=False)
    lo, _ = pair(ws.chi2_bounds(2, 100), "chi2_bounds")
    if not np.isclose(float(lo), _chi2_ppf(0.025, 200) / 100, rtol=1e-8):
        pytest.fail("the default alpha must be 0.05", pytrace=False)


def test_chi2_bounds_coverage():
    """chi2_bounds: a consistent filter's average NEES falls inside about 1 - alpha of the time"""
    rng = np.random.default_rng(15)
    dof, runs, trials = 4, 50, 4000
    lo, hi = pair(ws.chi2_bounds(dof, runs, 0.05), "chi2_bounds")
    avg = rng.chisquare(dof, size=(trials, runs)).mean(axis=1)
    inside = np.mean((avg >= float(lo)) & (avg <= float(hi)))
    if abs(inside - 0.95) > 0.015:
        pytest.fail(f"{inside:.1%} of simulated consistent runs fall inside the bounds; "
                    "expected 95%", pytrace=False)


def test_observability_matrix():
    """observability_matrix matches python-control's obsv"""
    for n, m in [(2, 1), (3, 1), (4, 2), (5, 3)]:
        F = RNG.normal(size=(n, n))
        H = RNG.normal(size=(m, n))
        got = arr(ws.observability_matrix(F, H), (n * m, n), "observability matrix")
        ref = control.obsv(F, H)
        if not np.allclose(got, ref, rtol=1e-10, atol=1e-10):
            hint = ""
            if np.allclose(got, control.obsv(F.T, H), rtol=1e-10, atol=1e-10):
                hint = "  The blocks use F^T."
            pytest.fail(f"n = {n}, m = {m}: wrong matrix.{hint}", pytrace=False)


def test_observability_rank():
    """observability_matrix has the right rank for observable and unobservable systems"""
    dt = 0.5
    F1 = np.array([[1.0, dt], [0.0, 1.0]])
    F2 = np.kron(F1, np.eye(2))      # 2-D constant velocity, state [x, y, vx, vy]
    gyro = np.array([[1.0, -dt], [0.0, 1.0]])   # angle and gyro bias
    cases = [
        ("1-D CV, position measured", F1, np.array([[1.0, 0.0]]), 2),
        ("1-D CV, velocity measured", F1, np.array([[0.0, 1.0]]), 1),
        ("2-D CV, x position only", F2, np.array([[1.0, 0.0, 0.0, 0.0]]), 2),
        ("2-D CV, both positions", F2, np.array([[1.0, 0, 0, 0], [0, 1.0, 0, 0]]), 4),
        ("angle + gyro bias, angle measured", gyro, np.array([[1.0, 0.0]]), 2),
    ]
    for name, F, H, rank in cases:
        O = arr(ws.observability_matrix(F, H), (H.shape[0] * F.shape[0], F.shape[0]),
                "observability matrix")
        if np.linalg.matrix_rank(O) != rank:
            pytest.fail(f"{name}: rank {np.linalg.matrix_rank(O)}, expected {rank}", pytrace=False)


# ---- RTS smoother --------------------------------------------------------------


def _scenario(rng, N=30, q=0.2):
    dt = 0.5
    F = np.array([[1.0, dt], [0.0, 1.0]])
    Q = q * np.array([[dt ** 3 / 3, dt ** 2 / 2], [dt ** 2 / 2, dt]])
    H = np.array([[1.0, 0.0]])
    R = np.array([[0.5]])
    x0, P0 = np.array([0.0, 1.0]), np.diag([2.0, 1.0])
    x = x0 + np.linalg.cholesky(P0) @ rng.standard_normal(2)
    zs = []
    for _ in range(N):
        x = F @ x + (np.linalg.cholesky(Q) @ rng.standard_normal(2) if q > 0 else 0)
        zs.append(H @ x + np.sqrt(R[0, 0]) * rng.standard_normal(1))
    return F, Q, H, R, x0, P0, np.array(zs)


def _filter(F, Q, H, R, x0, P0, zs):
    xs, Ps = [x0], [P0]
    x, P = x0, P0
    for z in zs:
        x, P = F @ x, F @ P @ F.T + Q
        S = H @ P @ H.T + R
        K = P @ H.T @ np.linalg.inv(S)
        x = x + K @ (z - H @ x)
        IKH = np.eye(len(x)) - K @ H
        P = IKH @ P @ IKH.T + K @ R @ K.T
        xs.append(x)
        Ps.append(P)
    return np.array(xs), np.array(Ps)


def _batch_trajectory(F, Q, H, R, x0, P0, zs):
    """Independent reference: one big weighted least-squares problem over all states
    x_0..x_N (prior, process-noise and measurement residuals)."""
    n, N = len(x0), len(zs)
    rows, rhs, weights = [], [], []

    def add(block_cols, b, cov):
        row = np.zeros((len(b), n * (N + 1)))
        for k, M in block_cols:
            row[:, k * n:(k + 1) * n] = M
        rows.append(row)
        rhs.append(b)
        weights.append(np.linalg.inv(cov))

    add([(0, np.eye(n))], x0, P0)
    for k in range(N):
        add([(k + 1, np.eye(n)), (k, -F)], np.zeros(n), Q)
        add([(k + 1, H)], zs[k], R)
    A = np.vstack(rows)
    b = np.concatenate(rhs)
    W = sla.block_diag(*weights)
    Y = A.T @ W @ A
    P = np.linalg.inv(Y)
    x = P @ (A.T @ W @ b)
    xs = x.reshape(N + 1, n)
    Ps = np.array([P[k * n:(k + 1) * n, k * n:(k + 1) * n] for k in range(N + 1)])
    return xs, Ps


def test_rts_matches_batch():
    """rts_smoother equals the batch least-squares solution over the whole trajectory"""
    rng = np.random.default_rng(21)
    for _ in range(3):
        F, Q, H, R, x0, P0, zs = _scenario(rng)
        xf, Pf = _filter(F, Q, H, R, x0, P0, zs)
        xs, Ps = pair(ws.rts_smoother(xf, Pf, F, Q), "rts_smoother")
        xs = arr(xs, xf.shape, "smoothed states")
        Ps = arr(Ps, Pf.shape, "smoothed covariances")
        xb, Pb = _batch_trajectory(F, Q, H, R, x0, P0, zs)
        bad = [k for k in range(len(xs)) if relerr(xs[k], xb[k]) > 1e-7]
        if bad:
            k = bad[0]
            hint = "  It equals the filter estimate." if np.allclose(xs[k], xf[k]) else ""
            pytest.fail(f"step k = {k}: smoothed x = {fmt(xs[k])}, expected {fmt(xb[k])}.{hint}",
                        pytrace=False)
        bad = [k for k in range(len(Ps)) if relerr(Ps[k], Pb[k]) > 1e-6]
        if bad:
            pytest.fail(f"step k = {bad[0]}: smoothed covariance differs from the batch "
                        "reference", pytrace=False)


def test_rts_no_process_noise():
    """rts_smoother with Q = 0 maps the final estimate back through F^-1"""
    rng = np.random.default_rng(22)
    F, Q, H, R, x0, P0, zs = _scenario(rng, N=15, q=0.0)
    xf, Pf = _filter(F, Q, H, R, x0, P0, zs)
    xs, Ps = pair(ws.rts_smoother(xf, Pf, F, Q), "rts_smoother")
    xs = arr(xs, xf.shape, "smoothed states")
    Ps = arr(Ps, Pf.shape, "smoothed covariances")
    Fi = np.linalg.inv(F)
    for k in range(len(xs) - 1, -1, -1):
        Fk = np.linalg.matrix_power(Fi, len(xs) - 1 - k)
        if relerr(xs[k], Fk @ xf[-1]) > 1e-8 or relerr(Ps[k], Fk @ Pf[-1] @ Fk.T) > 1e-7:
            pytest.fail(f"step k = {k}: with Q = 0 every smoothed state must be the final "
                        "estimate propagated back", pytrace=False)


def test_rts_properties():
    """rts_smoother: last step equals the filter; smoothed P never exceeds filtered P"""
    rng = np.random.default_rng(23)
    F, Q, H, R, x0, P0, zs = _scenario(rng, N=40, q=1.0)
    xf, Pf = _filter(F, Q, H, R, x0, P0, zs)
    xs, Ps = pair(ws.rts_smoother(xf, Pf, F, Q), "rts_smoother")
    xs = arr(xs, xf.shape, "smoothed states")
    Ps = arr(Ps, Pf.shape, "smoothed covariances")
    if not (np.allclose(xs[-1], xf[-1]) and np.allclose(Ps[-1], Pf[-1])):
        pytest.fail("the last smoothed step differs from the last filter step", pytrace=False)
    for k in range(len(Ps)):
        if np.linalg.eigvalsh(Pf[k] - Ps[k]).min() < -1e-10:
            pytest.fail(f"step k = {k}: smoothed P is larger than filtered P", pytrace=False)
        if np.abs(Ps[k] - Ps[k].T).max() > 1e-10:
            pytest.fail(f"step k = {k}: smoothed P is not symmetric", pytrace=False)
