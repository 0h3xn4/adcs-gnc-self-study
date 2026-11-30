"""Grader m01.L3 - Quaternions.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as Rot

from graders.m01._support import arr, fmt, rand_axes, rand_quats, ref_A_q, ref_A_rotvec, ws

RNG = np.random.default_rng(303)
IDENTITY = np.array([0.0, 0.0, 0.0, 1.0])


def test_quat_to_dcm():
    """quat_to_dcm matches the reference"""
    for q in rand_quats(300, RNG):
        got = arr(ws.quat_to_dcm(q), (3, 3), "quat_to_dcm")
        expected = ref_A_q(q)
        if not np.allclose(got, expected, atol=1e-12):
            hint = ""
            if np.allclose(got, expected.T, atol=1e-12):
                hint = "  It equals the transpose: check the sign of the q4 [q_v x] term."
            elif np.allclose(got, ref_A_q(np.r_[q[1:], q[0]]), atol=1e-12):
                hint = "  You read q as scalar-FIRST; it is scalar-last."
            pytest.fail(f"wrong A(q) for q = {fmt(q)}.{hint}", pytrace=False)


def test_dcm_to_quat_generic():
    """dcm_to_quat inverts quat_to_dcm (any sign)"""
    for q in rand_quats(300, RNG):
        got = arr(ws.dcm_to_quat(ref_A_q(q)), (4,), "dcm_to_quat")
        if abs(np.linalg.norm(got) - 1) > 1e-12:
            pytest.fail("result is not a unit quaternion", pytrace=False)
        if not (np.allclose(got, q, atol=1e-9) or np.allclose(got, -q, atol=1e-9)):
            pytest.fail(f"expected ±{fmt(q)}, got {fmt(got)}", pytrace=False)


def test_dcm_to_quat_180():
    """dcm_to_quat is accurate for 180 deg rotations (trace = -1)"""
    axes = list(np.eye(3)) + list(rand_axes(30, RNG))
    for e in axes:
        for ang in [np.pi, np.pi - 1e-9]:
            A = ref_A_rotvec(e * ang)
            got = arr(ws.dcm_to_quat(A), (4,), "dcm_to_quat")
            if not np.all(np.isfinite(got)):
                pytest.fail(f"non-finite result for 180 deg about {fmt(e)}", pytrace=False)
            err = np.abs(ref_A_q(got / np.linalg.norm(got)) - A).max()
            if err > 1e-9 or abs(np.linalg.norm(got) - 1) > 1e-12:
                pytest.fail(f"180 deg about {fmt(e)}: error {err:.1e}. Division by a "
                            f"small q4 is the usual cause.", pytrace=False)


def test_quat_mult_composition():
    """quat_mult follows A(q ⊗ p) = A(q) A(p)"""
    for q, p in zip(rand_quats(300, RNG), rand_quats(300, RNG)):
        got = arr(ws.quat_mult(q, p), (4,), "quat_mult")
        if not np.allclose(ref_A_q(got), ref_A_q(q) @ ref_A_q(p), atol=1e-12):
            hint = ""
            if np.allclose(ref_A_q(got), ref_A_q(p) @ ref_A_q(q), atol=1e-12):
                hint = "  You implemented the Hamilton order (A(p) A(q)); M&C flips the cross-product sign."
            pytest.fail(f"q = {fmt(q)}, p = {fmt(p)}: composition is wrong.{hint}", pytrace=False)


def test_quat_mult_identity_and_associativity():
    """quat_mult: identity element and associativity"""
    for q, p, r in zip(rand_quats(100, RNG), rand_quats(100, RNG), rand_quats(100, RNG)):
        if not np.allclose(ws.quat_mult(q, IDENTITY), q, atol=1e-14):
            pytest.fail("q ⊗ [0,0,0,1] != q", pytrace=False)
        if not np.allclose(ws.quat_mult(IDENTITY, q), q, atol=1e-14):
            pytest.fail("[0,0,0,1] ⊗ q != q", pytrace=False)
        lhs = ws.quat_mult(ws.quat_mult(q, p), r)
        rhs = ws.quat_mult(q, ws.quat_mult(p, r))
        if not np.allclose(lhs, rhs, atol=1e-12):
            pytest.fail("(q ⊗ p) ⊗ r != q ⊗ (p ⊗ r)", pytrace=False)


def test_quat_inv():
    """quat_inv(q) undoes q"""
    for q in rand_quats(200, RNG):
        qi = arr(ws.quat_inv(q), (4,), "quat_inv")
        if not np.allclose(ws.quat_mult(q, qi), IDENTITY, atol=1e-12):
            pytest.fail(f"q ⊗ quat_inv(q) != identity for q = {fmt(q)}", pytrace=False)


def test_quat_error():
    """quat_error gives A(dq) = A(q) A(q_ref)^T"""
    for q, qr in zip(rand_quats(300, RNG), rand_quats(300, RNG)):
        dq = arr(ws.quat_error(q, qr), (4,), "quat_error")
        if not np.allclose(ref_A_q(dq), ref_A_q(q) @ ref_A_q(qr).T, atol=1e-12):
            pytest.fail(f"q = {fmt(q)}, q_ref = {fmt(qr)}: wrong error quaternion", pytrace=False)


def test_error_angle():
    """error_angle matches the reference and ignores the sign of q"""
    for q, qr in zip(rand_quats(300, RNG), rand_quats(300, RNG)):
        expected = (Rot.from_quat(q) * Rot.from_quat(qr).inv()).magnitude()
        for sign in (1, -1):
            got = float(ws.error_angle(sign * q, qr))
            if abs(got - expected) > 1e-9:
                which = "-q" if sign < 0 else "q"
                pytest.fail(f"with {which}: expected {expected:.6f} rad, got {got:.6f} rad. "
                            "Do q and -q give the same answer?", pytrace=False)


def test_error_angle_tiny():
    """error_angle is accurate for tiny angles (1e-8 rad)"""
    qr = rand_quats(1, RNG)[0]
    for ang in [1e-4, 1e-6, 1e-8]:
        e = rand_axes(1, RNG)[0]
        dq = np.r_[e * np.sin(ang / 2), np.cos(ang / 2)]
        q = Rot.from_quat(dq) * Rot.from_quat(qr)
        q = q.as_quat()
        got = float(ws.error_angle(q, qr))
        if abs(got - ang) > 1e-3 * ang + 1e-15:
            pytest.fail(f"true angle {ang:.0e} rad, got {got:.3e} rad. acos near 1 loses "
                        "precision.", pytrace=False)
