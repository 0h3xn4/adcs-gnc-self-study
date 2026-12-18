"""Module 7 pictures for the lesson notebooks ("See it" cells).

They use scipy and python-control as the engine, so they work before you
write any code. They show behaviour. Read the lesson, not this file: some
functions contain small simulations of things you implement yourself.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from scipy import signal
from scipy.integrate import solve_ivp

from gnclab.viz import slider


# ---------------------------------------------------------------- L1

def second_order_step(zeta=0.4, wn=2.0):
    """Step response of wn^2/(s^2 + 2 zeta wn s + wn^2) with its poles."""
    sys = signal.lti([wn ** 2], [1, 2 * zeta * wn, wn ** 2])
    t = np.linspace(0, 12 / max(zeta * wn, 0.2), 2000)
    t, y = signal.step(sys, T=t)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.5), gridspec_kw={"width_ratios": [2, 1]})
    ax[0].plot(t, y)
    ax[0].axhspan(0.98, 1.02, color="0.9")
    ax[0].axhline(1, color="0.5", lw=0.8)
    ax[0].set(xlabel="t (s)", ylabel="y", title=f"zeta = {zeta:.2f}, wn = {wn:.2f} rad/s (grey: 2 % band)")
    p = np.roots([1, 2 * zeta * wn, wn ** 2])
    ax[1].plot(p.real, p.imag, "x", ms=10, mew=2)
    ax[1].axvline(0, color="0.5", lw=0.8)
    ax[1].axhline(0, color="0.5", lw=0.8)
    r = 1.3 * wn
    ax[1].set(xlim=(-r, 0.3 * r), ylim=(-r, r), xlabel="Re", ylabel="Im", title="poles")
    ax[1].set_aspect("equal")
    plt.tight_layout()
    plt.show()


def second_order_explorer():
    """Sliders for zeta and wn."""
    from gnclab.viz import _live as interact
    interact(second_order_step,
             zeta=slider("damping ratio zeta (-)", min=0.05, max=1.5, step=0.05, value=0.4),
             wn=slider("natural frequency wn (rad/s)", min=0.5, max=10, step=0.5, value=2.0))


# ---------------------------------------------------------------- L2

def loop_plots(num, den, title="L(s)"):
    """Bode plot with margins and a Nyquist plot with the 1/Ms circle."""
    import control
    L = control.tf(num, den)
    gm, pm, wpc, wgc = control.margin(L)
    w = np.logspace(-2, 3, 3000)
    Lw = L(1j * w)
    S = 1 / (1 + Lw)
    Ms = np.abs(S).max()
    fig = plt.figure(figsize=(11, 4.2))
    a1 = fig.add_subplot(2, 2, 1)
    a2 = fig.add_subplot(2, 2, 3, sharex=a1)
    a3 = fig.add_subplot(1, 2, 2)
    a1.semilogx(w, 20 * np.log10(np.abs(Lw)))
    a1.axhline(0, color="0.5", lw=0.8)
    gm_text = (f"GM = {gm:.3g} ({20 * np.log10(gm):.1f} dB)" if np.isfinite(gm) and gm > 0
               else f"GM = {gm:.3g}")
    a1.set(ylabel="|L| (dB)", title=f"{title}: {gm_text}, PM = {pm:.1f} deg")
    a2.semilogx(w, np.degrees(np.unwrap(np.angle(Lw))))
    a2.axhline(-180, color="0.5", lw=0.8)
    a2.set(ylabel="phase (deg)", xlabel="w (rad/s)")
    for a in (a1, a2):
        if np.isfinite(wgc):
            a.axvline(wgc, color="tab:green", ls="--", lw=1.2, label="gain crossover")
        if np.isfinite(wpc):
            a.axvline(wpc, color="tab:red", ls=":", lw=1.6, label="phase crossover")
    if np.isfinite(wgc) or np.isfinite(wpc):
        a1.legend(fontsize=8, loc="lower left")
    a3.plot(Lw.real, Lw.imag, "tab:blue")
    a3.plot(Lw.real, -Lw.imag, "tab:blue", alpha=0.3)
    a3.plot(-1, 0, "r+", ms=12, mew=2)
    th = np.linspace(0, 2 * np.pi, 200)
    a3.plot(-1 + np.cos(th) / Ms, np.sin(th) / Ms, "r:", label=f"radius 1/Ms, Ms = {Ms:.2f}")
    a3.set(xlim=(-3, 1), ylim=(-2.5, 1.5), title="Nyquist (near -1)")
    a3.set_aspect("equal")
    a3.legend(loc="lower right")
    plt.tight_layout()
    plt.show()


def windup_demo(k_aw=5.0):
    """PI loop on 1/(s + 0.5) with |u| <= 1 (so y <= 2): without and with back-calculation."""
    kp, ki, umax = 2.0, 3.0, 1.0

    def run(kaw):
        def f(t, x):
            y, I = x
            r = 3.0 if t < 15 else 1.0
            e = r - y
            v = kp * e + I
            u = np.clip(v, -umax, umax)
            return [-0.5 * y + u, ki * e + kaw * (u - v)]
        return solve_ivp(f, (0, 40), [0, 0], max_step=0.01)

    fig, ax = plt.subplots(figsize=(8, 3.5))
    for kaw, lab in [(0.0, "no anti-windup"), (k_aw, f"back-calculation k_aw = {k_aw}")]:
        sol = run(kaw)
        ax.plot(sol.t, sol.y[0], label=lab)
    ax.step([0, 15, 40], [3, 1, 1], "k--", where="post", lw=1, label="setpoint")
    ax.set(xlabel="t (s)", ylabel="y", title="Saturated PI loop: setpoint 3 is out of reach, then 1")
    ax.legend()
    plt.show()


# ---------------------------------------------------------------- L4

def unwinding_demo(start_deg=300.0):
    """One-axis slew. The quaternion keeps the sign of its start value.

    Without sign(dq4) the law can take the long way round (unwinding).
    """
    J, Kp, Kd = 1.0, 1.0, 1.5

    def f(t, x, use_sign):
        phi, w = x
        dqv, dq4 = np.sin(phi / 2), np.cos(phi / 2)
        s = np.sign(dq4) if (use_sign and dq4 != 0) else 1.0
        return [w, (-Kp * s * dqv - Kd * w) / J]

    phi0 = np.radians(start_deg)
    fig, ax = plt.subplots(figsize=(8, 3.5))
    for use, lab in [(False, "tau = -Kp dq_v - Kd w"), (True, "tau = -Kp sign(dq4) dq_v - Kd w")]:
        sol = solve_ivp(f, (0, 25), [phi0, 0.0], args=(use,), max_step=0.02)
        ax.plot(sol.t, np.degrees(sol.y[0]), label=lab)
    ax.axhline(0, color="0.5", lw=0.8)
    ax.axhline(360, color="0.5", lw=0.8)
    ax.set(xlabel="t (s)", ylabel="rotation angle (deg)",
           title=f"Start at {start_deg:.0f} deg: 0 and 360 deg are the same attitude")
    ax.legend()
    plt.show()


# ---------------------------------------------------------------- L5

def cascade_steps(ratios=(2, 4, 8), J=0.01, tau_m=0.02, wc_inner=40.0):
    """Attitude step responses of a cascade for several bandwidth ratios.

    The gains are found numerically (python-control), not with your code.
    """
    import control
    from scipy.optimize import brentq
    s = control.tf("s")
    fig, ax = plt.subplots(figsize=(8, 3.5))
    for n in ratios:
        def Lin(kp):
            return (kp + 0.1 * wc_inner * kp / s) / (tau_m * s + 1) / (J * s)
        kp = brentq(lambda k: abs(Lin(k)(1j * wc_inner)) - 1, 1e-6, 1e3)
        Tin = control.feedback(Lin(kp), 1)
        wo = wc_inner / n
        ka = brentq(lambda k: abs((k * Tin / s)(1j * wo)) - 1, 1e-6, 1e4)
        T = control.feedback(ka * Tin / s, 1)
        t = np.linspace(0, 8 * n / wc_inner * 3, 2000)
        resp = control.step_response(T, t)
        _, pm, _, _ = control.margin(ka * Tin / s)
        ax.plot(resp.time, np.squeeze(resp.outputs), label=f"ratio {n}: outer PM = {pm:.0f} deg")
    ax.axhline(1, color="0.5", lw=0.8)
    ax.set(xlabel="t (s)", ylabel="theta / theta_ref",
           title=f"Cascade, inner crossover {wc_inner:.0f} rad/s")
    ax.legend()
    plt.show()
