# M01 · L4 — Attitude kinematics and integration

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m01.L4`

**After this lesson you can:**

1. Derive and use the quaternion kinematic equation.
2. Propagate attitude exactly for constant rate, and with RK4 for varying rate.
3. Measure integrator order and norm drift.

---

## Read

### Kinematics versus dynamics

*Kinematics* links attitude and angular velocity: given $\boldsymbol\omega(t)$,
how does $q(t)$ evolve? *Dynamics* (Module 2) links torque and angular
velocity. A gyro measures $\boldsymbol\omega$ directly, so kinematics alone
already gives you attitude propagation: the core of every navigation
filter.

$\boldsymbol\omega$ is the rate of B relative to N, in **B** components.

### The DCM equation

Over a short time $\Delta t$ the body turns by the small angle vector
$\boldsymbol\omega\Delta t$. With Lesson 1 (small $\varphi$:
$A \approx I - \varphi[\mathbf e\times]$):

$$ A(t+\Delta t) \approx \left(I - [\boldsymbol\omega\times]\Delta t\right)A(t) \quad\Longrightarrow\quad \dot A = -[\boldsymbol\omega\times]\,A $$

### The quaternion equation

Do the same with quaternions. The small rotation is
$\delta q \approx [\boldsymbol\omega\Delta t/2;\;1]$. It is the
**newest** rotation, and its axis is given in B components, so it composes
on the left:
$q(t+\Delta t) = \delta q\otimes q(t)$. Take the limit:

$$ \dot q = \tfrac12 \begin{bmatrix}\boldsymbol\omega\\0\end{bmatrix}\otimes q $$

(M&C product). Expanded, this is linear in $q$ for given $\boldsymbol\omega$:
$\dot q = \tfrac12\,\Xi(q)\,\boldsymbol\omega$ with a $4\times3$ matrix
$\Xi(q)$. Write $\Xi$ out yourself. Note: no trigonometry and no
singularity. Compare that with the Euler rates of Lesson 2.

One more property: $q^T\dot q = 0$. The exact solution keeps $\|q\| = 1$.
A numerical integrator does not.

### Exact step for constant rate

If $\boldsymbol\omega$ is constant over a step, the body turns by the angle
$\|\boldsymbol\omega\|\Delta t$ about the fixed axis
$\boldsymbol\omega/\|\boldsymbol\omega\|$. Build that rotation as a
quaternion (Lesson 3) and compose it on the correct side. This step is
exact and keeps unit norm. Flight software uses it at the gyro rate. Watch
$\boldsymbol\omega = 0$.

### Runge–Kutta 4 for varying rate

When $\boldsymbol\omega$ changes inside a step, use a general integrator.
For $\dot{\mathbf x} = f(t,\mathbf x)$ the classic RK4 step is

$$ \begin{aligned} k_1 &= f(t,\;\mathbf x) & k_2 &= f(t+\tfrac h2,\;\mathbf x+\tfrac h2 k_1)\\ k_3 &= f(t+\tfrac h2,\;\mathbf x+\tfrac h2 k_2) & k_4 &= f(t+h,\;\mathbf x+h k_3) \end{aligned} \qquad \mathbf x_{+} = \mathbf x + \tfrac h6(k_1+2k_2+2k_3+k_4) $$

Its global error scales with $h^4$: halve the step, and the error drops by
16. You will **measure** this. After each step, normalise $q$. That is a
first-order correct projection back onto the unit sphere.

### Coning (preview)

Rotations do not commute. If the rate vector itself turns (vibration at
two axes, out of phase), integrating $\boldsymbol\omega$ component by
component gives a growing error called *coning*. Strapdown navigation uses
special coning algorithms. The grader's last test is a coning motion.

---

## Do it

Implement the **Lesson 4** functions: `quat_dot`, `quat_step_exact`,
`rk4_step`, `propagate_attitude`.

```python
from gnclab import check
check("m01.L4")
```

## See it — with your own code

Compare forward Euler, RK4 and the exact step on a coning motion. Look at
the norm drift and the attitude error. Change `dt` and watch the slopes.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m01_attitude as att

def omega_fn(t):
    return np.array([0.3 * np.cos(2 * t), 0.3 * np.sin(2 * t), 0.1])

q0 = np.array([0.0, 0.0, 0.0, 1.0])
T = 60.0
q_true = att.propagate_attitude(q0, omega_fn, T, 1e-3)   # fine reference

rows = []
for dt in [0.2, 0.1, 0.05, 0.025]:
    n = int(round(T / dt))
    q_eu, q_rk = q0.copy(), q0.copy()
    for k in range(n):
        q_eu = q_eu + dt * att.quat_dot(q_eu, omega_fn(k * dt))      # forward Euler, no normalisation
    q_rk = att.propagate_attitude(q0, omega_fn, T, dt)
    rows.append((dt, abs(np.linalg.norm(q_eu) - 1),
                 att.error_angle(q_eu / np.linalg.norm(q_eu), q_true),
                 att.error_angle(q_rk, q_true)))

rows = np.array(rows)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
ax[0].loglog(rows[:, 0], rows[:, 1], "o-")
ax[0].set(title="forward Euler: | |q| - 1 | after 60 s", xlabel="dt (s)")
ax[1].loglog(rows[:, 0], rows[:, 2], "o-", label="forward Euler")
ax[1].loglog(rows[:, 0], rows[:, 3], "s-", label="RK4 + normalise")
ax[1].set(title="attitude error after 60 s (rad)", xlabel="dt (s)")
ax[1].legend()
plt.show()
print("slopes (log-log):", np.polyfit(np.log(rows[:, 0]), np.log(rows[:, 2]), 1)[0],
      np.polyfit(np.log(rows[:, 0]), np.log(rows[:, 3]), 1)[0])
```

What slopes do you expect? Write the answer down **before** you run it.

---

## Derive it (paper first)

**D6.** From $\dot q = \tfrac12\,[\boldsymbol\omega;0]\otimes q$, give
$\dot q_4$ in terms of `q1..q4` and `w1..w3`.

```python
from gnclab import derive
derive("m01.D6", "...")
```

---

## Drill it

`gnclab drill m01.L4` in a terminal. Then the module is ready for
`gnclab next`, which leads you to the project and the exam.

---

## Check yourself (answer aloud, no notes)

1. Why does $\delta q$ compose on the left and not on the right?
2. You integrate gyro data at 100 Hz. Which integrator, and why?
3. Why does forward Euler make $\|q\|$ grow, never shrink? (Hint: $q^T\dot q = 0$.)

## Go deeper (optional)

* M&C, Chapter 3 (attitude kinematics).
* P. G. Savage, "Strapdown Inertial Navigation Integration Algorithm
  Design, Part 1: Attitude Algorithms", *J. Guidance, Control, and
  Dynamics* 21(1), 1998 — coning algorithms, for when you build the drone
  estimator.
