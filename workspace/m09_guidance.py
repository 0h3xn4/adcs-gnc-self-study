"""Module 9 workspace: YOUR guidance library (ascent and powered descent).

Rules
-----
* You write every function body here yourself. No AI, no copying.
* Allowed: numpy, scipy.integrate, scipy.optimize, and cvxpy (Lesson 3).
  The graders use their own independent references.
* Run `gnclab check m09.L1` (… L3) to grade. Each lesson grades only its
  own functions, so you can work lesson by lesson.
* You may import your earlier modules (for example an RK4 step from
  Module 1: `from workspace.m01_attitude import rk4_step`). The graders do
  not require it.

Conventions (the graders enforce them)
--------------------------------------
* All conventions, with the lesson that teaches each: docs/conventions.md
* SI units: m, s, kg, N, rad.
* Lesson 1 (ascent): flat planet, uniform gravity g (a positive number,
  m/s^2), point mass, no drag, no lift. Planar motion. Cartesian state
  [x, h, vx, vh]: x is downrange, h is altitude (up). The pitch angle theta
  of the thrust is measured from the local horizontal, positive up.
  Gravity-turn state [V, gamma, s, h]: speed, flight-path angle above the
  horizontal, downrange, altitude.
* Thrust acceleration magnitude a_thrust is a callable a_thrust(t) -> float
  (m/s^2). It may grow with time as propellant burns.
* Lessons 2 and 3 (descent): 3-D, landing-site frame, axis 3 (index 2)
  points UP. g is the gravity ACCELERATION vector, e.g. [0, 0, -1.62].
  Commands are THRUST accelerations (thrust / mass), without gravity:
  r_ddot = a_cmd + g.
"""

from __future__ import annotations

import numpy as np

# ==========================================================================
# Lesson 1 - Ascent guidance                    grader: gnclab check m09.L1
# ==========================================================================


def gravity_turn_rhs(t, x, a_thrust, g):
    """Time derivative of the gravity-turn state x = [V, gamma, s, h].

    Thrust acts along the velocity. Flat planet, uniform gravity g > 0,
    no drag. Return a numpy array of shape (4,). V > 0 is assumed.
    """
    raise NotImplementedError


def lts_pitch(t, tan_theta0, c):
    """Linear tangent steering: pitch angle theta(t) (rad) with
    tan(theta) = tan_theta0 - c * t.  theta is in (-pi/2, pi/2).
    `t` may be a float or a numpy array; return the same shape."""
    raise NotImplementedError


def lts_fly(tan_theta0, c, t_f, a_thrust, g, x0):
    """Fly the linear tangent law from t = 0 to t = t_f.

    x0 = [x, h, vx, vh] at t = 0. Return the state at t_f, shape (4,).
    Accuracy: 1e-3 m and 1e-5 m/s relative to an exact integration for the
    grader's cases (burns of several minutes).
    """
    raise NotImplementedError


def lts_target(h_f, vx_f, a_thrust, g, x0, guess=None):
    """Find (tan_theta0, c, t_f) so that the linear tangent law reaches
    altitude h_f, horizontal speed vx_f and vertical speed 0 at t_f.
    Downrange x is free.

    `guess` is an optional starting point (tan_theta0, c, t_f). With
    guess=None, choose a starting point yourself. Return a tuple of three
    floats. Terminal errors after re-simulation: < 1 m and < 0.05 m/s.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 2 - Polynomial powered descent         grader: gnclab check m09.L2
# ==========================================================================


def zem_zev(r, v, r_f, v_f, g, t_go):
    """Zero-effort miss and zero-effort velocity for the target (r_f, v_f)
    at time-to-go t_go: the errors at t_go if the thrust is zero from now on.
    Return (ZEM, ZEV), each shape (3,)."""
    raise NotImplementedError


def e_guidance_accel(r, v, r_f, v_f, g, t_go):
    """Minimum-energy (E-guidance) thrust acceleration command, shape (3,).

    It minimises the integral of |a_cmd|^2 from now to t_go and reaches
    r_f and v_f exactly at t_go. Gravity is NOT included in the command.
    """
    raise NotImplementedError


def descent_profile(r0, v0, r_f, v_f, g, t_f, t):
    """Open-loop minimum-energy thrust acceleration a_cmd(t) for a descent
    that starts at (r0, v0) at t = 0 and ends at (r_f, v_f) at t_f.

    `t` is an array of times in [0, t_f]. Return shape (len(t), 3).
    """
    raise NotImplementedError


def descent_dv(r0, v0, r_f, v_f, g, t_f):
    """Delta-v (m/s) = integral of |a_cmd(t)| dt of the open-loop
    minimum-energy profile. Relative accuracy 1e-6."""
    raise NotImplementedError


def select_tgo(r0, v0, r_f, v_f, g, a_max, t_lo, t_hi):
    """Flight time t_f in [t_lo, t_hi] with the smallest descent_dv, subject
    to |a_cmd(t)| <= a_max over the whole profile.

    Return a float. Return nan if no t_f in the interval meets a_max.
    The grader accepts any t_f whose delta-v is within 0.1 % of the best.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 3 - Convex powered-descent guidance    grader: gnclab check m09.L3
# ==========================================================================
#
# The problem P is a dict with keys
#   "g"               gravity vector (3,), m/s^2, axis 3 up
#   "m_wet", "m_dry"  initial mass and dry mass, kg
#   "isp"             specific impulse, s;  "g0" = 9.80665 m/s^2
#   "T_min", "T_max"  thrust magnitude bounds, N (T_min > 0)
#   "r0", "v0"        initial position and velocity (3,), landing site at 0
#   "glide_slope_deg" minimum elevation of the position above the horizontal,
#                     seen from the landing site: r3 >= tan(gs) * |(r1, r2)|
# The target is r = 0, v = 0 at t_f.


def zoh_discretize(dt):
    """Exact discretisation of r_ddot = w with w held constant over dt.

    State x = [r; v] (6,). Return (A, B) with shapes (6, 6) and (6, 3) so
    that x[k+1] = A @ x[k] + B @ w[k], where w = a_cmd + g.
    """
    raise NotImplementedError


def solve_pdg(P, t_f, N):
    """Minimum-fuel powered descent by convex optimisation (cvxpy).

    Use N equal intervals of length t_f / N, a zero-order hold on the thrust
    acceleration u = T / m and on sigma, and z = ln(m).

    Return None if the problem is infeasible for this t_f. Otherwise return
    a dict with numpy arrays
      "t"     (N+1,)    node times
      "r","v" (N+1, 3)  position and velocity at the nodes
      "z"     (N+1,)    log of mass at the nodes
      "u"     (N, 3)    thrust acceleration on each interval
      "sigma" (N,)      slack variable on each interval
    and the float "fuel" = m_wet - exp(z[N]) (kg).
    The grader checks the thrust bounds at the nodes with T_k = |u_k| exp(z_k).
    """
    raise NotImplementedError


def tof_search(P, N, t_lo, t_hi):
    """Time-of-flight search: return (t_f, solution) where t_f in [t_lo, t_hi]
    gives the smallest fuel of solve_pdg(P, t_f, N). Fuel must be within
    0.2 % of the best. Keep the number of solves small (the grader allows
    about 10 s)."""
    raise NotImplementedError
