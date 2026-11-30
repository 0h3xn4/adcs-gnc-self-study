# M08 · L1 — Impulsive manoeuvres and delta-v budgets

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m08.L1`

**After this lesson you can:**

1. Use the rocket equation to go between delta-v and propellant mass.
2. Compute Hohmann and bi-elliptic transfers and know when each wins.
3. Combine a plane change with a speed change and apply burns as vectors.

---

## Read

### Constants and units for this module

All of Module 8 uses SI units and a pure two-body Earth:

| Symbol | Value |
| --- | --- |
| $\mu$ | $3.986004418\times10^{14}\ \mathrm{m^3/s^2}$ |
| $R_E$ | $6378137.0$ m (equatorial radius) |
| $J_2$ | $1.08262668\times10^{-3}$ (not used in the graders of this module) |
| $g_0$ | $9.80665\ \mathrm{m/s^2}$ (standard gravity, exact) |

Orbits are in the Earth-centred inertial frame (ECI). "Prograde" means
$(\mathbf r\times\mathbf v)_z > 0$.

### The impulsive approximation

A chemical burn lasts seconds to minutes. An orbit lasts hours. So we model
a burn as an **instant** change of velocity, $\Delta\mathbf v$, at a fixed
position. The error of this model grows with burn time; long burns need
finite-burn models (and lose some efficiency to *gravity losses*).

### The rocket equation

Thrust comes from mass leaving at the effective exhaust speed
$v_e = I_{sp}\,g_0$. Momentum balance in free space gives
$m\,dv = -v_e\,dm$. Integrate from $m_0$ to $m_f$:

$$ \Delta v = I_{sp}\,g_0\,\ln\frac{m_0}{m_f} $$

$I_{sp}$ is in seconds. $g_0$ is only a unit conversion here; it is not the
local gravity. The logarithm is the key fact: each extra m/s costs more
propellant than the one before. Invert the equation yourself for the
propellant mass.

### Vis-viva

For any conic with semi-major axis $a$, the speed at radius $r$ is

$$ v^2 = \mu\left(\frac{2}{r} - \frac{1}{a}\right). $$

A circular orbit has $a = r$, so $v_c = \sqrt{\mu/r}$. Most impulsive
manoeuvre design is vis-viva plus geometry.

### Hohmann transfer

Two coplanar circular orbits, radii $r_1$ and $r_2$. The Hohmann transfer
uses an ellipse that touches both: periapsis $r_1$, apoapsis $r_2$ (or the
other way round for a descent). So $a_t = (r_1 + r_2)/2$.

* Burn 1, tangential, at $r_1$: from $v_{c1}$ to the transfer-orbit speed
  at $r_1$.
* Coast half an ellipse: $t = \pi\sqrt{a_t^3/\mu}$.
* Burn 2, tangential, at $r_2$: from the transfer-orbit speed at $r_2$ to
  $v_{c2}$.

Work out both speeds with vis-viva. The Hohmann transfer is the
cheapest two-impulse transfer between coplanar circular orbits.

### Bi-elliptic transfer

Three burns: go out to an intermediate apoapsis $r_b \ge r_2$, raise the
periapsis there to $r_2$, then circularise at $r_2$. It looks wasteful, but
burns far out are cheap because the speed there is low. For a radius ratio
$R = r_2/r_1$ above about **11.94**, a bi-elliptic transfer with a large
enough $r_b$ beats Hohmann. Above about **15.58**, every $r_b > r_2$ beats
it. The cost is time: the coast can take days. You will find these
crossings in the plot below.

### Plane changes

A burn changes the velocity **vector**. Draw the velocity triangle: the
old velocity $\mathbf v_1$, the new one $\mathbf v_2$, and the angle
$\Delta\theta$ between them. The law of cosines gives the size of
$\Delta\mathbf v = \mathbf v_2 - \mathbf v_1$.

A pure plane change at constant speed $v$ costs $2v\sin(\Delta i/2)$. At
LEO speed (7.7 km/s) one degree costs about 134 m/s. So:

* do plane changes where the speed is **low** (apoapsis, far out);
* **combine** them with a speed change. One combined burn is cheaper than
  two separate burns, because the triangle's third side is shorter than
  the sum of the two other changes.

The GTO-to-GEO burn is the classic case: at apogee, the satellite
circularises and removes the launch-site inclination in one burn. The
burn must be at a **node** (where the orbit crosses the equator),
otherwise the new orbit cannot be equatorial.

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

### Delta-v budgets

A mission delta-v budget lists every manoeuvre: transfer, plane changes,
phasing, station keeping, collision avoidance, disposal. Each line has a
nominal value and a **margin** for dispersions (Lesson 5 gives you a
Monte Carlo for that). The rocket equation then turns the total into
propellant mass. Because of the logarithm, you must add delta-v first and
convert to mass once, not add masses of separate burns computed from the
same $m_0$.

---

## See it

Total delta-v of Hohmann and bi-elliptic transfers versus $R = r_2/r_1$.
Find the two crossings quoted above.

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

1. Why is it wrong to add propellant masses of separate burns computed
   from the same initial mass?
2. Where in an orbit do you change the plane, and why?
3. Why can a three-burn transfer be cheaper than a two-burn one? What does
   it cost instead?

## Go deeper (optional)

* Curtis, "Orbital Mechanics for Engineering Students", Chapter 6
  (orbital manoeuvres).
* Vallado, "Fundamentals of Astrodynamics and Applications", Chapter 6
  (orbital manoeuvring).
