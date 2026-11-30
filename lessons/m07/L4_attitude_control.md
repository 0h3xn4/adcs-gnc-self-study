# M07 · L4 — Attitude control

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m07.L4`

**After this lesson you can:**

1. Write the quaternion PD law with the M&C convention and choose its gains.
2. Explain unwinding and prevent it with sign(dq4) and hysteresis.
3. Simulate the closed loop with a rigid body, gyroscopic compensation and torque limits.

---

## Read

### The plant

Module 1 gave the kinematics, Module 2 the dynamics:

$$ \dot q = \tfrac12\begin{bmatrix}\boldsymbol\omega\\0\end{bmatrix}\otimes q, \qquad J\dot{\boldsymbol\omega} = -\boldsymbol\omega\times(J\boldsymbol\omega) + \boldsymbol\tau . $$

$q$ is scalar-last, $\otimes$ is the M&C product, $\boldsymbol\omega$ is
the body rate in body axes. The torque $\boldsymbol\tau$ is the control.
Reaction wheels, thrusters and quadrotor motors all end up as a body
torque.

### The error and the PD law

The task here is **regulation**: bring the body to a fixed attitude
$q_{ref}$ and to rest. The error quaternion is

$$ \delta q = q\otimes q_{ref}^{-1}, \qquad \delta q \approx \begin{bmatrix}\delta\boldsymbol\theta/2\\ 1\end{bmatrix}\ \text{for small errors.} $$

The classic quaternion PD law is

$$ \boldsymbol\tau = -K_p\,\mathrm{sign}(\delta q_4)\,\delta\mathbf q_v \;-\; K_d\,\boldsymbol\omega . $$

$K_p$ (N m) and $K_d$ (N m s) are positive scalars or positive definite
matrices. The vector part $\delta\mathbf q_v = \mathbf e\sin(\phi/2)$
points along the error axis. Its size grows with the error angle up to
180°.

**Small errors, one axis.** With $\delta q_v \approx \delta\theta/2$ and
$\dot{\delta\theta} \approx \omega$, each axis of a diagonal $J$ becomes a
second-order system. Note the factor 1/2. Find the natural frequency and
the damping ratio (D6). Forget the 1/2 and your design is off by a factor
$\sqrt2$ in frequency.

**Large errors.** A Lyapunov function proves global convergence. Take

$$ V = \tfrac12\boldsymbol\omega^TJ\boldsymbol\omega + 2k_p\left(1 - s\,\delta q_4\right), \qquad s = \mathrm{sign}(\delta q_4), $$

with scalar $K_p = k_p$. Use $\dot{\delta q_4} = -\tfrac12\boldsymbol\omega\cdot\delta\mathbf q_v$
(Module 1, D6) and show yourself that
$\dot V = -\boldsymbol\omega^TK_d\boldsymbol\omega \le 0$. Note what
happens to the gyroscopic term in $\dot V$.

### Unwinding

$q$ and $-q$ are the same attitude. Without the sign, the law
$-K_p\,\delta\mathbf q_v$ has two "different" targets: $\delta q_4 = +1$
(stable) and $\delta q_4 = -1$ (unstable), although both are the same
attitude. If the estimate arrives with $\delta q_4 < 0$, the body
rotates the long way round, up to almost 360°, before it stops. This is
**unwinding**. The factor $\mathrm{sign}(\delta q_4)$ always picks the
short rotation.

The sign has a price. At $\delta q_4 = 0$ (exactly 180° error) it jumps.
With sensor noise near 180°, the torque can switch back and forth
(chattering). This is not a tuning problem. Bhat and Bernstein (2000)
showed that no continuous state feedback can globally stabilise an
attitude: every continuous law either unwinds or has extra equilibria.
A discontinuity is needed, so make it robust.

**Hysteresis** (a hybrid controller) does that. Keep a memory state
$h\in\{-1,+1\}$ and use $h$ instead of $\mathrm{sign}(\delta q_4)$:

$$ h^+ = \begin{cases} h & \text{if } h\,\delta q_4 \ge -\delta\\ \mathrm{sign}(\delta q_4) & \text{otherwise} \end{cases} \qquad 0<\delta<1 . $$

Noise smaller than $\delta$ can no longer flip $h$. The price: inside the
band the controller may take the longer way by a small amount.

### The gyroscopic term

$\boldsymbol\omega\times(J\boldsymbol\omega)$ couples the axes. For
regulation the term does no work ($\boldsymbol\omega^T(\boldsymbol\omega\times J\boldsymbol\omega) = 0$),
so the PD law converges without it. But it distorts the response at high
rates: the axes no longer behave like your three second-order designs.
For fast slews, spinning bodies, and tracking a moving reference, add it
as a feedforward:

$$ \boldsymbol\tau = \boldsymbol\omega\times(J\boldsymbol\omega) - K_p s\,\delta\mathbf q_v - K_d\boldsymbol\omega . $$

The cancellation is only as good as your knowledge of $J$.

### Torque saturation

Real actuators have limits. A 150° error with a stiff $K_p$ asks for far
more torque than a wheel can give. Two ways to saturate:

* **Per-axis clipping**: simple, but it changes the torque direction. In a
  large slew the body then moves along a curved, longer path.
* **Vector scaling**: scale the whole vector down to $|\boldsymbol\tau| \le \tau_{max}$.
  The direction stays the same.

Saturation breaks the Lyapunov argument above. Rate limits in a cascade
(Lesson 5) or a planned slew profile are the cleaner solutions. Always
check large slews in a nonlinear simulation with the real limits.

### Simulating a sampled controller

Flight code calls the controller at a fixed rate. Between two calls the
torque stays constant (zero-order hold). Simulate it the same way: call
the controller at $t_k$, hold $\boldsymbol\tau_k$, integrate the rigid body
over $[t_k, t_k + \Delta t]$ with RK4, normalise $q$. You may reuse your
Module 1 functions (`quat_mult`, `rk4_step`).

---

## See it

One axis, start at 300°. Without the sign the body turns back 300° to
0°. With it, it takes the 60° short way to 360°, which is the same
attitude as 0°:

```python
%matplotlib inline
from gnclab.viz_m07 import unwinding_demo
unwinding_demo(300.0)
```

---

## Do it

Implement the **Lesson 4** functions: `quat_pd_torque`,
`hysteresis_sign`, `saturate_torque`, `simulate_attitude`.

```python
from gnclab import check
check("m07.L4")
```

## See it — with your own code

A 150° slew of a small satellite with a 0.05 N m torque limit, with and
without gyroscopic compensation. Pick $K_p$ and $K_d$ from D6 for
$\omega_n = 0.1$ rad/s and $\zeta = 0.9$, then compare.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m07_control as ctl

J = np.diag([10.0, 12.0, 8.0])
q_ref = np.array([0.0, 0.0, 0.0, 1.0])
e = np.array([1.0, -2.0, 0.5]) / np.linalg.norm([1.0, -2.0, 0.5])
q0 = np.r_[e * np.sin(np.radians(75)), np.cos(np.radians(75))]
Kp, Kd = 0.5, 1.0          # placeholders: replace with your D6 values (use J = 10)

def make_ctrl(J_ff):
    def ctrl(t, q, w):
        return ctl.saturate_torque(ctl.quat_pd_torque(q, q_ref, w, Kp, Kd, J=J_ff), 0.05)
    return ctrl

for J_ff, lab in [(None, "PD"), (J, "PD + gyro")]:
    t, q, w, tau = ctl.simulate_attitude(J, q0, np.array([0.0, 0.0, 0.05]), make_ctrl(J_ff), 300.0, 0.1)
    angle = 2 * np.degrees(np.arctan2(np.linalg.norm(q[:, :3], axis=1), np.abs(q[:, 3])))
    plt.plot(t, angle, label=lab)
plt.xlabel("t (s)"); plt.ylabel("error angle (deg)"); plt.legend(); plt.show()
```

---

## Derive it (paper first)

**D6.** One axis, small errors, $\tau = -K_p\,\delta q_v - K_d\,\omega$.
Give the damping ratio $\zeta$ in terms of `J`, `Kp`, `Kd`.

```python
from gnclab import derive
derive("m07.D6", "...")   # symbols: J, Kp, Kd
```

---

## Drill it

`gnclab drill m07.L4` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Your satellite sometimes turns 350° instead of 10°. Name the cause and
   two fixes.
2. Why is the gyroscopic term not needed for convergence in regulation,
   yet useful in practice?
3. Why does per-axis torque clipping lengthen a large slew?

## Go deeper (optional)

* Markley & Crassidis, "Fundamentals of Spacecraft Attitude Determination
  and Control": the chapter on attitude control.
* Schaub & Junkins, "Analytical Mechanics of Space Systems": the chapter
  on nonlinear spacecraft stability and control (Lyapunov-based laws).
* S. P. Bhat and D. S. Bernstein, "A topological obstruction to continuous
  global stabilization of rotational motion and the unwinding phenomenon",
  *Systems & Control Letters*, 2000.
* C. G. Mayhew, R. G. Sanfelice and A. R. Teel, "Quaternion-based hybrid
  control for robust global attitude tracking", *IEEE Transactions on
  Automatic Control*, 2011.
