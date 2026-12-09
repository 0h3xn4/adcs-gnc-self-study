# m03.L2 — Classical orbital elements: claims table

Lecture source: `lectures/m03/L2_orbital_elements.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures and M03 L1; 3-D pictures use the
orthographic `View` of M01 L1 with a depth test against the Earth; chapters 1–4
and the recap look from azimuth −10°, elevation 30°, chapter 5 from elevation 60°,
so that angles in the equator, measured from x, stay readable; the opening TLE
picture from azimuth −30°, elevation 25°, so that its 51.6° tilt shows).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (the only book source of this
lecture). Pages are printed page numbers. An independent verification (L2_orbital_elements.verification.md) re-checked every claim; its findings #19, #46 and #48 are applied in rows 14, 33 and 34. "Page image" means that I read the
passage or equation from a rendered image of the page, not from the text layer.
Page images read in this session: Vallado pp. 24, 27, 29, 96, 99, 100, 101,
102, 103, 105, 107, 114, 116, 117, 118, 119, 162. Text layer read: Vallado
pp. 80, 95–114, 116–119, 151, 155–156, 161–163, 615.

**Notation (lesson versus book).** The lecture follows the lesson. Vallado
writes IJK for the geocentric equatorial frame (lesson and lecture: frame N with
x̂, ŷ, ẑ), ξ for the energy (lesson: ε), "argument of perigee" (lesson:
argument of periapsis) and ROT1/ROT3 for the elementary rotations (Module 1:
R1/R3; the matrices of Eq. 3-15 on p. 162 are the same passive matrices). The
transformation of Vallado p. 119, r_IJK = ROT3(−Ω) ROT1(−i) ROT3(−ω) r_PQW, is
the transpose of the passive 3-1-3 matrix A_PN of the lesson (checked
numerically in the scene code against the expanded matrix printed on p. 119;
the product itself is not shown in the lecture). Units on screen: km, km/s and
degrees, as in the drills; μ = 398 600.4418 km³/s², R_E = 6378.137 km (lesson
m03 L1 values).

**Examiner rule.** The lecture does not say or show which sign test fixes the
quadrant of Ω, ω, ν, u, ω̃_true or λ_true (lesson: "Find the right test for
each angle yourself"; drills `m03.coe-quadrants`, `m03.special-angles`). It
shows only that arc cosine returns 0°–180° and that ν = 80° and ν = 280° have
the same cosine and the same radius (mirror images across the apse line), and
says that one sign test per angle tells them apart. No velocity arrow is drawn
in that picture. The scene code contains no quadrant test either: all example
angles are arc cosines, and a round trip coe2rv(elements) = (r, v) proves that
each lies in [0°, 180°]. The lecture does not write the product order of A_PN
(lesson: "Work out the order from the definitions"; it shows the three turns in
the order the lesson's Read section states them), the radial velocity
(derivation D3) or the flight-path angle (D4), and it does not answer the
check-yourself questions (no GEO example; the near-circular example is an
inclined 7000 km orbit with e = 10⁻⁶, the case the lesson's Read section
describes). The worked numbers are fixed examples, not drill items.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | The U.S. military uses its own element format, the two-line element set (TLE), and these sets are available to the public; an example TLE printed in Vallado (narration: "our orbit textbook"): i = 51.6190°, Ω = 13.3340°, e = 0.0005770, ω = 102.5680°, M = 257.5950°, n = 15.59114070 rev/day (screen values rounded). | Vallado §2.4.2, pp. 105–107, Fig. 2-19 and the decoded values on p. 107 | page images (pp. 105, 107); numeric (a from n = 6768.4 km, Vallado 6768.3568 km, asserted) |
| 2 | TLE elements are similar but not identical to the classical elements (mean anomaly instead of true anomaly; screen note "(lesson 3)" beside M); six quantities define a satellite's state. | Vallado §2.4.2, pp. 105–106; §2.4, p. 95 | page image (p. 105); text (pp. 95, 106) |
| 3 | Under perturbations, five elements (a, e, i, node, argument of perigee) change very little during one revolution ("slow variables"); anomalies and Cartesian coordinates change a lot (Module 4). | Vallado §9.2, p. 615 | text |
| 4 | Recap of lesson 1: h = r × v constant, the orbit is flat; ε = −μ/(2a); e points to periapsis, the closest point; r = p/(1 + e cos ν) (ν = 0 at periapsis). | Vallado §1.3.2, p. 24, Eq. (1-15); §1.3.3, p. 27, Eq. (1-21); §2.4.1, pp. 97–98; §1.3.4, p. 29, Eq. (1-24) | page images |
| 5 | Geocentric equatorial frame: fundamental plane = equator; x̂ (Vallado I) to the vernal equinox; ẑ (K) through the North Pole; origin at the Earth's centre. | Vallado §3.3.2, p. 151 | text |
| 6 | Inclination = tilt of the orbit plane, angle from ẑ to h, cos i = h_z/h, range 0°–180°. | Vallado §2.4.1, p. 99, Eq. (2-82); §2.5, p. 114, Algorithm 9 (h_K/h) | page images |
| 7 | The ascending node is where the satellite crosses the equator from south to north; node vector n = ẑ × h points to it (Vallado: "vector associated with the ascending node"; the lesson: "points to the ascending node"). | Vallado §2.4.1, p. 99, Eq. (2-83); Fig. 2-16, p. 96 | page images; numeric (n̂ = (cos Ω, sin Ω, 0) asserted) |
| 8 | Ω (RAAN) = angle in the equatorial plane, positive eastward from x̂ to the ascending node; range 0°–360°; cos Ω = n_x/n. | Vallado §2.4.1, p. 99, Eq. (2-84); p. 114, Algorithm 9 | page images |
| 9 | Plain words: i tilts the plane, Ω swings it around the pole. | Vallado §2.4.1, p. 99 (i = tilt; Ω measured in the equatorial plane), Fig. 2-16, p. 96 | page images |
| 10 | Quick-check answer: i = 120° flies against the Earth's rotation; 90°–180° retrograde, 0°–90° travel "with the Earth" (prograde); a polar orbit (i = 90°) passes over both poles. | Vallado §2.4.1, p. 99 | page image; numeric (velocity at the node has a westward component for i = 120°, asserted) |
| 11 | Key: two angles fix the plane: i tilts it, Ω turns it. | Vallado §2.4.1, p. 99 | page image |
| 12 | The eccentricity vector points to periapsis; ω = angle from the ascending node to periapsis, measured in the direction of satellite motion; cos ω = n·e/(n e). | Vallado §2.4.1, p. 98 (e points to periapsis); p. 100, Eq. (2-85) | page images |
| 13 | True anomaly ν = angle from e to r, the satellite's position relative to periapsis; cos ν = e·r/(e r); with size and shape (a, e) these are the six classical elements. | Vallado §2.4.1, p. 100, Eq. (2-86); Fig. 2-16, p. 96 | page images |
| 14 | Without perturbations only the true anomaly changes between positions; the numbers of the state vector (Cartesian coordinates) change a lot during every orbit. | Vallado §2.3.1, p. 80; §9.2, p. 615 ("change dramatically" during one revolution) | page images (pp. 80, 615); numeric (live r, v on screen computed with Eqs. 2-104, 2-106) |
| 15 | Key: five elements describe the orbit; only ν says where the satellite is. | Vallado §2.3.1, p. 80 | text |
| 15a | Plain words: two angles place the plane, ω turns the ellipse inside it, ν moves the satellite along it. | Vallado §2.4.1, pp. 96, 99–100, Fig. 2-16 | page images |
| 16 | Observations usually reduce to position and velocity vectors (RV2COE problem). | Vallado §2.5, p. 112 | text |
| 17 | RV2COE starts with h = r × v, n = K̂ × h and the eccentricity vector (Eq. 2-78). | Vallado §2.5, pp. 112–113, Algorithm 9 | page image (p. 114 shows the algorithm's equations); text pp. 112–113 |
| 18 | a = −μ/(2ε) from the energy; each angle is the arc cosine of a dot product (Eqs. 2-82, 2-84 to 2-86). | Vallado §2.5, p. 114, Algorithm 9; §2.4.1, pp. 99–100 | page images |
| 18a | Plain words: h fixes the plane, n marks the node, e marks periapsis; each angle uses one or two of these vectors (Eqs. 2-82, 2-84 to 2-86: ẑ–h, x̂–n, n–e, e–r). | Vallado §2.4.1, pp. 99–100; Fig. 2-16, p. 96 | page images |
| 19 | Arc cosine returns 0°–180°; for i no further check is needed; Ω, ω, ν range over 0°–360°. | Vallado §2.4.1, pp. 99–100 | page images |
| 20 | Quick-check answer: 280° has the same cosine as 80°; mirror image across the apse line at the same distance; for each of the three angles one sign test (one quadrant check) decides; finding it is the learner's exercise. | Vallado §2.4.1, p. 100 (ν, ω need a quadrant check); §2.5, p. 114, Algorithm 9 (one IF per angle; tests not stated in the lecture) | page images; numeric (cos 80° = cos 280°, same radius, asserted) |
| 21 | Key: arc cosine is enough for i; Ω, ω and ν each need a quadrant check. | Vallado §2.4.1, pp. 99–100; §2.5, p. 114 | page images |
| 22 | Perifocal frame PQW: origin at the Earth's centre, fundamental plane = orbit plane, P towards periapsis, Q 90° from P in the direction of motion, W normal to the orbit (lesson: ŵ along h, q̂ = ŵ × p̂). | Vallado §3.3.3, p. 155 | text; numeric (q̂ = ŵ × p̂, p̂ ∥ e, ŵ ∥ h asserted) |
| 23 | r_P = p/(1 + e cos ν) [cos ν, sin ν, 0]; v_P = √(μ/p) [−sin ν, e + cos ν, 0]; p = a(1 − e²). | Vallado §2.6, pp. 116–117, Eqs. (2-104), (2-106); p. 113–114, Algorithm 9 (p = a(1 − e²)) | page images |
| 24 | At periapsis (ν = 0) v points along q̂: the first component −√(μ/p) sin ν is zero. | Vallado §2.6, p. 117, Eq. (2-106) | page image; numeric (asserted) |
| 25 | From N to PQW: three elementary turns with Ω, i, ω (about ẑ to the node, about the node line by i, about ŵ to periapsis). | Vallado §2.6, pp. 118–119 (rotation with Ω, i, ω); §3.3.3, p. 162, Eq. (3-15); lesson m03 L2 "From elements to state" | page images (pp. 118, 119, 162); numeric (each turn's axis asserted) |
| 26 | This is a passive 3-1-3 sequence (Module 1) giving A_PN; r_N = A_PNᵀ r_P; the product order is the learner's exercise. | lesson m03 L2; Vallado §2.6, p. 119 (transpose form); §3.3.3, p. 162, Eq. (3-15) | page images; numeric (A_PNᵀ = Vallado's expanded matrix, asserted) |
| 27 | Key: in PQW the state is simple; three turns of the frame, Ω, i, then ω, connect it to N (turns of the frame about its moving axes, as on p. 119). | Vallado §2.6, pp. 116–119, Eqs. (2-104), (2-106) | page images |
| 28 | Circular orbit: no periapsis, ω and ν undefined; the argument of latitude u (from the ascending node to r, in the direction of motion) remains; u = ω + ν. | Vallado §2.4.1, p. 100 (undefined for e = 0); p. 102, Eqs. (2-89), (2-90) | page images |
| 29 | Equatorial orbit: no node (n = 0), Ω undefined; true longitude of periapsis ω̃_true = angle from x̂ to the eccentricity vector. | Vallado §2.4.1, p. 99 (equatorial orbits have no nodes); p. 101, Eq. (2-87) | page images |
| 30 | Circular equatorial: true longitude λ_true = angle from x̂ to r. | Vallado §2.4.1, p. 103, Eq. (2-92) | page image |
| 31 | Course rule: undefined angles = 0, combined angle in the free slot; Vallado's COE2RV substitutions (Eqs. 2-105, 2-107) do the same. | lesson m03 L2 "Course convention"; Vallado §2.6, p. 117, Eq. (2-105); p. 118, Eq. (2-107), Algorithm 10 | page images |
| 32 | Real orbits are never exactly circular or equatorial (Vallado: "We never see perfectly circular and equatorial orbits"). | Vallado §2.4.1, p. 101 | page image |
| 33 | Key: near a circular orbit, trust the sum u = ω + ν (shown for the near-circular example; astronomers use the combined angles for real orbits close to circular or equatorial, p. 101), or use another element set built for these cases; the screen names equinoctial elements (near the circular boundary some angles change rapidly; equinoctial elements overcome the special-geometry difficulties). | Vallado §2.4.1, p. 98, footnote, and p. 101; §2.4.3, p. 108 | page images |
| 34 | Recap (key): rows 11, 15, 18, 21; three helper vectors give every angle through a dot product (a comes from the energy and e is a magnitude, p. 113). | as rows 11, 15, 18, 21; Vallado §2.5, p. 113 | as above |
| 35 | Recap (key): rows 21, 27, 28–33. | as rows 21, 27, 28–33 | as above |

## Computed on screen (no citation needed)

- Example orbit (chapters 1–4): a = 15 000 km, e = 0.4, i = 50°, Ω = 40°,
  ω = 60°, ν = 80° → r = (−10 043, −2 072, 5 801) km, v = (−2.9466, −5.1440,
  −2.4389) km/s (rounded as shown). From these rounded numbers, Algorithm 9 gives
  a = 15 000 km, e = 0.400, i = 50.0°, Ω = 40.0°, ω = 60.0°, ν = 80.0°
  (asserted; arc cosines only; round trip proves no flip is needed).
- Live element card and state (chapter 2): r in 10³ km and v in km/s along the
  orbit (time-true motion from dν/dt = h/r², Vallado Eq. 1-18, integrated).
- cos 80° = cos 280°; same radius at both (asserted).
- r_P = (2 046, 11 603, 0) km; A_PNᵀ r_P = r_N of chapter 3 (asserted).
- i = 120°: velocity at the node points westward (asserted).
- Near-circular example: a = 7000 km, e = 10⁻⁶, i = 50°, Ω = 40°, ω = 30°,
  ν = 110°; +1 cm/s along the track → ω = 117.8°, ν = 22.2° (Δω = 87.8°, "almost
  ninety degrees"), u = 140.0° unchanged, Ω and i unchanged (asserted; arc
  cosines with round-trip check).
- TLE semi-major axis from n: 6768.4 km (only used to draw the intro orbit).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L1 recap: `h constant: a flat orbit`, `ε = −μ/(2a)`, `r = p/(1 + e cos ν)` | Vallado p. 24, Eq. (1-15); p. 27, Eq. (1-21); p. 29, Eq. (1-24) |
| TLE card i, Ω, e, ω, M, n | Vallado p. 107 (decoded values) |
| `x̂ → vernal equinox`, `ẑ → north pole` | Vallado p. 151 |
| `cos i = h_z/h`, `0° ≤ i ≤ 180°` | Vallado p. 99, Eq. (2-82); p. 114 |
| `n = ẑ × h` | Vallado p. 99, Eq. (2-83) |
| `cos Ω = n_x/n`, `eastward, 0°…360°` | Vallado p. 99, Eq. (2-84) (p. 114 form) |
| `i > 90°: retrograde`, `i < 90°: with the Earth` | Vallado p. 99 |
| `cos ω = n·e/(n e)`, "from n to e, with the motion" | Vallado p. 100, Eq. (2-85) |
| `cos ν = e·r/(e r)` | Vallado p. 100, Eq. (2-86) |
| `h = r × v`, `n = ẑ × h`, `e (lesson 1)` | Vallado pp. 112–114, Algorithm 9 |
| `a = −μ/(2ε)`, `e = |e|`, the four cosines | Vallado p. 114, Algorithm 9 (ξ = ε) |
| `arccos: 0°…180°`, `i: 0°…180° ✓`, `Ω, ω, ν: 0°…360°` | Vallado pp. 99–100 |
| `perifocal frame`, `p̂ → periapsis`, `ŵ ∥ h`, `q̂ = ŵ × p̂` | Vallado p. 155; lesson |
| `r_P = p/(1+e cos ν)[cos ν; sin ν; 0]`, `v_P = √(μ/p)[−sin ν; e + cos ν; 0]`, `p = a(1 − e²)` | Vallado p. 116, Eq. (2-104); p. 117, Eq. (2-106); p. 114 |
| turn list `about ẑ by Ω`, `about n by i`, `about ŵ by ω` | Vallado pp. 118–119 with Eq. (3-15), p. 162; lesson |
| `A_PN: 3-1-3, Ω, i, ω`, `r_N = A_PNᵀ r_P` | lesson; Vallado p. 119 (transpose), numeric |
| `e = 0: ω, ν undefined`, `u = ω + ν` | Vallado p. 100; p. 102, Eq. (2-90) |
| `i = 0: n = 0, Ω undefined`, `ω̃_true: x̂ → e` | Vallado p. 99; p. 101, Eq. (2-87) |
| `λ_true: x̂ → r` | Vallado p. 103, Eq. (2-92) |
| substitution table | lesson; Vallado p. 117, Eq. (2-105); p. 118, Eq. (2-107) |
| `e = 10⁻⁶`, ω, ν, u values, `+1 cm/s` | computed (asserted) |

## Lesson text versus book

Checked `lessons/m03/L2_orbital_elements.md` against the pages above. Symbols
and equations agree (Eqs. 2-82 to 2-87, 2-89, 2-90, 2-92, 2-104 to 2-107;
Algorithm 9; p. 151; p. 155; Eq. 3-15). Remarks, no disagreement in substance:

- The lesson cites "Vallado §3.3.3, p. 155" for PQW; Vallado defines Q as "90°
  from the P axis in the direction of satellite motion" and W "normal to the
  orbit"; the lesson's ŵ along h and q̂ = ŵ × p̂ is the same frame.
- The lesson cites "§2.4.1, footnote on eccentricity" for the near-circular
  conditioning; the footnote is on p. 98 (it speaks of angles that "change
  rapidly" near the circular boundary). The lesson's statement that u stays
  stable is not on that page; the lecture shows it as a computation.
- Vallado's longitudes are measured eastward; the lesson measures them in the
  direction of motion (Vallado p. 101 footnote mentions the alternative). The
  lecture shows only prograde/equatorial pictures and does not state either
  direction rule for retrograde orbits.
- The lesson's node vector "points to the ascending node"; Vallado p. 99 calls
  it the vector "associated with the ascending node" and Fig. 2-16 draws it
  along the line of nodes toward the ascending node.

## Left out (no source read, or a spoiler)

- The quadrant sign tests (lesson exercise; drills) and the atan2 alternative
  (Vallado p. 100 footnote): not needed once the exercise is named.
- The product R3 R1 R3 and its expanded matrix (lesson exercise).
- Hyperbolas (ν range, Eq. 2-29): side topic, dropped to keep five ideas.
- Radial velocity and flight-path angle (D3, D4; Vallado Eqs. 1-25, 2-95, 2-96).
- GEO example and the "which elements would you trust" question (check-yourself 2).
- Retrograde equatorial longitudes (course convention, drill `m03.true-longitude`).
- Triton and Oberon examples of Vallado pp. 102–103: not needed.

## Narration choices for the voice (Phonon, Preston)

- The symbol a is never spoken alone (a lone "a" is read as the article): the
  narration says "the semi-major axis", "the size and the shape".
- u is never spoken alone (it sounds like "you"): "the argument of latitude",
  "their sum".
- "U.S." is spoken "The United States military".
- Ω is spoken "capital Omega", ω "omega" or "small omega".
- Book and word choices for the recogniser and voice: the narration says "our
  orbit textbook" / "the textbook's algorithm" instead of "Vallado's" (read
  as "vellato's"), "the closest point" instead of "the conic equation"
  (read as "konig"), and "a frame that lies in the orbit plane, PQW" instead
  of "the perifocal frame" (read as "parafocal"); "perifocal frame" is shown
  on screen. "Equinoctial" is not spoken: the best of the six seeded takes
  still read it as "equinoxial". The key sentence of chapter 5 says "another
  element set, built for these cases", and the screen shows "equinoctial
  elements". A respelling request for the word remains open.
- "Their sum still makes sense" was heard as "Their sun ..." (the m is lost
  before "still"): chapter 5 says "But the two added together still make sense."
- The symbol e is not spoken alone at the end of a sentence (the recogniser
  heard "ere"): "the angle from x to the eccentricity vector".
- "D3", "D4" are spoken "D three", "D four"; "PQW" is written unspaced so the
  framework spells it as letters (spaced capitals would be read as a matrix).
