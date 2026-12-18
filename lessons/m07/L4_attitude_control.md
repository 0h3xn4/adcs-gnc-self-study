# M07 · L4 — Attitude control

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m07.L4`

**After this lesson you can:**

1. Write the quaternion PD law with the M&C convention and choose its gains.
2. Explain unwinding and prevent it with sign(dq4) and hysteresis.
3. Simulate the closed loop with a rigid body, gyroscopic compensation and torque limits.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m07.L4")   # recall first: the answer and the reason come after
```

### The plant

Module 1 gave the kinematics, Module 2 the dynamics:

$$ \dot q = \tfrac12\begin{bmatrix}\boldsymbol\omega\\0\end{bmatrix}\otimes q, \qquad J\dot{\boldsymbol\omega} = -\boldsymbol\omega\times(J\boldsymbol\omega) + \boldsymbol\tau . $$

$q$ is scalar-last, $\otimes$ is the M&C product, $\boldsymbol\omega$ is
the body rate in body axes (M&C §7.2, Eq. 7.1). The torque
$\boldsymbol\tau$ is the control. Reaction wheels can be written with an
effective body torque too (M&C Eq. 7.16), and the quadrotor mixer of
Lesson 5 gives a body torque.

### The error and the PD law

The task here is **regulation**: bring the body to a fixed attitude
$q_{ref}$ and to rest (M&C §7.2). The error quaternion is

$$ \delta q = q\otimes q_{ref}^{-1}, \qquad \delta q \approx \begin{bmatrix}\delta\boldsymbol\theta/2\\ 1\end{bmatrix}\ \text{for small errors} $$

(M&C Eq. 7.2; small-error form as in M&C §6.2.1). The classic quaternion
PD law (M&C §7.2, with $L$ for the torque) is

$$ \boldsymbol\tau = -K_p\,\mathrm{sign}(\delta q_4)\,\delta\mathbf q_v \;-\; K_d\,\boldsymbol\omega . $$

M&C give it with positive scalar gains $k_p$ (N m) and $k_d$ (N m s);
the workspace also accepts matrices. The vector part
$\delta\mathbf q_v = \mathbf e\sin(\phi/2)$ points along the error axis
(M&C §2.9.3, Eq. 2.124). Its size grows with the error angle up to 180°.

**Small errors, one axis.** With $\delta q_v \approx \delta\theta/2$ and
$\dot{\delta\theta} \approx \omega$, each axis of a diagonal $J$ becomes a
second-order system (compare the single-axis design in M&C §12.2.1.1).
Note the factor 1/2. Find the natural frequency and
the damping ratio (D6). Forget the 1/2 and your design is off by a factor
$\sqrt2$ in frequency.

**Large errors.** A Lyapunov function proves global convergence (M&C
§7.2 does this for the law without the sign; the function below is twice
theirs, written for one sign region). Take

$$ V = \tfrac12\boldsymbol\omega^TJ\boldsymbol\omega + 2k_p\left(1 - s\,\delta q_4\right), \qquad s = \mathrm{sign}(\delta q_4), $$

with scalar $K_p = k_p$. Use $\dot{\delta q_4} = -\tfrac12\boldsymbol\omega\cdot\delta\mathbf q_v$
(Module 1, D6; M&C §7.2) and show yourself that
$\dot V = -\boldsymbol\omega^TK_d\boldsymbol\omega \le 0$. Note what
happens to the gyroscopic term in $\dot V$.

```python
from gnclab import try_it
try_it("m07.attitude-pd")   # quick check: the answer and the reason come after
```

### Unwinding

$q$ and $-q$ are the same attitude. Without the sign, the law
$-K_p\,\delta\mathbf q_v$ has two "different" equilibria for the same
attitude: $\delta q_4 = +1$ (stable) and $\delta q_4 = -1$ (an unstable
saddle) (Su & Zhang, arXiv:2206.15077, §III-A, written there for the
kinematics with the scalar part first). M&C (§7.2) note that this law
does not guarantee the shortest path when the initial $\delta q_4 < 0$.
The body can then rotate the long way round, up to almost 360°, before it
stops. This is **unwinding**. With the factor $\mathrm{sign}(\delta q_4)$
the law takes the shorter path (M&C §7.2).

The sign has a price. At $\delta q_4 = 0$ (exactly 180° error) it jumps.
With measurement noise near 180°, the torque can switch back and forth
(chattering) (Su & Zhang, §III-A). This is not a tuning problem. No
feedback that is continuous on SO(3), that is, a continuous function of
the attitude, can make an attitude globally asymptotically stable;
continuous laws leave other equilibria or unwind (Bhat & Bernstein 2000,
as summarised by Su & Zhang, §I). A plain discontinuous switch is not
robust to small noise either. A hybrid law with memory solves both
problems (Mayhew, Sanfelice & Teel 2011, as summarised by Su & Zhang,
§I and §III-A).

**Hysteresis** (a hybrid controller) does that. Keep a memory state
$h\in\{-1,+1\}$ and use $h$ instead of $\mathrm{sign}(\delta q_4)$:

$$ h^+ = \begin{cases} h & \text{if } h\,\delta q_4 \ge -\delta\\ \mathrm{sign}(\delta q_4) & \text{otherwise} \end{cases} \qquad 0<\delta<1 . $$

Noise smaller than $\delta$ can no longer flip $h$. The price: inside the
band the controller may take the longer way by a small amount. The width
$\delta$ trades this inefficiency against robustness to noise (Su &
Zhang, §III-A). The workspace function also accepts $\delta = 0$: that
is the plain switch without hysteresis ($h$ flips as soon as
$h\,\delta q_4 < 0$).

```python
from gnclab import try_it
try_it("m07.unwinding")   # quick check: the answer and the reason come after
```

### The gyroscopic term

$\boldsymbol\omega\times(J\boldsymbol\omega)$ couples the axes. For
regulation the term does no work ($\boldsymbol\omega^T(\boldsymbol\omega\times J\boldsymbol\omega) = 0$),
so the PD law converges without it (it drops out of $\dot V$ in M&C
§7.2). But it is quadratic in the rate, so at high rates the axes no
longer behave like your three second-order designs. M&C's tracking law
cancels it (§7.3), and their end-of-chapter problems for §7.2 add it to
the PD law, with both gains multiplied by $J$ (M&C Problems 7.1–7.2,
pp. 337–338). With plain gains, as in the workspace:

$$ \boldsymbol\tau = \boldsymbol\omega\times(J\boldsymbol\omega) - K_p s\,\delta\mathbf q_v - K_d\boldsymbol\omega . $$

The cancellation is only as good as your knowledge of $J$: such laws are
model based (M&C §7.3).

### Torque saturation

Real actuators have limits. A 150° error with a stiff $K_p$ asks for far
more torque than a wheel can give. Two ways to saturate:

* **Per-axis clipping**: simple, but when one axis clips and another
  does not, the torque direction changes.
* **Vector scaling**: scale the whole vector down to $|\boldsymbol\tau| \le \tau_{max}$.
  The direction stays the same.

The Lyapunov argument above assumes the unsaturated law, so it does not
cover a saturated loop. Other options are a limit on the commanded rate
(Lesson 5) or a planned slew (M&C §7.3 mentions optimal re-pointing).
Check large slews in a nonlinear simulation with the real limits (course
advice: the Lyapunov argument does not cover the saturated loop, and M&C
§7.1, p. 287, name saturation constraints as a difficulty of large slews).

```python
from gnclab import try_it
try_it("m07.torque-terms")   # quick check: the answer and the reason come after
```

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

Type your answers, then compare with the key points: `gnclab selfcheck m07.L4`.

1. Your satellite sometimes turns 350° instead of 10°. Name the cause and
   two fixes.
2. Why is the gyroscopic term not needed for convergence in regulation,
   yet useful in practice?
3. Does per-axis torque clipping change the path of a large slew? Show it
   with your simulation.

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m07.L4`. It comes back at your next review.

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
