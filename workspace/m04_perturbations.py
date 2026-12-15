"""Module 4 workspace: YOUR perturbed-orbit library.

Rules
-----
* You write every function body here yourself. No AI, no copying.
* Allowed: numpy, math, scipy.integrate (solve_ivp, quad) and, in Lesson 4
  only, the `sgp4` library as a black-box SGP4 propagator (`sgp4_rv`).
  The graders use independent references (sympy gradients, their own
  high-accuracy propagations, the `sgp4` library's own TLE reader).
* You may import your own earlier workspace modules (for example your
  Module 3 element conversions). The graders call only the functions in
  this file.
* Run `gnclab check m04.L1` (… L4) to grade. Each lesson grades only its
  own functions.

Conventions (the graders enforce them)
--------------------------------------
* All conventions, with the lesson that teaches each: docs/conventions.md
* SI units everywhere: m, m/s, s, kg, rad. Never km, never degrees,
  unless a name says so.
* A state is a numpy array y = [x, y, z, vx, vy, vz] (m, m/s).
* ECI: inertial frame, z axis along Earth's spin axis. In Lessons 1-3 the
  spin axis is fixed in inertial space (no precession or nutation).
* Altitude h = |r| - R_E (spherical Earth) in Lessons 1-3. Lesson 4 uses
  the WGS-84 ellipsoid for ground stations.
* The constants below are the course values. Use them; do not edit them.
  Sources: Vallado, Fundamentals of Astrodynamics and Applications, 4th ed.
  (constants table, inside back cover; Earth rotation p. 132; tropical year
  Table D-3; atmosphere Table 8-4) and Karney 2012, arXiv:1109.4448
  (WGS-84 f).
  Full list: sources/m04.md.
"""

from __future__ import annotations

import numpy as np

MU = 3.986004418e14          # m^3/s^2, Earth gravitational parameter
R_E = 6378137.0              # m, Earth equatorial radius (WGS-84)
J2 = 1.08262668e-3           # -, second zonal harmonic
OMEGA_E = 7.292115e-5        # rad/s, Earth rotation rate
SUN_RATE = 2 * np.pi / (365.2421897 * 86400.0)   # rad/s, one turn per tropical year
WGS84_F = 1 / 298.257223563  # -, WGS-84 flattening

# Course exponential atmosphere (Lesson 3): the 100-1000 km rows of
# Vallado Table 8-4. One row per band:
#   [base altitude h0 (m), base density rho0 (kg/m^3), scale height H (m)]
# For h0_k <= h < h0_{k+1}:  rho(h) = rho0_k * exp(-(h - h0_k) / H_k).
# Below the first row, use the first row's rho0 and H in the same formula
# (extrapolate); above the last row, extrapolate with the last row.
ATMO_TABLE = np.array([
    [100e3, 5.297e-7, 5.877e3],
    [110e3, 9.661e-8, 7.263e3],
    [120e3, 2.438e-8, 9.473e3],
    [130e3, 8.484e-9, 12.636e3],
    [140e3, 3.845e-9, 16.149e3],
    [150e3, 2.070e-9, 22.523e3],
    [180e3, 5.464e-10, 29.740e3],
    [200e3, 2.789e-10, 37.105e3],
    [250e3, 7.248e-11, 45.546e3],
    [300e3, 2.418e-11, 53.628e3],
    [350e3, 9.518e-12, 53.298e3],
    [400e3, 3.725e-12, 58.515e3],
    [450e3, 1.585e-12, 60.828e3],
    [500e3, 6.967e-13, 63.822e3],
    [600e3, 1.454e-13, 71.835e3],
    [700e3, 3.614e-14, 88.667e3],
    [800e3, 1.170e-14, 124.64e3],
    [900e3, 5.245e-15, 181.05e3],
    [1000e3, 3.019e-15, 268.00e3],
])

# ==========================================================================
# Lesson 1 - Cowell's method and J2              grader: gnclab check m04.L1
# ==========================================================================


def accel_two_body(r):
    """Point-mass gravity acceleration (m/s^2, shape (3,)) at ECI position r (m)."""
    raise NotImplementedError


def accel_j2(r):
    """J2 perturbing acceleration (m/s^2, shape (3,)) at ECI position r (m).

    Only the J2 part: do NOT include the point-mass term. It is the
    gradient of the J2 disturbing potential given in the lesson.
    Relative accuracy 1e-12.
    """
    raise NotImplementedError


def energy_j2(y):
    """Specific energy (J/kg = m^2/s^2) of state y in the two-body + J2 field.

    Kinetic energy minus the full potential (point mass + J2). This is the
    quantity that stays constant along a true two-body + J2 trajectory.
    """
    raise NotImplementedError


def deriv_j2(t, y):
    """Right-hand side dy/dt (shape (6,)) for two-body + J2 (Cowell form).

    Signature f(t, y) as solve_ivp wants it. t is not used.
    """
    raise NotImplementedError


def propagate(f, y0, t_eval):
    """Integrate dy/dt = f(t, y) from t_eval[0] with y(t_eval[0]) = y0.

    Return an array of shape (len(t_eval), 6): the state at each time in
    t_eval (s, increasing). Accuracy requirement for LEO and for highly
    eccentric orbits: position error below 5 m after one day, and relative
    drift of the two-body + J2 energy below 5e-8. Choose method, rtol and
    atol to meet it.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 2 - Secular J2 effects                  grader: gnclab check m04.L2
# ==========================================================================


def j2_secular_rates(a, e, i):
    """Mean-element rates [dRAAN/dt, dargp/dt, dM/dt] (rad/s, shape (3,)).

    a: mean semi-major axis (m), e: mean eccentricity, i: mean inclination
    (rad). First order in J2. dM/dt includes the mean motion.
    """
    raise NotImplementedError


def sun_sync_inclination(h):
    """Inclination (rad) of a circular Sun-synchronous orbit at mean altitude h (m).

    Sun-synchronous: dRAAN/dt == SUN_RATE.
    """
    raise NotImplementedError


def secular_rate_fit(t, angle):
    """Least-squares secular rate (rad/s) of an angle sampled at times t (s).

    `angle` is wrapped (for example to [0, 2*pi) or (-pi, pi]) and has
    short-period ripple. Samples are dense: the angle changes by less than
    pi between neighbours. Return the slope of the best straight line.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 3 - Atmospheric drag                    grader: gnclab check m04.L3
# ==========================================================================


def density_exp(h):
    """Density (kg/m^3) of the course exponential atmosphere ATMO_TABLE at altitude h (m)."""
    raise NotImplementedError


def accel_drag(r, v, B):
    """Drag acceleration (m/s^2, shape (3,)) for ECI position r (m) and velocity v (m/s).

    B = m / (C_D * A) is the ballistic coefficient in kg/m^2. The atmosphere
    co-rotates with Earth (angular velocity OMEGA_E about ECI z). Density
    from density_exp at h = |r| - R_E.
    """
    raise NotImplementedError


def deriv_j2_drag(t, y, B):
    """Right-hand side dy/dt (shape (6,)) for two-body + J2 + drag."""
    raise NotImplementedError


def decay_rate_circular(h, B):
    """Analytic da/dt (m/s, negative) of a near-circular orbit at altitude h (m).

    Assume a non-rotating atmosphere and density_exp(h) at the orbit.
    """
    raise NotImplementedError


def lifetime_circular(h0, B, h_end=150e3):
    """Time (s) for a circular orbit to decay from altitude h0 to h_end (m).

    Use decay_rate_circular along the way (quasi-circular decay). Relative
    accuracy 1e-3.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 4 - TLE and SGP4                        grader: gnclab check m04.L4
# ==========================================================================


def tle_checksum(line):
    """Checksum digit (int 0-9) of a TLE line, computed from its first 68 characters."""
    raise NotImplementedError


def parse_tle(line1, line2):
    """Parse a two-line element set. Return a dict with these keys:

    "satnum" (int), "epoch_year" (int, 4 digits), "epoch_day" (float, day of
    year with fraction, 1.0 = Jan 1 0h UTC), "epoch_jd" (float, Julian date
    of the epoch), "bstar" (float, 1/earth radii), "inc", "raan", "argp", "M"
    (rad), "ecc" (float), "n" (mean motion, rad/s).

    Raise ValueError if a line has the wrong line number or a wrong checksum.
    """
    raise NotImplementedError


def sgp4_rv(line1, line2, t):
    """SGP4 position and velocity in TEME at t seconds after the TLE epoch.

    t: float or 1-D array. Return (r, v), each of shape (len(t), 3), in m
    and m/s. Use the `sgp4` library (sgp4.api.Satrec).
    """
    raise NotImplementedError


def gmst(jd_ut1):
    """Greenwich mean sidereal time (rad, in [0, 2*pi)), IAU-82 model, for a UT1 Julian date."""
    raise NotImplementedError


def teme_to_ecef(r_teme, jd_ut1):
    """Rotate a TEME position (m) to Earth-fixed (pseudo-Earth-fixed, no polar motion)."""
    raise NotImplementedError


def geodetic_to_ecef(lat, lon, h):
    """ECEF position (m) of a point at geodetic lat, lon (rad) and height h (m) on WGS-84."""
    raise NotImplementedError


def ecef_to_geodetic(r):
    """Return (lat, lon, h): geodetic latitude, longitude (rad) and height (m) on WGS-84.

    Accuracy: 1e-9 rad and 1 mm, for any point outside 100 km of Earth's centre,
    also near the poles. lon in (-pi, pi].
    """
    raise NotImplementedError


def elevation_angle(r_sat_ecef, lat, lon, h):
    """Elevation (rad, -pi/2..pi/2) of a satellite seen from a ground station.

    Station at geodetic lat, lon (rad), height h (m). Elevation is measured
    from the local horizontal plane (normal to the geodetic up direction).
    """
    raise NotImplementedError


def j2_vs_sgp4(line1, line2, t):
    """Position difference (m, shape (len(t),)) between your J2 propagation and SGP4.

    Start your two-body + J2 propagation from the SGP4 state at the epoch
    (t = 0) and treat TEME as inertial. t: 1-D array of seconds after the
    epoch, increasing, t[0] >= 0. Return |r_yours(t) - r_sgp4(t)|.
    """
    raise NotImplementedError
