# M09 · L3 — Convex powered-descent guidance

**Read:** ~10 min · **Work:** 3–4 h · **Grader:** `gnclab check m09.L3`

**After this lesson you can:**

1. Convexify the non-convex thrust bound without loss (Açıkmeşe & Ploen 2007).
2. Discretise exactly with a zero-order hold and solve a minimum-fuel SOCP with cvxpy.
3. Search the time of flight and compare the fuel with polynomial guidance.

---

## Read

### The real problem

Lesson 2 ignored the engine. A real engine has a **minimum** and a
**maximum** thrust, and propellant is what you pay. The minimum-fuel
landing problem (axis 3 up, landing site at the origin) is:

$$ \min \int_0^{t_f}\|\mathbf T\|\,dt \quad\text{s.t.}\quad \ddot{\mathbf r} = \frac{\mathbf T}{m} + \mathbf g,\quad \dot m = -\alpha\|\mathbf T\|,\quad 0 < \rho_1 \le \|\mathbf T\| \le \rho_2 , $$

with $\alpha = 1/(I_{sp}g_0)$, $\mathbf r(t_f) = 0$, $\mathbf v(t_f) = 0$,
$m(t_f) \ge m_{dry}$, and a **glide slope**: the lander stays inside a cone
above the site, $r_3 \ge \tan(\gamma_{gs})\,\|(r_1, r_2)\|$.

Two parts are non-convex:

* The set $\rho_1 \le \|\mathbf T\| \le \rho_2$ is a **spherical shell**.
  The line between two feasible thrust vectors can pass through the hole.
* The dynamics divide by the mass, which is itself a state.

A convex problem has one global optimum and solvers find it reliably, in a
bounded number of iterations. That is the reason for the work below.

### Step 1: relax with a slack

Add a slack $\Gamma$ and replace the shell by

$$ \|\mathbf T\| \le \Gamma, \qquad \rho_1 \le \Gamma \le \rho_2, \qquad \dot m = -\alpha\Gamma, \qquad \min\int\Gamma\,dt . $$

This set is larger: it allows $\|\mathbf T\| < \Gamma$, with "wasted"
propellant. Açıkmeşe and Ploen (2007) proved that the optimum of the
relaxed problem still has $\|\mathbf T\| = \Gamma$. So the relaxation is
**lossless**: its solution solves the original problem. The grader checks
this property on your solution.

### Step 2: change variables

Define $\mathbf u = \mathbf T/m$, $\sigma = \Gamma/m$ and $z = \ln m$. Then

$$ \ddot{\mathbf r} = \mathbf u + \mathbf g, \qquad \dot z = -\alpha\sigma, \qquad \|\mathbf u\| \le \sigma, \qquad \rho_1 e^{-z} \le \sigma \le \rho_2 e^{-z} . $$

The dynamics are now **linear**. The cost $\int\Gamma = \int\sigma\,m$ is
not, but minimum fuel is the same as maximum $z(t_f)$, and
$z(t_f) = z(0) - \alpha\int\sigma\,dt$. So minimise $\int\sigma\,dt$.

Only the bounds $\rho e^{-z}$ remain. The upper bound
$\sigma \le \rho_2 e^{-z}$ is not a convex set (it lies below a convex
function). The lower bound is convex, but it needs an exponential cone, not
a second-order cone. Replace $e^{-z}$ in both by Taylor polynomials about a
**reference** log-mass $z_0(t)$, the mass at full thrust (derivation
**D6**):

* lower bound: second order (derivation **D5**). The result is convex in
  $z$, so "$\sigma \ge$ quadratic" is a second-order cone constraint.
* upper bound: first order, $\sigma \le \rho_2 e^{-z_0}[1 - (z - z_0)]$.
  This is linear.

Both approximations are **conservative**: they never allow a thrust outside
$[\rho_1, \rho_2]$. Prove it for yourself with the sign of the Taylor
remainder, for $z \ge z_0$. Add the bounds
$\ln(m_{wet} - \alpha\rho_2 t) \le z \le \ln(m_{wet} - \alpha\rho_1 t)$,
which follow from the thrust limits.

### Step 3: discretise

Split $[0, t_f]$ into $N$ equal intervals. Hold $\mathbf u$ and $\sigma$
constant on each interval (zero-order hold, ZOH). With
$\mathbf w = \mathbf u + \mathbf g$ constant, the double integrator has an
**exact** discrete form

$$ \mathbf x_{k+1} = A\,\mathbf x_k + B\,\mathbf w_k, \qquad \mathbf x = [\mathbf r;\mathbf v] . $$

Find $A$ and $B$ yourself (`zoh_discretize`); the grader compares them with
a matrix exponential. Forward Euler is not exact. The log-mass update
$z_{k+1} = z_k - \alpha\sigma_k\Delta t$ is exact too.

Impose the cone, thrust and glide-slope constraints at the nodes. Between
nodes the path can cut slightly through a constraint. Finer grids reduce
this.

Now you have a **second-order cone program** (SOCP). In cvxpy, write the
variables, the constraints as lists, `cp.Minimize(cp.sum(sigma))`, and
call `solve()`. Check `prob.status`: if it is not optimal, $t_f$ is
infeasible (or the solver failed); return `None`.

### Step 4: time of flight

$t_f$ is fixed inside the SOCP. Too short: the thrust limit makes it
infeasible. Too long: gravity losses grow. Fuel as a function of $t_f$ is
usually unimodal in practice. Use a coarse grid and a golden-section search
on the bracket. Every evaluation is a full solve, so count your solves.

### What the answer looks like

The minimum-fuel thrust magnitude has a **max–min–max** shape: the throttle
sits on its bounds most of the time. Compare this with Lesson 2: the
minimum-energy profile is smooth and uses more fuel for the same $t_f$, but
it has margins left for disturbances. That trade is the subject of the
module project.

---

## Do it

Implement the **Lesson 3** functions: `zoh_discretize`, `solve_pdg`,
`tof_search`. Start with a small $N$ (10) while you debug.

```python
from gnclab import check
check("m09.L3")
```

## See it — with your own code

Plot the thrust magnitude, the throttle bounds, and the glide-slope margin
of your solution. Then plot fuel against $t_f$.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m09_guidance as gd

P = dict(g=[0, 0, -3.7114], m_wet=1905.0, m_dry=1505.0, isp=225.0, g0=9.80665,
         T_min=4972.0, T_max=13258.0, r0=[2000.0, 500.0, 1500.0],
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

1. Why is $\rho_1 \le \|\mathbf T\|$ non-convex? What does "lossless" mean?
2. Why minimise $\int\sigma\,dt$ and not $\int\Gamma\,dt$ after the change of variables?
3. Your solver says "infeasible" for $t_f = 30$ s. Give two possible physical reasons.

## Go deeper (optional)

* B. Açıkmeşe and S. R. Ploen, "Convex Programming Approach to Powered
  Descent Guidance for Mars Landing", *J. Guidance, Control, and Dynamics*,
  2007.
* S. Boyd and L. Vandenberghe, *Convex Optimization* (free online),
  chapter 4, section on second-order cone programming.
