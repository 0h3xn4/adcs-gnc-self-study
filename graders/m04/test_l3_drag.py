"""Grader m04.L3 - Atmospheric drag.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.integrate import quad

from graders.m04._support import (ATMO, MU, OMEGA_E, R_E, arr, coe2rv, fmt, num,
                                  rand_leo_states, ref_a0, ref_aJ2, ref_density, ref_drag,
                                  ref_propagate, ref_rhs_fast, rv2coe, ws)

RNG = np.random.default_rng(4403)


def test_density_at_table_rows():
    """density_exp equals rho0 at every base altitude of the table"""
    for h0, rho0, H in ATMO:
        got = num(ws.density_exp(h0), "density_exp")
        if not np.isclose(got, rho0, rtol=1e-9, atol=0):
            pytest.fail(f"h = {h0 / 1e3:.0f} km: expected {rho0:.4e}, got {got:.4e} kg/m^3",
                        pytrace=False)


def test_density_inside_bands():
    """density_exp follows the scale height of the right band (and the ends of the table)"""
    hs = list(RNG.uniform(100e3, 1000e3, 200)) + [90e3, 1200e3, 999.9e3, 149.999e3]
    for h in hs:
        got = num(ws.density_exp(h), "density_exp")
        exp = ref_density(h)
        if not np.isclose(got, exp, rtol=1e-9, atol=0):
            hint = ""
            k = max(0, min(len(ATMO) - 1, int(np.searchsorted(ATMO[:, 0], h, side="right")) - 1))
            if k + 1 < len(ATMO):
                h1, r1, H1 = ATMO[k + 1]
                if np.isclose(got, r1 * np.exp(-(h - h1) / H1), rtol=1e-9, atol=0):
                    hint = "  The band above was used."
            pytest.fail(f"h = {h / 1e3:.3f} km: expected {exp:.5e}, got {got:.5e} kg/m^3.{hint}",
                        pytrace=False)


def test_accel_drag_value():
    """accel_drag matches -1/2 rho |v_rel| v_rel / B with a co-rotating atmosphere"""
    for y in rand_leo_states(100, RNG, hmin=150e3, hmax=900e3, tail=0.0):
        B = RNG.uniform(10, 300)
        got = arr(ws.accel_drag(y[:3], y[3:], B), (3,), "accel_drag")
        exp = ref_drag(y[:3], y[3:], B)
        if not np.allclose(got, exp, rtol=1e-9, atol=1e-25):
            hint = ""
            if np.allclose(got, ref_drag(y[:3], y[3:], B, rotating=False), rtol=1e-9, atol=0):
                hint = "  The atmosphere does not rotate in your model."
            elif np.allclose(got, exp * B * B, rtol=1e-9, atol=0):
                hint = "  B enters inverted."
            elif np.allclose(got, 2 * exp, rtol=1e-9, atol=0):
                hint = "  Factor 2 too large."
            elif np.allclose(got, -exp, rtol=1e-9, atol=0):
                hint = "  Sign flipped: drag must oppose the relative velocity."
            else:
                vrel = y[3:] - np.cross([0, 0, OMEGA_E], y[:3])
                d = got @ vrel / (np.linalg.norm(got) * np.linalg.norm(vrel) + 1e-300)
                if d > -1 + 1e-9:
                    hint = "  Not anti-parallel to the velocity relative to the air."
                else:
                    hint = "  Right direction, wrong magnitude (check the density altitude)."
            pytest.fail(f"B = {B:.1f} kg/m^2, h = {(np.linalg.norm(y[:3]) - R_E) / 1e3:.1f} km: "
                        f"expected {fmt(exp)}, got {fmt(got)} m/s^2.{hint}", pytrace=False)


def test_accel_drag_corotating_body():
    """a body at rest relative to the rotating atmosphere feels no drag"""
    for _ in range(10):
        d = RNG.normal(size=3)
        r = d / np.linalg.norm(d) * (R_E + RNG.uniform(200e3, 600e3))
        v = np.cross([0, 0, OMEGA_E], r)
        got = arr(ws.accel_drag(r, v, 50.0), (3,), "accel_drag")
        if np.linalg.norm(got) > 1e-20:
            pytest.fail(f"v = omega_E x r gives drag {fmt(got)} m/s^2", pytrace=False)


def test_deriv_j2_drag():
    """deriv_j2_drag returns [v, a_two_body + a_J2 + a_drag]"""
    for y in rand_leo_states(50, RNG, hmin=150e3, hmax=900e3, tail=0.0):
        B = RNG.uniform(10, 300)
        got = arr(ws.deriv_j2_drag(0.0, y, B), (6,), "deriv_j2_drag")
        grav = ref_rhs_fast(0.0, y)
        drag = ref_drag(y[:3], y[3:], B)
        exp = grav + np.concatenate([np.zeros(3), drag])
        # the drag part is tiny next to gravity: check it on its own first
        got_drag = got[3:] - grav[3:]
        if not np.allclose(got_drag, drag, rtol=1e-5, atol=1e-14):
            hint = "  No drag in it." if np.allclose(got_drag, 0, atol=1e-14) else ""
            pytest.fail(f"drag part of the derivative: expected {fmt(drag)}, got {fmt(got_drag)} "
                        f"m/s^2.{hint}", pytrace=False)
        if not np.allclose(got, exp, rtol=1e-11, atol=1e-13):
            pytest.fail(f"expected {fmt(exp)}, got {fmt(got)}", pytrace=False)


def test_energy_loss_equals_drag_power():
    """along deriv_j2_drag, the J2 energy changes at the rate v . a_drag"""
    for y in rand_leo_states(20, RNG, hmin=200e3, hmax=500e3, tail=0.0):
        B = 40.0
        f = arr(ws.deriv_j2_drag(0.0, y, B), (6,), "deriv_j2_drag")
        # dE/dt = v . dv/dt - grad(U) . dr/dt, with grad(U) from the sympy reference
        dE = y[3:] @ f[3:] - (ref_a0(y[:3]) + ref_aJ2(y[:3])) @ f[:3]
        power = y[3:] @ ref_drag(y[:3], y[3:], B)
        if not np.isclose(dE, power, rtol=1e-5, atol=1e-12):
            pytest.fail(f"dE/dt = {dE:.4e} W/kg, drag power v . a_drag = {power:.4e} W/kg",
                        pytrace=False)


def test_decay_rate_matches_propagation():
    """decay_rate_circular matches a numerical two-body + drag propagation"""
    for h, B, days in [(300e3, 50.0, 1.0), (400e3, 10.0, 1.0)]:
        a = R_E + h

        def f(t, y):
            r = y[:3]
            return np.concatenate([y[3:], -MU * r / np.linalg.norm(r) ** 3
                                   + ref_drag(r, y[3:], B, rotating=False)])

        t = np.linspace(0, days * 86400, 400)
        Y = ref_propagate(f, coe2rv(a, 0.0, 0.9, 0.0, 0.0, 0.0), t, rtol=1e-11, atol=1e-6)
        rate = np.polyfit(t, rv2coe(Y)[0] - a, 2)[1]
        got = num(ws.decay_rate_circular(h, B), "decay_rate_circular")
        if not np.isclose(got, rate, rtol=0.02):
            pytest.fail(f"h = {h / 1e3:.0f} km, B = {B:.0f} kg/m^2: propagation gives "
                        f"da/dt = {rate:.4e} m/s, you give {got:.4e} m/s", pytrace=False)


def test_decay_rate_scaling():
    """decay_rate_circular is negative and scales with 1/B"""
    r1 = num(ws.decay_rate_circular(350e3, 20.0), "decay_rate_circular")
    r2 = num(ws.decay_rate_circular(350e3, 80.0), "decay_rate_circular")
    if r1 >= 0:
        pytest.fail("da/dt must be negative", pytrace=False)
    if not np.isclose(r1 / r2, 4.0, rtol=1e-9):
        pytest.fail(f"B x 4 changes da/dt by a factor {r1 / r2:.4f}", pytrace=False)


def _ref_lifetime(h0, B, h_end):
    def rate(h):
        return ref_density(h) * np.sqrt(MU * (R_E + h)) / B

    edges = [h_end] + [x for x in ATMO[:, 0] if h_end < x < h0] + [h0]
    return sum(quad(lambda h: 1 / rate(h), lo, hi, epsrel=1e-12)[0]
               for lo, hi in zip(edges[:-1], edges[1:]))


def test_lifetime():
    """lifetime_circular agrees with an independent quadrature of dt = da / (da/dt)"""
    for h0, B, h_end in [(400e3, 50.0, 150e3), (550e3, 30.0, 150e3), (330e3, 120.0, 200e3),
                         (700e3, 100.0, 150e3)]:
        got = num(ws.lifetime_circular(h0, B, h_end), "lifetime_circular")
        exp = _ref_lifetime(h0, B, h_end)
        if not np.isclose(got, exp, rtol=1e-3):
            pytest.fail(f"h0 = {h0 / 1e3:.0f} km, B = {B:.0f}, h_end = {h_end / 1e3:.0f} km: "
                        f"expected {exp / 86400:.2f} days, got {got / 86400:.2f} days",
                        pytrace=False)
