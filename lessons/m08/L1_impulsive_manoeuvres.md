# M08 · L1 — Impulsive manoeuvres and delta-v budgets

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m08.L1`

**After this lesson you can:**

1. Convert between delta-v and propellant mass with the rocket equation.
2. Compute Hohmann and bi-elliptic transfers and decide when each needs less delta-v.
3. Combine a plane change with a speed change and apply burns as vectors.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m08.L1")   # recall first: the answer and the reason come after
```

### Constants and units for this module

All of Module 8 uses SI units and a pure two-body Earth:

| Symbol | Value |
| --- | --- |
| $\mu$ | $3.986004418\times10^{14}\ \mathrm{m^3/s^2}$ (WGS-84/EGM-96, Vallado, inside back cover) |
| $R_E$ | $6378137.0$ m (equatorial radius, same table) |
| $J_2$ | $1.0826267\times10^{-3}$ (same table; not used in the graders of this module) |
| $g_0$ | $9.80665\ \mathrm{m/s^2}$ (standard gravity, an adopted constant: U.S. Standard Atmosphere 1976, p. 3) |

Orbits are in the Earth-centred inertial frame (ECI). "Prograde" means
$(\mathbf r\times\mathbf v)_z > 0$.

### The impulsive approximation

Real burns take a finite time, and can last several minutes (Vallado §6.1,
p. 318). We model a burn as an **instant** change of velocity,
$\Delta\mathbf v$, at a fixed position. Vallado (§7.7, p. 499) calls this a
reasonable assumption as long as the burn is a small fraction of the
orbital period. Long, low-thrust burns need continuous-thrust models
(Vallado §6.7).

### The rocket equation

The effective exhaust speed is $v_e = I_{sp}\,g_0$ (Vallado, Example 6-13,
p. 388). The ideal rocket equation (Vallado §6.7.1, p. 373) relates the
velocity change to the initial mass $m_0$ and the final mass $m_f$:

$$ \Delta v = I_{sp}\,g_0\,\ln\frac{m_0}{m_f} $$

$I_{sp}$ is in seconds. The logarithm is the key fact: for a fixed final
(dry) mass, the propellant you need grows exponentially with $\Delta v$.
Invert the equation yourself for the propellant mass.

```python
from gnclab import try_it
try_it("m08.rocket")   # quick check: the answer and the reason come after
```

### Vis-viva

For any conic with semi-major axis $a$ (not a parabola), the speed at
radius $r$ is (Vallado §1.3.3, Eq. 1-22)

$$ v^2 = \mu\left(\frac{2}{r} - \frac{1}{a}\right). $$

A circular orbit has $a = r$, so $v_c = \sqrt{\mu/r}$. Vallado's
manoeuvre algorithms in Chapter 6 use these speed formulas plus geometry.

### Hohmann transfer

Two coplanar circular orbits, radii $r_1$ and $r_2$ (Vallado §6.3.1). The Hohmann transfer uses an ellipse that touches both: periapsis $r_1$, apoapsis $r_2$ (or the
other way round for a descent). So $a_t = (r_1 + r_2)/2$.

* Burn 1, tangential, at $r_1$: from $v_{c1}$ to the transfer-orbit speed
  at $r_1$.
* Coast half an ellipse: $t = \pi\sqrt{a_t^3/\mu}$.
* Burn 2, tangential, at $r_2$: from the transfer-orbit speed at $r_2$ to
  $v_{c2}$.

Work out both speeds with vis-viva. The Hohmann transfer is the
minimum-$\Delta v$ two-impulse transfer between coplanar circular orbits
(Vallado Fig. 6-4, p. 323).

```python
from gnclab import try_it
try_it("m08.hohmann")   # quick check: the answer and the reason come after
```

### Bi-elliptic transfer

Three burns: go out to an intermediate apoapsis $r_b \ge r_2$, raise the
periapsis there to $r_2$, then circularise at $r_2$ (Vallado Algorithm 37).
It looks wasteful, but Vallado notes it is usually more efficient for
distant transfers (p. 323). With $R = r_2/r_1$ (Vallado §6.3.2,
pp. 328–330, after Escobal):

* $R < 11.94$: Hohmann is better.
* $11.94 < R < 15.58$: a further test decides (Escobal). The bi-elliptic
  curve for $r_b \to \infty$ crosses the Hohmann curve at 11.94 (Eq. 6-8).
* $R > 15.58$: the bi-elliptic transfer can be better, although it may need
  a very large $r_b$. (15.58 is also where the Hohmann $\Delta v$, scaled by
  the initial circular speed, has its maximum, Eq. 6-6.)

The cost is time: in Vallado's Example 6-2 (from 1.03 to 60 Earth radii,
through $r_b$ = 80 Earth radii) the bi-elliptic transfer takes about 594 h.
A Hohmann transfer between the same two orbits takes about 119 h
(Eq. 6-3).

### Plane changes

A burn changes the velocity **vector**. Draw the velocity triangle: the
old velocity $\mathbf v_1$, the new one $\mathbf v_2$, and the angle
$\Delta\theta$ between them. The law of cosines gives the size of
$\Delta\mathbf v = \mathbf v_2 - \mathbf v_1$.

A pure inclination change on a circular orbit, at constant speed $v$,
costs $2v\sin(\Delta i/2)$ (Vallado §6.4.2, Eq. 6-19; on an elliptic orbit
multiply $v$ by the cosine of the flight-path angle). At LEO speed
(7.7 km/s) one degree costs about 134 m/s. So:

* the smaller the speed, the smaller the cost (Vallado p. 343): do plane
  changes where the speed is **low** (apoapsis, far out);
* **combine** them with a speed change. Vallado (§6.5, p. 350) shows that
  one combined burn needs less $\Delta v$ than separate burns; the size
  comes from the law of cosines (Eq. 6-31, p. 352, a form of Eq. 6-2).

The transfer from a 28.5 deg LEO to GEO is the classic case (Vallado
Fig. 6-13): the burn at apogee circularises and removes most of the
inclination. Vallado's optimum (Table 6-3) puts only a small part (about 5 to 10 %)
of the plane change into the first burn. An inclination-only change must be at a
**node** (where the orbit crosses the equator), because the nodes are the
only points common to the old and the new orbit (Vallado §6.4.2, p. 342).

### Burns as vectors

Flight software does not apply "dv1 = 2.4 km/s". It applies a vector in a
frame. In this lesson you build burns as ECI vectors from a state
$(\mathbf r, \mathbf v)$:

* the first Hohmann burn is along $\mathbf v$ (or against it);
* to circularise at **any** point, first decide what the circular velocity
  vector at $\mathbf r$ must be: its size, and its direction (in the
  current plane, perpendicular to $\mathbf r$, same sense of motion). Then
  $\Delta\mathbf v$ is the difference. Think about which cross product
  gives that direction.

The grader applies your $\Delta\mathbf v$, integrates the two-body
equations numerically, and checks the orbit you reach.

```python
from gnclab import try_it
try_it("m08.plane-change")   # quick check: the answer and the reason come after
```

### Delta-v budgets

A mission is designed with a fuel budget that covers its manoeuvres and
keeps the orbit over the design lifetime (Vallado p. 851). In this course
the budget lists each manoeuvre with a nominal value and a margin for
execution errors (Lesson 5 gives you a Monte Carlo for that). The rocket
equation then turns the total into propellant mass. Because of the
logarithm, you must add delta-v first and convert to mass once, not add
masses of separate burns computed from the same $m_0$.

---

## See it

Total delta-v of Hohmann and bi-elliptic transfers versus $R = r_2/r_1$,
for four fixed values of $r_b$. Where $r_2 > r_b$, the plot uses
$r_b = r_2$, so the bi-elliptic curve lies on the Hohmann curve.
The plot does not show the limit $r_b \to \infty$, so no curve crosses at
exactly 11.94. Find where each bi-elliptic curve crosses the Hohmann
curve, and see how the crossing moves as $r_b$ grows. Then find the
maximum of the Hohmann curve (Eq. 6-6).

```python
%matplotlib inline
from gnclab.viz_m08 import transfer_compare
transfer_compare()
```

---

## Do it

Implement the **Lesson 1** functions in `workspace/m08_flightdyn.py`:
`rocket_dv`, `propellant_mass`, `hohmann`, `bielliptic`,
`plane_change_dv`, `hohmann_dv1_vector`, `circularize_dv`,
`circularize_equatorial_dv`.

```python
from gnclab import check
check("m08.L1")
```

Then compute, with your own functions: LEO (400 km) to GEO by Hohmann
plus a separate 28.5 deg plane change at GEO, versus a combined burn at
apogee. Write down the saving **before** you compute it.

---

## Derive it (paper first)

**D1.** Hohmann from $r_1$ to $r_2 > r_1$. Give $\Delta v_1$ in terms of
`mu`, `r1`, `r2`.

```python
from gnclab import derive
derive("m08.D1", "...")   # symbols: mu, r1, r2
```

---

## Drill it

`gnclab drill m08.L1` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m08.L1`.

1. Why is it wrong to add propellant masses of separate burns computed
   from the same initial mass?
2. Where in an orbit do you change the plane, and why?
3. Why can a three-burn transfer be cheaper than a two-burn one? What does
   it cost instead?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m08.L1`. It comes back at your next review.

## Go deeper (optional)

* Vallado, "Fundamentals of Astrodynamics and Applications", Chapter 6
  (orbital manoeuvring).
