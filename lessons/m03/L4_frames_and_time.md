# M03 · L4 — Frames and time

**Read:** ~10 min · **Work:** 90–150 min · **Grader:** `gnclab check m03.L4`

**After this lesson you can:**

1. Compute Julian dates and GMST (IAU-82, Vallado's $\theta_{GMST1982}$).
2. Rotate ECI to ECEF and state what that simple rotation ignores.
3. Convert between geodetic coordinates and ECEF; build RIC and LVLH frames.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m03.L4")   # recall first: the answer and the reason come after
```

### Time scales, briefly

Several clocks run in parallel (Vallado §3.5, pp. 174–196):

* **TAI**: atomic time. **TT** = TAI + 32.184 s (Eq. 3-49): the time scale
  of geocentric ephemerides; TDB, which differs from TT by under 2 ms,
  is the argument of barycentric equations of motion (pp. 190–193).
* **UTC**: atomic seconds, plus leap seconds so that it stays within
  0.9 s of UT1 (p. 180).
* **UT1**: time from the Earth's actual rotation. It varies irregularly;
  UT1 − UTC is published as part of the Earth orientation parameters
  (pp. 191, 195).

The Earth's orientation depends on **UT1**. In this course we set
UT1 = UTC. The error is below 0.9 s, which is at most about 0.4 km on the
equator ($0.9\ \mathrm s \times \omega_\oplus R_E$).

### Julian date

A **Julian date** (JD) counts days continuously from noon, 1 January
4713 B.C. Each Julian day starts at noon (Vallado p. 182). No months, no
leap years: just subtract. For a Gregorian date from 1 March 1900 to
28 February 2100 (Vallado Algorithm 14, p. 183; INT truncates toward
zero):

$$ \mathrm{JD} = 367Y - \mathrm{INT}\!\left\{\frac{7\,[Y + \mathrm{INT}((M+9)/12)]}{4}\right\} + \mathrm{INT}\!\left(\frac{275M}{9}\right) + D + 1\,721\,013.5 + \frac{h + m/60 + s/3600}{24} $$

The reference epoch **J2000.0** is JD 2451545.0 = 2000-01-01 12:00 TT.
Time differences are measured in **Julian centuries**:
$T = (\mathrm{JD} - 2451545.0)/36525$ (Vallado pp. 183–184).

```python
from gnclab import try_it
try_it("m03.julian-date")   # quick check: the answer and the reason come after
```

### Sidereal time

The Earth turns once relative to the stars in about 23 h 56 min 4 s
(**sidereal day**). Relative to the Sun it takes 24 h, because the Earth
also moves about 1° per day along its orbit (Vallado p. 176, p. 180).
The angle between the ECI $\hat{\mathbf x}$ axis (mean vernal equinox)
and the Greenwich meridian is the **Greenwich mean sidereal time**
$\theta_{GMST}$ (Vallado p. 185; M&C §2.6.3). The IAU-82 model, with
$T = T_{UT1}$ (Vallado Eq. 3-47; the same model as M&C Eq. 2.70):

$$ \theta_{GMST} = 67310.54841\,\mathrm s + (876600\cdot3600 + 8640184.812866)\,T + 0.093104\,T^2 - 6.2\times10^{-6}\,T^3 \ \ [\mathrm s] $$

Reduce modulo 86400 s, then convert: 1 s of time = 1/240 degree. A check
value (Vallado Example 3-5, p. 188): 1992-08-20 12:14 UT1 gives
$\theta_{GMST} = 152.578\,787\,810°$.

### ECI and ECEF

**ECI**: origin at the Earth's centre, axes that do not rotate. It is a
pseudo-inertial frame: Newton's laws hold here to the accuracy we need
(Vallado §3.3.2, §3.7, pp. 204–205; M&C §2.6.2). **ECEF**: the same
origin, axes fixed to the Earth ($\hat{\mathbf x}$ through Greenwich,
$\hat{\mathbf z}$ to the north pole). Observations are processed and
ground tracks are computed here (Vallado pp. 152–153, §3.4.4).

In this course the two frames differ by one rotation about $z$
(M&C §2.6.3, Eq. 2.67):

$$ \mathbf r_{ECEF} = R_3(\theta_{GMST})\,\mathbf r_{ECI} \qquad (\text{passive } R_3,\ \text{Module 1}). $$

**What this ignores.** A real ECI–ECEF transformation (IAU-76/FK5 or
IAU-2006/2000, Vallado §3.7, Fig. 3-26) also contains:

* **precession** of the Earth's axis: general precession is about
  50 arcsec per year in longitude (Vallado p. 206),
* **nutation**: periodic terms with maximum amplitude about 17 arcsec in
  longitude and 9 arcsec in obliquity (Vallado p. 207),
* the **equation of the equinoxes** (apparent versus mean sidereal time,
  Vallado p. 186),
* **polar motion**: the pole coordinates are a few tenths of an arcsec;
  0.1 arcsec is about 3 m on the surface (Vallado p. 209, Table 3-5).

So our "ECI" is really a frame of date. If you feed it J2000 positions,
precession alone rotates the frame by about 0.35° after 25 years
(50″/yr × 25 yr), which is about 40 km at LEO radius. That is fine for
learning and for ground-track plots. It is not fine for orbit
determination with real tracking data (Module 8).

**Velocity.** ECEF rotates at $\boldsymbol\omega_\oplus = \omega_\oplus\hat{\mathbf z}$
($\omega_\oplus$ = 7.292115e-5 rad/s, Vallado §3.2, p. 132). The
transport theorem (Vallado Eq. 3-25) links time derivatives seen in the
two frames:
$\left.\frac{d\mathbf r}{dt}\right|_{ECI} = \left.\frac{d\mathbf r}{dt}\right|_{ECEF} + \boldsymbol\omega_\oplus\times\mathbf r$.
Use it to write the velocity relative to the Earth in ECEF components.
Be careful in which frame each vector is written.

```python
from gnclab import try_it
try_it("m03.sidereal")   # quick check: the answer and the reason come after
```

### Geodetic coordinates on WGS-84

The Earth is close to an ellipsoid. WGS-84 has semi-major axis
$a$ = 6378137.0 m (M&C §2.6.3, p. 34; Karney 2013, Table 1) and
flattening $f$ = 1/298.257223563 (Karney 2013, Table 1; M&C p. 34 rounds
it to 1/298.257), so $b = a(1 - f)$ and $e^2 = f(2 - f)$
(M&C Eqs. 2.71, 2.72).

**Geodetic latitude** $\phi$ is the angle between the equator and the
ellipsoid **normal**. A plumb line follows the geoid instead; that angle
(astronomic latitude) differs from the geodetic one by less than about
40 arcsec (Vallado §3.2.2, pp. 134–135). **Geocentric latitude** is the
angle of $\mathbf r$ itself. They differ by up to about 0.19° (M&C:
"12 arcmin at most", p. 35). The latitude on most maps is geodetic
(Vallado p. 134).

With the prime-vertical radius of curvature
$N(\phi) = a/\sqrt{1 - e^2\sin^2\phi}$, a point at height $h$ above the
ellipsoid is at (M&C §2.6.3; Vallado §3.2.2)

$$ x = (N + h)\cos\phi\cos\lambda, \qquad y = (N + h)\cos\phi\sin\lambda, $$

and $z$ follows from the geometry of the normal (derive it: D8). M&C write
latitude as $\lambda$ and longitude as $\phi$, the other way round from
this course.

The inverse is not straightforward. An iteration on $\phi$ converges in
a few steps (Vallado §3.4.4, Algorithm 12); closed-form solutions also
exist (Vallado Algorithm 13; M&C Eq. 2.77). Watch for two traps: points
on the polar axis ($x = y = 0$), and height formulas that divide by
$\cos\phi$ (Vallado uses a sine form near the poles). The grader tests
the poles and heights up to 400 000 km.

```python
from gnclab import try_it
try_it("m03.geodetic")   # quick check: the answer and the reason come after
```

### Local orbital frames: RIC and LVLH

Relative motion, rendezvous and error reports use frames that move with
the satellite (Vallado §3.3.3, pp. 155–157). **RIC** (radial, in-track,
cross-track) is Vallado's RSW frame (radial, along-track, cross-track);
note that Vallado reserves "in-track" for the velocity direction of his
NTW frame:

$$ \hat{\mathbf R} = \frac{\mathbf r}{r}, \qquad \hat{\mathbf C} = \frac{\mathbf h}{h}, \qquad \hat{\mathbf I} = \hat{\mathbf C}\times\hat{\mathbf R} . $$

$\hat{\mathbf I}$ equals the velocity direction only on a circular orbit
and at periapsis and apoapsis (Vallado p. 156).

**LVLH** has several definitions (Vallado p. 156–157). This course uses
the convention of M&C §2.6.4 (Eq. 2.78), which M&C calls the most common
case: $\hat{\mathbf z} = -\hat{\mathbf R}$ (to the Earth's centre),
$\hat{\mathbf y} = -\hat{\mathbf C}$, $\hat{\mathbf x} = \hat{\mathbf y}\times\hat{\mathbf z}$.
Always write down which LVLH you mean. As DCMs (passive), the rows are the
frame axes written in ECI, exactly as in Module 1.

```python
from gnclab import try_it
try_it("m03.local-frames")   # quick check: the answer and the reason come after
```

---

## See it

A low Earth orbit for 6 hours, in ECI and in ECEF. Why does the ground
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

Type your answers, then compare with the key points: `gnclab selfcheck m03.L4`.

1. Why does GMST advance by about 361° per solar day?
2. A colleague's ground track is shifted east by 0.25° compared with
   yours. Name two candidate causes.
3. Why is $\hat{\mathbf I}$ not along $\mathbf v$ on an eccentric orbit?
   When is the difference largest?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m03.L4`. It comes back at your next review.

## Go deeper (optional)

* Vallado, "Fundamentals of Astrodynamics and Applications", 4th ed.,
  Chapter 3 (coordinate and time systems, the full reduction).
* Markley & Crassidis, "Fundamentals of Spacecraft Attitude Determination
  and Control", §2.6 (GCI, ECEF, geodetic coordinates, LVLH).
* C. F. F. Karney, "Algorithms for geodesics", J. Geodesy 87 (2013),
  arXiv:1109.4448 (Table 1 lists the WGS-84 parameters).
* IERS Conventions (2010), IERS Technical Note No. 36 — the modern
  ECI–ECEF chain.
* NIMA TR8350.2, "Department of Defense World Geodetic System 1984: Its
  Definition and Relationships with Local Geodetic Systems".
