# m03.L4 — Frames and time: claims table

Lecture source: `lectures/m03/L4_frames_and_time.py` (six ideas, each ending in a
prediction pause or a quick check with a key sentence; recap as a picture montage; layout,
helpers and colours from the approved M01 lectures and M03 L1–L3).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*,
4th ed., Microcosm Press, 2013. **M&C** = F. L. Markley, J. L. Crassidis, *Fundamentals of
Spacecraft Attitude Determination and Control*, Springer, 2014. Pages are printed page
numbers. "Page image" means that I read the passage or equation from a rendered image of the
page, not from the text layer.

Page images read in this session: Vallado pp. 46, 83, 132, 167, 180, 183, 184, 188, 190,
206, 207, 209; M&C pp. 32, 34, 35, 36. Text layer read: Vallado pp. 63, 132–135, 151–157,
169–170, 174–192, 204–209; M&C pp. 31–36.

**Conventions (checked on the pages, the same as the lesson).**

- Time: TT = TAI + 32.184 s, UTC = UT1 − ΔUT1, TAI = UTC + ΔAT, TAI = GPS + 19 s
  (Vallado Eq. 3-49, p. 190, page image).
- Julian date: Vallado Algorithm 14 (p. 183, page image), valid 1 March 1900 to
  28 February 2100; the lecture writes the time term as (h + m/60 + s/3600)/24, which is
  Vallado's ((s/60 + min)/60 + h)/24 rearranged (as in the lesson). T = (JD − 2 451 545.0)/36 525
  (Eq. 3-42, p. 184, page image).
- GMST: Vallado Eq. (3-47), p. 188 (page image), with T in Julian centuries of UT1; reduce
  modulo 86 400 s and divide by 240 (M&C p. 34, page image; Vallado Example 3-5 text). The
  screen writes Vallado's "876 600ʰ" as 876 600 · 3600 s (as in the lesson).
- r_ECEF = R3(θ_GMST) r_ECI with the passive R3 of Module 1 (M&C Eq. 2.67, p. 32, page image:
  first row cos, sin, 0).
- v_ECI = v_ECEF + ω⊕ × r (Vallado Eq. 3-25, p. 167, page image, without the origin term).
- WGS-84: a = 6 378 137.0 m, b = 6 356 752.3142 m (M&C p. 34, page image); f = (a − b)/a
  (Eq. 2.71), e² = f(2 − f) (Eq. 2.72).
- N = a/√(1 − e² sin²φ), x = (N + h) cos φ cos λ, y = (N + h) cos φ sin λ (M&C Eqs. 2.73,
  2.74a, 2.74b, p. 35, page image). M&C write λ for latitude and φ for longitude; the screen
  uses the lesson's φ (latitude) and λ (longitude).
- RIC = Vallado's RSW (pp. 155–157): R̂ = r/r, Ĉ = h/h, Î = Ĉ × R̂ (lesson; Vallado defines
  the axes in words and Fig. 3-15).
- LVLH as M&C Eq. (2.78), p. 36 (page image): ẑ = −r/‖r‖, ŷ = −(r × v)/‖r × v‖, x̂ = ŷ × ẑ.

Units: km, s. μ = 398 600.4418 km³/s² (lesson M03 L1), ω⊕ = 7.292 115 × 10⁻⁵ rad/s
(Vallado p. 132), R⊕ = a = 6378.137 km (M&C p. 34).

## Claims (one row per cited narration block, in order)

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Welcome. In astrodynamics time is critical because objects move so far so quickly. | Vallado §3.5, p. 174 | text |
| 2 | GPS satellites keep their own time scale; epoch January 1980; not adjusted for leap seconds; by 2009 it ran 15 s ahead of UTC. | Vallado §3.5.1, p. 181 ("GPS Time"); §3.5.4, p. 191, Table 3-4 (ΔAT = 34 s on 1 Jan 2009; GPS − UTC = ΔAT − 19 s) | text; 34 − 19 = 15 computed |
| 3 | L3 recap: mean anomaly grows evenly with time; Kepler's equation links it to E and Newton solves it (Vallado recommends Newton); f and g carry r₀, v₀ forward. | Vallado §2.2, p. 46, Eq. (2-6); §2.2.5, p. 63; §2.3.1, p. 83, Eq. (2-58) | page images pp. 46, 83; text p. 63 |
| 4 | TAI from atomic clocks; TT = TAI + 32.184 s, a fixed offset; TT is the time scale of geocentric ephemerides. | Vallado §3.5.3–3.5.4, p. 190, Eq. (3-49) | page image |
| 5 | UT1 is read from the Earth's actual rotation, so the Earth's angle runs on UT1; the rotation is irregular; UTC counts atomic seconds and leap seconds keep it within 0.9 s of UT1. Plot of ΔUT1 values. | Vallado §3.5, p. 175 (sidereal and solar time from the Earth's rotation); §3.5.1, pp. 179–180 (UT1, UTC within ±0.9 s, leap seconds, irregular rotation); p. 188 (Eq. 3-47 takes UT1); Table 3-4, p. 191 | page images pp. 180, 188; text pp. 175, 179, 191 |
| 6 | 0.9 s × ω⊕ × R⊕ ≈ 0.42 km. | Vallado §3.2, p. 132 (ω⊕); M&C §2.6.3, p. 34 (R⊕) | page images; product computed |
| 7 | Key: the Earth's angle needs UT1; UTC is close enough for this course, not for precise work. | Vallado §3.5.2, p. 188 (footnote: UT1 is the input; for precise applications compute UT1 first) | page image |
| 8 | Calendars have steps (months, leap years); the JD counts days continuously from 1 January 4713 BC, 12:00; each Julian day starts at noon. | Vallado §3.5.1, pp. 182–184 | text pp. 182, 184 |
| 9 | Vallado Algorithm 14 gives the JD for 1900–2100 in one line; INT means you drop the fraction (truncation, p. 183); time of day as a fraction. | Vallado §3.5.1, pp. 182–183, Algorithm 14 | page image p. 183 |
| 10 | Example 20 March 2026, 14:30 UT1: the hour is 14.5, not 2.5; Vallado calls this probably the most common error; JD ≈ 2.46 million. | Vallado §3.5.1, p. 184 (Example 3-4 note: "probably the most common error") | page image; JD computed |
| 11 | Many formulas count from J2000.0 = JD 2 451 545.0 = 1 Jan 2000, 12:00 TT; unit Julian century of 36 525 days; T ≈ 0.26 for the example. | Vallado §3.5.1, pp. 183–184, Eq. (3-42) | page images |
| 12 | Key: a Julian day starts at noon, so .5 is midnight. | Vallado §3.5.1, pp. 182–183 (JD starts at noon; MJD starts at midnight instead) | text, page image p. 183 |
| 13 | Against the stars one turn takes 23 h 56 min 4 s (sidereal day); a solar day is 24 h. | Vallado §3.5, p. 176, Fig. 3-21; §3.5.1, p. 180 | text p. 176; page image p. 180 (23ʰ 56ᵐ 4.090 524ˢ) |
| 14 | The Earth also moves about one degree per day along its orbit, so it turns almost one degree extra per solar day. | Vallado §3.5, p. 176 | text |
| 15 | GMST is the angle from the ECI x axis (mean vernal equinox) to the Greenwich meridian. | Vallado §3.5.2, pp. 184–186; M&C §2.6.3, p. 32 | text; page image M&C p. 32 |
| 16 | Eq. (3-47) is one cubic polynomial in T_UT1; result in seconds; reduce to 86 400 s; divide by 240 for degrees. | Vallado §3.5.2, p. 188, Eq. (3-47); M&C §2.6.3, p. 34 | page images |
| 17 | Key: in one solar day the Earth turns once plus almost one degree. | Vallado §3.5, p. 176 | text; 360.99° computed |
| 18 | ECI: origin at the Earth's centre, axes do not rotate, z north. ECEF: same origin and z axis, x through Greenwich, turns with the Earth. | Vallado §3.3.2, pp. 151–153; M&C §2.6.3, p. 32 | text; page image M&C p. 32 |
| 19 | One rotation about z by θ_GMST connects them; it is the passive R3. | M&C §2.6.3, p. 32, Eq. (2.67) | page image |
| 20 | The full chain has four rotations: precession, nutation, sidereal rotation, polar motion; the simple model keeps only a simplified sidereal rotation, by the mean angle GMST (Vallado's [R] uses the apparent sidereal time GAST, Fig. 3-26; the course leaves out the equation of the equinoxes). | Vallado §3.7, p. 204, Eq. (3-57); p. 208, Fig. 3-26 | text; page image p. 208 |
| 21 | General precession about 50″ per year; nutation up to about 17″ (in longitude); polar motion a few tenths of an arcsecond; 0.1″ ≈ 3 m on the ground. | Vallado §3.7, p. 206; p. 207; p. 209, Table 3-5 | page images |
| 22 | 50″ × 25 ≈ 0.35°, ≈ 42 km at 7000 km; fine for learning; highly accurate work needs the full chain. | Vallado §3.7, p. 205 ("needed for highly accurate simulations") | text; numbers computed |
| 23 | Velocity is not only rotated: add ω⊕ × r. | Vallado §3.4.2, p. 167, Eq. (3-25); §3.2, p. 132 | page images |
| 24 | Key: positions take one rotation by GMST; velocities also need ω × r. | M&C §2.6.3, p. 32, Eq. (2.67); Vallado §3.4.2, p. 167, Eq. (3-25) | page images |
| 25 | The Earth is close to an ellipsoid; WGS-84 equatorial radius 6378.137 km; polar radius about 21 km shorter. | M&C §2.6.3, p. 34, Eqs. (2.71), (2.72) | page image; a − b = 21.38 km computed |
| 26 | Geocentric latitude: angle of the position vector. Geodetic latitude: angle of the ellipsoid normal, very close to the local vertical (the plumb line is normal to the geoid, Vallado p. 134). Most maps use geodetic latitude. | M&C §2.6.3, p. 34; Vallado §3.2.2, p. 134 | page image M&C; text Vallado |
| 27 | The difference is zero at the equator and the poles, peaks near 45° at 0.19°; Vallado warns that mixing them up can cost about 20 km. | M&C §2.6.3, p. 35 ("12 arcmin at most"); Vallado §3.4.4, p. 170 ("errors up to about 20 km") | page image M&C; text Vallado; curve computed |
| 28 | First find N, the length of the normal from the surface to the z axis; x and y as on a sphere of radius N + h; z is derivation D8. | M&C §2.6.3, p. 35, Eqs. (2.73), (2.74a), (2.74b) | page image |
| 29 | The way back has no simple formula; Vallado iterates (Algorithm 12), M&C give a closed form; test at the poles. | Vallado §3.4.4, pp. 170–172, Algorithm 12; M&C §2.6.3, p. 35, Eq. (2.77) | text; page image M&C |
| 30 | Key: geodetic latitude is the angle of the normal, not of r. | M&C §2.6.3, p. 34 | page image |
| 31 | Axes that ride with the satellite serve relative motion and orbit errors. | Vallado §3.3.3, pp. 155–156 | text |
| 32 | RIC: R along the position vector; C along the angular momentum, normal to the orbit; I = C × R completes the set; Vallado calls it RSW. | Vallado §3.3.3, pp. 155–157, Fig. 3-15 | text |
| 33 | I is along v only on circular orbits and at periapsis and apoapsis; elsewhere v leans away from I. | Vallado §3.3.3, p. 156 | text |
| 34 | M&C's LVLH: z to the Earth's centre, y against the orbit normal, x completes the set; other groups define LVLH differently: state yours. | M&C §2.6.4, p. 36, Eq. (2.78); Vallado §3.3.3, pp. 156–157 | page image M&C; text Vallado |
| 35 | Key: the matrix with rows R, I, C (in ECI) turns ECI components into RIC components; each row is one axis of the frame, as in Module 1. | M&C §2.6.4, p. 36, Eq. (2.79) (A_IO has the axes as columns, so its transpose has them as rows) | page image |
| 36 | Recap (key): the Earth's angle runs on UT1; a Julian day starts at noon; GMST turns ECI into ECEF with one rotation about z; geodetic latitude follows the normal; RIC rides with the satellite; LVLH needs a stated convention. | Vallado §3.5.1, pp. 179–183; M&C §2.6.3, pp. 32–34; §2.6.4, p. 36; Vallado §3.3.3, pp. 156–157 | as rows 5, 12, 19, 30, 32, 34 |

Uncited blocks: the second intro block ("Let's compute it … seven point seven kilometres",
computed), the cost of the wrong clock (computed), where you are (course map), goals,
plan, the questions to the viewer, "Only the first term …" and "Now add one solar day …"
(computed), the ECI/ECEF worked example (computed), the equator-speed answer (computed),
the recap intro and the pointer to the notebook.

## Computed on screen (no citation needed)

- Circular speed at 400 km: √(μ/(R⊕ + 400)) = 7.67 km/s, shown 7.7 km/s; 1 s → 7.7 km.
- GPS − UTC in 2009: 34 − 19 = 15 s; 15 s × 7.67 km/s = 115 km ("more than a hundred") for a satellite at 400 km, not for a GPS satellite (≈ 3.9 km/s, ≈ 58 km).
- 0.9 s × 7.292115e-5 rad/s × 6378.137 km = 0.42 km.
- JD of 20 March 2026, 14:30 UT1 by Algorithm 14: 743 542 − 3 547 + 91 + 20 + 1 721 013.5 +
  0.6042 = 2 461 120.1042 (asserted against an independent day count from J2000.0 with
  Python's datetime; Algorithm 14 also reproduces Vallado's Example 3-4 in the code, not on
  screen). T = 0.2622.
- GMST at T_UT1 = 0: 67 310.548 s → 280.46°; at T = 1/36 525 (one solar day later): 281.45°;
  the Earth turned 360.99° (asserted). The code also reproduces Vallado's Example 3-5
  (152.5788°) as a check, not on screen.
- r_ECI = (7000, 0, 0) km at θ = 280.46°: r_ECEF = (1270.9, 6883.7, 0.0) km (asserted).
- 50″/yr × 25 yr = 0.347° ≈ 0.35°; × 7000 km = 42 km.
- Equator speed ω⊕ R⊕ = 0.465 km/s ("about zero point four seven").
- WGS-84: f = (a − b)/a = 1/298.257, a − b = 21.38 km.
- Geodetic minus geocentric latitude on WGS-84 (h = 0), found numerically from the direction
  of the ellipse normal (no closed z formula in the code): 0 at 0° and 90°, maximum 0.1924°
  = 11.5′ near 45° (asserted < 12′, M&C); 0.1924° × 6378 km = 21.4 km (consistent with
  Vallado's "about 20 km").
- RIC sketch (e = 0.5): Î parallel to v at ν = 0° and 180°, more than 10° apart at ν = 69°;
  LVLH x̂ = ŷ × ẑ = Î (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L3 recap `M = n(t − t_p)`, `M = E − e sin E`, `r = f r₀ + g v₀` | Vallado p. 46, Eq. (2-6) (T → t_p); p. 83, Eq. (2-58) (page images) |
| `TT = TAI + 32.184 s` | Vallado p. 190, Eq. (3-49) (page image) |
| ±0.9 s band, ΔUT1 dots | Vallado p. 180 (page image); Table 3-4, p. 191 (26 values copied, asserted |ΔUT1| < 0.9) |
| `ω⊕ = 7.292115 × 10⁻⁵ rad/s`, `R⊕ = 6378.137 km` | Vallado p. 132 (page image); M&C p. 34 (page image) |
| Algorithm 14 (two lines) and "valid 1 March 1900 to 28 February 2100" | Vallado p. 183 (page image); p. 182 text |
| `J2000.0 = JD 2 451 545.0`, "1 January 2000, noon, TT", `T = (JD − 2 451 545.0)/36 525` | Vallado p. 183 (epoch list), p. 184, Eq. (3-42) (page images) |
| "sidereal day: 23 h 56 min 4 s", "solar day: 24 h", "extra turn about 1° a day" | Vallado p. 180 (page image); p. 176 |
| GMST picture: from ECI x̂ to Greenwich, counter-clockwise seen from the north pole | Vallado p. 184 (positive counter-clockwise from the north pole), p. 185; M&C p. 32 |
| Eq. (3-47) (three lines), "mod 86 400 s", "divide by 240" | Vallado p. 188 (page image); M&C p. 34 (page image) |
| `r_ECEF = R₃(θ_GMST) r_ECI`, `R₃(θ) = [[cos, sin, 0], [−sin, cos, 0], [0, 0, 1]]` | M&C p. 32, Eq. (2.67) (page image) |
| `r_GCRF = [P][N][R][W] r_ITRF` and the four names | Vallado p. 204, Eq. (3-57); p. 208, Fig. 3-26 |
| "≈ 50″ per year", "up to ≈ 17″", "tenths of 1″", "0.1″ ≈ 3 m" | Vallado pp. 206, 207, 209 (page images) |
| `v_ECI = v_ECEF + ω⊕ × r` | Vallado p. 167, Eq. (3-25) (page image) |
| `a = 6378.137 km`, `b = 6356.752 km`, `f = (a − b)/a ≈ 1/298.257`, `e² = f(2 − f)` | M&C p. 34, Eqs. (2.71), (2.72) (page image) |
| geocentric φ′ = angle of r, geodetic φ = angle of the normal; "most maps: geodetic" | M&C p. 34, Fig. 2.4 (page image); Vallado p. 134 |
| `N = a/√(1 − e² sin²φ)`, `x = (N + h) cos φ cos λ`, `y = (N + h) cos φ sin λ`, "z = ? derivation D8" | M&C p. 35, Eqs. (2.73), (2.74a), (2.74b) (page image; symbols swapped to the lesson's) |
| "Vallado iterates (Algorithm 12)", "M&C give a closed form" | Vallado pp. 170–172; M&C p. 35, Eq. (2.77) (page image) |
| `R̂ = r/r`, `Ĉ = h/h`, `Î = Ĉ × R̂`, "Vallado calls it RSW" | lesson; Vallado pp. 155–157 |
| "I along v only: circular orbits, periapsis and apoapsis" | Vallado p. 156 |
| `ẑ = −R̂`, `ŷ = −Ĉ`, `x̂ = ŷ × ẑ` | M&C p. 36, Eq. (2.78) (page image) |
| `[R̂ᵀ; Îᵀ; Ĉᵀ] r_ECI = r_RIC`, "rows = the frame's axes in ECI" | M&C p. 36, Eq. (2.79) (transpose); Module 1 convention |

## Lesson text versus book

Checked `lessons/m03/L4_frames_and_time.md` against the pages above. The formulas agree.
Remarks, no disagreement in substance:

- M&C write λ for geodetic latitude and φ for longitude (Eqs. 2.73–2.77); the lesson and the
  lecture use φ for latitude and λ for longitude.
- The lesson cites the WGS-84 flattening 1/298.257223563 from Karney (2013). M&C give a and
  b (p. 34); f = (a − b)/a = 1/298.25722 from those values. The lecture shows 1/298.257.
- The lesson's RIC formulas are not printed as equations in Vallado; Vallado defines RSW in
  words and in Fig. 3-15 (pp. 155–157). The lesson's form is consistent with them.
- The lesson cites Vallado p. 185 for GMST; the definition of sidereal time starts on p. 184
  (§3.5.2) and continues on p. 185.
- Vallado's Algorithm 14 is the lesson's JD formula, with the time term rearranged.

## Left out (no source read, or a spoiler)

- The ECEF z coordinate of a geodetic point (derivation D8): neither shown nor in the code.
- The steps of Vallado's Algorithm 12 and M&C's Eq. (2.77): named only.
- RIC velocity components (drill m03.local-frames) and the place where Î and v differ most
  (check-yourself question 3): not stated.
- The westward ground-track shift per orbit (the notebook's "See it" question) and the
  check-yourself question on an eastward shift of 0.25°: not discussed.
- TDB, the equation of the equinoxes, astronomic latitude (< 40″): in the lesson, left out of
  the lecture to keep six ideas.

## Narration changes for the voice (Phonon, Preston)

- "UT1" is written "UT one" and "J2000" "J two thousand" (an unspaced acronym followed by a
  digit is not spelled by the framework). "4713 BC" is written "forty seven thirteen BC".
- Acronyms unspaced (TAI, TT, UTC, GPS, ECI, ECEF, GMST, WGS, RIC, RSW, LVLH): spelled by the
  framework.
- Numbers with many digits are not read in full (the JD is "about two point four six million
  days"; the ECEF components are shown, not read).
- Two blocks were reworded after the take checks flagged hiccups: "at both poles" (latitude
  curve) and "So ECI components go in, and RIC components come out" (RIC matrix).
- Verification v1 changes: "a satellite at four hundred kilometres" (#4), "INT means you drop the fraction"
  (#16), "probably the most common error" (#17), "a simplified sidereal rotation, by the mean angle GMST"
  (#33, with the screen line "we keep a simplified [R]: the mean angle GMST"), "very close to the local
  vertical" (#42). The two recap key blocks are one block now (no 1.4 s gap between them).
- Pronunciation of precession/precesses, nutation and sidereal: handled by PHONON_RESPELL in
  gnclab/lecture_anim.py (not by respelling the narration).
