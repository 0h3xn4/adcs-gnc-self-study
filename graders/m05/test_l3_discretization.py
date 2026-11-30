"""Grader m05.L3 - Continuous-to-discrete models.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.signal import cont2discrete

from graders.m05._support import arr, fmt, pair, rand_spd, relerr, ws

RNG = np.random.default_rng(503)


def _stable_A(n, rng):
    A = rng.normal(size=(n, n))
    return A - (np.abs(np.linalg.eigvals(A).real).max() + 0.3) * np.eye(n)


def _lyap_ref(A, G, Qc, dt):
    """Independent reference: integrate dP/dt = A P + P A^T + G Qc G^T from P = 0, and
    dPhi/dt = A Phi from Phi = I, with an adaptive ODE solver."""
    n = A.shape[0]
    GQG = G @ Qc @ G.T

    def f(_, y):
        Phi = y[:n * n].reshape(n, n)
        P = y[n * n:].reshape(n, n)
        return np.concatenate([(A @ Phi).ravel(), (A @ P + P @ A.T + GQG).ravel()])

    y0 = np.concatenate([np.eye(n).ravel(), np.zeros(n * n)])
    sol = solve_ivp(f, (0.0, dt), y0, method="DOP853", rtol=1e-12, atol=1e-14)
    return sol.y[:n * n, -1].reshape(n, n), sol.y[n * n:, -1].reshape(n, n)


def _pinv_q(Phi, Qd):
    return np.linalg.solve(Phi, Qd)


def test_zoh_matches_reference():
    """discretize_zoh matches scipy's zero-order hold"""
    for n, m in [(1, 1), (2, 1), (3, 2), (4, 2)]:
        A = RNG.normal(size=(n, n))
        B = RNG.normal(size=(n, m))
        dt = float(RNG.uniform(0.05, 0.8))
        Phi, Gam = pair(ws.discretize_zoh(A, B, dt), "discretize_zoh")
        Phi = arr(Phi, (n, n), "Phi")
        Gam = arr(Gam, (n, m), "Gamma")
        Ad, Bd, *_ = cont2discrete((A, B, np.eye(n), np.zeros((n, m))), dt, method="zoh")
        if not np.allclose(Phi, Ad, rtol=1e-10, atol=1e-12):
            hint = "  It looks like I + A dt." if np.allclose(Phi, np.eye(n) + A * dt) else ""
            pytest.fail(f"n = {n}, dt = {dt:.3f}: wrong Phi.{hint}", pytrace=False)
        if not np.allclose(Gam, Bd, rtol=1e-10, atol=1e-12):
            hint = "  It looks like B dt." if np.allclose(Gam, B * dt) else ""
            pytest.fail(f"n = {n}, dt = {dt:.3f}: wrong Gamma.{hint}", pytrace=False)


def test_zoh_singular_A():
    """discretize_zoh works for a singular A (double integrator)"""
    A = np.array([[0.0, 1.0], [0.0, 0.0]])
    B = np.array([[0.0], [1.0]])
    for dt in (0.01, 0.5, 2.0):
        Phi, Gam = pair(ws.discretize_zoh(A, B, dt), "discretize_zoh")
        Phi = arr(Phi, (2, 2), "Phi")
        Gam = arr(Gam, (2, 1), "Gamma")
        if not (np.allclose(Phi, [[1, dt], [0, 1]], atol=1e-12)
                and np.allclose(Gam, [[dt ** 2 / 2], [dt]], atol=1e-12)):
            pytest.fail(f"dt = {dt}: Phi = {fmt(Phi)}, Gamma = {fmt(Gam.ravel())} are wrong",
                        pytrace=False)


def test_van_loan_double_integrator():
    """van_loan reproduces the closed-form Q_d of the double integrator"""
    A = np.array([[0.0, 1.0], [0.0, 0.0]])
    G = np.array([[0.0], [1.0]])
    for q, dt in [(1.0, 1.0), (0.3, 0.1), (5.0, 2.5), (1e-4, 0.01)]:
        Phi, Qd = pair(ws.van_loan(A, G, np.array([[q]]), dt), "van_loan")
        Phi = arr(Phi, (2, 2), "Phi")
        Qd = arr(Qd, (2, 2), "Q_d")
        ref = q * np.array([[dt ** 3 / 3, dt ** 2 / 2], [dt ** 2 / 2, dt]])
        if not np.allclose(Phi, [[1, dt], [0, 1]], atol=1e-12):
            pytest.fail(f"dt = {dt}: wrong Phi {fmt(Phi)}", pytrace=False)
        if relerr(Qd, ref) > 1e-10:
            hint = ""
            if relerr(Qd, q * dt * G @ G.T) < 1e-9:
                hint = "  It equals G Qc G^T dt, a first-order approximation."
            elif min(relerr(Qd, X) for X in (_pinv_q(Phi, ref), _pinv_q(Phi, ref).T,
                                              0.5 * (_pinv_q(Phi, ref) + _pinv_q(Phi, ref).T))) < 1e-9:
                hint = "  It equals Phi^-1 Q_d (or its symmetric part)."
            pytest.fail(f"q = {q}, dt = {dt}: Q_d = {fmt(Qd)}.{hint}", pytrace=False)


def test_van_loan_general():
    """van_loan matches an ODE solution of the covariance equation (random systems)"""
    rng = np.random.default_rng(31)
    for n, p in [(2, 1), (3, 2), (4, 4), (5, 2)]:
        A = rng.normal(size=(n, n))
        G = rng.normal(size=(n, p))
        Qc = rand_spd(p, rng)
        dt = float(rng.uniform(0.1, 1.0))
        Phi, Qd = pair(ws.van_loan(A, G, Qc, dt), "van_loan")
        Phi = arr(Phi, (n, n), "Phi")
        Qd = arr(Qd, (n, n), "Q_d")
        Phi_ref, Q_ref = _lyap_ref(A, G, Qc, dt)
        if relerr(Phi, Phi_ref) > 1e-8:
            hint = "  It equals Phi^T." if relerr(Phi, Phi_ref.T) < 1e-8 else ""
            pytest.fail(f"n = {n}: wrong Phi.{hint}", pytrace=False)
        if relerr(Qd, Q_ref) > 1e-8:
            hint = ""
            X = _pinv_q(Phi_ref, Q_ref)
            if min(relerr(Qd, Y) for Y in (X, X.T, 0.5 * (X + X.T))) < 1e-6:
                hint = "  It equals Phi^-1 Q_d (or its symmetric part)."
            pytest.fail(f"n = {n}, dt = {dt:.3f}: Q_d differs from the reference.{hint}",
                        pytrace=False)
        if np.abs(Qd - Qd.T).max() > 1e-12 * np.abs(Qd).max():
            pytest.fail("Q_d is not symmetric", pytrace=False)


def test_van_loan_semigroup():
    """van_loan: two steps of dt give the same Q_d as one step of 2 dt"""
    rng = np.random.default_rng(32)
    A = _stable_A(3, rng)
    G = rng.normal(size=(3, 2))
    Qc = rand_spd(2, rng)
    dt = 0.4
    Phi1, Q1 = pair(ws.van_loan(A, G, Qc, dt), "van_loan")
    Phi2, Q2 = pair(ws.van_loan(A, G, Qc, 2 * dt), "van_loan")
    Phi1, Q1 = arr(Phi1, (3, 3), "Phi"), arr(Q1, (3, 3), "Q_d")
    Phi2, Q2 = arr(Phi2, (3, 3), "Phi"), arr(Q2, (3, 3), "Q_d")
    if relerr(Phi1 @ Phi1, Phi2) > 1e-10:
        pytest.fail("Phi(2 dt) != Phi(dt)^2", pytrace=False)
    if relerr(Phi1 @ Q1 @ Phi1.T + Q1, Q2) > 1e-9:
        pytest.fail("Phi Q_d(dt) Phi^T + Q_d(dt) != Q_d(2 dt)", pytrace=False)


def test_cv_model():
    """cv_model gives F and Q_d of the continuous white-noise-acceleration model"""
    for dim in (1, 2, 3):
        for dt, q in [(1.0, 1.0), (0.1, 2.0), (0.02, 0.05)]:
            F, Q = pair(ws.cv_model(dt, q, dim), "cv_model")
            F = arr(F, (2 * dim, 2 * dim), "F")
            Q = arr(Q, (2 * dim, 2 * dim), "Q")
            Fr = np.zeros((2 * dim, 2 * dim))
            Qr = np.zeros((2 * dim, 2 * dim))
            for i in range(dim):     # state order [p_1..p_dim, v_1..v_dim]
                p, v = i, dim + i
                Fr[p, p] = Fr[v, v] = 1.0
                Fr[p, v] = dt
                Qr[p, p], Qr[p, v], Qr[v, p], Qr[v, v] = (q * dt ** 3 / 3, q * dt ** 2 / 2,
                                                          q * dt ** 2 / 2, q * dt)
            if not np.allclose(F, Fr, atol=1e-14):
                pytest.fail(f"dim = {dim}, dt = {dt}: wrong F. State order is "
                            "[positions, velocities].", pytrace=False)
            if relerr(Q, Qr) > 1e-12:
                hint = ""
                if dim == 1 and np.allclose(Q, q * np.array([[dt ** 4 / 4, dt ** 3 / 2],
                                                             [dt ** 3 / 2, dt ** 2]])):
                    hint = ("  This is the piecewise-constant (discrete white noise) "
                            "acceleration model, not the continuous one.")
                pytest.fail(f"dim = {dim}, dt = {dt}, q = {q}: wrong Q.{hint}", pytrace=False)


def test_gauss_markov():
    """gauss_markov: exact discrete first-order Gauss-Markov process, stationary variance kept"""
    for tau, sigma, dt in [(100.0, 0.01, 0.01), (2.0, 1.5, 0.5), (1.0, 3.0, 4.0), (0.5, 0.2, 10.0)]:
        phi, qd = pair(ws.gauss_markov(tau, sigma, dt), "gauss_markov")
        phi, qd = float(phi), float(qd)
        _, Q_ref = _lyap_ref(np.array([[-1 / tau]]), np.array([[1.0]]),
                             np.array([[2 * sigma ** 2 / tau]]), dt)
        if abs(phi - np.exp(-dt / tau)) > 1e-12:
            pytest.fail(f"tau = {tau}, dt = {dt}: phi = {phi:.6g} is wrong", pytrace=False)
        if abs(qd - Q_ref[0, 0]) > 1e-9 * sigma ** 2:
            hint = ""
            if abs(qd - 2 * sigma ** 2 * dt / tau) < 1e-9 * sigma ** 2:
                hint = "  This is the small-dt approximation, not the exact value."
            pytest.fail(f"tau = {tau}, sigma = {sigma}, dt = {dt}: q_d = {qd:.6g}, "
                        f"expected {Q_ref[0, 0]:.6g}.{hint}", pytrace=False)
        if abs(phi ** 2 * sigma ** 2 + qd - sigma ** 2) > 1e-9 * sigma ** 2:
            pytest.fail("the stationary variance sigma^2 is not preserved", pytrace=False)
