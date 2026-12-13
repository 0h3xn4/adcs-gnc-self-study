# m04.L4 — TLEs, SGP4 and ground tracks: claims table

Lecture source: `lectures/m04/L4_tle_sgp4.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures, M03 L1–L4 and M04 L1).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (main source for this orbit
lecture). **Acciarini et al. 2024** = G. Acciarini, A. G. Baydin, D. Izzo,
"Closing the gap between SGP4 and high-precision propagation via
differentiable programming", arXiv:2402.04830v5 (PDF in
`$S/open/acciarini2024/`; page numbers are the printed page numbers of the
PDF). **Levit & Marshall 2010** = C. Levit, W. Marshall, "Improved orbit
predictions using two-line elements", arXiv:1002.2277v1 (PDF in
`$S/open/levit2010/`; printed page numbers). **sgp4 2.27 documentation** =
the README of the installed `sgp4` package, version 2.27 (file
`sgp4-2.27.dist-info/METADATA` in the course venv; sections "Usage" and
"Gravity", and the introduction before "Usage"). **sgp4/io.py** = the
module `sgp4/io.py` of the same installed package (functions `twoline2rv`,
`compute_checksum`), a port of Vallado et al. 2006 (the lesson cites the
same file). Pages are printed page numbers. "Page image" means that I read
the passage or equation from a rendered image of the page, not from the text
layer. Page images read in this session: Vallado pp. 106, 122, 135, 140, 170,
180, 188, 233, 262, 263, 551, 676. Text layer read: Vallado pp. 105–107,
120–123, 132, 135–138, 140, 170, 180, 183, 188, 220, 231–233, 247, 261–263,
551, 565–566, 659, 676, 692–693, 696–698. Open sources: Acciarini et al. 2024
pp. 1–4 (text); Levit & Marshall 2010 pp. 1–6 (text).

**The TLE on screen.** The lecture shows the ISS element set printed in the
sgp4 2.27 documentation ("Usage": `1 25544U 98067A   19343.69339541 …` /
`2 25544  51.6439 211.2001 …`), and says so on screen and in the narration.
It does **not** show the lesson's 2008 ISS set: I found no source for that
set (not in Vallado, not in the sgp4 2.27 documentation or test files, not in
the sdists of sgp4 1.1, 1.4, 2.0 and 2.12 from PyPI). See "Lesson text versus
book" below.

**Notation (lesson versus book).** The lecture follows the lesson. Vallado
writes ROT3 for the passive rotation the course writes R3 (Module 1), φ_gd and
φ_gc for geodetic and geocentric latitude (lecture: φ_gd, φ_gc), ρ for the
slant-range vector (lecture: d, as in the lesson) and ρ_Z for its up
component in SEZ (lecture: û·d, the lesson's form; the Z axis of SEZ is the
ellipsoid normal of the site, p. 262: ROT2(90° − φ_gd)). Eq. (3-90),
r_PEF = ROT3(θ_GMST1982) r_TEME, is shown as r_PEF = R3(θ_GMST) r_TEME.
Constants for the computed geodetic numbers: R = 6378.1363 km and
e = 0.081819221456 (Vallado p. 132); SGP4 uses WGS-72 (sgp4 2.27
documentation, "Gravity"). The station of the elevation example is the
lesson's (48° N, 11° E, h = 500 m).

**Examiner rule.** The lecture states the checksum rule, as the lesson does,
but does not add up a checksum (drill m04.tle, `g_checksum`); the scene code
only asserts that both shown lines are valid. It decodes only the B* field of
the shown TLE, as the lesson decodes its own examples (drill m04.tle,
`g_bstar`, asks for random fields). It computes no semi-major axis from the
mean motion (drill m04.tle, `g_tle_sma`; the code uses a only internally for
the "mean elements as osculating" offset and never shows it). It shows no
longitude from a right ascension and GMST (drill m04.ground, `g_longitude`):
the TEME top view has no longitude value. It shows no spherical-Earth
elevation formula and no coverage angle (derivation D8; drills
`g_elevation`, `g_coverage`): the elevation is the vector definition of the
lesson (Vallado §4.4.3), computed with SGP4 + GMST + geodetic coordinates, and
the narration says "Derive the spherical Earth version yourself, in
derivation D eight". It does not show the J2-versus-SGP4 difference over time
(the notebook asks the learner to predict it first; the closing pointer says
so). It names the notebook, the nine functions, "gnclab check m04.L4" and D8.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Real case: ESA used TLEs from the public catalogue to screen its sun-synchronous spacecraft ERS-2 and Envisat for conjunctions at first ("initially screen"); for screening against all other potentially conjuncting objects, only TLEs were used. Screen: "Levit & Marshall 2010, §2 (screening as of 2009)" (the paper cites Flohrer, Krag & Klinkrad 2009). | Levit & Marshall 2010, §2, p. 3 | text |
| 2 | For the majority of other objects, the publicly available TLEs are the only source of knowledge at an operator's disposal (p. 2); TLEs are recommended only with a simplified-perturbations propagator (SGP4), because the transformation from TLE to osculating elements is not possible without errors (Acciarini p. 2). Narration: "Use them any other way, and you start with an error." | Levit & Marshall 2010, §1, p. 2; Acciarini et al. 2024, §1, p. 2 | text |
| 3 | Recap of M04 L3: drag acts against the velocity relative to the air (Eq. 8-28: a_drag ∝ −v_rel/|v_rel|); the exponential model: density decays exponentially with altitude (p. 565); drag paradox: the satellite speeds up as it gets closer to the Earth (p. 676). Thumbnails: arrows a_D and v_rel opposite; a decaying density sketch; a shrinking spiral with a speed arrow. | Vallado §8.6.2, p. 551, Eq. (8-28); p. 565; §9.6.2, p. 676 | page images (551, 676); text (565) |
| 4 | The shown element set is the ISS TLE of the sgp4 2.27 documentation; two lines of 69 characters each (computed: len = 69); the US Space Force tracks objects in space and publicly releases their TLEs (Space-Track); Vallado: the TLE is a format of the U.S. military, available to the public through (the former) Air Force Space Command. Screen: "TLEs are released by the US Space Force" (general; no source read gives who published this 2019 set). | sgp4 2.27 documentation ("Usage"); Acciarini et al. 2024, §1, p. 2; Vallado §2.4.2, p. 105 | text; numeric |
| 5 | Line 2 holds inclination, right ascension of the node, eccentricity, argument of perigee, mean anomaly, mean motion (rev/day), in these columns. | Vallado §2.4.2, pp. 106–107, Fig. 2-19; sgp4/io.py (`twoline2rv`) | page image (106); text (107, Fig. 2-19); code |
| 6 | The eccentricity field has an implied decimal point ("Note the use of implied decimal points"; io.py: `float('0.' + line[26:33])`): 0007417 → 0.0007417 (narration: "a value below one in a thousand"); the orbit is nearly circular. | Vallado §2.4.2, p. 107, Fig. 2-19; sgp4/io.py | text; code; numeric |
| 7 | Line 1 holds the epoch; the time is based on UTC (p. 106); two-digit year: < 57 → 20xx, otherwise 19xx (io.py: "temp fix for years from 1957-2056"); then day of year with fraction; 19343.69339541 → 9 December 2019, 16:38 UTC (computed). | Vallado §2.4.2, p. 106; sgp4/io.py | text; code; numeric (asserted) |
| 8 | B* is a drag-like parameter, in units of 1/Earth radius ("Bstar (/ER)", "canonical units"); field with implied decimal point and exponent: " 38792-4" → +0.38792 × 10⁻⁴ (io.py: `float(line[53] + '.' + line[54:59])` × 10^`line[59:61]`). | Vallado §2.4.2, pp. 106–107, Eq. (2-97), Fig. 2-19; sgp4/io.py | page image (106); text; code; numeric (asserted against the library) |
| 9 | Checksum: last digit of each line; sum of the digits of columns 1–68, each minus sign counts 1, modulo 10. | sgp4/io.py (`compute_checksum`, `verify_checksum`) | code |
| 10 | (Quick-check answer) B* is an arbitrary free parameter in differential correction (footnote †); B* can even be negative; the Bstar parameter often absorbs force-model errors (Acciarini). | Vallado §2.4.2, p. 106 (footnote †); Acciarini et al. 2024, §1, p. 2 | page image (106); text |
| 11 | Key: a TLE is a fitted product (a mix of SGP theory and observations processed by batch least squares produces a single TLE); decode each field with its implied format and check the sum. | Acciarini et al. 2024, §1, p. 2; Vallado §2.4.2, p. 107; sgp4/io.py | text; code |
| 12 | TLE values are mean values ("In fact, all the values are means", Kozai mean motion); they are not osculating; they come from a fit with the SGP4 theory (Acciarini p. 2: SGP theory plus observations, batch least squares); use them only with SGP4 (Acciarini: recommended only with a simplified-perturbations propagator; Vallado p. 698: the mean elements of the analytical theories are not interchangeable). | Vallado §2.4.2, p. 106; §9.7.4, p. 698; Acciarini et al. 2024, §1, p. 2 | page image (106); text |
| 13 | SGP4: general perturbation = analytical solution, very fast to evaluate (Acciarini p. 2); analytical theories designed to operate efficiently, no numerical integration; gravity truncated to a few zonal terms; static density field with exponential decay (p. 698); for periods of 225 minutes or longer the library uses SDP4, selected automatically (sgp4 docs; Acciarini: SGP4 originally for periods below 225 min, SDP4 the extension). | Vallado §9.7.4, pp. 696–698; Acciarini et al. 2024, §1, p. 2; sgp4 2.27 documentation (introduction) | text |
| 14 | (Computed, after the prediction) The TLE numbers converted with two-body Kepler formulas as if they were osculating (WGS-72 μ, a from the mean motion) give a position 7.6 km from the SGP4 position at the epoch (6.8 km radial, −2.5 km along-track, 2.3 km cross-track); the picture shows radial and along-track. | computed (sgp4 2.27 + numpy; asserted) | numeric |
| 15 | Plain words (narration): mean elements leave out the short-periodic wiggles of J2. Screen: osculating = mean + periodic J2 terms (p. 693, Kozai: a = ā + Δa_SP, but e, i, ω, Ω also carry long-periodic terms, e = e₀ + Δe_LP + Δe_SP); in a low orbit the difference is kilometers (computed, row 14). | Vallado §9.7.2, pp. 692–693 | text; numeric |
| 16 | Accuracy of theories of this type: at best about 1 km in total position error at epoch, with significant growth (p. 692, Knowles 1995); satellites deviate from the ideal TLE orbits by 1–3 km/day (sgp4 docs); Levit & Marshall: typical SGP4 error growth about 1.5 km/day for their four laser-ranging satellites, instantaneous bias 0.8 ± 0.3 km. Screen: a fan from 1 km + 1 km/day to 1 km + 3 km/day, captioned "sketch: quoted rates". | Vallado §9.7.2, p. 692; sgp4 2.27 documentation (introduction); Levit & Marshall 2010, pp. 5–6 | text |
| 17 | Key: TLE elements are mean elements; use them only with SGP4; expect kilometers of error. | Acciarini et al. 2024, §1, p. 2; Vallado §9.7.4, p. 698; §9.7.2, p. 692 | text |
| 18 | SGP4 gives position and velocity in TEME ("true equator, mean equinox"), km and km/s (sgp4 docs); the frame is centered on the Earth but does not rotate with it (sgp4 docs); the result of SGP4 propagations is in TEME (Vallado p. 231). | Vallado §3.7.4, p. 231; sgp4 2.27 documentation (introduction, "Usage") | text |
| 19 | To reach Earth-fixed coordinates, rotate about Z by θ_GMST1982 (using UT1): r_PEF = ROT3(θ_GMST1982) r_TEME, the pseudo Earth-fixed frame; polar motion has been historically neglected for general-perturbation work. | Vallado §3.7.4, p. 233, Eq. (3-90) | page image |
| 20 | θ_GMST = 67 310.548 41 s + (876 600 h + 8 640 184.812 866 s) T_UT1 + 0.093 104 T² − 6.2 × 10⁻⁶ T³ ("a cubic polynomial in time"), T_UT1 = (JD_UT1 − 2 451 545.0)/36 525 (Julian centuries); JD 2 451 545.0 = 1 January 2000, 12:00 ("noon on the first of January, two thousand"; the book lists it as J2000.0 in TT, the lesson's check value); (computed) at the TLE epoch θ_GMST = 327.8° ("about three hundred twenty eight degrees"), equal to the sgp4 library's `gstime`. | Vallado §3.5.2, p. 188, Eq. (3-47), Algorithm 15; §3.5.1, p. 183 | page image (188); text (183); numeric (asserted) |
| 21 | The formula uses UT1; the TLE time is based on UTC (p. 106); UTC is designed to follow UT1 within ±0.9 s; (computed) 0.9 s × ω⊕ R ≈ 420 m at the equator ("about four hundred twenty meters"); "This course accepts that error" (lesson convention). | Vallado §3.5.1, p. 180; §2.4.2, p. 106 | page image (180); numeric (asserted) |
| 22 | (Quick-check answer) TEME is not J2000: in the book's Example 3-14/3-15 (April 6, 2004) the TEME and J2000 position vectors of Table 3-6 differ by 9.8 km (computed from the table: "about ten kilometers"); the effect of precession becomes larger as the epoch date increases from January 1, 2000 (table caption; narration: "the later the date after two thousand", screen "grows after 2000"). | Vallado §3.7.4, p. 232, Table 3-6; §3.7, p. 220 (Example 3-14) | text (table values and caption); numeric (asserted) |
| 23 | Key: SGP4 speaks TEME (its results are in TEME); one turn by GMST brings it to the Earth (PEF); never treat it as J2000 (row 22; p. 233: convert TEME to a standard frame through PEF). | Vallado §3.7.4, pp. 231–233, Eq. (3-90) | page image (233); text |
| 24 | The ground track is the locus of points on the Earth directly below the satellite; the picture: ISS, SGP4, one revolution after the epoch, on a latitude-longitude grid ("grid only, no coastlines"). | Vallado §2.7, p. 120 | text |
| 25 | (After the prediction) West: the Earth moves under the orbital plane; on a rotating Earth the end of one revolution shifts to the west; the period follows from the shift with 15° per sidereal hour (p. 122). Narration: "about fifteen degrees per hour". | Vallado §2.7, pp. 121–122 | page image (122); text (121) |
| 26 | (Computed) one orbit (ascending node to ascending node in the SGP4 track) takes 92.8 min ("about ninety three minutes"; screen T ≈ 92.8 min); the Earth's turn alone in that time: 23.3°; the SGP4 track shifts 23.6° west; the difference equals the westward motion of the node of the TEME orbit between the two crossings (asserted to 0.02°); nodal regression for direct orbits (lesson two). | computed; Vallado §2.7, p. 122; §9.6.1, p. 659 | numeric (asserted); text (659) |
| 27 | Key: for a direct orbit like the ISS, the track moves west each orbit by the Earth's turn, plus a little node drift (the node regresses, i.e. moves west, only for direct orbits, p. 659). | Vallado §2.7, p. 122; §9.6.1, p. 659 | page image (122); text |
| 28 | A station sits on the reference ellipsoid; geodetic latitude is the angle between the equatorial plane and the normal to the ellipsoid; geocentric latitude refers to the Earth's center (Fig. 3-3); the local up direction is the normal (SEZ Z axis, p. 262). Screen: "up = the surface normal", "it misses the Earth's center", "geodetic latitude: its angle", "flattening exaggerated". | Vallado §3.2.2, pp. 135–136, Fig. 3-3 | page image (135); text (136) |
| 29 | (Computed) on the real ellipsoid (e from p. 132), tan φ_gc = (1 − e²) tan φ_gd gives φ_gd − φ_gc ≤ 0.19° ("about a fifth of a degree"); mixing geocentric and geodetic latitude can cause errors up to about 20 km. | Vallado §3.2, p. 132; §3.2.2, p. 140, Eq. (3-11); §3.4.4, p. 170 | page images (140, 170); text (132); numeric (asserted) |
| 30 | Slant-range vector from the site to the satellite in ECEF: ρ = r_ECEF − r_site (Eq. 4-6); elevation from the SEZ components: sin(el) = ρ_Z/ρ, Z = local up (the normal; p. 262: ROT2(90° − φ_gd)); "the angle of d above the local horizon" (Fig. 4-6). | Vallado §4.4.3, p. 262, Eq. (4-6); p. 263 | page images |
| 31 | (Computed) the lesson's station (48° N, 11° E, 500 m): at the TLE epoch the ISS rises 2.5 min before the epoch, reaches 52.4° ("about fifty two degrees") 2.9 min after it, and sets 8.3 min after it (10.8 min above the horizon: "within eleven minutes"). Narration: "Just before the TLE epoch, the ISS rises" (asserted RISE < 0). | computed (SGP4 + GMST + geodetic; asserted) | numeric |
| 32 | The troposphere delays signals; a simple solution uses a 15° elevation mask. Narration: "The lower atmosphere delays radio signals. A simple fix is an elevation mask, for example fifteen degrees." | Vallado §4.2.1, p. 247 | text |
| 33 | (Quick-check answer, computed) above the 15° mask for 5.2 min ("about five minutes"). | computed (asserted) | numeric |
| 34 | Key: elevation is the angle of the line of sight above the local horizon; D8 asks for the spherical-Earth version. | Vallado §4.4.3, pp. 262–263 | page images |
| 35 | Recap (key, one block with row 36): a TLE is a fitted product; decode it and check the sum; its mean elements belong to SGP4, with kilometers of error. | Acciarini et al. 2024, §1, p. 2; sgp4/io.py; Vallado §9.7.2, p. 692 | repeats rows 11, 12, 16 |
| 36 | Recap (key, same block as row 35): SGP4 speaks TEME and GMST turns it to the Earth; the ISS track moves west each orbit; elevation is measured from the geodetic up. | Vallado §3.7.4, p. 233, Eq. (3-90); §2.7, p. 122; §4.4.3, p. 263 | repeats rows 19, 25, 30 |

Uncited blocks (transitions, questions, descriptions, computed results, instructions): course map
("lesson four, the last one of Module four … Module five starts estimation, with least squares and
the Kalman filter": course content, `gnclab/content/m05.py`), goals, plan, the prediction
questions, the computed offset (row 14), the computed pass (row 31), the computed time above the
mask (row 33), "Here are the five ideas again", the closing pointer (lesson: nine functions
`tle_checksum`, `parse_tle`, `sgp4_rv`, `gmst`, `teme_to_ecef`, `geodetic_to_ecef`,
`ecef_to_geodetic`, `elevation_angle`, `j2_vs_sgp4`; the notebook's prediction prompt; D8).

## Computed on screen (no citation needed)

- TLE: both lines have 69 characters and valid checksums (the course rule and `sgp4.io.compute_checksum` agree; asserted, not shown as a sum).
- Fields of line 2 read by column (lesson table): 51.6439°, 211.2001°, 0007417, 17.6667°, 85.6398°, 15.50103472 rev/day; e = 0.0007417.
- Epoch "19" + "343.69339541" → 2019, day 343.69 → 9 Dec 2019, 16:38 UTC (2019 is not a leap year; asserted). B* " 38792-4" → +0.38792 × 10⁻⁴ per Earth radius (equal to the library's `bstar`; asserted).
- Period from the mean motion: 1440/15.50103472 = 92.9 min < 225 min, and the library chose the near-Earth branch (`method == "n"`; asserted).
- Mean elements as osculating: two-body conversion (WGS-72 μ) versus SGP4 at the epoch: |Δr| = 7.6 km; components 6.8 km radial, −2.5 km along-track, 2.3 km cross-track (asserted; the picture is the radial/along-track projection at 0.36 units per km).
- θ_GMST at the TLE epoch (Eq. 3-47, UTC used as UT1) = 327.8°, equal to `sgp4.propagation.gstime` (asserted to 1e-9 rad).
- 0.9 s × 7.292115 × 10⁻⁵ rad/s × 6378.1363 km = 419 m, shown "≈ 420 m".
- Table 3-6: |r_TEME − r_J2000| = 9.78 km, shown "≈ 9.8 km".
- Ground track: SGP4 → R3(θ_GMST) → geodetic (iteration on φ, checked by a round trip with Eq. 3-7); two ascending equator crossings 92.8 min apart at −133.4° and −157.0°: shift 23.6° west; Earth's turn in 92.8 min: 23.3°; the TEME node moves 0.32° west between the crossings, which is the difference (asserted to 0.02°). Maximum latitude between 51° and 52° (inclination 51.6°).
- φ_gd − φ_gc ≤ 0.192° (maximum over latitude of φ − atan((1 − e²) tan φ); asserted "0.19").
- Pass over 48° N, 11° E, 500 m: elevation from sin(el) = û·d/|d| every second from −4 to +10 min: rise −2.5 min, maximum 52.4° at +2.9 min, set +8.3 min; above 15°: 5.2 min (all asserted).
- The error fan of chapter 2 is drawn from the quoted numbers only (1 km at epoch, 1 to 3 km per day), and is captioned as a sketch.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| intro: "ESA: ERS-2, Envisat" (also as dot labels), "screened against all other objects", "others: public TLEs only", "Levit & Marshall 2010, §2 (screening as of 2009)" | Levit & Marshall 2010, p. 3 |
| TLE → SGP4; "other propagator" crossed | Levit & Marshall 2010, p. 2; Acciarini et al. 2024, p. 2 |
| recap: a_D against v_rel; "density: exponential"; "orbit shrinks, speed grows" | Vallado p. 551, Eq. (8-28); p. 565; p. 676 |
| the two TLE lines; "69 characters per line"; "ISS · from the sgp4 library documentation"; "TLEs are released by the US Space Force" | sgp4 2.27 documentation; Acciarini et al. 2024, p. 2 |
| field names of line 2 and their values | Vallado p. 107, Fig. 2-19; sgp4/io.py |
| e = 0.0007417; "almost a circle" | Vallado p. 107 (implied decimal point); computed |
| "two-digit year: 57–99 → 19xx, 00–56 → 20xx"; 2019, day 343.69 → 9 Dec 2019, 16:38 UTC | sgp4/io.py; Vallado p. 106 (UTC); computed |
| B* = +0.38792 × 10⁻⁴ per Earth radius; "drag-like term" | Vallado pp. 106–107; sgp4/io.py; computed |
| checksum rule (columns 1–68, minus sign counts 1, last digit) | sgp4/io.py (`compute_checksum`) |
| "No: B* is a free parameter of the fit", "it absorbs other model errors", "so it can even be negative" | Vallado p. 106 (footnote †); Acciarini et al. 2024, p. 2 |
| "a TLE is a fitted product: implied formats · checksum" | Acciarini et al. 2024, p. 2; Vallado p. 107; sgp4/io.py |
| TLE → SGP4 → r, v; "mean elements", "not osculating" | Vallado p. 106; p. 698; Acciarini et al. 2024, p. 2 |
| SGP4 list: analytic, a few zonal terms, static exponential density, 225 min → SDP4 | Vallado pp. 696–698; Acciarini et al. 2024, p. 2; sgp4 2.27 documentation |
| |Δr| ≈ 7.6 km, "at t = 0, computed"; "radial", "along-track"; "as osculating" (red dot) versus SGP4 | computed |
| "osculating = mean + periodic J2 terms" | Vallado pp. 692–693 |
| error fan: "1 km at epoch", "+1 to 3 km per day", "sketch: quoted rates" | Vallado p. 692; sgp4 2.27 documentation |
| "SGP4 output: TEME", "true equator, mean equinox", "km and km/s", "does not turn with the Earth" | Vallado p. 231; sgp4 2.27 documentation |
| r_PEF = R3(θ_GMST) r_TEME; "polar motion: left out"; top view: θ_GMST drawn counter-clockwise from x̂_TEME (327.8°, arrow tip at the Greenwich line) | Vallado p. 233, Eq. (3-90) (page image) |
| θ_GMST = 67310.54841 s + (876600 h + 8640184.812866 s) T_UT1 + 0.093104 T² − 6.2 × 10⁻⁶ T³; T_UT1 = (JD_UT1 − 2451545.0)/36525; θ_GMST ≈ 327.8° at the epoch | Vallado p. 188, Eq. (3-47) (page image); computed |
| |UT1 − UTC| ≤ 0.9 s; 0.9 s × ω⊕ R ≈ 420 m | Vallado p. 180; computed |
| r_TEME, r_J2000, ≈ 9.8 km, "book example, April 2004", "grows after 2000", "angle exaggerated" | Vallado p. 232, Table 3-6 and caption; p. 220 |
| map grid; "ISS via SGP4 · grid only, no coastlines" | computed |
| "each new track starts further west" | Vallado pp. 121–122 |
| T ≈ 92.8 min: Earth turns 23.3°; SGP4 track: 23.6° west = 23.3° + node drift (captions on filled boxes) | computed; Vallado p. 659 |
| ellipse with normal, φ_gd, φ_gc; "up = the surface normal", "it misses the Earth's center", "geodetic latitude: its angle"; "flattening exaggerated" | Vallado pp. 134–136, Fig. 3-3; p. 262 |
| φ_gd − φ_gc ≤ 0.19°, "real ellipsoid, computed", "mix them up:", "errors up to about 20 km" | Vallado p. 140, Eq. (3-11); p. 132; p. 170 |
| d = r_sat − r_station, "both Earth-fixed", sin(el) = û·d/|d|; "local horizon" | Vallado p. 262, Eq. (4-6); p. 263 (page images) |
| elevation plot, "station 48° N, 11° E · ISS from SGP4", ≈ 52° | computed |
| "mask 15°" | Vallado p. 247 |
| ≈ 5 min above the mask | computed |
| "spherical Earth version: derivation D8" | pointer (gnclab/content/m04.py, D8 named only) |
| recap captions: "decode · checksum", "SGP4 only", R3(θ_GMST) r_TEME, "west each orbit", "el: geodetic up" | rows 11, 12, 19, 25, 28–30 |
| "nine functions · gnclab check m04.L4", "predict the J2 versus SGP4 plot first · D8" | lesson |

## Lesson text versus book

Checked `lessons/m04/L4_tle_sgp4.md` against the pages above.

- **The 2008 ISS TLE of the lesson has no source** that I could find (Vallado
  4th ed.; sgp4 2.27 documentation and its `SGP4-VER.TLE`; sgp4 1.1, 1.4, 2.0,
  2.12 sdists). Celestrak is not reachable from here. The lecture therefore uses
  the ISS TLE printed in the sgp4 2.27 documentation. The lesson should cite a
  source for its set, or switch to a cited one.
- Eq. (3-47) is on p. 188, which lies in §3.5.2 (Sidereal Time, pp. 184–190), as
  the lesson says; the text layer labels the page §3.5.1, which is wrong.
- Flattening: the lesson uses WGS-84 f = 1/298.257223563 (Karney 2012);
  Vallado p. 132 gives f = 1/298.257 and e⊕ = 0.081819221456 (JGM-3 context).
  The lecture uses Vallado's e; the 0.19° maximum latitude difference is the same
  for both values.
- Vallado's Eq. (8-28) is on p. 551 (page image); the M04 L3 lesson and lecture
  cite p. 552 for it (p. 552 has the rotating-atmosphere v_rel). Not an error in
  this lecture, which cites p. 551.
- The lesson's "UTC is kept within 0.9 s of UT1 (p. 180)", "JD 2451545.0 (p. 183)",
  "Eq. (3-90)", "Table 3-6 (about 10 km)", "§9.7.4, p. 698" all agree with the pages. The lesson cites "§3.4.3, p. 170
  (about 20 km)": the value is right, but p. 170 is in §3.4.4.
- Conventions agree: passive R3 (Vallado ROT3), geodetic up = ellipsoid normal,
  sin(el) = up component of d/|d|.

## Left out (no source read, or a spoiler)

- The lesson's statement "A TLE carries no accuracy information": not found in
  the pages read (Vallado p. 107 says only that all element sets contain errors).
  Not in the lecture.
- WGS-84 constants and Karney (2012): not read; the lecture uses Vallado p. 132.
- The inverse geodetic iteration and the polar special case (§3.4.4): graded
  function `ecef_to_geodetic`; only the latitude definition is shown.
- Polar motion size (Table 3-6, about 16 m): not needed.
- A checksum sum, a semi-major axis from n, a longitude from RA and GMST, the
  spherical elevation and coverage formulas: drills and D8 (see "Examiner rule").
- The J2-versus-SGP4 difference curve: notebook prediction exercise.
- The lesson's statement that a Sun-synchronous orbit's node moves east, so the
  shift shrinks: not needed for the ISS example; not in the lecture.

## Changes after the re-render check (2026-12-13)

- 6 · "a value below one thousandth" became "a value below one in a thousand".
  In all 20 takes the recogniser heard "one thousand" (the final "th" was too
  weak to tell). Same value; the new words are clean on every take tried.
