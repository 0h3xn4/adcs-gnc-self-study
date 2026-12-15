"""Module 6 workspace: YOUR navigation filters (EKF, sensors, Wahba, MEKF, UKF).

Rules
-----
* You write every function body here yourself. No AI, no copying.
* Use numpy (and math). scipy is the grader's independent reference, so do
  not use it here.
* You may import your own Module 1 functions, for example
  ``from workspace.m01_attitude import quat_mult, quat_to_dcm, quat_step_exact``.
  The Module 6 graders test only the functions in THIS file.
* Run `gnclab check m06.L1` (… L5) to grade. Each lesson grades only its
  own functions, so you can work lesson by lesson.

Conventions (Markley & Crassidis; the graders enforce them)
-----------------------------------------------------------
* All conventions, with the lesson that teaches each: docs/conventions.md
* A (also A_BN) is the attitude matrix: r_B = A @ r_N (passive).
* Quaternions are numpy arrays [q1, q2, q3, q4], scalar LAST.
  Product: A(q ⊗ p) == A(q) @ A(p).
* omega is the rate of B relative to N, in B components, rad/s.
* Attitude error: dq = q_true ⊗ q_est^-1 ≈ [dtheta/2; 1]. dtheta is a small
  rotation vector in BODY components.
* SI units: m, s, rad. Angles in radians unless a name ends in _deg.
* Vectors are 1-D arrays of shape (n,); matrices are 2-D arrays.
"""

from __future__ import annotations

import numpy as np

# ==========================================================================
# Lesson 1 - Extended Kalman filter              grader: gnclab check m06.L1
# ==========================================================================
# Example: a target moves in a plane with nearly constant velocity.
# State x = [px, py, vx, vy] (m, m/s). A fixed sensor at position
# sensor = [sx, sy] (m) measures z = [range (m), bearing (rad)].
# Bearing = angle from the +x axis to the line of sight, counter-clockwise,
# in [-pi, pi).


def rb_measure(x, sensor):
    """Return h(x) = [range, bearing] (shape (2,)). Bearing in [-pi, pi)."""
    raise NotImplementedError


def rb_jacobian(x, sensor):
    """Return the analytic Jacobian H = dh/dx at x, shape (2, 4).

    The grader compares it with finite differences to ~1e-6 (relative).
    """
    raise NotImplementedError


def cv_model(dt, q):
    """Return (F, Q) of the discrete nearly-constant-velocity model.

    Continuous model: d/dt [p; v] = [v; w], with w white acceleration noise of
    power spectral density q (m^2/s^3) on each axis, independent axes.
    F (4, 4) is the exact transition matrix over dt (s).
    Q (4, 4) is the exact discrete process noise covariance over dt.
    State order [px, py, vx, vy].
    """
    raise NotImplementedError


def rb_innovation(z, x, sensor):
    """Return nu = z - h(x) (shape (2,)), with the bearing part wrapped to [-pi, pi)."""
    raise NotImplementedError


def ekf_predict(x, P, f, F, Q):
    """EKF time update.

    f : callable, f(x) returns the predicted state (the nonlinear model).
    F : Jacobian of f at x (n, n).   Q : process noise covariance (n, n).
    Return (x_pred, P_pred). P_pred must be symmetric.
    """
    raise NotImplementedError


def ekf_update(x, P, nu, H, R):
    """EKF measurement update with a given innovation nu = z - h(x).

    H : measurement Jacobian at x (m, n).   R : measurement noise covariance (m, m).
    Return (x_upd, P_upd). P_upd must be symmetric and positive definite,
    also when the measurement is much more accurate than the prior.
    """
    raise NotImplementedError


def run_rb_ekf(x0, P0, zs, dt, q, R, sensor):
    """Run the range/bearing EKF over a whole measurement record.

    zs : (N, 2) measurements; zs[k] is taken at t_k = k * dt.
    (x0, P0) is the prior at t_0, before zs[0].
    Step 0: update with zs[0] only. Step k >= 1: predict over dt, then update.
    Use cv_model(dt, q) for the motion model.
    Return (xs, Ps) with shapes (N, 4) and (N, 4, 4): the estimates after
    each update.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 2 - Sensor models and Allan variance    grader: gnclab check m06.L2
# ==========================================================================


def simulate_gyro(omega_true, dt, sigma_v, sigma_u, b0, rng):
    """Simulate a 3-axis rate gyro with the Farrenkopf model.

    omega_true : (N, 3) true body rate at t_k = k * dt (rad/s).
    sigma_v : angle random walk (ARW), rad/s^(1/2)   (= rad/s/sqrt(Hz)).
    sigma_u : rate random walk (RRW), rad/s^(3/2).
    b0 : (3,) bias at t_0 (rad/s).   rng : numpy Generator; use only this.
    Model, per axis:
        omega_meas[k] = omega_true[k] + bias[k] + (white noise sample)
        bias[k + 1]   = bias[k] + (random walk step)
    Scale both noise samples correctly for the sample time dt.
    (Simplified form of the discrete model in M&C §4.7.1: the book uses the mean
    of the two bias values in each sample and adds a small rate-random-walk
    term to the white-noise variance; this course model does neither.)
    Return (omega_meas, bias), both (N, 3), with bias[0] == b0.
    """
    raise NotImplementedError


def allan_deviation(y, dt, m):
    """Overlapping Allan deviation of a rate signal.

    y : (N,) samples at interval dt (s).  m : (K,) integer cluster sizes,
    1 <= m <= (N - 1) // 2.  Use ALL overlapping clusters.
    Return (taus, adev), both (K,): taus = m * dt and the Allan deviation
    sigma(tau) in the units of y.
    """
    raise NotImplementedError


def accel_specific_force(A_BN, a_N, g_N):
    """Ideal accelerometer output f_B (3,), m/s^2.

    A_BN : attitude.  a_N : inertial acceleration of the sensor in N.
    g_N : gravitational acceleration in N (for NED: [0, 0, +9.81]).
    """
    raise NotImplementedError


def gravity_direction(f_B):
    """Unit vector along gravity ("down") in B, from an accelerometer
    sample f_B taken while the sensor does not accelerate."""
    raise NotImplementedError


def mag_model(A_BN, m_N, hard_iron):
    """Magnetometer output m_B (3,) without noise: Earth field m_N (any unit,
    e.g. uT) seen in B, plus a constant hard-iron offset (same unit, in B)."""
    raise NotImplementedError


def star_tracker(q_true, sigma, rng):
    """One noisy star tracker quaternion.

    The error is a small rotation dtheta in BODY components, with independent
    zero-mean Gaussian components of standard deviations sigma (3,) rad
    (the boresight axis is usually the noisiest). Return the unit quaternion
    q_meas with q_meas ⊗ q_true^-1 = dq(dtheta).  Use only rng for noise.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 3 - Static attitude determination       grader: gnclab check m06.L3
# ==========================================================================
# Vector pairs: b_i (body, measured) and r_i (reference frame N), with
# b_i ≈ A_BN r_i. Arrays b and r have shape (n, 3); weights w shape (n,).


def triad(b1, b2, r1, r2):
    """TRIAD attitude A_BN (3, 3) from two vector pairs.

    Pair 1 is the more accurate one: A @ r1 must be exactly parallel to b1.
    Inputs need not be unit vectors, and b2, r2 need not be perpendicular
    to b1, r1 (but not parallel).
    """
    raise NotImplementedError


def davenport_K(b, r, w):
    """Davenport's 4x4 matrix K for scalar-last quaternions.

    It satisfies q^T K q == trace(A(q) B^T) for every unit q, with the
    attitude profile matrix B = sum_i w_i b_i r_i^T, and trace(K) == 0.
    """
    raise NotImplementedError


def q_method(b, r, w):
    """Optimal quaternion (unit, either sign) of Wahba's problem
    (Davenport's q-method). Must work for any attitude, including 180 deg."""
    raise NotImplementedError


def attitude_covariance(b, sigma):
    """Covariance (3, 3) of the optimal attitude error dtheta (body frame,
    rad^2) for unit-vector measurements b (n, 3) with noise of standard
    deviation sigma (n,) rad per axis perpendicular to b (QUEST measurement
    model; isotropic noise gives the same result, M&C p. 206).
    Needs at least two non-parallel vectors."""
    raise NotImplementedError


# ==========================================================================
# Lesson 4 - MEKF                                grader: gnclab check m06.L4
# ==========================================================================
# Error state dx = [dtheta (3); dbeta (3)], with
#   q_true = dq(dtheta) ⊗ q_est,   beta_true = beta_est + dbeta.
# Gyro model as in L2: omega_meas = omega + beta + ARW noise,
# d(beta)/dt = RRW noise.


def vector_meas_jacobian(q, r):
    """Jacobian H (3, 6) of b = A(q_true) r with respect to dx, at dx = 0.

    q : estimated attitude.  r : reference vector (3,) in N.
    The grader compares it with finite differences.
    """
    raise NotImplementedError


def mekf_propagate(q, beta, P, omega_meas, dt, sigma_v, sigma_u):
    """MEKF time update over dt with one gyro sample omega_meas (3,), taken as
    constant over the step.

    Propagate q with the bias-corrected rate (exact constant-rate step),
    keep beta, propagate the 6x6 covariance P with the state transition
    matrix and the discrete process noise of the gyro model.
    A first-order transition matrix is accepted for |omega| dt < 0.02 rad.
    Return (q, beta, P).
    """
    raise NotImplementedError


def mekf_update(q, beta, P, b, r, sigma):
    """MEKF update with one unit-vector measurement b (3,) of reference r (3,),
    noise covariance sigma^2 I_3.

    Compute the error-state correction, then RESET: apply dtheta to q
    (dq = [dtheta/2; 1], normalised; the exact rotation-vector form is
    accepted too), add dbeta to beta. Return (q, beta, P) with P symmetric.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 5 - Unscented Kalman filter             grader: gnclab check m06.L5
# ==========================================================================


def sigma_points(x, P, alpha, beta, kappa):
    """Scaled sigma points and weights.

    n = len(x), lam = alpha^2 (n + kappa) - n.  L = lower Cholesky factor of
    (n + lam) P.  Order: X[0] = x, X[i] = x + L[:, i-1] for i = 1..n,
    X[n+i] = x - L[:, i-1] for i = 1..n.
    Return (X (2n+1, n), Wm (2n+1,), Wc (2n+1,)).
    """
    raise NotImplementedError


def unscented_transform(fn, x, P, alpha, beta, kappa):
    """Unscented transform of x ~ N(x, P) through y = fn(x) (fn returns (m,)).

    Return (y_mean (m,), P_yy (m, m), P_xy (n, m)).
    """
    raise NotImplementedError


def ukf_update(x, P, z, h, R, alpha, beta, kappa):
    """UKF measurement update with the nonlinear measurement function h
    (callable, h(x) returns (m,)) and additive noise covariance R (m, m).

    The caller makes sure that no measured angle is close to +/- pi.
    Return (x_upd, P_upd) with P_upd symmetric.
    """
    raise NotImplementedError
