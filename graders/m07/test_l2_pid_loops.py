"""Grader m07.L2 - PID and loop shaping.  SPOILER WARNING: see graders/README.md."""

import control
import numpy as np
import pytest
from scipy.optimize import minimize_scalar

from graders.m07._support import arr, fail, fmt, ws, reseed  # noqa: F401 (autouse fixture)

RNG = np.random.default_rng(702)


# ---- PID -------------------------------------------------------------------------

def _pid_tf(kp, ki, kd, tau, dt):
    """u/y for r = 0, from the continuous design with forward Euler (I) and
    backward Euler (D), built with python-control."""
    z = control.tf([1, 0], [1], dt)
    return -(kp + ki * dt / (z - 1) + kd * (z - 1) / ((tau + dt) * z - tau))


def _run(pid, rs, ys):
    return np.array([float(pid.update(float(r), float(y))) for r, y in zip(rs, ys)])


@pytest.mark.parametrize("aw", ["k_aw=None", "k_aw=2"])
def test_pid_linear_part(aw):
    """PID without saturation equals the discretised PID transfer function"""
    k_aw = None if aw == "k_aw=None" else 2.0
    for _ in range(5):
        kp, ki, kd = RNG.uniform(0.5, 3), RNG.uniform(0.1, 2), RNG.uniform(0.05, 0.5)
        tau, dt = RNG.uniform(0.01, 0.1), RNG.choice([0.002, 0.01, 0.02])
        n = 400
        y = np.r_[0.0, np.cumsum(RNG.normal(scale=0.05, size=n - 1))]
        pid = ws.PID(kp, ki, kd, tau, dt, k_aw=k_aw)
        got = _run(pid, np.zeros(n), y)
        resp = control.forced_response(_pid_tf(kp, ki, kd, tau, dt), T=np.arange(n) * dt, U=y)
        expected = np.squeeze(resp.outputs)
        err = np.abs(got - expected).max()
        if err > 1e-9 * max(1, np.abs(expected).max()):
            k = int(np.argmax(np.abs(got - expected)))
            fail(f"kp={kp:.2f}, ki={ki:.2f}, kd={kd:.2f}, tau_d={tau:.3f}, dt={dt}: "
                 f"u[{k}] = {got[k]:.6f}, expected {expected[k]:.6f}. "
                 "Check the order of the integral update and the derivative filter recursion.")


def test_pid_setpoint_step():
    """PID: no derivative kick at a setpoint step; P and I act on e = r - y"""
    kp, ki, kd, tau, dt = 2.0, 1.5, 0.4, 0.05, 0.01
    pid = ws.PID(kp, ki, kd, tau, dt)
    n, k0 = 60, 10
    r = np.where(np.arange(n) >= k0, 1.0, 0.0)
    got = _run(pid, r, np.zeros(n))
    expected = kp * r + ki * dt * np.r_[0.0, np.cumsum(r)[:-1]]
    if not np.allclose(got, expected, atol=1e-12):
        hint = ""
        jump = got[k0] - expected[k0]
        if abs(jump - kd / (tau + dt)) < 1e-9 or abs(jump - kd / tau) < 1e-9 or abs(jump - kd / dt) < 1e-9:
            hint = "  The derivative acts on the setpoint (derivative kick)."
        elif abs(got[k0] - kp - ki * dt) < 1e-9:
            hint = "  The output at step k must use I_k, before the update."
        fail(f"r steps 0 -> 1 at k = {k0}, y = 0: u[{k0}:{k0 + 3}] = {fmt(got[k0:k0 + 3])}, "
             f"expected {fmt(expected[k0:k0 + 3])}.{hint}")


def test_pid_back_calculation():
    """PID with saturation: output inside the limits and back-calculation as specified"""
    kp, ki, kd, tau, dt, kaw = 1.2, 2.0, 0.1, 0.03, 0.01, 4.0
    lo, hi = -0.5, 0.8
    pid = ws.PID(kp, ki, kd, tau, dt, u_min=lo, u_max=hi, k_aw=kaw)
    n = 800
    rs = np.where(np.arange(n) < 400, 1.0, -0.6)
    ys = np.r_[0.0, np.cumsum(RNG.normal(scale=0.01, size=n - 1))]
    got = _run(pid, rs, ys)
    I = D = 0.0
    yp = ys[0]
    exp = []
    for r, y in zip(rs, ys):
        e = r - y
        D = (tau * D - kd * (y - yp)) / (tau + dt)
        yp = y
        v = kp * e + I + D
        u = min(max(v, lo), hi)
        I += dt * (ki * e + kaw * (u - v))
        exp.append(u)
    exp = np.array(exp)
    if got.max() > hi + 1e-12 or got.min() < lo - 1e-12:
        fail(f"output range [{got.min():.3f}, {got.max():.3f}] exceeds [{lo}, {hi}]")
    if not np.allclose(got, exp, atol=1e-9):
        k = int(np.argmax(np.abs(got - exp)))
        fail(f"u[{k}] = {got[k]:.5f}, expected {exp[k]:.5f} (back-calculation with k_aw = {kaw})")


@pytest.mark.parametrize("aw", ["back-calculation", "clamping"])
def test_pid_no_windup(aw):
    """PID leaves saturation quickly after a long saturated phase (anti-windup)"""
    k_aw = 5.0 if aw == "back-calculation" else None
    pid = ws.PID(1.0, 2.0, 0.0, 0.05, 0.01, u_min=-0.5, u_max=0.5, k_aw=k_aw)
    _run(pid, np.ones(2000), np.zeros(2000))          # 20 s with e = +1, output saturated
    u = _run(pid, np.zeros(100), np.ones(100))       # error flips to e = -1
    k = np.nonzero(u < 0.5 - 1e-9)[0]
    if k.size == 0 or k[0] > 10:
        when = "not within 1 s" if k.size == 0 else f"only after {k[0]} samples"
        fail(f"{aw}: after the error changes sign, the output leaves the upper limit {when} "
             "(limit: 10 samples). The integrator winds up.")


def test_pid_reset():
    """PID.reset() restores the initial state"""
    pid = ws.PID(1.0, 1.0, 0.2, 0.05, 0.01, u_min=-1, u_max=1, k_aw=1.0)
    rs, ys = np.ones(200), RNG.normal(scale=0.2, size=200)
    a = _run(pid, rs, ys)
    pid.reset()
    b = _run(pid, rs, ys)
    if not np.allclose(a, b, atol=1e-14):
        fail("the second run after reset() differs from the first run")


# ---- margins ---------------------------------------------------------------------------

def _loops():
    s = control.tf("s")
    return [
        ("4/(s(s+1)(s+2))", 4 / (s * (s + 1) * (s + 2))),
        ("1/(s(s+1))", 1 / (s * (s + 1))),
        ("50/((s+1)(s+2)(s+5))", 50 / ((s + 1) * (s + 2) * (s + 5))),
        ("20/(s(s+1)(s+2)) (unstable loop)", 20 / (s * (s + 1) * (s + 2))),
        ("0.5/(s+1) (|L| < 1)", 0.5 / (s + 1)),
        ("lead: 30(0.5s+1)/(s(0.05s+1)(s+3))", 30 * (0.5 * s + 1) / (s * (0.05 * s + 1) * (s + 3))),
        ("PI + plant: 2(s+0.5)/(s^2 (0.1s+1))", 2 * (s + 0.5) / (s ** 2 * (0.1 * s + 1))),
    ]


def _num_den(sys):
    return np.asarray(sys.num[0][0], float), np.asarray(sys.den[0][0], float)


def _close(a, b, rtol):
    if np.isinf(b):
        return np.isinf(a) and a > 0
    if np.isnan(b):
        return np.isnan(a)
    return abs(a - b) <= rtol * max(1.0, abs(b))


def test_loop_margins():
    """loop_margins matches control.margin (gain margin as a factor)"""
    for name, sys in _loops():
        num, den = _num_den(sys)
        got = ws.loop_margins(num, den)
        if len(got) != 4:
            fail("loop_margins must return 4 values")
        gm, pm, wpc, wgc = (float(v) for v in got)
        rgm, rpm, rwpc, rwgc = (float(v) for v in control.margin(sys))
        if not _close(gm, rgm, 1e-4):
            hint = ""
            if np.isfinite(rgm) and abs(gm - 20 * np.log10(rgm)) < 1e-3:
                hint = "  It looks like dB; return the factor."
            elif np.isfinite(rgm) and abs(gm - 1 / rgm) < 1e-3 * max(1, 1 / rgm):
                hint = "  It looks like |L| at the phase crossover, not its inverse."
            fail(f"{name}: gm = {gm:.5g}, expected {rgm:.5g}.{hint}")
        if not _close(pm, rpm, 1e-4):
            hint = "  It looks like radians." if abs(pm - np.radians(rpm)) < 1e-4 else ""
            fail(f"{name}: pm = {pm:.5g} deg, expected {rpm:.5g} deg.{hint}")
        if not _close(wpc, rwpc, 1e-4):
            fail(f"{name}: phase crossover {wpc:.5g} rad/s, expected {rwpc:.5g}")
        if not _close(wgc, rwgc, 1e-4):
            fail(f"{name}: gain crossover {wgc:.5g} rad/s, expected {rwgc:.5g}")


def _ref_ms(sys):
    w = np.logspace(-3, 3, 30001)
    S = np.abs(1 / (1 + sys(1j * w)))
    i = int(np.argmax(S))
    res = minimize_scalar(lambda lw: -abs(1 / (1 + sys(1j * 10 ** lw))),
                          bounds=(np.log10(w[i - 1]), np.log10(w[i + 1])), method="bounded",
                          options={"xatol": 1e-12})
    return -res.fun, 10 ** res.x


def test_sensitivity_peak():
    """sensitivity_peak finds max |1/(1+L)| and its frequency"""
    for name, sys in _loops():
        if "unstable" in name or "|L| < 1" in name:
            continue
        num, den = _num_den(sys)
        Ms, wp = (float(v) for v in ws.sensitivity_peak(num, den))
        rMs, rwp = _ref_ms(sys)
        if abs(Ms - rMs) > 1e-4 * rMs:
            w = np.logspace(-3, 3, 30001)
            Mt = np.max(np.abs(sys(1j * w) / (1 + sys(1j * w))))
            hint = "  That is the peak of L/(1+L), the complementary sensitivity." if abs(Ms - Mt) < 1e-3 * Mt else ""
            fail(f"{name}: Ms = {Ms:.5f}, expected {rMs:.5f}.{hint}")
        if abs(wp - rwp) > 1e-2 * rwp:
            fail(f"{name}: peak at {wp:.4f} rad/s, expected {rwp:.4f} rad/s")


# ---- discretisation -----------------------------------------------------------------------

def _rand_ss(rng, n, m=1, p=1):
    A = rng.normal(size=(n, n)) - 1.5 * np.eye(n)
    return A, rng.normal(size=(n, m)), rng.normal(size=(p, n)), rng.normal(size=(p, m))


def test_discretize_zoh():
    """discretize(..., "zoh") matches control.c2d"""
    for n, m in [(1, 1), (2, 1), (3, 2), (4, 1)]:
        A, B, C, D = _rand_ss(RNG, n, m)
        dt = float(RNG.choice([0.01, 0.1, 0.5]))
        got = [arr(x, name=nm) for x, nm in zip(ws.discretize(A, B, C, D, dt, "zoh"), ["Ad", "Bd", "Cd", "Dd"])]
        ref = control.c2d(control.ss(A, B, C, D), dt, "zoh")
        for g, r, nm in zip(got, [ref.A, ref.B, ref.C, ref.D], ["Ad", "Bd", "Cd", "Dd"]):
            if g.shape != r.shape:
                fail(f"{nm} has shape {g.shape}, expected {r.shape}")
            if not np.allclose(g, r, atol=1e-10):
                hint = ""
                if nm == "Bd" and np.allclose(g, B * dt, atol=1e-10):
                    hint = "  Bd = B dt is only a first-order approximation."
                elif nm == "Ad" and np.allclose(g, np.eye(n) + A * dt, atol=1e-10):
                    hint = "  Ad = I + A dt is only a first-order approximation."
                fail(f"n = {n}, dt = {dt}: {nm} is wrong.{hint}")


def test_discretize_tustin():
    """discretize(..., "tustin") has the bilinear frequency response"""
    for n in [1, 2, 3]:
        A, B, C, D = _rand_ss(RNG, n)
        dt = float(RNG.choice([0.05, 0.2]))
        Ad, Bd, Cd, Dd = (np.atleast_2d(arr(x)) for x in ws.discretize(A, B, C, D, dt, "tustin"))
        ref = control.c2d(control.ss(A, B, C, D), dt, "tustin")
        for w in [0.1, 1.0, 5.0, 0.9 * np.pi / dt]:
            z = np.exp(1j * w * dt)
            Hd = (Cd @ np.linalg.solve(z * np.eye(Ad.shape[0]) - Ad, Bd) + Dd)[0, 0]
            # Tustin maps z = e^{j w dt} to s = j (2/dt) tan(w dt / 2)
            wc = 2 / dt * np.tan(w * dt / 2)
            Hc = (C @ np.linalg.solve(1j * wc * np.eye(n) - A, B) + D)[0, 0]
            Href = ref(z)
            if abs(Hd - Hc) > 1e-8 * max(1, abs(Hc)) or abs(Hd - Href) > 1e-8 * max(1, abs(Href)):
                hint = ""
                Hzoh = control.c2d(control.ss(A, B, C, D), dt, "zoh")(z)
                if abs(Hd - Hzoh) < 1e-8 * max(1, abs(Hzoh)):
                    hint = "  That is the zero-order-hold result."
                fail(f"n = {n}, dt = {dt}: H(e^(j w dt)) at w = {w:.2f} is {Hd:.5f}, expected {Hc:.5f}.{hint}")


def test_discretize_rejects_unknown_method():
    """discretize raises ValueError for an unknown method"""
    A, B, C, D = _rand_ss(RNG, 2)
    try:
        ws.discretize(A, B, C, D, 0.1, "euler")
    except ValueError:
        return
    fail('no ValueError for method "euler"')
