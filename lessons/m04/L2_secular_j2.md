# M04 · L2 — Secular J2 effects and Sun-synchronous orbits

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m04.L2`

**After this lesson you can:**

1. Use the mean-element rates of RAAN, argument of perigee and mean anomaly.
2. Design a Sun-synchronous orbit and explain the critical inclination.
3. Measure secular rates from a numerical propagation and compare.

---

## Read

### Osculating and mean elements

Convert any state $(\mathbf r, \mathbf v)$ to classical elements with the
two-body formulas of Module 3. The result is the set of **osculating**
elements: the Kepler orbit that touches the true path at that instant.
Under J2 they oscillate. In the Lesson 1 picture, the osculating $a$ swings
by kilometres every orbit.

Separate three kinds of change:

* **short-period**: period of one orbit (or half an orbit);
* **long-period**: period of the perigee rotation (weeks to months);
* **secular**: a steady drift that grows without bound.

**Mean elements** are averaged elements: the short-period terms (and, in
some theories, the long-period terms) are removed. Analytic theories
(Kozai, Brouwer) define them precisely, and their definitions differ at
order $J_2$. The rates below are **first order in $J_2$** and use mean
$a$, $e$, $i$. For a check against a numerical propagation, a first-order
mean element is good enough: average the osculating value over whole
orbits.

### The averaged disturbing function

Average $U_{J_2}$ over one orbit (over the mean anomaly $M$). With
$\eta = \sqrt{1-e^2}$, the result is

$$ \bar R = \frac{\mu J_2 R^2}{4a^3\eta^3}\left(2 - 3\sin^2 i\right). $$

It depends on $a$, $e$, $i$ only. Lagrange's planetary equations turn a
disturbing function into element rates. Since $\bar R$ does not contain
$M$, the mean $a$ does not change: **J2 has no secular effect on $a$, $e$
or $i$.** The angles drift. For the node, the Lagrange equation is

$$ \dot\Omega = \frac{1}{n a^2\eta\,\sin i}\,\frac{\partial \bar R}{\partial i}. $$

**Work out $\dot\Omega$ yourself** (D3). Write it with $n$, $J_2$,
$(R/p)^2$ and $\cos i$, where $p = a(1-e^2)$. The other two rates are

$$ \dot\omega = \tfrac34\,n J_2\left(\frac{R}{p}\right)^2\left(5\cos^2 i - 1\right), \qquad
   \dot M = n\left[1 + \tfrac34 J_2\left(\frac{R}{p}\right)^2 \eta\,\left(3\cos^2 i - 1\right)\right]. $$

Here $n = \sqrt{\mu/a^3}$ with the mean $a$ (Brouwer's definition). In
low LEO the node moves by several degrees per day. That is large. The
ISS orbit plane (400 km, 51.6°) turns once in about 70 days.

### Sun-synchronous orbits

The mean Sun moves eastward along the ecliptic by 360° per tropical year
(365.2422 days): $\dot\Omega_\odot = 1.991\times10^{-7}$ rad/s
= 0.9856°/day. In the workspace this is `SUN_RATE`.

If $\dot\Omega = \dot\Omega_\odot$, the orbit plane keeps the same angle to
the Sun all year. The **local time of the ascending node** (LTAN) stays
fixed. Earth-observation missions want this: the same lighting on every
pass, and steady power and thermal conditions. A "10:30 descending"
orbit crosses the equator going south at 10:30 local time, every day.

$\dot\Omega$ must be positive. So $\cos i < 0$: the orbit is
**retrograde**, about 97–98° in LEO. **Solve for $i$ yourself** (D4).

Drag lowers $a$ slowly (Lesson 3). Then $\dot\Omega$ changes, and the
LTAN drifts. Missions correct this with in-plane manoeuvres, or they bias
the initial inclination so that the drift cancels over the mission.

### Critical inclination

$\dot\omega = 0$ where $5\cos^2 i = 1$: at $i = 63.43°$ and $116.57°$.
At this **critical inclination** the line of apsides does not turn. The
Russian Molniya orbits use it. Their apogee stays over the northern
hemisphere for years.

### Frozen orbits (the idea)

The odd zonal harmonic $J_3$ (Earth: $J_3 \approx -2.5327\times10^{-6}$)
makes the north–south asymmetry. With J2 and J3, the mean eccentricity
vector $(e\cos\omega, e\sin\omega)$ turns on a small circle. The centre
of that circle is a fixed point: the **frozen orbit**. To first order in
$e$, and away from the critical inclination, it is at

$$ \omega = 90°, \qquad e_f = -\frac{J_3}{2J_2}\frac{R}{a}\sin i \;\approx\; 10^{-3}\text{ in LEO}. $$

A frozen orbit has the same altitude over a given latitude on every
pass. Altimetry and imaging missions use this. Note: the frozen
condition is on the **mean** $e$ and $\omega$. If you put
$e_{\text{osc}} = e_f$ into a propagator, the short-period terms (also of
order $10^{-3}$) put you far from the fixed point.

### Measuring a secular rate

A numerical propagation gives osculating angles: wrapped to $[0, 2\pi)$
or $(-\pi, \pi]$, and with short-period ripple. To measure the secular
rate, first make the angle continuous, then fit a straight line. Over
many orbits the ripple averages out. You implement this as
`secular_rate_fit`.

---

## See it

Move the slider. Watch the Sun-synchronous inclination grow with altitude.

```python
%matplotlib inline
from gnclab.viz_m04 import sun_sync_curve
sun_sync_curve()
```

---

## Do it

Implement the **Lesson 2** functions: `j2_secular_rates`,
`sun_sync_inclination`, `secular_rate_fit`.

```python
from gnclab import check
check("m04.L2")
```

## See it — with your own code

Propagate five days with your Lesson 1 code. Fit the node and perigee
rates. Compare them with your formulas.

```python
import numpy as np
from workspace import m04_perturbations as pert
from gnclab.viz_m04 import osculating_elements

a0, e0, i0 = 7000e3, 0.1, np.radians(45)
p = a0 * (1 - e0 ** 2)
r0 = np.array([p / (1 + e0), 0.0, 0.0])                         # perigee on the x axis
v0 = np.sqrt(pert.MU / p) * (1 + e0) * np.array([0.0, np.cos(i0), np.sin(i0)])
t = np.linspace(0.0, 5 * 86400.0, 4000)
Y = pert.propagate(pert.deriv_j2, np.concatenate([r0, v0]), t)
a, e, i, raan, argp = osculating_elements(Y)

fit = [pert.secular_rate_fit(t, raan), pert.secular_rate_fit(t, argp)]
mine = pert.j2_secular_rates(a.mean(), e.mean(), i.mean())
to_deg_day = 180 / np.pi * 86400
print("RAAN rate  fit %.4f   formula %.4f deg/day" % (fit[0] * to_deg_day, mine[0] * to_deg_day))
print("argp rate  fit %.4f   formula %.4f deg/day" % (fit[1] * to_deg_day, mine[1] * to_deg_day))
print("osculating a: mean %.1f km, swing %.1f km" % (a.mean() / 1e3, np.ptp(a) / 1e3))
```

Now use `a0` instead of `a.mean()` in the formula. How large is the
difference? What does that tell you about mean and osculating elements?

---

## Derive it (paper first)

**D3.** From $\bar R$ and the Lagrange equation for $\Omega$ (use
$\mu = n^2a^3$), give $\dot\Omega$.

**D4.** Circular orbit of radius $a$. Give $\cos i$ such that
$\dot\Omega$ equals `Wdot`.

**D5.** Give $\dot\omega / \dot\Omega$ as a function of $i$ alone.

```python
from gnclab import derive
derive("m04.D3", "...")   # symbols: n, J2, R, a, e, i
derive("m04.D4", "...")   # symbols: Wdot, a, mu, J2, R
derive("m04.D5", "...")   # symbol: i
```

---

## Drill it

`gnclab drill m04.L2` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Why must a Sun-synchronous orbit be retrograde?
2. Which elements have secular J2 rates, and which have none? Why?
3. Your rate formula disagrees with a propagation by 0.5 %. Name two
   possible causes that are not bugs.

## Go deeper (optional)

* Vallado, "Fundamentals of Astrodynamics and Applications", the
  perturbation and mission-analysis chapters (Lagrange's planetary
  equations, secular J2 rates, Sun-synchronous and frozen orbits).
* Schaub & Junkins, "Analytical Mechanics of Space Systems", the chapter
  on orbital element perturbations (variational equations, J2).
