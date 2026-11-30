"""Grader m07.L5 - Cascaded loops and allocation.  SPOILER WARNING: see graders/README.md."""

import control
import numpy as np
from scipy.optimize import linprog

from graders.m07._support import arr, fail, fmt, tf_eval, ws, reseed  # noqa: F401 (autouse fixture)

RNG = np.random.default_rng(705)
S_PTS = np.array([0.3j, 1.7j, 9j, 40j, -0.4 + 2j, 1.1 + 0.5j])


# ---- block diagram with python-control ---------------------------------------------------

def _ref_loops(J, tau_m, kp, ki, ka):
    s = control.tf("s")
    C_rate = kp + ki / s
    G_w = 1 / (tau_m * s + 1) / (J * s)
    L_in = C_rate * G_w
    T_in = control.feedback(L_in, 1)
    L_out = ka * T_in / s
    T_out = control.feedback(L_out, 1)
    return {"L_inner": L_in, "T_inner": T_in, "L_outer": L_out, "T_outer": T_out}


def _params(rng):
    return (rng.uniform(0.005, 0.05), rng.uniform(0.01, 0.05), rng.uniform(0.05, 0.5),
            rng.uniform(0.1, 2.0), rng.uniform(2, 10))


def _check_tfs(keys):
    for _ in range(10):
        p = _params(RNG)
        got = ws.cascade_tfs(*p)
        ref = _ref_loops(*p)
        for k in keys:
            if k not in got:
                fail(f"key {k!r} is missing")
            g = tf_eval(got[k], S_PTS)
            r = ref[k](S_PTS)
            if not np.allclose(g, r, rtol=1e-8, atol=1e-12):
                hint = ""
                if k.startswith("T") and np.allclose(g, 1 / (1 + ref[k.replace("T", "L")](S_PTS)), rtol=1e-6):
                    hint = "  That is the sensitivity 1/(1+L), not L/(1+L)."
                fail(f"{k} is wrong for J={p[0]:.4f}, tau_m={p[1]:.3f}, kp={p[2]:.3f}, ki={p[3]:.3f}, "
                     f"k_att={p[4]:.2f}.{hint}")


def test_cascade_inner():
    """cascade_tfs: inner open loop and inner closed loop"""
    _check_tfs(["L_inner", "T_inner"])


def test_cascade_outer():
    """cascade_tfs: outer open loop and outer closed loop (rate loop closed)"""
    _check_tfs(["L_outer", "T_outer"])


def test_tune_cascade_inner():
    """tune_cascade: inner crossover at wc_inner and ki = ki_ratio wc kp"""
    for _ in range(10):
        J, tau_m = RNG.uniform(0.005, 0.05), RNG.uniform(0.01, 0.04)
        wc, ratio, kir = RNG.uniform(15, 40), RNG.uniform(3, 8), RNG.uniform(0.05, 0.3)
        kp, ki, ka = (float(v) for v in ws.tune_cascade(J, tau_m, wc, ratio, kir))
        if abs(ki - kir * wc * kp) > 1e-9 * abs(ki):
            fail(f"ki_rate = {ki:.5g}, but ki_ratio * wc_inner * kp_rate = {kir * wc * kp:.5g}")
        L = _ref_loops(J, tau_m, kp, ki, ka)["L_inner"]
        mag = abs(L(1j * wc))
        _, _, _, wgc = control.margin(L)
        if abs(mag - 1) > 1e-6 or abs(wgc - wc) > 1e-5 * wc:
            hint = ""
            kp0 = J * wc
            if abs(kp - kp0) < 1e-9:
                hint = "  The actuator lag and the integral term also change |L| at wc."
            fail(f"|L_inner(j wc)| = {mag:.6f} (wc = {wc:.2f}); crossover is at {wgc:.4f} rad/s.{hint}")


def test_tune_cascade_outer():
    """tune_cascade: outer crossover at wc_inner / ratio"""
    for _ in range(10):
        J, tau_m = RNG.uniform(0.005, 0.05), RNG.uniform(0.01, 0.04)
        wc, ratio = RNG.uniform(15, 40), RNG.uniform(3, 8)
        kp, ki, ka = (float(v) for v in ws.tune_cascade(J, tau_m, wc, ratio))
        L = _ref_loops(J, tau_m, kp, ki, ka)["L_outer"]
        wo = wc / ratio
        mag = abs(L(1j * wo))
        _, _, _, wgc = control.margin(L)
        if abs(mag - 1) > 1e-6 or abs(wgc - wo) > 1e-5 * wo:
            hint = ""
            if abs(ka - wo) < 1e-9 * wo:
                hint = "  k_att = w_outer assumes a perfect inner loop (T_inner = 1)."
            fail(f"|L_outer(j wc/ratio)| = {mag:.6f}; outer crossover at {wgc:.4f}, expected {wo:.4f} rad/s.{hint}")


# ---- mixer ---------------------------------------------------------------------------------

def _ref_mixer(l, k):
    d = l / np.sqrt(2)
    pos = np.array([[d, d, 0], [-d, -d, 0], [d, -d, 0], [-d, d, 0]])
    spin_ccw = np.array([True, True, False, False])
    M = np.zeros((4, 4))
    for i in range(4):
        F = np.array([0.0, 0.0, -1.0])                 # unit thrust, up = -z (FRD)
        # rotor spin vector: CCW seen from above points up (-z); reaction torque opposes the spin
        spin = np.array([0, 0, -1.0]) if spin_ccw[i] else np.array([0, 0, 1.0])
        M[0, i] = 1.0
        M[1:, i] = np.cross(pos[i], F) - k * spin
    return M


def test_mixer_matrix():
    """mixer_matrix matches r x F of each rotor plus its reaction torque"""
    for l, k in [(0.125, 0.016), (0.2, 0.01), (0.09, 0.02)]:
        got = arr(ws.mixer_matrix(l, k), (4, 4), "M")
        ref = _ref_mixer(l, k)
        if not np.allclose(got, ref, atol=1e-12):
            hint = ""
            if np.allclose(got[3], -ref[3]):
                hint = "  Yaw row sign: a counter-clockwise rotor pushes the body clockwise (seen from above)."
            elif np.allclose(got[1:3], -ref[1:3]):
                hint = "  Roll/pitch signs flipped: thrust points along -z in FRD."
            elif np.allclose(np.abs(got[1:3]), l / 4) or np.allclose(np.abs(got[1:3]), l):
                hint = "  Check the moment arm of a rotor on a diagonal."
            elif np.allclose(got[[0, 2, 1, 3]], ref):
                hint = "  Roll and pitch rows are swapped."
            fail(f"arm {l} m, k_yaw {k} m: M =\n{fmt(got)}\nexpected\n{fmt(ref)}.{hint}")


# ---- allocation ---------------------------------------------------------------------------------

L_ARM, K_YAW, T_MIN, T_MAX = 0.125, 0.016, 0.3, 6.0


def _alloc(T, tau):
    return arr(ws.allocate(T, np.asarray(tau, float), L_ARM, K_YAW, T_MIN, T_MAX), (4,), "thrusts")


def _max_scale(fixed, var):
    """Largest s in [0, 1] with Minv (fixed + s var) inside the box (linprog)."""
    Mi = np.linalg.inv(_ref_mixer(L_ARM, K_YAW))
    a, b = Mi @ fixed, Mi @ var
    A_ub = np.r_[b, -b].reshape(-1, 1)
    b_ub = np.r_[T_MAX - a, a - T_MIN]
    res = linprog(c=[-1.0], A_ub=A_ub, b_ub=b_ub, bounds=[(0, 1)])
    return res.x[0] if res.success else None


def _fits(cmd):
    th = np.linalg.solve(_ref_mixer(L_ARM, K_YAW), cmd)
    return th.min() >= T_MIN and th.max() <= T_MAX


def _achieved(th):
    return _ref_mixer(L_ARM, K_YAW) @ th


def test_allocate_exact_when_feasible():
    """allocate returns the exact solution when no motor saturates"""
    Mi = np.linalg.inv(_ref_mixer(L_ARM, K_YAW))
    for _ in range(100):
        T = RNG.uniform(6, 18)
        tau = RNG.normal(size=3) * [0.1, 0.1, 0.02]
        exact = Mi @ np.r_[T, tau]
        if exact.min() < T_MIN or exact.max() > T_MAX:
            continue
        got = _alloc(T, tau)
        if not np.allclose(got, exact, atol=1e-10):
            fail(f"T = {T:.2f}, tau = {fmt(tau)}: got {fmt(got)}, expected {fmt(exact)}")


def test_allocate_limits():
    """allocate keeps every thrust inside [t_min, t_max], also for absurd commands"""
    for _ in range(300):
        T = RNG.uniform(-5, 40)
        tau = RNG.normal(size=3) * [0.6, 0.6, 0.3]
        got = _alloc(T, tau)
        if got.min() < T_MIN - 1e-9 or got.max() > T_MAX + 1e-9:
            fail(f"T = {T:.2f}, tau = {fmt(tau)}: thrusts {fmt(got)} leave [{T_MIN}, {T_MAX}]")


def test_allocate_yaw_priority():
    """allocate gives up yaw first, keeps T and roll/pitch exact, and uses the largest feasible yaw"""
    n = 0
    while n < 60:
        T = RNG.uniform(8, 16)
        tau = np.r_[RNG.normal(size=2) * 0.12, RNG.choice([-1, 1]) * RNG.uniform(0.05, 0.2)]
        full_ok = _fits(np.r_[T, tau])
        alpha = _max_scale(np.r_[T, tau[0], tau[1], 0], np.r_[0, 0, 0, tau[2]])
        if full_ok or alpha is None:
            continue
        n += 1
        got = _achieved(_alloc(T, tau))
        if not np.allclose(got[:3], np.r_[T, tau[:2]], atol=1e-9):
            fail(f"T = {T:.2f}, tau = {fmt(tau)}: yaw saturates, but T, tau_x, tau_y were not kept "
                 f"(achieved {fmt(got)})")
        a_got = got[3] / tau[2]
        if abs(a_got - alpha) > 1e-6:
            hint = "  Yaw torque has the wrong sign." if a_got < 0 else ""
            fail(f"T = {T:.2f}, tau = {fmt(tau)}: yaw scaled by {a_got:.6f}, the largest feasible "
                 f"factor is {alpha:.6f}.{hint}")


def test_allocate_roll_pitch_scaling():
    """allocate scales roll/pitch together (largest feasible factor) when even zero yaw does not fit"""
    n = 0
    while n < 60:
        T = RNG.uniform(3, 22)
        tau = np.r_[RNG.normal(size=2) * 1.0, RNG.normal() * 0.1]
        if _fits(np.r_[T, tau]) or _fits(np.r_[T, tau[0], tau[1], 0]):
            continue
        beta = _max_scale(np.r_[T, 0, 0, 0], np.r_[0, tau[0], tau[1], 0])
        n += 1
        got = _achieved(_alloc(T, tau))
        if abs(got[0] - T) > 1e-9 or abs(got[3]) > 1e-9:
            fail(f"T = {T:.2f}, tau = {fmt(tau)}: expected thrust kept and yaw set to 0; achieved {fmt(got)}")
        b = got[1:3] / tau[:2]
        if abs(b[0] - b[1]) > 1e-8:
            fail(f"T = {T:.2f}, tau = {fmt(tau)}: roll and pitch scaled by different factors {fmt(b)}")
        if abs(b[0] - beta) > 1e-6:
            fail(f"T = {T:.2f}, tau = {fmt(tau)}: roll/pitch scaled by {b[0]:.6f}, the largest feasible "
                 f"factor is {beta:.6f}")


def test_allocate_thrust_clip():
    """allocate clips the total thrust to [4 t_min, 4 t_max]"""
    for T, exp in [(100.0, 4 * T_MAX), (-3.0, 4 * T_MIN)]:
        got = _achieved(_alloc(T, np.zeros(3)))
        if abs(got[0] - exp) > 1e-9:
            fail(f"T = {T}: achieved thrust {got[0]:.3f}, expected {exp:.3f}")
