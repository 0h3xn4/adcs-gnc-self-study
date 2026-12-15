"""Grader m08.L2 - Universal variables and Lambert's problem.
SPOILER WARNING: see graders/README.md.

Lambert solutions are checked independently of the method: the grader
integrates the two-body equations from (r1, v1) for the time of flight and
compares with r2 and v2.
"""

import mpmath as mp
import numpy as np
import pytest

from graders.m08._support import MU, arr, circular_state, fmt, num, propagate, ws

RNG = np.random.default_rng(828)
mp.mp.dps = 40


def _C_ref(z):
    z = mp.mpf(z)
    if z == 0:
        return mp.mpf(1) / 2
    if z > 0:
        return (1 - mp.cos(mp.sqrt(z))) / z
    return (mp.cosh(mp.sqrt(-z)) - 1) / (-z)


def _S_ref(z):
    z = mp.mpf(z)
    if z == 0:
        return mp.mpf(1) / 6
    if z > 0:
        s = mp.sqrt(z)
        return (s - mp.sin(s)) / s ** 3
    s = mp.sqrt(-z)
    return (mp.sinh(s) - s) / s ** 3


def test_stumpff_values():
    """stumpff_C and stumpff_S are right for elliptic, parabolic and hyperbolic z"""
    for z in [0.0, 1.0, 9.0, 30.0, 4 * np.pi ** 2 - 1.0, -1.0, -25.0, -200.0]:
        for name, ref in (("stumpff_C", _C_ref), ("stumpff_S", _S_ref)):
            got = num(getattr(ws, name)(z), name)
            exp = float(ref(z))
            if not np.isclose(got, exp, rtol=1e-12, atol=0):
                pytest.fail(f"{name}({z:g}) = {got!r}, expected {exp!r}", pytrace=False)


def test_stumpff_small_z():
    """stumpff_C and stumpff_S keep full precision for |z| near 0"""
    for z in [1e-16, -1e-16, 1e-12, -1e-12, 1e-9, 1e-7, -1e-6, 1e-5, 1e-4, -3e-4]:
        for name, ref in (("stumpff_C", _C_ref), ("stumpff_S", _S_ref)):
            got = num(getattr(ws, name)(z), name)
            exp = float(ref(z))
            if not np.isfinite(got) or not np.isclose(got, exp, rtol=1e-12, atol=0):
                pytest.fail(f"{name}({z:g}) = {got!r}, expected {exp!r} (relative error "
                            f"{abs(got / exp - 1):.1e}; limit 1e-12)", pytrace=False)


def _check_prop(r0, v0, dt, label):
    r, v = ws.kepler_propagate(r0, v0, dt, MU)
    r = arr(r, (3,), "kepler_propagate position")
    v = arr(v, (3,), "kepler_propagate velocity")
    r_t, v_t = propagate(r0, v0, dt)
    if np.linalg.norm(r - r_t) > 1e-8 * np.linalg.norm(r_t) + 1e-3:
        pytest.fail(f"{label}, dt = {dt:.1f} s: position error {np.linalg.norm(r - r_t):.3e} m",
                    pytrace=False)
    if np.linalg.norm(v - v_t) > 1e-8 * np.linalg.norm(v_t) + 1e-6:
        pytest.fail(f"{label}, dt = {dt:.1f} s: velocity error {np.linalg.norm(v - v_t):.3e} m/s",
                    pytrace=False)


def test_kepler_propagate_elliptic():
    """kepler_propagate matches numerical integration on elliptic orbits (several revolutions)"""
    for _ in range(6):
        r0, v0 = circular_state(RNG.uniform(6800e3, 30000e3), RNG.uniform(0, 3),
                                RNG.uniform(0, 6), RNG.uniform(0, 6))
        v0 = v0 * RNG.uniform(0.8, 1.3) + RNG.normal(size=3) * 200
        a = -MU / (2 * (v0 @ v0 / 2 - MU / np.linalg.norm(r0)))
        period = 2 * np.pi * np.sqrt(a ** 3 / MU)
        _check_prop(r0, v0, RNG.uniform(0.05, 3.5) * period, "elliptic")


def test_kepler_propagate_hyperbolic_and_backward():
    """kepler_propagate handles hyperbolic orbits, negative dt and dt = 0"""
    r0, v0 = circular_state(7000e3, 0.5, 0.2, 0.1)
    _check_prop(r0, v0 * 1.6, 4000.0, "hyperbolic")
    _check_prop(r0, v0 * 1.6, -2500.0, "hyperbolic backward")
    _check_prop(r0, v0 * 1.1, -6000.0, "elliptic backward")
    _check_prop(r0, v0 * np.sqrt(2) * 1.000001, 3000.0, "near-parabolic")
    r, v = ws.kepler_propagate(r0, v0, 0.0, MU)
    if not (np.allclose(arr(r, (3,)), r0) and np.allclose(arr(v, (3,)), v0)):
        pytest.fail("dt = 0 must return the initial state", pytrace=False)


def _check_lambert(r1, r2, tof, prograde, label):
    out = ws.lambert(r1, r2, tof, MU, prograde)
    v1 = arr(out[0], (3,), "lambert v1")
    v2 = arr(out[1], (3,), "lambert v2")
    r_end, v_end = propagate(r1, v1, tof)
    miss = np.linalg.norm(r_end - r2)
    if miss > 1e-6 * np.linalg.norm(r2):
        pytest.fail(f"{label}: r1 = {fmt(r1 / 1e3)} km, r2 = {fmt(r2 / 1e3)} km, tof = "
                    f"{tof:.0f} s. Propagating v1 misses r2 by {miss / 1e3:.3f} km", pytrace=False)
    if np.linalg.norm(v2 - v_end) > 1e-6 * np.linalg.norm(v_end):
        pytest.fail(f"{label}: v2 differs from the arrival velocity by "
                    f"{np.linalg.norm(v2 - v_end):.3e} m/s", pytrace=False)
    hz = np.cross(r1, v1)[2]
    if (hz > 0) != prograde:
        pytest.fail(f"{label}: h_z = {hz:.3e}; prograde={prograde} needs h_z "
                    f"{'> 0' if prograde else '< 0'} (wrong transfer direction)", pytrace=False)


def test_lambert_fixed_case():
    """lambert solves a fixed test case (km units; verified by propagation to r2)"""
    out = ws.lambert(np.array([5000.0, 10000.0, 2100.0]), np.array([-14600.0, 2500.0, 7000.0]),
                     3600.0, 398600.0, True)
    v1 = arr(out[0], (3,), "lambert v1")
    v2 = arr(out[1], (3,), "lambert v2")
    if not (np.allclose(v1, [-5.9925, 1.9254, 3.2456], atol=2e-4)
            and np.allclose(v2, [-3.3125, -4.1966, -0.38529], atol=2e-4)):
        pytest.fail(f"v1 = {fmt(v1)}, v2 = {fmt(v2)} km/s; the reference values "
                    "(verified by propagation to r2) differ",
                    pytrace=False)


def test_lambert_short_way():
    """lambert, prograde, transfer angle below 180 deg (elliptic)"""
    r1 = np.array([7000e3, 0.0, 0.0])
    for ang, tof in [(60, 1500.0), (120, 3000.0), (170, 6000.0), (100, 20000.0)]:
        a = np.radians(ang)
        r2 = 9000e3 * np.array([np.cos(a), np.sin(a), 0.15])
        _check_lambert(r1, r2, tof, True, f"{ang} deg")


def test_lambert_long_way():
    """lambert, prograde, transfer angle above 180 deg"""
    r1 = np.array([7000e3, 0.0, 0.0])
    for ang, tof in [(200, 5000.0), (300, 6000.0), (250, 15000.0)]:
        a = np.radians(ang)
        r2 = 8000e3 * np.array([np.cos(a), np.sin(a), -0.1])
        _check_lambert(r1, r2, tof, True, f"{ang} deg")


def test_lambert_retrograde():
    """lambert with prograde=False goes the other way round"""
    r1 = np.array([7000e3, 0.0, 0.0])
    for ang, tof in [(60, 4000.0), (240, 2000.0)]:
        a = np.radians(ang)
        r2 = 9000e3 * np.array([np.cos(a), np.sin(a), 0.1])
        _check_lambert(r1, r2, tof, False, f"{ang} deg retrograde")


def test_lambert_hyperbolic():
    """lambert finds hyperbolic transfers for short times of flight"""
    r1 = np.array([7000e3, 0.0, 0.0])
    for ang, tof in [(90, 600.0), (150, 900.0)]:
        a = np.radians(ang)
        r2 = 20000e3 * np.array([np.cos(a), np.sin(a), 0.2])
        _check_lambert(r1, r2, tof, True, f"{ang} deg, short tof")
        v1 = arr(ws.lambert(r1, r2, tof, MU, True)[0], (3,))
        if v1 @ v1 / 2 - MU / 7000e3 <= 0:
            pytest.fail("this transfer must be hyperbolic (energy > 0)", pytrace=False)


def test_lambert_random_3d():
    """lambert on random inclined geometries, both directions"""
    for _ in range(12):
        r1, _ = circular_state(RNG.uniform(6800e3, 12000e3), RNG.uniform(0, 1.3),
                               RNG.uniform(0, 6), RNG.uniform(0, 6))
        r2, _ = circular_state(RNG.uniform(6800e3, 40000e3), RNG.uniform(0, 1.3),
                               RNG.uniform(0, 6), RNG.uniform(0, 6))
        c = r1 @ r2 / (np.linalg.norm(r1) * np.linalg.norm(r2))
        if abs(c) > 0.995:      # avoid the 0 / 180 deg singular geometry
            continue
        _check_lambert(r1, r2, RNG.uniform(1200, 30000), bool(RNG.integers(0, 2)), "random")
