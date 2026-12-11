# Verification v1: m03.L4 "Frames and time"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m03/L4_frames_and_time.py (58 `say` blocks incl. `key_after`; 37 cited, 21 uncited). Rendered video: lectures_v4/m03/L4.mp4 (615.3 s; all 58 narration texts in L4.json match the .py; the video is newer than the .py).
Claims table lectures/m03/L4_frames_and_time.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 46, 83, 132, 134, 152, 155, 156, 157, 167, 170, 172, 174, 175, 176, 179, 180, 181, 182, 183, 184, 185, 188, 190, 191, 204, 205, 206, 207, 208, 209; M&C pp. 32, 34, 35, 36. Text layer: Vallado pp. 63, 151, 153 (and the table of contents for §3.4.4, p. 169).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m03L4/chk.py: own Algorithm 14 typed from p.183 with Vallado's ((s/60 + min)/60 + h)/24 term, cross-checked with a datetime day count and Example 3-4; own Eq. 3-47 with mod 86 400 and ÷240, cross-checked with Example 3-5 = 152.5787°; own passive R3; geodetic − geocentric latitude from tan φ′ = (1 − e²) tan φ, not the lecture's bisection): v(400 km) = 7.669 km/s → 7.7; 15 s × 7.669 = 115 km (a GPS satellite at a = 26 560 km: 3.87 km/s → 58 km); 0.9 s ω⊕ R⊕ = 0.419 km; JD(2026-03-20 14:30) = 743 542 − 3 547 + 91 + 20 + 1 721 013.5 + 0.6042 = 2 461 120.1042, T = 0.2622; GMST(T = 0) = 280.4606°, one solar day later 281.4463°, turn 360.9856°; R3(280.46°)(7000, 0, 0) = (1270.9, 6883.7, 0.0) km; 50″ × 25 = 0.347°, × 7000 km = 42.4 km; ω⊕R⊕ = 0.4651 km/s; WGS-84 a − b = 21.385 km, 1/f = 298.2572, e² = 0.006694; max φ − φ′ = 0.1924° (11.55′) at 45.1°, × a = 21.4 km; N(40°) = 6386.98 km; 0.1″ = 3.09 m; angle Î–v on the e = 0.5 sketch: 0° at ν = 0°, 180°, 30° at 120°.
Conventions: the lecture uses the lesson's and the books': TT = TAI + 32.184 s (Eq. 3-49); JD by Algorithm 14; T = (JD − 2 451 545.0)/36 525 (3-42); θ_GMST by Eq. (3-47) with T_UT1, reduced mod 86 400 s, ÷240 (M&C p.34); r_ECEF = R3(θ_GMST) r_ECI with M&C's passive matrix (2.67) (screen matrix verbatim); v_ECI = v_ECEF + ω⊕ × r (3-25, v_org = 0); WGS-84 a, b, f, e² (2.71–2.72); N, x, y (2.73, 2.74a, b) with the lesson's φ = latitude, λ = longitude (M&C swap the letters); RIC = Vallado's RSW; LVLH = M&C (2.78). Same as lessons/m03/L4_frames_and_time.md. Lesson remark: none in substance (the lesson's "about 40 km" matches the lecture's 42 km at 7000 km).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson four, the last lesson of Module three. Vallado puts it simply" | CONFIRMED | p.174 §3.5: in astrodynamics time is "especially critical because objects move so far so quickly" (paraphrase keeps the meaning) | none |
| 2 | "Let's compute it. At four hundred kilometres" | OK-uncited | computed √(μ/6778.137) = 7.67 → 7.7 km/s, 1 s → 7.7 km | none |
| 3 | "Here is a real case. GPS satellites keep their own time scale" | CONFIRMED | p.181 "GPS Time": epoch January 6, 1980; "GPS is not adjusted" for leap seconds; p.191 Table 3-4: GPS − UTC = ΔAT − 19 s, ΔAT = 34 s on 1 Jan 2009 → 15 s. Screen "starts 6 Jan 1980 · no leap seconds", "15 s ahead (2009)" correct | none |
| 4 | "Read the wrong clock, and that satellite is off by more than a hundred kilometres" | WRONG (referent) | the sentence follows "GPS satellites keep their own time scale", so "that satellite" reads as a GPS satellite; a GPS satellite moves at about 3.9 km/s, so 15 s is about 58 km (computed), not "more than a hundred". The screen uses the 400 km speed (15 s × 7.7 km/s ≈ 115 km) | "Read the wrong clock, and a satellite at four hundred kilometres is off by more than a hundred kilometres along its orbit." (optional: screen "15 s × 7.7 km/s (400 km orbit) ≈ 115 km") |
| 5 | "This is Module three, lesson four. So far, your orbits live in an inertial frame" | OK-uncited | course map; m04 covers J2, drag, TLE/SGP4 and ground tracks (gnclab/content/m04.py) | none |
| 6 | "A quick look back at lesson three. Mean anomaly grows evenly with time" | CONFIRMED | p.46 Eq. (2-6) M = n(t − T) = E − e sin E; p.63 Newton's iteration recommended; p.83 Eq. (2-58). Thumbnails M = n(t − t_p), M = E − e sin E, r = f r₀ + g v₀ correct | none |
| 7 | "By the end, you can do four things" (key) | OK-uncited | goals; the lesson's three objectives, split into four | none |
| 8 | "Here is the plan. Six ideas, then a short recap" | OK-uncited | agenda: 6 chapters + Recap | none |
| 9 | "You want the Earth's angle at some instant. Which clock should you read?" | OK-uncited | question | none |
| 10 | "Atomic clocks give TAI, international atomic time" | CONFIRMED | p.190 §3.5.3: TAI counts cycles of a cesium-133 transition; §3.5.4: TT is the timescale "of apparent geocentric ephemerides"; Eq. (3-49) TT = TAI + 32.184 s; p.191: predefined constant offset. Screen formula correct | none |
| 11 | "UT one is time read from the Earth's actual rotation" | CONFIRMED | p.175: sidereal and solar time are based on the Earth's rotation; p.179: UT1 from UT0 corrected for polar motion; p.180: UTC from atomic clocks, follows UT1 within ±0.9 s, UT1 "varies irregularly", leap seconds; p.188 Eq. (3-47) takes UT1. All 26 ΔUT1 dots equal Table 3-4 (p.191, image) and lie inside ±0.9 s | none |
| 12 | "This course uses UTC in place of UT one. How far off" | OK-uncited | question; course choice as in the lesson | none |
| 13 | "Let's compute it. Zero point nine seconds, times the Earth's rotation rate" | CONFIRMED | p.132: ω⊕ = 7.292 115 × 10⁻⁵ rad/s; M&C p.34: a = 6 378 137.0 m. 0.9 × ω⊕ × R⊕ = 0.419 km → "0.42 km", "about zero point four" (computed) | none |
| 14 | "So the Earth's angle needs UT one. UTC is close enough" (key) | CONFIRMED | p.188 footnote: UT1 is the input; for precise applications compute UT1 first; "this course" = lesson decision | none |
| 15 | "Calendars are awkward to compute with. Months differ in length" | CONFIRMED | p.182: JD measured in days from January 1, 4713 B.C., 12:00; JD starts at noon; calendar has "periodic steps" (leap years). Screen "day 0 / 1 Jan 4713 BC, noon", "one Julian day" noon–noon correct | none |
| 16 | "For dates between nineteen hundred and twenty one hundred, Vallado's algorithm fourteen" | UNSUPPORTED (sentence 2) | p.182–183: Algorithm 14, valid 1 March 1900 to 28 February 2100, INT = truncation, an "empirical formula"; screen formula equals Algorithm 14 (time term rearranged) and the validity line is exact: CONFIRMED. "The integer parts take care of the months" is not in the source, and the INT{7[Y + …]/4} term handles the leap years, not the months | "INT means you drop the fraction." (or drop sentence 2) |
| 17 | "Let's compute one. The twentieth of March, twenty twenty six" | UNSUPPORTED (sentence 4) | p.184 Example 3-4 note: 14 hours, not 2, is "probably the most common error"; the narration drops "probably". Six terms and JD 2 461 120.1042 recomputed and correct | "Vallado calls this probably the most common error." |
| 18 | "Many formulas count time from the epoch J two thousand" | CONFIRMED | p.183: J2000.0 = 2,451,545.0 = January 1, 2000 12:00 TT; p.184 Eq. (3-42) and "many relations … use the number of Julian centuries from … J2000.0"; T = 0.2622 (computed) | none |
| 19 | "Time for a quick check. A Julian date ends in point five" | OK-uncited | question | none |
| 20 | "Midnight. A Julian day starts at noon" (key) | CONFIRMED | p.182 (starts at noon); p.183 (MJD = JD − 2 400 000.5 begins each day at midnight) | none |
| 21 | "How long does the Earth take to turn once?" | OK-uncited | question | none |
| 22 | "Against the stars, one turn takes twenty three hours, fifty six minutes" | CONFIRMED | p.176 Fig. 3-21 (23ʰ 56ᵐ 4.0905ˢ, solar day 24ʰ); p.180 | none |
| 23 | "Why the difference? In one day, the Earth also moves about one degree" | CONFIRMED | p.176: the days differ "mainly" because of the orbital motion, roughly one degree per day; "the Earth must rotate almost one degree extra per solar day". Sketch (marker parallel to the star ray after 360°, red extra arc, "drawn larger") consistent | none (optional: Vallado's picture is about seeing the Sun again; "face away from the Sun" matches the lecture's marker, not his wording) |
| 24 | "This angle has a name. Greenwich mean sidereal time is the angle" | CONFIRMED | p.184: sidereal time positive counter-clockwise seen from the North pole; p.185: hour angle of the vernal equinox, at Greenwich = GMST; M&C p.32: GMST is the rotation angle between GCI (x to the mean vernal equinox) and ECEF (x to the prime meridian) | none |
| 25 | "Vallado gives it as one cubic polynomial in T" | CONFIRMED | p.188 Eq. (3-47) (image; screen writes 876 600ʰ as 876 600 · 3600 s); Example 3-5: reduce within 86 400 s, divide by 240; M&C p.34 same | none |
| 26 | "Take T equal to zero. What is left of the formula?" | OK-uncited | question | none |
| 27 | "Only the first term. Sixty seven thousand three hundred ten seconds" | OK-uncited | computed 67 310.548 41/240 = 280.46° | none |
| 28 | "Now add one solar day. Let's compute it" | OK-uncited | computed 281.45°; 360.99° turned | none |
| 29 | "In one solar day, the Earth turns once, plus almost one degree" (key) | CONFIRMED | p.176 ("a little more than 360° during one solar day") | none |
| 30 | "ECI has its origin at the Earth's centre, and axes that do not rotate" | CONFIRMED | M&C p.32: GCI origin at the Earth's centre of mass, axes to the mean North pole and mean vernal equinox; ECEF ε₃ = i₃, ε₁ to the prime meridian, rotates with the Earth; Vallado p.151 (K through the North Pole), p.152 (ITRF fixed to the rotating Earth, called ECEF) | none |
| 31 | "So one rotation about z, by the GMST angle, connects the two" | CONFIRMED | M&C p.32 Eq. (2.67); screen R3(θ) verbatim | none |
| 32 | "Let's compute it, at T equal to zero. A satellite sits seven thousand kilometres out" | OK-uncited | computed (1270.9, 6883.7, 0.0) km; R3ᵀ returns (7000, 0, 0) | none |
| 33 | "This simple model leaves things out. The full chain has four rotations" | UNSUPPORTED (sentence 4 and the box on [R]) | p.204 Eq. (3-57) [P][N][R][W] and p.208 Fig. 3-26: CONFIRMED. But Vallado's [R] uses apparent sidereal time (Fig. 3-26: R3[θ_GAST]), while the course keeps R3(θ_GMST); the lesson lists the equation of the equinoxes as also ignored. "We keep only the sidereal rotation" equates the two | "We keep only a simplified sidereal rotation, by the mean angle GMST." (optional: label "sidereal rotation (we use GMST)") |
| 34 | "The Earth's axis precesses, about fifty arcseconds a year" | CONFIRMED | p.206: general precession about 50″ per year in longitude; p.207: nutation maximum about 17″ in longitude (9″ in obliquity); polar motion = motion of the rotation axis relative to the crust; p.209 Table 3-5: pole coordinates up to 0.54″, 0.1″ ≈ 3.09 m | none (optional: "in longitude", as in the lesson) |
| 35 | "Use this model on J two thousand positions, twenty five years later" | OK-uncited | question | none |
| 36 | "Let's compute it. Fifty arcseconds a year, for twenty five years" | CONFIRMED | computed 0.347° and 42.4 km (lesson: "about 40 km"); p.205: highly accurate simulations need the pseudoinertial reductions of §3.7 | none (optional: "up to about forty two kilometres", because the shift depends on where the point lies relative to the precession axis; add p.167 "precise applications must specify inertial or Earth-fixed vectors (Sec. 3.7)") |
| 37 | "One more trap. Velocity is not only rotated" | CONFIRMED | p.167 Eq. (3-25) with v_org = 0; p.132 ω⊕. Screen v_ECI = v_ECEF + ω⊕ × r correct | none |
| 38 | "Time for a quick check. A point rests on the equator" | OK-uncited | question | none |
| 39 | "In ECEF, its velocity is zero. In ECI, it moves at omega times the radius" | OK-uncited | computed 0.4651 km/s; screen "≈ 0.465", spoken "about zero point four seven" (rounding, consistent) | none |
| 40 | "Positions take one rotation by GMST. Velocities also need omega cross r" (key) | CONFIRMED | M&C p.32 Eq. (2.67); Vallado p.167 Eq. (3-25) | none |
| 41 | "The Earth is close to an ellipsoid. WGS eighty four puts the equatorial radius" | CONFIRMED | M&C p.34: geoid approximated by an ellipsoid of revolution; a = 6 378 137.0 m, b = 6 356 752.3142 m; Eqs. (2.71), (2.72); f ≈ 1/298.257. a − b = 21.38 km (computed). Screen a, b, f, e² = f(2 − f) correct | none |
| 42 | "That creates two latitudes. Geocentric latitude is the angle of the position vector" | UNSUPPORTED (apposition "the local vertical") | M&C p.34: geocentric = angle of the radius vector, geodetic = angle of the normal to the reference ellipsoid; Vallado p.134: most maps use geodetic latitude: CONFIRMED. But Vallado p.134 says the plumb line is perpendicular to the geoid, p.153 that sites use geodetic or astronomical latitude for the vertical, and the lesson says astronomic and geodetic latitude differ by up to about 40″: the ellipsoid normal is close to, not the same as, the local vertical | "…the angle of the normal to the ellipsoid, very close to the local vertical." |
| 43 | "On the real Earth, how big is the difference?" | OK-uncited | question | none |
| 44 | "Let's compute it. The difference is zero at the equator and at both poles" | CONFIRMED | computed: 0 at 0° and 90°, max 0.1924° at 45.1°; M&C p.35: "12 arcmin at most" (11.5′); Vallado p.170: the difference "can cause errors up to about 20 km" (screen "up to about 20 km") | none (optional: say "up to about twenty kilometres", as on screen) |
| 45 | "To get ECEF from geodetic coordinates, first find N" | CONFIRMED | M&C p.35 Eqs. (2.73), (2.74a), (2.74b) (λ ↔ φ swapped to the lesson's letters); p.34 Fig. 2.4 shows N along the normal to the z axis; N = x/cos φ at h = 0 (computed). z not given (D8) | none |
| 46 | "The way back, from ECEF to latitude, has no simple formula" | CONFIRMED | M&C p.35: "not straightforward", closed form Eq. (2.77); Vallado p.172 Algorithm 12 (LOOP … UNTIL, separate height formula near the poles), §3.4.4 (contents: from p.169). "Test yours at the poles" = lesson advice (grader tests the poles) | none |
| 47 | "Geodetic latitude is the angle of the normal, not the angle of r" (key) | CONFIRMED | M&C p.34 | none |
| 48 | "Last idea. For relative motion, and to describe orbit errors" | CONFIRMED | Vallado p.155: RSW "applies to studies of relative motion", moves with the satellite; p.156: "often used to describe orbital errors" | none |
| 49 | "The RIC frame does this. R points along the position vector" | CONFIRMED | Vallado p.156–157, Fig. 3-15: R along the radius vector, W normal to the orbit plane (opposite the pitch axis, which is opposite h, p.157), S completes the set; RIC formulas as in the lesson; sketch: Î = Ĉ × R̂ with Ĉ out of the screen, counter-clockwise motion (checked) | none |
| 50 | "Is I always along the velocity?" | OK-uncited | question | none |
| 51 | "No. Only on a circular orbit, and at periapsis and apoapsis" | CONFIRMED | Vallado p.156 ("except for circular orbits or for elliptical orbits at apogee and perigee"); sketch angle up to 30° (computed) | none |
| 52 | "LVLH is the trap. Markley and Crassidis point z at the Earth's centre" | CONFIRMED | M&C p.36 Eq. (2.78a–c), "the most common case"; Vallado p.156 (RSW also called LVLH), p.157 ("Some organizations define the LVLH frame differently … Be sure which convention is assumed"). Sketch at ν = 120°: ẑ to the focus, x̂ = Î, ŷ into the screen (checked) | none |
| 53 | "Time for a quick check. Write R, I and C in ECI, as the rows of a matrix" | OK-uncited | question | none |
| 54 | "So ECI components go in, and RIC components come out" (key) | CONFIRMED | M&C p.36 Eq. (2.79) A_IO = [o₁ o₂ o₃] (columns), so A_OI has the axes as rows; Module 1 convention | none |
| 55 | "Here are the six ideas again, in four pictures" | OK-uncited | transition | none |
| 56 | "The Earth's angle runs on UT one, and a Julian day starts at noon" (recap, key) | CONFIRMED | as #11, #20, #31 | none |
| 57 | "Geodetic latitude follows the normal of the ellipsoid" (recap, key) | CONFIRMED | as #47, #49, #52 | none |
| 58 | "Next, open the lesson notebook. Write the nine functions" | OK-uncited | instruction; the lesson lists nine functions, D8 and `gnclab check m03.L4` | none |

## Counts (58 blocks)

- CONFIRMED: 33 (1, 3, 6, 10, 11, 13, 14, 15, 18, 20, 22, 23, 24, 25, 29, 30, 31, 34, 36, 37, 40, 41, 44, 45, 46, 47, 48, 49, 51, 52, 54, 56, 57)
- WRONG: 1 (#4 "that satellite is off by more than a hundred kilometres" after the GPS sentence)
- UNSUPPORTED: 4 (#16 "the integer parts take care of the months"; #17 "the most common error" without "probably"; #33 "we keep only the sidereal rotation" (GMST, not Vallado's GAST [R]); #42 ellipsoid normal = "the local vertical")
- OK-uncited: 20 (2, 5, 7, 8, 9, 12, 19, 21, 26, 27, 28, 32, 35, 38, 39, 43, 50, 53, 55, 58)

Total 33 + 1 + 4 + 20 = 58.

## On-screen formulas and numbers

All formulas correct against the page images: TT = TAI + 32.184 s (3-49); ±0.9 s band and 26 ΔUT1 values (p.180, Table 3-4); ω⊕, R⊕ (p.132; M&C p.34); Algorithm 14 and its validity dates (pp.182–183); J2000.0 = JD 2 451 545.0, 1 Jan 2000 noon TT, T = (JD − 2 451 545.0)/36 525 (p.183, 3-42); sidereal day 23 h 56 min 4 s, solar day 24 h (p.176); Eq. (3-47), mod 86 400 s, ÷240 (p.188; M&C p.34); r_ECEF = R3(θ_GMST) r_ECI and R3 (2.67); r_GCRF = [P][N][R][W] r_ITRF (3-57); ≈ 50″/yr, ≈ 17″, a few tenths of 1″, 0.1″ ≈ 3 m (pp.206–209); v_ECI = v_ECEF + ω⊕ × r (3-25); a, b, f = (a − b)/a ≈ 1/298.257, e² = f(2 − f) (2.71–2.72); N, x, y (2.73–2.74b); R̂, Ĉ, Î (lesson, Fig. 3-15); ẑ = −R̂, ŷ = −Ĉ, x̂ = ŷ × ẑ (2.78); [R̂ᵀ; Îᵀ; Ĉᵀ] r_ECI = r_RIC (2.79 transposed). All numbers recomputed and correct (list in the header). Issues: only the narration items above.

## Examiner rule (drills m03.julian-date, m03.sidereal, m03.geodetic, m03.local-frames; derivation D8)

No spoiler found. Not shown or spoken: the ECEF z coordinate (D8; screen "z = ? derivation D8"; the sketch shows where the normal meets the z axis, which is the geometry the lesson itself points to, not the result); the RIC velocity components (m03.local-frames); the steps of Algorithm 12 or Eq. (2.77). Algorithm 14, T, Eq. (3-47), R3, N, x and y are on screen, but the lesson's Read section prints all of them; the worked JD (20 March 2026) and the GMST at T = 0 are the lecture's own examples, not drill items. The lesson's check-yourself question 1 (≈ 361° per solar day) is answered by #23/#29 at the level of the lesson's Read text; questions 2 and 3 are not answered.

## Frame review (one frame at the end of every block; 1 frame/s at 236–259 s, 309–324 s, 512–546 s; full 1920×1080 crops for details)

- 0–18.6 s: the orbit circle runs through the caption "sketch, not to scale".
- 89–111 s: the "θ = ?" label (with its background box) sits on the Greenwich line and the angle arc.
- 258–283 s: the "θ_GMST" label box covers part of the Greenwich line and touches the arc.
- 332–349 s: the satellite dot (7000 km) is drawn on the Earth's rim and touches the blue ECEF ŷ arrow; the "r" label touches the ECI x̂ axis; the dashed shadow onto ŷ is hidden under the dot (only one of the two shadows is visible). 309–349 s: the ECEF ŷ arrow (10.5°) lies almost on the ECI x̂ axis; the two labels are crowded.
- 398–432 s: the ω⊕ "out of the screen" symbol touches the Earth's rim.
- 447–479 s: the φ′ label touches its own white arc, close to the yellow normal.
- 538–546 s: at periapsis the yellow v arrow covers the green Î arrow (intended), but the R̂ label is about 0.1 units from "I along v only:".
- 586–607 s (recap): the caption "UT1 turns the Earth" sits above a Julian-day bar that shows nothing about UT1; the RIC thumbnail arrows are short and the Î and v heads overlap.
- Text below the phone minimum (exempted with fitw/mark_small, so the audit did not report it; effective sizes recomputed): 166–178 s "valid 1 March 1900 …" (≈ 28); 248–258 s "extra turn: about 1° a day (drawn larger)" (≈ 26); 309–349 s "ECEF: x through Greenwich" list (≈ 29); 361–383 s precession/nutation/polar motion list (MathTex ≈ 39 < 44, Text ≈ 28); 375–383 s "J2000 positions, 25 years later?" (≈ 26); 406–432 s "a point at rest on the equator" (≈ 28.5); 447–479 s latitude definitions (≈ 27); 466–479 s "mix them up: up to about 20 km" (≈ 26); 496–512 s "ECEF → latitude" list (≈ 27); 546–561 s LVLH list (Text ≈ 25, MathTex ≈ 34); 598–607 s "RIC rides along · name your LVLH" (≈ 26). Shorten the texts or give them more width.
- Silences > 1.2 s that are not think pauses: 596.9 s (1.4 s, between the two recap blocks).
- Visuals match the narration elsewhere (sidereal-day sketch, GMST rotation 280.46° → 281.45°, ECEF numbers, latitude curve peak 0.19° near 45°, RIC/LVLH triads).

## Pronunciation check (precession, nutation, sidereal)

Method: each clip cut from L4.mp4 and transcribed with faster-whisper small.en, without a prompt and with an initial_prompt naming the words; word windows also transcribed alone with a neutral prompt listing both readings ("procession, precession, mutation, nutation, side real, sidereal, sidereel"). Control: the same Phonon voice (Preston, seed 1) synthesised the same phrases with trial respellings; those were heard correctly without any prompt ("pre-session" → precession 0.95, "pre-sesses" → precesses 0.95, "new-tation" → Nutation 0.71, "sigh-deerial" → sidereal 0.84), while the plain spellings were again heard as "processes", "mutation" and "sidereel".

| time | block | word | no prompt | with the word named | verdict |
|---|---|---|---|---|---|
| 245.3 s | 22 | sidereal (day) | "side real" / "SideReel" | sidereal (p 0.51) | MISPRONOUNCED |
| 261.5 s | 24 | sidereal (time) | "side real" | sidereal (p 0.37); neutral prompt: still "side real" | MISPRONOUNCED |
| 354.3 s | 33 | precession | "Procession" / "Percession" | precession (p 0.65) | MISPRONOUNCED (mildest case) |
| 354.9 s | 33 | nutation | "mutation" (p 0.83) | nutation (p 0.50) | MISPRONOUNCED |
| 355.9 s | 33 | sidereal (rotation) | "sidereel" | sidereal (p 0.52) | MISPRONOUNCED |
| 359.2 s | 33 | sidereal (rotation) | "sidereel" (p 0.98) / "side reel" | sidereal | MISPRONOUNCED |
| 361.7 s | 34 | precesses | "processes" (p 0.70–0.85) | precesses (p 0.64); neutral prompt: still "processes" | MISPRONOUNCED |
| 364.9 s | 34 | nutation | "Mutation" (p 0.90) | still "Mutation" (p 0.54) | MISPRONOUNCED |

Required change (framework, not the lecture file): PHONON_RESPELL entries for "precession(s)" → "pre-session", "precess(es)" → "pre-sess(es)", "nutation" → "new-tation", "sidereal" → "sigh-deerial" (each tested above), then re-render blocks 22, 24, 33 and 34. Until then the lecture can reword ("star time" is not a synonym; keep the terms and wait for the respelling).

Audit note: the take warnings in L4.json list "delete: 'matrix'" for every acronym (GPS, ECI, ECEF, UTC, …). The audio does not say "matrix" (block 24 transcript: "… from the ECI x axis …"); the reference text of the take check inserts "matrix" before spelled acronyms. This is a false positive of the check, not a voice error.

## Claims table

Consistent in count (37 rows = 37 cited blocks). Row 9 must drop "integer parts for the months" with #16; row 10 must say "probably the most common error" (#17); row 20 must note that Vallado's [R] uses GAST and the course GMST (#33); row 26 must drop "(local vertical)" or say "close to" (#42). The "Computed on screen" line for 115 km must name the 400 km orbit (#4). Section numbers are right (§3.4.4 for Algorithm 12 per the table of contents; the text-layer map labels p.172 as §3.4.3).

## Optional points

- #23: Vallado says the days differ "mainly" because of the orbital motion.
- #34: "about fifty arcseconds a year in longitude" (lesson wording).
- #36: "up to about forty two kilometres"; cite p.167 or p.207 for "precise applications" besides p.205.
- #44: say "up to about twenty kilometres", as on screen.
- #51 audio: the take check heard "apoapsis" as "apopesis" (538 s); listen once.
