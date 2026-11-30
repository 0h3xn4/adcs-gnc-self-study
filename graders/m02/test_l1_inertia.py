"""Grader m02.L1 - Inertia.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.linalg import eigh

from graders.m02._support import (arr, box_cloud, cloud_inertia, fmt, rand_body, rand_dcm,
                                  rand_inertia, ws)

RNG = np.random.default_rng(201)


def test_inertia_box():
    """inertia_box matches the box integrated point by point"""
    for _ in range(50):
        m, (a, b, c) = RNG.uniform(1, 100), RNG.uniform(0.1, 3, 3)
        expected = cloud_inertia(*box_cloud(m, a, b, c))
        got = arr(ws.inertia_box(m, a, b, c), (3, 3), "inertia_box")
        if not np.allclose(got, expected, rtol=1e-12, atol=1e-12):
            hint = ""
            if np.allclose(np.diag(got), np.diag(expected)[::-1]):
                hint = "  The diagonal is in reverse order: check which edges belong to which axis."
            elif np.allclose(got, 3 * expected) or np.allclose(got, 12 * expected):
                hint = "  Off by a constant factor."
            pytest.fail(f"m = {m:.2f}, edges = {fmt([a, b, c])}: expected diag "
                        f"{fmt(np.diag(expected))}, got\n{fmt(got)}.{hint}", pytrace=False)


def test_parallel_axis():
    """parallel_axis matches the inertia of a shifted mass cloud, for any offset"""
    for _ in range(100):
        m, p = box_cloud(RNG.uniform(1, 50), *RNG.uniform(0.2, 2, 3))
        p = p @ rand_dcm(RNG)            # rotated box, centre of mass at the origin
        I_cm = cloud_inertia(m, p)
        r = RNG.uniform(-3, 3, 3)
        expected = cloud_inertia(m, p + r)   # same body, centre of mass at r from O
        got = arr(ws.parallel_axis(I_cm, m.sum(), r), (3, 3), "parallel_axis")
        if not np.allclose(got, expected, rtol=1e-10, atol=1e-10):
            hint = ""
            if np.allclose(np.diag(got), np.diag(expected), rtol=1e-10, atol=1e-10):
                hint = "  The diagonal is right; the off-diagonal (product) terms are wrong."
            elif np.allclose(got, 2 * I_cm - expected, rtol=1e-10, atol=1e-10):
                hint = "  The shift term has the wrong sign."
            pytest.fail(f"offset r = {fmt(r)}: expected\n{fmt(expected)}\ngot\n{fmt(got)}.{hint}",
                        pytrace=False)


def test_parallel_axis_zero_offset():
    """parallel_axis with r = 0 returns I_cm unchanged"""
    I = rand_inertia(RNG)
    got = arr(ws.parallel_axis(I, 3.0, np.zeros(3)), (3, 3), "parallel_axis")
    if not np.allclose(got, I, atol=1e-14):
        pytest.fail("r = 0 must not change the inertia", pytrace=False)


def test_composite_inertia():
    """composite_inertia matches a direct sum over the mass cloud of all parts"""
    for _ in range(40):
        parts = []
        for _ in range(int(RNG.integers(2, 6))):
            m, p = box_cloud(RNG.uniform(1, 30), *RNG.uniform(0.1, 2, 3))
            p = p @ rand_dcm(RNG)
            r = RNG.uniform(-2, 2, 3)
            parts.append((m, p, r))
        masses = [m.sum() for m, _, _ in parts]
        inertias = [cloud_inertia(m, p) for m, p, _ in parts]
        positions = [r for _, _, r in parts]
        all_m = np.concatenate([m for m, _, _ in parts])
        all_p = np.concatenate([p + r for _, p, r in parts])
        m_tot = all_m.sum()
        r_cm = all_m @ all_p / m_tot
        I_cm = cloud_inertia(all_m, all_p - r_cm)
        out = ws.composite_inertia(np.array(masses), np.array(inertias), np.array(positions))
        if not isinstance(out, (tuple, list)) or len(out) != 3:
            pytest.fail("composite_inertia must return (m_total, r_cm, I_cm)", pytrace=False)
        got_m = float(out[0])
        got_r = arr(out[1], (3,), "r_cm")
        got_I = arr(out[2], (3, 3), "I_cm")
        if abs(got_m - m_tot) > 1e-9 * m_tot:
            pytest.fail(f"total mass: expected {m_tot:.4f}, got {got_m:.4f}", pytrace=False)
        if not np.allclose(got_r, r_cm, atol=1e-10):
            pytest.fail(f"centre of mass: expected {fmt(r_cm)}, got {fmt(got_r)}", pytrace=False)
        if not np.allclose(got_I, I_cm, rtol=1e-9, atol=1e-9):
            hint = ""
            if np.allclose(got_I, cloud_inertia(all_m, all_p), rtol=1e-9, atol=1e-9):
                hint = "  This is the inertia about the body origin, not about the composite centre of mass."
            pytest.fail(f"composite inertia: expected\n{fmt(I_cm)}\ngot\n{fmt(got_I)}.{hint}",
                        pytrace=False)


def test_rotate_inertia():
    """rotate_inertia matches the inertia of the cloud written in B components"""
    for _ in range(100):
        m, p_N = rand_body(RNG)
        A = rand_dcm(RNG)
        I_N = cloud_inertia(m, p_N)
        expected = cloud_inertia(m, p_N @ A.T)       # r_B = A r_N for every point
        got = arr(ws.rotate_inertia(I_N, A), (3, 3), "rotate_inertia")
        if not np.allclose(got, expected, rtol=1e-10, atol=1e-9):
            hint = ("  It equals the result for A_BN transposed: the frames are swapped."
                    if np.allclose(got, A.T @ I_N @ A, rtol=1e-10, atol=1e-9) else "")
            pytest.fail(f"wrong I_B.{hint}", pytrace=False)


def _check_principal(I, label):
    out = ws.principal_axes(I)
    if not isinstance(out, (tuple, list)) or len(out) != 2:
        pytest.fail("principal_axes must return (moments, A_PB)", pytrace=False)
    mom, A = arr(out[0], (3,), "moments"), arr(out[1], (3, 3), "A_PB")
    expected = eigh(I, eigvals_only=True)
    scale = max(abs(expected).max(), 1e-300)
    if not np.allclose(mom, expected, atol=1e-9 * scale, rtol=0):
        hint = ("  Same values, but not in ascending order."
                if np.allclose(np.sort(mom), expected, atol=1e-9 * scale) else "")
        pytest.fail(f"{label}: moments expected {fmt(expected)}, got {fmt(mom)}.{hint}",
                    pytrace=False)
    if not np.allclose(A @ A.T, np.eye(3), atol=1e-9):
        pytest.fail(f"{label}: A_PB is not orthonormal", pytrace=False)
    if np.linalg.det(A) < 0:
        pytest.fail(f"{label}: the principal frame is left-handed (det(A_PB) = -1)",
                    pytrace=False)
    D = A @ I @ A.T
    if not np.allclose(D, np.diag(mom), atol=1e-9 * scale):
        hint = ("  The transpose of A_PB diagonalises I: rows and columns are swapped."
                if np.allclose(A.T @ I @ A, np.diag(mom), atol=1e-9 * scale) else "")
        pytest.fail(f"{label}: A_PB @ I @ A_PB.T is not diag(moments):\n{fmt(D)}.{hint}",
                    pytrace=False)


def test_principal_axes_generic():
    """principal_axes: ascending moments, right-handed axes that diagonalise I"""
    for _ in range(200):
        _check_principal(rand_inertia(RNG), "random body")


def test_principal_axes_handedness():
    """principal_axes returns a right-handed frame for every input"""
    # Many random rotations of one inertia: an eigen-solver returns det = -1 about half the time.
    D = np.diag([3.0, 5.0, 7.0])
    for _ in range(100):
        A = rand_dcm(RNG)
        _check_principal(A.T @ D @ A, "rotated diag(3, 5, 7)")


def test_principal_axes_symmetric_body():
    """principal_axes handles equal moments (axisymmetric body) and an already-diagonal I"""
    for I in [np.diag([4.0, 4.0, 9.0]), np.diag([9.0, 4.0, 4.0]), np.diag([2.0, 6.0, 5.0]),
              5.0 * np.eye(3)]:
        A = rand_dcm(RNG)
        _check_principal(A.T @ I @ A, f"rotated diag{tuple(np.diag(I))}")
        _check_principal(I, f"diag{tuple(np.diag(I))}")


def _valid(I):
    try:
        return bool(ws.is_valid_inertia(I))
    except ValueError:
        return False


def test_is_valid_inertia_accepts():
    """is_valid_inertia accepts real bodies, also the thin-rod and flat-plate limits"""
    for _ in range(100):
        if not _valid(rand_inertia(RNG)):
            pytest.fail("rejected the inertia of a real body", pytrace=False)
    m, p = box_cloud(2.0, 1.0, 0.6, 0.0)         # flat plate: I3 = I1 + I2 exactly
    A = rand_dcm(RNG)
    plate = A @ cloud_inertia(m, p) @ A.T
    if not _valid(plate):
        pytest.fail("rejected a flat plate (I3 = I1 + I2 is the limit case, still valid)",
                    pytrace=False)
    if not _valid(np.diag([0.0, 2.0, 2.0])):
        pytest.fail("rejected a thin rod diag(0, 2, 2) (limit case, still valid)", pytrace=False)


def _hidden_violation():
    """A rotated diag(1, 2, 4) whose diagonal entries DO satisfy the triangle inequality."""
    while True:
        A = rand_dcm(RNG)
        M = A @ np.diag([1.0, 2.0, 4.0]) @ A.T
        if np.diag(M).max() < 3.2:                  # max <= sum of the others on the diagonal
            return M


def test_is_valid_inertia_rejects():
    """is_valid_inertia rejects matrices that no mass distribution can have"""
    A = rand_dcm(RNG)
    bad = {
        "diag(1, 1, 3) (one moment larger than the sum of the other two)": np.diag([1.0, 1.0, 3.0]),
        "a rotated diag(1, 2, 4) (the violation is only visible in principal axes)":
            _hidden_violation(),
        "a matrix with a negative eigenvalue": A @ np.diag([-0.5, 3.0, 3.0]) @ A.T,
        "a non-symmetric matrix": np.diag([2.0, 3.0, 4.0]) + np.array([[0, 0.3, 0], [0, 0, 0], [0, 0, 0]]),
        "a 2x2 matrix": np.eye(2),
    }
    for name, M in bad.items():
        if _valid(M):
            pytest.fail(f"is_valid_inertia accepted {name}", pytrace=False)
