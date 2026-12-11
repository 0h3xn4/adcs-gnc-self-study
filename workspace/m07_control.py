"""Module 7 workspace: YOUR control library.

Rules
-----
* You write every function body here yourself. No AI, no copying.
* You may use numpy and scipy (scipy.linalg, scipy.optimize). Do NOT use
  python-control (`import control`) here: it is the grader's independent
  reference.
* You may import your own Module 1 functions, for example
  `from workspace.m01_attitude import quat_mult, quat_inv`.
  The Module 7 graders test only the functions in this file.
* Run `gnclab check m07.L1` (… L5) to grade. Each lesson grades only its
  own functions, so you can work lesson by lesson.

Conventions (the graders enforce them)
--------------------------------------
* All conventions, with the lesson that teaches each: docs/conventions.md
* SI units: s, rad, rad/s, N, N m, kg, kg m^2.
* State space: dx/dt = A x + B u, y = C x + D u. Arrays are 2-D numpy
  arrays: A (n,n), B (n,m), C (p,n), D (p,m).
* Polynomials (transfer functions) are 1-D coefficient arrays, highest
  power first, as for numpy.polyval: [1, 3, 2] means s^2 + 3 s + 2.
* State feedback is u = -K x. Observer gain L acts as L (y - C x_hat).
* Attitude (Markley & Crassidis, as in Module 1): quaternion scalar LAST,
  q = [q1, q2, q3, q4]; A(q ⊗ p) = A(q) A(p); omega is the rate of B
  relative to N in B components. Error quaternion dq = q ⊗ q_ref^-1.
* Quadrotor body frame: x forward, y right, z down (FRD).
"""

from __future__ import annotations

import numpy as np

# ==========================================================================
# Lesson 1 - Linear systems                      grader: gnclab check m07.L1
# ==========================================================================


def linearize(f, x_eq, u_eq, eps=1e-6, tol=1e-6):
    """Jacobians of dx/dt = f(x, u) at an equilibrium, by finite differences.

    f(x, u) takes 1-D arrays x (n,) and u (m,) and returns a 1-D array (n,).
    Return (A, B) with A = df/dx (n, n) and B = df/du (n, m), evaluated at
    (x_eq, u_eq).

    Accuracy: max |error| <= 1e-8 for smooth f with O(1) states and
    derivatives up to about 30 (the grader uses such functions).
    Raise ValueError if (x_eq, u_eq) is not an equilibrium, that is if
    max |f(x_eq, u_eq)| > tol.
    """
    raise NotImplementedError


def cartpole_linear(M, m, L, g=9.81):
    """(A, B) of the cart-pole, linearised about the UPRIGHT equilibrium.

    Model: cart of mass M (kg) on a frictionless horizontal track; a point
    mass m (kg) at the end of a massless rod of length L (m), hinged on the
    cart. The input u is the horizontal force on the cart (N), positive
    along +p.

    State x = [p, theta, p_dot, theta_dot]: p is the cart position (m);
    theta (rad) is the rod angle from the upward vertical. The point mass is
    at horizontal position p + L sin(theta) and height L cos(theta) above
    the hinge. Gravity g (m/s^2) points down.

    Return A (4, 4) and B (4, 1).
    """
    raise NotImplementedError


def is_stable(A, discrete=False):
    """True if dx/dt = A x (or x[k+1] = A x[k] if `discrete`) is
    asymptotically stable. Marginal cases (eigenvalues on the boundary)
    count as NOT asymptotically stable."""
    raise NotImplementedError


def ss_to_tf(A, B, C, D):
    """Transfer function G(s) = C (sI - A)^-1 B + D of a SISO system.

    A (n, n), B (n, 1), C (1, n), D (1, 1). Return (num, den), both 1-D,
    highest power first: den is the MONIC characteristic polynomial of A
    (length n + 1); num has length n + 1 (leading zeros allowed).
    Accuracy: num and den to 1e-8 for well-scaled systems (n <= 5).
    """
    raise NotImplementedError


def step_metrics(t, y):
    """Step-response metrics from sampled data.

    t (N,) strictly increasing times (s), y (N,) the response to a unit or
    scaled step, starting at y = 0 and settled at the end. Use the final
    value y_final = y[-1]. Use the sample times; no interpolation.

    Return a dict with
      "rise_time":     t at the first sample with y >= 0.9 y_final, minus
                       t at the first sample with y >= 0.1 y_final (s);
      "overshoot_pct": 100 (max(y) - y_final) / y_final, or 0 if max(y) <= y_final;
      "settling_time": t_j of the earliest sample j such that
                       |y_i/y_final - 1| < 0.02 for every i >= j (s).
    y_final may be negative: then compare -y with -y_final.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 2 - PID and loop shaping                grader: gnclab check m07.L2
# ==========================================================================


class PID:
    """Discrete PID controller with derivative filter and anti-windup.

    Continuous design:  u = kp e + ki ∫e dt - kd s/(tau_d s + 1) y,
    with e = r - y. The derivative acts on the MEASUREMENT y, not on e
    (no derivative kick at setpoint steps).

    Discrete form, sample time dt (s), one call of update() per sample k:
    * integral: forward Euler. The output at step k uses I_k; then
      I_{k+1} = I_k + dt ki e_k (+ the anti-windup term).  I_0 = 0.
    * derivative: the filter kd s/(tau_d s + 1) discretised with BACKWARD
      Euler, s -> (1 - z^-1)/dt. On the first call after construction or
      reset(), take y_{k-1} = y_k and D_{k-1} = 0.
    * v_k = P_k + I_k + D_k is the unsaturated output; the returned output
      is u_k = clip(v_k, u_min, u_max).
    * anti-windup: if k_aw is a number >= 0, back-calculation (k_aw = 0
      means no anti-windup):
      I_{k+1} = I_k + dt (ki e_k + k_aw (u_k - v_k)).
      If k_aw is None: clamping (conditional integration): do not
      integrate in a step where the output is saturated AND e_k pushes it
      further into saturation.
    Without saturation both methods must give exactly the linear PID.
    """

    def __init__(self, kp, ki, kd, tau_d, dt, u_min=-np.inf, u_max=np.inf, k_aw=None):
        raise NotImplementedError

    def reset(self):
        """Clear the integrator, the derivative state and the stored y."""
        raise NotImplementedError

    def update(self, r, y):
        """One sample: setpoint r, measurement y (floats). Return u_k (float)."""
        raise NotImplementedError


def loop_margins(num, den):
    """Gain and phase margins of the loop transfer function L(s) = num/den.

    Return (gm, pm_deg, w_pc, w_gc):
      gm      gain margin as a factor (NOT dB) at the phase crossover
              (phase = -180 deg); np.inf if the phase never reaches -180 deg;
      pm_deg  phase margin in degrees, 180 + angle L(j w_gc), where
              |L(j w_gc)| = 1; np.inf if |L| never crosses 1;
      w_pc    phase crossover frequency (rad/s), np.nan if none;
      w_gc    gain crossover frequency (rad/s), np.nan if none.
    The test loops have at most one crossing of each kind for w > 0.
    Accuracy: 1e-4 relative.
    """
    raise NotImplementedError


def sensitivity_peak(num, den):
    """Peak of the sensitivity S = 1/(1 + L), L = num/den.

    Return (Ms, w_peak): Ms = max over w > 0 of |S(j w)| and the frequency
    w_peak (rad/s) where it occurs. Accuracy: Ms to 1e-4 relative, w_peak
    to 1e-2 relative.
    """
    raise NotImplementedError


def discretize(A, B, C, D, dt, method="zoh"):
    """Discretise a continuous state-space model with sample time dt.

    method "zoh":    zero-order hold on the input (exact for piecewise
                     constant u). Return (Ad, Bd, Cd, Dd) with the same state.
    method "tustin": bilinear transform s -> (2/dt)(z - 1)/(z + 1). Any
                     state realisation with the right discrete transfer
                     function is accepted.
    Raise ValueError for any other method.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 3 - State feedback                      grader: gnclab check m07.L3
# ==========================================================================


def ctrb(A, B):
    """Controllability matrix [B, AB, A^2 B, ..., A^(n-1) B], shape (n, n m)."""
    raise NotImplementedError


def place_siso(A, B, poles):
    """Gain K (1, n) with eig(A - B K) = poles, for one input (B is (n, 1)).

    poles: n values; complex poles come in conjugate pairs. K is real.
    Raise ValueError if (A, B) is not controllable.
    Accuracy: closed-loop poles to 1e-6 relative for n <= 4.
    """
    raise NotImplementedError


def lqr(A, B, Q, R):
    """Continuous-time LQR for u = -K x minimising ∫ (x'Qx + u'Ru) dt.

    Return (K, P): K (m, n) and P (n, n), the stabilising solution of the
    continuous algebraic Riccati equation. scipy.linalg is allowed here.
    """
    raise NotImplementedError


def lqr_cost(A, B, K, Q, R, x0):
    """Cost J = ∫_0^inf (x'Qx + u'Ru) dt of u = -K x from x(0) = x0.

    Return np.inf if A - B K is not asymptotically stable.
    """
    raise NotImplementedError


def lqi(A, B, C, Q, R):
    """LQR with integral action for constant references.

    Augmented state x_a = [x; z] with dz/dt = y - r = C x - r (one integrator
    per output). Q is ((n + p), (n + p)) for x_a; R is (m, m).
    The control is u = -Kx x - Ki z. Return (Kx (m, n), Ki (m, p)), the LQR
    gain of the augmented system split into its two parts.
    """
    raise NotImplementedError


def observer_gain(A, C, poles):
    """Observer gain L (n, 1) with eig(A - L C) = poles, for one output
    (C is (1, n)). Raise ValueError if (A, C) is not observable."""
    raise NotImplementedError


def observer_closed_loop(A, B, C, K, L):
    """System matrix of the observer-based output feedback loop.

    Plant dx/dt = A x + B u, y = C x; observer
    dx_hat/dt = A x_hat + B u + L (y - C x_hat); control u = -K x_hat.
    Return the (2n, 2n) matrix for the stacked state [x; x_hat] (in that order).
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 4 - Attitude control                    grader: gnclab check m07.L4
# ==========================================================================


def quat_pd_torque(q, q_ref, omega, Kp, Kd, h=None, J=None):
    """Quaternion PD torque for regulation to a fixed attitude q_ref.

    tau = -Kp (s dq_v) - Kd omega  [+ omega x (J omega) if J is given]
    with dq = q ⊗ q_ref^-1 (M&C product) and s = sign(dq4), where
    sign(0) = +1. If h (+1 or -1) is given, use s = h instead of sign(dq4).
    Kp, Kd: floats or (3, 3) arrays (N m and N m s). J: (3, 3) inertia
    (kg m^2) or None. Return tau (3,) in N m, body axes.
    """
    raise NotImplementedError


def hysteresis_sign(dq4, h_prev, delta):
    """Hysteretic sign of dq4 (h in {-1, +1}).

    Keep h_prev while h_prev * dq4 >= -delta. Otherwise return the sign of
    dq4. delta is in [0, 1).
    """
    raise NotImplementedError


def saturate_torque(tau, tau_max):
    """Scale tau (3,) down so that its 2-norm is at most tau_max (N m).

    The direction must not change. Below the limit return tau unchanged.
    """
    raise NotImplementedError


def simulate_attitude(J, q0, omega0, controller, t_final, dt):
    """Closed-loop rigid-body attitude simulation with a sampled controller.

    Dynamics: J domega/dt = -omega x (J omega) + tau;
    kinematics dq/dt = 1/2 [omega; 0] ⊗ q (M&C).
    At each t_k = k dt the controller is called once, tau_k =
    controller(t_k, q_k, omega_k), and tau_k is held constant over
    [t_k, t_k + dt) (zero-order hold). Integrate each step with RK4
    (or better) and normalise q after each step. t_final is a whole
    multiple of dt.

    Return (t, q, omega, tau) with shapes (N+1,), (N+1, 4), (N+1, 3), (N, 3),
    where N = t_final / dt and tau[k] is the torque applied on step k.
    Accuracy: q and omega to 1e-7 for dt <= 0.02 s and |omega| <= 1 rad/s.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 5 - Cascaded loops and allocation       grader: gnclab check m07.L5
# ==========================================================================


def cascade_tfs(J, tau_m, kp_rate, ki_rate, k_att):
    """Transfer functions of a one-axis cascaded attitude controller.

    Plant: actuator lag 1/(tau_m s + 1) from commanded torque to torque,
    then omega = torque / (J s), theta = omega / s.
    Inner loop: tau_cmd = (kp_rate + ki_rate/s)(omega_cmd - omega).
    Outer loop: omega_cmd = k_att (theta_ref - theta).

    Return a dict of (num, den) pairs (1-D, highest power first):
      "L_inner": open loop of the rate loop (broken at the rate error);
      "T_inner": omega / omega_cmd with the rate loop closed;
      "L_outer": open loop of the attitude loop (rate loop closed);
      "T_outer": theta / theta_ref with both loops closed.
    Any common factors and any scaling of num and den are accepted.
    """
    raise NotImplementedError


def tune_cascade(J, tau_m, wc_inner, ratio, ki_ratio=0.1):
    """Gains for the cascade of cascade_tfs().

    Choose ki_rate = ki_ratio * wc_inner * kp_rate. Choose kp_rate so that
    the inner open loop has its gain crossover at wc_inner (rad/s).
    Choose k_att so that the outer open loop (inner loop closed) has its
    gain crossover at wc_inner / ratio.
    Return (kp_rate, ki_rate, k_att). Accuracy: crossovers to 1e-6 relative.
    """
    raise NotImplementedError


def mixer_matrix(arm_length, k_yaw):
    """Quadrotor X mixer: [T, tau_x, tau_y, tau_z] = M @ [T1, T2, T3, T4].

    Geometry (body FRD, origin at the centre of mass, all rotors in the
    x-y plane at distance arm_length (m) from the centre, on the diagonals):
      motor 1: front right (+x, +y), spins counter-clockwise seen from above
      motor 2: rear left   (-x, -y), counter-clockwise
      motor 3: front left  (+x, -y), clockwise
      motor 4: rear right  (-x, +y), clockwise
    Each rotor i makes thrust T_i >= 0 (N) along -z (up), and a reaction
    torque of magnitude k_yaw * T_i (k_yaw in m) on the body about z,
    opposite to its spin direction. T is the total thrust (N); tau (N m)
    is the torque about the centre of mass, body axes.
    Return M (4, 4).
    """
    raise NotImplementedError


def allocate(T, tau, arm_length, k_yaw, t_min, t_max):
    """Motor thrusts (4,) for total thrust T and torque tau (3,), with limits.

    Same geometry as mixer_matrix(). Every thrust must be in [t_min, t_max].
    Priorities (roll/pitch first, yaw last):
      1. Clip T to [4 t_min, 4 t_max].
      2. If the exact command fits the limits, return the exact solution.
      3. Else, if [T, tau_x, tau_y, 0] fits, keep T, tau_x, tau_y exactly
         and scale tau_z by the LARGEST factor alpha in [0, 1] that fits.
      4. Else, set tau_z = 0, keep T, and scale tau_x and tau_y by the same
         LARGEST factor beta in [0, 1] that fits.
    """
    raise NotImplementedError
