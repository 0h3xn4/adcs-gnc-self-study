"""Module 1 workspace: YOUR attitude library.

Rules
-----
* You write every function body here yourself. No AI, no copying.
* Use only numpy (and math). scipy is the grader's independent reference,
  so do not use it here.
* Run `gnclab check m01.L1` (… L4) to grade. Each lesson grades only its
  own functions, so you can work lesson by lesson.

Conventions (Markley & Crassidis, "M&C"; the graders enforce them)
------------------------------------------------------------------
* All conventions, with the lesson that teaches each: docs/conventions.md
* A (also A_BN) is the attitude matrix / DCM. It maps the components of a
  vector in frame N to its components in frame B:  r_B = A @ r_N
  (M&C Eq. 2.99).
* Quaternions are numpy arrays [q1, q2, q3, q4], scalar LAST. q4 = cos(phi/2),
  phi = rotation angle (M&C Eq. 2.124, where it is written vartheta).
* Quaternion product: A(q ⊗ p) = A(q) @ A(p)  (M&C Eq. 2.133).
* Euler 3-2-1: A = R1(phi) @ R2(theta) @ R3(psi)  (yaw psi, pitch theta, roll phi).
  M&C §2.9.6 names the yaw angle phi and the roll angle psi (see Lesson 2).
* omega is the angular velocity of B relative to N, in B components, rad/s
  (M&C Eq. 3.4).
* Angles are in radians.
"""

from __future__ import annotations

import numpy as np

# ==========================================================================
# Lesson 1 - Frames and DCMs                     grader: gnclab check m01.L1
# ==========================================================================


def skew(v):
    """Return the 3x3 cross-product matrix [v x], so that skew(v) @ w == np.cross(v, w)."""
    raise NotImplementedError


def R1(angle):
    """Passive elementary rotation about axis 1 by `angle` (rad)."""
    raise NotImplementedError


def R2(angle):
    """Passive elementary rotation about axis 2 by `angle` (rad)."""
    raise NotImplementedError


def R3(angle):
    """Passive elementary rotation about axis 3 by `angle` (rad)."""
    raise NotImplementedError


def is_dcm(A, tol=1e-9):
    """True if A is a proper rotation matrix (orthogonal, det = +1) within `tol`."""
    raise NotImplementedError


def axis_angle_to_dcm(e, phi):
    """DCM for a rotation of frame B relative to N by `phi` about the unit axis `e`."""
    raise NotImplementedError


def dcm_to_axis_angle(A):
    """Return (e, phi) with e a unit 3-vector and phi in [0, pi].

    Must be accurate (1e-6) for every rotation, including phi close to 0 and
    phi close to pi. For a tiny phi, phi itself must keep a relative accuracy
    of 1e-6. For phi == 0 any unit axis is accepted.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 2 - Euler angles                        grader: gnclab check m01.L2
# ==========================================================================


def euler321_to_dcm(psi, theta, phi):
    """DCM for the 3-2-1 sequence: yaw psi, then pitch theta, then roll phi."""
    raise NotImplementedError


def dcm_to_euler321(A):
    """Return (psi, theta, phi) with psi, phi in (-pi, pi] and theta in [-pi/2, pi/2].

    The yaw/roll range (-pi, pi] is the atan2 range (course convention; M&C
    give these angles modulo 2 pi, p. 56). The pitch range is the principal
    value of the inverse sine (M&C p. 57).

    Away from gimbal lock the angles must be exact. Near gimbal lock any
    angles that rebuild A to 1e-6 are accepted.
    """
    raise NotImplementedError


def euler321_rates(angles, omega):
    """Return [psi_dot, theta_dot, phi_dot] for angles = (psi, theta, phi) and body rate omega."""
    raise NotImplementedError


# ==========================================================================
# Lesson 3 - Quaternions                         grader: gnclab check m01.L3
# ==========================================================================


def quat_to_dcm(q):
    """A(q) for a unit quaternion q (scalar last)."""
    raise NotImplementedError


def dcm_to_quat(A):
    """Unit quaternion q with A(q) == A. Either sign is accepted.

    Must be accurate (1e-9) for every rotation, including 180 deg rotations.
    """
    raise NotImplementedError


def quat_mult(q, p):
    """q ⊗ p in the M&C convention: A(q ⊗ p) == A(q) @ A(p)."""
    raise NotImplementedError


def quat_inv(q):
    """Inverse of a unit quaternion: q ⊗ quat_inv(q) == [0, 0, 0, 1]."""
    raise NotImplementedError


def quat_error(q, q_ref):
    """Error quaternion dq with A(dq) == A(q) @ A(q_ref).T."""
    raise NotImplementedError


def error_angle(q, q_ref):
    """Rotation angle (rad, in [0, pi]) between attitudes q and q_ref.

    Must give the same result for q and -q, and be accurate for tiny angles.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 4 - Kinematics and integration          grader: gnclab check m01.L4
# ==========================================================================


def quat_dot(q, omega):
    """Time derivative dq/dt, shape (4,), of q for body rate omega, shape (3,), rad/s."""
    raise NotImplementedError


def quat_step_exact(q, omega, dt):
    """Propagate q over dt with omega constant during the step. Exact, unit norm."""
    raise NotImplementedError


def rk4_step(f, t, x, dt):
    """One classic Runge-Kutta 4 step for dx/dt = f(t, x). Return x(t + dt)."""
    raise NotImplementedError


def propagate_attitude(q0, omega_fn, t_final, dt):
    """Integrate q from t = 0 to t_final with rk4_step and quat_dot.

    omega_fn(t) returns the body rate at time t. Normalise q after each step.
    t_final is a whole multiple of dt. Return q(t_final).
    """
    raise NotImplementedError
