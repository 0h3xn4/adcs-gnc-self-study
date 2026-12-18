# M09 · L2 — Powered descent: polynomial (E-guidance) laws

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m09.L2`

**After this lesson you can:**

1. Compute ZEM and ZEV and the minimum-energy command for a fixed final time.
2. Verify that the feedback law reproduces the open-loop optimal profile.
3. Choose the time-to-go by a delta-v search under an acceleration limit.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m09.L2")   # recall first: the answer and the reason come after
```

### The model

A lander in the last few kilometres above an airless body:

* Landing-site frame, **axis 3 up**. Flat ground, **uniform gravity**
  vector $\mathbf g$, for example $[0, 0, -1.62]$ m/s² on the Moon.
* Point mass. The command $\mathbf a$ is the **thrust acceleration**
  (thrust divided by mass). Gravity is not part of it:

$$ \ddot{\mathbf r} = \mathbf a + \mathbf g . $$

  (Malyuta Survey, Eq. 59b.)

* Target: position $\mathbf r_f$ and velocity $\mathbf v_f$ at the final
  time $t_f$. The time-to-go is $t_{go} = t_f - t$.

The mass does not appear. Once you know $\mathbf a(t)$, the thrust is
$m(t)\,\mathbf a(t)$, and the propellant follows from the rocket equation
with $\Delta v = \int|\mathbf a|\,dt$ (Vallado §6.7, p. 373,
Eq. 6-42 and the ideal rocket equation).

### Zero-effort miss and zero-effort velocity

Ask: "If I switch the engine off now, where will I be at $t_f$?" The
answer is the ballistic prediction. Its errors to the targets are

$$ \mathbf{ZEM} = \mathbf r_f - \left(\mathbf r + \mathbf v\,t_{go} + \tfrac12\mathbf g\,t_{go}^2\right), \qquad \mathbf{ZEV} = \mathbf v_f - \left(\mathbf v + \mathbf g\,t_{go}\right). $$

(Malyuta Survey, Eqs. 61a–61b.)

ZEM and ZEV contain everything the guidance must correct. Gravity is
inside them. So a law written in ZEM and ZEV commands only the thrust.

```python
from gnclab import try_it
try_it("m09.zem-zev")   # quick check: the answer and the reason come after
```

### Minimum energy, fixed final time

Choose $\mathbf a(t)$ to minimise

$$ J = \tfrac12\int_t^{t_f}|\mathbf a|^2\,d\tau $$

and reach $\mathbf r_f$, $\mathbf v_f$ exactly at $t_f$. Malyuta Survey,
§3.1, states the solution for a given $t_{go}$; Everett & Iyer 2020 (p. 2)
take the total burn time as known in advance. The cost and the
dynamics separate by axis. The solution has:

* an **affine (linear) acceleration** in time (Malyuta Survey, §3.1),
* so a **position that is a cubic polynomial** in time.

A cubic has four coefficients. Four boundary conditions fix it: $r$, $v$
now and $r_f$, $v_f$ at $t_f$. Solve for the current acceleration and
write it in feedback form:

$$ \mathbf a = k_1\,\frac{\mathbf{ZEM}}{t_{go}^2} + k_2\,\frac{\mathbf{ZEV}}{t_{go}} . $$

Finding the constants $k_1$ and $k_2$ is derivation **D3**. Check your
answer with a case you can solve in your head: start at rest on the target
with $\mathbf g = 0$. The command must be zero.

This law has the name **E-guidance** (Cherry 1964, as cited in Malyuta
Survey, §3.1). It minimises control effort (energy), not fuel
(Malyuta Survey, §3.1; Everett & Iyer 2020): the costs
$\int|\mathbf a|^2$ and $\int|\mathbf a|$ differ. Lesson 3 treats minimum fuel.

```python
from gnclab import try_it
try_it("m09.e-guidance")   # quick check: the answer and the reason come after
```

### Feedback = open loop

Evaluate the law again at a later time, from the state on the optimal path.
The remaining problem is the "tail" of the same problem. Objective 2 asks
you to show that the feedback law then gives the same command as the
open-loop profile; the grader checks it numerically. In flight, the state
is never exactly on the path. *Explicit* guidance computes the command
from the current state and the targets every time it runs (Malyuta
Survey, §3.1). This is why the law is a guidance law and not only a plan.

The gains grow like $1/t_{go}^2$. Near touchdown, small state errors give
large commands. Apollo did not run the quadratic law to touchdown: under
automatic guidance, a vertical descent started at a time-to-go of 10 s, and
the final landing phase nulled velocity errors at a constant rate of
descent (normally 3 ft/s) (Kraft et al. 1970, pp. 2–3).

### Apollo: a quadratic acceleration

Apollo lunar descent guidance also targeted the **acceleration** at the
end of a phase (Klumpp 1974, as cited in Malyuta Survey, §3.1).
The braking and approach phases used the same quadratic-acceleration law,
each with its own targets (Kraft et al. 1970, pp. 2–3). The final
acceleration fixes the final attitude, which mattered for crew visibility
(Everett & Iyer 2020). With one more condition, the acceleration is a
quadratic in time and the position a quartic. Derivation **D4** asks for
the command of this law.

### Choosing the time-to-go

$t_f$ is free in the real problem. Practice varies (Everett & Iyer 2020,
p. 4): solve a free-final-time condition (a quartic in $t_{go}$) once and
count the value down, or make $t_{go}$ a loadable parameter, found before
flight in simulations. Here you search it. Look at the trade:

* **Too short:** the command scales like $1/t_{go}^2$, perhaps more than
  the engine can give.
* **Too long:** the lander fights gravity longer. A pure hover needs
  $|\mathbf a| = g$, so with $\Delta v = \int|\mathbf a|\,dt$ it costs
  $\Delta v = g\,t$.

A simple, robust method: compute the delta-v of the open-loop profile,

$$ \Delta v(t_f) = \int_0^{t_f}|\mathbf a(t)|\,dt , $$

and search $t_f$ for its minimum, subject to $|\mathbf a(t)| \le a_{max}$
along the whole profile. Two hints. First, $|\mathbf a(t)|$ is the norm of
a linear function of time: where can its maximum be? Second, one component
of $\mathbf a$ can change sign. Integrate the norm, not the components.

```python
from gnclab import try_it
try_it("m09.descent-dv")   # quick check: the answer and the reason come after
```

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
Give the total acceleration (thrust plus gravity) now. Here $a_f$ is the
total final acceleration. (Malyuta Survey Eq. 62 writes the law with the
final *thrust* acceleration instead. Everett & Iyer Eq. 9 has the same
form, but its printed signs differ; see `sources/m09.md`.)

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

Type your answers, then compare with the key points: `gnclab selfcheck m09.L2`.

1. Why does gravity not appear explicitly in the ZEM/ZEV form of the law?
2. Why does the feedback law reproduce the open-loop profile? What breaks this in flight?
3. Why does $\Delta v(t_f)$ have a minimum? What happens to it for large $t_f$?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m09.L2`. It comes back at your next review.

## Sources and further reading

All statements in this lesson are checked in `sources/m09.md`.

* D. Malyuta, Y. Yu, P. Elango, B. Açıkmeşe, "Advances in Trajectory
  Optimization for Space Vehicle Control", arXiv:2108.02335, 2021
  ("Malyuta Survey"), §3
  (powered descent guidance): E-guidance and Apollo guidance in ZEM/ZEV
  form.
* J. M. Everett, A. R. Iyer, "Path-Adaptive Guidance Algorithm Trades for a
  Two-Stage Lunar Descent Vehicle", 2020 (NTRS 20230009339).
* C. C. Kraft et al., "Development of Guidance-Monitoring Techniques and
  Guidance-Monitoring Experience During the Apollo 11 Lunar Descent",
  NASA TM X-58038, 1970 (NTRS 19700023940).
* Original papers (not open; cited through Malyuta et al.): G. W. Cherry,
  AIAA paper, 1964 (E-guidance); A. R. Klumpp, "Apollo Lunar Descent
  Guidance", *Automatica* 10, 133–146, 1974.
