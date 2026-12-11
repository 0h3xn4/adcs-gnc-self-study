"""Module 2 workspace: YOUR rigid-body dynamics library.

Rules
-----
* You write every function body here yourself. No AI, no copying.
* Use only numpy (and math). scipy is the grader's independent reference,
  so do not use it here.
* You may import your own Module 1 code, for example
  `from workspace.m01_attitude import quat_to_dcm, quat_mult, quat_dot, rk4_step`.
  The Module 2 graders test only the functions in this file, so a Module 1
  bug shows up here as a Module 2 failure.
* Run `gnclab check m02.L1` (… L4) to grade. Each lesson grades only its
  own functions.

Conventions (Markley & Crassidis, same as Module 1; the graders enforce them)
------------------------------------------------------------------------------
* All conventions, with the lesson that teaches each: docs/conventions.md
* A_BN maps N components to B components: r_B = A_BN @ r_N (passive DCM).
* Quaternions are [q1, q2, q3, q4], scalar LAST; A(q ⊗ p) = A(q) @ A(p).
* omega is the angular velocity of B relative to N, in B components, rad/s.
* dq/dt = 1/2 [omega; 0] ⊗ q.
* Inertia matrices are 3x3, in kg m^2, in the components of the frame that
  the function names. "I" without a frame name means body (B) components.
* Torques in N m, angular momenta in N m s (= kg m^2/s), energies in J.
* SI units throughout: m, s, kg, rad.
"""

from __future__ import annotations

import numpy as np

MU_EARTH = 3.986004418e14   # m^3/s^2, Earth gravitational parameter

# ==========================================================================
# Lesson 1 - Inertia                              grader: gnclab check m02.L1
# ==========================================================================


def inertia_box(m, a, b, c):
    """Inertia matrix (3x3) of a homogeneous solid box about its centre of mass.

    m: mass (kg). a, b, c: edge lengths (m) along body axes 1, 2 and 3.
    The body axes are parallel to the edges.
    """
    raise NotImplementedError


def parallel_axis(I_cm, m, r):
    """Inertia matrix (3x3) of a body about a point O.

    I_cm: inertia (3x3) about the body's centre of mass.
    m: mass (kg). r: position (3,) of the centre of mass RELATIVE TO O (m).
    All in the same frame. Must work for any r, not only along an axis.
    """
    raise NotImplementedError


def composite_inertia(masses, inertias, positions):
    """Combine rigid parts into one body.

    masses: (n,) part masses (kg).
    inertias: (n, 3, 3) inertia of each part about ITS OWN centre of mass,
        in body components.
    positions: (n, 3) position of each part's centre of mass in the body
        frame, relative to the body origin (m).
    Return (m_total, r_cm, I_cm): total mass, composite centre of mass
    (3,) relative to the body origin, and the composite inertia (3x3)
    about the composite centre of mass.
    """
    raise NotImplementedError


def rotate_inertia(I_N, A_BN):
    """Inertia in B components, given the inertia in N components.

    Same body, same reference point; only the frame changes.
    """
    raise NotImplementedError


def principal_axes(I):
    """Principal moments and principal axes of a symmetric inertia matrix I.

    Return (moments, A_PB):
    * moments: (3,) ascending (minor, intermediate, major).
    * A_PB: (3, 3) DCM from B to the principal frame P. Row i is principal
      axis i in B components. A_PB @ I @ A_PB.T == diag(moments).
      P must be right-handed: det(A_PB) == +1.
    Accuracy: 1e-9 (relative to the largest moment). Equal moments are
    allowed; then any valid orthonormal axes are accepted.
    """
    raise NotImplementedError


def is_valid_inertia(I, tol=1e-9):
    """True if I can be the inertia matrix of a real mass distribution.

    Check everything that a physical inertia matrix must satisfy, with
    tolerance `tol` (kg m^2). A thin rod or a flat plate (limit cases) is
    valid. A wrong shape may return False or raise ValueError.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 2 - Euler's equations                    grader: gnclab check m02.L2
# ==========================================================================


def kinetic_energy(I, omega):
    """Rotational kinetic energy (J) of a rigid body with inertia I and rate omega."""
    raise NotImplementedError


def angular_momentum(I, omega, h=None):
    """Total angular momentum (3,) about the centre of mass, in B components.

    h: (3,) momentum of internal rotors (reaction wheels) relative to the
    body, in B components, N m s. None means no wheels.
    """
    raise NotImplementedError


def euler_rhs(I, omega, torque=None, h=None, h_dot=None):
    """d(omega)/dt (3,) from Euler's equations, in B components.

    I: full 3x3 inertia (not necessarily diagonal) without the wheel spin.
    torque: external torque (3,), N m, B components. None means zero.
    h: wheel momentum (3,) relative to the body, B components. None means zero.
    h_dot: time derivative of h as seen in B (3,), N m. None means zero.
    """
    raise NotImplementedError


def spin_k(moments, axis, Omega):
    """Linearised stability coefficient k (rad^2/s^2) of a spin about a principal axis.

    moments: (3,) principal moments (I1, I2, I3), any order.
    axis: index 0, 1 or 2 of the spin axis. Omega: spin rate (rad/s).
    A small transverse rate w obeys  d^2 w/dt^2 = -k w.
    """
    raise NotImplementedError


def spin_stable(moments, axis, dissipation=False):
    """True if a spin about principal axis `axis` (0, 1 or 2) is stable.

    moments: (3,) distinct principal moments, any order.
    dissipation=False: perfectly rigid body (Euler's equations only).
    dissipation=True: the body slowly loses kinetic energy (flexible parts,
    fuel slosh, a nutation damper) at constant angular momentum.
    """
    raise NotImplementedError


def polhode_axis(moments, omega):
    """Index (0, 1 or 2) of the principal axis that the polhode of this motion encircles.

    moments: (3,) distinct principal moments, any order. omega: (3,) body
    rate in principal-axis components. Torque-free rigid body. The grader
    does not test states on the separatrix.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 3 - Axisymmetric torque-free motion      grader: gnclab check m02.L3
# ==========================================================================
# The body is axisymmetric about body axis 3: I = diag(It, It, Ia).
# It is the transverse moment, Ia the axial moment. No external torque.


def nutation_rate(It, Ia, omega3):
    """Body nutation rate lambda (rad/s), SIGNED.

    Seen in the body frame, the transverse part [w1, w2] of omega turns
    about +b3 at the rate lambda (positive = right-handed about +b3).
    """
    raise NotImplementedError


def precession_rate(It, Ia, omega):
    """Inertial precession rate (rad/s, >= 0): the rate at which b3 turns about H."""
    raise NotImplementedError


def nutation_angle(It, Ia, omega):
    """Nutation angle (rad, in [0, pi]): the angle between b3 and H."""
    raise NotImplementedError


def axisym_omega(It, Ia, omega0, t):
    """Analytic body rate omega(t) for the initial rate omega0 (3,).

    t: scalar or (n,) array of times (s). Return (3,) for a scalar t, or
    (n, 3) for an array. Accuracy 1e-10 (relative).
    """
    raise NotImplementedError


def axisym_attitude(It, Ia, q0, omega0, t):
    """Analytic attitude q(t) (4,) for scalar t, from q(0) = q0 and omega(0) = omega0.

    Closed form only: no numerical integration. Either sign of q is
    accepted. Accuracy 1e-9 for t up to 1000 s.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 4 - Numerics and disturbances            grader: gnclab check m02.L4
# ==========================================================================
# State vector x = [q1, q2, q3, q4, w1, w2, w3] (7,): attitude q_BN, then omega.


def attitude_rhs(t, x, I, torque_fn=None):
    """dx/dt (7,) for the coupled attitude and rate equations.

    torque_fn(t, q, omega) returns the external torque (3,) in B
    components, N m. None means torque-free.
    """
    raise NotImplementedError


def propagate(x0, I, t_final, dt, torque_fn=None):
    """Integrate x from t = 0 to t_final with classic RK4 and fixed step dt.

    Normalise q after each step. t_final is a whole multiple of dt.
    Return the states at t = 0, dt, 2 dt, ..., t_final as an (n+1, 7) array.
    """
    raise NotImplementedError


def conservation_drift(states, I):
    """Drift of the torque-free invariants along a trajectory.

    states: (n, 7) array as returned by propagate.
    Return (dH, dT):
    * dH = max_k |H_N(t_k) - H_N(t_0)| / |H_N(t_0)|, where H_N is the angular
      momentum VECTOR in N components;
    * dT = max_k |T(t_k) - T(t_0)| / T(t_0), with T the kinetic energy.
    """
    raise NotImplementedError


def richardson_error(x_coarse, x_fine, order=4):
    """Estimate the error norm of x_fine.

    x_coarse is the result at the final time with step dt, x_fine the result
    with step dt/2, from a method of global order `order`.
    """
    raise NotImplementedError


def step_for_tolerance(err, dt, tol, order=4):
    """Step size that gives the global error `tol`, for a method of order `order`.

    err is the (estimated) error obtained with step dt. Asymptotic error
    model only: no safety factor.
    """
    raise NotImplementedError


def gravity_gradient_torque(r_B, I, mu=MU_EARTH):
    """Gravity-gradient torque (3,), N m, in B components.

    r_B: position (3,) of the spacecraft centre of mass relative to the
    Earth's centre, in B components (m). I: inertia (3x3) in B components.
    """
    raise NotImplementedError
