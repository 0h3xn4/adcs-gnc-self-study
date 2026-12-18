# M04 · L3 — Atmospheric drag and orbit lifetime

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m04.L3`

**After this lesson you can:**

1. Compute drag with an exponential atmosphere and a co-rotating air mass.
2. Derive the decay rate of a circular orbit and check it numerically.
3. Estimate an orbit lifetime and name its main uncertainties.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m04.L3")   # recall first: the answer and the reason come after
```

### The drag acceleration

A satellite in LEO flies through a very thin gas. The drag acceleration
is (Vallado §8.6.2, Eq. 8-28)

$$ \mathbf a_D = -\frac12\,\frac{\rho}{B}\,\|\mathbf v_{\text{rel}}\|\,\mathbf v_{\text{rel}}, \qquad B = \frac{m}{C_D A}. $$

* $\rho$: air density (kg/m³) at the satellite.
* $B$: the **ballistic coefficient** in kg/m². This course uses
  $B = m/(C_D A)$, as Vallado does. A large $B$ means little drag. Many
  organisations use the inverse, $C_D A/m$ (Vallado §8.6.2, p. 552).
  Always check.
* $C_D$: drag coefficient, often about 2.2 for satellites (flat-plate
  model); spheres have about 2.0–2.1 (Vallado §8.6.2, p. 551). $A$: the
  area normal to the velocity. For precise work $A$ needs the attitude
  (Vallado p. 552).
* $\mathbf v_{\text{rel}}$: velocity **relative to the air**. The
  atmosphere rotates with Earth, approximately:
  $\mathbf v_{\text{rel}} = \mathbf v - \boldsymbol\omega_E\times\mathbf r$,
  with $\boldsymbol\omega_E = [0, 0, \omega_E]$ in ECI (Vallado p. 552).

At the equator the air moves east at $\omega_E r \approx 0.5$ km/s. That is
about 6 % of the orbital speed. Winds come on top of this rotation
(Vallado p. 552); we ignore them.

### The course atmosphere

Real density depends on altitude, solar flux (the F10.7 index),
geomagnetic activity (Ap), local time, latitude and season (Vallado
§8.6.2, pp. 553–557). Models such as NRLMSIS-00, Jacchia–Bowman (JB-08)
and DTM capture this (Vallado Fig. 8-16). The 11-year solar cycle
strongly changes the incoming solar radiation and with it the density
(Vallado p. 555).

This course uses a simple **piecewise exponential** model. In band $k$,
for $h_{0,k}\le h < h_{0,k+1}$:

$$ \rho(h) = \rho_{0,k}\,\exp\!\left(-\frac{h - h_{0,k}}{H_k}\right). $$

$H_k$ is the **scale height**: the density falls by the factor $e$ over
$H_k$. Below the first row, use the first row's $\rho_0$ and $H$ in the
same formula (extrapolate). Above the last row, extrapolate with the last
row in the same way. The altitude is $h = \|\mathbf r\| - R$: a
spherical Earth.
(The polar radius is about 21 km smaller than the equatorial one, so
over the poles the true height above the ellipsoid is up to 21 km larger.
Vallado uses the height above the ellipsoid. We accept this error.) The
table is `ATMO_TABLE` in your workspace. It is the 100–1000 km part of
Vallado's exponential model (Vallado §8.6.2, Table 8-4):

| $h_0$ (km) | $\rho_0$ (kg/m³) | $H$ (km) | | $h_0$ (km) | $\rho_0$ (kg/m³) | $H$ (km) |
| --- | --- | --- | --- | --- | --- | --- |
| 100 | 5.297e-7 | 5.877 | | 350 | 9.518e-12 | 53.298 |
| 110 | 9.661e-8 | 7.263 | | 400 | 3.725e-12 | 58.515 |
| 120 | 2.438e-8 | 9.473 | | 450 | 1.585e-12 | 60.828 |
| 130 | 8.484e-9 | 12.636 | | 500 | 6.967e-13 | 63.822 |
| 140 | 3.845e-9 | 16.149 | | 600 | 1.454e-13 | 71.835 |
| 150 | 2.070e-9 | 22.523 | | 700 | 3.614e-14 | 88.667 |
| 180 | 5.464e-10 | 29.740 | | 800 | 1.170e-14 | 124.64 |
| 200 | 2.789e-10 | 37.105 | | 900 | 5.245e-15 | 181.05 |
| 250 | 7.248e-11 | 45.546 | | 1000 | 3.019e-15 | 268.00 |
| 300 | 2.418e-11 | 53.628 | | | | |

Vallado's source for these rows is CIRA-72 (with an exospheric
temperature of 1000 K above 500 km), and he calls the model a very simple
approach for general studies. In this course it is a definition, not a
substitute for a real model.

```python
from gnclab import try_it
try_it("m04.atmosphere", "m04.drag")   # quick check: the answer and the reason come after
```

### Energy and the drag paradox

Drag does negative work (Vallado §9.6.2, p. 676). With the J2 energy $E$
of Lesson 1,

$$ \dot E = \mathbf v\cdot\mathbf a_D . $$

That is a clean numerical check of your force model. For a near-circular
orbit, $E \approx -\mu/(2a)$, so $a$ decreases. **Derive $\dot a$
yourself** (D6): use $|\mathbf a_D| = \rho v^2/(2B)$ along $-\mathbf v$
(non-rotating air) and $v^2 = \mu/a$.

A surprise: as $a$ decreases, the circular speed $\sqrt{\mu/a}$
**increases**. Drag speeds the satellite up. This is the *drag paradox*
(Vallado §9.6.2, pp. 676–677, Table 9-3). In energy terms: as the orbit
shrinks, the potential energy drops by twice the energy that drag
removes, and the difference goes into kinetic energy.

The co-rotating air reduces $v_{\text{rel}}$ for prograde orbits. Vallado
(§9.6.2) gives the rotation factor $(1 - (r\omega_E/v)\cos i)^2$; for a
circular orbit $r\omega_E/v = \omega_E/n$. Put numbers in: about 0.88
for an equatorial orbit at 300 km, 1 for a polar one.

### Lifetime

For a near-circular orbit, the decay is slow compared with one
revolution. So treat the orbit as circular at every instant and
integrate

$$ t_{\text{life}} = \int_{a_{\text{end}}}^{a_0} \frac{da}{|\dot a(a)|}. $$

$\dot a$ grows fast as the orbit sinks into denser air: in Table 8-4 the
density rises by about six orders of magnitude from 1000 km down to
150 km. So most of the lifetime is spent near the start altitude, and the
exact end altitude matters little (check it with your own
`lifetime_circular`).

With one scale height $H$ and $\sqrt{\mu a}$ frozen, the integral has a
closed form (D7). It shows that the lifetime is roughly $H / |\dot a_0|$.

Lifetime predictions are uncertain. They depend heavily on the density
model and the predicted solar flux (Vallado §10.10.2, p. 833); $C_D$ and
the attitude-dependent area also enter. Give a range, not one number.
Space debris rules limit the post-mission lifetime in LEO: 25 years in
the IADC guidelines, and no more than 5 years under the newer US FCC rule
(Shukla & Sawant 2024, arXiv:2408.13562, §1).

```python
from gnclab import try_it
try_it("m04.decay")   # quick check: the answer and the reason come after
```

---

## See it

The course atmosphere on a log scale: almost straight lines, with a
slope that changes band by band.

```python
%matplotlib inline
from gnclab.viz_m04 import atmosphere_plot
from workspace.m04_perturbations import ATMO_TABLE
atmosphere_plot(ATMO_TABLE)
```

---

## Do it

Implement the **Lesson 3** functions: `density_exp`, `accel_drag`,
`deriv_j2_drag`, `decay_rate_circular`, `lifetime_circular`.

```python
from gnclab import check
check("m04.L3")
```

## See it — with your own code

Propagate a 300 km orbit with J2 and drag for one day. Average $a$ over
each revolution. Compare the slope with your analytic rate. Predict
first: is the numerical decay faster or slower, and why?

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m04_perturbations as pert
from gnclab.viz_m04 import osculating_elements

B, h0, inc = 50.0, 300e3, np.radians(51.6)
a0 = pert.R_E + h0
T = 2 * np.pi * np.sqrt(a0 ** 3 / pert.MU)
v0 = np.sqrt(pert.MU / a0)
y0 = np.array([a0, 0, 0, 0, v0 * np.cos(inc), v0 * np.sin(inc)])
n_rev, per_rev = 15, 50
t = np.arange(n_rev * per_rev) * T / per_rev
Y = pert.propagate(lambda tt, y: pert.deriv_j2_drag(tt, y, B), y0, t)
a = osculating_elements(Y)[0]
a_mean = a.reshape(n_rev, per_rev).mean(axis=1)
t_mid = t.reshape(n_rev, per_rev).mean(axis=1)
print("numerical da/dt: %.4f m/s" % np.polyfit(t_mid, a_mean, 1)[0])
print("analytic  da/dt: %.4f m/s" % pert.decay_rate_circular(h0, B))

hs = np.linspace(300e3, 700e3, 30)
fig, ax = plt.subplots(figsize=(6, 3.5))
for b in [20, 50, 150]:
    ax.semilogy(hs / 1e3, [pert.lifetime_circular(h, b) / 86400 / 365.25 for h in hs], label=f"B = {b}")
ax.set(xlabel="initial altitude (km)", ylabel="lifetime (years)")
ax.grid(alpha=0.3, which="both")
ax.legend()
plt.show()
```

---

## Derive it (paper first)

**D6.** From $E = -\mu/(2a)$ and $\dot E = \mathbf v\cdot\mathbf a_D$,
give $\dot a$ for a near-circular orbit (non-rotating air).

**D7.** Let $\rho = \rho_0\exp(-(a-a_0)/H)$ and freeze $\sqrt{\mu a}$ at
$\sqrt{\mu a_0}$. The orbit decays through many scale heights. Give the
lifetime.

```python
from gnclab import derive
derive("m04.D6", "...")   # symbols: rho, mu, a, B
derive("m04.D7", "...")   # symbols: rho0, mu, a0, B, H
```

---

## Drill it

`gnclab drill m04.L3` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m04.L3`.

1. Drag removes energy, but the satellite speeds up. Explain.
2. Your lifetime estimate is 6 years. What range would you report, and why?
3. Which is affected more by drag: a solar panel edge-on or face-on to
   the flow? How does that enter $B$?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m04.L3`. It comes back at your next review.

## Go deeper (optional)

* Vallado, "Fundamentals of Astrodynamics and Applications", 4th ed.,
  §8.6.2 (drag, density models, Table 8-4) and §9.6.2 (drag analysis,
  drag paradox, lifetime).
