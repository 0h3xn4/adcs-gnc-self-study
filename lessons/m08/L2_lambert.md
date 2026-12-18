# M08 · L2 — Universal variables and Lambert's problem

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m08.L2`

**After this lesson you can:**

1. Propagate any conic with the universal variable and Stumpff functions.
2. Solve Lambert's problem for the short and long way, prograde and retrograde.
3. Build a porkchop-style delta-v grid and read it.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m08.L2")   # recall first: the answer and the reason come after
```

### One propagator for every conic

Kepler's equation has a different form for ellipses, parabolas and
hyperbolas. The **universal variable** $\chi$ (unit $\sqrt{\mathrm m}$)
removes the case split (Vallado §2.2.4 and Algorithm 8, KEPLER). Define

$$ \alpha = \frac{1}{a} = \frac{2}{r_0} - \frac{v_0^2}{\mu}, \qquad z = \alpha\chi^2 . $$

$\alpha > 0$ is an ellipse, $\alpha = 0$ a parabola, $\alpha < 0$ a
hyperbola. The **Stumpff functions** are (Vallado §2.2.4;
Vallado writes $c_2(\psi) = C$, $c_3(\psi) = S$ with $\psi = z$)

$$ C(z) = \frac{1-\cos\sqrt z}{z}, \quad S(z) = \frac{\sqrt z - \sin\sqrt z}{\sqrt{z^3}} \qquad (z > 0) $$

$$ C(z) = \frac{\cosh\sqrt{-z}-1}{-z}, \quad S(z) = \frac{\sinh\sqrt{-z} - \sqrt{-z}}{\sqrt{(-z)^3}} \qquad (z < 0) $$

and $C(0) = 1/2$, $S(0) = 1/6$. Both are smooth through $z = 0$. The closed forms are a
problem near $z = 0$: they subtract two nearly equal numbers and lose
digits. Vallado's Algorithm 1 (§2.2.4) treats $|\psi| < 10^{-6}$ as a special
case. Use a Taylor series for small $|z|$. You derive the series in D3. Choosing the switch point
and the number of terms is part of the exercise: the grader asks for
1e-12 relative accuracy everywhere.

### Universal Kepler equation and f, g

With $v_{r0} = \mathbf r_0\cdot\mathbf v_0/r_0$, the time since epoch
$\Delta t$ and $\chi$ are related by

$$ \sqrt\mu\,\Delta t = \frac{r_0 v_{r0}}{\sqrt\mu}\chi^2 C(z) + (1-\alpha r_0)\chi^3 S(z) + r_0\chi . $$

This is Vallado's Eq. (2-50), rearranged. Solve it for $\chi$ with
Newton's method. (The derivative of the right-hand side with respect to
$\chi$ is the radius $r$ at that $\chi$; Vallado's Newton step in
Algorithm 8 divides by $r$. Derive it, or differentiate the expression
term by term.) Vallado's first guess for an ellipse is
$\chi_0 = \sqrt\mu\,\alpha\,\Delta t$ (Algorithm 8, p. 93). Then the **Lagrange coefficients** give the new state as a linear
combination of the old one:

$$ \mathbf r = f\mathbf r_0 + g\mathbf v_0, \qquad \mathbf v = \dot f\mathbf r_0 + \dot g\mathbf v_0 $$

$$ f = 1 - \frac{\chi^2}{r_0}C, \quad g = \Delta t - \frac{\chi^3}{\sqrt\mu}S, \quad \dot f = \frac{\sqrt\mu}{r\,r_0}\left(\alpha\chi^3 S - \chi\right), \quad \dot g = 1 - \frac{\chi^2}{r}C . $$

(Vallado Eq. 2-68 and Algorithm 8, p. 94.) Check: $f\dot g - \dot f g = 1$;
it follows from the constant angular momentum (Vallado §2.3.1, pp. 83–84).

### Lambert's problem

Given two positions $\mathbf r_1$, $\mathbf r_2$ and a time of flight
$\Delta t$, find the orbit that connects them: $\mathbf v_1$ and
$\mathbf v_2$ (Vallado §7.6). Vallado names its uses: initial orbit
determination, intercept, rendezvous and ballistic-missile targeting
(pp. 425, 467), and interplanetary transfers (§12.2).

**Transfer angle.** $\cos\Delta\theta = \mathbf r_1\cdot\mathbf r_2/(r_1r_2)$
gives $\Delta\theta$ only in $[0, \pi]$. The direction of motion decides
between $\Delta\theta$ and $2\pi - \Delta\theta$: compare the sign of
$(\mathbf r_1\times\mathbf r_2)_z$ with the wanted sense (prograde means
$h_z > 0$). This is the **short way / long way** choice (Vallado Fig. 7-8
and Eq. 7-33, where $t_m = \pm1$ selects it).

**Universal-variable formulation** (Vallado §7.6.4, Eqs. 7-58 to 7-60 and
Algorithm 58; after Bate, Mueller & White). Define

$$ A = \sin\Delta\theta\,\sqrt{\frac{r_1r_2}{1-\cos\Delta\theta}}, \qquad y(z) = r_1 + r_2 + A\,\frac{zS(z)-1}{\sqrt{C(z)}} . $$

The time of flight as a function of $z$ is

$$ \sqrt\mu\,\Delta t(z) = \left(\frac{y}{C}\right)^{3/2} S + A\sqrt y . $$

Vallado's $A$ is written $t_m\sqrt{r_1r_2(1+\cos\Delta\theta)}$, which is
the same number. Find the $z$ with $\Delta t(z) = \Delta t$. $z < 0$ gives a
hyperbola, $z > 0$ an ellipse (Vallado Fig. 7-13); Algorithm 58 searches
zero-revolution solutions below $z = 4\pi^2$. $y$ must stay positive: for
$A > 0$ that sets a lower bound on $z$ (Algorithm 58). $\Delta t(z)$ grows
with $z$ (Fig. 7-13). Vallado uses bisection: Newton works on most
problems but can fail on difficult (hyperbolic) cases, and bisection is
only about 5 % slower (p. 491). Then

$$ f = 1 - \frac{y}{r_1}, \qquad g = A\sqrt{\frac{y}{\mu}}, \qquad \dot g = 1 - \frac{y}{r_2}, $$

and $\mathbf r_2 = f\mathbf r_1 + g\mathbf v_1$. Get $\mathbf v_1$ and
$\mathbf v_2$ from these yourself.

**Singularity.** At $\Delta\theta = 180°$ the two vectors do not define a
plane, and $A = 0$ (Vallado p. 468 and Algorithm 58). Battin's method
does not have this difficulty (Vallado §7.6.5); the grader avoids it.

**Other solvers.** Vallado lists Battin's, Gooding's and Thorne's
algorithms (p. 468). Izzo (2015) reports a solver for single and
multiple revolutions that is as accurate as Gooding's with much less
computation (abstract). The grader does not care which method you use: it propagates your $\mathbf v_1$ and checks that you
reach $\mathbf r_2$.

### Minimum energy and C3

Among all ellipses through $\mathbf r_1$ and $\mathbf r_2$ (focus at the
Earth's centre), one has the smallest semi-major axis $a_{min}$: the
**minimum-energy** transfer (Vallado §7.6). Hint for D2: $2a = r_1 + |\mathbf r_1 - \mathbf F^*| = r_2 + |\mathbf r_2 - \mathbf F^*|$,
where $\mathbf F^*$ is the empty focus. The chord
$c = |\mathbf r_2 - \mathbf r_1|$ enters.

For escape trajectories, mission design uses $C_3 = v_\infty^2$, twice the
specific orbital energy (Vallado p. 27 and p. 950). A porkchop plot shows
quantities such as departure $C_3$ and arrival $v_\infty$ over a grid of
departure and arrival dates; each cell is one Lambert solution (Vallado
§12.3).

```python
from gnclab import try_it
try_it("m08.lambert-geometry", "m08.departure")   # quick check: the answer and the reason come after
```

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

Type your answers, then compare with the key points: `gnclab selfcheck m08.L2`.

1. For given $\mathbf r_1$, $\mathbf r_2$ and $\Delta t$, how many
   zero-revolution solutions are there? What selects one?
2. Why does the universal-variable formula lose precision near $z = 0$,
   and what do you do?
3. Your Lambert solver fails for one cell of a porkchop plot. Name two
   likely reasons.

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m08.L2`. It comes back at your next review.

## Go deeper (optional)

* Vallado, Chapter 7 (Lambert's problem, several solution methods).
* D. Izzo, "Revisiting Lambert's problem", *Celestial Mechanics and
  Dynamical Astronomy*, 2015 (open copy: arXiv:1403.2705).
