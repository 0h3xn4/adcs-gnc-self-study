# M09 · L3 — Convex powered-descent guidance

**Read:** ~10 min · **Work:** 3–4 h · **Grader:** `gnclab check m09.L3`

**After this lesson you can:**

1. Convexify the non-convex thrust bound without loss (Açıkmeşe & Ploen 2007).
2. Discretise exactly with a zero-order hold and solve a minimum-fuel SOCP with cvxpy.
3. Search the time of flight and compare the fuel with polynomial guidance.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m09.L3")   # recall first: the answer and the reason come after
```

### The real problem

Lesson 2 treated the engine as one acceleration limit, checked after
the fact. A real engine has a **minimum** and a
**maximum** thrust (the lower bound comes from combustion stability;
Malyuta Survey, p. 20), and propellant is what you pay. The
minimum-fuel landing problem (axis 3 up, landing site at the origin) is
(Malyuta Survey, Problem 63; Malyuta Tutorial, Problem 95):

$$ \min \int_0^{t_f}\|\mathbf T\|\,dt \quad\text{s.t.}\quad \ddot{\mathbf r} = \frac{\mathbf T}{m} + \mathbf g,\quad \dot m = -\alpha\|\mathbf T\|,\quad 0 < \rho_1 \le \|\mathbf T\| \le \rho_2 , $$

with $\alpha = 1/(I_{sp}g_0)$, $\mathbf r(t_f) = 0$, $\mathbf v(t_f) = 0$,
$m(t_f) \ge m_{dry}$, and a **glide slope**: the lander stays inside a cone
above the site, $r_3 \ge \tan(\gamma_{gs})\,\|(r_1, r_2)\|$. Here
$\gamma_{gs}$ is the minimum elevation above the horizontal. The Malyuta
Tutorial (Eq. S9) measures its glide-slope angle from the vertical
instead: that angle is $90^\circ - \gamma_{gs}$. A glide slope keeps the
lander high enough during the approach and away from nearby terrain
(Malyuta Tutorial, p. 10).

Two parts are non-convex:

* The set $\rho_1 \le \|\mathbf T\| \le \rho_2$ is a **spherical shell**
  (an annulus in 2-D; Malyuta Tutorial, Fig. S1). The line between two
  feasible thrust vectors can pass through the hole.
* The dynamics divide by the mass, which is itself a state (Malyuta
  Tutorial, p. 45).

In a convex problem, every local minimum is a global minimum, and
interior-point solvers need a number of operations bounded by a polynomial
in the problem size (Malyuta Tutorial, pp. 3, 6). That is the reason for
the work below.

### Step 1: relax with a slack

Add a slack $\Gamma$ and replace the shell by

$$ \|\mathbf T\| \le \Gamma, \qquad \rho_1 \le \Gamma \le \rho_2, \qquad \dot m = -\alpha\Gamma, \qquad \min\int\Gamma\,dt . $$

This set is larger: it allows $\|\mathbf T\| < \Gamma$, with "wasted"
propellant. Açıkmeşe and Ploen (2007) proved, with the maximum principle,
that the optimum of the relaxed problem still has $\|\mathbf T\| = \Gamma$
(Malyuta Survey, pp. 20–21, Eqs. 37–38). So the relaxation is
**lossless**: its solution solves the original problem. The proof needs
conditions on the problem; the Malyuta Tutorial (rocket-landing
section) checks them
for a Mars example, for instance that the glide slope is active only at
isolated instants. The grader checks $\|\mathbf T\| = \Gamma$ on your
solution.

### Step 2: change variables

Define $\mathbf u = \mathbf T/m$, $\sigma = \Gamma/m$ and $z = \ln m$
(Malyuta Tutorial, Eqs. 98–100). The sources use other letters: their
slack is $\sigma$ (our $\Gamma$; Tutorial Eq. 97, Survey Eq. 38), and the
Tutorial's $\xi$ is our $\sigma$ (Eq. 98). Then

$$ \ddot{\mathbf r} = \mathbf u + \mathbf g, \qquad \dot z = -\alpha\sigma, \qquad \|\mathbf u\| \le \sigma, \qquad \rho_1 e^{-z} \le \sigma \le \rho_2 e^{-z} . $$

The dynamics are now **linear**. The cost $\int\Gamma = \int\sigma\,m$ is
not, but minimum fuel is the same as maximum $z(t_f)$, and
$z(t_f) = z(0) - \alpha\int\sigma\,dt$. So minimise $\int\sigma\,dt$.

Only the bounds $\rho e^{-z}$ remain. The lower bound is a convex
exponential cone, not a second-order cone (Malyuta Tutorial,
rocket-landing section).
To keep a second-order cone program, replace $e^{-z}$ in both bounds by
Taylor polynomials about a **reference** log-mass $z_0(t)$, the mass at
full thrust (derivation **D6**; Malyuta Tutorial, section "LCvx: 3-DoF
Fuel-Optimal Rocket Landing"):

* lower bound: second order (derivation **D5**). The result is convex in
  $z$, so "$\sigma \ge$ quadratic" is a second-order cone constraint.
* upper bound: first order, $\sigma \le \rho_2 e^{-z_0}[1 - (z - z_0)]$.
  This is linear.

Together with the bounds on $z$ below, both approximations are
**conservative**: they never allow a thrust outside $[\rho_1, \rho_2]$
(Malyuta Tutorial, rocket-landing section, citing Açıkmeşe & Ploen
2007, Lemma 2). Prove
it for yourself with the sign of the Taylor remainder, for $z \ge z_0$.
Add the bounds $z_0(t) \le z \le \ln(m_{wet} - \alpha\rho_1 t)$
(same section). Here $z_0(t)$ is the reference log-mass from above: the
log-mass of the lightest possible trajectory up to time $t$, burning at
full thrust from $m_{wet}$. Derive it in D6.

```python
from gnclab import try_it
try_it("m09.convexification")   # quick check: the answer and the reason come after
```

### Step 3: discretise

Split $[0, t_f]$ into $N$ equal intervals. Hold $\mathbf u$ and $\sigma$
constant on each interval (zero-order hold, ZOH). With
$\mathbf w = \mathbf u + \mathbf g$ constant, the double integrator has an
**exact** discrete form

$$ \mathbf x_{k+1} = A\,\mathbf x_k + B\,\mathbf w_k, \qquad \mathbf x = [\mathbf r;\mathbf v] . $$

Find $A$ and $B$ yourself (`zoh_discretize`); the grader compares them with
a matrix exponential. When the input is interpolated by a polynomial (a ZOH
is the constant case), the discrete states match the continuous ones at the
nodes (Malyuta Tutorial, p. 30). With $\dot z = -\alpha\sigma$ and
$\sigma$ constant on the interval, the log-mass update
$z_{k+1} = z_k - \alpha\sigma_k\Delta t$ is exact too.

Impose the cone, thrust and glide-slope constraints at the nodes. Between
nodes the path can cut slightly through a constraint ("clipping"). More
nodes reduce this (Malyuta Tutorial, p. 52).

Now you have a **second-order cone program** (SOCP). In cvxpy, write the
variables, the constraints as lists, `cp.Minimize(cp.sum(sigma))`, and
call `solve()`. Check `prob.status`: if it is not optimal, $t_f$ is
infeasible (or the solver failed); return `None`.

```python
from gnclab import try_it
try_it("m09.zoh-mass", "m09.glide-slope")   # quick check: the answer and the reason come after
```

### Step 4: time of flight

$t_f$ is fixed inside the SOCP. Too short a $t_f$ can make it infeasible
(the grader has such a case). Search $t_f$ outside the solver: Malyuta et
al. use a golden-section search, because the fuel is unimodal in $t_f$
(Malyuta Tutorial, p. 47, citing Blackmore et al. 2010; see also
Malyuta Survey, p. 20). Use a coarse grid, then golden-section
search on the bracket. Every evaluation is a full solve, so count your
solves.

### What the answer looks like

The minimum-fuel thrust magnitude has a **max–min–max** shape (Malyuta
Survey, p. 33, and Fig. 11, p. 34): the thrust is bang-bang, on its bounds
(Malyuta Tutorial, p. 47). Compare this with Lesson 2: the
minimum-energy law is not fuel-optimal and cannot handle constraints such
as thrust bounds and glide slope (Malyuta Survey, §3.1). How much
fuel and margin that costs is the subject of the module project.

---

## Do it

Implement the **Lesson 3** functions: `zoh_discretize`, `solve_pdg`,
`tof_search`. Start with a small $N$ (10) while you debug.

```python
from gnclab import check
check("m09.L3")
```

## See it — with your own code

The vehicle values (masses, $I_{sp}$, thrust bounds) are from the Mars
example of the Malyuta Tutorial (Eq. 108, p. 47). Gravity, the initial
state and the glide slope are the course's own numbers.

Plot the thrust magnitude, the throttle bounds, and the glide-slope margin
of your solution. Then plot fuel against $t_f$.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m09_guidance as gd

P = dict(g=[0, 0, -3.7114], m_wet=1905.0, m_dry=1505.0, isp=225.0, g0=9.80665,
         T_min=4971.0, T_max=13258.0, r0=[2000.0, 500.0, 1500.0],
         v0=[-75.0, 40.0, -10.0], glide_slope_deg=30.0)
sol = gd.solve_pdg(P, 45.0, 40)
if sol is None:
    print("no solution")
else:
    T = np.linalg.norm(sol["u"], axis=1) * np.exp(sol["z"][:-1])
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
    ax[0].step(sol["t"][:-1], T, where="post")
    ax[0].axhline(P["T_min"], ls="--", c="k"); ax[0].axhline(P["T_max"], ls="--", c="k")
    ax[0].set(xlabel="t (s)", ylabel="|T| (N)", title=f"fuel {sol['fuel']:.1f} kg")
    r = sol["r"]
    ax[1].plot(np.linalg.norm(r[:, :2], axis=1), r[:, 2], "o-", ms=3)
    d = np.linspace(0, np.linalg.norm(r[0, :2]), 10)
    ax[1].plot(d, np.tan(np.radians(P["glide_slope_deg"])) * d, "k--")
    ax[1].set(xlabel="horizontal distance (m)", ylabel="altitude (m)")
    plt.tight_layout(); plt.show()
```

---

## Derive it (paper first)

**D5.** Second-order Taylor polynomial of $\rho_1 e^{-z}$ about $z_0$.

**D6.** The reference log-mass $z_0(t)$ at full thrust $\rho_2$ from $m_{wet}$.

```python
from gnclab import derive
derive("m09.D5", "...")   # symbols: rho1, z, z0
derive("m09.D6", "...")   # symbols: m_wet, alpha, rho2, t
```

---

## Drill it

`gnclab drill m09.L3` in a terminal. Then the module project.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m09.L3`.

1. Why is $\rho_1 \le \|\mathbf T\|$ non-convex? What does "lossless" mean?
2. Why minimise $\int\sigma\,dt$ and not $\int\Gamma\,dt$ after the change of variables?
3. Your solver says "infeasible" for $t_f = 30$ s. Give two possible physical reasons.

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m09.L3`. It comes back at your next review.

## Sources and further reading

All statements in this lesson are checked in `sources/m09.md`.

* D. Malyuta, T. P. Reynolds, M. Szmuk, T. Lew, R. Bonalli, M. Pavone,
  B. Açıkmeşe, "Convex Optimization for Trajectory Generation",
  arXiv:2106.09125, 2021 ("Malyuta Tutorial"): Part I (lossless
  convexification) and the rocket-landing example in Part III, pp. 44–47.
* D. Malyuta, Y. Yu, P. Elango, B. Açıkmeşe, "Advances in Trajectory
  Optimization for Space Vehicle Control", arXiv:2108.02335, 2021
  ("Malyuta Survey"), §2.3
  and §3.
* The original paper (not open; cited through the two above): B. Açıkmeşe
  and S. R. Ploen, "Convex Programming Approach to Powered Descent
  Guidance for Mars Landing", *J. Guidance, Control, and Dynamics* 30(5),
  2007.
