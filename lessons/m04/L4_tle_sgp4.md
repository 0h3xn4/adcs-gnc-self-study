# M04 · L4 — TLEs, SGP4 and ground tracks

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m04.L4`

**After this lesson you can:**

1. Parse and validate a TLE.
2. Run SGP4 and compare it with your own J2 propagator, frames included.
3. Compute a ground track and the elevation seen from a ground station.

---

## Read

### What a TLE is

A **two-line element set** (TLE) is the public orbit product of the US
Space Force catalogue (distributed for example by Space-Track and
CelesTrak). It contains **mean elements of the SGP4 theory**, a drag term
and an epoch. Example (ISS, 2008):

```text
1 25544U 98067A   08264.51782528 -.00002182  00000-0 -11606-4 0  2927
2 25544  51.6416 247.4627 0006703 130.5360 325.0288 15.72125391563537
```

The elements are **not osculating**. They make sense only together with
the SGP4 propagator, which uses the same theory and the WGS-72 constants.
If you load them as osculating elements into your own propagator, you
start kilometres away from the satellite.

### The format

Fixed columns (1-based, both ends included):

| Line | Columns | Field |
| --- | --- | --- |
| 1 | 1 | line number `1` |
| 1 | 3–7 | catalogue number |
| 1 | 19–20 | epoch year, two digits: 57–99 → 19xx, 00–56 → 20xx |
| 1 | 21–32 | epoch day of year with fraction; 1.0 = 1 January, 0h UTC |
| 1 | 54–61 | B*, drag term in 1/earth radii, implied decimal point and exponent |
| 2 | 1 | line number `2` |
| 2 | 3–7 | catalogue number |
| 2 | 9–16 | inclination (deg) |
| 2 | 18–25 | right ascension of the ascending node (deg) |
| 2 | 27–33 | eccentricity, implied leading decimal point |
| 2 | 35–42 | argument of perigee (deg) |
| 2 | 44–51 | mean anomaly (deg) |
| 2 | 53–63 | mean motion (rev/day) |
| both | 69 | checksum |

B* example: ` 28098-4` means $+0.28098\times10^{-4}$, and `-11606-4` means
$-0.11606\times10^{-4}$.

**Checksum:** add all digits in columns 1–68, count each minus sign as
1, ignore everything else, take the result modulo 10. It catches most
single-character transmission errors. Always check it.

**Epoch as a Julian date:** take the Julian date of 1 January, 0h UTC, of
the epoch year, and add (day − 1). Check value: 1 January 2000, 12h is
JD 2451545.0.

### SGP4

SGP4 is an analytic propagator. It is fast and needs no integration.
It models J2, J3, J4 (secular and periodic), atmospheric drag through
B*, and, for periods of 225 minutes and longer, Sun–Moon effects and
resonances (the SDP4 branch). The `sgp4` library selects the branch by
itself. Typical accuracy for LEO is about 1 km at epoch, growing by a
few km per day. A TLE has no covariance.

Output: position and velocity in **TEME** (true equator, mean equinox),
in km and km/s. Your workspace converts to m and m/s.

### TEME and Earth-fixed coordinates

TEME is a quasi-inertial frame of date. Over a few hours you may treat it
as inertial. To get Earth-fixed (pseudo-Earth-fixed, PEF) coordinates,
rotate about $z$ by the **Greenwich mean sidereal time** (IAU-82):

$$ \theta_{\text{GMST}} = 67310.54841 + (876600\cdot3600 + 8640184.812866)\,T + 0.093104\,T^2 - 6.2\times10^{-6}\,T^3 \quad \text{(seconds)}, $$

with $T = (\text{JD}_{\text{UT1}} - 2451545.0)/36525$. Convert seconds of
time to radians (86400 s = $2\pi$) and reduce to $[0, 2\pi)$. Then
$\mathbf r_{\text{PEF}} = R_3(\theta_{\text{GMST}})\,\mathbf r_{\text{TEME}}$
with the passive $R_3$ of Module 1. We neglect polar motion (metres).

UT1 differs from UTC by less than 0.9 s. In this course, use the UTC epoch
as UT1. That costs up to about 400 m on the ground at the equator.

**Caveat.** TEME is not GCRF/J2000. Never apply a J2000 transformation to
a TEME vector. The difference reaches kilometres.

### Geodetic coordinates on WGS-84

Earth is an ellipsoid with $a = R$ and flattening $f = 1/298.257223563$,
so $e^2 = f(2 - f)$. **Geodetic** latitude $\varphi$ is the angle between
the equator plane and the ellipsoid **normal**. With
$N(\varphi) = a/\sqrt{1 - e^2\sin^2\varphi}$:

$$ \mathbf r = \begin{bmatrix} (N + h)\cos\varphi\cos\lambda\\ (N + h)\cos\varphi\sin\lambda\\ (N(1-e^2) + h)\sin\varphi \end{bmatrix}. $$

The inverse has no simple closed form. A fixed-point iteration on
$\varphi$ converges fast. Take care near the poles, where $\cos\varphi
\to 0$. Geodetic and geocentric latitude differ by up to 0.19°, about
21 km on the ground.

### Elevation from a ground station

The local **up** direction at a station is the ellipsoid normal:
$\hat{\mathbf u} = [\cos\varphi\cos\lambda,\ \cos\varphi\sin\lambda,\ \sin\varphi]$.
With $\mathbf d = \mathbf r_{\text{sat}} - \mathbf r_{\text{station}}$
(both Earth-fixed), the elevation is the angle between $\mathbf d$ and
the local horizontal plane. A station sees the satellite when the
elevation is above its mask, typically 5–10°.

The **ground track** is the sequence of sub-satellite points (latitude,
longitude). Each revolution it shifts west by Earth's rotation during
one orbital period, about 24° for a 96-minute orbit. J2 changes this a
little: a prograde orbit's node regresses westward, so the shift grows;
a Sun-synchronous orbit's node moves eastward, so it shrinks.

---

## See it

The ISS ground track from SGP4 for three hours. Count the revolutions and
measure the westward shift between equator crossings.

```python
%matplotlib inline
from gnclab.viz_m04 import ground_track_iss
ground_track_iss(hours=3)
```

---

## Do it

Implement the **Lesson 4** functions: `tle_checksum`, `parse_tle`,
`sgp4_rv`, `gmst`, `teme_to_ecef`, `geodetic_to_ecef`,
`ecef_to_geodetic`, `elevation_angle`, `j2_vs_sgp4`.

```python
from gnclab import check
check("m04.L4")
```

## See it — with your own code

Your J2 propagator against SGP4 over 12 hours, and the elevation seen
from a station at 48° N, 11° E. Predict first: does the difference grow
linearly, or does it oscillate? Which direction (radial, along-track,
cross-track) dominates?

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m04_perturbations as pert

l1 = "1 25544U 98067A   08264.51782528 -.00002182  00000-0 -11606-4 0  2927"
l2 = "2 25544  51.6416 247.4627 0006703 130.5360 325.0288 15.72125391563537"
tle = pert.parse_tle(l1, l2)
t = np.linspace(0.0, 12 * 3600.0, 721)
diff = pert.j2_vs_sgp4(l1, l2, t)

r_teme, _ = pert.sgp4_rv(l1, l2, t)
lat_st, lon_st, h_st = np.radians(48.0), np.radians(11.0), 500.0
el, lat, lon = [], [], []
for tk, rk in zip(t, r_teme):
    r_ecef = pert.teme_to_ecef(rk, tle["epoch_jd"] + tk / 86400.0)
    la, lo, _ = pert.ecef_to_geodetic(r_ecef)
    lat.append(la)
    lon.append(lo)
    el.append(pert.elevation_angle(r_ecef, lat_st, lon_st, h_st))

fig, ax = plt.subplots(1, 3, figsize=(14, 3.5))
ax[0].plot(t / 3600, diff / 1e3)
ax[0].set(title="|r_J2 - r_SGP4| (km)", xlabel="t (h)")
ax[1].plot(np.degrees(lon), np.degrees(lat), ".", ms=2)
ax[1].plot(11, 48, "r^")
ax[1].set(title="ground track", xlabel="lon (deg)", ylabel="lat (deg)", xlim=(-180, 180), ylim=(-90, 90))
ax[2].plot(t / 3600, np.degrees(el))
ax[2].axhline(10, color="r", lw=0.8)
ax[2].set(title="elevation from the station (deg)", xlabel="t (h)", ylim=(-10, 90))
fig.tight_layout()
plt.show()
```

---

## Derive it (paper first)

**D8.** Spherical Earth of radius $R$, satellite at radius $r$, central
angle $g$ between the station and the sub-satellite point. Give the
elevation angle.

```python
from gnclab import derive
derive("m04.D8", "...")   # symbols: r, R, g
```

---

## Drill it

`gnclab drill m04.L4` in a terminal. Then `gnclab next` leads you to the
project and the exam.

---

## Check yourself (answer aloud, no notes)

1. Why must you not use TLE elements as osculating initial conditions?
2. What goes wrong if you treat TEME as J2000?
3. Your station sees the satellite 2 minutes earlier than predicted.
   Name three possible causes.

## Go deeper (optional)

* Vallado, Crawford, Hujsak & Kelso, "Revisiting Spacetrack Report #3",
  AIAA 2006-6753 — the reference SGP4 implementation that the `sgp4`
  library follows.
* Vallado, "Fundamentals of Astrodynamics and Applications", the chapters
  on coordinate and time systems (TEME, sidereal time, geodetic
  coordinates).
