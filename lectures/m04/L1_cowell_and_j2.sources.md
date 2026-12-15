# m04.L1 — Cowell's method and the J2 acceleration: claims table

Lecture source: `lectures/m04/L1_cowell_and_j2.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures and M03 L1–L4).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (main source for this orbit
lecture). **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014 (recap only). **SciPy docs** = the
docstring of `scipy.integrate.solve_ivp` in the installed SciPy 1.18.1 (the
version the lesson cites), parameters `method`, `rtol, atol`. Pages are printed
page numbers. "Page image" means that I read the passage or equation from a
rendered image of the page, not from the text layer. Page images read in this
session: Vallado pp. 27, 135, 156, 521, 522, 525, 526, 530, 536, 540, 545, 547,
550, 551, and the "Constants & Conversions" table (inside back cover, PDF page
1135; the lesson cites it as p. 1108); M&C pp. 32, 34. Text layer read:
Vallado pp. 206–207, 518–522, 525–527, 530, 536, 544–551, 600–601.

**Notation (lesson versus book).** The lecture follows the lesson. Vallado
writes R⊕ for R, φ_gc,sat for the geocentric latitude, and ξ for the specific
energy (lecture: ε for the two-body energy, E for the energy with the J2
potential, as in the lesson). Sign convention: a = +∇U with the potential
function U = μ/r for the point mass (Vallado p. 522, the "second method").
U_J2 = −(μ/r) J2 (R/r)² P2(z/r) is the ℓ = 2 zonal term of Vallado Eq. (8-21)
with J_ℓ = −C_ℓ,0 (Eq. 8-20) and sin φ_gc = z/r; P2(x) = ½(3x² − 1) is from the
list after Eq. (8-11) (p. 540). Units: SI, μ = 3.986004418 × 10¹⁴ m³/s²,
R = 6378.137 km, J2 = 1.08262668 × 10⁻³ (lesson). The constants table prints
J2 = 0.001 082 626 7 and C̄2,0 = −484.165 371 7 × 10⁻⁶; −√5 C̄2,0 (Eq. 8-23) =
1.08262668 × 10⁻³, the lesson's value (asserted in the scene code). The screen
shows J2 ≈ 1.08 × 10⁻³, which both forms give.

**Examiner rule.** The lecture does not show or say the components of
a_J2 (derivation D1: it says "derive its z component yourself, in derivation
D one"), and the scene code does not contain them either: a_J2 is the
complex-step gradient of U_J2 (checked against a central difference). It shows
E = v²/2 − μ/r − U_J2 as in the lesson but never expands the J2 term (D2). It
gives no J2 acceleration in mm/s² and no radial component as a function of
latitude (drills m04.j2-accel): only the equator/pole directions, the factor 2,
and the lesson's own check value at 500 km (≈ 1.4 × 10⁻³ of point-mass gravity,
the value only; the narration and the screen do not give its formula). It gives no J2 energy term in kJ/kg
(drill m04.j2-energy; the energy plot has no numbers on its vertical axis). It
gives no node rate (Lesson 2; the turning h is shown over "six days" without an
angle). It recommends no rtol/atol values and shows no error-versus-rtol curve
(the notebook's tolerance study is a prediction exercise); the closing pointer
asks the learner to sketch the expected result first. It does not pose the check-yourself questions.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Real case: the textbook quotes data (McClain, 1990) for Landsat 4 and Landsat 6, basically circular orbits at about 800 km (it does not say the errors came from flight data); a one-minute fixed step gave about 47 m error, a three-minute step about 936 m (average). Screen: "data: Vallado §8.5 (McClain, 1990) · error, average". | Vallado §8.5, p. 536 | page image |
| 2 | For one revolution that is unacceptable (p. 536); leave out the flattening (oblateness) and long predictions fail: ignoring it keeps us from predicting a satellite's position accurately over a long time (p. 519). | Vallado §8.5, p. 536; §8.2, p. 519 | page image (536); text (519) |
| 3 | Recap of M03 L4: r_ECEF = R3(θ_GMST) r_ECI (one turn about z by the Greenwich angle takes the inertial frame to the Earth-fixed frame); geodetic latitude = angle of the ellipsoid normal; a local orbit frame, RIC (Vallado RSW), moves with the satellite (R axis along the radius vector "as it moves through the orbit"). | M&C §2.6.3, p. 32, Eq. (2.67); p. 34; Vallado §3.3.3, p. 156 | page images |
| 4 | Module 3 gravity: only the central term; real orbits feel more: nonspherical Earth, drag, third bodies (Sun, Moon), each an extra pull, usually a small one (p. 519 warns that not all are small, e.g. drag near reentry); Cowell's formulation adds the perturbing accelerations to the two-body equation (Eq. 8-3), each effect added linearly. | Vallado §8.2, p. 519; §8.4, p. 525, Eq. (8-3) | page image (525); text (519) |
| 4a | Encke's method integrates only the difference between the two-body and the perturbed acceleration; this can save many computations; it is not very popular today because computers are fast; Cowell's (direct) approach can take any arbitrary disturbing acceleration. Screen: "Encke: integrate only the small difference from a Kepler orbit". | Vallado §8.3, pp. 523–524; §8.4, p. 525 | text |
| 5 | Six first-order equations, state [r; v] (the "variation of Cowell's formulation"); integrated in an inertial frame (footnote: accelerations are evaluated in the Earth-fixed frame but integrated in an inertial frame); each force is one more term. | Vallado §8.4, pp. 525–526; §8.6.1, p. 549 (footnote) | page images (525, 526); text (549) |
| 6 | Rule of thumb for fixed-step integrators: experience shows about 100 steps per revolution are satisfactory for standard applications; a low orbit takes about an hour and a half (computed: 94.6 min at 500 km); one day ≈ 1500 steps (computed). | Vallado §8.5, p. 536 | page image; numeric (asserted) |
| 7 | Near the Earth, the flattening (oblateness) is the largest perturbation, next drag; in a satellite's last few revolutions drag can dominate; farther out, third bodies and solar radiation pressure dominate. J2 is by far the strongest shape term. | Vallado §8.6.2, p. 551; §8.6.1, p. 547 | page images |
| 8 | Key: this formulation (Cowell's) adds every force to one equation and integrates the full state. | Vallado §8.4, pp. 525–526, Eq. (8-3) | page images |
| 9 | At the equator the radius is about 21 km larger than at the poles (computed from the constants table: 6378.137 − 6356.752 = 21.4 km); the picture exaggerates the flattening (captioned). | Vallado §3.2.2, p. 135, Fig. 3-2; Constants & Conversions | page images; numeric (asserted) |
| 10 | Potential function: the acceleration is +∇U (the convention the book follows); point mass U = μ/r. | Vallado §8.2, p. 522 | page image |
| 11 | U_J2 = −(μ/r) J2 (R/r)² P2(z/r), P2(x) = ½(3x² − 1). | Vallado §8.6.1, p. 545, Eqs. (8-20), (8-21); p. 540, Eq. (8-11) | page images |
| 11a | The extra factor (R/r)² makes the J2 term fade faster with height than point-mass gravity; screen: U_J2 ∝ 1/r³ versus U0 ∝ 1/r (at fixed latitude, read off Eq. 8-21). | Vallado §8.6.1, p. 545, Eq. (8-21) | page image |
| 12 | Plain words: z/r = sin φ_gc, the geocentric latitude (Eq. 8-21 argument sin φ_gc; screen z/r = sin φ_gc, arc labelled φ_gc); the zonal term depends on latitude, not on longitude (p. 547: for m = 0 the dependence on longitude vanishes); J2 ≈ 1.08 × 10⁻³ (spoken "about ten to the minus three"); more than four hundred times larger than the next zonal coefficient, J3 (computed from the constants table: J2/|J3| = 427; p. 547 says "almost 1000 times", a rough figure that the table does not support, see below). The on-screen cite now names p. 547 only for the missing longitude term and takes J2/J3 from the constants table alone (audit SRC-V03-03, 2026-12-15). | Vallado §8.6.1, p. 545 (z/r = sin φ_gc); p. 547 (no longitude term, not the ratio); J2/J3: Constants & Conversions (inside back cover) | page images; numeric (asserted) |
| 13 | (Computed) the gradient of U_J2 on a ring at 500 km: inward over the equator, outward over the poles, twice as strong at the poles. | computed (complex-step gradient; asserted) | numeric |
| 14 | (Computed) at 500 km over the equator |a_J2|/(μ/r²) ≈ 1.4 × 10⁻³ (the lesson's check value); leaving it out spoils long predictions. | computed; Vallado §8.2, p. 519 | numeric (asserted); text (519) |
| 15 | Key: the J2 pull is the gradient of one potential; D1 asks for its z component. | Vallado §8.2, p. 522; §8.6.1, p. 545, Eq. (8-21) | page images |
| 16 | The z axis of the inertial frame (ECI) is the spin axis, fixed (the lesson's assumption); the zonal field is symmetric about the polar axis (the dependence on longitude vanishes for m = 0), so a turn of the Earth about z leaves it unchanged; in the inertial frame the J2 potential does not depend on time. | Vallado §8.6.1, p. 547 | page image |
| 17 | Neglected motion of the axis: general precession about 50″ per year in longitude; nutation ("adds a small periodic nod") with maximum amplitude about 17″ in longitude. Narration and screen both say "in longitude" (screen: "(both in longitude)"); the axis itself moves on a cone of about 23.5° half-angle (p. 206), so the figures are not the angle the axis turns through. | Vallado §3.7, pp. 206–207 | text |
| 18 | Terms that depend on longitude (sectoral: bands of longitude; tesseral: tiles) are tied to the rotating Earth (evaluated in the Earth-fixed frame, p. 549 footnote), so in the inertial frame their potential changes with time. | Vallado §8.6.1, pp. 548–549 | text; the time dependence in ECI is the lesson's conclusion from these pages |
| 19 | Key: fix the spin axis and keep only J2; then the field does not change with time (in the inertial frame). | Vallado §8.6.1, p. 547 | page image |
| 20 | Gravity (central body) is a conservative force; the total energy of a conservative system is constant; the energy includes the J2 potential (E = v²/2 − U0 − U_J2, lesson); D2 asks to show Ė = 0. | Vallado §8.2, pp. 521–522 | page images |
| 21 | (Computed, after the prediction) example orbit 500 km, 55°: the two-body energy wiggles twice per orbit, E stays flat. | computed (DOP853, rtol 1e-11; asserted) | numeric |
| 21a | Plain words: energy moves back and forth between the two-body part and the J2 part; their sum is constant. Screen: ε = E + U_J2, with ε = v²/2 − μ/r introduced in the prediction question (the lesson's E rearranged). | lesson; computed (row 21) | numeric |
| 22 | a computed from the two-body energy with ε = −μ/(2a) swings too: about 13 km (computed). | Vallado §1.3.3, p. 27, Eq. (1-21); computed | page image; numeric (asserted) |
| 23 | The J2 field does not depend on longitude, so ∂U/∂λ = 0 (Eq. 8-25 carries the factor m, zero for zonal terms) and it exerts no torque about the spin axis (computed: (r × a_J2)_z = 0); h_z stays constant; h_x, h_y change: the orbit plane turns (computed over six days). | Vallado §8.6.1, pp. 547, 550, Eq. (8-25) | page images; numeric (asserted) |
| 24 | (Quick-check answer) drag is non-conservative: total energy is not conserved (loss of energy); with ε = −μ/(2a), lower energy means a smaller a; lesson three. | Vallado §8.6.2, p. 551; §1.3.3, p. 27, Eq. (1-21) | page images |
| 25 | Key: with J2 the total energy and h_z stay constant; any drift comes from the integrator (numerical solutions suffer from truncation and round-off errors that build up). | Vallado §8.2, pp. 520–521 | text (520); page image (521) |
| 26 | In the notebook the solver (solve_ivp) chooses the step size (`first_step`: None means the algorithm chooses; `max_step`: by default the step is determined solely by the solver) and keeps the local error estimates below atol + rtol·|y|. | SciPy docs (first_step, max_step; rtol, atol) | text (docstring) |
| 27 | The state mixes positions (≈ 7 × 10⁶ m) and velocities (≈ 7.6 × 10³ m/s, spoken "about seven point six kilometers per second" since 2026-12-15, audit SRC-V03-04; computed); the documentation suggests separate atol values per component when the components have different scales. | SciPy docs (rtol, atol) | text (docstring); numeric |
| 28 | Defaults rtol = 1e-3, atol = 1e-6 (method RK45 by default); 1e-3 × 6878 km ≈ 6.9 km per step (computed); the lesson check asks for a position error below 5 m after one day (lesson). | SciPy docs (rtol, atol; method) | text (docstring); numeric |
| 29 | Variable step-size methods are better for eccentric orbits: more evaluations where the satellite moves fastest (periapsis/perigee), fewer where it is slowest; Runge-Kutta-Fehlberg adjusts h to keep local truncation errors within tolerances; especially nice on highly eccentric orbits; a fixed step either wastes time far out or is too coarse at perigee (paraphrase of the p. 530 comparison). Picture: computed DOP853 steps on an e = 0.7 example orbit. | Vallado §8.5, pp. 527, 530 | page image (530); text (527); numeric (asserted: short steps near perigee) |
| 30 | Recap key 1: every force adds to one equation of motion; a_J2 = ∇U_J2, inward at the equator, outward at the poles; with a fixed spin axis the field is time-independent. | Vallado §8.4, p. 525, Eq. (8-3); §8.6.1, pp. 545, 547 | as rows 4, 11, 13, 16 |
| 31 | Recap key 2: full energy and h_z constant; a variable step follows the tolerances. | Vallado §8.2, p. 521; §8.5, p. 530 | as rows 20, 23, 29 |

## Computed on screen (no citation needed)

- Landsat picture: a circular orbit at 800 km has T = 100.9 min, so 101 one-minute steps and 34 three-minute steps per revolution (asserted).
- 500 km circular orbit: T = 94.6 min ("about an hour and a half"); 100 steps per revolution → 1522 steps per day ("about fifteen hundred"; asserted).
- R − b = 21.4 km from the constants table (asserted "21 km"; labels 6378 km and 6357 km).
- J2 pull: complex-step gradient of U_J2 (checked against a central difference). At 500 km over the equator: radial, inward, |a|/(μ/r²) = 1.396 × 10⁻³ ("one point four thousandths"), equal to 3/2 J2 (R/r)²; over the pole: radial, outward, exactly twice that (asserted). The ring of 16 arrows is drawn from the same gradient; the largest arrow is at the poles (asserted).
- (r × a_J2)_z / (|r| |a_J2|) < 1e-14 at 20 random points (asserted).
- Example orbit 500 km, circular speed, i = 55°, start at the ascending node, two-body + J2, DOP853 rtol 1e-11 for six days: over three orbits the full energy E varies by < 1e-9 relative, the two-body energy by > 10⁴ times more; 6 maxima and 6 minima in three orbits ("twice per orbit"); a = −μ/(2ε) swings by 12.9 km ("about thirteen kilometers"); h_z constant to 1e-9, h_x changes by > 5 % of |h|, and the azimuth of h decreases steadily (all asserted). No rate or angle is shown.
- Default rtol 1e-3 × 6878 km = 6.9 km ("about seven kilometers"); |r| ≈ 6.9 × 10⁶ m, |v| ≈ 7.6 × 10³ m/s ("seven million meters", screen 7.6 × 10³ m/s, "seven point six kilometers per second"; asserted).
- Eccentric example orbit e = 0.7, perigee altitude 1000 km (T = 10.7 h): DOP853 (rtol 1e-10) takes 49 steps per orbit; the mean step near perigee (r < 2 r_p) is more than 8 times shorter than far out (r > a), and more than 35 % of the steps lie within r < 2 r_p (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| intro: "Landsat 4 and 6 · nearly circular · about 800 km", "1-minute step ≈ 47 m", "3-minute step ≈ 936 m", "error, average", "for one revolution: unacceptable" | Vallado p. 536 (page image) |
| recap: r_ECEF = R3(θ_GMST) r_ECI; "geodetic latitude: the normal"; "RIC rides along" | M&C p. 32, Eq. (2.67); p. 34; Vallado p. 156 |
| "Encke: integrate only the small difference from a Kepler orbit" | Vallado pp. 523–524 |
| r̈ = −μ r/r³ + a_pert, "Cowell's formulation" | Vallado p. 525, Eq. (8-3); p. 526 |
| d/dt [r; v] = [v; −μ r/r³ + a_pert], a_pert = a_J2 + a_drag + …, "in an inertial frame" | Vallado p. 526 (first-order system); p. 549 footnote |
| "about 100 steps per revolution", "(fixed step, rule of thumb)" | Vallado p. 536 |
| ranking "near Earth: 1 · the bulge (J2), 2 · air drag; farther out: Sun, Moon, solar pressure" | Vallado p. 551; p. 547 |
| R − b ≈ 21 km; 6378 km, 6357 km | Vallado p. 135, Fig. 3-2; constants table |
| a = +∇U, U0 = μ/r | Vallado p. 522 |
| U_J2 = −(μ/r) J2 (R/r)² P2(z/r) | Vallado p. 545, Eqs. (8-20), (8-21) (ℓ = 2, m = 0 term) |
| U_J2 ∝ 1/r³ vs. U0 ∝ 1/r | Vallado p. 545, Eq. (8-21) |
| P2(x) = ½(3x² − 1) | Vallado p. 540 (list after Eq. 8-11) |
| z/r = sin φ_gc; J2 ≈ 1.08 × 10⁻³ ≈ 430 |J3| | Vallado p. 545 (argument sin φ_gc); constants table (J3 = −0.000 002 532 7; J2/|J3| = 427, shown rounded to 430) |
| |a_J2|/(μ/r²) ≈ 1.4 × 10⁻³ | lesson (check value); computed |
| "precession ≈ 50″/year", "nutation ≲ 17″", "(both in longitude)" | Vallado pp. 206–207 |
| E = v²/2 − μ/r − U_J2 | lesson; Vallado p. 521 (energy of conservative systems) |
| ε = v²/2 − μ/r : ?; ε = E + U_J2; label ε on the plot | lesson (E rearranged) |
| a = −μ/(2ε): swings 13 km | Vallado p. 27, Eq. (1-21); computed |
| ∂U_J2/∂λ = 0; computed (r × a_J2)_z = 0; h_z = const | Vallado p. 550, Eq. (8-25) (factor m); computed |
| local error_k < atol + rtol·|y_k|; default rtol = 10⁻³ | SciPy docs |
| 10⁻³ × 6878 km ≈ 6.9 km per step; "lesson check: below 5 m after one day" | computed; lesson |
| "variable step (DOP853)", step dots | Vallado pp. 527, 530; computed |

## Lesson text versus book

Checked `lessons/m04/L1_cowell_and_j2.md` against the pages above. Symbols and
equations agree (Eqs. 8-3, 8-11, 8-20, 8-21, 8-25; the first-order system on
p. 526; the sign convention on p. 522). Remarks, no disagreement in substance:

- J2: the lesson's 1.08262668e-3 is −√5 C̄2,0 from the constants table
  (Eq. 8-23); the table itself prints J2 = 0.001 082 626 7 and p. 547 prints
  0.001 082 626 9. The lesson cites the constants table as p. 1108; in my copy
  it is the inside back cover (PDF page 1135).
- **Discrepancy (lesson and book text versus the book's own table).** The lesson
  says "J2 is almost 1000 times larger than the next zonal coefficient", citing
  Vallado p. 547, which says exactly that ("almost 1000 times larger than the next
  largest coefficient (J3)"). But the same book's constants table gives
  J3 = −0.000 002 532 7, so J2/|J3| ≈ 427 (the normalized coefficients C̄2,0/C̄3,0 on
  p. 1039 give about 506). The lecture therefore says "more than four hundred times
  larger than the next coefficient" (computed from the table) and shows
  "≈ 430 |J3|". Suggest changing the lesson to "several hundred times".
- The lesson's statement (r × a)_z = ∂U/∂λ is not printed by Vallado; it follows
  from Eq. (8-27) (r_I a_J − r_J a_I = ∂U/∂λ). The lecture shows only ∂U/∂λ = 0
  (factor m in Eq. 8-25) and the computed zero torque.
- "Vallado §10.4.2, p. 772" (largest error along track) is about the error
  ellipse of a least-squares fit, not about propagation; the lecture does not use it.

## Left out (no source read, or a spoiler)

- The components of a_J2 (D1), the expanded J2 energy term (D2), J2 values in
  mm/s² or kJ/kg (drills), node and perigee rates (Lesson 2).
- Variation of parameters (one-line mention in the lesson): dropped to keep five
  ideas. Encke's method gets one sentence (row 4a).
- Recommended rtol/atol values and the tolerance study (notebook prediction).
- "Largest error usually along track" (the cited page is about estimation).

## Narration choices for the voice (Phonon, Preston)

- Words the voice got wrong when this lecture was written are avoided: "apoapsis"
  (the lecture says "far out"), "conic", "Vallado's" (the narration says "the
  course textbook on orbits"), "oblate"/"oblateness" (the narration says "the
  Earth's bulge" and "the Earth's flattening"), "separatrix". (Respellings for
  apoapsis and oblate arrived after the final render; the plain words stay.)
- "J2" is written "J two" in the narration; "h z" for h_z; "D one", "D two".
- "precession" and "nutation" are spoken in their normal spelling: the
  coordinator added respellings for them to PHONON_RESPELL during this work
  (the first fast check heard "procession" and "mutation"). "Cowell's" is spoken once (block on the first-order
  system); key sentences say "this formulation". "ECI", "ECEF", "RIC" are
  spoken as "the inertial frame", "the Earth fixed frame", "a local orbit frame".
  Small numbers are spoken "ten to the minus three" (the transcriber writes
  "thousandth" as digits).
- "atol" and "rtol" are spoken "absolute tolerance" and "relative tolerance".
- The semi-major axis is never called "a" alone.

## Render

Final render after the verifier findings (scratchpad `lectures_v4/m04/L1.mp4`):
8.4 min (503 s), 48 narration blocks, 1345 words, 32 citations, 0 visual
findings, 0 style warnings. Long silences: the four prediction pauses
(2.7–2.8 s), the two quick-check pauses (3.7 s), and 1.4 s between the two
recap key sentences (key tone pause plus GAP). Frame review: a frame at the end
of every block, 1 frame/s over the turning h, and full 1920×1080 crops of the
field ring and the step dots. Every `fitw` shrink was checked against the size
minimums (Text 30, MathTex 44); none is left below them.

Audio: one take warning and one audit finding, both from the recognizer writing
numbers as digits. "seven and a half kilometers per second" is transcribed as
7.5 ("point five"), and "fifteen hundred" as 1500 (full-track similarity 0.92).
No clipping, clicks or overlaps (peak 0.95).

Changes after verification v1: #1 "the textbook quotes data for Landsat 4 and
6"; #7 "an extra pull, usually a small one"; #18 geocentric latitude, sin φ_gc,
"the next zonal coefficient, J three", ratio cited to the constants table; #25
"in longitude" in narration and on screen; #39 |v| ≈ 7.6 × 10³ m/s, "seven and
a half kilometers per second"; #44 "test them". Layout: the solver caption no
longer points to a rule that is not yet shown; the chapter-1 key sentence is
its own block over r̈ = −μr/r³ + a_pert and the first-order system; the drag
sketch is cleared before the "drift comes from your integrator" key; the h label
moves with the arrow; smaller step dots; a larger field picture with thinner
tips and a smaller Earth disc; larger arrows in the recap thumbnails.
