# M02 · L4 — Numerics and the gravity-gradient torque

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m02.L4`

**After this lesson you can:**

1. Propagate $(q, \boldsymbol\omega)$ together with RK4 and pick the step size from an error estimate.
2. Measure conservation drift as a numerical health check.
3. Compute the gravity-gradient torque and decide when it matters.

Constants used in this course: $\mu_\oplus = 3.986004418\times10^{14}$ m³/s²,
$R_\oplus = 6378137.0$ m (both Vallado §1.3.5, p. 31),
$J_2 = 1.08262668\times10^{-3}$ ($J_2$ comes in Module 4; it is
$-\sqrt5\,\bar C_{2,0}$ with $\bar C_{2,0}$ from Vallado's constants table, inside
back cover, and Eq. 8-23, p. 547; the table prints it rounded, 0.0010826267).

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m02.L4")   # recall first: the answer and the reason come after
```

### One state, two equations

Module 1 propagated $q$ for a **given** $\boldsymbol\omega(t)$. Now
$\boldsymbol\omega$ follows from Euler's equations, and a torque can
depend on the attitude. So you integrate one state of seven numbers:

$$ \mathbf x = \begin{bmatrix} q\\ \boldsymbol\omega\end{bmatrix}, \qquad
\dot{\mathbf x} = \begin{bmatrix} \tfrac12\,[\boldsymbol\omega; 0]\otimes q\\
I^{-1}\left(-\boldsymbol\omega\times I\boldsymbol\omega + \boldsymbol\tau(t, q, \boldsymbol\omega)\right)\end{bmatrix} $$

(M&C Eqs. 3.79d and 3.81: these two equations describe the motion
completely). The classic RK4 step evaluates the derivative at $t_0$, twice
at $t_0 + h/2$ and at $t_0 + h$, each time with its own stage state
(Vallado §8.5, Eq. 8-6). So the torque must be evaluated at the **stage**
time and the **stage** state. A gravity-gradient torque depends on the orbit position at
time $t$, so a wrong stage time shows up as an error. After each full
step, normalise $q$, as in Module 1.

### Choosing the step

RK4 has fifth-order local error and fourth-order global error (Vallado
§8.5, p. 529). So for a smooth problem the global error behaves as
$C\,\Delta t^4$. Three rules guide the first choice:

* **Resolve the fastest motion.** The step depends on the most rapidly
  varying part of what you integrate, and on how accurately you want to
  track it (Vallado §8.5.1, p. 536). In an attitude simulation the tumble,
  the nutation and a controller can all set this pace. Use the fastest of
  them.
* **Stability.** For $\dot x = a x$, one RK4 step multiplies $x$ by a
  polynomial in $z = a\Delta t$ (D8, from Vallado Eq. 8-6). A method is
  stable for a mode when this factor has magnitude at most 1 (Doehring
  et al. 2024, Eq. 2.7). For a pure oscillation ($a = i\nu$) the RK4
  factor is slightly below 1 in magnitude: compute it yourself. So RK4
  slowly **loses** energy. Too large a step makes the factor larger than 1:
  the method becomes unstable.
* **Measure, do not guess.** Use step doubling.

**Step doubling (Richardson).** Integrate with $\Delta t$ and with
$\Delta t/2$. This is the classic way to control the step of a Runge-Kutta
method: Richardson's extrapolation, or recomputing two steps as one step
of double size (Fehlberg 1968, Introduction; Fehlberg 1969, p. 16). With the error
model $x_{\Delta t} - x = C\Delta t^p$, the difference of the two results
tells you the error of the finer one. Derive the factor yourself. Then the
error model gives the step for your tolerance. *Embedded* methods such as
Runge-Kutta-Fehlberg do a similar check inside every step: they compute
two results of different order and adjust the step from their difference
(Vallado §8.5, pp. 530–531). This course uses a **fixed** step, so you
must choose it with this kind of study (Vallado §8.5.1 discusses the
choice of a fixed step).

```python
from gnclab import try_it
try_it("m02.step-size")   # quick check: the answer and the reason come after
```

### Conservation drift: a free health check

Torque-free, the exact solution keeps $T$ and the **inertial** vector
$\mathbf H_N = A(q)^T I\boldsymbol\omega$ constant (M&C Eqs. 3.58, 3.77).
Your numerical solution does not. The relative drift

$$ \delta H = \max_k \frac{\|\mathbf H_N(t_k) - \mathbf H_N(t_0)\|}{\|\mathbf H_N(t_0)\|}, \qquad
\delta T = \max_k \frac{|T(t_k) - T(t_0)|}{T(t_0)} $$

measures the integration error without any reference solution. With
fourth-order global error, the error of the state shrinks by about
$2^4 = 16$ when you halve a small enough $\Delta t$ (Vallado §8.5, p. 529).
A drift must shrink **at least** that fast. It can shrink faster:
$\delta T$ often drops by about 20 to 32 per halving. For a pure oscillation
the energy error of RK4 drops by about $2^5 = 32$ (use your D8 result to
see why). A drift that does **not** shrink with $\Delta t$ does not
come from the step size. Look for an error in the model: a wrong sign, a
wrong frame for $I$, or a torque that is not really zero. Why does $\delta H$ see attitude errors,
but $\delta T$ does not?

### Gravity-gradient torque

Gravity is slightly stronger on the near side of a body than on the far
side ($g \propto 1/r^2$, M&C §3.3.6.1). For a body of size $\ll R$, expand
the force on each mass element to first order in its offset
$\boldsymbol\rho$ from the CM (M&C §3.3.6.1). With a spherically
symmetric gravity field, the torque about the CM is

$$ \boldsymbol\tau_{gg} = \frac{3\mu}{R^3}\;\hat{\mathbf n}\times\left(I\,\hat{\mathbf n}\right) $$

(M&C §3.3.6.1), with $R$ the orbit radius and
$\hat{\mathbf n}$ the unit nadir vector **in body components**. The
formula is quadratic in $\hat{\mathbf n}$, so the unit position vector
$-\hat{\mathbf n}$ gives the same torque.
Derive the first component yourself for a diagonal $I$ (D7).

Properties to check:

* It is zero when $\hat{\mathbf n}$ is along a principal axis, and it
  falls off as $1/R^3$ (M&C p. 104).
* It is perpendicular to $\hat{\mathbf n}$ (M&C p. 104): it cannot turn
  the body about the local vertical, so it gives no stability about the
  nadir vector (M&C p. 105).
* $3\mu/R^3 = 3n^2$ for a circular orbit with mean motion $n$ (M&C
  Eqs. 3.180–3.181 with $e = 0$). With the course constants at 500 km
  altitude this is about $3.7\times10^{-6}$ s⁻². With inertia differences
  of 100 kg m² the torque is then of order $10^{-4}$ N m at most.
* The torque tends to align the axis of **minimum** inertia with the nadir
  vector (M&C §3.3.6.1, p. 105). Gravity-gradient booms use this for
  passive stabilisation (M&C p. 105). With $I_{nadir} < I_{roll} < I_{pitch}$
  (pitch axis normal to the orbit) the attitude is stable; almost all
  gravity-gradient-stabilised spacecraft use this case (M&C §3.3.8,
  Eq. 3.198, p. 118).

```python
from gnclab import try_it
try_it("m02.gravity-gradient")   # quick check: the answer and the reason come after
```

---

## Do it

Implement the **Lesson 4** functions: `attitude_rhs`, `propagate`,
`conservation_drift`, `richardson_error`, `step_for_tolerance`,
`gravity_gradient_torque`. You may reuse `quat_dot`, `quat_to_dcm` and
`rk4_step` from your Module 1 workspace.

```python
from gnclab import check
check("m02.L4")
```

## See it — with your own code

A tumbling asymmetric body. Drift of $\mathbf H_N$ and $T$ versus the step
size. Write down the slope you expect **before** you run it.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m02_dynamics as dyn

I = np.diag([4.0, 7.0, 9.0])
x0 = np.r_[0.0, 0.0, 0.0, 1.0, 0.5, 0.05, -0.4]
dts = [0.4, 0.2, 0.1, 0.05]
drift = np.array([dyn.conservation_drift(dyn.propagate(x0, I, 200.0, dt), I) for dt in dts])

fig, ax = plt.subplots(figsize=(6, 3.5))
ax.loglog(dts, drift[:, 0], "o-", label="dH (vector H_N)")
ax.loglog(dts, drift[:, 1], "s-", label="dT")
ax.set(xlabel="dt (s)", ylabel="max relative drift over 200 s")
ax.legend()
plt.show()
print("slopes:", np.polyfit(np.log(dts), np.log(drift), 1)[0])
```

The gravity-gradient torque on a box at 500 km. The position vector is
$+\mathbf n_3$ in N, and the body is turned by a tilt angle about
$\mathbf b_2$: $A_{BN} = R_2(\text{tilt})$. At zero tilt the minor axis
$\mathbf b_3$ points along the position vector.

```python
R = 6378137.0 + 500e3
I = np.diag([120.0, 100.0, 40.0])
tilt = np.radians(np.linspace(-90, 90, 181))
# r_B = R2(tilt) @ [0, 0, R]
tau2 = [dyn.gravity_gradient_torque(R * np.array([-np.sin(t), 0.0, np.cos(t)]), I)[1] for t in tilt]
plt.figure(figsize=(6, 3.5))
plt.plot(np.degrees(tilt), np.array(tau2) * 1e6)
plt.xlabel("tilt about b2 (deg)"); plt.ylabel("tau_2 (micro-N m)")
plt.title("Does the torque push the tilt back to 0? Look at the sign near 0.")
plt.show()
```

---

## Derive it (paper first)

**D7.** Expand $-\mu\,dm\,(\mathbf R+\boldsymbol\rho)/\|\mathbf R+\boldsymbol\rho\|^3$
to first order in $\boldsymbol\rho$ and sum the torques
$\boldsymbol\rho\times d\mathbf F$. For $I = \operatorname{diag}(I_1, I_2, I_3)$
and $\hat{\mathbf n} = (n_1, n_2, n_3)$, give the first component.

```python
from gnclab import derive
derive("m02.D7", "...")   # in mu, R, I1, I2, I3, n1, n2, n3
```

**D8.** One RK4 step for $\dot x = a x$: give $x(h)/x(0)$ as a polynomial
in $z = ah$.

```python
derive("m02.D8", "...")   # in z
```

---

## Drill it

`gnclab drill m02.L4` in a terminal. Then the module is ready for
`gnclab next`, which leads you to the project and the exam.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m02.L4`.

1. Your RK4 drift halves when you halve $\Delta t$. What does that tell you?
2. Why must the torque function get the stage time, not the step start time?
3. Where is the gravity-gradient torque zero, and which of those attitudes is stable?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m02.L4`. It comes back at your next review.

## Go deeper (optional)

* Markley & Crassidis, §3.3.6 (external torques) and §3.3.8 (Earth-pointing spacecraft).
* Vallado, §8.5 (numerical integration methods and step size).
* E. Fehlberg, NASA TR R-287 (1968) and TR R-315 (1969): Runge-Kutta formulas with step-size control (NTRS, open).
* E. Hairer, S. P. Nørsett, G. Wanner, "Solving Ordinary Differential Equations I" — step-size control.

Full references for the citations in this lesson: `sources/m02.md`.
