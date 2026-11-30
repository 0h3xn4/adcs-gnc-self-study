"""Grader m01.L2 - Euler angles.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.linalg import expm

from graders.m01._support import arr, fmt, ref_A_321, ws

RNG = np.random.default_rng(202)


def _angles(n, theta_max=np.radians(89)):
    return np.column_stack([RNG.uniform(-np.pi, np.pi, n),
                            RNG.uniform(-theta_max, theta_max, n),
                            RNG.uniform(-np.pi, np.pi, n)])


def test_euler321_to_dcm():
    """euler321_to_dcm matches the reference"""
    for psi, th, ph in _angles(300):
        got = arr(ws.euler321_to_dcm(psi, th, ph), (3, 3), "euler321_to_dcm")
        expected = ref_A_321(psi, th, ph)
        if not np.allclose(got, expected, atol=1e-12):
            hint = ""
            if np.allclose(got, expected.T, atol=1e-12):
                hint = "  It equals the transpose: active vs passive, or the product order."
            pytest.fail(f"wrong DCM for (psi, theta, phi) = {fmt([psi, th, ph])}.{hint}",
                        pytrace=False)


def test_dcm_to_euler321_exact():
    """dcm_to_euler321 recovers the angles away from gimbal lock"""
    for psi, th, ph in _angles(300, np.radians(85)):
        got = arr(ws.dcm_to_euler321(ref_A_321(psi, th, ph)), (3,), "dcm_to_euler321")
        if not np.allclose(got, [psi, th, ph], atol=1e-9):
            pytest.fail(f"expected {fmt([psi, th, ph])}, got {fmt(got)}", pytrace=False)


def test_dcm_to_euler321_quadrants():
    """dcm_to_euler321 keeps yaw and roll in the right quadrant"""
    for psi in np.radians([179.0, -179.0, 135.0, -135.0, 91.0, -91.0]):
        for ph in np.radians([170.0, -170.0, 100.0, -100.0]):
            got = arr(ws.dcm_to_euler321(ref_A_321(psi, 0.3, ph)), (3,), "dcm_to_euler321")
            if not np.allclose(got, [psi, 0.3, ph], atol=1e-9):
                pytest.fail(f"quadrant error: expected {fmt(np.degrees([psi, 0.3, ph]))} deg, "
                            f"got {fmt(np.degrees(got))} deg", pytrace=False)


def test_dcm_to_euler321_gimbal_lock():
    """dcm_to_euler321 returns valid angles at and near gimbal lock"""
    for th in np.radians([90.0, -90.0, 90 - 1e-7, -90 + 1e-7]):
        A = ref_A_321(0.7, th, -0.4)
        got = arr(ws.dcm_to_euler321(A), (3,), "dcm_to_euler321")
        if not np.all(np.isfinite(got)):
            pytest.fail(f"non-finite angles at theta = {np.degrees(th):.7f} deg", pytrace=False)
        err = np.abs(ref_A_321(*got) - A).max()
        if err > 1e-6:
            pytest.fail(f"at theta = {np.degrees(th):.7f} deg the angles rebuild A with "
                        f"error {err:.1e}", pytrace=False)


def _numeric_rates(angles, omega, h=1e-6):
    A = ref_A_321(*angles)
    from scipy.spatial.transform import Rotation as Rot

    def eul(M):
        return Rot.from_matrix(M.T).as_euler("ZYX")
    wx = np.array([[0, -omega[2], omega[1]], [omega[2], 0, -omega[0]], [-omega[1], omega[0], 0]])
    plus = eul(expm(-wx * h) @ A)
    minus = eul(expm(wx * h) @ A)
    d = (plus - minus + np.pi) % (2 * np.pi) - np.pi
    return d / (2 * h)


def test_euler321_rates():
    """euler321_rates agrees with a numerical derivative of the attitude"""
    for angles in _angles(100, np.radians(80)):
        omega = RNG.uniform(-1, 1, 3)
        got = arr(ws.euler321_rates(angles, omega), (3,), "euler321_rates")
        expected = _numeric_rates(angles, omega)
        if not np.allclose(got, expected, atol=1e-6, rtol=1e-6):
            hint = ""
            if np.allclose(got[::-1], expected, atol=1e-6, rtol=1e-6):
                hint = "  The order is reversed: return [psi_dot, theta_dot, phi_dot]."
            pytest.fail(f"angles {fmt(angles)}, omega {fmt(omega)}: expected {fmt(expected)}, "
                        f"got {fmt(got)}.{hint}", pytrace=False)


def test_euler321_rates_blow_up():
    """euler321_rates grows without bound as pitch approaches 90 deg"""
    omega = np.array([0.0, 0.1, 0.1])
    prev = 0.0
    for th in np.radians([80.0, 89.0, 89.9, 89.99]):
        size = np.abs(arr(ws.euler321_rates((0.0, th, 0.3), omega), (3,))).max()
        if size <= prev:
            pytest.fail("rates do not grow as theta -> 90 deg", pytrace=False)
        prev = size
    if prev < 50:
        pytest.fail("rates stay too small near gimbal lock", pytrace=False)
