# m08.L3 — Initial orbit determination: claims table

Lecture source: `lectures/m08/L3_initial_od.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures and M04/M05/M08 L1–L2).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (the source the lesson cites; the
only book source of this lecture). **lesson** = `lessons/m08/L3_initial_od.md`
(course conventions and the course's own statements about its grader and
notebook). Pages are printed page numbers. "Page image" means that I read the
passage or equation from a rendered image of the page, not from the text layer.
Page images read in this session: Vallado pp. 434, 435, 439, 441, 460, 466.
Text layer read: Vallado pp. 425, 430–443, 454–467, 756, 761, 766. No open
source was needed.

**Notation (lesson versus book).** The lecture follows the lesson. Vallado
writes r = ρ L̂ + r_site (Eq. 7-5); the lesson and lecture write
r_i = R_i + ρ_i L̂_i. Vallado's Gauss algorithm (Algorithm 52) inverts the
line-of-sight matrix L with Cramer's rule (Eq. 7-15); the lesson takes dot
products with L̂2 × L̂3, L̂1 × L̂3 and L̂1 × L̂2. Both give the same ranges (the
rows of Vallado's L⁻¹ on p. 440 are these cross products divided by |L|); the
lecture shows the lesson's version and only the first dot product, without the
resulting expressions. Vallado writes ρ2 = d1 + d2 u, u = μ/r2³ (p. 441); the
lesson and lecture write ρ2 = A + μB/r2³. Vallado's Gibbs result
v2 = (Lg/r2) B + Lg S with B = D × r2, Lg = √(μ/(ND)) (Algorithm 54, p. 460) is
the lesson's v2 = √(μ/(ND)) (D × r2/r2 + S). Vallado's Eq. (7-16) writes the
polynomial r2⁸ − (…) r2⁶ − 2μ(…) r2³ − μ²d2² = 0; the lecture shows only its
form r2⁸ + k6 r2⁶ + k3 r2³ + k0 = 0 (lesson: "only the powers 8, 6, 3 and 0").
Units: SI, μ = 3.986004418 × 10¹⁴ m³/s², R_E = 6378.137 km (lesson).

**Examiner rule (gnclab/content/m08.py).** The lecture does not show or say
the series for f or g (derivation D4: "the series for f is your derivation,
D four"; drill m08.iod-angles asks for g to third order), the series for c1 and
c3, the numbers A, B, or the polynomial coefficients, and it leaves the
elimination algebra to the learner (lesson: "work this out on paper"). It shows
the line-of-sight formula (lesson, Eq. 7-4) but converts no given angles to a
vector (drill m08.iod-angles), and it shows no coplanarity formula and computes
no coplanarity angle (drill m08.gibbs). It does not run the notebook's
Gibbs / Herrick–Gibbs crossover experiment (one noise-free Herrick–Gibbs number
at 3° only; no error curve, no slope, no crossover; "you measure it yourself in
the notebook"). It does not answer the three check-yourself questions: for
"why Gibbs fails for close vectors" it gives only the book's statement (works
tolerably to about 1°, degrades quickly); for "two positive roots" only "a
known difficulty, the grader avoids that case" (lesson wording); the moving
site is stated as the lesson's Read section states it.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Real case: on 1 January 1801 Piazzi of Palermo discovered Ceres; he observed it until 11 February, when the Sun obscured it; only about 9° of the orbit was observed; Gauss predicted its reappearance; on 7 December 1801 it was observed very near Gauss's prediction. Screen: sketch (captioned) with the short observed arc and the place it was found again. | Vallado §7.1, p. 425 | text |
| 2 | Gauss used the right ascension and declination at three observation times to determine Ceres' orbit. (Not claimed: that the original prediction used this method; Vallado cites Buhler that it may have been heuristic.) | Vallado §7.1, p. 425 | text |
| 3 | Where you are: lesson 2 Lambert; lesson 3 a first orbit from observations; lesson 4 improves it with batch least squares: the initial (nominal) orbit for differential correction comes from the Chapter 7 techniques when little is known. | Vallado §10.4, p. 766; lesson m08 L3, L4 | text |
| 4 | Recap of M08 L2: Stumpff functions C, S (Eq. 2-49) let the universal variable cover all orbit types; r = f r0 + g v0 (Algorithm 8); Lambert: the orbit through two positions in a given time. | Vallado §2.2.4, p. 62, Eq. (2-49); §2.3, p. 94 (Algorithm 8); §7.6, p. 467 | page images in the L2 session; text (467) |
| 5 | A batch fit (lesson 4) linearises about a reference orbit and needs a first guess (lesson); the method uses a truncated Taylor series, and an initial nominal must be picked. | lesson m08 L3; Vallado §10.3, p. 756 | text |
| 6 | (After the question) If the initial nominal is not near the global minimum, the iteration may diverge or converge on an incorrect value. Screen: a sketch of a misfit curve with two valleys; a far start slides into the wrong valley (computed descent on the sketch function). | Vallado §10.3, p. 756 | text |
| 7 | Key: IOD makes the first guess from observations when little is known about the orbit; all methods in this lesson use two-body motion (lesson; Herrick–Gibbs substitutes r̈ = −μ r/r³, p. 465; Gauss uses f and g). | Vallado §10.4, p. 766; §7.5.2, p. 465; lesson | text |
| 8 | Some sensors give only position vectors; Gibbs and Herrick–Gibbs find the velocity from three position vectors; the vectors must be time sequential. Gibbs gives the middle velocity v2. | Vallado §7.5, p. 454; §7.5.1, p. 454; p. 460 | text; page image (460) |
| 9 | The three vectors are coplanar; Gibbs is vector analysis / geometric (p. 455, p. 459); Algorithm 54 takes r1, r2, r3 only, no times (p. 460). | Vallado §7.5.1, pp. 455, 459; p. 460 (Algorithm 54) | text; page image |
| 10 | N, D from cross products, S from the vectors and their lengths (narration: "from cross products and lengths"); v2 = √(μ/(ND)) (D × r2/r2 + S). | Vallado §7.5.1, pp. 456–460, Eq. (7-24), Algorithm 54; lesson | page image (460) |
| 11 | (Computed) three positions 15 min apart on an a = 9000 km, e = 0.1 orbit, about 46° apart: Gibbs v2 matches the propagated true velocity to < 10⁻⁹ m/s; |v2| = 7.354 km/s. | computed | numeric (asserted) |
| 12 | Real observations deviate from the plane; set the coplanarity tolerance before solving (p. 455); α_cop (Eq. 7-27); typical real-world sensor values may vary by as much as 2° or 3° (p. 460). | Vallado §7.5.1, p. 455; p. 460, Eq. (7-27); lesson | text; page image (460) |
| 13 | (Quick-check answer, computed) the same positions in reverse order give −v2: N, D and S change sign. | computed (algebra and numeric, asserted) | numeric |
| 14 | Key: changing from a sequential order gives erroneous results. | Vallado §7.5.1, p. 454 | text |
| 15 | A sensor site's pass gives hundreds of very close observations; for very close vectors Gibbs is unreliable (p. 461); Gibbs works "tolerably" down to about 1° and degrades quickly below (p. 459). Screen: computed pass dots on the example orbit. | Vallado §7.5.2, p. 461; §7.5.1, p. 459 | text |
| 16 | Herrick–Gibbs uses the times; Taylor series of r about t2 (Eq. 7-28; the screen shows only r2 + ṙ2 (t − t2) + …, so that the second-order term next to r̈ = −μ r/r³ does not give away D4); accelerations replaced with r̈ = −μ r/r³ (p. 465). | Vallado §7.5.2, pp. 462–465, Eq. (7-28); lesson | text (462–465) |
| 17 | Herrick–Gibbs formula (Algorithm 55); without the μ terms a finite-difference formula, the μ terms put the physics in (lesson wording). | Vallado §7.5.2, p. 466 (Algorithm 55); lesson | page image |
| 18 | (Computed, after the prediction) 1 min apart (3.0°), no noise: without the μ terms 3.1 m/s velocity error, with them 1.7 mm/s. | computed | numeric (asserted) |
| 19 | Crossover between 1° and 5° (p. 467); for Herrick–Gibbs 3° "may be acceptable" (narration and label keep the hedge), 70° erroneous; the closer the vectors, the greater the impact of observation errors (p. 462). | Vallado §7.5.2, p. 467; p. 462 | text |
| 20 | Key: close → Herrick–Gibbs, far → Gibbs (p. 467: below 1° HG superior, above 5° Gibbs superior); where depends on the noise: the notebook measures it (lesson). | Vallado §7.5.2, p. 467; lesson | text |
| 21 | Optical sensors give angles without range; the satellite is compared with known stars in the picture; topocentric right ascension and declination. | Vallado §7.3, pp. 433–434 | text; page image (434) |
| 22 | L̂ = [cos δ cos α, cos δ sin α, sin δ]ᵀ. | Vallado §7.3, p. 434, Eq. (7-4) | page image |
| 23 | r = R + ρ L̂ with unknown slant range ρ (Eq. 7-5); a common inertial frame for all processing (p. 434); site vectors in ECI (p. 442); the site moves with the Earth's rotation (lesson; Vallado p. 436: ṙ_site = ω × r_site). Screen: sketch. | Vallado §7.3, p. 434, Eq. (7-5); §7.3.2, p. 442; lesson | page image (434); text |
| 24 | (Quick-check answer, key) the state requires six independent quantities (p. 433); three sets of angular measurements give the six (p. 435); the three ranges are unknown (lesson). | Vallado §7.3, p. 433; §7.3.1, p. 435 | text |
| 25 | Gauss assumes the three positions lie in one plane: c1 r1 + c2 r2 + c3 r3 = 0 (Eq. 7-14); with c2 = −1, r2 = c1 r1 + c3 r3 (narration: "a weighted sum of r one and r three"). Screen: the Gibbs-example positions, c1, c3 solved exactly in the plane (computed). | Vallado §7.3.2, p. 439, Eq. (7-14) | page image |
| 26 | c1 = g3/(f1 g3 − f3 g1), c3 = −g1/(f1 g3 − f3 g1) from r_i = f_i r2 + g_i v2; the velocity is unknown, so f and g are not known yet (series form, p. 440). | Vallado §7.3.2, pp. 439–440; lesson | page image (439); text (440) |
| 27 | Substitute r_i = R_i + ρ_i L̂_i into c1 r1 − r2 + c3 r3 = 0; the dot product with L̂2 × L̂3 removes the ρ2 and ρ3 terms (L̂2 × L̂3 is perpendicular to L̂2 and L̂3), leaving ρ1. | lesson (step 3); Vallado §7.3.2, p. 440 | lesson text; text; vector identity (numeric in code) |
| 28 | The other two products work the same way; the algebra is the learner's (lesson: "work this out on paper"). | lesson | lesson text |
| 29 | First estimate from the f, g series (u = μ/r2³); the middle range ρ2 = A + μB/r2³ (Vallado ρ2 = d1 + d2 u). The f series is D4. | lesson (step 4); Vallado §7.3.2, pp. 440–441 | text; page image (441) |
| 30 | Closing equation r2² = ρ2² + 2ρ2 (L̂2 · R2) + R2² (Eq. 7-6 squared); degree-eight polynomial in r2 with powers 8, 6, 3, 0 (Eq. 7-16). | Vallado §7.3, p. 435, Eq. (7-6); §7.3.2, p. 441, Eq. (7-16); lesson | page images |
| 31 | (Computed) one site at 30-odd degrees latitude turning with the Earth, three sightings 2 min apart (about 7° of orbit, elevations above 30°): the series range curve and the geometry range curve cross at the one positive real root, r2 ≈ 7171 km. | computed | numeric (asserted) |
| 32 | Choosing between several positive real roots is a difficulty (p. 441; p. 438 "can be very difficult"); the grader avoids that case (lesson). | Vallado §7.3.2, p. 441; §7.3.1, p. 438; lesson | page image (441); text |
| 33 | (Computed, after the prediction) the first estimate's position vector is off by 4.3 km (screen "position off by 4.3 km", "true radius: 7 175 km"; the radius itself is off by 3.9 km, not shown). | computed | numeric (asserted) |
| 34 | Refine: use the f and g functions instead of the series on the iterations (Prussing and Conway, p. 441); solve again and repeat until the slant ranges converge (p. 442); lesson: exact f, g from the current r2, v2 with the universal variable. Computed: 19 passes, position error < 1 mm. | Vallado §7.3.2, pp. 441–442; lesson (step 7); computed | page image (441); text (442); numeric (asserted) |
| 35 | Key: Long et al. (1989) suggest Gauss works best below about 60° separation, remarkably well at 10° or less (p. 439); it seldom finds an exact answer and is best suited for use with differential correction (Chap. 10) (p. 442). | Vallado §7.3.2, p. 439; p. 442 | page image (439); text (442) |
| 36 | Recap (one key block, five pictures) of rows 6, 9, 16/20, 23, 30/34. | Vallado §10.3, p. 756; §7.5.1, p. 459; §7.5.2, p. 467; §7.3, p. 434; §7.3.2, pp. 441–442 | as above |

## Computed on screen (no citation needed)

- Chapter 1: a sketch misfit function (x² − 1)² − 0.3x; gradient descent from x = −1.75 ends in the left (wrong, higher) valley, from x = 0.55 in the right (lower) one (asserted).
- Chapter 2: orbit a = 9000 km, e = 0.1, planar (the Earth is drawn small and captioned so); positions at 0, 15, 30 min (universal-variable propagator of lesson 2): separations 46.2° and 45.6°; Gibbs v2 error < 10⁻⁹ m/s, |v2| = 7.354 km/s; reversed order gives exactly −v2 (asserted).
- Chapter 3: the same orbit, 0, 60, 120 s (3.0°): Herrick–Gibbs error 1.7 mm/s, with μ = 0 3.1 m/s (asserted). Pass dots: 4 min of the orbit.
- Chapters 4–5: satellite a = 7200 km, e = 0.01, i = 40°, Ω = 20°, ν = 70° at t2; site on the sphere R_E, 2° south and 3° east of the sub-satellite point at t2, rotated with ω_E = 7.292115 × 10⁻⁵ rad/s; sightings at −120, 0, +120 s (orbit separations about 7°, elevations above 30°). Gauss: one positive real root 7171 km (true 7175 km); the series and geometry range curves cross there; first-estimate position error 4.3 km; refinement with exact f, g (universal variable) until the ranges change < 0.1 mm: 19 passes, position error < 1 mm, velocity error < 1 mm/s (asserted).
- Recap of L2: Lambert arcs 7000 km → 12000 km, 110°, for 30, 45, 70 min (same solver as the L2 lecture, propagation check < 1 m).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| "Ceres, 1801", "seen for about 9° of its orbit", "then hidden by the Sun", "found again in December, very near Gauss's prediction" | Vallado p. 425 (text) |
| (α, δ) at t1, t2, t3 ⇒ an orbit | Vallado p. 425 |
| recap: C(z), S(z); r = f r0 + g v0; r1, r2, Δt | Vallado p. 62; p. 94; p. 467 |
| "linear model around a reference orbit, needs a starting guess"; "may diverge, or settle on a wrong answer" | lesson; Vallado p. 756 |
| N, D, S, v2 = √(μ/(ND))(D × r2/r2 + S) | Vallado p. 460 (Algorithm 54, page image); lesson |
| "real sensors: up to 2–3°", "set your tolerance first" | Vallado p. 460 (image), p. 455 |
| r(t) = r2 + ṙ2 (t − t2) + …; r̈ = −μ r/r³ | Vallado p. 462 (Taylor form), p. 465 |
| Herrick–Gibbs v2 (three lines), Δt_ij = t_i − t_j | Vallado p. 466 (Algorithm 55, page image); lesson |
| spacing axis: crossover 1°–5°, HG 3° may be acceptable, 70° erroneous; "closer vectors: noise hurts more" | Vallado p. 467, p. 462 |
| L̂ = [cos δ cos α, cos δ sin α, sin δ]ᵀ | Vallado p. 434, Eq. (7-4) (image) |
| r_i = R_i + ρ_i L̂_i | Vallado p. 434, Eq. (7-5) (image) |
| 3 × (α, δ) = 6 | Vallado pp. 433, 435 |
| r2 = c1 r1 + c3 r3; c1 = g3/(f1g3 − f3g1); c3 = −g1/(f1g3 − f3g1) | Vallado p. 439 (image) |
| c1 r1 − r2 + c3 r3 = 0; · (L̂2 × L̂3): only ρ1 left | lesson step 3; Vallado p. 440 |
| ρ2 = A + μB/r2³ | lesson; Vallado p. 441 (ρ2 = d1 + d2 u, image) |
| r2² = ρ2² + 2ρ2 (L̂2 · R2) + R2² | Vallado p. 435, Eq. (7-6) (image); lesson |
| r2⁸ + k6 r2⁶ + k3 r2³ + k0 = 0 | Vallado p. 441, Eq. (7-16) (image) |
| "best below about 60°", "remarkably well at 10° or less", "seldom exact: start for differential correction" | Vallado p. 439 (image), p. 442 |

## Lesson text versus book

Checked `lessons/m08/L3_initial_od.md` against the pages above. Formulas agree
(Gibbs Algorithm 54, Herrick–Gibbs Algorithm 55, Eqs. 7-4, 7-5, 7-6, 7-14, 7-16,
c1 and c3). Remarks, no disagreement in substance:

- The lesson eliminates the ranges with dot products of cross products; Vallado
  inverts the line-of-sight matrix (Eq. 7-15). Equivalent (rows of L⁻¹).
- The lesson gets v2 in Gauss from (−f3 r1 + f1 r3)/(f1g3 − f3g1); Vallado uses
  Gibbs or Herrick–Gibbs (the lesson says so). The lecture does not show either.
- Vallado's footnote p. 457 says "about 2° or 3° seems to work well" as a
  tolerance; p. 460 says real data "may vary by as much as 2° or 3°". The lesson
  cites p. 460 and asks the learner to choose; the lecture says what p. 460 says.

## Left out (no source read, or a spoiler)

- f and g series (D4, drill), c1/c3 series, A and B, polynomial coefficients,
  the elimination algebra, the coplanarity formula (drill), any numeric
  line-of-sight conversion (drill), the noisy crossover experiment (notebook).
- Laplace's method, double-r iteration, Gooding: side topics (lesson names them
  only), dropped to keep five ideas.
- Real Earth shape, site geodesy and frame details (SITE-TRACK): beyond the lesson.

## Narration choices for the voice (Phonon, Preston)

- "Vallado" is never spoken ("the book"); "Piazzi" is avoided ("an astronomer
  in Palermo"); "Long et al." is not spoken ("according to the book").
- "Herrick–Gibbs" is written "Herrick Gibbs" in the narration; "two body" without
  a hyphen; "mu", "rho", "L hat", "D four" as words. The narration avoids the
  word "guess" (the style checker reads it as a prompt) and says "first orbit".
- Listen check of the first render (faster-whisper small.en, whole track):
  "Herrick Gibbs uses the times too" at the start of a sentence was heard
  "Herrick gives uses the times two"; reworded to "The Herrick Gibbs method also
  uses the times" (mid-sentence "Herrick Gibbs" is heard right). "site" was heard
  "sight", which clashes with "sightings"; the narration says "station" instead
  (the screen too). "a polynomial of degree eight in r two" was heard "degree A in
  R2"; reworded ("a polynomial in r two, of degree eight"). "rho" is heard "row"
  (the correct sound). Ceres, Palermo, obscured, declination, right ascension,
  Taylor, perpendicular, tolerably, erroneous were heard right.
- "Gauss" (PHONON_RESPELL "Gowss") was transcribed "Goss" at the start of a
  sentence or after "with" ("Gauss predicted", "Gauss used", "with Gauss's
  method", "the book, Gauss works"). After the verifier's advice these read
  "Then Gauss predicted", "the mathematician Gauss used", "with the method of
  Gauss", "the method of Gauss works best"; all four are heard "Gauss" now.
- "batch least squares" was heard "Batch-Lease squares" once and "a least
  squares fit" was heard "a least square's fifth"; the final wording
  "Lesson four then improves that orbit with batch least squares." (no comma)
  is heard right.
- Changes after the independent claim check (verification v1): "from cross
  products and lengths" (S has no cross product); the Taylor line stops after
  the ṙ2 term (D4 spoiler); "position off by 4.3 km" with "true radius" (the
  radius error is 3.9 km); "every method in this lesson"; "may be acceptable"
  for 3° (p. 462); layout: the dashed "hidden" arc moved outside the orbit,
  the coplanarity sketch redrawn (labels inside the plane, r1's shadow apart
  from r2), the 1°/5° labels moved off the band, δ moved off the axis, the
  Earth-turn arrow moved away from the lines of sight, "r2 (km)" on the axis,
  "truth" away from the last dot, the recap Earth moved above its caption.

## Render

Final render after the claim check (scratchpad `lectures_v4/m08/L3.mp4`):
8.1 min (486 s), 44 narration blocks, 1308 words, 31 citations, 0 visual
findings, 0 style warnings. Long silences: only the five intended pauses
(2.7 s prediction pauses in chapters 1, 3 and 5; 3.7 s and 4.2 s quick-check
pauses in chapters 2 and 4). Frame review: a frame at the end of every block
(contact sheets), 1 frame/s over the moving passages, full-size crops of the
changed slides (Ceres arc, coplanarity sketch, spacing axis, angle sketch,
station picture, root plot, refinement plot, recap).

Audio audit (`gnclab.audio_audit`, 44 cues): no clipping, clicks or overlaps,
peak 0.821; remaining items are recogniser ambiguities only ("first" /
"eighteen oh one" written 1st / 1801; "root" written "route"). Listen check of
the changed blocks (cut clips, faster-whisper small.en): "Then Gauss
predicted", "the mathematician Gauss used", "with the method of Gauss", "the
method of Gauss works best", "from cross products and lengths", "may be
acceptable", "The position is off by about four kilometers", "Every orbit
needs six numbers" and "with batch least squares" are heard right.

Respelling requests for PHONON_RESPELL: none needed for this lecture after
rewording (see "Narration choices").
