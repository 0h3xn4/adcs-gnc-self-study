# M08 · L3 — Initial orbit determination

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m08.L3`

**After this lesson you can:**

1. Compute a velocity from three positions with Gibbs and with Herrick–Gibbs.
2. Explain when each method is accurate.
3. Determine an orbit from three angle observations with Gauss's method.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m08.L3")   # recall first: the answer and the reason come after
```

### Why initial orbit determination

A batch or Kalman orbit determination (Lesson 4) linearises about a
reference orbit. It needs a first guess that is close enough to converge;
otherwise the iteration can diverge or converge to a wrong answer
(Vallado §10.3, p. 756). **Initial orbit determination** (IOD) makes that
first guess from observations when little is known about the orbit
(Vallado p. 766 and footnote p. 761).

All methods here use the two-body model. Vallado notes that Gauss's
method seldom gives an exact answer and is best used together with
differential correction (p. 442).

### Gibbs: three positions, wide spacing

Three position vectors $\mathbf r_1, \mathbf r_2, \mathbf r_3$ on one
orbit (for example from a radar) are coplanar. Gibbs' method is a
geometric solution and does not use the times (Vallado §7.5.1,
Algorithm 54). The vectors must be in time order. With
$r_i = |\mathbf r_i|$:

$$ \mathbf N = r_1(\mathbf r_2\times\mathbf r_3) + r_2(\mathbf r_3\times\mathbf r_1) + r_3(\mathbf r_1\times\mathbf r_2) $$

$$ \mathbf D = \mathbf r_1\times\mathbf r_2 + \mathbf r_2\times\mathbf r_3 + \mathbf r_3\times\mathbf r_1 $$

$$ \mathbf S = \mathbf r_1(r_2 - r_3) + \mathbf r_2(r_3 - r_1) + \mathbf r_3(r_1 - r_2) $$

$$ \mathbf v_2 = \sqrt{\frac{\mu}{ND}}\left(\frac{\mathbf D\times\mathbf r_2}{r_2} + \mathbf S\right) $$

with $N = |\mathbf N|$, $D = |\mathbf D|$. First test coplanarity: the
angle between $\hat{\mathbf r}_1$ and the plane of $\mathbf r_2$,
$\mathbf r_3$ (Vallado Eq. 7-27) must be near zero. Real data are noisy:
Vallado reports values of up to 2 or 3 deg for real sensor data (p. 460)
and tells you to set your tolerance before you solve (p. 455).

Gibbs is a geometric method, and small angles between the vectors cause
numerical instability. Vallado (p. 459) finds it works tolerably down to
about 1 deg and degrades quickly below that; he puts the crossover with
Herrick–Gibbs between 1 deg and 5 deg (p. 467). Where exactly depends on
the noise: you will find the crossover yourself below.

```python
from gnclab import try_it
try_it("m08.gibbs")   # quick check: the answer and the reason come after
```

### Herrick–Gibbs: three positions, close spacing

For close spacing, expand $\mathbf r(t)$ in a Taylor series about $t_2$
and use $\ddot{\mathbf r} = -\mu\mathbf r/r^3$ to replace the second
derivative (Vallado §7.5.2, Algorithm 55). With $\Delta t_{ij} = t_i - t_j$:

$$ \mathbf v_2 = -\Delta t_{32}\left(\frac{1}{\Delta t_{21}\Delta t_{31}} + \frac{\mu}{12r_1^3}\right)\mathbf r_1 + (\Delta t_{32} - \Delta t_{21})\left(\frac{1}{\Delta t_{21}\Delta t_{32}} + \frac{\mu}{12r_2^3}\right)\mathbf r_2 + \Delta t_{21}\left(\frac{1}{\Delta t_{32}\Delta t_{31}} + \frac{\mu}{12r_3^3}\right)\mathbf r_3 $$

Without the $\mu$ terms this is a finite-difference formula. The $\mu$
terms put the physics in. It is only a Taylor-series approximation:
Vallado (p. 462) says 3 deg spacing may be acceptable and 70 deg gives
erroneous results, and
notes that the closer the vectors, the larger the effect of observation
errors. You will **measure** how the error grows.

### Angles only: Gauss's method

An optical sensor measures only directions (Vallado §7.3): topocentric
right ascension $\alpha$ and declination $\delta$, which give the unit line
of sight (Vallado Eq. 7-4)

$$ \hat{\mathbf L} = [\cos\delta\cos\alpha,\ \cos\delta\sin\alpha,\ \sin\delta]^T . $$

The satellite is at $\mathbf r_i = \mathbf R_i + \rho_i\hat{\mathbf L}_i$
(Vallado Eq. 7-5), where $\mathbf R_i$ is the observer's position in the
common inertial frame (it moves: the Earth rotates; Vallado p. 434 and
p. 442) and $\rho_i$ is the unknown slant range. Three observations give
three unknown ranges.

Gauss's idea, step by step (Vallado §7.3.2, Algorithm 52):

1. Times relative to the middle one: $\tau_1 = t_1 - t_2 < 0$,
   $\tau_3 = t_3 - t_2$, $\tau = \tau_3 - \tau_1$.
2. Coplanarity: $\mathbf r_2 = c_1\mathbf r_1 + c_3\mathbf r_3$. With
   Lagrange coefficients ($\mathbf r_i = f_i\mathbf r_2 + g_i\mathbf v_2$)
   you can show $c_1 = g_3/(f_1g_3 - f_3g_1)$ and
   $c_3 = -g_1/(f_1g_3 - f_3g_1)$.
3. Substitute $\mathbf r_i = \mathbf R_i + \rho_i\hat{\mathbf L}_i$ into
   $c_1\mathbf r_1 - \mathbf r_2 + c_3\mathbf r_3 = 0$. Take dot products
   with $\hat{\mathbf L}_2\times\hat{\mathbf L}_3$,
   $\hat{\mathbf L}_1\times\hat{\mathbf L}_3$ and
   $\hat{\mathbf L}_1\times\hat{\mathbf L}_2$. Each product removes two of
   the three ranges. Work this out on paper: it is the heart of the method.
4. First estimate: use the series $f \approx 1 - \mu\tau^2/(2r_2^3)$ (D4)
   and $g \approx \tau - \mu\tau^3/(6r_2^3)$. Then
   $c_1 \approx \frac{\tau_3}{\tau}\left(1 + \frac{\mu}{6r_2^3}(\tau^2 - \tau_3^2)\right)$,
   $c_3 \approx -\frac{\tau_1}{\tau}\left(1 + \frac{\mu}{6r_2^3}(\tau^2 - \tau_1^2)\right)$.
   The middle range becomes $\rho_2 = A + \mu B/r_2^3$, with $A$, $B$
   known numbers.
5. Close the loop with $r_2^2 = \rho_2^2 + 2\rho_2(\mathbf R_2\cdot\hat{\mathbf L}_2) + R_2^2$.
   This is a polynomial of **degree eight** in $r_2$ (only the powers 8,
   6, 3 and 0 appear; Vallado Eq. 7-16). Find its positive real root(s).
   Choosing between several positive roots is a known difficulty
   (Vallado p. 441); the grader avoids that case.
6. Compute the three ranges, $\mathbf r_1, \mathbf r_2, \mathbf r_3$, and
   $\mathbf v_2 = (-f_3\mathbf r_1 + f_1\mathbf r_3)/(f_1g_3 - f_3g_1)$
   (eliminate $\mathbf r_2$ from the two relations of step 2). Vallado
   instead gets $\mathbf v_2$ from Gibbs or Herrick–Gibbs.
7. **Refine.** The series are approximate. Use exact $f_i$, $g_i$ instead
   of the series (Vallado p. 441, after Prussing and Conway), here from the
   current $(\mathbf r_2, \mathbf v_2)$ with the universal variable
   (Lesson 2), and repeat steps 3 and 6 until the ranges stop changing
   (Vallado p. 442).

   Vallado's loop (Algorithm 52, pp. 442–443) has no iteration limit, and
   Vallado gives no convergence guarantee for it. So build your loop with
   care:

   * Give it a limit on the number of passes. When it reaches the limit
     and the ranges still change, raise an error that says so. A loop
     "until the ranges stop changing" without a limit can hang.
   * Print the three ranges of each pass while you develop it. Do they
     settle, or do they jump between two sets of values? Test longer arcs
     and eccentric orbits too, not only one closely spaced LEO pass.
   * If they do not settle, find out how to make the update converge
     (for example, damp it). Check that the damped loop still gives the
     same answer where the plain one converged.

Vallado (p. 439, after Long et al.) says Gauss works best when the
observations are less than about 60 deg apart and very well at 10 deg or
less. Laplace's method and the double-r method are alternatives; Vallado
compares them (§7.3, p. 434).

```python
from gnclab import try_it
try_it("m08.iod-angles")   # quick check: the answer and the reason come after
```

---

## Do it

Implement the **Lesson 3** functions: `radec_to_los`, `gibbs`,
`herrick_gibbs`, `gauss_angles`.

```python
from gnclab import check
check("m08.L3")
```

## See it — with your own code

Where does Gibbs stop working and Herrick–Gibbs start? Take one LEO orbit
and vary the spacing between the three positions. Add 1 m of position
noise, as from a good radar.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m08_flightdyn as fd

mu = fd.MU_EARTH
r0 = np.array([7000e3, 0.0, 0.0])
v0 = np.array([0.0, 6500.0, 3800.0])
rng = np.random.default_rng(0)
spacings = np.geomspace(2, 1500, 25)
err_g, err_hg = [], []
for dt in spacings:
    r1, _ = fd.kepler_propagate(r0, v0, 0.0, mu)
    r2, v2 = fd.kepler_propagate(r0, v0, dt, mu)
    r3, _ = fd.kepler_propagate(r0, v0, 2 * dt, mu)
    n1, n2, n3 = (r + rng.normal(size=3) for r in (r1, r2, r3))
    try:
        err_g.append(np.linalg.norm(fd.gibbs(n1, n2, n3, mu) - v2))
    except ValueError:
        err_g.append(np.nan)
    err_hg.append(np.linalg.norm(fd.herrick_gibbs(n1, n2, n3, 0, dt, 2 * dt, mu) - v2))

sep = np.degrees(spacings * np.sqrt(mu / 7000e3**3))
plt.loglog(sep, err_g, "o-", label="Gibbs")
plt.loglog(sep, err_hg, "s-", label="Herrick-Gibbs")
plt.xlabel("separation between positions (deg)")
plt.ylabel("velocity error (m/s)")
plt.legend()
plt.grid(alpha=0.3)
plt.show()
```

Before you run it: which slope do you expect for Herrick–Gibbs at large
spacing? Where do the curves cross? Does your coplanarity tolerance reject
some noisy cases? Should it?

---

## Derive it (paper first)

**D4.** Expand $\mathbf r(t_2 + \tau)$ in a Taylor series with
$\ddot{\mathbf r} = -\mu\mathbf r/r^3$. Give $f$ up to and including the
$\tau^2$ term.

```python
from gnclab import derive
derive("m08.D4", "...")   # symbols: mu, r, tau
```

---

## Drill it

`gnclab drill m08.L3` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m08.L3`.

1. Why does Gibbs fail for closely spaced vectors although it is "exact"?
2. Why must the observer positions in Gauss's method be inertial, and
   different at each time?
3. The eighth-degree polynomial has two positive roots. What do you do?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m08.L3`. It comes back at your next review.

## Go deeper (optional)

* Vallado, Chapter 7 (initial orbit determination: Gibbs, Herrick–Gibbs,
  Gauss, Laplace, double-r).
