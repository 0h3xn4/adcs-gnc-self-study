"""Module 3 workspace: YOUR two-body orbit library.

Rules
-----
* You write every function body here yourself. No AI, no copying.
* Use only numpy (and math). scipy is the grader's independent reference,
  so do not use it here.
* Run `gnclab check m03.L1` (… L4) to grade. Each lesson grades only its
  own functions, so you can work lesson by lesson.
* You may import your Module 1 code, for example
  `from workspace.m01_attitude import R1, R3`. The m03 graders do not
  require Module 1 to be solved, but your m03 functions then depend on it.

Conventions (the graders enforce them)
--------------------------------------
* All conventions, with the lesson that teaches each: docs/conventions.md
* SI units everywhere: metres, seconds, radians, m^3/s^2.
  (Only the drills use km and km/s, and they say so.)
* Vectors are numpy arrays of shape (3,). A state is (r, v) or x = [r, v],
  shape (6,).
* ECI: Earth-centred, z along the spin axis. With the simple GMST rotation of
  Lesson 4 it acts as a frame of date, not J2000/GCRF.
* DCMs are PASSIVE, as in Module 1: r_B = A_BN @ r_N.
* Classical orbital elements are the array coe = [a, e, i, raan, argp, nu]:
  semi-major axis a (m, NEGATIVE for a hyperbola), eccentricity e,
  inclination i in [0, pi], right ascension of the ascending node raan,
  argument of periapsis argp and true anomaly nu, all three in [0, 2*pi).
  Parabolic orbits (e == 1) are out of scope.
* Constants: mu and R_EARTH from Vallado 4th ed. (constants table inside
  the back cover); WGS-84 a from M&C 2.6.3 and Karney, arXiv:1109.4448,
  Table 1; the exact WGS-84 f from Karney Table 1 (M&C rounds it).
  Sources for the module: sources/m03.md.
"""

from __future__ import annotations

import numpy as np

MU_EARTH = 3.986004418e14       # m^3/s^2, Earth gravitational parameter
R_EARTH = 6378137.0             # m, Earth equatorial radius (WGS-84 a)
WGS84_A = 6378137.0             # m, WGS-84 semi-major axis
WGS84_F = 1.0 / 298.257223563   # WGS-84 flattening
OMEGA_EARTH = 7.292115e-5       # rad/s, Earth rotation rate (Vallado 4th ed., p. 132)
J2000_JD = 2451545.0            # Julian date of the J2000.0 epoch

# ==========================================================================
# Lesson 1 - The two-body problem                grader: gnclab check m03.L1
# ==========================================================================


def two_body_rhs(t, x, mu=MU_EARTH):
    """Right-hand side of the two-body equations of motion.

    x = [r, v] (shape (6,), m and m/s). Return dx/dt = [v, a] (shape (6,)).
    The signature (t, x) fits scipy.integrate.solve_ivp and your own RK4.
    """
    raise NotImplementedError


def angular_momentum(r, v):
    """Specific angular momentum vector h (m^2/s, shape (3,))."""
    raise NotImplementedError


def specific_energy(r, v, mu=MU_EARTH):
    """Specific mechanical energy (J/kg = m^2/s^2), a float."""
    raise NotImplementedError


def eccentricity_vector(r, v, mu=MU_EARTH):
    """Eccentricity vector (dimensionless, shape (3,)). It points to periapsis."""
    raise NotImplementedError


def semi_major_axis(r, v, mu=MU_EARTH):
    """Semi-major axis a (m) from the state. a < 0 for a hyperbola.

    Not tested for a parabola (energy exactly 0).
    """
    raise NotImplementedError


def orbital_period(a, mu=MU_EARTH):
    """Period (s) of a closed orbit with semi-major axis a (m).

    Raise ValueError if a <= 0 (an open orbit has no period).
    """
    raise NotImplementedError


def vis_viva_speed(r, a, mu=MU_EARTH):
    """Speed (m/s) at distance r (m, a scalar) on an orbit with semi-major axis a (m)."""
    raise NotImplementedError


def conic_radius(p, e, nu):
    """Distance r (m) at true anomaly nu (rad) on a conic with semi-latus rectum p (m)."""
    raise NotImplementedError


# ==========================================================================
# Lesson 2 - Orbital elements                    grader: gnclab check m03.L2
# ==========================================================================


def dcm_eci_to_pqw(raan, i, argp):
    """Passive DCM A_PN from ECI to the perifocal frame PQW: r_P = A_PN @ r_N.

    P points to periapsis, W along the angular momentum, Q = W x P.
    """
    raise NotImplementedError


def coe2rv(coe, mu=MU_EARTH):
    """Classical elements -> ECI state.

    coe = [a, e, i, raan, argp, nu] (see the module docstring).
    Return (r, v): two arrays of shape (3,), m and m/s.
    Must also work for e = 0 and i = 0 (use the angles as they are given).
    """
    raise NotImplementedError


def rv2coe(r, v, mu=MU_EARTH, tol=1e-10):
    """ECI state -> classical elements [a, e, i, raan, argp, nu] (np.array, shape (6,)).

    Ranges: i in [0, pi]; raan, argp, nu in [0, 2*pi). Quadrants must be right.

    Special cases. An orbit is "circular" if e < tol and "equatorial" if
    i < tol or pi - i < tol. Set the undefined angles to 0 and put the
    defined combined angle in the free slot:
      * circular, inclined:      argp = 0, nu = argument of latitude u
      * elliptic/hyperbolic, equatorial:
                                 raan = 0, argp = true longitude of periapsis
      * circular, equatorial:    raan = 0, argp = 0, nu = true longitude
    Longitudes are measured from the ECI x axis in the direction of motion.
    With this rule coe2rv(rv2coe(r, v)) returns (r, v) in every case.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 3 - Kepler's equation and propagation   grader: gnclab check m03.L3
# ==========================================================================


def kepler_E(M, e, tol=1e-13, max_iter=50):
    """Solve M = E - e sin(E) for the eccentric anomaly E (rad), 0 <= e < 1.

    M is any real number (not only [0, 2*pi)). Return the unique real root.
    Must converge for every M and for e up to 0.99. Stop after max_iter
    iterations; raise RuntimeError if not converged then.
    """
    raise NotImplementedError


def kepler_H(M, e, tol=1e-13, max_iter=50):
    """Solve M = e sinh(H) - H for the hyperbolic anomaly H (rad), e > 1.

    M is any real number, also large (|M| up to 1e4). Same rules as kepler_E.
    """
    raise NotImplementedError


def true_from_eccentric(E, e):
    """True anomaly nu (rad) from eccentric anomaly E (rad), 0 <= e < 1.

    nu must lie in the same half-revolution as E (both in [0, pi] or both
    in [pi, 2*pi], modulo 2*pi). Any 2*pi offset is accepted.
    """
    raise NotImplementedError


def eccentric_from_true(nu, e):
    """Eccentric anomaly E (rad) from true anomaly nu (rad), 0 <= e < 1. Same rules."""
    raise NotImplementedError


def true_from_hyperbolic(H, e):
    """True anomaly nu (rad, in (-pi, pi)) from hyperbolic anomaly H (rad), e > 1."""
    raise NotImplementedError


def hyperbolic_from_true(nu, e):
    """Hyperbolic anomaly H (rad) from true anomaly nu (rad), e > 1.

    nu is on the hyperbola: |nu| < acos(-1/e).
    """
    raise NotImplementedError


def propagate_kepler(r0, v0, dt, mu=MU_EARTH):
    """Two-body state after time dt (s, may be negative or many periods).

    r0, v0 in m and m/s (ECI). Return (r, v). Elliptic (e up to 0.99) and
    hyperbolic orbits, also near-circular and equatorial ones.
    Accuracy: 1e-6 relative to a high-accuracy numerical integration.
    Use f and g functions (with Kepler's equation or universal variables).
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 4 - Frames and time                     grader: gnclab check m03.L4
# ==========================================================================


def julian_date(year, month, day, hour=0, minute=0, second=0.0):
    """Julian date (days) of a Gregorian date and time, 1 Mar 1900 - 28 Feb 2100.

    The time scale is whatever the input is in (UT1 here). second may be
    fractional.
    """
    raise NotImplementedError


def gmst(jd_ut1):
    """Greenwich mean sidereal time (rad, in [0, 2*pi)) with the IAU-82 model.

    jd_ut1 is the Julian date in UT1 (take UT1 = UTC in this course).
    """
    raise NotImplementedError


def eci_to_ecef(r_eci, theta):
    """Position ECI -> ECEF: a rotation about z by the GMST angle theta (rad).

    Precession, nutation and polar motion are ignored (Lesson 4 explains).
    """
    raise NotImplementedError


def ecef_to_eci(r_ecef, theta):
    """Inverse of eci_to_ecef."""
    raise NotImplementedError


def eci_to_ecef_velocity(r_eci, v_eci, theta, omega_e=OMEGA_EARTH):
    """Velocity relative to the rotating Earth, in ECEF components (m/s).

    The ECEF frame turns about z at omega_e (rad/s).
    """
    raise NotImplementedError


def geodetic_to_ecef(lat, lon, h):
    """WGS-84 geodetic latitude lat, longitude lon (rad) and height h (m) -> ECEF position (m)."""
    raise NotImplementedError


def ecef_to_geodetic(r_ecef):
    """ECEF position (m) -> (lat, lon, h) on WGS-84.

    lat in [-pi/2, pi/2], lon in (-pi, pi], h in m. Accuracy: 1e-9 rad and
    1 mm, for heights from -5 km to 400 000 km, also at and near the poles.
    """
    raise NotImplementedError


def dcm_eci_to_ric(r, v):
    """Passive DCM A_RN from ECI to the RIC frame (radial, in-track, cross-track).

    R along r, C along h = r x v, I = C x R. Rows of A_RN are R, I, C in ECI.
    """
    raise NotImplementedError


def dcm_eci_to_lvlh(r, v):
    """Passive DCM from ECI to LVLH in this course's convention.

    z = -r/|r| (to the Earth centre), y = -h/|h|, x = y x z (rows x, y, z).
    """
    raise NotImplementedError
