"""Grader m07.L1 - Linear systems.  SPOILER WARNING: see graders/README.md."""

import control
import numpy as np
import pytest

from graders.m07._support import arr, fail, fmt, ws, reseed  # noqa: F401 (autouse fixture)

RNG = np.random.default_rng(701)


# ---- linearize ---------------------------------------------------------------

def _test_system(rng, n=3, m=2):
    """A smooth nonlinear f with known Jacobians, shifted to an equilibrium."""
    a = rng.uniform(1.0, 5.0, n)
    b = rng.uniform(-2.0, 2.0, (n, n))
    c = rng.uniform(-2.0, 2.0, (n, m))
    x0 = rng.uniform(-1, 1, n)
    u0 = rng.uniform(-1, 1, m)

    def g(x, u):
        return np.sin(a * x) + b @ (x ** 3) / 3.0 + np.exp(0.5 * x) * (c @ np.tanh(u))

    g0 = g(x0, u0)

    def f(x, u):
        return g(np.asarray(x, float), np.asarray(u, float)) - g0

    A = np.diag(a * np.cos(a * x0)) + b * (x0 ** 2) + np.diag(0.5 * np.exp(0.5 * x0) * (c @ np.tanh(u0)))
    B = (np.exp(0.5 * x0)[:, None] * c) * (1 - np.tanh(u0) ** 2)[None, :]
    return f, x0, u0, A, B


def test_linearize_A():
    """linearize: A matches the analytic Jacobian to 1e-8"""
    for _ in range(30):
        f, x0, u0, A, _ = _test_system(RNG)
        A_got, _ = ws.linearize(f, x0, u0)
        A_got = arr(A_got, A.shape, "A")
        err = np.abs(A_got - A).max()
        if err > 1e-8:
            hint = ""
            if np.abs(A_got.T - A).max() < 1e-6:
                hint = "  It looks transposed: column j must be df/dx_j."
            elif err < 1e-4:
                hint = "  The error is small but too large: the difference formula is only first order or the step is badly chosen."
            fail(f"max |A error| = {err:.1e} (limit 1e-8).{hint}")


def test_linearize_B():
    """linearize: B matches the analytic Jacobian, also for m != n"""
    for n, m in [(3, 2), (2, 1), (4, 3)]:
        for _ in range(10):
            f, x0, u0, _, B = _test_system(RNG, n, m)
            _, B_got = ws.linearize(f, x0, u0)
            B_got = arr(B_got, (n, m), "B")
            err = np.abs(B_got - B).max()
            if err > 1e-8:
                fail(f"n = {n}, m = {m}: max |B error| = {err:.1e} (limit 1e-8)")


def test_linearize_rejects_non_equilibrium():
    """linearize raises ValueError away from an equilibrium"""
    f, x0, u0, _, _ = _test_system(RNG)
    try:
        ws.linearize(f, x0 + 0.3, u0)
    except ValueError:
        return
    fail("no ValueError when f(x_eq, u_eq) is not zero")


# ---- cart-pole ----------------------------------------------------------------

def _cartpole_f(M, m, L, g):
    """Nonlinear cart-pole from Lagrange's equations (complex-safe)."""
    def f(x, u):
        p, th, pd, thd = x
        F = u[0]
        Mm = np.array([[M + m, m * L * np.cos(th)], [m * L * np.cos(th), m * L ** 2]])
        rhs = np.array([F + m * L * np.sin(th) * thd ** 2, m * g * L * np.sin(th)])
        det = Mm[0, 0] * Mm[1, 1] - Mm[0, 1] * Mm[1, 0]
        pdd = (Mm[1, 1] * rhs[0] - Mm[0, 1] * rhs[1]) / det
        thdd = (-Mm[1, 0] * rhs[0] + Mm[0, 0] * rhs[1]) / det
        return np.array([pd, thd, pdd, thdd])
    return f


def _complex_step_jac(f, x0, u0, h=1e-30):
    n, m = len(x0), len(u0)
    A = np.zeros((n, n))
    B = np.zeros((n, m))
    for i in range(n):
        dx = np.zeros(n, complex)
        dx[i] = 1j * h
        A[:, i] = f(x0 + dx, u0.astype(complex)).imag / h
    for j in range(m):
        du = np.zeros(m, complex)
        du[j] = 1j * h
        B[:, j] = f(x0.astype(complex), u0 + du).imag / h
    return A, B


def test_cartpole_linear():
    """cartpole_linear matches the Jacobians of the nonlinear model"""
    for M, m, L, g in [(1.0, 0.1, 0.5, 9.81), (2.5, 0.8, 1.2, 9.81), (0.7, 0.3, 0.3, 3.71)]:
        A, B = ws.cartpole_linear(M, m, L, g)
        A, B = arr(A, (4, 4), "A"), arr(B, (4, 1), "B")
        A_ref, B_ref = _complex_step_jac(_cartpole_f(M, m, L, g), np.zeros(4), np.zeros(1))
        if not np.allclose(A, A_ref, atol=1e-9):
            hint = ""
            if np.allclose(A[2:, 1], -A_ref[2:, 1], atol=1e-9):
                hint = "  The theta column has the wrong sign: is theta measured from UPRIGHT?"
            elif not np.allclose(A[:2], A_ref[:2], atol=1e-9):
                hint = "  The kinematic rows (dp/dt, dtheta/dt) are wrong."
            fail(f"A is wrong for M={M}, m={m}, L={L}, g={g}:\n{fmt(A)}\nexpected\n{fmt(A_ref)}.{hint}")
        if not np.allclose(B, B_ref, atol=1e-9):
            fail(f"B is wrong for M={M}, m={m}, L={L}: got {fmt(B.ravel())}, "
                 f"expected {fmt(B_ref.ravel())}")


# ---- stability ------------------------------------------------------------------

def test_is_stable_continuous():
    """is_stable: continuous-time cases, including marginal ones"""
    cases = {
        "a stable focus": (np.array([[-0.1, 2.0], [-2.0, -0.1]]), True),
        "an unstable focus": (np.array([[0.05, 2.0], [-2.0, 0.05]]), False),
        "a pure oscillator (eigenvalues on the imaginary axis)": (np.array([[0.0, 1.0], [-4.0, 0.0]]), False),
        "a double integrator": (np.array([[0.0, 1.0], [0.0, 0.0]]), False),
        "a stable node with all |eigenvalues| > 1": (np.diag([-2.0, -3.0, -5.0]), True),
        "a stable non-symmetric 3x3": (np.array([[-1.0, 50.0, 0.0], [0.0, -2.0, 30.0], [0.0, 0.0, -0.5]]), True),
    }
    for name, (A, expected) in cases.items():
        got = ws.is_stable(A)
        if bool(got) != expected:
            fail(f"is_stable is {bool(got)} for {name}; expected {expected}.")
    for _ in range(50):
        A = RNG.normal(size=(4, 4))
        expected = bool(np.all(np.linalg.eigvals(A).real < 0))
        if bool(ws.is_stable(A)) != expected:
            fail(f"wrong result for a random 4x4 matrix with eigenvalues {fmt(np.linalg.eigvals(A))}")


def test_is_stable_discrete():
    """is_stable(discrete=True): eigenvalues inside the unit circle"""
    cases = {
        "a discrete stable system with negative eigenvalues": (np.diag([-0.5, -0.9]), True),
        "x[k+1] = 1.0 x[k] (marginal)": (np.eye(1), False),
        "x[k+1] = -1.01 x[k]": (np.array([[-1.01]]), False),
        "a rotation by 0.3 rad scaled by 0.99": (0.99 * np.array([[np.cos(.3), -np.sin(.3)], [np.sin(.3), np.cos(.3)]]), True),
        "a triangular matrix with eigenvalues 0.5 and 0.3": (np.array([[0.5, 0.2], [0.0, 0.3]]), True),
    }
    for name, (A, expected) in cases.items():
        got = ws.is_stable(A, discrete=True)
        if bool(got) != expected:
            hint = ""
            if np.all(np.linalg.eigvals(A).real < 0) == bool(got):
                hint = "  It looks like the continuous-time test was used."
            fail(f"is_stable(discrete=True) is {bool(got)} for {name}; expected {expected}.{hint}")


# ---- transfer function ------------------------------------------------------------

def _rand_siso(rng, n, with_d=True):
    A = rng.normal(size=(n, n))
    B = rng.normal(size=(n, 1))
    C = rng.normal(size=(1, n))
    D = rng.normal(size=(1, 1)) if with_d else np.zeros((1, 1))
    return A, B, C, D


def test_ss_to_tf_frequency_response():
    """ss_to_tf: num/den equals C (sI - A)^-1 B + D at random complex s"""
    for n in [1, 2, 3, 4, 5]:
        for with_d in (False, True):
            A, B, C, D = _rand_siso(RNG, n, with_d)
            num, den = ws.ss_to_tf(A, B, C, D)
            num, den = arr(num, name="num").ravel(), arr(den, name="den").ravel()
            for s in RNG.normal(size=5) + 1j * RNG.normal(size=5) * 2:
                G = (C @ np.linalg.solve(s * np.eye(n) - A, B) + D)[0, 0]
                got = np.polyval(num, s) / np.polyval(den, s)
                if abs(got - G) > 1e-7 * max(1, abs(G)):
                    hint = ""
                    if with_d and abs(got - G + D[0, 0]) < 1e-6 * max(1, abs(G)):
                        hint = "  The feedthrough D is missing."
                    fail(f"n = {n}: G({s:.2f}) = {G:.5f}, your num/den gives {got:.5f}.{hint}")


def test_ss_to_tf_coefficients():
    """ss_to_tf: monic den of length n+1 and num of length n+1 (vs python-control)"""
    for n in [2, 3, 4]:
        A, B, C, D = _rand_siso(RNG, n)
        num, den = ws.ss_to_tf(A, B, C, D)
        num, den = arr(num, name="num").ravel(), arr(den, name="den").ravel()
        if den.size != n + 1 or num.size != n + 1:
            fail(f"n = {n}: len(num) = {num.size}, len(den) = {den.size}; both must be n + 1 = {n + 1}")
        if abs(den[0] - 1) > 1e-12:
            fail(f"den is not monic: den[0] = {den[0]:.4g}")
        G = control.ss2tf(A, B, C, D)
        rn = np.asarray(G.num[0][0], float)
        rd = np.asarray(G.den[0][0], float)
        rn, rd = rn / rd[0], rd / rd[0]
        rn = np.r_[np.zeros(n + 1 - rn.size), rn]
        if not np.allclose(den, rd, atol=1e-8):
            fail(f"den = {fmt(den)}, expected {fmt(rd)} (characteristic polynomial of A)")
        if not np.allclose(num, rn, atol=1e-8):
            fail(f"num = {fmt(num)}, expected {fmt(rn)}")


# ---- step metrics ------------------------------------------------------------------

def _step(sys, T):
    t = np.linspace(0, T, 4001)
    resp = control.step_response(sys, t)
    return resp.time, np.squeeze(resp.outputs)


def test_step_metrics_vs_control():
    """step_metrics agrees with control.step_info on sampled responses"""
    s = control.tf("s")
    systems = [
        ("2nd order, zeta = 0.2", 4 / (s ** 2 + 0.8 * s + 4), 40),
        ("2nd order, zeta = 0.5", 9 / (s ** 2 + 3 * s + 9), 15),
        ("2nd order, zeta = 0.9", 1 / (s ** 2 + 1.8 * s + 1), 20),
        ("overdamped 3rd order", 6 / ((s + 1) * (s + 2) * (s + 3)), 20),
        ("with a zero, gain 2.5", 2.5 * 2 * (0.5 * s + 1) / (s ** 2 + 1.2 * s + 2), 30),
        ("negative gain", -3 * 1 / (s ** 2 + s + 1), 40),
    ]
    for name, sys, T in systems:
        t, y = _step(sys, T)
        ref = control.step_info(y, timepts=t, final_output=y[-1])
        got = ws.step_metrics(t, y)
        if not isinstance(got, dict):
            fail("step_metrics must return a dict")
        dt = t[1] - t[0]
        for key, rkey, tol in [("rise_time", "RiseTime", 1.01 * dt),
                               ("overshoot_pct", "Overshoot", 1e-6),
                               ("settling_time", "SettlingTime", 1.01 * dt)]:
            if key not in got:
                fail(f"key {key!r} is missing")
            if not abs(float(got[key]) - ref[rkey]) <= tol:
                hint = ""
                if key == "overshoot_pct" and abs(float(got[key]) * 100 - ref[rkey]) < 1e-3:
                    hint = "  It looks like a fraction, not a percentage."
                if key == "settling_time":
                    hint = "  Check the 2 % band and that the response must stay inside it."
                fail(f"{name}: {key} = {float(got[key]):.4f}, expected {ref[rkey]:.4f}.{hint}")


def test_step_overshoot_analytic():
    """step_metrics: overshoot of a 2nd-order system matches exp(-zeta pi / sqrt(1 - zeta^2))"""
    for zeta in [0.1, 0.3, 0.6]:
        wn = RNG.uniform(1, 5)
        sys = control.tf([wn ** 2], [1, 2 * zeta * wn, wn ** 2])
        t = np.linspace(0, 12 / (zeta * wn), 60001)
        y = np.squeeze(control.step_response(sys, t).outputs)
        expected = 100 * np.exp(-zeta * np.pi / np.sqrt(1 - zeta ** 2))
        got = float(ws.step_metrics(t, y)["overshoot_pct"])
        if abs(got - expected) > 1e-3 * expected:
            fail(f"zeta = {zeta}: overshoot {got:.3f} %, expected {expected:.3f} %")
