"""Shared grader helpers for Module 10: workspace proxy, independent plant,
spec references, the C build, and the grader-owned closed loop.

SPOILER WARNING - see graders/README.md.
"""

from __future__ import annotations

import atexit
import ctypes
import functools
import importlib
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as Rot


class _Workspace:
    """Attribute access returns the learner's function, wrapped so that a
    missing implementation fails with a clear message."""

    def __init__(self, module_name: str):
        self._name = module_name
        self._mod = None

    def _module(self):
        if self._mod is None:
            self._mod = importlib.import_module(self._name)
        return self._mod

    def __getattr__(self, attr):
        if attr.startswith("_"):
            raise AttributeError(attr)
        fn = getattr(self._module(), attr, None)
        if fn is None:
            pytest.fail(f"{attr}() is missing in {self._name}", pytrace=False)

        @functools.wraps(fn)
        def call(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except NotImplementedError:
                pytest.fail(f"{attr}() is not implemented yet", pytrace=False)

        return call


ws = _Workspace(os.environ.get("GNCLAB_WS_M10", "workspace.m10_sixdof"))

ROOT = Path(__file__).resolve().parents[2]
G = 9.81
E3 = np.array([0.0, 0.0, 1.0])


def arr(x, shape=None, name="result"):
    """Convert a return value to a float array and check its shape."""
    try:
        a = np.asarray(x, dtype=float)
    except (TypeError, ValueError):
        pytest.fail(f"{name} is not numeric: {x!r}", pytrace=False)
    if shape is not None and a.shape != shape:
        pytest.fail(f"{name} has shape {a.shape}, expected {shape}", pytrace=False)
    return a


def fmt(x):
    return np.array2string(np.asarray(x, dtype=float), precision=4, suppress_small=True)


# ---- nominal data (the grader's own copy; independent of the workspace) ----

def params():
    return {"m": 0.65, "J": np.diag([2.4e-3, 2.6e-3, 4.4e-3]), "g": G, "arm": 0.11,
            "c_tau": 0.012, "f_max": 8.0, "motor_scale": np.ones(4)}


def odd_params(rng):
    """A random, deliberately asymmetric vehicle (catches hard-coded numbers)."""
    J = np.diag(rng.uniform(1e-3, 6e-3, 3))
    return {"m": rng.uniform(0.4, 1.5), "J": J, "g": G, "arm": rng.uniform(0.08, 0.25),
            "c_tau": rng.uniform(0.008, 0.02), "f_max": rng.uniform(6, 15),
            "motor_scale": np.ones(4)}


def rotor_positions(p):
    a = p["arm"] / np.sqrt(2)
    return np.array([[a, a, 0], [-a, -a, 0], [a, -a, 0], [-a, a, 0]])


YAW_SIGN = np.array([1.0, 1.0, -1.0, -1.0])


def ref_wrench(f, p):
    """Total thrust and torque from explicit cross products r_i x F_i."""
    f = np.asarray(f, float)
    r = rotor_positions(p)
    tau = sum(np.cross(r[i], [0.0, 0.0, -f[i]]) for i in range(4))
    tau = tau + p["c_tau"] * (YAW_SIGN @ f) * E3
    return float(f.sum()), tau


def ref_mixer(p):
    return np.column_stack([np.concatenate([[ref_wrench(np.eye(4)[i], p)[0]],
                                            ref_wrench(np.eye(4)[i], p)[1]]) for i in range(4)])


# ---- independent rotation helpers (scipy is ACTIVE; A_BN = R^T) ------------

def ref_A(q):
    return Rot.from_quat(q).as_matrix().T


def ref_q(A, near=None):
    q = Rot.from_matrix(np.asarray(A).T).as_quat()
    if near is not None:
        return q if q @ near >= 0 else -q
    return q if q[3] >= 0 else -q


def rand_quats(n, rng):
    q = rng.normal(size=(n, 4))
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def angle_between(q1, q2):
    return Rot.from_matrix((ref_A(q1) @ ref_A(q2).T).T).magnitude()


def tilt(q):
    """Angle between body z axis and the NED down axis, rad."""
    return float(np.arccos(np.clip(ref_A(q)[2, 2], -1, 1)))


# ---- independent plant: DCM state, solve_ivp ------------------------------

def dcm_rhs(p, f):
    T, tau = ref_wrench(f, p)
    J, Ji = p["J"], np.linalg.inv(p["J"])

    def rhs(t, y):
        v, A, w = y[3:6], y[6:15].reshape(3, 3), y[15:18]
        wx = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
        vdot = p["g"] * E3 + A.T @ np.array([0, 0, -T]) / p["m"]
        Adot = -wx @ A
        wdot = Ji @ (tau - np.cross(w, J @ w))
        return np.concatenate([v, vdot, Adot.ravel(), wdot])
    return rhs


def to_dcm_state(x):
    x = np.asarray(x, float)
    return np.concatenate([x[0:6], ref_A(x[6:10]).ravel(), x[10:13]])


def from_dcm_state(y, near):
    A = y[6:15].reshape(3, 3)
    u, _, vt = np.linalg.svd(A)
    return np.concatenate([y[0:6], ref_q(u @ vt, near), y[15:18]])


def ref_propagate(x0, f, t, p):
    from scipy.integrate import solve_ivp
    sol = solve_ivp(dcm_rhs(p, f), (0, t), to_dcm_state(x0), method="DOP853",
                    rtol=1e-12, atol=1e-13)
    return from_dcm_state(sol.y[:, -1], np.asarray(x0)[6:10])


# ---- spec references (gnc.h algorithms) -----------------------------------

def ref_cf_step(q, gyro, accel, dt, k, g=G, gate=2.0):
    """gnc_cf_step built from scipy rotations (rotation vectors, DCMs)."""
    q = np.asarray(q, float)
    w = np.asarray(gyro, float)
    A = Rot.from_rotvec(w * dt).as_matrix().T @ ref_A(q)
    a = np.asarray(accel, float)
    with np.errstate(over="ignore", invalid="ignore"):
        na = np.linalg.norm(a)
    if np.all(np.isfinite(a)) and na > 0 and abs(na - g) <= gate:
        dth = k * np.cross(-a / na, A[:, 2])
        n = np.linalg.norm(dth)
        if n > 0:
            A = Rot.from_rotvec(dth / n * 2 * np.arctan(n / 2)).as_matrix().T @ A
    # sign: the spec's products keep the scalar parts positive for small steps
    return ref_q(A, near=q)


def ref_pid_step(integ, prev, gains, omega, omega_cmd, dt):
    """gnc_rate_pid_step, written per axis exactly as in the contract."""
    integ, prev = np.array(integ, float), np.array(prev, float)
    tau = np.zeros(3)
    for i in range(3):
        e = omega_cmd[i] - omega[i]
        d = -gains["kd"][i] * (omega[i] - prev[i]) / dt
        lim = gains["i_lim"][i]
        i_try = min(max(integ[i] + gains["ki"][i] * e * dt, -lim), lim)
        u_try = gains["kp"][i] * e + i_try + d
        ul = gains["u_lim"][i]
        if not ((u_try > ul and e > 0) or (u_try < -ul and e < 0)):
            integ[i] = i_try
        tau[i] = min(max(gains["kp"][i] * e + integ[i] + d, -ul), ul)
        prev[i] = omega[i]
    return tau, integ, prev


def rand_pid_gains(rng):
    return {"kp": rng.uniform(0.02, 0.2, 3), "ki": rng.uniform(0.05, 1.0, 3),
            "kd": rng.uniform(0.0, 0.005, 3), "i_lim": rng.uniform(0.01, 0.1, 3),
            "u_lim": rng.uniform(0.05, 0.3, 3)}


def pid_inputs(rng, n):
    """Rate measurements and commands that drive the PID into saturation."""
    t = np.arange(n) * 0.004
    omega = 0.3 * np.sin(np.outer(t, [1.3, 2.1, 0.7])) + 0.02 * rng.standard_normal((n, 3))
    cmd = np.where((t // 1.0 % 2 == 0)[:, None], 4.0, -0.5) * rng.uniform(0.2, 1.0, 3)
    return omega, cmd


def cf_inputs(rng, n):
    """Gyro/accel sequence: noisy hover plus passes through the accel gate."""
    gyro = rng.uniform(-1.5, 1.5, (n, 3))
    gyro[::7] *= 1e-10                       # exercises the small-angle branch
    accel = np.tile([0.0, 0.0, -G], (n, 1)) + rng.normal(0, 0.8, (n, 3))
    accel[::5, 2] -= 4.0                     # outside the gate: no correction
    return gyro, accel


# ---- grader-owned closed loop (learner GNC functions, grader plant) --------

GAINS = {
    "pos": {"kp": np.array([3.0, 3.0, 4.0]), "kd": np.array([3.2, 3.2, 3.5]),
            "ki": np.array([0.4, 0.4, 2.0]), "i_lim": np.array([2.0, 2.0, 3.0]),
            "a_max_xy": 4.0, "a_max_z": 5.0},
    "k_att": np.array([8.0, 8.0, 4.0]),
    "rate": {"kp": np.array([0.08, 0.08, 0.08]), "ki": np.array([0.2, 0.2, 0.1]),
             "kd": np.array([0.0015, 0.0015, 0.0]), "i_lim": np.array([0.05, 0.05, 0.05]),
             "u_lim": np.array([0.4, 0.4, 0.1])},
    "cf_k": 0.003,
}

SENSORS = {"gyro_noise": 0.003, "gyro_bias": np.zeros(3), "accel_noise": 0.05,
           "accel_bias": np.zeros(3), "pos_noise": 0.005, "vel_noise": 0.01}


def _plant_rk4(x, f, dt, p):
    """Grader plant step: RK4 on [p, v, A, omega] with SVD re-orthonormalisation."""
    rhs = dcm_rhs(p, f)
    y = x
    k1 = rhs(0, y)
    k2 = rhs(0, y + dt / 2 * k1)
    k3 = rhs(0, y + dt / 2 * k2)
    k4 = rhs(0, y + dt * k3)
    y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    u, _, vt = np.linalg.svd(y[6:15].reshape(3, 3))
    y[6:15] = (u @ vt).ravel()
    return y


def closed_loop(t_end, p_ref, seed, plant=None, sensors=None, x0=None, yaw_ref=0.0,
                dt=0.004):
    """Runs the reference loop architecture with the learner's GNC functions.

    The estimate starts at the true attitude (a converged filter before a
    disturbance). Returns dict with t, p (N+1,3), q (N+1,4) true,
    q_est (N+1,4), f (N,4)."""
    rng = np.random.default_rng(seed)
    nom = params()
    pl = plant or params()
    sn = sensors or SENSORS
    n = int(round(t_end / dt))
    if x0 is None:
        x0 = np.concatenate([p_ref, np.zeros(3), [0, 0, 0, 1.0], np.zeros(3)])
    y = to_dcm_state(x0)
    q_est = np.array(x0[6:10], float)
    integ = np.zeros(3)
    pid = ws.rate_pid_reset(np.zeros(3))
    f_prev = np.full(4, pl["m"] * pl["g"] / 4)
    P, Q, QE, F = np.zeros((n + 1, 3)), np.zeros((n + 1, 4)), np.zeros((n + 1, 4)), np.zeros((n, 4))
    P[0], Q[0], QE[0] = y[0:3], x0[6:10], q_est
    for k in range(n):
        w = y[15:18]
        gyro = w + sn["gyro_bias"] + sn["gyro_noise"] * rng.standard_normal(3)
        acc = (np.array([0, 0, -f_prev.sum() / pl["m"]]) + sn["accel_bias"]
               + sn["accel_noise"] * rng.standard_normal(3))
        p_m = y[0:3] + sn["pos_noise"] * rng.standard_normal(3)
        v_m = y[3:6] + sn["vel_noise"] * rng.standard_normal(3)
        q_est = arr(ws.complementary_filter_step(q_est, gyro, acc, dt, GAINS["cf_k"], G),
                    (4,), "complementary_filter_step")
        a_cmd, integ = ws.position_controller(p_m, v_m, p_ref, integ, GAINS["pos"], dt)
        T, q_cmd = ws.thrust_attitude_cmd(a_cmd, yaw_ref, nom["m"], nom["g"])
        w_cmd = ws.attitude_controller(q_est, np.asarray(q_cmd, float), GAINS["k_att"])
        tau, pid = ws.rate_pid_step(pid, GAINS["rate"], gyro, w_cmd, dt)
        f_cmd = arr(ws.allocate(float(T), np.asarray(tau, float), nom), (4,), "allocate")
        f_act = np.asarray(pl["motor_scale"]) * f_cmd
        if not np.all(np.isfinite(f_act)):
            pytest.fail(f"non-finite rotor command at t = {k * dt:.3f} s", pytrace=False)
        y = _plant_rk4(y, f_act, dt, pl)
        f_prev = f_act
        P[k + 1], QE[k + 1], F[k] = y[0:3], q_est, f_act
        Q[k + 1] = ref_q(y[6:15].reshape(3, 3), Q[k])
    return {"t": np.arange(n + 1) * dt, "p": P, "q": Q, "q_est": QE, "f": F}


# ---- C build ---------------------------------------------------------------

C_SOURCE = Path(os.environ.get("GNCLAB_WS_M10_C", str(ROOT / "workspace" / "m10_c" / "gnc.c")))
HEADER = Path(__file__).with_name("gnc.h")
CFLAGS = ["-std=c99", "-O2", "-Wall", "-Wextra", "-pedantic", "-ffp-contract=off",
          "-fno-stack-protector", "-fPIC"]
ALLOWED_INCLUDES = {"gnc.h", "math.h", "stddef.h", "stdint.h", "stdbool.h", "float.h", "limits.h"}
ALLOWED_UNDEFINED = {
    "sqrt", "sin", "cos", "tan", "asin", "acos", "atan", "atan2", "exp", "log", "pow",
    "fabs", "floor", "ceil", "fmin", "fmax", "hypot", "copysign", "fmod", "round",
    "sinh", "cosh", "tanh", "log10", "trunc", "cbrt", "sincos",
    "memcpy", "memset", "memmove", "__stack_chk_fail", "__isnan", "__isinf", "__finite",
    "_GLOBAL_OFFSET_TABLE_",
}
NOT_IMPL = -99
OK, BAD = 0, -1

D3 = ctypes.c_double * 3
D4 = ctypes.c_double * 4


class CfParams(ctypes.Structure):
    _fields_ = [("k", ctypes.c_double), ("g", ctypes.c_double), ("gate", ctypes.c_double)]


class PidGains(ctypes.Structure):
    _fields_ = [(n, ctypes.c_double * 3) for n in ("kp", "ki", "kd", "i_lim", "u_lim")]


class PidState(ctypes.Structure):
    _fields_ = [("integ", ctypes.c_double * 3), ("prev_meas", ctypes.c_double * 3)]


def pid_gains_c(g):
    out = PidGains()
    for name in ("kp", "ki", "kd", "i_lim", "u_lim"):
        setattr(out, name, D3(*g[name]))
    return out


class Build:
    def __init__(self, ok, log, lib=None, obj=None, tmp=None):
        self.ok, self.log, self.lib, self.obj, self.tmp = ok, log, lib, obj, tmp


@functools.lru_cache(maxsize=1)
def build() -> Build:
    if shutil.which("gcc") is None:
        return Build(False, "gcc was not found on PATH")
    if not C_SOURCE.exists():
        return Build(False, f"{C_SOURCE} does not exist")
    tmp = Path(tempfile.mkdtemp(prefix="gnclab_m10_"))
    atexit.register(shutil.rmtree, tmp, True)
    shutil.copy(C_SOURCE, tmp / "gnc.c")
    shutil.copy(HEADER, tmp / "gnc.h")
    obj, lib = tmp / "gnc.o", tmp / "libgnc.so"
    r1 = subprocess.run(["gcc", *CFLAGS, f"-I{tmp}", "-c", str(tmp / "gnc.c"), "-o", str(obj)],
                        capture_output=True, text=True)
    if r1.returncode != 0:
        return Build(False, r1.stderr.strip(), tmp=tmp)
    r2 = subprocess.run(["gcc", "-shared", str(obj), "-o", str(lib), "-lm"],
                        capture_output=True, text=True)
    if r2.returncode != 0:
        return Build(False, r2.stderr.strip(), tmp=tmp)
    so = ctypes.CDLL(str(lib))
    sig = {
        "gnc_quat_mult": [D4, D4, D4],
        "gnc_quat_normalize": [D4, D4],
        "gnc_cf_step": [D4, D3, D3, ctypes.c_double, ctypes.POINTER(CfParams), D4],
        "gnc_rate_pid_reset": [ctypes.POINTER(PidState), D3],
        "gnc_rate_pid_step": [ctypes.POINTER(PidState), ctypes.POINTER(PidGains), D3, D3,
                              ctypes.c_double, D3],
    }
    for name, args in sig.items():
        try:
            fn = getattr(so, name)
        except AttributeError:
            return Build(False, f"function {name} is missing in gnc.c", tmp=tmp)
        fn.argtypes, fn.restype = args, ctypes.c_int
    return Build(True, r1.stderr.strip(), lib=so, obj=obj, tmp=tmp)


def lib():
    b = build()
    if not b.ok:
        pytest.fail(f"gnc.c does not build: {b.log.splitlines()[0] if b.log else ''}",
                    pytrace=False)
    return b.lib


def all_stubbed() -> bool:
    """True if every function still returns GNC_ERR_NOT_IMPLEMENTED."""
    L = lib()
    q = D4(0, 0, 0, 1)
    out = D4()
    s = PidState()
    codes = [L.gnc_quat_mult(q, q, out), L.gnc_quat_normalize(q, out),
             L.gnc_cf_step(q, D3(), D3(0, 0, -G), 0.01, ctypes.byref(CfParams(0.01, G, 2.0)), out),
             L.gnc_rate_pid_reset(ctypes.byref(s), D3()),
             L.gnc_rate_pid_step(ctypes.byref(s), ctypes.byref(pid_gains_c(
                 {k: np.ones(3) for k in ("kp", "ki", "kd", "i_lim", "u_lim")})), D3(), D3(),
                 0.01, D3())]
    return all(c == NOT_IMPL for c in codes)


def require(name, code):
    if code == NOT_IMPL:
        pytest.fail(f"{name}() is not implemented yet", pytrace=False)


def c_quat_mult(q, p):
    out = D4()
    code = lib().gnc_quat_mult(D4(*q), D4(*p), out)
    require("gnc_quat_mult", code)
    return code, np.array(out[:])


def c_quat_normalize(q):
    out = D4()
    code = lib().gnc_quat_normalize(D4(*q), out)
    require("gnc_quat_normalize", code)
    return code, np.array(out[:])


def c_cf_step(q, gyro, accel, dt, k, g=G, gate=2.0):
    out = D4()
    prm = CfParams(k, g, gate)
    code = lib().gnc_cf_step(D4(*q), D3(*gyro), D3(*accel), dt, ctypes.byref(prm), out)
    require("gnc_cf_step", code)
    return code, np.array(out[:])


def includes_of(source: str) -> list[str]:
    return re.findall(r'^\s*#\s*include\s*[<"]([^>"]+)[>"]', source, re.M)


def nm_symbols(obj: Path) -> list[tuple[str, str]]:
    out = subprocess.run(["nm", str(obj)], capture_output=True, text=True).stdout
    syms = []
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            syms.append((parts[-2], parts[-1]))
    return syms
