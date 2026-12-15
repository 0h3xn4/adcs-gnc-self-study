"""Grader m10.L3 - Flight code in C.  SPOILER WARNING: see graders/README.md.

Builds workspace/m10_c/gnc.c (or $GNCLAB_WS_M10_C) with a C compiler (gnclab.cbuild) into a shared
library in a temporary folder and tests it back-to-back through ctypes.
"""

import ctypes

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as Rot

from graders.m10._support import (ALLOWED_INCLUDES, ALLOWED_UNDEFINED, BAD, C_SOURCE, D3, D4, G,
                                  NOT_IMPL, OK, PidState, all_stubbed, build, c_cf_step,
                                  c_quat_mult, c_quat_normalize, cf_inputs, fmt, includes_of, lib,
                                  nm_symbols, pid_gains_c, pid_inputs, rand_pid_gains, rand_quats,
                                  ref_A, ref_cf_step, ref_pid_step, require)

RNG = np.random.default_rng(3030)
TOL = 1e-9   # float64 meets this easily; a float32 implementation does not
NAN, INF = float("nan"), float("inf")


def _f32(diff):
    return "  A difference of this size looks like float32 arithmetic." if 1e-9 < diff < 1e-5 else ""


def _not_stub():
    if all_stubbed():
        pytest.fail("gnc.c is not implemented yet (every function returns "
                    "GNC_ERR_NOT_IMPLEMENTED)", pytrace=False)


def _ref_mult(q, p):
    return Rot.from_matrix((ref_A(q) @ ref_A(p)).T).as_quat()


def test_builds_without_warnings():
    """gnc.c compiles as C99 with -Wall -Wextra -pedantic and no warnings"""
    b = build()
    if not b.ok:
        pytest.fail("gnc.c does not compile:\n" + "\n".join(b.log.splitlines()[:6]), pytrace=False)
    _not_stub()
    if "warning" in b.log:
        pytest.fail("compiler warnings:\n" + "\n".join(
            line for line in b.log.splitlines() if "warning" in line)[:600], pytrace=False)


def test_flight_code_rules():
    """gnc.c uses only allowed headers, no libc calls beyond libm and a few compiler helpers, no mutable global data"""
    b = build()
    if not b.ok:
        pytest.fail("gnc.c does not compile", pytrace=False)
    _not_stub()
    src = C_SOURCE.read_text(encoding="utf-8", errors="replace")
    bad_inc = [h for h in includes_of(src) if h not in ALLOWED_INCLUDES]
    if bad_inc:
        pytest.fail(f"forbidden #include: {', '.join(bad_inc)}", pytrace=False)
    syms = nm_symbols(b.obj)
    undefined = sorted({name for kind, name in syms if kind == "U"} - ALLOWED_UNDEFINED)
    if undefined:
        pytest.fail(f"calls outside math.h: {', '.join(undefined)}", pytrace=False)
    data = sorted(name for kind, name in syms if kind in "BbDdCGgSs" and not name.startswith("."))
    if data:
        pytest.fail(f"mutable global or static data: {', '.join(data)}", pytrace=False)


def test_quat_mult():
    """gnc_quat_mult matches A(q (x) p) = A(q) A(p) back-to-back (1e-9)"""
    for q, p in zip(rand_quats(500, RNG), rand_quats(500, RNG)):
        code, out = c_quat_mult(q, p)
        ref = _ref_mult(q, p)
        if code != OK:
            pytest.fail(f"returned {code}, expected GNC_OK", pytrace=False)
        if not (np.allclose(out, ref, atol=TOL, rtol=0) or np.allclose(out, -ref, atol=TOL, rtol=0)):
            hint = ""
            if np.allclose(out, _ref_mult(p, q), atol=TOL, rtol=0) or np.allclose(out, -_ref_mult(p, q), atol=TOL, rtol=0):
                hint = "  This is the Hamilton product (or the reverse order)."
            pytest.fail(f"q = {fmt(q)}, p = {fmt(p)}: expected {fmt(ref)} (or its negative), got "
                        f"{fmt(out)} (limit {TOL:.0e}).{hint}", pytrace=False)
        q4 = q[3] * p[3] - q[:3] @ p[:3]
        if abs(out[3] - q4) > TOL:
            pytest.fail("scalar part has the wrong sign", pytrace=False)


def test_quat_mult_aliasing():
    """gnc_quat_mult works when the output buffer is also an input (out == q)"""
    for q, p in zip(rand_quats(50, RNG), rand_quats(50, RNG)):
        _, expected = c_quat_mult(q, p)
        buf = D4(*q)
        code = lib().gnc_quat_mult(buf, D4(*p), buf)
        require("gnc_quat_mult", code)
        if not np.allclose(buf[:], expected, atol=1e-15):
            pytest.fail("result is wrong when out and q are the same array", pytrace=False)


def test_quat_normalize():
    """gnc_quat_normalize: unit result, and identity plus GNC_ERR_BAD_INPUT for bad input"""
    for q in rand_quats(100, RNG):
        s = RNG.uniform(1e-6, 1e6)
        code, out = c_quat_normalize(q * s)
        if code != OK or not np.allclose(out, q, atol=1e-12):
            pytest.fail(f"normalising {fmt(q * s)}: got {fmt(out)} (code {code})", pytrace=False)
    for bad in ([0, 0, 0, 0], [1e-300, 0, 0, 0], [NAN, 0, 0, 1], [0, INF, 0, 1], [0, 0, -INF, NAN]):
        code, out = c_quat_normalize(bad)
        if code != BAD or not np.array_equal(out, [0, 0, 0, 1.0]):
            pytest.fail(f"input {bad}: expected identity and GNC_ERR_BAD_INPUT, got {fmt(out)} and "
                        f"code {code}", pytrace=False)


def test_cf_step_back_to_back():
    """gnc_cf_step matches the reference over 2000 steps (incl. the gate), 1e-9"""
    q = rand_quats(1, RNG)[0]
    q = q if q[3] > 0 else -q
    q_ref = q.copy()
    gyro, accel = cf_inputs(RNG, 2000)
    for k in range(2000):
        code, q = c_cf_step(q, gyro[k], accel[k], 0.004, 0.05)
        q_ref = ref_cf_step(q_ref, gyro[k], accel[k], 0.004, 0.05)
        if code != OK:
            pytest.fail(f"step {k}: returned {code} for valid input", pytrace=False)
        if not np.allclose(q, q_ref, atol=TOL, rtol=0):
            pytest.fail(f"step {k}: expected {fmt(q_ref)}, got {fmt(q)} (max difference "
                        f"{np.abs(q - q_ref).max():.1e}, limit {TOL:.0e}).{_f32(np.abs(q - q_ref).max())}",
                        pytrace=False)


def test_cf_step_edge_inputs():
    """gnc_cf_step never outputs NaN/Inf and flags bad input"""
    q0 = np.array([0.1, -0.2, 0.3, 0.927])
    q0 /= np.linalg.norm(q0)
    cases = [  # gyro, accel, dt, expected code (None = OK or BAD accepted)
        ([0, 0, 0], [0, 0, 0], 0.004, OK),             # free fall: no correction
        ([0, 0, 0], [NAN, 0, -G], 0.004, OK),          # bad accel: no correction
        ([0, 0, 0], [0, INF, -G], 0.004, OK),
        ([0, 0, 0], [1e300, 1e300, 1e300], 0.004, OK),
        ([NAN, 0, 0], [0, 0, -G], 0.004, BAD),
        ([0, 0, 0], [0, 0, -G], 0.0, BAD),
        ([0, 0, 0], [0, 0, -G], -0.004, BAD),
        ([0, 0, 0], [0, 0, -G], NAN, BAD),
        ([1e200, -1e200, 1e200], [0, 0, -G], 0.004, None),
        ([1e-300, 0, 0], [0, 0, -G], 0.004, OK),
    ]
    for gyro, accel, dt, expect in cases:
        code, out = c_cf_step(q0, gyro, accel, dt, 0.05)
        if not np.all(np.isfinite(out)) or abs(np.linalg.norm(out) - 1) > 1e-9:
            pytest.fail(f"gyro {gyro}, accel {accel}, dt {dt}: output {fmt(out)} is not a finite "
                        "unit quaternion", pytrace=False)
        if expect is not None and code != expect:
            pytest.fail(f"gyro {gyro}, accel {accel}, dt {dt}: returned {code}, expected {expect}",
                        pytrace=False)
        if expect == OK and dt > 0 and np.all(np.isfinite(gyro)) and abs(gyro[0]) < 1:
            ref = ref_cf_step(q0, gyro, accel, dt, 0.05)
            if not np.allclose(out, ref, atol=TOL, rtol=0):
                pytest.fail(f"gyro {gyro}, accel {accel}: expected {fmt(ref)}, got {fmt(out)}",
                            pytrace=False)
    code, out = c_cf_step([NAN, 0, 0, 1], [0, 0, 0], [0, 0, -G], 0.004, 0.05)
    if code != BAD or not np.array_equal(out, [0, 0, 0, 1.0]):
        pytest.fail("q with NaN: expected identity and GNC_ERR_BAD_INPUT", pytrace=False)


def _pid_run(g, omega, cmd, dt=0.004):
    L = lib()
    s = PidState()
    require("gnc_rate_pid_reset", L.gnc_rate_pid_reset(ctypes.byref(s), D3(*omega[0])))
    gc = pid_gains_c(g)
    out = np.zeros((len(omega), 3))
    tau = D3()
    for k in range(len(omega)):
        code = L.gnc_rate_pid_step(ctypes.byref(s), ctypes.byref(gc), D3(*omega[k]), D3(*cmd[k]),
                                   dt, tau)
        require("gnc_rate_pid_step", code)
        if code != OK:
            pytest.fail(f"step {k}: returned {code} for valid input", pytrace=False)
        out[k] = tau[:]
    return out, s


def test_rate_pid_back_to_back():
    """gnc_rate_pid_step matches the reference over 2000 steps with saturation, 1e-9"""
    for _ in range(3):
        g = rand_pid_gains(RNG)
        omega, cmd = pid_inputs(RNG, 2000)
        out, _ = _pid_run(g, omega, cmd)
        integ, prev = np.zeros(3), omega[0].copy()
        for k in range(2000):
            tau, integ, prev = ref_pid_step(integ, prev, g, omega[k], cmd[k], 0.004)
            if not np.allclose(out[k], tau, atol=TOL, rtol=0):
                hint = _f32(np.abs(out[k] - tau).max())
                if np.any(np.abs(out[k]) > g["u_lim"] + 1e-12):
                    hint = "  The output limit is not applied."
                pytest.fail(f"step {k}: expected {fmt(tau)}, got {fmt(out[k])} (max difference "
                            f"{np.abs(out[k] - tau).max():.1e}, limit {TOL:.0e}).{hint}",
                            pytrace=False)


def test_rate_pid_anti_windup():
    """gnc_rate_pid_step: integrator stays within i_lim and does not wind up in saturation"""
    g = {"kp": np.full(3, 0.1), "ki": np.full(3, 1.0), "kd": np.zeros(3),
         "i_lim": np.full(3, 0.5), "u_lim": np.full(3, 0.2)}
    n = 1000
    omega = np.zeros((n, 3))
    cmd = np.tile([5.0, -5.0, 0.0], (n, 1))      # saturates axes 1 and 2 for 4 s
    cmd[750:] = 0.0                              # then the command drops to zero
    out, s = _pid_run(g, omega, cmd)
    if np.any(np.abs(out) > 0.2 + 1e-12):
        pytest.fail("output exceeds u_lim", pytrace=False)
    if np.any(np.abs(np.array(s.integ[:])) > 0.5 + 1e-12):
        pytest.fail("integrator exceeds i_lim", pytrace=False)
    # without anti-windup the integrator sits at i_lim = 0.5 and the output stays
    # saturated after the command drops; with it the output leaves saturation at once.
    if abs(out[751, 0]) >= 0.2 - 1e-9 or abs(out[751, 1]) >= 0.2 - 1e-9:
        pytest.fail("after 3 s in saturation the output stays saturated when the command "
                    "drops to zero: the integrator wound up", pytrace=False)


def test_rate_pid_edge_inputs():
    """gnc_rate_pid_step: bad input gives zero torque, unchanged state, GNC_ERR_BAD_INPUT"""
    L = lib()
    g = pid_gains_c(rand_pid_gains(RNG))
    s = PidState()
    require("gnc_rate_pid_reset", L.gnc_rate_pid_reset(ctypes.byref(s), D3(0.1, 0.2, 0.3)))
    if s.integ[:] != [0, 0, 0] or s.prev_meas[:] != [0.1, 0.2, 0.3]:
        pytest.fail("gnc_rate_pid_reset does not set integ = 0 and prev_meas = omega0", pytrace=False)
    tau = D3()
    code = L.gnc_rate_pid_step(ctypes.byref(s), ctypes.byref(g), D3(0.1, 0, 0), D3(1, 1, 1), 0.004, tau)
    require("gnc_rate_pid_step", code)
    for omega, cmd, dt in [([NAN, 0, 0], [0, 0, 0], 0.004), ([0, 0, 0], [0, INF, 0], 0.004),
                           ([0, 0, 0], [0, 0, 0], 0.0), ([0, 0, 0], [0, 0, 0], -1.0),
                           ([0, 0, 0], [0, 0, 0], NAN)]:
        before = (s.integ[:], s.prev_meas[:])
        tau = D3(9, 9, 9)
        code = L.gnc_rate_pid_step(ctypes.byref(s), ctypes.byref(g), D3(*omega), D3(*cmd), dt, tau)
        if code != BAD:
            pytest.fail(f"omega {omega}, cmd {cmd}, dt {dt}: returned {code}, expected "
                        "GNC_ERR_BAD_INPUT", pytrace=False)
        if tau[:] != [0, 0, 0]:
            pytest.fail(f"omega {omega}, cmd {cmd}, dt {dt}: tau = {tau[:]}, expected zeros",
                        pytrace=False)
        if (s.integ[:], s.prev_meas[:]) != before:
            pytest.fail(f"omega {omega}, cmd {cmd}, dt {dt}: the state changed", pytrace=False)
    code = L.gnc_rate_pid_step(None, ctypes.byref(g), D3(), D3(), 0.004, D3())
    if code != BAD:
        pytest.fail("NULL state pointer: expected GNC_ERR_BAD_INPUT", pytrace=False)
    code = L.gnc_rate_pid_reset(ctypes.byref(s), D3(NAN, 0, 0))
    if code != BAD or s.integ[:] != [0, 0, 0] or s.prev_meas[:] != [0, 0, 0]:
        pytest.fail("gnc_rate_pid_reset with NaN: expected zeros and GNC_ERR_BAD_INPUT",
                    pytrace=False)


def test_determinism():
    """Same inputs give bit-identical outputs; two PID instances do not interact"""
    g = rand_pid_gains(RNG)
    om_a, cmd_a = pid_inputs(RNG, 300)
    om_b, cmd_b = pid_inputs(RNG, 300)
    first, _ = _pid_run(g, om_a, cmd_a)
    _pid_run(g, om_b, cmd_b)
    again, _ = _pid_run(g, om_a, cmd_a)
    if not np.array_equal(first, again):
        pytest.fail("rerunning the same PID sequence gives different bits (hidden state?)",
                    pytrace=False)
    L = lib()
    gc = pid_gains_c(g)
    s1, s2 = PidState(), PidState()
    L.gnc_rate_pid_reset(ctypes.byref(s1), D3(*om_a[0]))
    L.gnc_rate_pid_reset(ctypes.byref(s2), D3(*om_b[0]))
    tau = D3()
    inter = np.zeros((300, 3))
    for k in range(300):
        L.gnc_rate_pid_step(ctypes.byref(s1), ctypes.byref(gc), D3(*om_a[k]), D3(*cmd_a[k]), 0.004, tau)
        inter[k] = tau[:]
        L.gnc_rate_pid_step(ctypes.byref(s2), ctypes.byref(gc), D3(*om_b[k]), D3(*cmd_b[k]), 0.004, tau)
    if not np.array_equal(first, inter):
        pytest.fail("interleaving two PID instances changes the result (shared state)",
                    pytrace=False)
    gyro, accel = cf_inputs(RNG, 200)
    runs = []
    for _ in range(2):
        q = np.array([0, 0, 0, 1.0])
        for k in range(200):
            _, q = c_cf_step(q, gyro[k], accel[k], 0.004, 0.05)
        runs.append(q)
    if not np.array_equal(runs[0], runs[1]):
        pytest.fail("gnc_cf_step is not deterministic", pytrace=False)
