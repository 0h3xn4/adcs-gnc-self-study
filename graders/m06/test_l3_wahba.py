"""Grader m06.L3 - Static attitude determination.  SPOILER WARNING: see graders/README.md.

Independent reference: scipy Rotation.align_vectors(a, b) returns the ACTIVE
rotation R with a ≈ R b. With a = body vectors and b = reference vectors,
R.as_matrix() is the passive A_BN itself (no transpose), and the M&C
quaternion of A_BN is the CONJUGATE of R.as_quat(). The graders compare
matrices to avoid that trap.
"""

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as Rot

from graders.m06._support import arr, body_error, fmt, rand_quats, rand_units, ref_A_q, ws

RNG = np.random.default_rng(603)


def _noisy(b, sig, rng):
    bn = b + sig[:, None] * rng.normal(size=b.shape)
    return bn / np.linalg.norm(bn, axis=1, keepdims=True)


def _scipy_A(b, r, w):
    R, _ = Rot.align_vectors(b, r, weights=w)
    return R.as_matrix()


def _check_dcm(A, name):
    if not (np.allclose(A @ A.T, np.eye(3), atol=1e-10) and np.linalg.det(A) > 0):
        pytest.fail(f"{name} result is not a proper rotation matrix", pytrace=False)


def test_triad_noiseless():
    """triad recovers the attitude from exact vectors"""
    for q in rand_quats(200, RNG):
        A = ref_A_q(q)
        r1, r2 = rand_units(2, RNG)
        got = arr(ws.triad(A @ r1, A @ r2, r1, r2), (3, 3), "triad")
        if not np.allclose(got, A, atol=1e-10):
            hint = "  It is the transpose." if np.allclose(got, A.T, atol=1e-10) else ""
            pytest.fail(f"wrong attitude for q = {fmt(q)}.{hint}", pytrace=False)


def test_triad_unnormalised_inputs():
    """triad accepts vectors that are not unit length and not perpendicular"""
    for q in rand_quats(100, RNG):
        A = ref_A_q(q)
        r1 = rand_units(1, RNG)[0]
        r2 = np.cos(0.3) * r1 + np.sin(0.3) * rand_units(1, RNG)[0]
        s = RNG.uniform(0.1, 50, 4)
        got = arr(ws.triad(s[0] * A @ r1, s[1] * A @ r2, s[2] * r1, s[3] * r2), (3, 3), "triad")
        if not np.allclose(got, A, atol=1e-9):
            pytest.fail("wrong attitude when the inputs are scaled (not unit vectors)",
                        pytrace=False)


def test_triad_trusts_first_pair():
    """triad: with noise, A r1 is exactly parallel to b1"""
    for q in rand_quats(200, RNG):
        A = ref_A_q(q)
        r = rand_units(2, RNG)
        b = _noisy(r @ A.T, np.array([0.01, 0.05]), RNG)
        got = arr(ws.triad(b[0], b[1], r[0], r[1]), (3, 3), "triad")
        _check_dcm(got, "triad")
        if np.linalg.norm(np.cross(got @ r[0], b[0])) > 1e-10 or got @ r[0] @ b[0] < 0:
            hint = "  The second pair is matched exactly instead." if \
                np.linalg.norm(np.cross(got @ r[1], b[1])) < 1e-10 else ""
            pytest.fail(f"A r1 is not parallel to b1.{hint}", pytrace=False)


def test_davenport_K():
    """davenport_K: symmetric, traceless, q^T K q = trace(A(q) B^T)"""
    for _ in range(100):
        n = int(RNG.integers(2, 6))
        b, r, w = rand_units(n, RNG), rand_units(n, RNG), RNG.uniform(0.1, 2, n)
        K = arr(ws.davenport_K(b, r, w), (4, 4), "davenport_K")
        if not np.allclose(K, K.T, atol=1e-12):
            pytest.fail("K is not symmetric", pytrace=False)
        if abs(np.trace(K)) > 1e-12:
            pytest.fail(f"trace(K) = {np.trace(K):.3e}, expected 0", pytrace=False)
        B = (w[:, None] * b).T @ r
        for q in rand_quats(20, RNG):
            if abs(q @ K @ q - np.trace(ref_A_q(q) @ B.T)) > 1e-10:
                hint = ""
                Kf = K.copy()
                Kf[:3, 3] *= -1
                Kf[3, :3] *= -1
                if abs(q @ Kf @ q - np.trace(ref_A_q(q) @ B.T)) < 1e-10:
                    hint = "  The off-diagonal vector z has the wrong sign for this convention."
                pytest.fail(f"q^T K q = {q @ K @ q:.6f}, but trace(A(q) B^T) = "
                            f"{np.trace(ref_A_q(q) @ B.T):.6f}.{hint}", pytrace=False)


def _q_method(b, r, w):
    q = arr(ws.q_method(b, r, w), (4,), "q_method")
    if abs(np.linalg.norm(q) - 1) > 1e-10:
        pytest.fail("q_method result is not a unit quaternion", pytrace=False)
    return q


def test_q_method_noiseless():
    """q_method recovers the attitude from exact vectors (2 to 6 vectors)"""
    for q in rand_quats(200, RNG):
        A = ref_A_q(q)
        n = int(RNG.integers(2, 7))
        r = rand_units(n, RNG)
        got = _q_method(r @ A.T, r, RNG.uniform(0.1, 2, n))
        if not np.allclose(ref_A_q(got), A, atol=1e-9):
            hint = ""
            if np.allclose(ref_A_q(got), A.T, atol=1e-9):
                hint = "  You get the inverse attitude (conjugate quaternion)."
            pytest.fail(f"wrong attitude for q = {fmt(q)} with {n} vectors.{hint}", pytrace=False)


def test_q_method_180deg():
    """q_method works for 180 deg rotations (q4 = 0)"""
    for e in list(np.eye(3)) + list(rand_units(30, RNG)):
        q = np.r_[e, 0.0]
        A = ref_A_q(q)
        r = rand_units(3, RNG)
        got = _q_method(r @ A.T, r, np.ones(3))
        if not np.allclose(ref_A_q(got), A, atol=1e-9):
            pytest.fail(f"180 deg about {fmt(e)}: wrong attitude", pytrace=False)


def test_q_method_vs_scipy():
    """q_method equals scipy align_vectors on noisy, weighted data"""
    for q in rand_quats(200, RNG):
        A = ref_A_q(q)
        n = int(RNG.integers(2, 8))
        sig = RNG.uniform(1e-3, 3e-2, n)
        r = rand_units(n, RNG)
        b = _noisy(r @ A.T, sig, RNG)
        w = 1 / sig ** 2
        got = ref_A_q(_q_method(b, r, w))
        exp = _scipy_A(b, r, w)
        if not np.allclose(got, exp, atol=1e-8):
            hint = ""
            if np.allclose(got, _scipy_A(b, r, np.ones(n)), atol=1e-8):
                hint = "  The weights are ignored."
            pytest.fail(f"{n} noisy vectors: attitude differs from the optimum by "
                        f"{np.degrees(np.linalg.norm(body_error(ref_q(got), ref_q(exp)))):.2e} "
                        f"deg.{hint}", pytrace=False)


def ref_q(A):
    return Rot.from_matrix(A.T).as_quat()


def _ref_cov(b, sig):
    return np.linalg.inv(sum((np.eye(3) - np.outer(v, v)) / s ** 2 for v, s in zip(b, sig)))


def test_attitude_covariance_formula():
    """attitude_covariance matches the QUEST measurement model"""
    for _ in range(100):
        n = int(RNG.integers(2, 6))
        b, sig = rand_units(n, RNG), RNG.uniform(1e-3, 1e-2, n)
        got = arr(ws.attitude_covariance(b, sig), (3, 3), "attitude_covariance")
        exp = _ref_cov(b, sig)
        if not np.allclose(got, exp, rtol=1e-8):
            hint = ""
            if np.allclose(got, np.linalg.inv(exp), rtol=1e-8):
                hint = "  This is the information matrix (the inverse of the covariance)."
            elif np.allclose(got, _ref_cov(b, np.sqrt(sig)), rtol=1e-8):
                hint = "  The weights use sigma, not sigma^2."
            pytest.fail(f"{n} vectors: wrong covariance.{hint}\n got {fmt(got)}\n expected "
                        f"{fmt(exp)}", pytrace=False)


def test_attitude_covariance_monte_carlo():
    """attitude_covariance predicts the scatter of the optimal estimate (Monte Carlo)"""
    rng = np.random.default_rng(6031)
    q = rand_quats(1, rng)[0]
    A = ref_A_q(q)
    r = np.array([[1.0, 0, 0], [0.6, 0.8, 0], [0, 0.3, 0.95]])
    r /= np.linalg.norm(r, axis=1, keepdims=True)
    sig = np.array([0.002, 0.01, 0.02])
    b_true = r @ A.T
    P = arr(ws.attitude_covariance(b_true, sig), (3, 3), "attitude_covariance")
    e = []
    for _ in range(3000):
        Ae = _scipy_A(_noisy(b_true, sig, rng), r, 1 / sig ** 2)
        e.append(body_error(ref_q(Ae), q))
    C = np.cov(np.array(e).T)
    ratio = np.sqrt(np.diag(C) / np.diag(P))
    if not np.all((ratio > 0.9) & (ratio < 1.1)):
        pytest.fail(f"Monte Carlo std / predicted std per body axis = {fmt(ratio)} "
                    "(expected about 1)", pytrace=False)

