# M01 · L4 — Attitude kinematics and integration

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m01.L4`

**After this lesson you can:**

1. Derive the quaternion kinematic equation $\dot q = \tfrac12\,\Xi(q)\,\boldsymbol\omega$
   and compute $\dot q$ with it.
2. Propagate attitude exactly for constant rate, and with RK4 for varying rate.
3. Measure integrator order and norm drift.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m01.L4")   # recall first: the answer and the reason come after
```

### Kinematics versus dynamics

*Kinematics* covers the motion without forces or torques: given
$\boldsymbol\omega(t)$, how does $q(t)$ evolve? *Dynamics* (Module 2) brings
in the torques (M&C Ch. 3 introduction, p. 67). Rate gyros measure the
angular rate, and rate-integrating gyros its integral (M&C §4.7, p. 140).
So kinematics alone already gives you attitude propagation: M&C's
multiplicative EKF propagates the quaternion with the estimated rate
(§6.2.2, p. 251).

$\boldsymbol\omega$ is the rate of B relative to N, in **B** components
(M&C Eq. 3.4 and p. 71).

### The DCM equation

Over a short time $\Delta t$ the body turns by the small angle vector
$\boldsymbol\omega\Delta t$. With Lesson 1 (small $\varphi$:
$A \approx I - \varphi[\mathbf e\times]$):

$$ A(t+\Delta t) \approx \left(I - [\boldsymbol\omega\times]\Delta t\right)A(t) \quad\Longrightarrow\quad \dot A = -[\boldsymbol\omega\times]\,A $$

(M&C Eqs. 3.1–3.3.)

### The quaternion equation

Do the same with quaternions. The small rotation is
$\delta q \approx [\boldsymbol\omega\Delta t/2;\;1]$ (M&C Eq. 2.184). It is
the **newest** rotation, and its axis is given in B components, so it
composes on the left:
$q(t+\Delta t) = \delta q\otimes q(t)$ (M&C Eq. 3.17). Take the limit:

$$ \dot q = \tfrac12 \begin{bmatrix}\boldsymbol\omega\\0\end{bmatrix}\otimes q $$

(M&C product; M&C §3.2.1). For given $\boldsymbol\omega$ this is linear in
$q$. It is also linear in $\boldsymbol\omega$ for given $q$:
$\dot q = \tfrac12\,\Xi(q)\,\boldsymbol\omega$ with a $4\times3$ matrix
$\Xi(q)$ (M&C §3.2.1). Write $\Xi$ out yourself. Note: no trigonometry
and no singularity. Compare that with the Euler rates of Lesson 2.

One more property: $q^T\dot q = 0$, so the exact solution keeps
$\|q\| = 1$ (M&C Eq. 3.19). A numerical integrator only approximates the
exact solution; the cell below shows what happens to the norm.

```python
from gnclab import try_it
try_it("m01.quat-kinematics")   # quick check: the answer and the reason come after
```

### Exact step for constant rate

If $\boldsymbol\omega$ is constant over a step, the body turns by the angle
$\|\boldsymbol\omega\|\Delta t$ about the fixed axis
$\boldsymbol\omega/\|\boldsymbol\omega\|$. Build that rotation as a
quaternion (Lesson 3) and compose it on the correct side. This step is
exact for constant rate, and it keeps unit norm because it is a product of
unit quaternions (Solà 2017, §4.6.2, pp. 51–52; Solà composes on the other
side because he uses the Hamilton convention). M&C use this discrete step to
propagate the quaternion in the MEKF (§6.2.2, p. 251). Watch
$\boldsymbol\omega = 0$.

### Runge–Kutta 4 for varying rate

When $\boldsymbol\omega$ changes inside a step, use a general integrator.
For $\dot{\mathbf x} = f(t,\mathbf x)$ the classic RK4 step is

$$ \begin{aligned} k_1 &= f(t,\;\mathbf x) & k_2 &= f(t+\tfrac h2,\;\mathbf x+\tfrac h2 k_1)\\ k_3 &= f(t+\tfrac h2,\;\mathbf x+\tfrac h2 k_2) & k_4 &= f(t+h,\;\mathbf x+h k_3) \end{aligned} \qquad \mathbf x_{+} = \mathbf x + \tfrac h6(k_1+2k_2+2k_3+k_4) $$

(Vallado §8.5, Eq. 8-6, p. 529.) It is a fourth-order method: its global
error scales with $h^4$ (Vallado p. 529). Halve the step, and the error
drops by 16. You will **measure** this. After each step, normalise $q$,
$q \leftarrow q/\|q\|$. This is a course rule. Solà says to check the norm
over time and re-normalise "if needed" (Solà 2017, p. 52). M&C normalise
quaternion estimates explicitly "for numerical precision" after each filter
update (§5.8, p. 222).

**Worked example.** The cell below shows one problem solved step by step.
Then it gives new numbers and leaves the last steps to you, one more step
each round. Terminal: `gnclab worked m01.L4`.

```python
from gnclab import worked_example
worked_example("m01.L4")   # worked example: all steps first, then the last steps are yours
```

```python
from gnclab import try_it
try_it("m01.integration")   # quick check: the answer and the reason come after
```

### Coning (preview)

Rotations do not commute (M&C p. 18 for matrices, p. 38 for quaternions).
If two axes oscillate 90 deg out of phase, the rate vector itself turns:
this is a *coning* motion. A strapdown attitude algorithm must compensate
it, or the attitude drifts (Blaha & Gilmore 1973, §3.2.3, p. 3-11, and
§5.2.2.a, p. 5-15). In that report the remaining coning error grows with the
product of coning frequency and step size (p. 5-21). Solà shows the
correction term that appears when the rotation axis changes within a step
(§4.6.2, Eq. 227, p. 51). The grader's last test is a coning motion.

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

Type your answers, then compare with the key points: `gnclab selfcheck m01.L4`.

1. Why does $\delta q$ compose on the left and not on the right?
2. You integrate gyro data at 100 Hz. Which integrator, and why?
3. Why does forward Euler make $\|q\|$ grow, never shrink? (Hint: $q^T\dot q = 0$.)

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m01.L4`. It comes back at your next review.

## Go deeper (optional)

* M&C §3.1 (attitude matrix kinematics) and §3.2.1 (quaternion kinematics).
* Vallado §8.5 (numerical integration, Runge–Kutta).
* J. Solà, arXiv:1711.02508 (2017), §4.6 — quaternion integration with a
  changing rotation axis (Hamilton convention).
* R. J. Blaha, J. P. Gilmore, *Strapdown System Performance Optimization
  Test Evaluations (SPOT)*, Vol. I, MIT Draper Lab R-743 / NASA CR-135484,
  1973, https://ntrs.nasa.gov/citations/19730022877 — coning tests of a
  strapdown attitude algorithm.
* Sources for this lesson: `sources/m01.md`.
