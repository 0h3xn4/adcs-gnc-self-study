# M03 · L4 — Frames and time

**Read:** ~10 min · **Work:** 90–150 min · **Grader:** `gnclab check m03.L4`

**After this lesson you can:**

1. Compute Julian dates and GMST (IAU-82).
2. Rotate ECI to ECEF and state what that simple rotation ignores.
3. Convert between geodetic coordinates and ECEF; build RIC and LVLH frames.

---

## Read

### Time scales, briefly

Several clocks run in parallel:

* **TAI**: atomic time. **TT** = TAI + 32.184 s: the time argument of
  dynamics and ephemerides.
* **UTC**: atomic seconds, plus leap seconds so that it stays within
  0.9 s of UT1.
* **UT1**: the Earth's actual rotation angle, expressed as a time. It
  drifts irregularly; the IERS publishes UT1 − UTC.

The Earth's orientation depends on **UT1**. In this course we set
UT1 = UTC. The error is below 0.9 s, which is at most about 0.4 km on the
equator.

### Julian date

A **Julian date** (JD) counts days continuously, starting at noon. No
months, no leap years: just subtract. For a Gregorian date from 1 March 1900
to 28 February 2100 (Vallado's algorithm; INT truncates toward zero):

$$ \mathrm{JD} = 367Y - \mathrm{INT}\!\left\{\frac{7\,[Y + \mathrm{INT}((M+9)/12)]}{4}\right\} + \mathrm{INT}\!\left(\frac{275M}{9}\right) + D + 1\,721\,013.5 + \frac{h + m/60 + s/3600}{24} $$

The reference epoch **J2000.0** is JD 2451545.0 = 2000-01-01 12:00 TT.
Time differences are measured in **Julian centuries**:
$T = (\mathrm{JD} - 2451545.0)/36525$.

### Sidereal time

The Earth turns once relative to the stars in about 23 h 56 min 4 s
(**sidereal day**). Relative to the Sun it takes 24 h, because the Earth
also moves about 1° per day along its orbit. The angle between the ECI
$\hat{\mathbf x}$ axis (vernal equinox) and the Greenwich meridian is the
**Greenwich mean sidereal time** $\theta_{GMST}$. The IAU-82 model, with
$T = T_{UT1}$:

$$ \theta_{GMST} = 67310.54841\,\mathrm s + (876600\cdot3600 + 8640184.812866)\,T + 0.093104\,T^2 - 6.2\times10^{-6}\,T^3 \ \ [\mathrm s] $$

Reduce modulo 86400 s, then convert: 1 s of time = 1/240 degree. A check
value (Vallado's example): 1992-08-20 12:14 UT1 gives
$\theta_{GMST} = 152.578\,787\,810°$.

### ECI and ECEF

**ECI**: origin at the Earth's centre, axes fixed in inertial space.
Newton's laws hold here. **ECEF**: the same origin, axes fixed to the
Earth ($\hat{\mathbf x}$ through Greenwich, $\hat{\mathbf z}$ to the
north pole). Ground stations and ground tracks live here.

In this course the two frames differ by one rotation about $z$:

$$ \mathbf r_{ECEF} = R_3(\theta_{GMST})\,\mathbf r_{ECI} \qquad (\text{passive } R_3,\ \text{Module 1}). $$

**What this ignores.** A real ECI–ECEF transformation (IAU-76/FK5 or
IAU-2006/2000) also contains:

* **precession** of the Earth's axis: about 50 arcsec per year from J2000,
* **nutation**: periodic wobble, up to about 20 arcsec,
* the **equation of the equinoxes** (apparent versus mean sidereal time),
* **polar motion**: the pole moves on the surface, about 0.5 arcsec (some 15 m).

So our "ECI" is really a frame of date. If you feed it J2000 positions,
precession alone shifts the result by tens of km at LEO in the 2020s. That is fine for learning and for ground-track plots. It
is not fine for orbit determination with real tracking data (Module 8).

**Velocity.** ECEF rotates at $\boldsymbol\omega_\oplus = \omega_\oplus\hat{\mathbf z}$
($\omega_\oplus$ = 7.292115e-5 rad/s, WGS-84). The transport theorem links
time derivatives seen in the two frames:
$\left.\frac{d\mathbf r}{dt}\right|_{ECI} = \left.\frac{d\mathbf r}{dt}\right|_{ECEF} + \boldsymbol\omega_\oplus\times\mathbf r$.
Use it to write the velocity relative to the Earth in ECEF components.
Be careful in which frame each vector is written.

### Geodetic coordinates on WGS-84

The Earth is close to an ellipsoid with semi-major axis
$a$ = 6378137.0 m and flattening $f$ = 1/298.257223563, so
$b = a(1 - f)$ and $e^2 = f(2 - f)$.

**Geodetic latitude** $\phi$ is the angle between the equator and the
ellipsoid **normal** (the local vertical, what a plumb line shows).
**Geocentric latitude** is the angle of $\mathbf r$ itself. They differ by
up to about 0.19°. Maps and GPS use geodetic latitude.

With the prime-vertical radius of curvature
$N(\phi) = a/\sqrt{1 - e^2\sin^2\phi}$, a point at height $h$ above the
ellipsoid is at

$$ x = (N + h)\cos\phi\cos\lambda, \qquad y = (N + h)\cos\phi\sin\lambda, $$

and $z$ follows from the geometry of the normal (derive it: D8).

The inverse has no simple closed form. An iteration on $\phi$ converges in
a few steps. Watch for two traps: points on the polar axis
($x = y = 0$), and height formulas that divide by $\cos\phi$. The grader
tests the poles and heights up to 400 000 km.

### Local orbital frames: RIC and LVLH

Relative motion, rendezvous and error reports use frames that move with
the satellite. **RIC** (radial, in-track, cross-track):

$$ \hat{\mathbf R} = \frac{\mathbf r}{r}, \qquad \hat{\mathbf C} = \frac{\mathbf h}{h}, \qquad \hat{\mathbf I} = \hat{\mathbf C}\times\hat{\mathbf R} . $$

$\hat{\mathbf I}$ equals the velocity direction only on a circular orbit.

**LVLH** has many definitions. This course uses the common rendezvous
convention: $\hat{\mathbf z} = -\hat{\mathbf R}$ (to the Earth's centre),
$\hat{\mathbf y} = -\hat{\mathbf C}$, $\hat{\mathbf x} = \hat{\mathbf y}\times\hat{\mathbf z}$.
Always write down which LVLH you mean. As DCMs (passive), the rows are the
frame axes written in ECI, exactly as in Module 1.

---

## See it

An ISS-like orbit for 6 hours, in ECI and in ECEF. Why does the ground
track move west on each orbit, and by how many degrees?

```python
%matplotlib inline
from gnclab.viz_m03 import eci_vs_ecef
eci_vs_ecef()
```

---

## Do it

Implement the **Lesson 4** functions: `julian_date`, `gmst`, `eci_to_ecef`,
`ecef_to_eci`, `eci_to_ecef_velocity`, `geodetic_to_ecef`,
`ecef_to_geodetic`, `dcm_eci_to_ric`, `dcm_eci_to_lvlh`.

```python
from gnclab import check
check("m03.L4")
```

---

## Derive it (paper first)

**D8.** Give the ECEF $z$ coordinate of a point at geodetic latitude
`lat` and height `h` above an ellipsoid with semi-major axis `a` and first
eccentricity `e`.

```python
from gnclab import derive
derive("m03.D8", "...")   # symbols: a, e, lat, h
```

---

## Drill it

`gnclab drill m03.L4` in a terminal. Then the module is ready for
`gnclab next`, which leads you to the project and the exam.

---

## Check yourself (answer aloud, no notes)

1. Why does GMST advance by about 361° per solar day?
2. A colleague's ground track is shifted east by 0.25° compared with
   yours. Name two candidate causes.
3. Why is $\hat{\mathbf I}$ not along $\mathbf v$ on an eccentric orbit?
   When is the difference largest?

## Go deeper (optional)

* Vallado, "Fundamentals of Astrodynamics and Applications", Chapter 3
  (coordinate and time systems, the full reduction).
* IERS Conventions (2010), IERS Technical Note No. 36 — the modern
  ECI–ECEF chain.
* NIMA TR8350.2, "Department of Defense World Geodetic System 1984: Its
  Definition and Relationships with Local Geodetic Systems".
