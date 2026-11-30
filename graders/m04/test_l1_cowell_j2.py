"""Grader m04.L1 - Cowell's method and J2.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest

from graders.m04._support import (J2, MU, R_E, arr, coe2rv, fmt, num, rand_leo_states,
                                  ref_a0, ref_aJ2, ref_energy, ref_propagate, ref_rhs_fast,
                                  ref_UJ2, ws)

RNG = np.random.default_rng(4401)


def _rand_points(n):
    out = []
    for _ in range(n):
        d = RNG.normal(size=3)
        out.append(d / np.linalg.norm(d) * RNG.uniform(R_E + 200e3, 4 * R_E))
    # the poles and the equator are special cases of the latitude dependence
    out.append(np.array([0.0, 0.0, R_E + 700e3]))
    out.append(np.array([0.0, 0.0, -(R_E + 700e3)]))
    out.append(np.array([R_E + 700e3, 0.0, 0.0]))
    return out


def test_accel_two_body():
    """accel_two_body is -mu r / |r|^3 in SI units"""
    for r in _rand_points(50):
        got = arr(ws.accel_two_body(r), (3,), "accel_two_body")
        exp = ref_a0(r)
        if not np.allclose(got, exp, rtol=1e-12, atol=0):
            hint = ""
            if np.allclose(got, -exp, rtol=1e-9, atol=0):
                hint = "  Points away from Earth."
            elif np.allclose(got * 1e3, exp, rtol=1e-6) or np.allclose(got, exp * 1e-9, rtol=1e-6):
                hint = "  Looks like a km / m unit mix."
            pytest.fail(f"r = {fmt(r)} m: expected {fmt(exp)}, got {fmt(got)}.{hint}", pytrace=False)


def test_accel_j2_is_gradient_of_potential():
    """accel_j2 equals the gradient of the J2 potential (sympy reference)"""
    for r in _rand_points(200):
        got = arr(ws.accel_j2(r), (3,), "accel_j2")
        exp = ref_aJ2(r)
        if not np.allclose(got, exp, rtol=1e-11, atol=1e-14 * np.linalg.norm(exp)):
            hint = ""
            if np.allclose(got, -exp, rtol=1e-9, atol=0):
                hint = "  Sign flipped."
            elif np.allclose(got, exp + ref_a0(r), rtol=1e-9, atol=0):
                hint = "  The point-mass term must not be included."
            elif np.allclose(got[:2], exp[:2], rtol=1e-9, atol=0):
                hint = "  The x and y components are right; the z component is not."
            elif np.allclose(got[2], exp[2], rtol=1e-9, atol=0):
                hint = "  The z component is right; x and y are not."
            pytest.fail(f"r = {fmt(r)} m: expected {fmt(exp)}, got {fmt(got)} m/s^2.{hint}",
                        pytrace=False)


def test_accel_j2_symmetry():
    """accel_j2 is symmetric about the spin axis and mirror-symmetric about the equator"""
    for r in _rand_points(30):
        a = arr(ws.accel_j2(r), (3,), "accel_j2")
        ang = RNG.uniform(0, 2 * np.pi)
        Rz = np.array([[np.cos(ang), -np.sin(ang), 0], [np.sin(ang), np.cos(ang), 0], [0, 0, 1]])
        a_rot = arr(ws.accel_j2(Rz @ r), (3,), "accel_j2")
        if not np.allclose(a_rot, Rz @ a, rtol=1e-10, atol=1e-15):
            pytest.fail("rotating r about z does not rotate the acceleration in the same way",
                        pytrace=False)
        mirror = np.array([1.0, 1.0, -1.0])
        a_mir = arr(ws.accel_j2(mirror * r), (3,), "accel_j2")
        if not np.allclose(a_mir, mirror * a, rtol=1e-10, atol=1e-15):
            pytest.fail("reflecting r in the equator plane does not reflect the acceleration",
                        pytrace=False)


def test_accel_j2_equator_and_pole():
    """accel_j2 has the right size and direction over the equator and the poles"""
    r = R_E + 500e3
    eq = arr(ws.accel_j2(np.array([r, 0.0, 0.0])), (3,), "accel_j2")
    pole = arr(ws.accel_j2(np.array([0.0, 0.0, r])), (3,), "accel_j2")
    g = MU / r ** 2
    if not np.isclose(eq[0], ref_aJ2(np.array([r, 0.0, 0.0]))[0], rtol=1e-10, atol=0):
        pytest.fail(f"over the equator: |a_J2| / g = {abs(eq[0]) / g:.4e}, expected "
                    f"{abs(ref_aJ2(np.array([r, 0, 0]))[0]) / g:.4e}; direction "
                    f"{'outward' if eq[0] > 0 else 'inward'}", pytrace=False)
    if not np.isclose(pole[2], ref_aJ2(np.array([0.0, 0.0, r]))[2], rtol=1e-10, atol=0):
        pytest.fail(f"over the pole: |a_J2| / g = {abs(pole[2]) / g:.4e} "
                    f"({'outward' if pole[2] > 0 else 'inward'}): wrong size or direction",
                    pytrace=False)


def test_energy_j2_value():
    """energy_j2 is kinetic energy minus the two-body + J2 potential"""
    for y in rand_leo_states(50, RNG):
        got = num(ws.energy_j2(y), "energy_j2")
        exp = ref_energy(y)
        if not np.isclose(got, exp, rtol=1e-13, atol=1e-6):
            hint = ""
            r = y[:3]
            two_body = 0.5 * y[3:] @ y[3:] - MU / np.linalg.norm(r)
            if np.isclose(got, two_body, rtol=1e-13):
                hint = "  That is the two-body energy only."
            elif np.isclose(got, two_body + ref_UJ2(r), rtol=1e-13):
                hint = "  The J2 term has the wrong sign."
            pytest.fail(f"expected {exp:.6f}, got {got:.6f} J/kg.{hint}", pytrace=False)


def test_energy_j2_conserved():
    """energy_j2 is constant along a true two-body + J2 trajectory"""
    y0 = coe2rv(R_E + 400e3, 0.05, 1.2, 0.3, 1.0, 0.0)
    t = np.linspace(0, 3 * 5800.0, 60)
    Y = ref_propagate(ref_rhs_fast, y0, t)
    E = np.array([num(ws.energy_j2(y), "energy_j2") for y in Y])
    drift = np.ptp(E) / abs(E[0])
    if drift > 1e-11:
        pytest.fail(f"energy_j2 varies by {drift:.1e} (relative) along an exact trajectory",
                    pytrace=False)


def test_deriv_j2():
    """deriv_j2 returns [v, a_two_body + a_J2]"""
    for y in rand_leo_states(50, RNG):
        got = arr(ws.deriv_j2(0.0, y), (6,), "deriv_j2")
        exp = ref_rhs_fast(0.0, y)
        if not np.allclose(got, exp, rtol=1e-11, atol=1e-12):
            hint = ""
            if np.allclose(got[3:], ref_a0(y[:3]), rtol=1e-11, atol=0):
                hint = "  The J2 term is missing."
            elif not np.allclose(got[:3], y[3:]):
                hint = "  The first three components must be the velocity."
            pytest.fail(f"y = {fmt(y)}: expected {fmt(exp)}, got {fmt(got)}.{hint}",
                        pytrace=False)


def test_propagate_shape():
    """propagate returns one state per output time, starting at y0"""
    y0 = coe2rv(R_E + 600e3, 0.01, 0.5, 0.0, 0.0, 0.0)
    t = np.linspace(0.0, 3000.0, 7)
    Y = arr(ws.propagate(ref_rhs_fast, y0, t), (7, 6), "propagate(...)")
    if not np.allclose(Y[0], y0, rtol=0, atol=1e-9):
        pytest.fail("the first row is not y0", pytrace=False)


def test_propagate_accuracy():
    """propagate is accurate to 5 m after one day (LEO and a Molniya orbit)"""
    cases = {"LEO": coe2rv(R_E + 500e3, 0.001, 0.9, 0.2, 4.7, 0.0),
             "Molniya": coe2rv(26600e3, 0.72, np.radians(63.4), 0.2, 4.7, 0.0)}
    t = np.linspace(0.0, 86400.0, 25)
    for case, y0 in cases.items():
        Y = arr(ws.propagate(ref_rhs_fast, y0, t), (25, 6), "propagate(...)")
        ref = ref_propagate(ref_rhs_fast, y0, t)
        err = np.linalg.norm(Y[:, :3] - ref[:, :3], axis=1)
        if err.max() > 5.0:
            k = int(np.argmax(err > 5.0))
            pytest.fail(f"{case}: position error {err.max():.3g} m (first above 5 m at "
                        f"t = {t[k]:.0f} s)", pytrace=False)


def test_propagate_conserves_energy_and_hz():
    """your deriv_j2 + propagate conserve the J2 energy and the polar angular momentum"""
    y0 = coe2rv(R_E + 800e3, 0.1, 1.7, 1.0, 2.0, 0.5)
    t = np.linspace(0.0, 86400.0, 49)
    Y = arr(ws.propagate(ws.deriv_j2, y0, t), (49, 6), "propagate(deriv_j2, ...)")
    E = np.array([ref_energy(y) for y in Y])
    hz = np.cross(Y[:, :3], Y[:, 3:])[:, 2]
    dE = np.max(np.abs(E - E[0])) / abs(E[0])
    dh = np.max(np.abs(hz - hz[0])) / abs(hz[0])
    if dE > 5e-8:
        pytest.fail(f"relative energy drift {dE:.1e} over one day (limit 5e-8)", pytrace=False)
    if dh > 5e-8:
        pytest.fail(f"relative drift of h_z {dh:.1e} over one day (limit 5e-8)", pytrace=False)
