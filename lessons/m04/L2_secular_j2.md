# M04 · L2 — Secular J2 effects and Sun-synchronous orbits

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m04.L2`

**After this lesson you can:**

1. Compute the mean-element rates of RAAN, argument of perigee and mean anomaly.
2. Design a Sun-synchronous orbit and explain the critical inclination.
3. Measure secular rates from a numerical propagation and compare.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m04.L2")   # recall first: the answer and the reason come after
```

### Osculating and mean elements

Convert any state $(\mathbf r, \mathbf v)$ to classical elements with the
two-body formulas of Module 3. The result is the set of **osculating**
elements: the two-body orbit the satellite would follow if the
perturbations stopped at that instant (Vallado §9.2, p. 616). Under J2
they oscillate. In the Lesson 1 picture, the osculating $a$ swings
by kilometres every orbit.

Separate three kinds of change (Vallado §9.2, pp. 614–615):

* **short-period**: repeats within about one orbital period or less;
* **long-period**: cycles one or two orders of magnitude longer, often
  tied to the motion of node and perigee (a few weeks to a month or more);
* **secular**: a steady drift that grows without bound.

**Mean elements** are averaged elements: the short-period terms (and, in
some theories, the long-period terms) are removed. Analytic theories
(Kozai, Brouwer) define them precisely, and their definitions differ
(Vallado §9.7.2–9.7.3: Kozai's mean $a$ already differs from the
osculating one by a term of order $J_2$; Vallado warns never to mix
elements from different theories). The rates below are **first order in
$J_2$** and ideally use mean $a$, $e$, $i$; at first order the choice
changes the rate only at order $J_2^2$ (Vallado §9.6.1, p. 650). For a
check against a numerical propagation, a first-order mean element is good
enough: average the osculating value over whole orbits.

### The averaged disturbing function

Average $U_{J_2}$ over one orbit (over the mean anomaly $M$). With
$\eta = \sqrt{1-e^2}$, the result is (Vallado §9.6.1)

$$ \bar R = \frac{\mu J_2 R^2}{4a^3\eta^3}\left(2 - 3\sin^2 i\right). $$

It depends on $a$, $e$, $i$ only. Lagrange's planetary equations
(Vallado §9.3.1) turn a
disturbing function into element rates. Since $\bar R$ does not contain
$M$, the mean $a$ does not change: **J2 has no secular effect on $a$, $e$
or $i$.** The angles drift. For the node, the Lagrange equation is

$$ \dot\Omega = \frac{1}{n a^2\eta\,\sin i}\,\frac{\partial \bar R}{\partial i}. $$

**Work out $\dot\Omega$ yourself** (D3). Write it with $n$, $J_2$,
$(R/p)^2$ and $\cos i$, where $p = a(1-e^2)$. The other two rates are
(Vallado §9.6.1, Eqs. 9-39 and 9-41; the $\dot M$ there is the J2 part,
to which you add $n$)

$$ \dot\omega = \tfrac34\,n J_2\left(\frac{R}{p}\right)^2\left(5\cos^2 i - 1\right), \qquad
   \dot M = n\left[1 + \tfrac34 J_2\left(\frac{R}{p}\right)^2 \eta\,\left(3\cos^2 i - 1\right)\right]. $$

Here $n = \sqrt{\mu/a^3}$ with the mean $a$. In low LEO the node moves
by several degrees per day (Vallado §9.6.1, Fig. 9-4). That is large.
Put numbers into your $\dot\Omega$: the ISS orbit plane (400 km, 51.6°)
turns once in about 70 days.

```python
from gnclab import try_it
try_it("m04.nodal-rates")   # quick check: the answer and the reason come after
```

### Sun-synchronous orbits

The Earth goes once around the Sun in a tropical year of 365.2421897
days, so the mean Sun moves eastward by 360° per tropical year:
$\dot\Omega_\odot = 1.991\times10^{-7}$ rad/s = 0.9856°/day (Vallado
§11.4.1, p. 863; Table D-3). In the workspace this is `SUN_RATE`.

If $\dot\Omega = \dot\Omega_\odot$, the line of nodes keeps a constant
angle to the Sun (Vallado §11.4.1). The **local time of the ascending
node** (LTAN) stays fixed; Vallado names Sun-synchronous orbits by this
time (Fig. 11-11). Missions use this for a constant source of solar
power and for constant viewing conditions of the Earth (Vallado §11.4.1,
p. 862). A "10:30 descending" orbit crosses the equator going south at
10:30 local time, every day.

$\dot\Omega$ must be positive. So $\cos i < 0$: the orbit is
**retrograde**, about 97–100° between 300 and 1200 km (Vallado's example:
98.6° at 800 km, Example 11-2). **Solve for $i$ yourself** (D4).

The node rate is most sensitive to $i$ (Vallado §11.4.1, Eq. 11-17), and
it also depends on $a$, which drag lowers slowly (Lesson 3). Vallado
names the Sun's perturbation of the inclination as the main drift of a
Sun-synchronous orbit. Missions keep the node–Sun angle inside a window
with out-of-plane burns that change $i$, and they overshoot $i$ on
purpose so that the node drifts back through the window (Vallado §11.4.1,
pp. 866–868).

```python
from gnclab import try_it
try_it("m04.sun-sync")   # quick check: the answer and the reason come after
```

### Critical inclination

$\dot\omega = 0$ where $5\cos^2 i = 1$: at $i = 63.43°$ and $116.57°$
(Vallado §9.6.1, p. 660). At this **critical inclination** the line of
apsides does not turn secularly under J2. The Soviet Molniya
communication orbits use an inclination near it, with apogee over the
northern latitudes (Vallado §9.9.2, p. 714).

### Frozen orbits (the idea)

The odd zonal harmonic $J_3$ (Earth: $J_3 \approx -2.5327\times10^{-6}$,
Vallado, Constants and Conversions table) is not symmetric about the
equator (Vallado §8.6.1, Fig. 8-4). With J2 and J3, and for starting
values close to the frozen values, the mean eccentricity vector
$(e\cos\omega, e\sin\omega)$ moves on a closed circle. The centre of
that circle is the **frozen orbit** (Vallado §11.4.4, pp. 886–887). To
first order in $e$, and away from the critical inclination, it is at
(Vallado §11.4.4, p. 886)

$$ \omega = 90°, \qquad e_f = -\frac{J_3}{2J_2}\frac{R}{a}\sin i \;\approx\; 10^{-3}\text{ in LEO}. $$

Vallado's examples give $e_f \approx 0.001$ (Landsat, NROSS). A frozen
orbit minimises the variations in altitude (Vallado §11.4.4). Note: the
frozen condition is on the **mean** $e$ and $\omega$. To start a
propagator there, add the short-period terms to get osculating values
(Vallado p. 886). If you start close to the frozen point but not on it,
$e$ and $\omega$ circle around it. Farther away, the path is no longer a
circle (Vallado p. 887).

```python
from gnclab import try_it
try_it("m04.critical-frozen")   # quick check: the answer and the reason come after
```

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

Type your answers, then compare with the key points: `gnclab selfcheck m04.L2`.

1. Why must a Sun-synchronous orbit be retrograde?
2. Which elements have secular J2 rates, and which have none? Why?
3. Your rate formula disagrees with a propagation by 0.5 %. Name two
   possible causes that are not bugs.

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m04.L2`. It comes back at your next review.

## Go deeper (optional)

* Vallado, "Fundamentals of Astrodynamics and Applications", 4th ed.,
  §9.2, §9.3, §9.6.1, §9.7 and §11.4 (Lagrange's planetary equations,
  secular J2 rates, mean elements, Sun-synchronous and frozen orbits).
