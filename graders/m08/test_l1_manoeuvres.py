"""Grader m08.L1 - Impulsive manoeuvres.  SPOILER WARNING: see graders/README.md.

Every transfer is checked by applying your delta-v to a state and
integrating the two-body equations numerically. The orbit you reach must be
the target orbit.
"""

import numpy as np
import pytest
from scipy.integrate import quad

from graders.m08._support import MU, arr, circular_state, elements, fmt, num, propagate, ws

RNG = np.random.default_rng(808)
G0 = 9.80665


def test_rocket_dv():
    """rocket_dv agrees with the integrated mass-flow equation"""
    for _ in range(20):
        isp = RNG.uniform(200, 460)
        m0 = RNG.uniform(500, 5000)
        mf = m0 * RNG.uniform(0.2, 0.95)
        got = num(ws.rocket_dv(isp, m0, mf), "rocket_dv")
        # dv = integral of ve * dm / m from mf to m0
        expected = quad(lambda m: isp * G0 / m, mf, m0, epsabs=1e-12)[0]
        if not np.isclose(got, expected, rtol=1e-9):
            hint = ""
            if np.isclose(got, expected / G0, rtol=1e-6):
                hint = "  Off by a factor g0: Isp is in seconds."
            elif np.isclose(got, isp * 9.81 * np.log(m0 / mf), rtol=1e-9):
                hint = "  Standard gravity g0 is not the exact value."
            pytest.fail(f"Isp = {isp:.1f} s, m0 = {m0:.1f} kg, mf = {mf:.1f} kg: expected "
                        f"{expected:.4f} m/s, got {got:.4f}.{hint}", pytrace=False)


def test_propellant_mass():
    """propellant_mass is consistent with rocket_dv"""
    for _ in range(20):
        isp = RNG.uniform(200, 460)
        m0 = RNG.uniform(500, 5000)
        dv = RNG.uniform(10, 3000)
        mp = num(ws.propellant_mass(dv, isp, m0), "propellant_mass")
        if not 0 < mp < m0:
            pytest.fail(f"propellant mass {mp:.3f} kg is outside (0, m0 = {m0:.1f} kg)",
                        pytrace=False)
        dv_back = isp * G0 * np.log(m0 / (m0 - mp))
        if not np.isclose(dv_back, dv, rtol=1e-9):
            pytest.fail(f"dv = {dv:.2f} m/s, Isp = {isp:.1f} s, m0 = {m0:.1f} kg: burning "
                        f"{mp:.4f} kg gives {dv_back:.4f} m/s", pytrace=False)


def _check_hohmann(r1, r2):
    out = ws.hohmann(r1, r2, MU)
    if len(out) != 3:
        pytest.fail("hohmann must return (dv1, dv2, tof)", pytrace=False)
    dv1, dv2, tof = (num(x, "hohmann output") for x in out)
    if dv1 < 0 or dv2 < 0:
        pytest.fail(f"r1 = {r1 / 1e3:.0f} km, r2 = {r2 / 1e3:.0f} km: dv1 and dv2 must be "
                    "magnitudes (>= 0)", pytrace=False)
    r, v = circular_state(r1, 0.4, 1.0, 0.3)
    sgn = 1.0 if r2 > r1 else -1.0
    r_end, v_end = propagate(r, v * (1 + sgn * dv1 / np.linalg.norm(v)), tof)
    rad = np.linalg.norm(r_end)
    if abs(rad - r2) > 1e-6 * r2:
        pytest.fail(f"r1 = {r1 / 1e3:.0f} km, r2 = {r2 / 1e3:.0f} km: after the first burn "
                    f"and tof the radius is {rad / 1e3:.3f} km", pytrace=False)
    if abs(r_end @ v_end) / (rad * np.linalg.norm(v_end)) > 1e-6:
        pytest.fail(f"r1 = {r1 / 1e3:.0f} km, r2 = {r2 / 1e3:.0f} km: tof does not end at the "
                    "apse of the transfer orbit", pytrace=False)
    dv2_true = abs(np.sqrt(MU / r2) - np.linalg.norm(v_end))
    if abs(dv2 - dv2_true) > 1e-6 * np.sqrt(MU / r2):
        pytest.fail(f"r1 = {r1 / 1e3:.0f} km, r2 = {r2 / 1e3:.0f} km: dv2 expected "
                    f"{dv2_true:.4f} m/s, got {dv2:.4f}", pytrace=False)


def test_hohmann_raise():
    """hohmann: dv1, dv2 and tof take a circular orbit to a higher circular orbit"""
    for r1, r2 in [(6778e3, 42164e3), (7000e3, 7500e3), (6678e3, 26560e3)]:
        _check_hohmann(r1, r2)


def test_hohmann_lower():
    """hohmann also works for a transfer to a lower orbit (magnitudes stay positive)"""
    for r1, r2 in [(42164e3, 6778e3), (7500e3, 7000e3)]:
        _check_hohmann(r1, r2)


def test_bielliptic():
    """bielliptic: three burns reach the target circular orbit in the stated time"""
    for r1, rb, r2 in [(7000e3, 210000e3, 105000e3), (7000e3, 150000e3, 150000e3 * 0.6)]:
        out = ws.bielliptic(r1, rb, r2, MU)
        if len(out) != 4:
            pytest.fail("bielliptic must return (dv1, dv2, dv3, tof)", pytrace=False)
        dv1, dv2, dv3, tof = (num(x, "bielliptic output") for x in out)
        r, v = circular_state(r1, 0.2, 0.0, 0.0)
        a1 = 0.5 * (r1 + rb)
        r_b, v_b = propagate(r, v * (1 + dv1 / np.linalg.norm(v)), np.pi * np.sqrt(a1 ** 3 / MU))
        if abs(np.linalg.norm(r_b) - rb) > 1e-6 * rb:
            pytest.fail(f"after dv1 = {dv1:.3f} m/s the apoapsis is "
                        f"{np.linalg.norm(r_b) / 1e3:.1f} km, expected {rb / 1e3:.1f} km",
                        pytrace=False)
        a2 = 0.5 * (rb + r2)
        v_b2 = v_b * (1 + dv2 / np.linalg.norm(v_b))
        a_chk = elements(r_b, v_b2)[0]
        if abs(a_chk - a2) > 1e-6 * a2:
            pytest.fail(f"after dv2 = {dv2:.4f} m/s the periapsis does not reach "
                        f"r2 = {r2 / 1e3:.0f} km", pytrace=False)
        r_f, v_f = propagate(r_b, v_b2, np.pi * np.sqrt(a2 ** 3 / MU))
        dv3_true = abs(np.linalg.norm(v_f) - np.sqrt(MU / r2))
        if abs(dv3 - dv3_true) > 1e-6 * np.sqrt(MU / r2):
            pytest.fail(f"dv3 expected {dv3_true:.4f} m/s, got {dv3:.4f}", pytrace=False)
        tof_true = np.pi * (np.sqrt(a1 ** 3 / MU) + np.sqrt(a2 ** 3 / MU))
        if not np.isclose(tof, tof_true, rtol=1e-9):
            pytest.fail(f"tof expected {tof_true:.1f} s, got {tof:.1f} s", pytrace=False)


def test_plane_change_dv():
    """plane_change_dv equals the size of the velocity vector difference"""
    for _ in range(50):
        v1, v2 = RNG.uniform(1000, 11000, 2)
        dth = RNG.uniform(0, np.pi)
        a = RNG.normal(size=3)
        a /= np.linalg.norm(a)
        b = np.cross(a, RNG.normal(size=3))
        b /= np.linalg.norm(b)
        expected = np.linalg.norm(v2 * (np.cos(dth) * a + np.sin(dth) * b) - v1 * a)
        got = num(ws.plane_change_dv(v1, v2, dth), "plane_change_dv")
        if not np.isclose(got, expected, rtol=1e-9):
            pytest.fail(f"v1 = {v1:.1f}, v2 = {v2:.1f} m/s, angle = {np.degrees(dth):.2f} deg: "
                        f"expected {expected:.4f} m/s, got {got:.4f}", pytrace=False)


def test_hohmann_vectors_inclined():
    """hohmann_dv1_vector then circularize_dv: inclined circular-to-circular transfer"""
    for r1, r2 in [(6778e3, 42164e3), (26560e3, 7000e3)]:
        r, v = circular_state(r1, 0.9, 2.0, 1.1)
        h0 = np.cross(r, v)
        dv1 = arr(ws.hohmann_dv1_vector(r, v, r2, MU), (3,), "hohmann_dv1_vector")
        a_t = 0.5 * (r1 + r2)
        r_a, v_a = propagate(r, v + dv1, np.pi * np.sqrt(a_t ** 3 / MU))
        if abs(np.linalg.norm(r_a) - r2) > 1e-6 * r2:
            pytest.fail(f"r1 = {r1 / 1e3:.0f} km to r2 = {r2 / 1e3:.0f} km: after half a "
                        f"transfer orbit the radius is {np.linalg.norm(r_a) / 1e3:.3f} km",
                        pytrace=False)
        dv2 = arr(ws.circularize_dv(r_a, v_a, MU), (3,), "circularize_dv")
        a, e, _, h = elements(r_a, v_a + dv2)
        if e > 1e-9 or abs(a - r2) > 1e-6 * r2:
            pytest.fail(f"final orbit is not circular at r2: a = {a / 1e3:.3f} km, e = {e:.2e}",
                        pytrace=False)
        if np.linalg.norm(np.cross(h, h0)) / (np.linalg.norm(h) * np.linalg.norm(h0)) > 1e-9 \
                or h @ h0 < 0:
            pytest.fail("the orbit plane or the direction of motion changed", pytrace=False)


def test_circularize_anywhere():
    """circularize_dv works at any point of an eccentric orbit, not only at an apse"""
    for _ in range(10):
        r, v = circular_state(RNG.uniform(7000e3, 20000e3), RNG.uniform(0, 3), RNG.uniform(0, 6),
                              RNG.uniform(0, 6))
        v = v * RNG.uniform(0.9, 1.25) + RNG.normal(size=3) * 300
        h0 = np.cross(r, v)
        dv = arr(ws.circularize_dv(r, v, MU), (3,), "circularize_dv")
        a, e, _, h = elements(r, v + dv)
        if e > 1e-9 or abs(a - np.linalg.norm(r)) > 1e-6 * a:
            pytest.fail(f"r = {fmt(r)}, v = {fmt(v)}: result has e = {e:.2e}, a = {a / 1e3:.2f} km",
                        pytrace=False)
        if np.linalg.norm(np.cross(h, h0)) / (np.linalg.norm(h) * np.linalg.norm(h0)) > 1e-9 \
                or h @ h0 < 0:
            pytest.fail("the orbit plane or the direction of motion changed", pytrace=False)


def test_circularize_equatorial():
    """circularize_equatorial_dv: GTO apogee to GEO in one combined burn"""
    rp, ra = 6578e3, 42164e3
    for inc in np.radians([7.0, 28.5, 51.6]):
        # apogee at the descending node of an inclined GTO
        r, v_c = circular_state(ra, inc, 0.3, np.pi)
        a_gto = 0.5 * (rp + ra)
        v = v_c / np.linalg.norm(v_c) * np.sqrt(MU * (2 / ra - 1 / a_gto))
        dv = arr(ws.circularize_equatorial_dv(r, v, MU), (3,), "circularize_equatorial_dv")
        a, e, i, _ = elements(r, v + dv)
        if e > 1e-9 or abs(a - ra) > 1e-6 * ra or i > 1e-9:
            hint = "  The final orbit is retrograde." if i > np.pi / 2 else ""
            pytest.fail(f"inclination {np.degrees(inc):.1f} deg: final a = {a / 1e3:.2f} km, "
                        f"e = {e:.2e}, i = {np.degrees(i):.4f} deg.{hint}", pytrace=False)
        vc = np.sqrt(MU / ra)
        vgto = np.linalg.norm(v)
        expected = np.sqrt(vc ** 2 + vgto ** 2 - 2 * vc * vgto * np.cos(inc))
        if not np.isclose(np.linalg.norm(dv), expected, rtol=1e-9):
            pytest.fail(f"|dv| = {np.linalg.norm(dv):.3f} m/s, expected {expected:.3f} m/s",
                        pytrace=False)
