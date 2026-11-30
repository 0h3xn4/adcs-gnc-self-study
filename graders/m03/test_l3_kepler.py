"""Grader m03.L3 - Kepler's equation and propagation.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.optimize import brentq

from graders.m03._support import (MU, TWO_PI, angdiff, pair, rand_elements, ref_coe2rv,
                                  ref_propagate, rel, scalar, time_limit, ws)

RNG = np.random.default_rng(3303)


def _ref_E(M, e):
    return brentq(lambda E: E - e * np.sin(E) - M, M - 1.0, M + 1.0, xtol=1e-15, rtol=1e-15)


def _ref_H(M, e):
    hi = np.arcsinh(abs(M) / (e - 1.0)) + 1.0
    return brentq(lambda H: e * np.sinh(H) - H - M, -hi, hi, xtol=1e-15, rtol=1e-15)


def _ref_nu_from_E(E, e):
    d = 1 - e * np.cos(E)
    return np.arctan2(np.sqrt(1 - e * e) * np.sin(E) / d, (np.cos(E) - e) / d)


def _ref_nu_from_H(H, e):
    d = e * np.cosh(H) - 1
    return np.arctan2(np.sqrt(e * e - 1) * np.sinh(H) / d, (e - np.cosh(H)) / d)


def test_kepler_E_all_M():
    """kepler_E solves Kepler's equation for e in [0, 0.99] and any M"""
    Ms = np.concatenate([np.linspace(-20, 20, 81), [0.0, 1e-9, np.pi, -np.pi, TWO_PI, 3 * np.pi,
                                                    1e3 + 0.1]])
    with time_limit(10, "kepler_E"):
        for e in [0.0, 0.1, 0.5, 0.8, 0.9, 0.95, 0.99]:
            for M in Ms:
                try:
                    E = scalar(ws.kepler_E(M, e), "kepler_E")
                except RuntimeError:
                    pytest.fail(f"no convergence for M = {M:.6g}, e = {e}", pytrace=False)
                ref = _ref_E(M, e)
                if not abs(E - ref) <= 1e-10 * max(1.0, abs(ref)):
                    hint = ""
                    if abs(angdiff(E, ref)) < 1e-9:
                        hint = "  Right angle, wrong revolution: E must be the root near M."
                    pytest.fail(f"M = {M:.6g}, e = {e}: E = {E:.12f}, expected {ref:.12f}.{hint}",
                                pytrace=False)


def test_kepler_E_hard_cases():
    """kepler_E converges for e = 0.99 near periapsis (small M) and returns full accuracy"""
    with time_limit(10, "kepler_E"):
        for e in [0.97, 0.98, 0.99]:
            for M in [1e-6, 1e-4, 1e-3, 0.01, 0.05, 0.1, 0.3, TWO_PI - 0.01, -0.02, 6.0]:
                try:
                    E = scalar(ws.kepler_E(M, e), "kepler_E")
                except RuntimeError:
                    pytest.fail(f"no convergence for M = {M}, e = {e}", pytrace=False)
                ref = _ref_E(M, e)
                if not abs(E - ref) <= 1e-10:
                    pytest.fail(f"M = {M}, e = {e}: E = {E:.12f}, expected {ref:.12f}. "
                                "A poor start value makes Newton jump to a wrong place.",
                                pytrace=False)


def test_kepler_E_iteration_limit():
    """kepler_E raises RuntimeError when max_iter is too small"""
    with time_limit(5, "kepler_E"):
        try:
            ws.kepler_E(2.0, 0.9, tol=1e-15, max_iter=1)
        except RuntimeError:
            return
    pytest.fail("kepler_E(2.0, 0.9, tol=1e-15, max_iter=1) returned instead of raising "
                "RuntimeError", pytrace=False)


def test_kepler_H():
    """kepler_H solves the hyperbolic Kepler equation for e in [1.01, 10] and |M| up to 1e4"""
    with time_limit(10, "kepler_H"):
        for e in [1.01, 1.1, 1.5, 3.0, 10.0]:
            for M in [0.0, 1e-6, 0.01, 0.5, 1.0, 5.0, 30.0, 300.0, 1e4, -0.3, -50.0, -1e4]:
                try:
                    H = scalar(ws.kepler_H(M, e), "kepler_H")
                except RuntimeError:
                    pytest.fail(f"no convergence for M = {M}, e = {e}", pytrace=False)
                ref = _ref_H(M, e)
                if not abs(H - ref) <= 1e-10 * max(1.0, abs(ref)):
                    pytest.fail(f"M = {M}, e = {e}: H = {H:.12f}, expected {ref:.12f}",
                                pytrace=False)


def test_true_eccentric_conversions():
    """true_from_eccentric and eccentric_from_true agree with the geometry, incl. 180 deg"""
    for e in [0.0, 0.2, 0.7, 0.99]:
        for E in np.concatenate([np.linspace(0, TWO_PI, 37), [np.pi, 1e-9, TWO_PI - 1e-9]]):
            nu = scalar(ws.true_from_eccentric(E, e), "true_from_eccentric")
            ref = _ref_nu_from_E(E, e)
            if not np.isfinite(nu) or abs(angdiff(nu, ref)) > 1e-10:
                hint = ""
                if np.isfinite(nu) and abs(angdiff(nu, -ref)) < 1e-9:
                    hint = "  Mirror image: a quadrant check is wrong."
                pytest.fail(f"E = {np.degrees(E):.2f} deg, e = {e}: nu = {np.degrees(nu):.6f} "
                            f"deg, expected {np.degrees(ref):.6f} deg.{hint}", pytrace=False)
            back = scalar(ws.eccentric_from_true(ref, e), "eccentric_from_true")
            if not np.isfinite(back) or abs(angdiff(back, E)) > 1e-9:
                pytest.fail(f"nu = {np.degrees(ref):.4f} deg, e = {e}: E = {np.degrees(back):.6f}"
                            f" deg, expected {np.degrees(E) % 360:.6f} deg", pytrace=False)


def test_hyperbolic_conversions():
    """true_from_hyperbolic and hyperbolic_from_true agree with the geometry"""
    for e in [1.05, 1.5, 4.0]:
        for H in np.linspace(-6, 6, 49):
            nu = scalar(ws.true_from_hyperbolic(H, e), "true_from_hyperbolic")
            ref = _ref_nu_from_H(H, e)
            if not np.isfinite(nu) or abs(angdiff(nu, ref)) > 1e-10:
                pytest.fail(f"H = {H:.3f}, e = {e}: nu = {nu:.9f}, expected {ref:.9f} rad",
                            pytrace=False)
            back = scalar(ws.hyperbolic_from_true(ref, e), "hyperbolic_from_true")
            if not abs(back - H) <= 1e-8 * max(1.0, abs(H)):
                pytest.fail(f"nu = {ref:.6f} rad, e = {e}: H = {back:.9f}, expected {H:.9f}",
                            pytrace=False)


def _check_prop(r0, v0, dt, label):
    with time_limit(10, "propagate_kepler"):
        try:
            out = ws.propagate_kepler(r0, v0, dt, MU)
        except (RuntimeError, ValueError, FloatingPointError, ZeroDivisionError) as exc:
            pytest.fail(f"{label}, dt = {dt:.1f} s: propagate_kepler raised "
                        f"{type(exc).__name__}: {exc}", pytrace=False)
    r, v = pair(out, "propagate_kepler")
    if not (np.all(np.isfinite(r)) and np.all(np.isfinite(v))):
        pytest.fail(f"{label}, dt = {dt:.1f} s: non-finite result", pytrace=False)
    r_ref, v_ref = ref_propagate(r0, v0, dt)
    if not (rel(r, r_ref) < 1e-6 and rel(v, v_ref) < 1e-6):
        hint = ""
        r_back, _ = ref_propagate(r0, v0, -dt) if dt != 0 else (None, None)
        if r_back is not None and rel(r, r_back) < 1e-6:
            hint = "  The result matches propagation by -dt: check the sign of time."
        pytest.fail(f"{label}, dt = {dt:.1f} s: position error {rel(r, r_ref):.1e}, velocity "
                    f"error {rel(v, v_ref):.1e} (relative, limit 1e-6).{hint}", pytrace=False)


def test_propagate_elliptic():
    """propagate_kepler matches numerical integration on ellipses (forward, backward, many revolutions)"""
    for _ in range(10):
        el = rand_elements(RNG, (0.0, 0.9))
        T = TWO_PI * np.sqrt(el[0] ** 3 / MU)
        dt = RNG.uniform(0.05, 4.0) * T * RNG.choice([1, -1])
        _check_prop(*ref_coe2rv(*el), dt, f"ellipse e = {el[1]:.3f}")


def test_propagate_high_eccentricity():
    """propagate_kepler handles e = 0.99 through periapsis"""
    rp = 6.8e6
    for e in [0.95, 0.99]:
        a = rp / (1 - e)
        T = TWO_PI * np.sqrt(a ** 3 / MU)
        for nu0, frac in [(np.pi, 0.5), (3.0, 0.52), (-0.5, 1.3), (2.0, -0.7)]:
            r0, v0 = ref_coe2rv(a, e, 1.1, 0.4, 2.2, nu0)
            _check_prop(r0, v0, frac * T, f"e = {e}, nu0 = {nu0:.2f} rad")


def test_propagate_hyperbolic():
    """propagate_kepler handles hyperbolas through periapsis, both time directions"""
    for e in [1.1, 1.8, 3.0]:
        a = -6.8e6 / (e - 1)
        nu_inf = np.arccos(-1 / e)
        for nu0, dt in [(-0.8 * nu_inf, 2.0e4), (0.3, -1.5e4), (-0.2, 3600.0)]:
            r0, v0 = ref_coe2rv(a, e, 0.6, 5.0, 1.0, nu0 % TWO_PI)
            _check_prop(r0, v0, dt, f"hyperbola e = {e}")


def test_propagate_special_orbits():
    """propagate_kepler works for circular and equatorial orbits and returns the start state for dt = 0"""
    cases = [(7.0e6, 0.0, 0.9, 1.0, 0.0, 0.3), (4.2164e7, 0.0, 0.0, 0.0, 0.0, 1.0),
             (2.0e7, 0.4, 0.0, 0.0, 1.0, 4.0), (7.0e6, 1e-8, np.pi, 0.0, 0.0, 2.0)]
    for el in cases:
        r0, v0 = ref_coe2rv(*el)
        r, v = pair(ws.propagate_kepler(r0, v0, 0.0, MU), "propagate_kepler")
        if rel(r, r0) > 1e-12 or rel(v, v0) > 1e-12:
            pytest.fail(f"dt = 0 changed the state for e = {el[1]}, i = {el[2]:.2f}",
                        pytrace=False)
        T = TWO_PI * np.sqrt(el[0] ** 3 / MU)
        _check_prop(r0, v0, 0.37 * T, f"e = {el[1]}, i = {el[2]:.2f} rad")
