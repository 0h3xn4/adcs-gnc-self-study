# M04 · L4 — TLEs, SGP4 and ground tracks

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m04.L4`

**After this lesson you can:**

1. Parse and validate a TLE.
2. Run SGP4 and compare it with your own J2 propagator, frames included.
3. Compute a ground track and the elevation seen from a ground station.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m04.L4")   # recall first: the answer and the reason come after
```

### What a TLE is

A **two-line element set** (TLE) is the public orbit product of the US
military catalogue: the US Space Force releases TLEs through the
Space-Track website (Acciarini et al. 2024, arXiv:2402.04830, §1; Vallado
§2.4.2 names its predecessor, Air Force Space Command). It contains
**mean elements**, the drag-like term B* and an epoch in UTC (Vallado
§2.4.2, pp. 105–106). Example (ISS, 2008):

```text
1 25544U 98067A   08264.51782528 -.00002182  00000-0 -11606-4 0  2927
2 25544  51.6416 247.4627 0006703 130.5360 325.0288 15.72125391563537
```

The elements are **not osculating**. They make sense only together with
the SGP4 propagator (Acciarini et al. 2024, §1–2.1; Vallado §9.7.4: the
mean elements of different theories are not interchangeable). SGP4 uses
the WGS-72 constants by default (`sgp4` package documentation, quoting
Vallado et al. 2006). Mean and osculating elements differ by terms of
order $J_2$ (Vallado §9.7.2); in LEO that is kilometres in $a$ (you saw
the swing of the osculating $a$ in Lesson 2). So if you load TLE
elements as osculating elements into your own propagator, you start
kilometres away from the satellite.

### The format

Fixed columns (1-based, both ends included). Vallado §2.4.2 (Fig. 2-19)
shows the layout; the column numbers below are those that the reference
SGP4 code reads (`twoline2rv` of Vallado et al. 2006, as ported in the
`sgp4` package, `sgp4/io.py`):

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
1, ignore everything else, take the result modulo 10 (`sgp4/io.py`,
`compute_checksum`). Always check it.

The B* value is a free parameter of the orbit fit. It can absorb other
model errors and can even be negative (Vallado §2.4.2, p. 106).

**Epoch as a Julian date:** take the Julian date of 1 January, 0h UTC, of
the epoch year, and add (day − 1). Check value: 1 January 2000, 12h is
JD 2451545.0 (Vallado §3.5.1, p. 183).

```python
from gnclab import try_it
try_it("m04.tle")   # quick check: the answer and the reason come after
```

### SGP4

SGP4 is an analytic propagator (Vallado §9.7.4). It is fast and needs
no integration. Its Earth gravity model is truncated to a few zonal
terms, its atmosphere is a static density field with exponential decay
(through B*), and third-body and resonance effects are partly modelled
(Vallado §9.7.4, p. 698). For orbital periods of 225 minutes and longer
the deep-space branch (SDP4) adds Sun and Moon perturbations; the `sgp4`
library selects the branch by itself (`sgp4` package documentation;
Acciarini et al. 2024, §1). Accuracy: about 1 km at epoch for theories
of this kind (Vallado §9.7.2), and errors grow by about 1–3 km per day
(`sgp4` package documentation; Levit & Marshall 2010, arXiv:1002.2277,
found about 1.5 km/day). A TLE carries no accuracy information.

Output: position and velocity in **TEME** (true equator, mean equinox),
in km and km/s (Vallado §3.7.4; `sgp4` package documentation). Your
workspace converts to m and m/s.

### TEME and Earth-fixed coordinates

TEME is a frame of date (Vallado §3.7.4): its axes follow the true
equator, so they move slowly with precession and nutation. In this course
we treat it as inertial over a propagation of hours to days; that is an
approximation. To get Earth-fixed (pseudo-Earth-fixed, PEF) coordinates,
rotate about $z$ by the **Greenwich mean sidereal time**
$\theta_{\text{GMST1982}}$ (Vallado §3.7.4, Eq. 3-90; formula: Vallado
§3.5.2, Eq. 3-47):

$$ \theta_{\text{GMST}} = 67310.54841 + (876600\cdot3600 + 8640184.812866)\,T + 0.093104\,T^2 - 6.2\times10^{-6}\,T^3 \quad \text{(seconds)}, $$

with $T = (\text{JD}_{\text{UT1}} - 2451545.0)/36525$. Convert seconds of
time to radians (86400 s = $2\pi$) and reduce to $[0, 2\pi)$. Then
$\mathbf r_{\text{PEF}} = R_3(\theta_{\text{GMST}})\,\mathbf r_{\text{TEME}}$
with the passive $R_3$ of Module 1. Polar motion is traditionally
neglected for SGP4 work (Vallado §3.7.4, p. 233); in Vallado's example it
moves the point by about 16 m (Table 3-6). We neglect it.

UTC is kept within 0.9 s of UT1 (Vallado §3.5.1, p. 180). In this course,
use the UTC epoch as UT1. Put numbers in: 0.9 s of Earth rotation is
about 400 m on the ground at the equator.

**Caveat.** TEME is not GCRF/J2000. Never apply a J2000 transformation to
a TEME vector. In Vallado's 2004 example the TEME and J2000 vectors
differ by about 10 km, and the difference grows with time from 2000
(Vallado Table 3-6).

### Geodetic coordinates on WGS-84

Earth is an ellipsoid with $a = R$ and flattening $f = 1/298.257223563$
(WGS-84; Karney 2012, arXiv:1109.4448, Table 1), so $e^2 = f(2 - f)$
(Vallado Eq. 1-7). **Geodetic** latitude $\varphi$ is the angle between
the equator plane and the ellipsoid **normal** (Vallado §3.2.2). With
$N(\varphi) = a/\sqrt{1 - e^2\sin^2\varphi}$ (Vallado Eq. 3-7):

$$ \mathbf r = \begin{bmatrix} (N + h)\cos\varphi\cos\lambda\\ (N + h)\cos\varphi\sin\lambda\\ (N(1-e^2) + h)\sin\varphi \end{bmatrix}. $$

The inverse usually needs an iteration on $\varphi$ (Vallado §3.4.4).
Take care near the poles, where $\cos\varphi \to 0$ (Vallado uses a
separate height formula there). Geodetic and geocentric latitude differ
by up to about 0.19° (from Vallado Eq. 3-11); Vallado notes errors of up
to about 20 km if you mix them (§3.4.4, p. 170).

### Elevation from a ground station

The local **up** direction at a station is the ellipsoid normal:
$\hat{\mathbf u} = [\cos\varphi\cos\lambda,\ \cos\varphi\sin\lambda,\ \sin\varphi]$.
With $\mathbf d = \mathbf r_{\text{sat}} - \mathbf r_{\text{station}}$
(both Earth-fixed), the elevation is the angle between $\mathbf d$ and
the local horizontal plane: $\sin(\text{el})$ is the up component of
$\mathbf d/|\mathbf d|$ (Vallado §4.4.3). A station sees the satellite
when the elevation is above its elevation mask, a limit set for each
station.

The **ground track** is the sequence of sub-satellite points (latitude,
longitude). Each revolution it shifts west by Earth's rotation during
one orbital period (Vallado §2.7): at 15° per hour, about 24° for a
96-minute orbit. J2 changes this a
little: a prograde orbit's node regresses westward, so the shift grows;
a Sun-synchronous orbit's node moves eastward, so it shrinks.

```python
from gnclab import try_it
try_it("m04.ground")   # quick check: the answer and the reason come after
```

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

Type your answers, then compare with the key points: `gnclab selfcheck m04.L4`.

1. Why must you not use TLE elements as osculating initial conditions?
2. What goes wrong if you treat TEME as J2000?
3. Your station sees the satellite 2 minutes earlier than predicted.
   Name three possible causes.

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m04.L4`. It comes back at your next review.

## Go deeper (optional)

* Vallado, Crawford, Hujsak & Kelso, "Revisiting Spacetrack Report #3",
  AIAA 2006-6753 — the reference SGP4 implementation that the `sgp4`
  library follows (named in the `sgp4` package documentation).
* Vallado, "Fundamentals of Astrodynamics and Applications", 4th ed.,
  §2.4.2 (TLE), §3.2 and §3.4.4 (geodetic coordinates), §3.5.2 (sidereal
  time), §3.7.4 (TEME), §9.7.4 (SGP4).
