"""Grader m02.L2 - Euler's equations.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from graders.m02._support import (arr, fmt, num, rand_inertia, rand_quats, ref_A_q, ref_omega_dot,
                                  ref_qdot, ws)

RNG = np.random.default_rng(202)


def test_kinetic_energy_and_momentum():
    """kinetic_energy and angular_momentum match their definitions (with and without wheels)"""
    for _ in range(100):
        I = rand_inertia(RNG)
        w, h = RNG.uniform(-1, 1, 3), RNG.uniform(-5, 5, 3)
        T = num(ws.kinetic_energy(I, w), "kinetic_energy")
        if not np.isclose(T, 0.5 * w @ I @ w, rtol=1e-12):
            hint = "  Factor 2." if np.isclose(T, w @ I @ w, rtol=1e-12) else ""
            pytest.fail(f"T: expected {0.5 * w @ I @ w:.6f}, got {T:.6f}.{hint}", pytrace=False)
        H0 = arr(ws.angular_momentum(I, w), (3,), "angular_momentum")
        if not np.allclose(H0, I @ w, rtol=1e-12, atol=1e-12):
            pytest.fail("angular_momentum without wheels is wrong", pytrace=False)
        H = arr(ws.angular_momentum(I, w, h), (3,), "angular_momentum")
        if not np.allclose(H, I @ w + h, rtol=1e-12, atol=1e-12):
            pytest.fail("angular_momentum with wheel momentum h is wrong", pytrace=False)


def _rhs(I, w, tau=None, h=None, hdot=None):
    return arr(ws.euler_rhs(I, w, torque=tau, h=h, h_dot=hdot), (3,), "euler_rhs")


def test_euler_rhs_torque_free():
    """euler_rhs is right for a torque-free body with a full (non-diagonal) inertia"""
    for _ in range(200):
        I = rand_inertia(RNG)
        w = RNG.uniform(-1, 1, 3)
        got, expected = _rhs(I, w), ref_omega_dot(I, w)
        if not np.allclose(got, expected, rtol=1e-9, atol=1e-12):
            hint = ""
            if np.allclose(got, -expected, rtol=1e-9, atol=1e-12):
                hint = "  Sign flipped."
            elif np.allclose(got, -np.cross(w, I @ w) / np.diag(I), rtol=1e-9):
                hint = "  Only the diagonal of I is used to solve for d(omega)/dt."
            pytest.fail(f"omega = {fmt(w)}: expected {fmt(expected)}, got {fmt(got)}.{hint}",
                        pytrace=False)


def test_euler_rhs_torque_and_wheels():
    """euler_rhs includes external torque, wheel momentum h and wheel acceleration h_dot"""
    for _ in range(200):
        I = rand_inertia(RNG)
        w, tau = RNG.uniform(-1, 1, 3), RNG.uniform(-0.1, 0.1, 3)
        h, hdot = RNG.uniform(-5, 5, 3), RNG.uniform(-0.1, 0.1, 3)
        got, expected = _rhs(I, w, tau, h, hdot), ref_omega_dot(I, w, tau, h, hdot)
        if not np.allclose(got, expected, rtol=1e-9, atol=1e-12):
            hint = ""
            if np.allclose(got, ref_omega_dot(I, w, tau, None, hdot), rtol=1e-9, atol=1e-12):
                hint = "  The gyroscopic coupling of the wheel momentum h is missing."
            elif np.allclose(got, ref_omega_dot(I, w, tau, h, -hdot), rtol=1e-9, atol=1e-12):
                hint = "  The h_dot term has the wrong sign."
            elif np.allclose(got, ref_omega_dot(I, w, tau, -h, hdot), rtol=1e-9, atol=1e-12):
                hint = "  The h coupling has the wrong sign."
            elif np.allclose(got, ref_omega_dot(I, w, None, h, hdot), rtol=1e-9, atol=1e-12):
                hint = "  The external torque is missing."
            pytest.fail(f"expected {fmt(expected)}, got {fmt(got)}.{hint}", pytrace=False)


def _integrate(I, q0, w0, t_final, h_fn=None, hdot_fn=None, tauN=None):
    """Integrate with the LEARNER's euler_rhs and reference kinematics."""
    def f(t, x):
        q, w = x[:4], x[4:]
        A = ref_A_q(q)
        tau = None if tauN is None else A @ tauN
        h = None if h_fn is None else h_fn(t)
        hd = None if hdot_fn is None else hdot_fn(t)
        return np.r_[ref_qdot(q, w), _rhs(I, w, tau, h, hd)]
    return solve_ivp(f, (0, t_final), np.r_[q0, w0], method="DOP853", rtol=1e-11, atol=1e-12,
                     dense_output=True)


def test_inertial_momentum_conserved():
    """with euler_rhs, the inertial angular momentum vector H_N stays constant (torque-free)"""
    for _ in range(3):
        I = rand_inertia(RNG, 5, 20)
        q0, w0 = rand_quats(1, RNG)[0], RNG.uniform(-0.5, 0.5, 3)
        sol = _integrate(I, q0, w0, 40.0)
        H0 = ref_A_q(q0).T @ I @ w0
        for t in np.linspace(0, 40, 9):
            x = sol.sol(t)
            HN = ref_A_q(x[:4]).T @ I @ x[4:]
            err = np.linalg.norm(HN - H0) / np.linalg.norm(H0)
            if err > 1e-7:
                pytest.fail(f"|H_N(t) - H_N(0)| / |H_N(0)| = {err:.1e} at t = {t:.0f} s: "
                            "the inertial angular momentum is not conserved", pytrace=False)


def test_momentum_with_wheels_and_torque():
    """with wheels and an inertially fixed torque, dH_N/dt equals the torque"""
    I = rand_inertia(RNG, 5, 20)
    q0, w0 = rand_quats(1, RNG)[0], RNG.uniform(-0.3, 0.3, 3)
    a, f = RNG.uniform(-2, 2, 3), RNG.uniform(0.2, 1.0, 3)
    tauN = RNG.uniform(-0.02, 0.02, 3)
    def h_fn(t):
        return a * np.sin(f * t)
    def hdot_fn(t):
        return a * f * np.cos(f * t)
    sol = _integrate(I, q0, w0, 30.0, h_fn, hdot_fn, tauN)
    H0 = ref_A_q(q0).T @ (I @ w0 + h_fn(0.0))
    for t in np.linspace(0, 30, 7):
        x = sol.sol(t)
        HN = ref_A_q(x[:4]).T @ (I @ x[4:] + h_fn(t))
        expected = H0 + tauN * t
        err = np.linalg.norm(HN - expected) / np.linalg.norm(H0)
        if err > 1e-7:
            pytest.fail(f"total H_N at t = {t:.0f} s is off by {err:.1e} (relative): momentum "
                        "exchange with the wheels or the torque is not consistent", pytrace=False)


def _num_k(I, axis, Om):
    """Eigenvalues of the numerically linearised Euler equations about a pure spin."""
    w0 = np.zeros(3)
    w0[axis] = Om
    eps = 1e-6
    J = np.column_stack([(ref_omega_dot(I, w0 + eps * e) - ref_omega_dot(I, w0 - eps * e))
                         / (2 * eps) for e in np.eye(3)])
    lam = np.linalg.eigvals(J)
    lam = lam[np.argsort(-np.abs(lam))][:2]          # drop the zero along the spin axis
    return float(np.real(lam[0] * lam[1]))


def test_spin_k():
    """spin_k equals -lambda^2 from the eigenvalues of the linearised equations"""
    for _ in range(100):
        mom = RNG.uniform(1, 20, 3)
        axis, Om = int(RNG.integers(0, 3)), RNG.uniform(-2, 2)
        # eigenvalues +-i sqrt(k) (product k) or +-sqrt(-k) (product k as well)
        expected = _num_k(np.diag(mom), axis, Om)
        got = num(ws.spin_k(mom, axis, Om), "spin_k")
        if not np.isclose(got, expected, rtol=1e-5, atol=1e-8):
            hint = "  Sign flipped." if np.isclose(got, -expected, rtol=1e-5) else ""
            pytest.fail(f"moments = {fmt(mom)}, axis = {axis}, Omega = {Om:.3f}: expected "
                        f"{expected:.5f}, got {got:.5f}.{hint}", pytrace=False)


def test_spin_stable_rigid():
    """spin_stable (rigid body): major and minor axis stable, intermediate unstable"""
    for _ in range(60):
        mom = RNG.permutation(np.sort(RNG.uniform(1, 20, 3)) + [0, 0.5, 1.0])
        for axis in range(3):
            expected = mom[axis] != np.median(mom)
            if bool(ws.spin_stable(mom, axis)) != expected:
                pytest.fail(f"moments = {fmt(mom)}, axis = {axis} (rigid): expected "
                            f"{'stable' if expected else 'unstable'}", pytrace=False)


def test_spin_stable_dissipation():
    """spin_stable with energy dissipation: only the major axis is stable"""
    for _ in range(60):
        mom = RNG.permutation(np.sort(RNG.uniform(1, 20, 3)) + [0, 0.5, 1.0])
        for axis in range(3):
            expected = mom[axis] == mom.max()
            if bool(ws.spin_stable(mom, axis, dissipation=True)) != expected:
                pytest.fail(f"moments = {fmt(mom)}, axis = {axis} (with dissipation): "
                            f"expected {'stable' if expected else 'unstable'}", pytrace=False)


def test_polhode_axis():
    """polhode_axis agrees with a simulated torque-free motion"""
    tested = set()
    for _ in range(30):
        mom = RNG.permutation(np.sort(RNG.uniform(1, 20, 3)) + [0, 1.0, 2.0])
        w0 = RNG.uniform(-1, 1, 3)
        H2, T2 = np.sum((mom * w0) ** 2), np.sum(mom * w0 ** 2)
        if abs(H2 / T2 - np.median(mom)) < 0.1 * np.median(mom):
            continue                                 # too close to the separatrix
        T = 100 / np.linalg.norm(w0)
        a = (mom[[1, 2, 0]] - mom[[2, 0, 1]]) / mom      # torque-free Euler, principal axes
        sol = solve_ivp(lambda t, w: a * w[[1, 2, 0]] * w[[2, 0, 1]], (0, T), w0,
                        rtol=1e-8, atol=1e-10, t_eval=np.linspace(0, T, 3000))
        # the encircled axis is the one whose rate component never changes sign
        keeps = [i for i in range(3) if np.all(np.sign(sol.y[i]) == np.sign(w0[i]))]
        if len(keeps) != 1:
            continue                                 # not enough cycles simulated
        expected = keeps[0]
        tested.add("major" if mom[expected] == mom.max() else "minor")
        got = int(ws.polhode_axis(mom, w0))
        if got != expected:
            pytest.fail(f"moments = {fmt(mom)}, omega = {fmt(w0)}: the polhode encircles axis "
                        f"{expected}, got {got}", pytrace=False)
    assert tested == {"major", "minor"}, "grader self-check: both polhode families must be tested"
