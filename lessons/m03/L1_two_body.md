# M03 · L1 — The two-body problem

**Read:** ~10 min · **Work:** 60–90 min · **Grader:** `gnclab check m03.L1`

**After this lesson you can:**

1. Write the two-body equation of motion and integrate it.
2. Compute and use the integrals: angular momentum, energy, eccentricity vector.
3. Calculate radius, speed and period with the conic equation, vis-viva and Kepler's third law.

---

## Read

### The model

Two point masses attract each other by Newton's law of gravitation. Write
$\mathbf r$ for the position of the satellite relative to the Earth's
centre. The relative motion obeys

$$ \ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r, \qquad r = \|\mathbf r\|, \qquad \mu = G(m_1 + m_2) \approx GM_\oplus . $$

(Vallado §1.3, Eqs. 1-13, 1-14, 1-28.) The satellite mass is negligible,
so $\mu$ is the Earth's gravitational parameter (Vallado §1.3.1). This
course uses SI units and these Earth constants (WGS-84/EGM-96 values from
the constants table inside Vallado's back cover):

| Constant | Value | Use |
| --- | --- | --- |
| $\mu$ | 3.986004418e14 m³/s² | gravity |
| $R_E$ | 6378137.0 m | equatorial radius (WGS-84 $a$) |
| $J_2$ | 1.08262668e-3 | oblateness ($= -\sqrt5\,\bar C_{2,0}$); ignored here, used in Module 4 |

Real orbits feel $J_2$, drag, the Sun and the Moon. The two-body problem
ignores all of them. It is still the starting point: Cowell's formulation
adds the perturbing accelerations to the two-body acceleration (Vallado
§8.4, Eq. 8-3). Not every perturbation is small; drag during re-entry,
for example, is not (Vallado §8.2).

For a numerical integrator, write the motion as six first-order ODEs:
$\mathbf x = [\mathbf r;\ \mathbf v]$, $\dot{\mathbf x} = [\mathbf v;\ -\mu\mathbf r/r^3]$
(Vallado §8.4, p. 526).

### Three integrals of motion

**Angular momentum.** The force is central (parallel to $\mathbf r$), so
the specific angular momentum

$$ \mathbf h = \mathbf r\times\mathbf v $$

is constant (Vallado §1.3.2, Eq. 1-15). Consequence: $\mathbf r$ and
$\mathbf v$ always stay in the plane perpendicular to $\mathbf h$. The
orbit is planar.

**Energy.** Gravity is conservative, so the specific mechanical energy

$$ \varepsilon = \frac{v^2}{2} - \frac{\mu}{r} $$

is constant (units J/kg = m²/s²; Vallado §1.3.3, Eq. 1-20 with $c = 0$).

**Eccentricity vector.** Special to the $1/r^2$ law:

$$ \mathbf e = \frac{\mathbf v\times\mathbf h}{\mu} - \frac{\mathbf r}{r} $$

is constant. It lies in the orbit plane and points to **periapsis**, the
closest point. Its magnitude $e$ is the eccentricity (Vallado §1.3.4
and §2.4.1). Show for yourself
that $\dot{\mathbf e} = 0$ (use $\dot{\mathbf h} = 0$ and
$\ddot{\mathbf r} = -\mu\mathbf r/r^3$).

A constant $\mathbf e$ means that the orbit does not turn in its plane.
Under $J_2$ (Module 4) the line of apsides turns (Vallado §9.6.1, p. 660),
so $\mathbf e$ turns. Watching it is a good way to see perturbations.

### The conic equation

Take the dot product of $\mathbf e$ with $\mathbf r$ and call the angle
between them the **true anomaly** $\nu$. One line of algebra gives

$$ r = \frac{p}{1 + e\cos\nu}, \qquad p = \frac{h^2}{\mu} . $$

This is the polar form of a conic section with the Earth at the primary
focus (Vallado §1.3.4, Eqs. 1-19, 1-24). $p$ is the semi-latus rectum
(Vallado: *semiparameter*), the radius at $\nu = 90°$.

| $e$ | Conic | Energy | Semi-major axis $a = -\mu/(2\varepsilon)$ |
| --- | --- | --- | --- |
| 0 | circle | $< 0$ | $a = r$ |
| $0 < e < 1$ | ellipse | $< 0$ | $a > 0$ |
| 1 | parabola | $= 0$ | infinite |
| $> 1$ | hyperbola | $> 0$ | $a < 0$ (Vallado's convention too) |

(Vallado Table 1-1, §1.3.6 and §2.2.3.)

For all conics except the parabola, $p = a(1 - e^2)$ (Vallado Eq. 1-19).
For an ellipse, periapsis and apoapsis radii are $r_p = a(1 - e)$ and
$r_a = a(1 + e)$ (Vallado Eq. 2-75). For a hyperbola $r_p = a(1-e)$ is
still right (both factors are negative). The true anomaly of a hyperbola
is limited to $|\nu| < \nu_\infty = \arccos(-1/e)$, the asymptote
direction (Vallado Eq. 2-29, Table 2-1).

```python
from gnclab import try_it
try_it("m03.conics")   # quick check: the answer and the reason come after
```

### Vis-viva, period, escape

Energy depends only on $a$: $\varepsilon = -\mu/(2a)$ (Vallado §1.3.3).
Combine this with the definition of $\varepsilon$ and you get the
**vis-viva** equation for the speed at any radius (derive it: D1).
Special cases (Vallado §1.3.3 and §1.3.6):

* circular speed $v_c = \sqrt{\mu/r}$ (Eq. 1-33; about 7.7 km/s at
  $r$ = 6778 km),
* escape speed $v_{esc} = \sqrt{2\mu/r} = \sqrt2\,v_c$ (Eq. 1-34),
* hyperbolic excess speed $v_\infty$, with $v_\infty^2 = -\mu/a$, so
  $v^2 = v_{esc}^2 + v_\infty^2$.

**Kepler's third law** gives the period of an ellipse:

$$ T = 2\pi\sqrt{\frac{a^3}{\mu}} . $$

It depends on $a$ only, not on $e$ (Vallado §1.3.5, Eq. 1-26). An open
orbit is not closed, so it has no period (Vallado p. 33).

```python
from gnclab import try_it
try_it("m03.energy", "m03.period")   # quick check: the answer and the reason come after
```

### Integrate, then check the invariants

`scipy.integrate.solve_ivp` integrates $\dot{\mathbf x} = f(t, \mathbf x)$
for you. The integrator makes errors. You cannot see them in a plot of the
orbit, but you can see them in the invariants: $\varepsilon$, $\mathbf h$
and $\mathbf e$ must stay constant. Their drift is your error budget. A
constant change of $\varepsilon$ by a relative $\delta$ shifts $a$ by the same
relative $\delta$ and the period by $1.5\,\delta$ (differentiate the
energy–$a$ relation and Kepler's third law). Over many orbits this constant
offset becomes an along-track error that grows linearly in time. If the
energy error itself drifts, the mean-motion error drifts with it, and the
along-track error is its integral over time.

In this course, always state the integrator, the tolerances and the
invariant drift when you report a numerical propagation. Module 4 adds
perturbations, and then the two-body energy is no longer constant. You
need a trusted two-body baseline first. Vallado §8.8.1 discusses how to
verify a propagator against independent results.

---

## See it

Change the speed and the flight-path angle at $r_0 = 7000$ km. Watch the
energy sign, $a$ and $e$. Where does the ellipse become a hyperbola?

```python
%matplotlib inline
from gnclab.viz_m03 import conic_explorer
conic_explorer()
```

---

## Do it

Implement the **Lesson 1** functions in `workspace/m03_orbits.py`:
`two_body_rhs`, `angular_momentum`, `specific_energy`,
`eccentricity_vector`, `semi_major_axis`, `orbital_period`,
`vis_viva_speed`, `conic_radius`.

```python
from gnclab import check
check("m03.L1")
```

## See it — with your own code

Integrate a low Earth orbit (420 km altitude) for one day with your `two_body_rhs` and two
tolerances. Plot the relative energy error. Predict the shape of the curve
**before** you run the cell.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from workspace import m03_orbits as orb

r0 = np.array([orb.R_EARTH + 420e3, 0.0, 0.0])
v0 = np.array([0.0, 7.0e3, 3.5e3])
eps0 = orb.specific_energy(r0, v0)
fig, ax = plt.subplots(figsize=(7, 3.5))
for rtol in [1e-6, 1e-9]:
    sol = solve_ivp(orb.two_body_rhs, (0, 86400), np.r_[r0, v0], rtol=rtol, atol=rtol * 1e3,
                    t_eval=np.linspace(0, 86400, 500))
    eps = [orb.specific_energy(x[:3], x[3:]) for x in sol.y.T]
    ax.semilogy(sol.t / 3600, np.abs(np.array(eps) / eps0 - 1) + 1e-17, label=f"rtol = {rtol:g}")
ax.set(xlabel="time (h)", ylabel="|eps / eps0 - 1|", title="Energy drift of RK45")
ax.legend()
plt.show()
```

---

## Derive it (paper first)

**D1.** Vis-viva: give $v^2$ in terms of `mu`, `r` and `a`.

**D2.** Dot $\mathbf e$ with itself. Use $\mathbf v\perp\mathbf h$ and
$\mathbf r\cdot(\mathbf v\times\mathbf h) = h^2$. Give $|\mathbf e|$ in terms of
`mu`, `eps` and `h`.

```python
from gnclab import derive
derive("m03.D1", "...")   # symbols: mu, r, a
derive("m03.D2", "...")   # symbols: mu, eps, h
```

---

## Drill it

`gnclab drill m03.L1` in a terminal. The drills use km and km/s.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m03.L1`.

1. Why is the orbit planar? Why does it not precess?
2. Two orbits have the same $a$ but different $e$. Compare their periods
   and their energies.
3. Your propagator shows the energy drifting linearly. What happens to
   the along-track position after 100 orbits?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m03.L1`. It comes back at your next review.

## Go deeper (optional)

* Vallado, "Fundamentals of Astrodynamics and Applications", 4th ed.,
  §1.3 (two-body equation) and §2.4 (classical elements).
