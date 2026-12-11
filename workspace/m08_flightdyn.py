"""Module 8 workspace: YOUR flight-dynamics library.

Rules
-----
* You write every function body here yourself. No AI, no copying.
* Use numpy (and math). One exception: in Lesson 4 you may use
  scipy.integrate.solve_ivp as a general ODE integrator (or your own RK4
  from Module 1). Do not use any other scipy routine here: the graders use
  scipy as their independent reference.
* Run `gnclab check m08.L1` (… L5) to grade. Each lesson grades only its
  own functions, so you can work lesson by lesson.
* You may import your earlier work, e.g.
  `from workspace.m01_attitude import skew, rk4_step`. The graders of this
  module do not need it.

Units and conventions (the graders enforce them)
------------------------------------------------
* All conventions, with the lesson that teaches each: docs/conventions.md
* SI units everywhere: m, m/s, s, kg, rad. Vectors are numpy arrays of
  shape (3,); states are shape (6,) = [r, v].
* Inertial frame: Earth-centred inertial (ECI). The two-body model has no
  J2, drag or third bodies.
* mu is the gravitational parameter in m^3/s^2. Default: MU_EARTH. Every
  function must use the mu it is given (one grader uses km and km/s with
  mu = 398600 km^3/s^2; the formulas do not care about the unit system).
* Standard gravity g0 = 9.80665 m/s^2 (adopted constant, U.S. Standard
  Atmosphere 1976, p. 3).
* "Prograde" means the angular momentum r x v has a positive z component.
* RIC relative frame (Lesson 5; Hill frame, Vallado's RSW, §6.8):
    x = R, radial, along r_chief (outward),
    z = C, cross-track, along h_chief = r_chief x v_chief,
    y = I, in-track, y = z x x (along the velocity for a circular chief).
  A relative state is [x, y, z, xdot, ydot, zdot], with derivatives taken
  in the rotating RIC frame.
  This is NOT the course LVLH of Module 3, Lesson 4 (M&C Eq. 2.78: z to
  the Earth's centre, y = -h). Do not mix the two: the signs differ.
"""

from __future__ import annotations

import numpy as np

MU_EARTH = 3.986004418e14   # m^3/s^2
R_EARTH = 6378137.0         # m
G0 = 9.80665                # m/s^2

# ==========================================================================
# Lesson 1 - Impulsive manoeuvres                grader: gnclab check m08.L1
# ==========================================================================


def rocket_dv(isp, m0, mf):
    """Ideal delta-v (m/s) of a burn with specific impulse `isp` (s) that takes
    the mass from m0 to mf (kg)."""
    raise NotImplementedError


def propellant_mass(dv, isp, m0):
    """Propellant mass (kg) used to give delta-v `dv` (m/s) to a vehicle of
    initial mass m0 (kg) with specific impulse `isp` (s)."""
    raise NotImplementedError


def hohmann(r1, r2, mu=MU_EARTH):
    """Hohmann transfer between coplanar circular orbits of radius r1 and r2 (m).

    Return (dv1, dv2, tof): the two delta-v MAGNITUDES (m/s, both >= 0) and
    the transfer time (s). r2 may be smaller than r1.
    """
    raise NotImplementedError


def bielliptic(r1, rb, r2, mu=MU_EARTH):
    """Bi-elliptic transfer from radius r1 to r2 via the intermediate apoapsis rb.

    rb >= max(r1, r2). Return (dv1, dv2, dv3, tof): magnitudes (m/s) and the
    total transfer time (s).
    """
    raise NotImplementedError


def plane_change_dv(v1, v2, dtheta):
    """Delta-v magnitude (m/s) of one burn that changes the speed from v1 to v2
    (m/s) and turns the velocity direction by the angle dtheta (rad)."""
    raise NotImplementedError


def hohmann_dv1_vector(r, v, r2, mu=MU_EARTH):
    """First Hohmann burn as a VECTOR (m/s, shape (3,)).

    (r, v) is a state on a circular orbit of any inclination. After the burn
    the spacecraft is on the Hohmann transfer orbit to radius r2 (higher or
    lower), in the same plane and with the same direction of motion.
    """
    raise NotImplementedError


def circularize_dv(r, v, mu=MU_EARTH):
    """Delta-v vector (m/s) that makes the orbit circular with radius |r|.

    Works at any point of any orbit (not only at an apse). The orbit plane and
    the direction of motion do not change. Accuracy: final e < 1e-9.
    """
    raise NotImplementedError


def circularize_equatorial_dv(r, v, mu=MU_EARTH):
    """Delta-v vector (m/s) of ONE combined burn to a circular, equatorial,
    prograde orbit of radius |r|.

    Precondition: r lies in the equatorial plane (the spacecraft is at a node).
    Typical use: GTO apogee to GEO.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 2 - Universal variables, Lambert        grader: gnclab check m08.L2
# ==========================================================================


def stumpff_C(z):
    """Stumpff function C(z) for any real z (float in, float out).

    Relative accuracy 1e-12 for every z, including z = 0 and |z| << 1.
    """
    raise NotImplementedError


def stumpff_S(z):
    """Stumpff function S(z) for any real z. Relative accuracy 1e-12 for every z."""
    raise NotImplementedError


def kepler_propagate(r0, v0, dt, mu=MU_EARTH):
    """Two-body propagation with the universal variable and Lagrange f, g.

    Return (r, v) at time t0 + dt. Must work for elliptic, parabolic and
    hyperbolic orbits, for several revolutions, for dt < 0 and for dt = 0.
    Accuracy: 1e-8 relative in position and velocity.
    """
    raise NotImplementedError


def lambert(r1, r2, tof, mu=MU_EARTH, prograde=True):
    """Solve Lambert's problem, zero revolutions (single arc).

    Return (v1, v2): the velocity at r1 that reaches r2 after `tof` seconds,
    and the arrival velocity at r2. prograde=True selects the transfer with
    (r1 x v1)_z > 0; prograde=False the one with (r1 x v1)_z < 0. The
    transfer angle may be above 180 deg. Transfer angles of exactly 0 or
    180 deg are not tested.

    Accuracy: propagating (r1, v1) for tof must reach r2 within 1e-6 |r2|.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 3 - Initial orbit determination         grader: gnclab check m08.L3
# ==========================================================================


def radec_to_los(ra, dec):
    """Unit line-of-sight vector (inertial) for right ascension `ra` and
    declination `dec` (rad)."""
    raise NotImplementedError


def gibbs(r1, r2, r3, mu=MU_EARTH):
    """Gibbs method: velocity at r2 (m/s) from three position vectors on one orbit.

    The positions are in time order and well separated (more than a few
    degrees). Raise ValueError if the three vectors are not coplanar to
    within about 1e-3 rad.
    """
    raise NotImplementedError


def herrick_gibbs(r1, r2, r3, t1, t2, t3, mu=MU_EARTH):
    """Herrick-Gibbs method: velocity at r2 (m/s) from three closely spaced
    positions at times t1 < t2 < t3 (s). Spacing need not be equal.

    Accuracy: 0.02 m/s for a LEO orbit and spacings up to 60 s.
    """
    raise NotImplementedError


def gauss_angles(L, R, t, mu=MU_EARTH):
    """Gauss angles-only initial orbit determination.

    L: (3, 3) array, row i is the unit line of sight at time t[i] (inertial).
    R: (3, 3) array, row i is the observer's inertial position at t[i] (m).
       (The observer rotates with the Earth, so the three rows differ.)
    t: (3,) observation times (s).

    Return (r2, v2) at t[1]. Solve the eighth-degree polynomial for the first
    estimate, then refine with exact Lagrange coefficients (universal variable)
    until the slant ranges converge. With noiseless data the result must be
    within 10 m and 0.01 m/s of the truth. The test cases have exactly one
    positive real root.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 4 - Batch least-squares OD              grader: gnclab check m08.L4
# ==========================================================================


def gravity_gradient(r, mu=MU_EARTH):
    """3x3 matrix G = d(a)/d(r) of the two-body acceleration a = -mu r / |r|^3."""
    raise NotImplementedError


def propagate_with_stm(x0, t, mu=MU_EARTH):
    """Integrate the two-body state and the variational equations together.

    x0: (6,) state at time t[0].  t: (n,) increasing times (s).
    Return (X, Phi): X shape (n, 6) states, Phi shape (n, 6, 6) with
    Phi[k] = dX(t[k]) / dx0, the state transition matrix. Phi[0] = I.
    Accuracy: about 1 cm in position over a few hours; STM to 1e-4 relative.
    """
    raise NotImplementedError


def range_rangerate(x, site_r, site_v):
    """Return np.array([rho, rho_dot]): range (m) and range rate (m/s) from a
    site with inertial position site_r and velocity site_v to the state x."""
    raise NotImplementedError


def range_rangerate_partials(x, site_r, site_v):
    """2x6 matrix d[rho, rho_dot] / d x (site state held fixed)."""
    raise NotImplementedError


def batch_ls(x0_guess, t, site_r, site_v, z, sigma, mu=MU_EARTH, max_iter=10):
    """Batch weighted least-squares orbit determination (differential correction).

    x0_guess: (6,) first guess of the state at epoch t = 0.
    t:        (m,) observation times (s), t >= 0, increasing (repeats allowed:
              two stations can observe at the same time).
    site_r, site_v: (m, 3) inertial site position and velocity at each time.
              Earth rotation is already inside these numbers; treat them as
              known exactly.
    z:        (m, 2) measured [range, range rate].
    sigma:    (2,) measurement 1-sigma [range (m), range rate (m/s)].

    Return (x0_hat, P0, rms_history):
      x0_hat      (6,) the converged estimate at t = 0,
      P0          (6, 6) its covariance, from the final iteration,
      rms_history list of the weighted residual RMS of each iteration,
                  sqrt(mean over all 2m scalar residuals of (residual/sigma)^2),
                  computed BEFORE that iteration's correction; the last entry
                  belongs to x0_hat itself.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 5 - Relative motion, Monte Carlo        grader: gnclab check m08.L5
# ==========================================================================


def eci_to_ric(r_c, v_c, r_d, v_d):
    """Relative state (6,) of the deputy (r_d, v_d) with respect to the chief
    (r_c, v_c), in RIC components, velocity as seen in the rotating RIC frame."""
    raise NotImplementedError


def cw_stm(n, t):
    """6x6 Clohessy-Wiltshire state transition matrix for mean motion n (rad/s)
    and time t (s), RIC axis order [x, y, z, xdot, ydot, zdot]."""
    raise NotImplementedError


def cw_two_impulse(x0, rf, n, tof):
    """Two-impulse CW rendezvous targeting.

    x0: (6,) relative state now. rf: (3,) target relative position.
    Return (dv1, dv2), each (3,) in RIC (m/s): dv1 now, so that the chaser is
    at rf after tof seconds; dv2 at arrival, so that it stays there (relative
    velocity zero).
    """
    raise NotImplementedError


def execution_error_samples(dv, sigma_mag, sigma_angle, n, rng):
    """Monte Carlo samples of an executed burn, shape (n, 3).

    Error model (all draws independent, use ONLY `rng`, a numpy Generator):
    * magnitude: |dv_actual| = (1 + eps) |dv|, eps ~ N(0, sigma_mag);
    * pointing: the direction of dv is rotated by a small rotation vector
      a e1 + b e2, where e1, e2 are unit vectors perpendicular to dv and to
      each other, and a, b ~ N(0, sigma_angle) (rad).
    """
    raise NotImplementedError


def execution_error_cov(dv, sigma_mag, sigma_angle):
    """3x3 covariance of dv_actual - dv for the error model above, to first
    order in sigma_mag and sigma_angle."""
    raise NotImplementedError


def miss_covariance(n, tof, P_dv):
    """3x3 covariance of the relative position at tof caused by a velocity
    error with covariance P_dv (3x3, RIC) applied at t = 0 (CW model)."""
    raise NotImplementedError


def samples_for_zero_failures(p_fail, confidence):
    """Smallest number of Monte Carlo runs N (int) such that, if all N runs
    succeed, you can claim failure probability < p_fail with the given
    confidence (e.g. 0.95)."""
    raise NotImplementedError
