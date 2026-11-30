"""Grader m07.L3 - State feedback.  SPOILER WARNING: see graders/README.md."""

import control
import numpy as np
from scipy.integrate import solve_ivp

from graders.m07._support import arr, fail, fmt, ws, reseed  # noqa: F401 (autouse fixture)

RNG = np.random.default_rng(703)


def _sorted(lam):
    lam = np.asarray(lam, complex)
    return lam[np.lexsort((lam.imag, lam.real))]


def _same_poles(a, b, rtol=1e-5):
    a, b = _sorted(a), _sorted(b)
    return a.shape == b.shape and np.all(np.abs(a - b) <= rtol * np.maximum(1, np.abs(b)))


def _rand_ctrb(rng, n, m=1):
    while True:
        A, B = rng.normal(size=(n, n)), rng.normal(size=(n, m))
        if np.linalg.cond(control.ctrb(A, B)) < 1e3:
            return A, B


def _rand_poles(rng, n):
    poles = []
    while len(poles) < n:
        if n - len(poles) >= 2 and rng.random() < 0.5:
            re, im = -rng.uniform(0.5, 3), rng.uniform(0.3, 3)
            poles += [re + 1j * im, re - 1j * im]
        else:
            poles.append(-rng.uniform(0.5, 4))
    return np.array(poles)


def test_ctrb():
    """ctrb matches control.ctrb, also with two inputs"""
    for n, m in [(2, 1), (3, 1), (4, 2)]:
        A, B = RNG.normal(size=(n, n)), RNG.normal(size=(n, m))
        got = arr(ws.ctrb(A, B), (n, n * m), "ctrb")
        if not np.allclose(got, control.ctrb(A, B), atol=1e-12):
            fail(f"n = {n}, m = {m}: wrong controllability matrix")


def test_place_siso():
    """place_siso puts eig(A - B K) at the requested poles"""
    for n in [2, 3, 4]:
        for _ in range(10):
            A, B = _rand_ctrb(RNG, n)
            poles = _rand_poles(RNG, n)
            K = arr(ws.place_siso(A, B, poles), (1, n), "K")
            got = np.linalg.eigvals(A - B @ K)
            if not _same_poles(got, poles):
                hint = ""
                if _same_poles(np.linalg.eigvals(A + B @ K), poles):
                    hint = "  These are the poles of A + B K: the sign convention is u = -K x."
                fail(f"n = {n}: eig(A - BK) = {fmt(_sorted(got))}, requested {fmt(_sorted(poles))}.{hint}")
            Kref = np.asarray(control.acker(A, B, poles)).reshape(1, n)
            if not np.allclose(K, Kref, rtol=1e-6, atol=1e-8):
                fail(f"n = {n}: K = {fmt(K)} differs from the unique SISO gain {fmt(Kref)}")


def test_place_siso_uncontrollable():
    """place_siso raises ValueError for an uncontrollable pair"""
    A = np.diag([-1.0, 2.0, -3.0])
    B = np.array([[1.0], [0.0], [1.0]])  # mode at +2 not reachable
    try:
        ws.place_siso(A, B, [-1.0, -2.0, -3.0])
    except np.linalg.LinAlgError:
        fail("got LinAlgError from a singular solve, not a ValueError with a clear reason")
    except ValueError:
        return
    fail("no ValueError for an uncontrollable (A, B)")


def _rand_lqr(rng, n, m):
    A, B = _rand_ctrb(rng, n, m)
    G = rng.normal(size=(n, n))
    Q = G @ G.T + 0.1 * np.eye(n)
    H = rng.normal(size=(m, m))
    R = H @ H.T + 0.5 * np.eye(m)
    return A, B, Q, R


def test_lqr():
    """lqr: K and P match control.lqr and P solves the Riccati equation"""
    for n, m in [(2, 1), (3, 1), (4, 2)]:
        A, B, Q, R = _rand_lqr(RNG, n, m)
        K, P = ws.lqr(A, B, Q, R)
        K, P = arr(K, (m, n), "K"), arr(P, (n, n), "P")
        Kref, Pref, _ = control.lqr(A, B, Q, R)
        res = A.T @ P + P @ A - P @ B @ np.linalg.solve(R, B.T @ P) + Q
        if np.abs(res).max() > 1e-8 * max(1, np.abs(Q).max()) or not np.allclose(P, Pref, rtol=1e-7, atol=1e-9):
            fail(f"n = {n}, m = {m}: P is not the stabilising Riccati solution")
        if not np.allclose(K, Kref, rtol=1e-7, atol=1e-9):
            hint = ""
            if np.allclose(K, B.T @ P, rtol=1e-7):
                hint = "  R^-1 is missing."
            elif np.allclose(-K, Kref, rtol=1e-7):
                hint = "  Sign: the convention is u = -K x."
            fail(f"n = {n}, m = {m}: K = {fmt(K)}, expected {fmt(Kref)}.{hint}")


def _cost_by_integration(A, B, K, Q, R, x0, T=60.0):
    Acl = A - B @ K
    n = len(x0)

    def f(t, z):
        x = z[:n]
        u = -K @ x
        return np.r_[Acl @ x, x @ Q @ x + u @ R @ u]

    sol = solve_ivp(f, (0, T), np.r_[x0, 0.0], rtol=1e-11, atol=1e-12)
    return sol.y[-1, -1]


def test_lqr_cost():
    """lqr_cost equals the integral of x'Qx + u'Ru, and inf if unstable"""
    for _ in range(4):
        A, B, Q, R = _rand_lqr(RNG, 3, 1)
        K = control.place(A, B, _rand_poles(RNG, 3) - 0.5)
        x0 = RNG.normal(size=3)
        got = float(ws.lqr_cost(A, B, K, Q, R, x0))
        ref = _cost_by_integration(A, B, K, Q, R, x0)
        if abs(got - ref) > 1e-6 * max(1, ref):
            hint = ""
            if abs(got - ref / 2) < 1e-6 * max(1, ref):
                hint = "  Factor 2 too small."
            fail(f"J = {got:.6f}, expected {ref:.6f} from numerical integration.{hint}")
    A = np.array([[0.5, 1.0], [0.0, 0.2]])
    B = np.array([[0.0], [1.0]])
    got = float(ws.lqr_cost(A, B, np.zeros((1, 2)), np.eye(2), np.eye(1), np.array([1.0, 0.0])))
    if not np.isinf(got):
        fail(f"A - BK is unstable but lqr_cost returned {got:.4g} instead of inf")


def test_lqr_is_optimal():
    """the lqr gain has a lower cost than nearby stabilising gains"""
    A, B, Q, R = _rand_lqr(RNG, 3, 1)
    K, P = ws.lqr(A, B, Q, R)
    K = arr(K, (1, 3))
    x0 = RNG.normal(size=3)
    J0 = _cost_by_integration(A, B, K, Q, R, x0)
    for _ in range(20):
        K2 = K + 0.05 * RNG.normal(size=K.shape) * np.abs(K).max()
        if np.all(np.linalg.eigvals(A - B @ K2).real < 0):
            J2 = _cost_by_integration(A, B, K2, Q, R, x0)
            if J2 < J0 - 1e-7 * J0:
                fail(f"a perturbed gain has a lower cost ({J2:.5f} < {J0:.5f}): K is not optimal")


def test_lqi_gains():
    """lqi: gains match LQR on the augmented system [x; integral of (y - r)]"""
    for n, m, p in [(2, 1, 1), (3, 1, 1), (4, 2, 2)]:
        A, B = _rand_ctrb(RNG, n, m)
        C = RNG.normal(size=(p, n))
        Aa = np.block([[A, np.zeros((n, p))], [C, np.zeros((p, p))]])
        Ba = np.vstack([B, np.zeros((p, m))])
        if np.linalg.matrix_rank(control.ctrb(Aa, Ba)) < n + p:
            continue
        Q = np.diag(RNG.uniform(0.5, 3, n + p))
        R = np.eye(m) * RNG.uniform(0.5, 2)
        Kx, Ki = ws.lqi(A, B, C, Q, R)
        Kx, Ki = arr(Kx, (m, n), "Kx"), arr(Ki, (m, p), "Ki")
        Kref, _, _ = control.lqr(Aa, Ba, Q, R)
        if not np.allclose(Kx, Kref[:, :n], rtol=1e-6, atol=1e-8) or not np.allclose(Ki, Kref[:, n:], rtol=1e-6, atol=1e-8):
            Aa2 = np.block([[A, np.zeros((n, p))], [-C, np.zeros((p, p))]])
            K2, _, _ = control.lqr(Aa2, Ba, Q, R)
            hint = ("  It matches dz/dt = r - y; the convention is dz/dt = y - r."
                    if np.allclose(Ki, K2[:, n:], rtol=1e-6) else "")
            fail(f"n = {n}, p = {p}: Kx = {fmt(Kx)}, Ki = {fmt(Ki)}; expected {fmt(Kref[:, :n])}, "
                 f"{fmt(Kref[:, n:])}.{hint}")


def test_lqi_zero_steady_state_error():
    """lqi removes the steady-state error for a step reference and a constant input disturbance"""
    A = np.array([[0.0, 1.0], [-2.0, -0.5]])
    B = np.array([[0.0], [1.0]])
    C = np.array([[1.0, 0.0]])
    Kx, Ki = ws.lqi(A, B, C, np.diag([1.0, 0.1, 4.0]), np.eye(1))
    Kx, Ki = arr(Kx, (1, 2)), arr(Ki, (1, 1))
    r, d = 1.5, 0.7

    def f(t, z):
        x, zi = z[:2], z[2:]
        u = -Kx @ x - Ki @ zi + d
        return np.r_[A @ x + B @ u, C @ x - r]

    sol = solve_ivp(f, (0, 80), np.zeros(3), rtol=1e-10, atol=1e-12)
    y = (C @ sol.y[:2, -1])[0]
    if abs(y - r) > 1e-4:
        fail(f"y(80 s) = {y:.5g} with r = {r}; the integral action does not remove the error")


def test_observer_gain():
    """observer_gain puts eig(A - L C) at the requested poles"""
    for n in [2, 3, 4]:
        for _ in range(8):
            At, Ct = _rand_ctrb(RNG, n)
            A, C = At.T, Ct.T
            poles = _rand_poles(RNG, n) * 2
            L = arr(ws.observer_gain(A, C, poles), (n, 1), "L")
            got = np.linalg.eigvals(A - L @ C)
            if not _same_poles(got, poles):
                fail(f"n = {n}: eig(A - LC) = {fmt(_sorted(got))}, requested {fmt(_sorted(poles))}")
    try:
        ws.observer_gain(np.diag([-1.0, 2.0]), np.array([[1.0, 0.0]]), [-3.0, -4.0])
    except ValueError:
        return
    fail("no ValueError for an unobservable (A, C)")


def test_observer_closed_loop():
    """observer_closed_loop: correct matrix, eigenvalues = controller poles + observer poles"""
    A, B = _rand_ctrb(RNG, 3)
    C = RNG.normal(size=(1, 3))
    pc, po = _rand_poles(RNG, 3), _rand_poles(RNG, 3) * 2
    K = np.asarray(control.acker(A, B, pc)).reshape(1, 3)
    L = np.asarray(control.acker(A.T, C.T, po)).reshape(3, 1)
    got = arr(ws.observer_closed_loop(A, B, C, K, L), (6, 6), "closed-loop matrix")
    # reference: simulate plant + observer from the definitions
    x0 = np.r_[RNG.normal(size=3), np.zeros(3)]

    def f(t, z):
        x, xh = z[:3], z[3:]
        u = -K @ xh
        y = C @ x
        return np.r_[A @ x + B @ u, A @ xh + B @ u + L @ (y - C @ xh)]

    ref = solve_ivp(f, (0, 0.5), x0, rtol=1e-12, atol=1e-12).y[:, -1]
    from scipy.linalg import expm
    mine = expm(got * 0.5) @ x0
    if not np.allclose(mine, ref, atol=1e-8):
        fail("the matrix does not reproduce the plant + observer dynamics for state [x; x_hat]")
    if not _same_poles(np.linalg.eigvals(got), np.r_[pc, po], rtol=1e-5):
        fail("the eigenvalues are not the union of the controller and observer poles")
