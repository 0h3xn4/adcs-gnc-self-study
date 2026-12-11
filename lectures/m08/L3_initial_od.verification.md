# Verification v1: m08.L3 "Initial orbit determination"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m08/L3_initial_od.py (44 `say` blocks incl. one `key_after`; 31 cited, 13 uncited). Render checked: scratchpad lectures_v4/m08/L3.mp4 (481.7 s) and L3.json.
Claims table lectures/m08/L3_initial_od.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 62, 94, 425, 433, 434, 435, 438, 439, 440, 441, 442, 454, 455, 459, 460, 461, 462, 465, 466, 467, 756, 766 (text layer for p. 463, Eq. 7-28).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad m08l3v/chk.py: own propagation by Kepler's equation in E, not the lecture's universal-variable code; own Gibbs typed from Algorithm 54 (p. 460); own Herrick–Gibbs typed from Algorithm 55 (p. 466); own Gauss typed from Algorithm 52 (p. 442: L⁻¹ by matrix inverse, d1, d2, Eq. 7-16), refinement with exact f, g from the classical E form. Checked: Gibbs separations 46.2°/45.6°, |v2| = 7.3538 km/s, error 1.1 × 10⁻¹² m/s, reversed order −v2 with N, D, S negated; HG at 60 s: 3.0003°, no μ 3.093 m/s, with μ 1.696 mm/s; Gauss geometry: station latitude 35.2°, elevations 32.3°/63.4°/47.7°, separations 7.16°/7.15°; one positive real root 7170.8 km, powers 8, 6, 3, 0 only; true |r2| 7174.7 km; first-estimate position error 4.28 km, radius error 3.93 km; 19 passes, final position error 9 × 10⁻⁶ m, velocity error 8 × 10⁻⁸ m/s; ρ2 history 874.39 → 880.17 → 878.14 → 878.85 → … → 878.668 km = truth).
Conventions: the lecture follows the lesson: r_i = R_i + ρ_i L̂_i (Vallado Eq. 7-5 writes ρ L̂ + r_site), τ_i = t_i − t2, Δt_ij = t_i − t_j, ρ2 = A + μB/r2³ (Vallado d1 + d2 u, p. 441), elimination by dot products with L̂_j × L̂_k (Vallado: L⁻¹ by Cramer, Eq. 7-15; rows of L⁻¹ are these cross products over |L|, same ranges). Same as lessons/m08/L3_initial_od.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module eight, lesson three. On the first of January, eighteen oh one" | CONFIRMED | p.425 (image): Piazzi of Palermo discovered Ceres 1 Jan 1801, observed until 11 Feb "when the Sun obscured it", only about 9° of the orbit; Gauss announced it would reappear late 1801 to early 1802; on 7 Dec 1801 it was observed "very near to Gauss's prediction". Screen captions match | none (layout: see "Frame review", dashed arc invisible) |
| 2 | "To find the orbit, Gauss used just two angles at three times" | CONFIRMED | p.425: Gauss used right ascension and declination at three observation times to determine Ceres' orbit. The lecture does not claim the 1801 prediction used this method (Buhler caveat, p.425) | none |
| 3 | "This is Module eight, lesson three. Lesson two connected two positions" | CONFIRMED | p.766: with little known, the initial (nominal) orbit comes from Chap. 7; course map m08 L2 Lambert, L4 batch least squares (gnclab/content/m08.py) | none |
| 4 | "First, a short look back. Two helper functions, C and S" | CONFIRMED | p.62 Eq. (2-49) c2, c3 with hyperbolic forms for ψ < 0; p.94 Algorithm 8 r = f r0 + g v0; p.467 Lambert: two positions and time of flight. Thumbnails match | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "In lesson four, a batch fit matches an orbit to many measurements" | CONFIRMED | p.756: truncated Taylor series (linearised), initial nominal must be picked; lesson | none |
| 8 | "Here is a question for you. What happens if the start is far off?" | OK-uncited | question | none |
| 9 | "The iteration may diverge, or settle on a wrong answer" | CONFIRMED | p.756: if not near the global minimum the iteration "may diverge or ... converge on an incorrect value"; radius of convergence. Sketch descent recomputed: start −1.55 ends at the left (higher) valley, start 0.55 at the right one | none |
| 10 | "Initial orbit determination makes that first orbit" (key) | UNSUPPORTED (sentence 2) | p.766: IOD when little is known, from observational data: CONFIRMED. "Every method today uses two body motion" is heard as a general claim about all methods in use now; the sources (lesson "All methods here"; p.465 HG, p.439 Gauss f and g) cover only this lesson's methods | "Every method in this lesson uses two body motion." |
| 11 | "Say a radar gives you three positions of a satellite" | CONFIRMED | p.454: position-only data do not give all six elements (several depend on velocity); Gibbs uses three time-sequential vectors; p.460 Algorithm 54 output v2 | none |
| 12 | "Three positions on one orbit lie in one plane" | CONFIRMED | p.454 "geometrical", p.455 coplanar, p.459 "rests on geometry"; Algorithm 54 inputs r1, r2, r3 only (no times) | none |
| 13 | "From cross products of the three vectors, you build three helper vectors" | WRONG (spoken vs screen) | p.460: N and D are built from Z12, Z23, Z31 (cross products), but S = (r2 − r3)r1 + (r3 − r1)r2 + (r1 − r2)r3 has no cross product; the screen shows exactly that. Screen formulas N, D, S, v2 = √(μ/(ND))(D × r2/r2 + S) match Algorithm 54 | "From cross products and lengths of the three vectors, you build three helper vectors, N, D and S." |
| 14 | "Let's compute it. Take three positions, fifteen minutes apart" | OK-uncited | computed: 46.2°/45.6° → "about 46°"; 7.354 km/s; error 1e-12 m/s < 1e-9 | none |
| 15 | "Real data are noisy, so r one leaves the plane" | CONFIRMED | p.455: observations not perfect, define the coplanarity tolerance before solving; p.460 Eq. (7-27) α_cop, real data "may vary by as much as 2° or 3°" | none (layout: see "Frame review") |
| 16 | "Time for a quick check. You pass the same positions in reverse order" | OK-uncited | question | none |
| 17 | "You get the same speed, pointing backward" | OK-uncited | computed: reversed order gives N, D, S → −N, −D, −S, |N|, |D| unchanged, v2 → −v2 (1e-12) | none |
| 18 | "So keep the time order. Out of order, Gibbs gives a wrong answer" (key) | CONFIRMED | p.454: "Changing from a sequential order will give erroneous results" | none |
| 19 | "Now a single radar pass. It gives hundreds of observations" | CONFIRMED | p.461: a pass gives "hundreds of observations that are very close together", Gibbs answers "unreliable at best"; p.459: works "tolerably" to about 1°, "quickly degrades" below | none |
| 20 | "The Herrick Gibbs method also uses the times" | WRONG (spoiler, D4) | Narration CONFIRMED: p.461 times needed, p.462 Taylor series about t2, p.463 Eq. (7-28), p.465 r̈ = −μr/r³. But the screen shows r(t) = r2 + ṙ2(t − t2) + r̈2(t − t2)²/2 + … directly above r̈ = −μr/r³: one substitution gives the D4 target | Do not show the series with its second-order term. Use a text line "Taylor series of r(t) about t2" (or "r(t) = r2 + ṙ2 (t − t2) + …") and keep r̈ = −μ r/r³ |
| 21 | "The result is one weighted sum of the three positions" | CONFIRMED | p.466 Algorithm 55 (screen matches term by term, Δt_ij = t_i − t_j); with μ = 0 it is the three-point finite difference (lesson; algebra checked) | none |
| 22 | "Before I show it. Three degrees apart, how much do the mu terms matter?" | OK-uncited | question | none |
| 23 | "Let's compute it, with positions one minute apart, three degrees" | OK-uncited | computed: 3.0°, 3.09 m/s → "about three", "3.1 m/s"; 1.70 mm/s → "1.7 mm/s", "below two". Log bars: 3.1 m/s right of the 1 m/s tick, 1.7 mm/s right of the 1 mm/s tick: consistent | none |
| 24 | "So when do you use which? The book puts the crossover between one and five degrees" | UNSUPPORTED (sentence 3) | p.467: crossover 1°–5°, HG superior below 1°, Gibbs above 5°: CONFIRMED. p.462: "the closer ... the greater the impact of observational errors": CONFIRMED. But p.462 says 3° results "may be acceptable"; the narration "calls three degrees acceptable" and the label "3°: acceptable" drop the hedge | Narration: "it says three degrees may be acceptable, and seventy degrees erroneous." Label: "3°: may be acceptable" |
| 25 | "Close together, use Herrick Gibbs. Far apart, use Gibbs" (key) | CONFIRMED | p.467 (below 1° / above 5°); noise dependence: lesson, consistent with p.462 (observation errors) and p.459 (the 1° guide depends on computer and programming) | none |
| 26 | "Now an optical sensor. A telescope sees no range" | CONFIRMED | p.433: optical sensors take pictures, location compared to known stars, directions without range; p.434 topocentric right ascension and declination | none |
| 27 | "The two angles give a unit vector along the line of sight, L hat" | CONFIRMED | p.434 Eq. (7-4) (image): screen column matches | none |
| 28 | "The satellite sits somewhere along that line" | CONFIRMED | p.434 Eq. (7-5) with unknown slant range ρ; p.434 common inertial frame; p.442 site vectors in ECI; rotation of the site: lesson | none |
| 29 | "Time for a quick check. Every orbit needs six numbers" | OK-uncited | question; "six numbers" is p.433 (cited in #30) | none |
| 30 | "Three. Each sighting gives two angles" (key) | CONFIRMED | p.433 six independent quantities; p.435 three sets of angular measurements give the six; ranges unknown (p.434) | none |
| 31 | "Gauss starts from the plane" | CONFIRMED | p.439: "true starting point" is that the three vectors lie in one plane, Eq. (7-14); with c2 = −1, r2 = c1r1 + c3r3. Screen c1 r1 + c3 r3 construction computed in the plane (exact) | none |
| 32 | "The f and g coefficients of lesson two give those numbers" | CONFIRMED | p.439 (image): r_i = f_i r2 + g_i v2, c1 = g3/(f1g3 − f3g1), c3 = −g1/(f1g3 − f3g1) (screen matches); p.440: velocity unknown, so the series form is used | none |
| 33 | "Now write each position with its line of sight" | CONFIRMED | p.440: substitute Eq. (7-5) into (7-14); lesson step 3; L̂2 × L̂3 ⟂ L̂2, L̂3 removes ρ2, ρ3 (identity) | none |
| 34 | "The other two dot products work the same way" | CONFIRMED | lesson step 3 ("work this out on paper") | none |
| 35 | "For a first estimate, use short series for f and g" | CONFIRMED | p.440: series with u = μ/r2³; p.441: ρ2 = d1 + d2u (= A + μB/r2³ of the lesson); D4 pointer | none (optional: "Their only unknown is the radius, r two", since the series also depend on the known times) |
| 36 | "Close the loop with the geometry of the station" | CONFIRMED | p.435 Eq. (7-6) (screen squared form matches); p.441 Eq. (7-16): powers 8, 6, 3, 0 (recomputed: only these coefficients non-zero) | none |
| 37 | "Let's compute it, for one station that sees a satellite three times" | OK-uncited | computed: one positive real root 7170.8 km → "7 171 km"; series and geometry curves cross there | none (layout: r2 axis has no unit) |
| 38 | "Here there is one positive root" | CONFIRMED | p.441: "difficulty of choosing between each positive, real root"; p.438 (Laplace, same techniques) "can be very difficult"; lesson: grader avoids the case | none |
| 39 | "Before I show it. How far off is this first estimate?" | OK-uncited | question | none |
| 40 | "About four kilometers, because the series are only approximate" | WRONG (screen equates unlike quantities) | Narration correct (position error 4.28 km). But the screen shows "r2 ≈ 7 171 km", "true: 7 175 km", "off by 4.3 km": 7 175 − 7 171 = 4, not 4.3. The 4.3 km is the error of the position vector; the radius is off by 3.9 km (computed) | Label it "position off by 4.3 km" and "true radius: 7 175 km", or show "radius off by 3.9 km" |
| 41 | "So refine. Use exact f and g, from the current state" | CONFIRMED | p.441: Prussing and Conway, f and g functions instead of the series on the iterations; p.442: repeat until the slant ranges converge; lesson step 7. Computed: 19 passes (own code also 19), error < 1 mm, ρ2 swings in (880.17, 878.14, 878.85 …) | none (optional: the plot shows passes 0–12 of 19; say so or extend the axis) |
| 42 | "According to the book, Gauss works best below about sixty degrees" (key) | CONFIRMED | p.439: Long et al. suggest best below about 60°, "remarkably well" at 10° or less; p.442: "seldom finds an exact answer", best used with differential correction (Chap. 10 = lesson 4) | none |
| 43 | "Here are the five ideas" (recap, key) | CONFIRMED | repeats #9, #12, #20/#25, #26/#28, #36/#41; pages as above. Thumbnails match their captions | none (layout: caption touches the Earth disc) |
| 44 | "Next, open the lesson notebook. Write the four functions" | OK-uncited | lesson "Do it": radec_to_los, gibbs, herrick_gibbs, gauss_angles; crossover experiment; D4 | none |

## Counts (44 blocks)

- CONFIRMED: 27 (1, 2, 3, 4, 7, 9, 11, 12, 15, 18, 19, 21, 25, 26, 27, 28, 30, 31, 32, 33, 34, 35, 36, 38, 41, 42, 43)
- WRONG: 3 (#13 "From cross products ... N, D and S" while S has none; #20 Taylor series on screen gives the D4 target in one step; #40 "true 7 175 km" vs root 7 171 km with "off by 4.3 km")
- UNSUPPORTED: 2 (#10 "Every method today"; #24 "calls three degrees acceptable" for "may be acceptable")
- OK-uncited: 12 (5, 6, 8, 14, 16, 17, 22, 23, 29, 37, 39, 44)

Total 27 + 3 + 2 + 12 = 44.

## On-screen formulas and numbers

Correct: Gibbs N, D, S and v2 (Algorithm 54, p. 460); r(t) Taylor form and r̈ = −μr/r³ (p. 462, p. 465; but see #20); Herrick–Gibbs v2 (Algorithm 55, p. 466); L̂ = [cos δ cos α, cos δ sin α, sin δ]ᵀ (Eq. 7-4); r_i = R_i + ρ_i L̂_i (Eq. 7-5); r2 = c1r1 + c3r3, c1 = g3/(f1g3 − f3g1), c3 = −g1/(f1g3 − f3g1) (p. 439); c1r1 − r2 + c3r3 = 0; ρ2 = A + μB/r2³ (p. 441 form); r2² = ρ2² + 2ρ2(L̂2·R2) + R2² (Eq. 7-6); r2⁸ + k6r2⁶ + k3r2³ + k0 = 0 (Eq. 7-16). Numbers: 9°; 46°; 7.354 km/s; < 10⁻⁹ m/s; 2–3°; 3° / 1 min; 3.1 m/s; 1.7 mm/s; 1°, 5°, 70°; 3 × (α, δ) = 6; 2 min apart; 7 171 km; 7 175 km; 4.3 km; 19 passes < 1 mm; 60°, 10°. Only issue: #40 (radius versus position error). Spacing axis and log bar axis place every value on the correct side of its tick.

## Examiner rule (drills m08.iod-angles, m08.gibbs; derivation D4)

One spoiler: #20 shows the second-order Taylor series of r(t) next to r̈ = −μr/r³ (about 206–216 s); substituting one into the other gives D4 (f to τ²). Required change in the table. Otherwise clean: no f or g series spoken or shown (only "the series for f is your derivation, D four"); no g to third order (drill m08.iod-angles); Eq. 7-4 shown at the lesson's level, no numeric angle-to-vector conversion; no coplanarity formula or angle (drill m08.gibbs); no c1/c3 series, A, B or polynomial coefficients; the elimination algebra left to the learner; the crossover experiment and the check-yourself answers not given.

## Frame review (frame at the end of every block, contact sheets; full-size crops)

- 0–30 s (#1–#2): the dashed grey "hidden by the Sun" arc is drawn over the solid grey orbit circle and cannot be seen; nothing on screen changes for "Then the Sun obscured it". Remove the solid circle under that arc or use another colour.
- 157–169 s (#15): coplanarity sketch: the r3 label sits on the green plane edge; the r2 label touches the edge; r1's dashed shadow line lies under the r2 arrow and is hidden.
- 245–269 s (#24–#25): the "1°" and "5°" tick labels touch the bottom of the crossover band.
- 270–286 s (#26–#27): the δ label sits on the grey horizontal axis arrow.
- 287–317 s (#28–#30): the curved "turns with the Earth" arrow crosses two of the dashed lines of sight and touches the station dots.
- 382–414 s (#37–#40): the r2 axis has no unit (y axis says km).
- 425–431 s (#41): the "truth" label touches the last dot; the pass-0 dot sits on the y axis.
- 459–468 s (#43): recap thumbnail 4: the caption "R + ρL̂" overlaps the Earth disc.
- No clipped curves, no text below the size limits, no off-frame content. Long silences are only the five intended pauses (2.7, 3.7, 2.7, 4.2, 2.7 s).

## Listen check (faster-whisper small.en, every block cut from the mp4)

All technical terms heard right (Ceres, Palermo, obscured, right ascension, declination, Herrick-Gibbs, Taylor, finite difference, tolerably, erroneous, slant range, rho → "row", perpendicular, polynomial, differential correction), except:
- "Gauss" heard "Goss" in #1, #2, #42 (already reported by the author; respelling review needed).
- "least squares" heard "Lease squares" in #3 (new): ask for a PHONON_RESPELL check of "least" or say "batch least squares fit" differently.

## Claims table

36 rows for 31 cited blocks plus computed rows: consistent. Row 17 and the lesson say Vallado "calls 3 deg spacing acceptable"; p. 462 says "may be acceptable" (fix with #24; the lesson has the same wording). The "Computed on screen" list gives the far start as x = −1.75; the code uses −1.55. Row 10 should note that S has no cross product (#13).

## Optional points

- #35: "Their only unknown is the radius, r two."
- #41: the ρ2 plot shows 12 of the 19 passes.
- Chapter 3: noise-free Gibbs at 3° is exact to 3 × 10⁻¹⁰ m/s (computed), better than Herrick–Gibbs (1.7 mm/s). The lecture does not compare them at 3°; keep it that way, or say that the crossover needs noise.
