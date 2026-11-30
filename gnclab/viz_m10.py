"""Module 10 "See it" pictures. Built on numpy/scipy, not on your workspace code.

They show behaviour, not implementations.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from scipy.integrate import solve_ivp


def open_loop_hover(tilt_deg=1.0, t_end=3.0):
    """A quadrotor at exact hover thrust, released with a small roll error.

    Rigid-body model in NED/FRD (DCM state), all rotors at m g / 4. The
    vehicle does not rotate back: it slides sideways and sinks."""
    m, g = 0.65, 9.81
    phi = np.radians(tilt_deg)
    A0 = np.array([[1, 0, 0], [0, np.cos(phi), np.sin(phi)], [0, -np.sin(phi), np.cos(phi)]])
    T = m * g

    def rhs(t, y):
        A = y[6:15].reshape(3, 3)
        vdot = g * np.array([0, 0, 1.0]) + A.T @ np.array([0, 0, -T]) / m
        return np.concatenate([y[3:6], vdot, np.zeros(9)])   # no torque: attitude stays
    y0 = np.concatenate([np.zeros(6), A0.ravel()])
    sol = solve_ivp(rhs, (0, t_end), y0, max_step=0.01)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
    ax[0].plot(sol.t, sol.y[1], label="east y (m)")
    ax[0].plot(sol.t, -sol.y[2], label="altitude change -z (m)")
    ax[0].set(title=f"open loop, {tilt_deg:g} deg roll, hover thrust", xlabel="t (s)")
    ax[0].legend()
    ax[1].plot(sol.y[1], -sol.y[2])
    ax[1].set(title="path in the east-up plane", xlabel="east (m)", ylabel="altitude change (m)")
    plt.tight_layout()
    plt.show()


def complementary_filter_bode(k=0.003, rate=250.0):
    """Frequency response of the linearised complementary filter (one tilt axis).

    Per step: e_est+ = (1 - k)(e_est + w dt) + k e_acc. The tilt estimate is a
    high-pass of the gyro path plus a low-pass of the accelerometer path; the
    two add to 1 (hence 'complementary')."""
    dt = 1 / rate
    f = np.logspace(-3, np.log10(rate / 2), 400)
    z = np.exp(1j * 2 * np.pi * f * dt)
    low = k / (1 - (1 - k) / z)                 # accel -> estimate
    high = 1 - low                              # gyro (integrated) -> estimate
    fc = -np.log(1 - k) / dt / (2 * np.pi)
    plt.figure(figsize=(7, 3.5))
    plt.loglog(f, np.abs(low), label="accelerometer path (low-pass)")
    plt.loglog(f, np.abs(high), label="gyro path (high-pass)")
    plt.axvline(fc, color="0.5", ls="--", label=f"crossover {fc:.3f} Hz")
    plt.ylim(1e-3, 2)
    plt.xlabel("frequency (Hz)")
    plt.ylabel("gain")
    plt.title(f"complementary filter, k = {k}, {rate:.0f} Hz")
    plt.legend()
    plt.show()


def pass_count_spread(p_true=0.97, ns=(30, 100, 300)):
    """How much the observed pass fraction of a Monte Carlo campaign scatters."""
    plt.figure(figsize=(8, 3.5))
    for n in ns:
        k = np.arange(0, n + 1)
        plt.plot(k / n, stats.binom.pmf(k, n, p_true) * n, "o-", ms=3, label=f"n = {n}")
    plt.axvline(p_true, color="k", ls="--", label=f"true p = {p_true}")
    plt.xlim(max(0, p_true - 0.15), 1.0)
    plt.xlabel("observed pass fraction k/n")
    plt.ylabel("probability density")
    plt.title("the same vehicle, different campaign sizes")
    plt.legend()
    plt.show()
