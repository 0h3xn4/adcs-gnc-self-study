"""Grader m01.L1 - Frames and DCMs.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest

from graders.m01._support import arr, fmt, rand_axes, ref_A_321, ref_A_rotvec, ws

RNG = np.random.default_rng(101)


def test_skew():
    """skew(v) @ w equals np.cross(v, w)"""
    for _ in range(200):
        v, w = RNG.normal(size=3), RNG.normal(size=3)
        S = arr(ws.skew(v), (3, 3), "skew(v)")
        if not np.allclose(S @ w, np.cross(v, w), atol=1e-12):
            pytest.fail(f"skew({fmt(v)}) @ w differs from cross(v, w)", pytrace=False)


@pytest.mark.parametrize("axis", [1, 2, 3])
def test_elementary(axis):
    """R1, R2, R3 are the passive elementary rotations"""
    fn = {1: ws.R1, 2: ws.R2, 3: ws.R3}[axis]
    for ang in np.r_[RNG.uniform(-np.pi, np.pi, 50), 0.0, np.pi / 2]:
        args = [0.0, 0.0, 0.0]
        args[3 - axis] = ang  # ref_A_321(psi=axis3, theta=axis2, phi=axis1)
        expected = ref_A_321(*args)
        got = arr(fn(ang), (3, 3), f"R{axis}")
        if not np.allclose(got, expected, atol=1e-12):
            hint = ("  It equals the transpose: you built the ACTIVE matrix."
                    if np.allclose(got, expected.T, atol=1e-12) else "")
            pytest.fail(f"R{axis}({ang:.3f}) is wrong.{hint}", pytrace=False)


def test_is_dcm_accepts_rotations():
    """is_dcm accepts proper rotations"""
    for e, phi in zip(rand_axes(100, RNG), RNG.uniform(0, np.pi, 100)):
        if not ws.is_dcm(ref_A_rotvec(e * phi)):
            pytest.fail("is_dcm rejected a valid rotation matrix", pytrace=False)


def test_is_dcm_rejects_others():
    """is_dcm rejects reflections, scaled and sheared matrices"""
    A = ref_A_rotvec([0.3, -0.2, 0.5])
    bad = {
        "a reflection (det = -1)": A @ np.diag([1.0, 1.0, -1.0]),
        "a scaled rotation": 1.001 * A,
        "a sheared matrix": A + np.array([[0, 1e-4, 0], [0, 0, 0], [0, 0, 0]]),
        "a 2x2 matrix": np.eye(2),
    }
    for name, M in bad.items():
        try:
            result = ws.is_dcm(M)
        except (ValueError, IndexError):
            continue  # raising for a wrong shape is also fine
        if result:
            pytest.fail(f"is_dcm accepted {name}", pytrace=False)


def test_axis_angle_to_dcm():
    """axis_angle_to_dcm matches the reference for random axes and angles"""
    for e, phi in zip(rand_axes(300, RNG), RNG.uniform(-np.pi, 2 * np.pi, 300)):
        got = arr(ws.axis_angle_to_dcm(e, phi), (3, 3), "axis_angle_to_dcm")
        expected = ref_A_rotvec(e * phi)
        if not np.allclose(got, expected, atol=1e-12):
            hint = ("  It equals the transpose: check the sign of the sin(phi) term."
                    if np.allclose(got, expected.T, atol=1e-12) else "")
            pytest.fail(f"wrong DCM for e={fmt(e)}, phi={phi:.3f}.{hint}", pytrace=False)


def _check_axis_angle(A, tol, label, phi_true=None):
    e, phi = ws.dcm_to_axis_angle(A)
    e, phi = arr(e, (3,), "axis e"), float(phi)
    if phi_true is not None and abs(phi - phi_true) > 1e-6 * phi_true:
        pytest.fail(f"{label}: phi = {phi:.6e} rad, expected {phi_true:.6e} rad (relative "
                    "error above 1e-6). Look again at the small-angle cell of Lesson 1.",
                    pytrace=False)
    if not 0.0 <= phi <= np.pi + 1e-12:
        pytest.fail(f"{label}: phi = {phi:.6f} is outside [0, pi]", pytrace=False)
    if abs(np.linalg.norm(e) - 1) > 1e-9:
        pytest.fail(f"{label}: axis is not a unit vector (|e| = {np.linalg.norm(e):.9f})",
                    pytrace=False)
    err = np.abs(ref_A_rotvec(e * phi) - A).max()
    if err > tol:
        pytest.fail(f"{label}: (e, phi) rebuilds A with error {err:.1e} (limit {tol:.0e})",
                    pytrace=False)


def test_dcm_to_axis_angle_generic():
    """dcm_to_axis_angle recovers axis and angle for generic rotations"""
    for e, phi in zip(rand_axes(300, RNG), RNG.uniform(0.01, np.pi - 0.01, 300)):
        _check_axis_angle(ref_A_rotvec(e * phi), 1e-9, f"phi = {np.degrees(phi):.1f} deg")


def test_dcm_to_axis_angle_small():
    """dcm_to_axis_angle is accurate for tiny angles and the identity"""
    for phi in [1e-3, 1e-6, 1e-9]:
        e = rand_axes(1, RNG)[0]
        _check_axis_angle(ref_A_rotvec(e * phi), 1e-9, f"phi = {phi:.0e} rad", phi_true=phi)
    _check_axis_angle(np.eye(3), 1e-12, "identity")


def test_dcm_to_axis_angle_near_pi():
    """dcm_to_axis_angle is accurate close to and at 180 deg"""
    for delta in [1e-2, 1e-5, 1e-8, 0.0]:
        for e in list(rand_axes(20, RNG)) + list(np.eye(3)):
            _check_axis_angle(ref_A_rotvec(e * (np.pi - delta)), 1e-6,
                              f"180 deg - {delta:.0e} rad about {fmt(e)}")
