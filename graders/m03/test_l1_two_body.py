"""Grader m03.L1 - The two-body problem.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from graders.m03._support import (MU, arr, fmt, rand_elements, ref_coe2rv, scalar, ws)

RNG = np.random.default_rng(3101)
MU_MOON = 4.9028e12   # any other mu: checks that mu is really used


def _states(n, e_range=(0.0, 0.9)):
    out = []
    for _ in range(n):
        el = rand_elements(RNG, e_range)
        out.append((el, *ref_coe2rv(*el)))
    return out


def test_rhs_gravity():
    """two_body_rhs returns [v, -mu r / |r|^3]"""
    for _ in range(200):
        x = np.concatenate([RNG.normal(size=3) * RNG.uniform(6.5e6, 4e7), RNG.normal(size=3) * 5e3])
        mu = MU if RNG.random() < 0.5 else MU_MOON
        got = arr(ws.two_body_rhs(0.0, x, mu), (6,), "two_body_rhs")
        r = x[:3]
        expected = np.concatenate([x[3:], -mu * r / np.linalg.norm(r) ** 3])
        if not np.allclose(got[:3], expected[:3], rtol=1e-14, atol=0):
            pytest.fail("the first three components are not the velocity", pytrace=False)
        if not np.allclose(got[3:], expected[3:], rtol=1e-12, atol=0):
            hint = ""
            if np.allclose(got[3:], -expected[3:], rtol=1e-12):
                hint = "  The sign is flipped: gravity points away from the centre."
            elif np.allclose(got[3:] * np.linalg.norm(r), expected[3:], rtol=1e-12):
                hint = "  It falls off like 1/r^3 instead of 1/r^2."
            elif mu != MU and np.allclose(got[3:], expected[3:] * MU / mu, rtol=1e-12):
                hint = "  The mu argument is ignored."
            pytest.fail(f"x = {fmt(x, 1)}: acceleration {fmt(got[3:])}, expected "
                        f"{fmt(expected[3:])}.{hint}", pytrace=False)


def test_angular_momentum():
    """angular_momentum is r x v, with the right sign"""
    for el, r, v in _states(100):
        got = arr(ws.angular_momentum(r, v), (3,), "angular_momentum")
        p = el[0] * (1 - el[1] ** 2)
        if abs(np.linalg.norm(got) - np.sqrt(MU * p)) > 1e-10 * np.sqrt(MU * p):
            pytest.fail(f"|h| = {np.linalg.norm(got):.6e}, expected sqrt(mu p) = "
                        f"{np.sqrt(MU * p):.6e}", pytrace=False)
        if abs(got[2] / np.linalg.norm(got) - np.cos(el[2])) > 1e-10:
            pytest.fail("h points the wrong way (prograde orbits must have h_z > 0)",
                        pytrace=False)


def test_specific_energy():
    """specific_energy equals -mu / (2a) on random orbits"""
    for el, r, v in _states(200):
        got = scalar(ws.specific_energy(r, v, MU), "specific_energy")
        expected = -MU / (2 * el[0])
        if abs(got - expected) > 1e-10 * abs(expected):
            hint = ""
            if abs(got - (np.dot(v, v) - MU / np.linalg.norm(r))) < 1e-6 * abs(expected):
                hint = "  The kinetic term is missing its factor 1/2."
            pytest.fail(f"got {got:.6e} J/kg, expected {expected:.6e} J/kg.{hint}", pytrace=False)


def test_eccentricity_vector():
    """eccentricity_vector has magnitude e and points to periapsis"""
    for el, r, v in _states(200, (0.0, 0.95)):
        got = arr(ws.eccentricity_vector(r, v, MU), (3,), "eccentricity_vector")
        a, e = el[0], el[1]
        r_peri, _ = ref_coe2rv(a, e, *el[2:5], 0.0)
        expected = e * r_peri / np.linalg.norm(r_peri)
        if np.linalg.norm(got - expected) > 1e-9:
            hint = ""
            if np.linalg.norm(got + expected) < 1e-9:
                hint = "  It points to apoapsis: check the order in the cross product."
            pytest.fail(f"e = {e:.4f}: got {fmt(got)}, expected {fmt(expected)}.{hint}",
                        pytrace=False)


def test_semi_major_axis():
    """semi_major_axis: positive for ellipses, negative for hyperbolas"""
    for el, r, v in _states(100):
        got = scalar(ws.semi_major_axis(r, v, MU), "semi_major_axis")
        if abs(got - el[0]) > 1e-9 * el[0]:
            pytest.fail(f"ellipse: got {got:.6e} m, expected {el[0]:.6e} m", pytrace=False)
    for _ in range(100):
        e = RNG.uniform(1.05, 4.0)
        a = -RNG.uniform(1e7, 1e8)
        nu = RNG.uniform(-0.9, 0.9) * np.arccos(-1 / e)
        r, v = ref_coe2rv(a, e, 0.7, 1.0, 2.0, nu)
        got = scalar(ws.semi_major_axis(r, v, MU), "semi_major_axis")
        if abs(got - a) > 1e-9 * abs(a):
            pytest.fail(f"hyperbola: got {got:.6e} m, expected {a:.6e} m (negative)",
                        pytrace=False)


def test_period_and_vis_viva():
    """orbital_period and vis_viva_speed match Kepler's third law and the conic speed"""
    for el, r, v in _states(100):
        a = el[0]
        T = scalar(ws.orbital_period(a, MU), "orbital_period")
        if abs(T - 2 * np.pi * np.sqrt(a ** 3 / MU)) > 1e-9 * T:
            pytest.fail(f"a = {a:.4e} m: period {T:.3f} s is wrong", pytrace=False)
        s = scalar(ws.vis_viva_speed(np.linalg.norm(r), a, MU), "vis_viva_speed")
        if abs(s - np.linalg.norm(v)) > 1e-9 * np.linalg.norm(v):
            pytest.fail(f"speed {s:.4f} m/s, expected {np.linalg.norm(v):.4f} m/s", pytrace=False)
    a_leo = 6378137.0 + 420e3
    T = scalar(ws.orbital_period(a_leo, MU))
    if not 92.5 * 60 < T < 93.0 * 60:
        pytest.fail(f"LEO, 420 km altitude (a = {a_leo:.0f} m): period {T / 60:.2f} min",
                    pytrace=False)
    with pytest.raises(ValueError):
        ws.orbital_period(-1e7, MU)


def test_conic_radius():
    """conic_radius follows the conic equation for ellipses and hyperbolas"""
    for _ in range(200):
        e = RNG.choice([RNG.uniform(0, 0.99), RNG.uniform(1.01, 3)])
        p = RNG.uniform(7e6, 4e7)
        lim = np.pi if e < 1 else 0.95 * np.arccos(-1 / e)
        nu = RNG.uniform(-lim, lim)
        a = p / (1 - e * e)
        r_ref, _ = ref_coe2rv(a, e, 0.3, 0.2, 0.1, nu)
        got = scalar(ws.conic_radius(p, e, nu), "conic_radius")
        if abs(got - np.linalg.norm(r_ref)) > 1e-9 * got:
            pytest.fail(f"p = {p:.4e} m, e = {e:.3f}, nu = {nu:.3f} rad: got {got:.6e} m, "
                        f"expected {np.linalg.norm(r_ref):.6e} m", pytrace=False)


def test_integration_conserves_invariants():
    """solve_ivp with your two_body_rhs conserves energy, h and the eccentricity vector"""
    for el in [rand_elements(RNG, (0.0, 0.1)), rand_elements(RNG, (0.6, 0.8))]:
        r0, v0 = ref_coe2rv(*el)
        r_peri, _ = ref_coe2rv(*el[:5], 0.0)
        e_ref = el[1] * r_peri / np.linalg.norm(r_peri)
        T = 2 * np.pi * np.sqrt(el[0] ** 3 / MU)
        sol = solve_ivp(lambda t, x: ws.two_body_rhs(t, x, MU), (0, 3 * T),
                        np.concatenate([r0, v0]), method="DOP853", rtol=1e-12, atol=1e-6,
                        dense_output=False, t_eval=np.linspace(0, 3 * T, 61))
        if not sol.success:
            pytest.fail(f"solve_ivp failed: {sol.message}", pytrace=False)
        for x in sol.y.T:
            r, v = x[:3], x[3:]
            eps = scalar(ws.specific_energy(r, v, MU), "specific_energy")
            h = arr(ws.angular_momentum(r, v), (3,), "angular_momentum")
            ev = arr(ws.eccentricity_vector(r, v, MU), (3,), "eccentricity_vector")
            if abs(eps + MU / (2 * el[0])) > 1e-8 * MU / (2 * el[0]):
                pytest.fail(f"energy drifts: {eps:.9e} vs {-MU / (2 * el[0]):.9e}", pytrace=False)
            if np.linalg.norm(h - np.cross(r0, v0)) > 1e-8 * np.linalg.norm(h):
                pytest.fail("angular momentum is not conserved", pytrace=False)
            if np.linalg.norm(ev - e_ref) > 1e-8:
                pytest.fail("eccentricity vector is not conserved", pytrace=False)
        if np.linalg.norm(sol.y[:3, -1] - r0) > 1e-6 * np.linalg.norm(r0):
            pytest.fail("after 3 periods the orbit does not close (check two_body_rhs)",
                        pytrace=False)

