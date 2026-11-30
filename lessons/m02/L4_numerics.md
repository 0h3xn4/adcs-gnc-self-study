# M02 · L4 — Numerics and the gravity-gradient torque

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m02.L4`

**After this lesson you can:**

1. Propagate $(q, \boldsymbol\omega)$ together with RK4 and pick the step size from an error estimate.
2. Measure conservation drift as a numerical health check.
3. Compute the gravity-gradient torque and know when it matters.

Constants used in this course: $\mu_\oplus = 3.986004418\times10^{14}$ m³/s²,
$R_\oplus = 6378137.0$ m, $J_2 = 1.08262668\times10^{-3}$ ($J_2$ comes in Module 4).

---

## Read

### One state, two equations

Module 1 propagated $q$ for a **given** $\boldsymbol\omega(t)$. Now
$\boldsymbol\omega$ follows from Euler's equations, and a torque can
depend on the attitude. So you integrate one state of seven numbers:

$$ \mathbf x = \begin{bmatrix} q\\ \boldsymbol\omega\end{bmatrix}, \qquad
\dot{\mathbf x} = \begin{bmatrix} \tfrac12\,[\boldsymbol\omega; 0]\otimes q\\
I^{-1}\left(-\boldsymbol\omega\times I\boldsymbol\omega + \boldsymbol\tau(t, q, \boldsymbol\omega)\right)\end{bmatrix}. $$

The RK4 stages must evaluate the torque at the **stage** time and the
**stage** state. A gravity-gradient torque depends on the orbit position at
time $t$, so a wrong stage time shows up as an error. After each full
step, normalise $q$, as in Module 1.

### Choosing the step

RK4 has global error $C\,\Delta t^4$ for a smooth problem. Three rules
guide the first choice:

* **Resolve the fastest motion.** Keep $\|\boldsymbol\omega\|\Delta t$
  small (about 0.01–0.1 rad). Nutation, a controller and sensor sampling
  can be faster than the tumble. Use the fastest of them.
* **Stability.** For $\dot x = a x$, one RK4 step multiplies $x$ by a
  polynomial in $z = a\Delta t$ (D8). For a pure oscillation ($a = i\nu$)
  this factor is slightly below 1 in magnitude, so RK4 slowly **loses**
  energy. Too large a step makes the method unstable.
* **Measure, do not guess.** Use step doubling.

**Step doubling (Richardson).** Integrate with $\Delta t$ and with
$\Delta t/2$. With the error model $x_{\Delta t} - x = C\Delta t^p$, the
difference of the two results tells you the error of the finer one.
Derive the factor yourself. Then the error model gives the step for your
tolerance. Production integrators (RK45, DOP853 in `scipy`) do the same
inside every step with an *embedded* lower-order formula. Flight software
and hardware-in-the-loop tests use a **fixed** step, so you must choose it
with this kind of study.

### Conservation drift: a free health check

Torque-free, the exact solution keeps $T$ and the **inertial** vector
$\mathbf H_N = A(q)^T I\boldsymbol\omega$ constant. Your numerical solution
does not. The relative drift

$$ \delta H = \max_k \frac{\|\mathbf H_N(t_k) - \mathbf H_N(t_0)\|}{\|\mathbf H_N(t_0)\|}, \qquad
\delta T = \max_k \frac{|T(t_k) - T(t_0)|}{T(t_0)} $$

measures the integration error without any reference solution. It should
shrink by about 16 when you halve $\Delta t$. A drift that does **not**
shrink is a bug, not round-off: a wrong sign, a wrong frame for $I$, or a
torque that is not really zero. Why does $\delta H$ see attitude errors,
but $\delta T$ does not?

### Gravity-gradient torque

Gravity is slightly stronger on the near side of a body than on the far
side. For a body of size $\ll R$, expand the force on each mass element to
first order in its offset $\boldsymbol\rho$ from the CM. The torque about
the CM is

$$ \boldsymbol\tau_{gg} = \frac{3\mu}{R^3}\;\hat{\mathbf n}\times\left(I\,\hat{\mathbf n}\right), $$

with $R$ the orbit radius and $\hat{\mathbf n}$ the unit position (or
nadir) vector **in body components**. The sign of $\hat{\mathbf n}$ cancels.
Derive the first component yourself for a diagonal $I$ (D7).

Properties to check:

* It is zero when $\hat{\mathbf n}$ is along a principal axis.
* It is perpendicular to $\hat{\mathbf n}$: it never rolls the body about
  the local vertical.
* $3\mu/R^3 = 3n^2$ for a circular orbit with mean motion $n$. In LEO it is
  about $4\times10^{-6}$ s⁻². With inertia differences of 100 kg m² the
  torque is of order $10^{-4}$ N m: small, but it acts all the time.
* A long body tends to point its **minor** axis at the Earth. Some small
  satellites use this for passive stabilisation.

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

1. Your RK4 drift halves when you halve $\Delta t$. What does that tell you?
2. Why must the torque function get the stage time, not the step start time?
3. Where is the gravity-gradient torque zero, and which of those attitudes is stable?

## Go deeper (optional)

* Markley & Crassidis, Chapter 3 (attitude dynamics).
* E. Hairer, S. P. Nørsett, G. Wanner, "Solving Ordinary Differential Equations I" — step-size control.
* Vallado, "Fundamentals of Astrodynamics and Applications" — the gravity field (Modules 3 and 4).
