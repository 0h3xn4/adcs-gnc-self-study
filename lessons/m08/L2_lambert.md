# M08 · L2 — Universal variables and Lambert's problem

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m08.L2`

**After this lesson you can:**

1. Propagate any conic with the universal variable and Stumpff functions.
2. Solve Lambert's problem for the short and long way, prograde and retrograde.
3. Build a porkchop-style delta-v grid and read it.

---

## Read

### One propagator for every conic

Kepler's equation has a different form for ellipses, parabolas and
hyperbolas. The **universal variable** $\chi$ (unit $\sqrt{\mathrm m}$)
removes the case split. Define

$$ \alpha = \frac{1}{a} = \frac{2}{r_0} - \frac{v_0^2}{\mu}, \qquad z = \alpha\chi^2 . $$

$\alpha > 0$ is an ellipse, $\alpha = 0$ a parabola, $\alpha < 0$ a
hyperbola. The **Stumpff functions** are

$$ C(z) = \frac{1-\cos\sqrt z}{z}, \quad S(z) = \frac{\sqrt z - \sin\sqrt z}{\sqrt{z^3}} \qquad (z > 0) $$

$$ C(z) = \frac{\cosh\sqrt{-z}-1}{-z}, \quad S(z) = \frac{\sinh\sqrt{-z} - \sqrt{-z}}{\sqrt{(-z)^3}} \qquad (z < 0) $$

and $C(0) = 1/2$, $S(0) = 1/6$. Both are smooth through $z = 0$. The
formulas above are **not**: near $z = 0$ they subtract two nearly equal
numbers and lose digits (catastrophic cancellation). Use a Taylor series
for small $|z|$. You derive the series in D3. Choosing the switch point
and the number of terms is part of the exercise: the grader asks for
1e-12 relative accuracy everywhere.

### Universal Kepler equation and f, g

With $v_{r0} = \mathbf r_0\cdot\mathbf v_0/r_0$, the time since epoch
$\Delta t$ and $\chi$ are related by

$$ \sqrt\mu\,\Delta t = \frac{r_0 v_{r0}}{\sqrt\mu}\chi^2 C(z) + (1-\alpha r_0)\chi^3 S(z) + r_0\chi . $$

Solve it for $\chi$ with Newton's method. (The derivative of the
right-hand side with respect to $\chi$ is the radius $r$ at that $\chi$.
Derive it, or differentiate the expression term by term.) A common first guess is $\chi_0 = \sqrt\mu\,|\alpha|\,\Delta t$ for an
ellipse. Then the **Lagrange coefficients** give the new state as a linear
combination of the old one:

$$ \mathbf r = f\mathbf r_0 + g\mathbf v_0, \qquad \mathbf v = \dot f\mathbf r_0 + \dot g\mathbf v_0 $$

$$ f = 1 - \frac{\chi^2}{r_0}C, \quad g = \Delta t - \frac{\chi^3}{\sqrt\mu}S, \quad \dot f = \frac{\sqrt\mu}{r\,r_0}\left(\alpha\chi^3 S - \chi\right), \quad \dot g = 1 - \frac{\chi^2}{r}C . $$

Check: $f\dot g - \dot f g = 1$ (conservation of angular momentum).

### Lambert's problem

Given two positions $\mathbf r_1$, $\mathbf r_2$ and a time of flight
$\Delta t$, find the orbit that connects them: $\mathbf v_1$ and
$\mathbf v_2$. This is the core of targeting: rendezvous, interplanetary
transfers, missile guidance, OD initial guesses.

**Transfer angle.** $\cos\Delta\theta = \mathbf r_1\cdot\mathbf r_2/(r_1r_2)$
gives $\Delta\theta$ only in $[0, \pi]$. The direction of motion decides
between $\Delta\theta$ and $2\pi - \Delta\theta$: compare the sign of
$(\mathbf r_1\times\mathbf r_2)_z$ with the wanted sense (prograde means
$h_z > 0$). This is the **short way / long way** choice.

**Universal-variable formulation** (Bate, Mueller & White; Curtis). Define

$$ A = \sin\Delta\theta\,\sqrt{\frac{r_1r_2}{1-\cos\Delta\theta}}, \qquad y(z) = r_1 + r_2 + A\,\frac{zS(z)-1}{\sqrt{C(z)}} . $$

The time of flight as a function of $z$ is

$$ \sqrt\mu\,\Delta t(z) = \left(\frac{y}{C}\right)^{3/2} S + A\sqrt y . $$

Find the $z$ with $\Delta t(z) = \Delta t$. $z < 0$ gives a hyperbola,
$z > 0$ an ellipse; $z < 4\pi^2$ for zero revolutions. $y$ must stay
positive: for $A > 0$ that sets a lower bound on $z$. $\Delta t(z)$ grows
with $z$ on the valid interval, so a bracketing method is safe; Newton is
faster. Then

$$ f = 1 - \frac{y}{r_1}, \qquad g = A\sqrt{\frac{y}{\mu}}, \qquad \dot g = 1 - \frac{y}{r_2}, $$

and $\mathbf r_2 = f\mathbf r_1 + g\mathbf v_1$. Get $\mathbf v_1$ and
$\mathbf v_2$ from these yourself.

**Singularity.** At $\Delta\theta = 180°$ the two vectors do not define a
plane, and $A = 0$. Real tools handle it with a plane constraint; the grader
avoids it.

**Other solvers.** Izzo's method (2015) and Gooding's method are faster
and more robust, and handle multiple revolutions. The grader does not care
which method you use: it propagates your $\mathbf v_1$ and checks that you
reach $\mathbf r_2$.

### Minimum energy and C3

Among all ellipses through $\mathbf r_1$ and $\mathbf r_2$ (focus at the
Earth's centre), one has the smallest semi-major axis $a_{min}$: the
**minimum-energy** transfer. Hint for D2: $2a = r_1 + |\mathbf r_1 - \mathbf F^*| = r_2 + |\mathbf r_2 - \mathbf F^*|$,
where $\mathbf F^*$ is the empty focus. The chord
$c = |\mathbf r_2 - \mathbf r_1|$ enters.

For escape trajectories, mission design uses $C_3 = v_\infty^2$ (twice the
specific orbital energy). A porkchop plot shows $C_3$ or total delta-v
over a grid of departure and arrival dates; each cell is one Lambert
solution.

---

## Do it

Implement the **Lesson 2** functions: `stumpff_C`, `stumpff_S`,
`kepler_propagate`, `lambert`.

```python
from gnclab import check
check("m08.L2")
```

## See it — with your own code

A porkchop-style grid for a LEO transfer. The chaser is on a 400 km
circular orbit. The target is on an 800 km orbit with a 2 deg different
RAAN. Each cell: depart at $t_0$, arrive after $\Delta t$, total
delta-v = departure burn + arrival burn.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m08_flightdyn as fd

mu, RE = fd.MU_EARTH, fd.R_EARTH

def circ(alt, raan_deg, inc_deg=51.6, u=0.0):
    a = RE + alt
    i, O = np.radians(inc_deg), np.radians(raan_deg)
    r = a * np.array([np.cos(O) * np.cos(u) - np.sin(O) * np.cos(i) * np.sin(u),
                      np.sin(O) * np.cos(u) + np.cos(O) * np.cos(i) * np.sin(u),
                      np.sin(i) * np.sin(u)])
    v = np.sqrt(mu / a) * np.array([-np.cos(O) * np.sin(u) - np.sin(O) * np.cos(i) * np.cos(u),
                                    -np.sin(O) * np.sin(u) + np.cos(O) * np.cos(i) * np.cos(u),
                                    np.sin(i) * np.cos(u)])
    return r, v

rc0, vc0 = circ(400e3, 0.0)
rt0, vt0 = circ(800e3, 2.0, u=np.radians(60))
dep = np.linspace(0, 3 * 3600, 40)
tof = np.linspace(1200, 5400, 40)
DV = np.full((len(tof), len(dep)), np.nan)
for j, t0 in enumerate(dep):
    r1, v1c = fd.kepler_propagate(rc0, vc0, t0, mu)
    for i, dt in enumerate(tof):
        r2, v2t = fd.kepler_propagate(rt0, vt0, t0 + dt, mu)
        try:
            v1, v2 = fd.lambert(r1, r2, dt, mu, True)
            DV[i, j] = np.linalg.norm(v1 - v1c) + np.linalg.norm(v2t - v2)
        except Exception:
            pass

plt.figure(figsize=(8, 5))
cs = plt.contourf(dep / 60, tof / 60, np.minimum(DV, 2000), levels=30)
plt.colorbar(cs, label="total delta-v (m/s), clipped at 2000")
plt.xlabel("departure time (min)")
plt.ylabel("time of flight (min)")
plt.title("Porkchop-style grid, LEO 400 km to 800 km")
plt.show()
print("best cell:", np.nanmin(DV), "m/s")
```

Before you run it: where do you expect the cheap valleys, and why is there
a ridge of very high delta-v? (Think about the transfer angle.) Compare the
best cell with the Hohmann delta-v from Lesson 1.

---

## Derive it (paper first)

**D2.** Give $a_{min}$ in terms of `r1`, `r2`, `dth`.

**D3.** Give the Taylor polynomial of $C(z)$ up to and including $z^2$.

```python
from gnclab import derive
derive("m08.D2", "...")   # symbols: r1, r2, dth
derive("m08.D3", "...")   # symbol: z
```

---

## Drill it

`gnclab drill m08.L2` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. For given $\mathbf r_1$, $\mathbf r_2$ and $\Delta t$, how many
   zero-revolution solutions are there? What selects one?
2. Why does the universal-variable formula lose precision near $z = 0$,
   and what do you do?
3. Your Lambert solver fails for one cell of a porkchop plot. Name two
   likely reasons.

## Go deeper (optional)

* Curtis, Chapter 3 (universal variables) and Chapter 5 (Lambert's problem).
* Vallado, Chapter 7 (Lambert's problem, several solution methods).
* D. Izzo, "Revisiting Lambert's problem", *Celestial Mechanics and
  Dynamical Astronomy*, 2015.
