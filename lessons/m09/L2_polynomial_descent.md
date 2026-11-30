# M09 · L2 — Powered descent: polynomial (E-guidance) laws

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m09.L2`

**After this lesson you can:**

1. Compute ZEM and ZEV and the minimum-energy command for a fixed final time.
2. Show that the feedback law reproduces the open-loop optimal profile.
3. Choose the time-to-go by a delta-v search under an acceleration limit.

---

## Read

### The model

A lander in the last few kilometres above an airless body:

* Landing-site frame, **axis 3 up**. Flat ground, **uniform gravity**
  vector $\mathbf g$, for example $[0, 0, -1.62]$ m/s² on the Moon.
* Point mass. The command $\mathbf a$ is the **thrust acceleration**
  (thrust divided by mass). Gravity is not part of it:

$$ \ddot{\mathbf r} = \mathbf a + \mathbf g . $$

* Target: position $\mathbf r_f$ and velocity $\mathbf v_f$ at the final
  time $t_f$. The time-to-go is $t_{go} = t_f - t$.

The mass does not appear. Once you know $\mathbf a(t)$, the thrust is
$m(t)\,\mathbf a(t)$, and the propellant follows from the rocket equation
with $\Delta v = \int|\mathbf a|\,dt$.

### Zero-effort miss and zero-effort velocity

Ask: "If I switch the engine off now, where will I be at $t_f$?" The
answer is the ballistic prediction. Its errors to the targets are

$$ \mathbf{ZEM} = \mathbf r_f - \left(\mathbf r + \mathbf v\,t_{go} + \tfrac12\mathbf g\,t_{go}^2\right), \qquad \mathbf{ZEV} = \mathbf v_f - \left(\mathbf v + \mathbf g\,t_{go}\right). $$

ZEM and ZEV contain everything the guidance must correct. Gravity is
inside them. So a law written in ZEM and ZEV commands only the thrust.

### Minimum energy, fixed final time

Choose $\mathbf a(t)$ to minimise

$$ J = \tfrac12\int_t^{t_f}|\mathbf a|^2\,d\tau $$

and reach $\mathbf r_f$, $\mathbf v_f$ exactly at $t_f$. The three axes
separate. For one axis, Pontryagin gives: the position costate is constant,
the velocity costate is linear in time, and $a = -\lambda_v$. So:

* the optimal **acceleration is linear in time**,
* the optimal **position is a cubic polynomial** in time.

A cubic has four coefficients. Four boundary conditions fix it: $r$, $v$
now and $r_f$, $v_f$ at $t_f$. Solve for the current acceleration and
write it in feedback form:

$$ \mathbf a = k_1\,\frac{\mathbf{ZEM}}{t_{go}^2} + k_2\,\frac{\mathbf{ZEV}}{t_{go}} . $$

Finding the constants $k_1$ and $k_2$ is derivation **D3**. Check your
answer with a case you can solve in your head: start at rest on the target
with $\mathbf g = 0$. The command must be zero.

This law has the name **E-guidance** (Cherry, 1964) and is also called
ZEM/ZEV guidance. It uses minimum energy, not minimum fuel: the costs
$\int|\mathbf a|^2$ and $\int|\mathbf a|$ differ. Lesson 3 treats minimum fuel.

### Feedback = open loop

Evaluate the law again at a later time, from the state on the optimal path.
The remaining problem is the "tail" of the same problem. By Bellman's
principle of optimality, the tail of an optimal path is optimal. So the
feedback law gives the same command as the open-loop profile. In flight,
the state is never exactly on the path. Re-evaluating every cycle corrects
the errors. This is why the law is a guidance law and not only a plan.

The gains grow like $1/t_{go}^2$. Near touchdown, small state errors give
large commands. Flight codes stop updating a few seconds before the end
and hold the last command, or switch to a terminal descent-rate mode.

### Apollo: a quadratic acceleration

Apollo lunar descent guidance also targeted the **acceleration** at the
end of each phase. With one more condition, the position is a quartic and
the acceleration a quadratic in time. Derivation **D4** asks for the
command of this law.

### Choosing the time-to-go

$t_f$ is free in the real problem. It is a trade:

* **Too short:** large accelerations, perhaps more than the engine can give.
* **Too long:** the lander fights gravity longer. A pure hover costs
  $\Delta v = g\,t$.

A simple, robust method: compute the delta-v of the open-loop profile,

$$ \Delta v(t_f) = \int_0^{t_f}|\mathbf a(t)|\,dt , $$

and search $t_f$ for its minimum, subject to $|\mathbf a(t)| \le a_{max}$
along the whole profile. Two hints. First, $|\mathbf a(t)|$ is the norm of
a linear function of time: where can its maximum be? Second, one component
of $\mathbf a$ can change sign. Integrate the norm, not the components.

---

## See it

The minimum-energy profile for different flight times, and the cost of each
flight time. (This picture solves the problem numerically, not with the
closed form.)

```python
%matplotlib inline
from gnclab.viz_m09 import descent_tgo_explorer
descent_tgo_explorer()
```

---

## Do it

Implement the **Lesson 2** functions: `zem_zev`, `e_guidance_accel`,
`descent_profile`, `descent_dv`, `select_tgo`.

```python
from gnclab import check
check("m09.L2")
```

Then fly your law in closed loop with a disturbance. Add a constant
unmodelled acceleration (a thrust bias) and watch the landing error and
the end of the command history:

```python
import numpy as np
import matplotlib.pyplot as plt
from workspace import m09_guidance as gd

g = np.array([0, 0, -1.62])
r, v = np.array([2000.0, -500, 1500]), np.array([-40.0, 10, -30])
rf, vf, tf, dt = np.zeros(3), np.array([0, 0, -0.5]), 75.0, 0.1
bias = np.array([0.02, 0.0, -0.03])
hist = []
for k in range(int(tf / dt)):
    a = gd.e_guidance_accel(r, v, rf, vf, g, tf - k * dt)
    w = a + g + bias
    r, v = r + v * dt + 0.5 * w * dt**2, v + w * dt
    hist.append(a)
print("landing error:", r - rf, v - vf)
plt.plot(np.arange(len(hist)) * dt, np.linalg.norm(hist, axis=1))
plt.xlabel("t (s)"); plt.ylabel("|a_cmd| (m/s^2)"); plt.show()
```

---

## Derive it (paper first)

**D3.** One axis, $\ddot r = a + g$. Minimise $\int a^2$ with $r(T) = r_f$,
$v(T) = v_f$. Give the optimal current $a$.

**D4.** Quartic position through $r$, $v$ now and $r_f$, $v_f$, $a_f$ at $T$.
Give the total acceleration (thrust plus gravity) now.

```python
from gnclab import derive
derive("m09.D3", "...")   # symbols: r, v, rf, vf, g, T
derive("m09.D4", "...")   # symbols: r, v, rf, vf, af, T
```

---

## Drill it

`gnclab drill m09.L2` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Why does gravity not appear explicitly in the ZEM/ZEV form of the law?
2. Why does the feedback law reproduce the open-loop profile? What breaks this in flight?
3. Why does $\Delta v(t_f)$ have a minimum? What happens to it for large $t_f$?

## Go deeper (optional)

* Bryson and Ho, *Applied Optimal Control*: linear-quadratic terminal
  control of a double integrator, the general form of this lesson.
* G. W. Cherry, "A General, Explicit, Optimizing Guidance Law for
  Rocket-Propelled Spaceflight", AIAA paper, 1964 (E-guidance).
* A. R. Klumpp, "Apollo Lunar Descent Guidance", *Automatica* 10, 1974.
