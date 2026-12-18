# M03 · L2 — Classical orbital elements

**Read:** ~10 min · **Work:** 90–150 min · **Grader:** `gnclab check m03.L2`

**After this lesson you can:**

1. Convert a state vector to classical elements and back.
2. Determine the correct quadrant of every angle element.
3. Compute the special angles for circular and equatorial orbits.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m03.L2")   # recall first: the answer and the reason come after
```

### Two descriptions of one orbit

A state vector $(\mathbf r, \mathbf v)$ has six numbers. The six
**classical orbital elements** (COE) carry the same information, but each
one has a geometric meaning:

| Element | Symbol | Meaning |
| --- | --- | --- |
| semi-major axis | $a$ | size (and energy) |
| eccentricity | $e$ | shape |
| inclination | $i$ | tilt of the orbit plane against the equator, $[0, 180°]$ |
| right ascension of the ascending node (RAAN) | $\Omega$ | where the orbit crosses the equator going north |
| argument of periapsis | $\omega$ | where periapsis lies in the plane, from the node |
| true anomaly | $\nu$ | where the satellite is, from periapsis |

(Vallado §2.4.1, pp. 95–100.) The first five are constant in the two-body
problem. Only $\nu$ changes (Vallado §2.3.1, p. 80). Under perturbations
the elements other than the anomaly change only slowly, which makes them
the basis of perturbation theory (Vallado §9.2, p. 615; Module 4).

**Frames.** ECI has $\hat{\mathbf x}$ to the vernal equinox and
$\hat{\mathbf z}$ to the north pole (Vallado §3.3.2, p. 151; Lesson 4 is
precise about this). The **perifocal frame** PQW has $\hat{\mathbf p}$ to
periapsis, $\hat{\mathbf w}$ along $\mathbf h$, and
$\hat{\mathbf q} = \hat{\mathbf w}\times\hat{\mathbf p}$ (Vallado §3.3.3,
p. 155).

### From state to elements (rv2coe)

Compute three vectors first:

$$ \mathbf h = \mathbf r\times\mathbf v, \qquad \mathbf n = \hat{\mathbf z}\times\mathbf h, \qquad \mathbf e \ \text{(Lesson 1)} . $$

$\mathbf n$ is the **node vector**. It points to the ascending node. Then
(Vallado §2.5, Algorithm 9; Eqs. 2-82 to 2-86)

$$ a = -\frac{\mu}{2\varepsilon}, \quad \cos i = \frac{h_z}{h}, \quad \cos\Omega = \frac{n_x}{n}, \quad \cos\omega = \frac{\mathbf n\cdot\mathbf e}{n\,e}, \quad \cos\nu = \frac{\mathbf e\cdot\mathbf r}{e\,r} . $$

`acos` returns $[0, \pi]$, which is the right range for $i$. The other
three angles cover $[0, 2\pi)$, so each needs a **quadrant check**: one
sign test that tells you whether the angle is past 180°. Find the right
test for each angle yourself. Think about which component of $\mathbf n$,
$\mathbf e$ or the motion changes sign at 180°. (`atan2` with a suitable
sine term is an alternative without separate checks; Vallado p. 100,
footnote.)

The range of `acos` is right, but its precision near $i = 0$ and
$i = \pi$ is not. Run this cell: it takes the cosine of a small
inclination, as $h_z/h$ gives it to you, and gets the angle back.

```python
import numpy as np

i_true = 1e-6                    # rad: a nearly equatorial orbit
cos_i = np.cos(i_true)           # what h_z/h gives you
i_acos = np.arccos(cos_i)
print(f"acos: i = {i_acos:.15e} rad, relative error {i_acos / i_true - 1:.1e}")
```

The relative error is far above the 1e-16 that a double can hold.
Geostationary orbits are equatorial (Vallado p. 30), so this case is
common. Find a way to compute $i$ that keeps full precision near 0 and
$\pi$, and test it in the same cell. Your `rv2coe` must be precise there.

```python
from gnclab import try_it
try_it("m03.coe-h", "m03.coe-quadrants")   # quick check: the answer and the reason come after
```

### From elements to state (coe2rv)

In PQW the state is simple:

$$ \mathbf r_P = \frac{p}{1 + e\cos\nu}\begin{bmatrix}\cos\nu\\ \sin\nu\\ 0\end{bmatrix}, \qquad \mathbf v_P = \sqrt{\frac{\mu}{p}}\begin{bmatrix}-\sin\nu\\ e + \cos\nu\\ 0\end{bmatrix}, \qquad p = a(1 - e^2) . $$

(Vallado §2.6.) The DCM from ECI to PQW is a
passive 3-1-3 sequence of elementary rotations (Module 1) with the angles
$\Omega$, $i$, $\omega$. Vallado's ROT matrices (Eq. 3-15) are passive,
like Module 1's, so his COE2RV algorithm (§2.6) states the same rotation. Work out
the order from the definitions: start in ECI, turn to the node, tilt the
plane, turn to periapsis. Then $\mathbf r_N = A_{PN}^T\mathbf r_P$. You
may import `R1` and `R3` from your Module 1 workspace.

### Hyperbolas

Everything above works for $e > 1$ with $a < 0$, so $p = a(1-e^2) > 0$
(Vallado Algorithm 9 covers all conics). The true anomaly stays inside the
asymptotes, $|\nu| < \arccos(-1/e)$ (Vallado Eq. 2-29). In this course $\nu$ is reported in
$[0, 2\pi)$, so an incoming hyperbola has $\nu$ between
$2\pi - \arccos(-1/e)$ and $2\pi$.

### When angles are undefined

Three cases break the formulas (Vallado §2.4.1, "Special Cases",
pp. 100–103):

* **Circular orbit** ($e = 0$): there is no periapsis, so $\omega$ and
  $\nu$ are undefined. Their sum is still defined: the **argument of
  latitude** $u = \omega + \nu$, the angle from the node to $\mathbf r$.
* **Equatorial orbit** ($i = 0$ or $180°$): $\mathbf n = 0$, so there is
  no node and $\Omega$ is undefined. Use the **true longitude of
  periapsis**, the angle from $\hat{\mathbf x}$ to $\mathbf e$.
* **Circular and equatorial**: only the **true longitude** is left, the
  angle from $\hat{\mathbf x}$ to $\mathbf r$.

In this course, longitudes are measured in the direction of motion. For
a retrograde equatorial orbit ($i = 180°$) that is clockwise seen from
$+\hat{\mathbf z}$. Vallado measures both longitudes eastward and notes
this alternative for retrograde equatorial orbits (p. 101, footnote).

**Course convention** (the grader enforces it): if $e < $ `tol` the orbit
is circular; if $i < $ `tol` or $\pi - i <$ `tol` it is equatorial. Set the
undefined angles to zero and put the combined angle in the free slot
(the same substitution as Vallado Eqs. 2-105 and 2-107):

| Case | $\Omega$ | $\omega$ | $\nu$ |
| --- | --- | --- | --- |
| circular, inclined | $\Omega$ | 0 | $u$ |
| equatorial, not circular | 0 | true longitude of periapsis | $\nu$ |
| circular, equatorial | 0 | 0 | true longitude |

With this rule `coe2rv(rv2coe(r, v))` gives back $(\mathbf r, \mathbf v)$
in every case. Check that claim for $i = 180°$ on paper.

```python
from gnclab import try_it
try_it("m03.special-angles")   # quick check: the answer and the reason come after
```

### Near-singular orbits

Real orbits are rarely exactly circular. For $e = 10^{-6}$ the formulas
still work, but $\omega$ and $\nu$ are badly conditioned: a tiny change
in $\mathbf v$ moves periapsis a lot, while $u = \omega + \nu$ stays
stable (Vallado §2.4.1, footnote on eccentricity: angles near the circular boundary can
change rapidly). Geostationary satellites are equatorial and stay over
one spot (Vallado p. 30), so both special cases apply at once. For such
orbits Vallado recommends an alternate set such as equinoctial elements
(§2.4.1; §2.4.3). Position and velocity vectors are the usual form
for numerical processing and orbit determination (Vallado §2.5, p. 112).

---

## See it

Move the sliders. Which elements move the orbit plane, which move the
ellipse inside the plane, and which move only the satellite?

```python
%matplotlib inline
from gnclab.viz_m03 import elements_explorer
elements_explorer()
```

---

## Do it

Implement the **Lesson 2** functions: `dcm_eci_to_pqw`, `coe2rv`, `rv2coe`.
Read the `rv2coe` docstring for the special cases.

```python
from gnclab import check
check("m03.L2")
```

---

## Derive it (paper first)

**D3.** Differentiate $r = p/(1 + e\cos\nu)$ in time. Use
$h = r^2\dot\nu$. Give the radial velocity $\dot r$ in terms of `mu`, `h`,
`e`, `nu`. What does its sign tell you about $\nu$?

**D4.** The flight-path angle $\gamma$ is the angle of $\mathbf v$ above
the local horizontal (Vallado §1.3.2). Give $\gamma$ in terms of `e` and `nu` for an
ellipse.

```python
from gnclab import derive
derive("m03.D3", "...")   # symbols: mu, h, e, nu
derive("m03.D4", "...")   # symbols: e, nu
```

---

## Drill it

`gnclab drill m03.L2` in a terminal. The drills use km and degrees.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m03.L2`.

1. Which sign test fixes the quadrant of $\nu$, and why does it work?
2. A GEO satellite has $e = 2\times10^{-4}$ and $i = 0.02°$. Which
   elements would you trust, and which would you report instead?
3. Why is $i$ the only angle that needs no quadrant check?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m03.L2`. It comes back at your next review.

## Go deeper (optional)

* Vallado, "Fundamentals of Astrodynamics and Applications", 4th ed.,
  §2.4–2.6 (the RV2COE and COE2RV algorithms and the special cases).
