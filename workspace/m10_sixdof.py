"""Module 10 workspace: YOUR 6-DOF simulator, SIL flight software and V&V tools.

Rules
-----
* You write every function body here yourself. No AI, no copying.
* numpy and math only for Lessons 1 and 2 (scipy is the grader's reference).
  Lesson 4 may use scipy.stats (beta, norm distributions).
* You may import your own earlier work, e.g.
  ``from workspace.m01_attitude import quat_mult, dcm_to_quat``.
  The graders test only the functions in this file.
* Lesson 3 is in C: workspace/m10_c/gnc.c (contract: workspace/m10_c/gnc.h).
* Run `gnclab check m10.L1` (… L4) to grade.

Conventions (the graders enforce them)
--------------------------------------
* All conventions, with the lesson that teaches each: docs/conventions.md
* World frame N = NED (x north, y east, z DOWN). Altitude h = -z.
  Gravity in N: [0, 0, +g].
* Body frame B = FRD (x forward, y right, z down).
* Quaternion q = q_BN, scalar LAST [q1, q2, q3, q4]; A(q) = A_BN (passive),
  r_B = A(q) @ r_N; product A(q ⊗ p) = A(q) A(p) (Module 1).
* omega = angular velocity of B relative to N, in B components, rad/s.
  dq/dt = 1/2 [omega; 0] ⊗ q.
* State vector x (13,) = [p_N (3), v_N (3), q_BN (4), omega_B (3)];
  p and v are position and velocity of the centre of mass in N.
* Rotor layout (quad X, numbering as PX4 "Quadrotor x"), arm length l, a = l / sqrt(2):

      rotor  position in B      yaw-torque sign s_i
        1    [+a, +a, 0]  front right       +1
        2    [-a, -a, 0]  rear left         +1
        3    [+a, -a, 0]  front left        -1
        4    [-a, +a, 0]  rear right        -1

  Rotor i makes the thrust f_i >= 0 (N) along -z_B and the yaw reaction
  torque s_i * c_tau * f_i about +z_B. No drag, no motor dynamics.
* SI units: m, s, kg, N, N m, rad.
"""

from __future__ import annotations

import numpy as np

# ==========================================================================
# Given data (not an exercise)
# ==========================================================================


def default_params():
    """Nominal vehicle: a generic 5-inch quad (illustrative values, not taken from
    hardware/drone.md, whose course drone is a smaller whoop). Returns a new dict each call.

    m (kg), J (3x3, kg m^2, about the CoM in B), g (m/s^2), arm (m, centre to
    rotor), c_tau (m, yaw torque per thrust), f_max (N, per rotor),
    motor_scale (4,): real thrust = motor_scale * commanded thrust (the plant
    applies it; 1.0 = nominal).
    """
    return {
        "m": 0.65,
        "J": np.diag([2.4e-3, 2.6e-3, 4.4e-3]),
        "g": 9.81,
        "arm": 0.11,
        "c_tau": 0.012,
        "f_max": 8.0,
        "motor_scale": np.ones(4),
    }


def default_scenario():
    """Nominal SIL scenario for run_sil(). Returns a new dict each call.

    t_end, dt (s); p0, p_ref (3,) NED m (here: hover at 1 m altitude);
    yaw_ref (rad); plant: the TRUE vehicle (may differ from default_params());
    sensors: 1-sigma white noise per sample and constant biases
    (gyro rad/s, accel m/s^2, position m, velocity m/s).
    """
    return {
        "t_end": 10.0,
        "dt": 0.004,
        "p0": np.array([0.0, 0.0, -1.0]),
        "p_ref": np.array([0.0, 0.0, -1.0]),
        "yaw_ref": 0.0,
        "plant": default_params(),
        "sensors": {"gyro_noise": 0.003, "gyro_bias": np.zeros(3),
                    "accel_noise": 0.05, "accel_bias": np.zeros(3),
                    "pos_noise": 0.005, "vel_noise": 0.01},
    }


# ==========================================================================
# Lesson 1 - 6-DOF model                          grader: gnclab check m10.L1
# ==========================================================================


def mixer_matrix(params):
    """4x4 matrix B with [T, L, M, N] = B @ f.

    f (4,) rotor thrusts in N (rotor order of the table above). T = total
    thrust (N, along -z_B). [L, M, N] = torque about the CoM in B (N m):
    roll, pitch, yaw. Uses params["arm"] and params["c_tau"].
    """
    raise NotImplementedError


def hover_thrusts(params):
    """Rotor thrusts (4,) in N that hold a level, motionless hover."""
    raise NotImplementedError


def derivatives(x, f, params):
    """dx/dt (13,) of the rigid-body quadrotor.

    x (13,) state (see the conventions), f (4,) rotor thrusts in N (used as
    given: no clipping, no motor_scale). Translational dynamics in N with
    gravity [0, 0, g]; rotational dynamics with Euler's equation in B;
    quaternion kinematics dq/dt = 1/2 [omega; 0] ⊗ q. Do not assume |q| = 1
    exactly inside the derivative.
    """
    raise NotImplementedError


def step(x, f, dt, params):
    """One RK4 step of length dt (s) with f held constant (zero-order hold).

    Normalise the quaternion after the step. Returns the new state (13,).
    Accuracy: the grader compares 3 s of steps at dt = 0.004 s against a
    tight independent integration (position 1e-6 m, attitude 1e-6 rad).
    """
    raise NotImplementedError


def energy(x, params):
    """Total mechanical energy in J: translational + rotational kinetic
    energy + gravitational potential energy (zero at z = 0, NED!)."""
    raise NotImplementedError


# ==========================================================================
# Lesson 2 - Closed-loop SIL                      grader: gnclab check m10.L2
# ==========================================================================


def allocate(T, tau, params):
    """Mixer: rotor thrusts f (4,) for total thrust T (N) and torque tau (3,).

    Solve [T; tau] = mixer_matrix(params) @ f, then clip each f_i to
    [0, params["f_max"]] (simple clipping, no priority logic).
    """
    raise NotImplementedError


def position_controller(p, v, p_ref, integ, gains, dt):
    """Outer loop: commanded acceleration in N. Returns (a_cmd (3,), integ_new (3,)).

    p, v (3,) estimated position (m) and velocity (m/s) in NED; p_ref (3,).
    gains: dict of (3,) arrays "kp", "kd", "ki", "i_lim" and floats
    "a_max_xy", "a_max_z". Exactly:

        e         = p_ref - p
        integ_new = clip(integ + ki * e * dt, -i_lim, i_lim)
        a_cmd     = kp * e - kd * v + integ_new
        if |a_cmd[:2]| > a_max_xy: scale a_cmd[:2] to length a_max_xy
        a_cmd[2]  = clip(a_cmd[2], -a_max_z, a_max_z)
    """
    raise NotImplementedError


def thrust_attitude_cmd(a_cmd, yaw, m, g):
    """Collective thrust T (N) and attitude command q_cmd (4,) from a_cmd.

    a_cmd (3,) desired acceleration of the CoM in NED (m/s^2), yaw (rad)
    desired heading, m (kg), g (m/s^2). Find T and q_cmd so that the thrust
    (along -z_B) plus gravity gives exactly a_cmd, and the body x axis
    points at azimuth `yaw` when projected on the horizontal plane.
    Return q_cmd with q4 >= 0. Valid for a_cmd[2] < g.
    """
    raise NotImplementedError


def attitude_controller(q, q_cmd, k_att):
    """Middle loop: rate command omega_cmd (3,) in rad/s.

    Error dq = q ⊗ q_cmd^-1 (Module 1). omega_cmd = -k_att * 2 * dq_v,
    with the sign of dq chosen so that dq4 >= 0 (shortest rotation; take
    dq4 = 0 as positive). k_att (3,) in 1/s.
    """
    raise NotImplementedError


def rate_pid_reset(omega0):
    """Initial PID state: {"integ": zeros(3), "prev": omega0 copy}."""
    raise NotImplementedError


def rate_pid_step(state, gains, omega, omega_cmd, dt):
    """Inner loop: one step of the rate PID. Returns (tau (3,), new_state).

    Exactly the algorithm in workspace/m10_c/gnc.h (gnc_rate_pid_step),
    per axis, with state = {"integ": (3,), "prev": (3,)} and gains = dict of
    (3,) arrays "kp", "ki", "kd", "i_lim", "u_lim". Do not modify the input
    state in place; return a new dict.
    """
    raise NotImplementedError


def complementary_filter_step(q, gyro, accel, dt, k, g=9.81, gate=2.0):
    """Attitude estimator: one step. Returns q_new (4,).

    Exactly the algorithm in workspace/m10_c/gnc.h (gnc_cf_step), steps 1-3.
    gyro (3,) rad/s, accel (3,) specific force in B (m/s^2), k gain per step.
    """
    raise NotImplementedError


def run_sil(scenario, seed):
    """Closed-loop software-in-the-loop simulation. Returns a log dict.

    YOUR gains (choose and tune them yourself). Flight software uses the
    NOMINAL vehicle default_params(); the plant uses scenario["plant"].
    Architecture, all at the rate 1/dt, N = round(t_end / dt) steps.
    Initial state: x = [p0, 0, identity, 0]; q_est = identity; position
    integrator 0; rate PID reset with omega0 = 0; f_prev = plant hover
    thrusts (plant m g / 4 each). Random numbers: rng = default_rng(seed).
    Each step k:
      1. sensors from the true x_k:
         gyro  = omega + gyro_bias + gyro_noise * N(0, 1)
         accel = [0, 0, -sum(f_prev) / plant m] + accel_bias + accel_noise * N(0, 1)
         p_m   = p + pos_noise * N(0, 1);  v_m = v + vel_noise * N(0, 1)
      2. q_est = complementary_filter_step(q_est, gyro, accel, dt, your k)
      3. position_controller -> thrust_attitude_cmd (nominal m, g, yaw_ref)
         -> attitude_controller(q_est, ...) -> rate_pid_step(gyro, ...)
         -> allocate(T, tau, nominal params) = f_cmd
      4. f_act = plant motor_scale * f_cmd;  x_{k+1} = step(x_k, f_act, dt, plant)
      5. f_prev = f_act

    Log keys: "t" (N+1,), "p", "v", "omega" (N+1, 3), "q", "q_est" (N+1, 4)
    (index 0 = initial values), "f" (N, 4) = f_act of step k.
    Requirement (grader): hover hold |p - p_ref| <= 0.1 m per axis for
    t >= 3 s in default_scenario(); same seed -> identical log.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 4 - Verification and validation          grader: gnclab check m10.L4
# ==========================================================================


def clopper_pearson(k, n, conf=0.95):
    """Two-sided exact (Clopper-Pearson) interval (lo, hi) for a pass
    probability, from k passes in n runs at confidence `conf`.
    k = 0 gives lo = 0; k = n gives hi = 1."""
    raise NotImplementedError


def wilson_interval(k, n, conf=0.95):
    """Two-sided Wilson score interval (lo, hi) for k passes in n runs."""
    raise NotImplementedError


def success_run_n(p_req, conf):
    """Smallest number of runs n such that n passes and ZERO failures show,
    at confidence `conf`, that the pass probability is at least p_req."""
    raise NotImplementedError


def sample_dispersions(n, seed, spec):
    """Draw n Monte Carlo dispersion samples with rng = default_rng(seed).

    spec: {"mass_pct", "inertia_pct", "motor_pct"} uniform +/- percent
    (scale factor 1 + pct/100 * U(-1, 1)), {"gyro_bias_sigma" (rad/s),
    "accel_bias_sigma" (m/s^2)} zero-mean normal, per axis.
    Returns a dict of arrays: "mass_scale" (n,), "inertia_scale" (n, 3)
    (diagonal of J), "motor_scale" (n, 4), "gyro_bias" (n, 3),
    "accel_bias" (n, 3). Same seed -> same samples.
    """
    raise NotImplementedError


def monte_carlo(n, seed, spec, t_end=10.0):
    """Dispersion campaign on run_sil() with the hover-hold requirement.

    Run i uses sample i of sample_dispersions(n, seed, spec) applied to
    default_scenario() (plant m *= mass_scale, J = J @ diag(inertia_scale),
    motor_scale, sensor biases), scenario t_end = t_end, and
    run_sil(scenario, seed + 1 + i). Metric: max_err_i = max over t >= 3 s
    and all axes of |p - p_ref|. Pass: max_err_i <= 0.1 m.
    Returns {"n": n, "k": number of passes, "max_err": (n,), "pass": (n,) bool,
    "ci": clopper_pearson(k, n, 0.95)}.
    """
    raise NotImplementedError


def trace_matrix(requirements, tests):
    """Requirements traceability check.

    requirements: list of requirement ids, e.g. ["R-01", "R-02"].
    tests: dict test id -> list of requirement ids it verifies.
    Returns {"uncovered": sorted requirement ids that no test verifies,
             "orphans": sorted test ids that verify nothing or name an
                        unknown requirement,
             "coverage": fraction of requirements verified (1.0 if none)}.
    """
    raise NotImplementedError
