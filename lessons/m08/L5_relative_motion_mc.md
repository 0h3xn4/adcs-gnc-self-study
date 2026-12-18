# M08 · L5 — Relative motion and Monte Carlo

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m08.L5`

**After this lesson you can:**

1. Propagate relative motion with the CW equations in the RIC frame and convert ECI states to RIC.
2. Target a two-impulse rendezvous.
3. Run a Monte Carlo of execution errors and size it with statistics.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m08.L5")   # recall first: the answer and the reason come after
```

### The RIC frame (state the convention!)

Rendezvous happens close to a **chief** (the target). Describe the
**deputy** (the chaser) relative to it, in a frame that turns with the
chief's orbit. This module uses **RIC**:

* $\hat{\mathbf x}$ = R, radial: $\mathbf r_c/r_c$ (away from the Earth);
* $\hat{\mathbf z}$ = C, cross-track: along $\mathbf h_c = \mathbf r_c\times\mathbf v_c$;
* $\hat{\mathbf y}$ = I, in-track: $\hat{\mathbf z}\times\hat{\mathbf x}$
  (along the velocity for a circular chief).

These are the axes of Vallado's RSW / Hill frame (§6.8, Fig. 6-25).
Many names exist for similar frames. Vazquez et al. (arXiv:1511.00869)
call the same axes "LVLH". The Space Shuttle's LVLH frame instead had $+Z$
towards the centre of the Earth, $+Y$ opposite to the angular momentum
and $+X$ along the direction of travel (NASA TM-78668, p. 12). Clohessy
and Wiltshire's own axes also differ from RSW, so several signs change
(Vallado p. 389, footnote). **Always state your axes.** A sign flip in
one axis turns a safe approach into a collision course.

The rows of the matrix $C_{RIC,N} = [\hat{\mathbf x}^T; \hat{\mathbf y}^T; \hat{\mathbf z}^T]$
map ECI components to RIC components. The frame rotates with angular
velocity $\boldsymbol\omega = \mathbf h_c/r_c^2$ (two-body chief; from
$h = r^2\dot\nu$, Vallado Eq. 1-18). The relative velocity **seen in the
rotating frame** follows from the transport theorem (Vallado §3.4.2,
Eqs. 3-25 and 3-26):

$$ \dot{\boldsymbol\rho}\big|_{RIC} = \dot{\boldsymbol\rho}\big|_{N} - \boldsymbol\omega\times\boldsymbol\rho, \qquad \boldsymbol\rho = \mathbf r_d - \mathbf r_c . $$

Forgetting the $\boldsymbol\omega\times\boldsymbol\rho$ term is the most
common bug. At 1 km separation in LEO it is about 1 m/s: large.

### The Clohessy–Wiltshire equations

Linearise the two-body motion of the deputy about a **circular** chief
orbit with mean motion $n = \sqrt{\mu/a^3}$. For separations much smaller
than the orbit radius (Vallado §6.8, Hill's or Clohessy–Wiltshire
equations, with no thrust):

$$ \ddot x - 3n^2x - 2n\dot y = 0, \qquad \ddot y + 2n\dot x = 0, \qquad \ddot z + n^2z = 0 . $$

The $2n$ terms are Coriolis terms. The $3n^2x$ term combines the
linearised gravity difference ($2n^2x$) and the centripetal term ($n^2x$)
(Vallado p. 393). Cross-track motion is a separate harmonic oscillator.
In-plane motion is coupled (Vallado §6.8.1).

The equations are linear and time-invariant, so the solution is
$\mathbf x(t) = \Phi(t)\,\mathbf x_0$ with $\Phi(t) = e^{At}$, written in
closed form with $\sin nt$ and $\cos nt$ (you derive the radial row in
D7). Key facts that come out of it:

* The in-track position has a term linear in $t$: the **secular drift**
  (Vallado §6.8.1–6.8.2). One condition on $\dot y_0$ removes it (D8).
  Without it, the deputy drifts away.
* A deputy on a **lower** circular orbit moves **ahead** (it has the
  shorter period; NASA TM-78668, p. 41). Phasing orbits use this idea
  (Vallado §6.6.1).
* The derivation assumes satellites within a few km, a circular target and
  no external forces (Vallado p. 411). For eccentric targets, use the
  Tschauner–Hempel equations, whose transition matrix Yamanaka and
  Ankersen gave in closed form (Vazquez et al., arXiv:1511.00869, §3).
  Perturbations (for example drag and J2) need extended models or a
  nonlinear propagation (Vallado §6.8.3).

### Two-impulse targeting

Split $\Phi$ into $3\times3$ blocks:
$\Phi = \begin{bmatrix}\Phi_{rr} & \Phi_{rv}\\ \Phi_{vr} & \Phi_{vv}\end{bmatrix}$.
To reach the position $\mathbf r_f$ after $t_f$, you need the initial
relative velocity $\mathbf v_0^+$ with
$\mathbf r_f = \Phi_{rr}\mathbf r_0 + \Phi_{rv}\mathbf v_0^+$. The first
burn is $\mathbf v_0^+ - \mathbf v_0$. The second burn cancels the arrival
velocity (Vallado solves the same problem in §6.8.2). Look at
$\det\Phi_{rv}$ as a function of $t_f$: some times of flight make the
problem singular (one is a full orbit). Avoid them.

```python
from gnclab import try_it
try_it("m08.cw")   # quick check: the answer and the reason come after
```

### Execution errors and Monte Carlo

A thruster never gives exactly the commanded $\Delta\mathbf v$: the thrust
profile is never ideal (Vallado §8.6.5, p. 591). This module uses a
simple error model with two independent parts:

* **magnitude**: $|\Delta\mathbf v_{act}| = (1+\epsilon)|\Delta\mathbf v|$, $\epsilon\sim N(0,\sigma_m)$;
* **pointing**: the direction tilts by a small rotation vector
  $a\,\mathbf e_1 + b\,\mathbf e_2$ perpendicular to $\Delta\mathbf v$,
  with $a, b\sim N(0,\sigma_a)$.

To first order (expand the rotation for small angles) the error vector
has covariance

$$ P_{\Delta v} = |\Delta\mathbf v|^2\left(\sigma_m^2\,\hat{\mathbf d}\hat{\mathbf d}^T + \sigma_a^2(I - \hat{\mathbf d}\hat{\mathbf d}^T)\right), \qquad \hat{\mathbf d} = \Delta\mathbf v/|\Delta\mathbf v| . $$

Because CW is linear, a velocity error at $t = 0$ maps exactly to a
position error at $t_f$ through $\Phi_{rv}$; the same idea propagates an
error covariance with the STM (Vallado §10.8.4). That is **linear
covariance analysis**. A **Monte Carlo** samples the errors, runs the (possibly
nonlinear) simulation many times, and computes statistics. Use both: the
linear result checks the Monte Carlo, and the Monte Carlo checks the
linearisation.

A Monte Carlo must include every effect that is important to the
outcome (Hanson & Beard, §2, p. 9; reference below). Execution errors
are one. Navigation errors are another: all burns are computed from the
navigated state, so no trajectory is free of errors (NASA TM-78668,
p. 9). This lesson models execution errors only.

### How many runs?

Monte Carlo statistics are random too (Hanson & Beard, NASA/TP-2010-216447,
"Applying Monte Carlo Simulation to Launch Vehicle Design and
Requirements Analysis").

* A mean from $N$ samples has standard error $\sigma/\sqrt N$ (Hanson &
  Beard, pp. 2 and 21).
* A failure probability estimated as $\hat p = k/N$: the count $k$ is
  binomial with variance $Np(1-p)$ (Hanson & Beard, Eqs. 24–25), so the
  standard error of $\hat p$ is about $\sqrt{\hat p(1-\hat p)/N}$.
* **Zero failures in $N$ runs.** If the true failure probability were
  $p$, all $N$ runs succeed with probability $(1-p)^N$ (Hanson & Beard,
  Eq. 26). To claim $p < p_{max}$ with confidence $c$, you need
  $(1-p_{max})^N \le 1-c$, so $p_{max} \approx -\ln(1-c)/N$ (their
  example: $\ln 10/N$ for 90 %). For 95 % this gives the *rule of three*:
  $N \approx 3/p_{max}$, because $\ln 20 \approx 3$.
* **Percentiles** (for example the 99th percentile of total
  $\Delta v$ for the budget) have their own uncertainty. Order statistics
  give the number of runs for a stated confidence (Hanson & Beard,
  §1.3 and appendix B).

Always fix and record the random seed: reusing the seed regenerates the
whole sequence, which makes runs repeatable (Hanson & Beard, p. 29). A
Monte Carlo that cannot be repeated cannot be reviewed.

```python
from gnclab import try_it
try_it("m08.monte-carlo")   # quick check: the answer and the reason come after
```

---

## See it

Move the sliders. Find: a closed relative orbit (no drift), a pure drift
(lower orbit), a V-bar hold point, and a "football" around the target.

```python
%matplotlib inline
from gnclab.viz_m08 import cw_explorer
cw_explorer()
```

---

## Do it

Implement the **Lesson 5** functions: `eci_to_ric`, `cw_stm`,
`cw_two_impulse`, `execution_error_samples`, `execution_error_cov`,
`miss_covariance`, `samples_for_zero_failures`.

```python
from gnclab import check
check("m08.L5")
```

## See it — with your own code

Monte Carlo of a two-impulse transfer from 2 km behind the target to
100 m behind it, with 2 % magnitude and 1 deg pointing errors on the
first burn. Compare the sample covariance of the arrival miss with your
linear covariance.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m08_flightdyn as fd

n = np.sqrt(fd.MU_EARTH / (fd.R_EARTH + 400e3) ** 3)
x0 = np.array([0.0, -2000.0, 0.0, 0.0, 0.0, 0.0])
rf = np.array([0.0, -100.0, 0.0])
tof = 0.4 * 2 * np.pi / n
dv1, dv2 = fd.cw_two_impulse(x0, rf, n, tof)
print("dv1 =", dv1, "dv2 =", dv2, "total", np.linalg.norm(dv1) + np.linalg.norm(dv2), "m/s")

rng = np.random.default_rng(2024)
S = fd.execution_error_samples(dv1, 0.02, np.radians(1.0), 5000, rng)
Phi = fd.cw_stm(n, tof)
miss = np.array([(Phi @ (x0 + np.r_[0, 0, 0, s]))[:3] - rf for s in S])
P_lin = fd.miss_covariance(n, tof, fd.execution_error_cov(dv1, 0.02, np.radians(1.0)))
print("MC 1-sigma (m):    ", np.sqrt(np.diag(np.cov(miss.T))))
print("linear 1-sigma (m):", np.sqrt(np.diag(P_lin)))
print("99th percentile of |miss| (m):", np.percentile(np.linalg.norm(miss, axis=1), 99))
plt.plot(miss[:, 1], miss[:, 0], ".", ms=2)
plt.xlabel("in-track miss (m)")
plt.ylabel("radial miss (m)")
plt.axis("equal")
plt.show()
```

How many samples would you need to claim, with 95 % confidence, that the
miss exceeds 20 m in less than 1 % of cases? Use your
`samples_for_zero_failures`, then think about what happens if some runs
do fail.

---

## Derive it (paper first)

**D7.** Solve the CW equations. Give $x(t)$ in terms of `n`, `t`, `x0`,
`vx0`, `vy0`. (Hint: integrate the $y$ equation once and substitute.)

**D8.** Give the $\dot y_0$ that removes the secular drift.

```python
from gnclab import derive
derive("m08.D7", "...")   # symbols: n, t, x0, vx0, vy0
derive("m08.D8", "...")   # symbols: n, x0
```

---

## Drill it

`gnclab drill m08.L5` in a terminal. Then the module is ready for
`gnclab next`, which leads you to the project and the exam.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m08.L5`.

1. A colleague's relative velocities differ from yours by about 1 m/s at
   1 km range. What do you check first?
2. Why does a lower orbit move ahead, although "lower" means "behind" in
   the radial direction?
3. Your Monte Carlo shows zero failures in 300 runs. What can you claim?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m08.L5`. It comes back at your next review.

## Go deeper (optional)

* Vallado, Chapter 6 (relative motion, Hill's equations).
* W. Fehse, "Automated Rendezvous and Docking of Spacecraft" (approach
  strategies, safety; check which LVLH axis convention it uses).
* W. I. Hall, "An introduction to Shuttle/LDEF retrieval operations: the
  R-bar approach option", NASA TM-78668, 1978 (open on ntrs.nasa.gov).
* Schaub & Junkins, "Analytical Mechanics of Space Systems", chapter on
  spacecraft formation flying (relative orbit elements).
