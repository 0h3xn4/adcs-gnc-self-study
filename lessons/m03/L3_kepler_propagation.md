# M03 · L3 — Kepler's equation and propagation

**Read:** ~10 min · **Work:** 120–180 min · **Grader:** `gnclab check m03.L3`

**After this lesson you can:**

1. Solve Kepler's equation robustly for $e$ up to 0.99 and for hyperbolas.
2. Convert between true, eccentric, hyperbolic and mean anomaly.
3. Propagate a state with f and g functions and verify it numerically.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m03.L3")   # recall first: the answer and the reason come after
```

### Where is the satellite at time t?

Lesson 1 gave the shape of the orbit, $r(\nu)$. It did not give
$\nu(t)$. The satellite sweeps out equal areas in equal times (Kepler's
second law), so it moves fast near periapsis and slowly near apoapsis,
and $\nu$ does not grow linearly in time. Two auxiliary angles solve this
(Vallado §2.2, pp. 43–46).

**Mean anomaly.** It grows linearly in time by definition:

$$ M = n\,(t - t_p), \qquad n = \sqrt{\mu/a^3}, $$

with $t_p$ the time of periapsis passage and $n$ the mean motion
(Vallado Eqs. 2-4 to 2-6).

**Eccentric anomaly.** Draw the circle of radius $a$ around the centre of
the ellipse (the auxiliary circle). Project the satellite perpendicular to
the major axis onto that circle. Seen from the **centre** of the ellipse,
that point has the angle $E$. In the perifocal frame:

$$ x = a(\cos E - e), \qquad y = a\sqrt{1-e^2}\,\sin E, \qquad r = a(1 - e\cos E) . $$

(Vallado §2.2.) Kepler's area law gives **Kepler's equation**
(Vallado §2.2):

$$ M = E - e\sin E . $$

$E \to M$ is easy: evaluate the formula. $M \to E$, the direction you
need, is transcendental and needs iteration (Vallado §2.2.5, p. 63).

$\nu$ and $E$ are related by a half-angle formula (derive it: D5). $\nu$,
$E$ and $M$ always lie in the same half-revolution (Vallado §2.2). With
the sine and cosine forms and `atan2`, $\nu = 180°$ causes no problem.

**Hyperbolas.** With $a < 0$ and $n = \sqrt{\mu/(-a)^3}$ the analogues are

$$ M = e\sinh H - H, \qquad r = a(1 - e\cosh H), \qquad \tanh\frac H2 = \sqrt{\frac{e-1}{e+1}}\,\tan\frac\nu2 . $$

(Vallado §2.2.3, Eqs. 2-33, 2-35, 2-38, 2-39.) $H$ is not an angle: it
measures an area (Vallado p. 54). $M$ can be any real number.

### Solving Kepler's equation

Newton's method on $F(E) = E - e\sin E - M$ is the method Vallado
recommends (§2.2.5; derive the iteration: D6). Two
facts make it harder than it looks:

1. The slope $F'(E) = 1 - e\cos E$ is $1 - e$ at periapsis. For
   $e = 0.99$ that is 0.01. Newton's step assumes that $F$ is close to
   linear between the start value and the root, so the start value must
   be close enough (Vallado §2.2.5). With $E_0 = M$, small $M$ and $e$ near
   1 are the hard region (Vallado Fig. 2-10, p. 74).
   Choose a start value that is safe for **all** $M$ and $e$. Look at the
   shape of $F$ (the "See it" plot below): where is it convex, and from
   which side does Newton approach the root monotonically?
2. $M$ can be any real number (many revolutions, negative time). Reduce
   it to one revolution before you iterate (Vallado §2.2.5). Add the
   revolutions back to $E$ afterwards.

Stop when the Newton step is below the tolerance (Vallado §2.2.5).
Also stop after `max_iter` steps and raise an error; the grader requires
this.

The hyperbolic equation also needs a good start value, and for large $M$
$\sinh$ grows exponentially. Vallado discusses start values for both
cases in §2.2.5 (Algorithm 4, p. 71, and "Hybrid Solutions", pp. 74–77).
Check that the first step does not overshoot.

```python
from gnclab import try_it
try_it("m03.kepler-eq", "m03.anomalies", "m03.time-of-flight")   # quick check: the answer and the reason come after
```

### Propagation with f and g

Motion stays in the plane of $\mathbf r_0$ and $\mathbf v_0$. So any later
state is a linear combination of the initial vectors:

$$ \mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0, \qquad \mathbf v = \dot f\,\mathbf r_0 + \dot g\,\mathbf v_0 . $$

$f$ and $g$ are scalar **Lagrange coefficients** (Vallado §2.3.1,
Eq. 2-58). In terms of the change in true anomaly $\Delta\nu$
(Vallado Eq. 2-64):

$$ f = 1 - \frac{r}{p}(1 - \cos\Delta\nu), \quad g = \frac{r\,r_0\sin\Delta\nu}{\sqrt{\mu p}}, \quad \dot g = 1 - \frac{r_0}{p}(1 - \cos\Delta\nu), $$

and conservation of $\mathbf h$ gives the identity
$f\dot g - \dot f g = 1$ (Vallado Eq. 2-63), which fixes $\dot f$.

In terms of $\Delta E = E - E_0$ the coefficients contain $a$, $r_0$ and
$r$, but no $p$ and no $\nu$ (Vallado §2.3.1; derive $f$: D7). Then
$g = \Delta t - (\Delta E - \sin\Delta E)/n$.

A propagator `propagate_kepler(r0, v0, dt)` then does (compare Vallado
Algorithm 7, p. 81):

1. state → $a$, $e$, and the anomaly at $t_0$;
2. $M = M_0 + n\,\Delta t$;
3. solve Kepler's equation for the new anomaly;
4. build $f, g, \dot f, \dot g$ and the new state.

Step 1 does not need the full element set. You need $a$, $e$ and the
anomaly only. This avoids the special cases of Lesson 2. Universal
variables (Vallado §2.2.4 and §2.3.1) do all conics in one formulation;
they are an optional, more elegant route.

```python
from gnclab import try_it
try_it("m03.lagrange-fg")   # quick check: the answer and the reason come after
```

### Verify against numerical integration

Your propagator is "analytic", but it still has bugs until proven
otherwise. The grader compares it with `solve_ivp` (DOP853, tight
tolerances) and requires 1e-6 relative error, also for $e = 0.99$
through periapsis, hyperbolas, negative $\Delta t$ and many revolutions.
Two more checks you can run yourself: $f\dot g - \dot f g = 1$, and a
propagation by $+\Delta t$ then $-\Delta t$ returns the start state.

---

## See it

Kepler's equation and its slope for several $e$. Where does Newton have a
hard time?

```python
%matplotlib inline
from gnclab.viz_m03 import kepler_equation_plot
kepler_equation_plot()
```

---

## Do it

Implement the **Lesson 3** functions: `kepler_E`, `kepler_H`,
`true_from_eccentric`, `eccentric_from_true`, `true_from_hyperbolic`,
`hyperbolic_from_true`, `propagate_kepler`.

```python
from gnclab import check
check("m03.L3")
```

## See it — with your own code

Propagate a Molniya-like orbit ($e = 0.74$, $i = 63.4°$; Vallado's
Molniya problem uses $a$ = 26 500 km, $e$ = 0.7, $i$ = 63.4°, p. 420)
for one day in steps of 10
minutes and compare with `solve_ivp`. Which error grows, and why does the
integrator error grow faster near perigee?

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from workspace import m03_orbits as orb

a, e = 26600e3, 0.74
r0, v0 = orb.coe2rv(np.array([a, e, np.radians(63.4), 0.5, np.radians(270), 0.0]))
t = np.arange(0, 86400 + 1, 600.0)
err = {}
for rtol in [1e-8, 1e-11]:
    sol = solve_ivp(orb.two_body_rhs, (0, t[-1]), np.r_[r0, v0], method="DOP853",
                    rtol=rtol, atol=1e-6, t_eval=t)
    err[rtol] = [np.linalg.norm(orb.propagate_kepler(r0, v0, tk)[0] - x[:3])
                 for tk, x in zip(t, sol.y.T)]
fig, ax = plt.subplots(figsize=(7, 3.5))
for rtol, ek in err.items():
    ax.semilogy(t / 3600, np.array(ek) + 1e-6, label=f"DOP853 rtol = {rtol:g}")
ax.set(xlabel="time (h)", ylabel="|r_kepler - r_ivp| (m)")
ax.legend()
plt.show()
```

---

## Derive it (paper first)

**D5.** From $r = a(1 - e\cos E)$ and $x = a(\cos E - e) = r\cos\nu$, give
$\tan(E/2)$ in terms of `e` and `nu`.

**D6.** Give the Newton iterate for Kepler's equation in terms of `Ek`,
`M` and `e`.

**D7.** Give the Lagrange coefficient $f$ in terms of `a`, `r0` and `dE`.

```python
from gnclab import derive
derive("m03.D5", "...")   # symbols: e, nu
derive("m03.D6", "...")   # symbols: Ek, M, e
derive("m03.D7", "...")   # symbols: a, r0, dE
```

---

## Drill it

`gnclab drill m03.L3` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m03.L3`.

1. Why does Newton's method struggle for $e \to 1$ near periapsis? What
   did you do about it?
2. Why are $f$ and $g$ enough to describe the motion? Which conservation
   law gives $f\dot g - \dot f g = 1$?
3. Your propagator agrees with `solve_ivp` to 1e-3 but not to 1e-9. Who
   is wrong? How do you find out?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m03.L3`. It comes back at your next review.

## Go deeper (optional)

* Vallado, "Fundamentals of Astrodynamics and Applications", 4th ed.,
  §2.2–2.3 (Kepler's equation, Kepler's problem, f and g functions,
  universal variables).
