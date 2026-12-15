# Verification v1: m08.L4 "Batch least-squares orbit determination"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m08/L4_batch_od.py (46 `say` blocks incl. `key_after`; 32 cited, 14 uncited). Render checked: scratchpad lectures_v4/m08/L4.mp4 (511.3 s, rendered after the last edit of the .py).
Claims table lectures/m08/L4_batch_od.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 260 (Algorithm 26), 339 (Eq. 6-14), 757 (Eqs. 10-13, 10-14), 763 (Eq. 10-16), 768 (Eq. 10-18), 779 (Eqs. 10-22 to 10-26), 780 (Eq. 10-27), 805 (Eq. 10-41); CMW (AAS 26-795, NTRS 20260005716) p. 4 (Eqs. 8–11); Chen 2018 (arXiv:1807.08855) p. 2 (Eqs. 16–19); Chen 2023 (arXiv:2306.07225) p. 6 (Eqs. 7–11). Text layer: Vallado pp. 246, 454, 462, 734, 756, 762, 769–772, 825, 827, 828.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad m08l4v/chk.py, own code: own two-body and 42-equation integration with G typed element by element, own site model, own range/range-rate model, own H̃ by central differences, own normal equations and batch loop; same scenario and RNG seeds as the lecture): 6 passes / 75 times; pass 3 = 7.0 min, range 594–1635 km, range rate −6.5…+6.4 km/s, sign change at the range minimum; period 94.6 min; nudge gap 1.888 km (nonlinear) vs 1.888 km (Φδx0), largest difference 2.7 cm; det Φ = 0.99999999999772; ΦᵀJΦ − J = 2e-9; position σ for 1…6 passes: (see #30), 110.7, 56.8, 27.7, 11.3, 10.05 m; guess 2.69 km / 2.69 m/s; RMS 12131, 2408, 2033, 34.0, 2.08, 0.99, 0.99; 5× start diverges (5.7e4, 5.1e5, 3.4e7, 4.6e10); σx,y,z = 3.92, 4.87, 7.87 m, total 10.05 m; max |residual/σ| 2.75; 3× noise rms 3.00; NEES mean 6.018 (1000 runs); √(270² + 201² + 328²) = 470.0; 75 × 2 = 150.
Conventions: the lecture uses the lesson's symbols (A for Vallado's F, H̃ for Vallado's H, H_k = H̃_kΦ for Vallado's A = HΦ, Λ = Σ HᵀWH for AᵀWA, rms with 1/(2m) = Eq. 10-18 with n_meas = 2). Same as lessons/m08/L4_batch_od.md; no lesson–book disagreement found.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module eight, lesson four. In January nineteen ninety five, a station in Hawaii" | UNSUPPORTED ("ten of those measurements", label "10 measurements") | p.769/770: Example 10-4, GEOS-III from Kaena Point, Hawaii, 29 Jan 1995, "using the first ten observations"; p.771: total 1σ 470 m (recomputed 470.0). But each observation has range, azimuth and elevation (Table 10-2; W is 3 × 3, p.771), so the ten observations are 30 measurements. The lecture later counts each scalar as one measurement ("75 × 2 = 150 measurements"), so "10 measurements" is inconsistent with its own usage | Narration: "The book fits just ten of those observations." Label: "10 observations" (optional: "(range, az, el)") |
| 2 | "In the actual experiment, one station took thirty to fifty observations per pass" | UNSUPPORTED (sentence 3) | p.772: Phillips Laboratory, 30–50 observations per pass from a single station, about 10 m: CONFIRMED. But the book says the main differences between the simple and the actual result come from "precise propagation formulas" in the differential correction and the quantity of data. "More data, fitted together, gives a better orbit" gives the whole gain to the data | "More data, and a more precise force model, gave the better orbit." |
| 3 | "This is Module eight, lesson four. Lesson three gave you a first orbit" | CONFIRMED | p.756 item 4: an initial nominal near the minimum is needed; course map m08 L3 IOD, L5 relative motion (gnclab/content/m08.py) | none |
| 4 | "First, a short look back. Gibbs finds the middle velocity" | CONFIRMED | p.454: Gibbs solution is geometrical, Algorithm 54 output v2; p.462: Taylor series about the middle time t2 with the times; p.434 unknown slant ranges, §7.3.2 Gauss. Thumbnails match | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Batch means all the data at once" | CONFIRMED | p.734: least squares processes groups of data, "batch least squares", Kalman filtering "more sequential in nature"; lesson; m05 = Kalman filter (gnclab/content/m05.py). Time line: six computed passes in 12 h (recomputed) | none (layout: see "Frame review") |
| 8 | "A ground station turns with the Earth, and it tracks the satellite" | CONFIRMED | p.260 Algorithm 26 (image): ρ_ECI = r_ECI − r_SiteECI; screen ρ = r − R | none |
| 9 | "The station measures two numbers. The range is the length of rho" | CONFIRMED | p.260 (image): ρ = |ρ|, ρ̇_vec = v_ECI − v_SiteECI, ρ̇ = ρ·ρ̇_vec/ρ; p.339 Eq. (6-14) (image): v = ω⊕ × r_site. Screen formulas match | none |
| 10 | "A real system also models signal delays in the atmosphere" | CONFIRMED | p.246: signal delay increases range uncertainty, ionosphere delays signals; p.827: site location error; p.828: sensor biases; lesson ignores them | none |
| 11 | "Let's compute one pass, for a satellite five hundred kilometers up" | OK-uncited | computed: pass 3 lasts 7.0 min (30 s samples above 10°), range falls to 594 km and rises again; curves inside 0–2000 km and ±7 km/s axes | none |
| 12 | "Time for a quick check. Where is the range rate zero?" | OK-uncited | question | none |
| 13 | "At closest approach. There the range stops falling" | CONFIRMED | p.260: ρ̇ is the rate of ρ; computed: ρ̇ changes sign at the sampled range minimum (3.7 min). Circles at the minimum and the zero crossing line up | none |
| 14 | "Range says how far. Range rate says how fast" (key) | OK-uncited | restates #9/#13 | none |
| 15 | "Your first orbit at epoch is a little off" | CONFIRMED | p.779 (image): Y = X + δx (Eq. 10-23), δx = Φ(t, t0)δx0 (Eq. 10-26), "error state transition matrix". Screen matches | none |
| 16 | "In plain words, this matrix is a table of sensitivities" | CONFIRMED | p.779: Φ "represents the partial derivatives of the state at time t with respect to the state at t_o"; 6 × 6 grid ∂x(t)/∂x0 | none |
| 17 | "Phi obeys a simple rule. Its rate is A times Phi" | CONFIRMED | p.780 Eq. (10-27) (image) Φ̇ = FΦ, Φ(t0, t0) = I; p.779 Eq. (10-25) F = Jacobian of the state rates (A in the lesson). Screen matches | none |
| 18 | "For two body motion, A has a simple block shape" | CONFIRMED | p.805 Eq. (10-41) (image): upper-right I, lower-left acceleration partials, zeros elsewhere; lesson: G = gravity gradient, D5. No element of G shown | none |
| 19 | "Here is the trap. The matrix A depends on the reference orbit itself" | CONFIRMED | p.780: Φ "often obtained by numerically integrating Eq. (10-27) along with the equations of motion"; lesson: 42 ODEs together because A depends on the state. 6 + 36 = 42 | none |
| 20 | "Let's test it. Nudge the start one hundred meters outward" | OK-uncited | question; radial nudge (code) | none |
| 21 | "Let's compute it. The dots are two full nonlinear runs" | OK-uncited | computed: 1.888 km both ways → "about 1.9", "1.89 km"; difference 2.7 cm → "a few centimeters"; x axis 0–95 min (period 94.6 min) | none |
| 22 | "Time for a quick check. What is the determinant of Phi" | OK-uncited | question | none |
| 23 | "The answer is one, to ten decimal places" (key) | CONFIRMED | CMW p.4 (image): Eq. (9) MᵀJM = J, det M = 1; Eqs. (10)–(11) Hamiltonian flow is symplectic; lesson: two-body motion in [r, v] per unit mass is one. Computed det = 0.99999999999772 → 1.0000000000 at 10 decimals | none |
| 24 | "Now link each measurement to the epoch. The model h predicts" | CONFIRMED | lesson: H̃ = ∂h/∂x, 2 × 6, D6; p.762–763 observation partials. No element of H̃ shown | none |
| 25 | "Chain the two. H k is H tilde k, times Phi" | CONFIRMED | p.763 Eq. (10-16) (image) A = HΦ; p.762: partials relate observations at many times to a state at one epoch | none |
| 26 | "Stack the residuals, y k, the measured minus the predicted values" | CONFIRMED | p.757 Eq. (10-14) (image) δx̂ = (AᵀWA)⁻¹AᵀWb̃; p.771 weights 1/σ²; lesson Λ form. Screen matches | none |
| 27 | "Lambda is the information matrix" | CONFIRMED | lesson ("information matrix", sum over k); 75 × 2 = 150 (computed) | none |
| 28 | "Here is a question for you. Does Lambda depend on the measured values?" | OK-uncited | question | none |
| 29 | "No. It holds only partials and weights" | CONFIRMED | p.757 (image): (AᵀWA)⁻¹ "is not dependent on actual data"; covariance analysis in mission planning to evaluate amount and distribution of data. Computed: Λ identical from noisy and noise-free data | none |
| 30 | "With one pass, the position is not determined at all" (key) | WRONG (on-screen number) | Narration: computed 110.7 m → "about one hundred ten", 10.05 m → "about ten": correct. But the label "≈ 47,000 km" for one pass is not a computed result: one-pass Λ has condition number 1.1 × 10¹⁹ (> 1/ε of double precision), so its inverse is round-off; my independent code gets a negative trace (no real σ) for the same case. The code's assert only pins its own round-off | Replace "≈ 47,000 km" with "not determined (Λ singular)" (or "> 1000 m"); drop the assert on 47. Keep the clipped red bar |
| 31 | "The problem is not linear, so you iterate" | CONFIRMED | p.756: steps 1–7, "this process is termed differential correction"; Algorithm 67 (pp. 768–769). Loop boxes match the spoken order | none |
| 32 | "In plain words, each loop asks one question" | OK-uncited | restates #31 | none |
| 33 | "When do you stop? The book watches the weighted RMS" | CONFIRMED | p.756: quit when the RMS of the residuals stops changing; p.757 Eq. (10-13) (image); p.768 Eq. (10-18) (image) = lesson's 1/(2m) form. Screen matches | none |
| 34 | "Let's run it. The first guess is off by about two point seven kilometers" | OK-uncited | question; computed 2.69 km, 2.69 m/s | none |
| 35 | "Here it is. The RMS falls from about twelve thousand" | CONFIRMED | computed RMS 12131 → … → 0.99 after five corrections, sixth unchanged (labels 12,131 and 0.99 on the right bars); p.757 (image): "seldom require more than six or seven iterations ... if a satisfactory initial estimate is available" | none (optional: the book adds "and if we determine the derivatives correctly") |
| 36 | "Here is the trap. Start five times farther away" (key) | CONFIRMED | p.756: initial nominal must be near the minimum, otherwise "may diverge"; computed divergence (5.7e4 → 4.6e10 in my run; the code's 6e10 differs in the last, already divergent step only) | none (layout: see "Frame review") |
| 37 | "Your fit gives you more than a state. The inverse of Lambda" | CONFIRMED | p.757 Eq. (10-14) P = (AᵀWA)⁻¹; computed σ 3.9, 4.9, 7.9 m, total 10.05 → "≈ 10 m" | none |
| 38 | "But the book adds a warning" | CONFIRMED | p.757 (image): "accurate only if our choice of models matches reality" (the book adds "and the calibration values are correct") | none |
| 39 | "First check, the normalized residuals" | CONFIRMED | lesson; p.768 Eq. (10-18). Computed rms 0.9946 → "0.99", all |y/σ| < 2.8, inside the ±10 axis | none |
| 40 | "Now make the true noise three times bigger" | OK-uncited | question | none |
| 41 | "It rises to about three. A large RMS means a model error" | UNSUPPORTED (sentence 3) | computed rms 3.00: CONFIRMED; lesson: much larger = model error or optimistic sigmas: CONFIRMED. "And the covariance is then too small" is said for both causes in general; the sources say only that P "may not represent the actual errors" (p.757). It is true for this computed case (true σ = 3 × assumed) | "Here, the covariance is then too small, by a factor of three in sigma." |
| 42 | "Second check, in simulation. Repeat the fit with new noise" | CONFIRMED | Chen 2018 p.2 (image) Eq. (18) NEES = eᵀP⁻¹e, χ² with n_x dof if consistent; Chen 2023 p.6 (image) Eqs. (10)–(11) E[ε] ≈ n_x; n_x = 6 (lesson). Screen matches | none |
| 43 | "Let's run a thousand fits. The average NEES comes out at six point zero two" | CONFIRMED | computed 6.018 → 6.02; dashed line at 6.02, χ²₆ density × 1000 per unit bin; "(linearised fits)" on screen; Chen 2023 Eq. (11) | none |
| 44 | "One limit remains. P knows only the models you gave it" (key) | CONFIRMED | p.757; p.827: a sensor 500 m off puts "at least this amount" into the orbit unless the bias is picked up; p.825: a perfect state "would still degrade over time due to force model errors" | none (optional: see "Optional points") |
| 45 | "Here are the five ideas" (recap, key) | CONFIRMED | repeats #9, #15, #27, #33, #42; thumbnails match | none |
| 46 | "Next, open the lesson notebook. Write the five functions" | OK-uncited | instruction; lesson "Do it" (five functions, `check("m08.L4")`, predict the weakest direction, D5, D6) | none |

## Counts (46 blocks)

- CONFIRMED: 29 (3, 4, 7, 8, 9, 10, 13, 15, 16, 17, 18, 19, 23, 24, 25, 26, 27, 29, 31, 33, 35, 36, 37, 38, 39, 42, 43, 44, 45)
- WRONG: 1 (#30 "≈ 47,000 km": round-off of a singular Λ, not a reproducible result)
- UNSUPPORTED: 3 (#1 "ten measurements" for ten 3-component observations; #2 the 470 m → 10 m gain given to data only; #41 general "the covariance is then too small")
- OK-uncited: 13 (5, 6, 11, 12, 14, 20, 21, 22, 28, 32, 34, 40, 46)

Total 29 + 1 + 3 + 13 = 46.

## On-screen formulas and numbers

Correct: ρ = r − R, ρ = |ρ|, ρ̇ = ρ·(v − Ṙ)/ρ (Algorithm 26); Ṙ = ω_E × R (Eq. 6-14); x = x* + δx, δx(t) = Φ(t, t0)δx0 (Eqs. 10-23, 10-26); ∂x(t)/∂x0; Φ̇ = AΦ, Φ(t0, t0) = I, A = ∂F/∂x (Eqs. 10-25, 10-27); A = [0 I; G 0] (Eq. 10-41); 6 + 36 = 42; ΦᵀJΦ = J (CMW Eq. 9); H̃_k = ∂h/∂x: 2 × 6; H_k = H̃_kΦ(t_k, t0) (Eq. 10-16); y_k, W_k = R_k⁻¹, Λ, normal equations (Eq. 10-14); rms (Eq. 10-18) and the stop test (Eq. 10-13); P0 = Λ⁻¹; ε = eᵀP0⁻¹e, χ² 6 dof mean 6. Numbers: 470 m, 10 m, 12 h, 0/7 min, 1000/2000 km, ±5 km/s, 95 min, 1.89 km, 1.0000000000, 75 × 2 = 150, 111, 10, 2.7 km / 2.7 m/s, 12,131, 0.99, 10⁴/10⁵/10¹⁰ ticks, 3.9/4.9/7.9 m, ≈ 10 m, rms 0.99 and 3.0, 1000 runs, 6.02. Every bar and curve is on the correct side of its ticks. Only issue: "≈ 47,000 km" (#30). Arithmetic lines add up at the shown precision (√(3.9² + 4.9² + 7.9²) = 10.08 → "≈ 10").

## Examiner rule (drills m08.lsq, m08.od-models; derivations D5, D6)

No spoiler found. No element of G (D5) is shown or spoken: only the block form of Eq. 10-41 and "G: gravity gradient", as in the lesson; the interview formula G = μ/r⁵(3rrᵀ − r²I) does not appear. No element of H̃ (D6): ρ̇ = ρ·(v − Ṙ)/ρ is shown at the lesson's level, and D6 needs a differentiation, not a substitution. No numeric range rate from given vectors (m08.od-models), no composition Φ(t2, t0) = Φ(t2, t1)Φ(t1, t0) on screen (m08.od-models), no weighted mean of two sensors (m08.lsq; Λ = ΣHᵀWH and P0 = Λ⁻¹ are the lesson's own formulas). The m05 NEES drill is not computed (formula only). The eigenvectors of P0 and the weakest direction are not shown; the ECI σx,y,z cannot be read as the along-track answer without the epoch geometry (and the lesson states the along-track rule itself). The check-yourself questions are not posed.

## Frame review (frame at the end of every block, 4 contact sheets; full-size crops at 94, 249, 324, 415, 458 s)

- 15–25 s (#2): the 40 blue "many" dots are drawn on top of the 10 yellow "book" dots, which become almost invisible while the narration compares the two. Draw the yellow dots on top (z-index) or offset the blue arc slightly outward.
- 71–83 s (#7): the grey step arrows go from pass to pass, but the label says "one measurement after another". Label "one step after another" or "pass by pass, in time order".
- 377–388 s (#36): the divergence plot has tick labels (10⁵, 10¹⁰) but no axis title; next to the "weighted RMS" plot with a different base (10⁴ at the floor), the red bars look comparable in height. Add "RMS" over the red axis (optional).
- 459–475 s (#44): the screen line "station off by 500 m → orbit off by ≥ 500 m" drops the narration's "unless the fit estimates it"; "force-model errors grow with time" says the errors grow, the book says the state degrades (see Optional points).
- No overlaps, no labels touching objects, no clipped curves, no text below the size limits, no content outside the frame. Checked at full size: "ΦᵀJΦ = J" clears "gap (km)" (#23); "≈ 47,000 km" clears "111" (#30); the residual key clears the axis arrow (#39); the χ²₆ curve and the dashed mean line are clear (#43).
- Silences: only the six intended pauses (3.8, 2.7, 4.2, 3.7, 2.7, 2.7 s); all other gaps between blocks are 0.5–1.0 s. Length 8.5 min, 46 blocks (the brief's targets are 10–12 min and 25–35 blocks; the title card says "about 9 minutes", consistent).

## Listen check (faster-whisper small.en, every block cut from the mp4)

Heard as written: Geos three ("Geos 3"), Hawaii, Herrick Gibbs, Gauss's, rho, epoch, Phi ("phi"), Hamiltonian, symplectic, Lambda, gravity gradient, differential correction, linearize, normalized, NEES, chi square, covariance, transposed, Kalman. Heard wrong:
- "range rate" heard "range tree" in #5 (the same slip the author reported; right in all other blocks): ask for a PHONON_RESPELL check, or reword the goal as "Second, linearize the range and the range rate."
- "H tilde" heard "H tilled" in #24 (right in #25): ask for a respelling check of "tilde" (e.g. "tilda").

## Claims table

35 rows for the 32 cited blocks plus computed rows: consistent. Row 1 should say "ten observations (range, azimuth, elevation)" (#1). Row 2 should add the book's second cause, precise propagation (#2). Row 22 and the "Computed on screen" list give "1 pass ≈ 47,000 km" / "4.7 × 10⁷ m": this is round-off of a Λ with condition number 10¹⁹ (#30). The "Computed on screen" list gives the pass-3 range as 0.59–1.9 × 10³ km; the computed maximum is 1635 km (screen unaffected). Row 31 needs the "in this case" scope (#41).

## Optional points

- #35: add "and correct partials" to "from a good start" (p.757 names both conditions).
- #38: the book's condition also includes "the calibration values are correct".
- #44 screen: "station off by 500 m → orbit off by ≥ 500 m, unless estimated"; "state errors grow with time (force models)".
- #43: "Let's run a thousand fits" while each run is one linearized correction from the truth; the screen says "(linearised fits)", so no change is required.

## Changes 2026-12-15 (source audit)

- SRC-V07-05: D5 slide ("Its elements are your derivation, D five"): on-screen citation
  "Vallado §10.7; lesson m08 L4" (was "…, p. 805, Eq. (10-41)", which prints the elements).
  The page stays in the sources table (row 13).
- SRC-V07-06: the "position sigma vs passes" chart (log axis 1–1000 m): the one-pass bar,
  clipped at the top of the axis (true value above 10⁷ m, Λ singular; asserts kept), now
  carries an axis-break mark (two background-coloured slanted gaps near its top), drawn with
  the bar, so it no longer reads as 1000 m. The label "not determined (Λ singular)" and the
  narration are unchanged.
