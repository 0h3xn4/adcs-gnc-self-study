# m08.L1 — Impulsive manoeuvres and delta-v budgets: claims table

Lecture source: `lectures/m08/L1_impulsive_manoeuvres.py` (five ideas, each with a prediction
pause or a quick check; recap as a picture montage; layout, helpers and colours from the approved
M01, M04 and M05 lectures).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., 2013.
**FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., public version of 24 Jul 2020
(downloaded from www.cds.caltech.edu/~murray/books/AM08/pdf/fbs-public_24Jul2020.pdf, linked from
fbswiki.org). **Lee et al. 2010** = T. Lee, M. Leok, N. H. McClamroch, "Control of Complex Maneuvers
for a Quadrotor UAV using Geometric Methods on SE(3)", arXiv:1003.2005. Pages are printed page
numbers. "Page image" means that I read the passage or equation from a rendered image of the page,
not from the text layer. Page images read in this session: Vallado pp. 27, 318, 320, 321, 323, 329,
330, 342, 343, 350, 352, 373; Lee et al. p. 2. Text layer read: Vallado pp. 318–330, 341–343,
350–354, 373, 388, 499, 851; FBS pp. 1-16–1-17, 12-27–12-29.

**Conventions.** The lecture follows the lesson: SI units, μ = 3.986004418·10¹⁴ m³/s²,
g₀ = 9.80665 m/s², pure two-body Earth, ECI frame. Vallado writes the ideal rocket equation as
Δv = g I_sp ln(m_init / (m_init − m_prop)) (p. 373, unnumbered); the lesson and the lecture write
m₀ for m_init and m_f = m₀ − m_prop for the final mass (the lecture does not show m_prop).
Vallado's v_initial, v_final, v_trans are the lecture's v_c1, v_c2 and the transfer speeds.

**Examiner rule** (gnclab/content/m08.py, lesson m08 L1). The lecture does not show or say the first
Hohmann burn in symbols (derivation D1); it does not show Vallado's Eq. (6-5), which contains it
(the Hohmann curve is computed from vis-viva in the scene code). It does not show the
propellant-mass form of the rocket equation (lesson: "invert the equation yourself"; drill on
propellant mass); the propellant curve is computed and shown as numbers. It does not name the cross
product that gives the circular direction (lesson: "think about which cross product"). It does not
use the lesson's "Do it" case (400 km LEO to GEO with 28.5°, "write down the saving before you
compute it") or the drill shapes (GTO apogee to GEO combined burn; Hohmann to the listed altitudes):
the worked examples are fixed and different (7000 km → 21000 km radius; 10° at the top; Isp 300 s,
1000 kg dry; R = 20 with r_b = 60 r₁). It names D1, the notebook and `gnclab check m08.L1`.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | The Gemini 3 crew (on screen: 23 March 1965) flew the first actual manoeuvre of a crewed spacecraft; historically manoeuvres are treated as instantaneous changes in velocity (impulsive). | Vallado §6.1, p. 318 | page image |
| 2 | Recap of M07 L5: inner loop fast relative to the outer loop (FBS design: inner bandwidth 10× the outer); the thrust/moment of a quadrotor is a linear (invertible) map of the four rotor thrusts; the course allocator gives up yaw first. | FBS §12.6, pp. 12-27–12-28 (Example 12.9); Lee et al. 2010, §II, p. 2, Eq. (1); lesson m07 L5 "Allocation with limits" (course design) | text (FBS); page image (Lee); lesson text |
| 3 | Real burns take a finite time and may last several minutes; impulsive is valid as long as the burn is a "small" fraction of the orbital period; same position before and after the burn. | Vallado §6.1, p. 318; §7.7, p. 499 (assumption 2); §6.3, p. 321 (same position before and after) | page image (p. 318, 321); text (p. 499) |
| 4 | Ideal rocket equation Δv = I_sp g₀ ln(m₀/m_f); I_sp g₀ is the (effective) exhaust velocity. | Vallado §6.7.1, p. 373 (unnumbered); Example 6-13, p. 388 ("The exhaust velocity is gIsp") | page image (p. 373); text (p. 388) |
| 4a | Plain: each extra km/s multiplies the start mass by the same factor (×1.40 at I_sp = 300 s, computed); the last km/s are the most expensive. | Vallado §6.7.1, p. 373 (exponential form of the rocket equation); computed | page image; numeric (asserted) |
| 5 | Key: because of the log, propellant grows exponentially with Δv (for a fixed dry mass). | Vallado §6.7.1, p. 373; computed curve | page image; numeric |
| 6 | Vis-viva v² = μ(2/r − 1/a); circle a = r, v_c = √(μ/r). | Vallado §1.3.3, p. 27, Eq. (1-22); §6.3, p. 320 (v_circle) | page images |
| 6a | Plain: close in fast, far out slow; at the same radius a larger a gives a higher speed; "with a little geometry, that is all a transfer needs" (lesson: speed formulas plus geometry; Eq. 6-3). | Vallado §1.3.3, p. 27, Eq. (1-22) (read off the formula) | page image |
| 7 | Hohmann: two tangential burns, transfer ellipse touching both circles, burn 1 along the velocity at the inner circle, half an ellipse, burn 2 at the outer circle. | Vallado §6.3.1, pp. 322–323, Fig. 6-4; §6.3, p. 320, Eq. (6-1) (tangential, parallel vectors) | page images |
| 8 | a_t = (r₁ + r₂)/2; transfer time half the period, π√(a_t³/μ). | Vallado §6.3.1, p. 323, Eq. (6-3) | page image |
| 9 | Key: Hohmann is the two-impulse minimum-Δv manoeuvre between coplanar circles. | Vallado §6.3.1, p. 322 (minimum change in velocity with two tangential burns); Fig. 6-4 caption, p. 323 | page images |
| 10 | Bi-elliptic: out to r_b beyond the final radius, second burn at r_b, third burn onto the final circle (slow down, negative Δv); three burns. | Vallado §6.3.1, pp. 323–324, Fig. 6-5; Algorithm 37, p. 326; Example 6-2, p. 328 (final burn negative) | page image (p. 323); text (pp. 324, 326, 328) |
| 11 | Comparison scaled by the initial circular speed against R = r₂/r₁; bi-elliptic limit with r_b → ∞; crossing at R = 11.94; Hohmann maximum at R = 15.58. | Vallado §6.3.2, pp. 328–330, Eqs. (6-4), (6-6), (6-7), (6-8), Fig. 6-6 | page images; numeric (root and maximum computed and asserted against 11.93876 and 15.58176) |
| 12 | Key: below 11.94 Hohmann is better; above 15.58 bi-elliptic can be better but may need a very large intermediate orbit (narration uses this wording). | Vallado §6.3.2, p. 330 (conclusions 1 and 3) | page image |
| 13 | The bi-elliptic transfer costs time (very large intermediate orbit increases the transfer time); transfer times are sums of half-periods. | Vallado §6.3.2, p. 330; §6.3.1, p. 323, Eq. (6-3); Algorithm 37, p. 326 | page images; numeric example computed |
| 14 | A burn changes the velocity vector; two sides and the included angle give the third side by the law of cosines. | Vallado §6.3, p. 321, Eq. (6-2); §6.5.1, p. 352, Eq. (6-31) | page images |
| 15 | Pure inclination change at constant speed: isosceles triangle, Δv = 2v sin(Δi/2) on a circular orbit (Eq. 6-19 with φ_fpa = 0). | Vallado §6.4.2, p. 343, Eq. (6-19) | page image |
| 15a | Quick check: a 60° pure inclination change on a circular orbit costs the whole orbital speed (equilateral triangle); plane changes are expensive. | Vallado §6.4.2, p. 343 ("if Δi = 60°, Δv_i only = v_initial"; "plane changes are expensive") | page image; numeric (2 sin 30° = 1 asserted) |
| 16 | The smaller the speed, the less Δv to change planes; an inclination-only change must be at a node (equator crossing), the only two points common to the old and the new orbit. | Vallado §6.4.2, p. 343 (smaller v_initial); p. 342, Fig. 6-10 | page images |
| 17 | Combining the plane change with the size change in one manoeuvre reduces the total Δv; the combined burn uses the law of cosines with the inclination change as the angle. | Vallado §6.5, p. 350; §6.5.1, p. 352, Eq. (6-31) | page images; numeric |
| 18 | Key: turn the plane where the speed is low, in the same burn as a speed change. | Vallado §6.4.2, p. 343; §6.5, p. 350 | page images |
| 19 | Selecting a motor needs only the size of Δv, but using it needs a direction; a tangential burn has Δv parallel to the velocity. | Vallado §6.3, p. 320 (text after Eq. 6-1; Eq. 6-1) | page image |
| 20 | Circularise at any point: target velocity of size √(μ/r), in the plane, perpendicular to r, same sense; Δv = v_target − v (vector relation of Eq. 6-2). | Vallado §6.3, p. 320 (v_circle); p. 321, Eq. (6-2) (Δv vector = v_final − v_trans); lesson m08 L1 "Burns as vectors" (method) | page images; numeric (asserted ⊥ r, same sense) |
| 20a | Plain: this circularising burn is not along the velocity; it also removes the radial motion. | Vallado §6.3, p. 321, Eq. (6-2) (vector relation); computed (radial part of Δv = −radial part of v, asserted) | page image; numeric |
| 21 | A mission can (may) be designed with a fuel budget to do its task and keep the orbit for the design lifetime; in this course each manoeuvre has a nominal value plus a margin (Monte Carlo in lesson 5). | Vallado §11.2, p. 851; lesson m08 L1 "Delta-v budgets" (course method) | text; lesson text |
| 22 | Key: add Δv first and convert to mass once (mass ratios multiply). | Vallado §6.7.1, p. 373 (rocket equation); product of exponentials computed | page image; numeric (asserted) |
| 23 | Recap ("A short burn is an instant kick"; "three burns can win, but they take much longer" = p. 330 "significantly increasing the transfer time"; one key block, merged to avoid a pause between recap blocks): rows 5, 9, 12 (now said with 15.58, the limit above which the source says three burns can win), 18, 22. | as those rows | as those rows |

Uncited blocks: the course map, the goals, the plan, the questions to the viewer, the computed
examples ("let's compute"), the cross-product question (an exercise), and the pointer to the
notebook.

## Computed on screen (no citation needed)

- Factor per km/s: e^{1000/2942} = 1.40 (asserted).
- Rocket equation, I_sp = 300 s, dry mass 1000 kg: v_e = 2942 m/s; propellant 405 kg (1 km/s),
  974 kg (2 km/s), 2895 kg (4 km/s); the curve from 0 to 4.1 km/s (asserted; Δv recovered from
  the rocket equation).
- Hohmann 7000 km → 21000 km radius: v_c1 = 7.546, v_p = 9.242, v_a = 3.081, v_c2 = 4.357 km/s (screen
  shows three decimals so the subtractions add up: 9.242 − 7.546 = 1.696, 4.357 − 3.081 = 1.276, total 2.972);
  Δv₁ = 1.70, Δv₂ = 1.28, total 2.97 km/s; t = 2.3 h (asserted; v_p r₁ = v_a r₂ checked).
- Speed arrows of the vis-viva sketch (periapsis and apoapsis lengths from vis-viva).
- Δv/v_c1 against R for Hohmann and for the bi-elliptic limit (vis-viva in canonical units;
  the limit is checked against Algorithm 37 with r_b = 10¹²); crossing 11.94 (brentq), peak 15.58
  (bounded maximum); quick check R = 10: Hohmann lower (asserted).
- Example R = 20, r_b = 60 r₁: Δv 0.535 → 0.521 v_c1 (saving 0.014 v_c1, under 3 %); time
  17 → 211 periods of the start circle (about 12×) (asserted).
- 1° at 7.7 km/s ≈ 134 m/s (lesson value; asserted).
- 60° on a circle: Δv = 2v sin 30° = v (asserted); triangle drawn with the true 60°.
- 10° plane change on the circles of the example: 1.32 km/s at 7000 km, 0.76 km/s at 21000 km.
- Combined at the top: separate 1.28 + 0.76 = 2.04 km/s, combined 1.43 km/s (law of cosines =
  norm of the vector difference, asserted). The angle in the triangle is drawn 4× larger (caption).
- Circularise example at true anomaly 70° of the transfer ellipse: v, v_target ⊥ r, Δv drawn from a copy of
  the point above the orbit (dashed link; dashed line ∥ r for the right angle); Earth drawn smaller in this sketch;
  (vectors computed; no number shown).
- Budget: mass ratios 1.780 × 1.543 ≈ 2.746 = ratio of the total (asserted; no formula shown: the exp form is the inverted rocket equation, left to the learner).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| `Δv = I_sp g₀ ln(m₀/m_f)` | Vallado p. 373 (m_init/(m_init − m_prop)); lesson form |
| `v_e = I_sp g₀` | Vallado p. 388, Example 6-13 (text) |
| `v² = μ(2/r − 1/a)` | Vallado p. 27, Eq. (1-22) |
| `a = r: v_c = √(μ/r)` | Vallado p. 320 (v_circle) |
| `a_t = (r₁ + r₂)/2`, `t = π√(a_t³/μ)` | Vallado p. 323, Eq. (6-3) |
| `Δv₁ = 9.242 − 7.546 = 1.696`, `Δv₂ = 4.357 − 3.081 = 1.276`, `total 2.972` | Algorithm 36, p. 325 (Δv_a = v_trans_a − v_initial, Δv_b = v_final − v_trans_b); values computed |
| `R = r₂/r₁`, `Δv / v_c1`, 11.94, 15.58 | Vallado p. 329, Eqs. (6-4), (6-6), (6-8); p. 330 |
| `Δv = √(v₁² + v₂² − 2v₁v₂ cos Δθ)` | Vallado p. 321, Eq. (6-2); p. 352, Eq. (6-31) |
| `Δv = 2v sin(Δi/2)` (circular orbit) | Vallado p. 343, Eq. (6-19) with φ_fpa = 0 |
| `Δi = 60°: Δv = v` | Vallado p. 343 (text after Eq. 6-19) |
| `each km/s: × 1.40` | computed from p. 373 |
| `size √(μ/r)`, `Δv = v_target − v` | Vallado p. 320 (v_circle); p. 321, Eq. (6-2), vector line |
| `1.780 × 1.543 ≈ 2.746`, "ratio of the total" | computed from p. 373 |
| recap `(T, τ) → T₁…T₄` | Lee et al. p. 2, Eq. (1) (thrust and moment from the four rotor thrusts) |

## Lesson text versus book

Checked `lessons/m08/L1_impulsive_manoeuvres.md` against the pages above. Notation agrees
(rocket equation, vis-viva, Eq. 6-3, Eq. 6-19, critical ratios). Remarks for the course owner:

- Lesson (fixed 2026-12-15, source audit): it now compares like for like. Vallado's Example 6-2
  (1.03 → 60 ER through r_b = 80 ER, pp. 326–328) takes about 594 h; a Hohmann transfer between
  the same two orbits takes about 119 h (Eq. 6-3; recomputed: 118.7 h, Δv 3.97 km/s). An earlier
  lesson version compared Example 6-2 with the Hohmann of Example 6-1 (to 6.61 ER, GEO), which has
  a different target. The lecture uses its own computed example with the same target (R = 20,
  r_b = 60 r₁), so it needed no change.
- Lesson: "Vallado's optimum (Table 6-3) puts only a few percent of the plane change into the
  first burn". The caption of Table 6-3 (p. 354) says "about 5% to 10%", and the table rows give
  9.2 %, 11.6 % and 6.1 %. The 28.5° row of the table goes to 26 558 km, not to GEO. Not used in
  the lecture.
- Lesson "Vis-viva" cites "§1.3.3, Eq. 1-22": Eq. (1-22) is on p. 27, at the end of §1.3.3
  (the text-layer section map labels the page 1.3.4 because §1.3.4 starts below it). Fine.
- The "Go deeper" section of the lesson has a broken first bullet ("  (orbital manoeuvres).");
  a source name seems to be missing.

## Left out (no source read, or a spoiler)

- Eq. (6-5) and any symbolic first burn (D1); the propellant-mass inversion; the cross product.
- The 11.94 < R < 15.58 test of Escobal (Vallado only names it, p. 330).
- Table 6-3 numbers and the minimum-inclination split (Algorithm 42): not needed for the ideas.
- g₀'s source (U.S. Standard Atmosphere 1976): g₀ is used only in the scene code, not shown.

## Narration changes for the voice (Phonon, Preston)

- Narration uses "maneuver" (US spelling, as Whisper writes it); on-screen text keeps the
  course's "manoeuvre".
- "I s p" is never spoken (two spaced capitals would be read as a matrix symbol): the narration
  says "specific impulse".
- Gemini date: the year in words was heard as digits by the checker; the narration names Gemini 3
  only, the date stays on screen.
- "inner rate loop" → "fast rate loop" ("inner" was heard "inter"); "the first Hohmann burn" →
  "the first burn of our transfer" (heard "home and" / "holman" in that block); "Write burn one" →
  "Put burn one into symbols" ("write"/"right"); "So think in vectors" → "So work with vectors"
  (style rule on "think").
- Recap: the two recap blocks were merged (1.4 s padding between two key-tone blocks).
- The quick-check answers (R = 10 dots; 60° triangle) now appear at the start of the key block that
  answers them, so the only long silences are the intended think pauses.

## Audio check results (final render, after verification v1)

Final render: 8.1 min (483 s), 39 say blocks, 1316 words, 26 cited blocks, 0 visual findings,
0 style warnings. Long silences: the five intended think pauses (2.7–2.8 s predictions; 4.2 s quick
checks) and two tone-padding gaps at chapter changes (1.2 s at 7:03, 1.4 s at 7:30); the 1.3 s gap at
2:01 is gone. PHONON_RESPELL now has Hohmann → "Hoe-man" and bi-elliptic → "by-ee-liptic".

Listen check (each Hohmann / bi-elliptic block cut from the mp4, faster-whisper small.en, word
timestamps): Hohmann heard "Ho-Man"/"Homan" in all 6 blocks (correct pronunciation, spelling
variant only); bi-elliptic heard "bi-elyptic"/"bi-eliptic" in 4 blocks and "buy elliptic" in the goals
block (the intended "bye-elliptic" sound). Remaining audit items are recogniser ambiguities: number
words as digits ("1,000", "7000"), "kilometers" → "km", and "far point" → "bar point" once (4:28;
heard correctly in 3:59). The two CUT-END flags (1:36, 4:28) are not cuts: both clips transcribe to
their last word.

## Changes after the independent claim check (verification v1)

- #18: screen shows three decimals (9.242 − 7.546 = 1.696; 4.357 − 3.081 = 1.276; total 2.972), asserted.
- #38: the caption "= exp((Δv₁+Δv₂)/v_e)" is removed (it showed the inverted rocket equation, a drill
  step); screen "1.780 × 1.543 ≈ 2.746", "ratio of the total"; "exactly" dropped from the narration.
- #13: "With a little geometry, that is all a transfer needs." #37: "A mission can be designed with a
  fuel budget…". #39: "A short burn is an instant kick…".
- Layout: burn-2 arrow at the top now continues the v arrow (0.3 units per km/s), label "2" on the
  free side; plot vmin 0.47 (curves clear of the x-axis, also in the recap thumbnail); "r" label off the
  (smaller) Earth disc; v and v_target drawn from a copy of the point above the orbit; recap thumbnail 1
  raised; "Δv ∥ v" arrow longer; node sketch labelled "grey: equator plane"; #6 cite adds §6.3, p. 321.
- Audio: the plain block and the key block at 2:01 are merged into one plain block (no 1.3 s gap).
- Conductor check: "very large far point" → "very large intermediate orbit" (p. 330 wording; "far
  point" was heard "bar point"); recap "at a price in time" → "but they take much longer" (heard
  "at a price and time").

