"""Grader m05.L1 - Random vectors and least squares.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
import scipy.linalg as sla
from scipy import stats

from graders.m05._support import arr, fmt, pair, rand_spd, relerr, ws

RNG = np.random.default_rng(501)


def test_sample_mean_cov():
    """sample_mean_cov gives the sample mean and the unbiased sample covariance"""
    for n_dim, n_samp in [(1, 7), (2, 5), (3, 40), (4, 300)]:
        X = RNG.normal(size=(n_samp, n_dim)) @ RNG.normal(size=(n_dim, n_dim)) + RNG.normal(size=n_dim)
        m, P = pair(ws.sample_mean_cov(X), "sample_mean_cov")
        m = arr(m, (n_dim,), "mean")
        P = arr(P, (n_dim, n_dim), "covariance")
        if not np.allclose(m, X.mean(axis=0), atol=1e-12):
            pytest.fail(f"wrong mean for {n_samp} samples of dimension {n_dim}", pytrace=False)
        ref = np.atleast_2d(np.cov(X, rowvar=False, ddof=1))
        if not np.allclose(P, ref, rtol=1e-10, atol=1e-12):
            hint = ""
            if np.allclose(P, np.atleast_2d(np.cov(X, rowvar=False, ddof=0)), rtol=1e-10, atol=1e-12):
                hint = "  Your result is the biased estimate (divided by N)."
            elif np.allclose(P, (X.T @ X) / (n_samp - 1), rtol=1e-10):
                hint = "  The mean is not removed."
            pytest.fail(f"wrong covariance for {n_samp} samples of dimension {n_dim}.{hint}",
                        pytrace=False)


def test_transform_gaussian_closed_form():
    """transform_gaussian propagates mean and covariance through y = A x + b"""
    for shape in [(2, 3), (3, 3), (1, 4), (4, 2)]:
        A = RNG.normal(size=shape)
        m = RNG.normal(size=shape[1])
        P = rand_spd(shape[1], RNG)
        b = RNG.normal(size=shape[0])
        my, Py = pair(ws.transform_gaussian(m, P, A, b), "transform_gaussian")
        my = arr(my, (shape[0],), "mean of y")
        Py = arr(Py, (shape[0], shape[0]), "covariance of y")
        # reference: covariance of the stacked linear map, element by element
        ref = np.array([[sum(A[i, k] * P[k, l] * A[j, l] for k in range(shape[1])
                             for l in range(shape[1])) for j in range(shape[0])]
                        for i in range(shape[0])])
        if not np.allclose(my, A @ m + b, atol=1e-12):
            pytest.fail(f"wrong mean of y for A of shape {shape}", pytrace=False)
        if not np.allclose(Py, ref, atol=1e-12):
            pytest.fail(f"wrong covariance of y for A of shape {shape}", pytrace=False)
    my, _ = pair(ws.transform_gaussian(m, P, A), "transform_gaussian")
    if not np.allclose(arr(my, (shape[0],), "mean of y"), A @ m, atol=1e-12):
        pytest.fail("with b omitted (b=None), the mean of y must be A m", pytrace=False)


def test_transform_gaussian_monte_carlo():
    """transform_gaussian agrees with a Monte Carlo simulation (200 000 samples)"""
    A = np.array([[1.0, 2.0, 0.0], [0.5, -1.0, 3.0]])
    m = np.array([1.0, -2.0, 0.5])
    P = np.array([[2.0, 0.6, 0.1], [0.6, 1.0, -0.3], [0.1, -0.3, 0.5]])
    X = stats.multivariate_normal(m, P).rvs(200_000, random_state=7)
    Y = X @ A.T
    my, Py = pair(ws.transform_gaussian(m, P, A), "transform_gaussian")
    Py = arr(Py, (2, 2), "covariance of y")
    emp = np.cov(Y, rowvar=False)
    if relerr(Py, emp) > 0.02:
        pytest.fail(f"covariance {fmt(Py)} differs from Monte Carlo {fmt(emp)}", pytrace=False)


def test_gaussian_samples_statistics():
    """gaussian_samples draws samples with the requested mean and covariance"""
    for P in [np.array([[4.0, 3.8], [3.8, 4.0]]),
              np.array([[1.0, -0.9, 0.3], [-0.9, 2.0, 0.5], [0.3, 0.5, 3.0]]),
              rand_spd(4, RNG, scale=10.0, cond=1e3)]:
        n = P.shape[0]
        m = RNG.normal(size=n) * 5
        X = arr(ws.gaussian_samples(m, P, 200_000, np.random.default_rng(11)),
                (200_000, n), "gaussian_samples")
        mean = X.mean(axis=0)
        Lref = sla.cholesky(P, lower=True)
        if np.abs(sla.solve_triangular(Lref, mean - m, lower=True)).max() > 0.02:
            pytest.fail(f"sample mean {fmt(mean)} is far from m = {fmt(m)}", pytrace=False)
        # whitened sample covariance must be close to I. Bound 0.025: about 8 sigma for
        # a diagonal element (sigma = sqrt(2/N) = 0.0032) and 11 sigma off the diagonal
        # (sigma = sqrt(1/N) = 0.0022), N = 200 000
        Z = sla.solve_triangular(Lref, (X - m).T, lower=True)
        C = np.cov(Z)
        if np.abs(C - np.eye(n)).max() > 0.025:
            emp = np.cov(X, rowvar=False)
            hint = ""
            if np.allclose(emp, Lref.T @ Lref, rtol=0.03, atol=0.03 * np.abs(P).max()):
                hint = "  The sample covariance equals L^T L instead of L L^T."
            elif np.allclose(emp, np.diag(np.diag(P)), rtol=0.03, atol=0.03 * np.abs(P).max()):
                hint = "  The samples are uncorrelated: the off-diagonal terms are lost."
            pytest.fail(f"sample covariance\n{fmt(emp)}\ndoes not match P\n{fmt(P)}.{hint}",
                        pytrace=False)


def test_gaussian_samples_use_rng():
    """gaussian_samples uses the given generator (same seed, same samples)"""
    P = np.array([[2.0, 0.5], [0.5, 1.0]])
    a = arr(ws.gaussian_samples(np.zeros(2), P, 10, np.random.default_rng(3)), (10, 2),
            "gaussian_samples")
    b = arr(ws.gaussian_samples(np.zeros(2), P, 10, np.random.default_rng(3)), (10, 2),
            "gaussian_samples")
    c = arr(ws.gaussian_samples(np.zeros(2), P, 10, np.random.default_rng(4)), (10, 2),
            "gaussian_samples")
    if not np.array_equal(a, b):
        pytest.fail("two generators with the same seed give different samples", pytrace=False)
    if np.allclose(a, c):
        pytest.fail("generators with different seeds give the same samples", pytrace=False)


def _whitened_lstsq(H, y, W):
    S = np.real(sla.sqrtm(W))          # any square root of W gives the same solution
    x, *_ = sla.lstsq(S @ H, S @ y)
    return x


def test_wls_estimate():
    """wls estimate matches an independent least-squares solver"""
    for m_, n_ in [(5, 2), (12, 3), (30, 5), (4, 4)]:
        H = RNG.normal(size=(m_, n_))
        y = RNG.normal(size=m_)
        W = rand_spd(m_, RNG, cond=20.0)
        x, _ = pair(ws.wls(H, y, W), "wls")
        x = arr(x, (n_,), "x_hat")
        ref = _whitened_lstsq(H, y, W)
        if not np.allclose(x, ref, rtol=1e-9, atol=1e-10):
            hint = ""
            if np.allclose(x, _whitened_lstsq(H, y, np.eye(m_)), rtol=1e-6):
                hint = "  It equals the unweighted solution: W is not used."
            elif np.allclose(x, _whitened_lstsq(H, y, np.linalg.inv(W)), rtol=1e-6):
                hint = "  It equals the solution with W^-1 as the weight."
            pytest.fail(f"H is {m_}x{n_}: x_hat = {fmt(x)}, expected {fmt(ref)}.{hint}",
                        pytrace=False)


def test_wls_covariance():
    """wls returns the estimate covariance (H^T W H)^-1"""
    for m_, n_ in [(6, 2), (20, 4)]:
        H = RNG.normal(size=(m_, n_))
        W = rand_spd(m_, RNG, cond=20.0)
        _, P = pair(ws.wls(H, RNG.normal(size=m_), W), "wls")
        P = arr(P, (n_, n_), "P")
        ref = np.linalg.inv(H.T @ W @ H)
        if not np.allclose(P, ref, rtol=1e-9, atol=1e-12):
            hint = ""
            if np.allclose(P, np.linalg.inv(H.T @ H), rtol=1e-6):
                hint = "  It equals (H^T H)^-1: W is missing."
            pytest.fail(f"H is {m_}x{n_}: P differs from the reference.{hint}", pytrace=False)


def test_wls_monte_carlo():
    """wls is unbiased and its P matches the Monte Carlo spread of x_hat (3000 runs)"""
    rng = np.random.default_rng(42)
    t = np.linspace(0.0, 10.0, 25)
    H = np.column_stack([np.ones_like(t), t, 0.05 * t ** 2])
    x_true = np.array([1.0, -0.5, 0.2])
    R = np.diag(rng.uniform(0.05, 2.0, t.size))
    R[3, 4] = R[4, 3] = 0.5 * np.sqrt(R[3, 3] * R[4, 4])
    W = np.linalg.inv(R)
    Lr = np.linalg.cholesky(R)
    errs, P = [], None
    for _ in range(3000):
        y = H @ x_true + Lr @ rng.standard_normal(t.size)
        x, P = pair(ws.wls(H, y, W), "wls")
        errs.append(arr(x, (3,), "x_hat") - x_true)
    errs = np.array(errs)
    P = arr(P, (3, 3), "P")
    Lp = np.linalg.cholesky(np.linalg.inv(H.T @ W @ H))
    Z = sla.solve_triangular(Lp, errs.T, lower=True)
    if np.abs(Z.mean(axis=1)).max() > 0.08:
        pytest.fail(f"mean estimate error {fmt(errs.mean(axis=0))} is not near zero", pytrace=False)
    if np.abs(np.cov(Z) - np.eye(3)).max() > 0.1:
        pytest.fail(f"the spread of x_hat over 3000 runs\n{fmt(np.cov(errs.T))}\ndoes not match "
                    f"the optimal covariance\n{fmt(Lp @ Lp.T)}", pytrace=False)
    if relerr(P, Lp @ Lp.T) > 1e-8:
        pytest.fail("the returned P does not match the spread of the estimates", pytrace=False)


def test_wls_ill_conditioned():
    """wls stays accurate when cond(H) is about 2e7 (polynomial fit, exact data)"""
    t = np.linspace(0.0, 1.0, 40)
    H = np.vander(t, 11, increasing=True)
    rng = np.random.default_rng(9)
    for _ in range(3):
        x_true = rng.normal(size=11)
        W = np.diag(rng.uniform(0.5, 2.0, t.size))
        x, _ = pair(ws.wls(H, H @ x_true, W), "wls")
        err = np.linalg.norm(arr(x, (11,), "x_hat") - x_true) / np.linalg.norm(x_true)
        if err > 1e-7:
            pytest.fail(f"relative error {err:.1e} with data that fit exactly (limit 1e-7). "
                        "Forming H^T W H squares the condition number.", pytrace=False)
