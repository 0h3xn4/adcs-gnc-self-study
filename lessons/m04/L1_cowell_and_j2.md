# M04 · L1 — Cowell's method and the J2 acceleration

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m04.L1`

**After this lesson you can:**

1. Write the J2 acceleration in ECI as the gradient of a potential.
2. Propagate two-body + J2 with `solve_ivp` and justify `rtol` and `atol`.
3. State which quantities J2 conserves, and under which assumptions.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m04.L1")   # recall first: the answer and the reason come after
```

### Course constants

All of Module 4 uses these values (SI units). They are the WGS-84/EGM-96
values in Vallado's table of constants (Vallado, Constants and Conversions
table, inside back cover; Earth rotation rate: Vallado §3.2, p. 132).
The course $J_2$ comes from the table's normalized $\bar C_{2,0}$ with
Vallado Eq. 8-23, p. 547; it rounds to the table's $J_2 = 0.0010826267$.

| Symbol | Value | Meaning |
| --- | --- | --- |
| $\mu$ | 3.986004418e14 m³/s² | Earth gravitational parameter |
| $R$ (`R_E`) | 6378137.0 m | equatorial radius (WGS-84) |
| $J_2$ | 1.08262668e-3 | second zonal harmonic |
| $\omega_E$ | 7.292115e-5 rad/s | Earth rotation rate |

### Why perturbations

Module 3 solved the two-body problem: a point-mass Earth, Keplerian
ellipses, constant elements. Real orbits drift. Near Earth the largest
deviation comes from Earth's **oblateness**: the equatorial and polar
radii differ by about 21 km (Vallado §3.2.2, Fig. 3-2), and J2 is about
400 times larger than J3, the next zonal coefficient (Vallado,
Constants and Conversions table; the text of §8.6.1, p. 547 says
"almost 1000 times", which its own table does not support). The next is **atmospheric drag** (Lesson 3). For more distant
satellites, third bodies (Sun, Moon) and solar radiation pressure
dominate (Vallado §8.6.2, p. 551).

### Cowell's method

Cowell's method is the direct approach (Vallado §8.4). Write all
accelerations in an inertial frame and integrate the Cartesian state $\mathbf y = [\mathbf r;
\mathbf v]$:

$$ \dot{\mathbf r} = \mathbf v, \qquad \dot{\mathbf v} = -\frac{\mu}{r^3}\mathbf r + \mathbf a_{J_2}(\mathbf r) + \mathbf a_{\text{drag}} + \dots $$

It is simple and general. Every perturbation is one more term. The cost:
the state changes fast (one orbit in 90 minutes), so the integrator takes
many steps. Other methods integrate only the small deviation from a
Kepler orbit (Encke, Vallado §8.3) or the slowly changing elements
(variation of parameters, Vallado §9.3).

### The J2 potential

We use the **gravitational potential** $U$ with the sign convention
$\mathbf a = +\nabla U$ (Vallado §8.2 uses the same convention). For the
point mass, $U_0 = \mu/r$. Earth's oblateness adds the zonal term
(Vallado §8.6.1, Eq. 8-21, with $J_\ell = -C_{\ell,0}$)

$$ U_{J_2} = -\frac{\mu}{r}\,J_2\left(\frac{R}{r}\right)^2 P_2\!\left(\frac{z}{r}\right), \qquad P_2(x) = \tfrac12(3x^2 - 1). $$

Here $z/r = \sin\phi$, with $\phi$ the geocentric latitude, and $z$ is
measured along Earth's spin axis. The J2 acceleration is
$\mathbf a_{J_2} = \nabla U_{J_2}$. **Derive its three components
yourself** (D1 asks for the $z$ component). Two properties help you check
your result:

* Over the equator, $\mathbf a_{J_2}$ points **inward** with magnitude
  $\tfrac32 J_2 (R/r)^2\,\mu/r^2$. The bulge pulls harder.
* Over the poles, it points **outward** with twice that size.

Put numbers into the first property: over the equator at 500 km the J2
acceleration is about 1.4e-3 of point-mass gravity. That
looks small. But it acts in the same sense orbit after orbit, so the
effects accumulate (Lesson 2).

```python
from gnclab import try_it
try_it("m04.j2-accel")   # quick check: the answer and the reason come after
```

### Assumptions: what "ECI" means here

In this module the ECI $z$ axis is Earth's spin axis, and that axis is
**fixed in inertial space**. We neglect precession and nutation. General
precession is about 50″ per year, and nutation adds periodic terms of up
to about 17″ (Vallado §3.7, pp. 206–207). Over a few days we ignore this.
Earth rotates, but the zonal J2 field does not depend on longitude: it is
**symmetric about the spin axis** (Vallado §8.6.1, p. 547). A rotation
about $z$ does not change it. So in ECI the J2 potential does not depend
on time.

This is not true for the sectoral and tesseral harmonics (order
$m \ne 0$, for example $C_{2,2}$, $S_{2,2}$). They depend on longitude
and are fixed to the rotating Earth (Vallado §8.6.1, pp. 548–549), so
their potential is time-dependent in ECI.

### What is conserved

Two consequences follow from the assumptions above:

1. **Energy with the J2 potential.** Central-body gravity is a
   conservative force (Vallado §8.2, p. 521). Here it is also
   time-independent, so

   $$ E = \tfrac12 v^2 - U_0 - U_{J_2} $$

   is constant along every trajectory. The two-body energy
   $\tfrac12 v^2 - \mu/r$ is **not** constant: it oscillates every orbit.
   So the osculating semi-major axis oscillates too (by kilometres).
2. **The polar component $h_z$** of the angular momentum
   $\mathbf h = \mathbf r\times\mathbf v$. The field does not depend on
   longitude, so it exerts no torque about $z$ (check:
   $(\mathbf r\times\mathbf a)_z = \partial U/\partial\lambda = 0$ for
   $m = 0$, Vallado Eq. 8-25). The other components of $\mathbf h$ change:
   the orbit plane precesses.

With sectoral and tesseral harmonics the potential is time-dependent in
ECI, so this $E$ is no longer constant. Drag is non-conservative
(Vallado §8.6.2, p. 551): energy changes at the rate
$\mathbf v\cdot\mathbf a_{\text{drag}}$ (Lesson 3).

Conserved quantities are your best **independent test** of a propagator.
They need no reference solution.

```python
from gnclab import try_it
try_it("m04.j2-energy")   # quick check: the answer and the reason come after
```

### Tolerances: `rtol` and `atol`

`scipy.integrate.solve_ivp` keeps the local error estimate of each
component $y_k$ below `atol + rtol * |y_k|` (SciPy 1.18 documentation of
`solve_ivp`). Our state mixes metres (about 7e6) and metres per second
(about 7e3). The defaults are `rtol=1e-3`, `atol=1e-6` and method `RK45`
(same documentation); the tolerance study below shows how far they are
from what orbits need. Local errors also add up over thousands of steps,
and prediction errors usually grow fastest along the track (Vallado
§8.2, p. 520; §10.2.1, p. 747).

So: choose a high-order method, choose `rtol` and `atol`, then **verify**.
Halve both tolerances and see if the answer changes. Watch the drift of
$E$ and $h_z$. The grader asks for a position error below 5 m after one
day, for LEO and for a highly eccentric Molniya orbit. Near perigee of an
eccentric orbit the step size must shrink a lot. A variable-step method
does that by itself (Vallado §8.5, pp. 527 and 530), if the tolerance is
right.

---

## See it

Osculating elements under J2: short-period wiggles every orbit, a slow
secular drift of the node and the perigee, and no drift of $a$.

```python
%matplotlib inline
from gnclab.viz_m04 import j2_osculating_elements, energy_two_ways
j2_osculating_elements(h_km=700, e=0.01, i_deg=50, days=2)
energy_two_ways()
```

---

## Do it

Implement the **Lesson 1** functions: `accel_two_body`, `accel_j2`,
`energy_j2`, `deriv_j2`, `propagate`.

```python
from gnclab import check
check("m04.L1")
```

## See it — with your own code

A tolerance study. Before you run it, predict: how does the final
position error scale with `rtol` for `RK45` and for `DOP853`?

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from workspace import m04_perturbations as pert

r0 = np.array([pert.R_E + 500e3, 0.0, 0.0])
v0 = np.array([0.0, 7612.0 * np.cos(0.9), 7612.0 * np.sin(0.9)])
y0 = np.concatenate([r0, v0])
t = np.linspace(0.0, 86400.0, 5)
ref = pert.propagate(pert.deriv_j2, y0, t)

rtols = [1e-6, 1e-8, 1e-10, 1e-12]
fig, ax = plt.subplots(figsize=(6, 3.5))
for method in ["RK45", "DOP853"]:
    errs = []
    for rt in rtols:
        sol = solve_ivp(pert.deriv_j2, (0, t[-1]), y0, method=method, t_eval=t, rtol=rt, atol=1e-9)
        errs.append(np.linalg.norm(sol.y[:3, -1] - ref[-1, :3]))
    ax.loglog(rtols, errs, "o-", label=method)
ax.set(xlabel="rtol", ylabel="position error after 1 day (m)")
ax.legend()
plt.show()
E = [pert.energy_j2(y) for y in ref]
print("relative drift of energy_j2 over one day:", (max(E) - min(E)) / abs(E[0]))
```

---

## Derive it (paper first)

**D1.** Take the gradient of $U_{J_2}$. Give $a_z$ in terms of `x`, `y`,
`z`, `mu`, `J2`, `R`.

**D2.** Show that $E$ is constant along two-body + J2 motion
($\dot E = \mathbf v\cdot\dot{\mathbf v} - \nabla U\cdot\dot{\mathbf r}$).
Give the J2 term of $E$ (the term you add to $v^2/2 - \mu/r$) in terms of
`r`, `z`, `mu`, `J2`, `R`.

```python
from gnclab import derive
derive("m04.D1", "...")   # symbols: x, y, z, mu, J2, R
derive("m04.D2", "...")   # symbols: r, z, mu, J2, R
```

---

## Drill it

`gnclab drill m04.L1` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m04.L1`.

1. Why is $v^2/2 - \mu/r$ not constant under J2, while $h_z$ is?
2. Which assumption breaks energy conservation if you add $C_{2,2}$ and $S_{2,2}$?
3. How do you show that your propagator tolerances are good enough,
   without a reference solution?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m04.L1`. It comes back at your next review.

## Go deeper (optional)

* Vallado, "Fundamentals of Astrodynamics and Applications", 4th ed.,
  §8.2–8.6 (perturbations, Encke, Cowell, integrators, gravity field).
* Sources for every statement in this module: `sources/m04.md`.
