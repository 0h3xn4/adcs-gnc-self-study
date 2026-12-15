# Verification v1: m07.L3 "State feedback"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m07/L3_state_feedback.py (48 `say` blocks incl. `key`; 30 cited, 18 uncited).
Claims table lectures/m07/L3_state_feedback.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: FBS (Åström & Murray, Feedback Systems, 2nd ed. v3.1.5) pp. 3-12, 5-6, 7-4, 7-6, 7-10, 7-11, 7-15, 7-22, 7-23, 7-24, 7-25, 7-26, 7-28, 7-29, 7-36, 8-7, 8-8, 8-12, 8-13, 10-16, 11-19, 12-14, 13-23, 13-24, 14-2, 14-3, 14-20; Kashyap & Lessard (arXiv:2304.07576v2) pp. 2, 3. Text layer: FBS 10-15 (definition of s_m), 14-21; Müllhaupt (arXiv:2311.05750v1) pp. 4, 15 (Theorem 2, Eq. 2).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v73/chk.py, own code, not importing the lecture: own gains from the closed-loop characteristic polynomial, own expm responses, own CARE calls, own Nyquist sweeps on 200 001 points): eig A = ±1; pole path crosses 0 at gain fraction 0.200 and leaves the axis at 0.219 (meeting point −0.31), end poles 2(−0.7 ± 0.714j); W_c = [[1,1],[1,1]], rank 1; moving pole −1, −2.5, −4 with the other at +1; settle ratio 2.90/0.725 = 4.0, peak-u ratio 8.5; LQR peaks 10, 3.16, 1, 0.32 and 2 % settling 1.89, 3.36, 5.97, > 10 s for R = 0.01, 0.1, 1, 10; min |1 + L| = 1.000 for all four R; LQR PM = 65.5°; slow pole placement PM = 42.5°, min |1 + L| = 0.70; offsets 0.50 → 1.00 without z, 0 with z; observer poles 3 × (−0.707 ± 0.707j), estimate within 0.02 after 2.4 s; separation eigenvalues = union; observer-loop PM = 41.3°, min |1 + L| = 0.61; L2 recap s_m = 0.58.
Conventions: the lecture uses the lesson's: u = −Kx (FBS Eq. 7.10 without k_f r), W_c (FBS W_r), Q, R, P (FBS Q_x, Q_u, S), e = x − x̂ (FBS x̃), L = K(sI − A)⁻¹B at the plant input (Kashyap writes u = Fx, F = −K, so |1 − L_K&L| ≥ 1 becomes |1 + L| ≥ 1). Same as lessons/m07/L3_state_feedback.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module seven, lesson three. Picture a rocket on its engine" | CONFIRMED | FBS p. 3-12, Example 3.2: rocket = balance system, a gimballed nozzle at the bottom stabilises the body; Fig. 3.6 caption: forces at the bottom keep it upright. p. 5-6, Fig. 5.4 caption: the inverted pendulum models this class of balance systems, "such as a rocket". "(sketch)" caption on the rocket is correct | none |
| 2 | "Its state is the angle and how fast the angle changes" | CONFIRMED | FBS p. 5-6, Example 5.4: states θ and dθ/dt; screen x = [θ; θ̇] | none |
| 3 | "This is lesson three of the control module" | OK-uncited | course map; m07 L2 = PID and loop shaping, L4 = attitude control (lessons/m07) | none |
| 4 | "First, a short look back. Make the loop gain large at low frequency" | UNSUPPORTED (sentence 4) | FBS p. 12-14: large gain at low, small gain at high frequency: CONFIRMED; p. 10-15 (text) / 10-16: s_m = shortest distance to the critical point: CONFIRMED. But p. 11-19 says the effect of noise "may be reduced" by the filtered derivative; the filtered gain still rises to k_d/T_f (the thumbnail itself shows a raised plateau). "so sensor noise is not amplified" is stronger than the source | "And a real PID filters its derivative, so high-frequency sensor noise is amplified much less." |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives 1–3 | none |
| 6 | "Here is the plan. Six ideas, then a short recap" | OK-uncited | agenda: 6 chapters + Recap | none |
| 7 | "Here is the balance model. The state x holds the angle and its rate" | CONFIRMED | FBS p. 5-6, Eq. (5.5) with mgl/J_t = l/J_t = 1, c = 0; u = acceleration of the pivot; linearised (sin x₁ ≈ x₁, cos x₁ ≈ 1): A = [[0,1],[1,0]], B = [0;1] (checked by hand) | none |
| 8 | "Let's compute the eigenvalues of A. They are plus one and minus one" | OK-uncited | computed ±1 | none |
| 9 | "Now feed back the whole state. u equals minus K times x" | CONFIRMED | FBS p. 7-10, Eqs. (7.10)–(7.11) (k_f r dropped); p. 7-11: stability set by the eigenvalues of A − BK | none |
| 10 | "Watch the sign. Feedback Systems writes minus K x" | CONFIRMED | FBS p. 7-10 (minus sign is a convention for negative feedback); Kashyap p. 2, Prop. 1: u = Fx, F = −R⁻¹BᵀX | none |
| 11 | "Before I show it. You slowly turn up the feedback" | OK-uncited | question | none |
| 12 | "It slides left, crosses zero, and meets its partner" | OK-uncited | computed: +1 root reaches 0 at gain fraction 0.200, meets the other root at −0.31 (0.219), both complex in the LHP after; θ(t) open loop diverges, closed loop decays | none |
| 13 | "So state feedback moves the eigenvalues" (key) | CONFIRMED | FBS pp. 7-10–7-11 | none |
| 14 | "Can K move every eigenvalue? Picture two identical systems" | CONFIRMED | FBS p. 7-6, Fig. 7.3 and text: two identical systems with the same input cannot separately be made to do something different; not reachable | none |
| 15 | "To test it, build the controllability matrix" | UNSUPPORTED ("n columns in all") + audio | FBS p. 7-4, Eq. (7.3), Theorem 7.1: W_r = [B AB … A^{n−1}B], reachable iff full rank; "reachability" naming: CONFIRMED. "n columns in all" holds only for one input (p. 7-4: for several inputs W_r has n blocks and must have full column rank). Whisper hears "n columns in all" as "and columns and all" | "...then A squared times B, and so on. With one input, that is one column per state." |
| 16 | "Let's test the simplest version. Two copies of x dot equals x plus u" | OK-uncited | computed W_c = [[1,1],[1,1]], rank 1 | none |
| 17 | "Time for a quick check. Both copies are unstable" | OK-uncited | question | none |
| 18 | "No. Try any K you like. One pole moves" (key) | CONFIRMED | computed: K = [1,1], [3,0.5], [0,5] give −1, −2.5, −4 with +1 fixed. FBS pp. 14-2–14-3, Eq. (14.1): stabilisable iff the unreachable part is stable. "poles anywhere": p. 7-15, Theorem 7.3 (one input) and p. 14-2 (reachable ⇒ arbitrary eigenvalues, general); conjugate pairs follow from the real polynomial | none (optional: add "FBS §14.1, p. 14-2" to the cite, since Theorem 7.3 is single-input) |
| 19 | "With one input, the gain for your chosen poles is unique" | CONFIRMED | Müllhaupt p. 15, Theorem 2, Eq. (2): K = e_nᵀ C⁻¹ Φ(A) (screen matches; "last row of the inverse controllability matrix" = e_nᵀ C⁻¹, Theorem 3 text). FBS p. 7-15: Eq. (7.21) "is called Ackermann's formula". Uniqueness is stated by Müllhaupt §1, p. 4 ("single-input case, where the exact solution is uniquely defined"), not at the cited locations | none (add "Müllhaupt §1, p. 4" to the cite) |
| 20 | "It is fine for small systems and for learning" | CONFIRMED | FBS p. 7-15: Ackermann can be used for numeric computations; MATLAB place preferable for high order, better conditioned | none (optional: "such as the place command", whisper hears "PLACE") |
| 21 | "Before I show it. You make the poles four times faster" | OK-uncited | question | none |
| 22 | "The angle settles four times sooner. But the peak command grows more than eight times" | CONFIRMED | computed: 4.0× sooner, ×8.5 (u(0) = −k₁θ₀ with k₁ = ω² + 1: 0.4 → 3.4). FBS p. 7-22: large eigenvalues "in general" need large control signals | none (optional: "Large eigenvalues generally need large control signals.") |
| 23 | "The book shows the same on a balance cart" | CONFIRMED | FBS p. 7-23, Example 7.7: input "almost three times the force of gravity at its peak"; p. 7-24, Fig. 7.11b: slower design, input "much more reasonable" | none |
| 24 | "Pole placement tells you where the poles go" (key) | CONFIRMED | FBS pp. 7-22–7-24 (p. 7-24: hard to decide where to place eigenvalues; LQR is one alternative) | none |
| 25 | "So ask a different question. What does a good motion cost?" | CONFIRMED | FBS p. 7-28, Eq. (7.29) and infinite-horizon case (bottom of page); trade-off between state deviation and input cost. Screen ∫₀^∞ form = Kashyap Eq. (1) | none |
| 26 | "The best law is again u equals minus K x" | UNSUPPORTED (sentence 4 and the screen line) | FBS p. 7-28, Eqs. (7.30), (7.33): CONFIRMED. The uniqueness/stability statement on p. 7-28 rests on the assumption Q_x ≻ 0 made on p. 7-29 ("we assume Q_x ≻ 0 to ensure that solutions ... always exist"). The narration and the screen "reachable: one stabilizing P > 0" drop it, and the very next example uses Q = diag(1, 0) | Narration: "For a reachable system with Q positive definite, there is one positive definite solution that makes the loop stable." Screen: "reachable, Q > 0: one stabilizing P > 0". Cite "FBS §7.5, pp. 7-28–7-29, Eqs. (7.30), (7.33)" (already) |
| 27 | "Let's see the trade off on a double integrator" | OK-uncited | lesson "See it" setup; computed | none |
| 28 | "Before I show it. You make R ten times smaller" | OK-uncited | question | none |
| 29 | "Faster. Now effort is cheaper" (key) | OK-uncited | computed: peaks 10 > 3.16 > 1 > 0.32, settling 1.89 < 3.36 < 5.97 < (> 10) s | none |
| 30 | "How do you pick Q and R? Start with Bryson's rule" | CONFIRMED | FBS p. 7-36, Exercise 7.16: inverses of the squares of the maxima; then a compromise among response time, damping and control effort. Screen formulas match | none |
| 31 | "And here is a bonus. With one input and the full state" | CONFIRMED | Kashyap p. 2, Eq. (2) and text: single input ⇒ \|1 − L\| ≥ 1, GM ½ < k < ∞, PM ±60°. FBS p. 13-23: PM ≥ 60° and infinite GM (no ½). Computed min \|1 + L\| = 1.000 for all R | none |
| 32 | "Pole placement gives no such promise" | UNSUPPORTED (sentence 1 has no citation) | computed part correct: PM 42.5° → "about forty two", min \|1 + L\| = 0.70 (cuts into the circle). Sentence 1 is a general claim with no cite in the block; source found: FBS §14.5, pp. 14-20–14-21 (pole placement is a design method without robustness requirements; seemingly reasonable designs are not robust; check robustness) | add cite="FBS §14.5, pp. 14-20–14-21" to this block |
| 33 | "So with LQR you choose the trade off" (key) | CONFIRMED | FBS p. 7-28; Kashyap p. 2 | none |
| 34 | "State feedback hits the target only through an exact model" | CONFIRMED | FBS p. 7-24 (calibration of k_f, exact model); p. 7-26, Fig. 7.12 (constant disturbance). Computed offset 0.50 | none |
| 35 | "Here is the fix. Add an integrator state z" | CONFIRMED | FBS p. 7-25, Eqs. (7.26)–(7.27) (k_f r dropped; regulator r = 0); design "in the usual fashion" (lesson: LQR) | none |
| 36 | "Why does it work? In any stable steady state" | CONFIRMED | FBS p. 7-25: stabilised ⇒ ż = 0 in steady state ⇒ y = r, independent of A, B, K | none |
| 37 | "Time for a quick check. The push doubles" | OK-uncited | question | none |
| 38 | "Without the integrator, it doubles" (key) | CONFIRMED | computed 0.50 → 1.00, 0 → 0; FBS p. 7-26: handling constant disturbances is "a general property" of integral feedback | none |
| 39 | "Usually you measure only y equals C x" | CONFIRMED | FBS p. 8-7, Eq. (8.8): model copy plus L(y − Cx̂) | none |
| 40 | "The error e obeys e dot equals A minus L times C" | CONFIRMED | FBS p. 8-7: dx̃/dt = (A − LC)x̃, duality Eq. (8.9) (eigenvalues of a matrix and its transpose); p. 8-8, Theorem 8.2 (observable) | none |
| 41 | "Let's watch it. The estimate starts with the wrong velocity" | OK-uncited | computed: error < 0.02 after 2.4 s | none |
| 42 | "Now feed back the estimate. Write the loop in x and e" | CONFIRMED | FBS p. 8-12, Eq. (8.18) (screen matrix = Eq. 8.18 without r); p. 8-13, Theorem 8.3, separation principle. "block triangular" is correct for the printed matrix (FBS text says "block diagonal", see Lesson issues) | none |
| 43 | "Time for a quick check. Separation holds" | OK-uncited | question | none |
| 44 | "No. Let's compute it. With the observer, the phase margin drops" | CONFIRMED | computed 65.5° → 41.3°, min \|1 + L\| = 0.61. Kashyap p. 3: no guaranteed margins for LQG [Doyle]; FBS p. 8-13: evaluate robustness of the design | none (optional: add "FBS §13.4, p. 13-24", which says the robustness of state feedback is lost when the observer is added) |
| 45 | "The Kalman filter of Module five has this same structure" (key) | CONFIRMED | FBS p. 13-23: Kalman filter has the observer's structure, gains from an optimisation; LQR + Kalman filter = LQG. Kashyap p. 3: no guaranteed margins. m05 L2 = Kalman filter | none |
| 46 | "Here are the six ideas again, one picture each" | OK-uncited | transition | none |
| 47 | "Feeding back the whole state moves the poles" (recap, key) | WRONG (thumbnail 2 caption) + UNSUPPORTED ("a phase margin of sixty degrees") | Thumbnail 2 shows the rank-deficient case (pole stuck at +1, others moved) under the caption "rank W_c = n", the condition under which no pole is stuck: label contradicts picture. Narration "keeps a phase margin of sixty degrees": the source gives "at least 60°" (Kashyap p. 2, FBS p. 13-23); the lecture's own loop has 66°. Rest confirmed as #13, #18, #22, #29, #38, #44 | Caption: "rank W_c < n: a pole is stuck" (or redraw the thumbnail with all poles moved). Narration: "...and with one input it keeps a phase margin of at least sixty degrees." |
| 48 | "Next, open the lesson notebook" | OK-uncited | instruction; lesson "Do it" functions ctrb, place_siso, lqr, lqr_cost, lqi, observer_gain, observer_closed_loop; D5 and `gnclab check m07.L3` exist | none |

## Counts (48 blocks)

- CONFIRMED: 26 (1, 2, 7, 9, 10, 13, 14, 18, 19, 20, 22, 23, 24, 25, 30, 31, 33, 34, 35, 36, 38, 39, 40, 42, 44, 45)
- WRONG: 1 (#47 recap thumbnail caption "rank W_c = n" over the stuck-pole picture; same block also UNSUPPORTED "phase margin of sixty degrees")
- UNSUPPORTED: 4 (#4 "noise is not amplified"; #15 "n columns in all"; #26 Riccati uniqueness without Q ≻ 0; #32 uncited "no such promise")
- OK-uncited: 17 (3, 5, 6, 8, 11, 12, 16, 17, 21, 27, 28, 29, 37, 41, 43, 46, 48)

Total 26 + 1 + 4 + 17 = 48.

## On-screen formulas and numbers

All correct: x = [θ; θ̇]; ẋ = Ax + Bu, A = [[0,1],[1,0]], B = [0;1]; poles ±1; u = −Kx, ẋ = (A − BK)x; W_c = [B AB … A^{n−1}B], rank W_c = n ⇔ controllable; ẋ₁ = x₁ + u, ẋ₂ = x₂ + u, W_c = [[1,1],[1,1]], rank 1 < 2; K = [1,1], [3,0.5], [0,5] with moving poles −1, −2.5, −4 and the pole at +1; K = [0 … 0 1] W_c⁻¹ α_c(A) (Müllhaupt Eq. 2); α_c(s) = sⁿ + a_{n−1}s^{n−1} + … + a₀; "4× sooner", "peak u: ×8.5"; "≈ 3 × gravity"; J = ∫₀^∞(xᵀQx + uᵀRu)dt; K = R⁻¹BᵀP; AᵀP + PA − PBR⁻¹BᵀP + Q = 0; ẍ = u, x(0) = 1, R = 0.01/0.1/1/10; Bryson Q_ii = 1/x²_{i,max}, R_jj = 1/u²_{j,max}; L = K(sI − A)⁻¹B; GM ½ … ∞, PM ≥ 60°; PM ≈ 42°; ż = y − r, u = −K_x x − K_i z, ż = 0 ⇒ y = r; 0.5 → 1.0 and 0 → 0; observer Eq. (8.8); ė = (A − LC)e; λ(A − LC) = λ(Aᵀ − CᵀLᵀ); block matrix Eq. (8.18); PM ≈ 66° and ≈ 41°. Only issues: #26 screen line (missing Q > 0) and #47 thumbnail 2 caption.

## Layout and frame review (rendered L3.mp4, one frame at the end of each say block, 516.6 s)

- 223–245 s (#22–#24): the axis label "t" of the u plot (x ≈ 3.0, y ≈ −0.67) nearly touches "peak u: ×8.5" (left edge x ≈ 3.3, top y ≈ −0.75); on a phone it reads as "t peak u". Move r2 to about (4.9, −1.3) or the "t" label 0.3 to the left.
- 425–475 s (#42–#43): the blue s-plane label "A − LC" (top y ≈ 1.24) sits about 0.15 below the block matrix (bottom y ≈ 1.4), just under the matrix entry "A − LC"; it looks like part of the matrix. Lower the s-plane (origin y −0.75 → −1.0) or put the label left of the upper observer pole.
- 274–280 s (#27): the R = 1 curves are still being drawn when the block ends (frame at 279.5 s shows the x curve stopped near t ≈ 6.5 s); they finish in the silence before #28. Optional: start the Create earlier or shorten it to 1.2 s.
- 480–502 s (#47): thumbnail 2 caption vs picture (see WRONG above).
- No overlaps of text with curves, no clipped text, no text below the phone minimum seen. Curves cut at plot edges are the diverging open-loop θ (#12) and Nyquist tails (#31, #44): acceptable. Silences: only after questions (2.7–4.2 s, planned pauses); gaps between recap blocks 0.9 s (no 1.3–1.5 s gap).
- Audio (faster-whisper small.en on blocks 1, 4, 15, 19, 20, 25, 26, 29, 30, 31, 35, 40, 42, 45, 47): Ackermann's, Riccati, Bryson's, LQR, LQG, Kalman, duality, observable, integrator, controllability, reachability, swiveling, pendulum all heard correctly. Heard wrong: the letter "n" in "n columns in all" → "and columns and all" (#15; fixed by the #15 rewording, which removes the letter). "place" heard as "PLACE" (#20; acceptable, optional "the place command"). "balance systems" heard as "balanced systems" (#1; plural s/d merge, not a respelling issue). Nothing to add to PHONON_RESPELL.

## Examiner rule (drills m07.controllability, m07.pole-placement [companion K, double-integrator observer gain], m07.lqr, m07.separation; derivation D5)

No spoiler found. Not shown or spoken: any K from a companion-form placement (chapter 3 gains are code only; the shown K = [1,1], [3,0.5], [0,5] are for the two-copies example, not a drill form); any observer gain L (observer poles shown as positions only, 3 × LQR poles, complex, not the drill's double real pole); a determinant of a random [B, AB] (the only W_c is the two-copies example, the FBS Fig. 7.3 idea); any scalar LQR gain or closed-loop pole and the "independent of the sign of a" result (D5 is only named); the augmented A_a, B_a (code only); the slowest closed-loop eigenvalue (only "union of the two pole sets", as in the lesson text).

## Claims table

Rows match the lecture's cited blocks. Changes needed with the lecture fixes: row 3 (filtered derivative "reduces" noise, not "not amplified"); row 9 ("n columns" only for one input); row 12 (add Müllhaupt §1, p. 4 for uniqueness); row 18 (add the Q_x ≻ 0 assumption, FBS p. 7-29); row 22 (add FBS §14.5, pp. 14-20–14-21 for "no such promise"); row 34 / recap ("at least" 60°).

## Lesson issues (lessons/m07/L3_state_feedback.md)

1. Separation, "block-triangular": the lesson is correct. FBS Eq. (8.18) on p. 8-12 has BK in the upper right, so the matrix is block upper-triangular; the FBS sentence after it calls it "block diagonal", which is loose. No change required. Optional clarification after "block-triangular": "(FBS p. 8-12 calls it block diagonal; the matrix in Eq. 8.18 has BK in the upper right)".
2. Robustness paragraph: FBS §13.4, p. 13-23 gives "a phase margin of at least 60° and an infinite gain margin", not the ½ lower bound; the ½ … ∞ range is from Kashyap & Lessard §2, p. 2. Replace "(FBS §13.4, p. 13-23; Kashyap & Lessard, arXiv:2304.07576, §2)" with "(Kashyap & Lessard, arXiv:2304.07576, §2, p. 2; FBS §13.4, p. 13-23 states the 60° phase margin and an infinite gain margin)".
3. "Pole placement has no such guarantee." has no source. A source exists: replace with "Pole placement has no such guarantee: FBS shows seemingly reasonable pole-placement designs that are not robust, so check the robustness of the design (FBS §14.5, pp. 14-20–14-21)."
4. Minor location: the CARE uniqueness condition "for Q ≻ 0" is assumed on FBS p. 7-29, not p. 7-28: write "(FBS §7.5, pp. 7-28–7-29, for Q ≻ 0; ...)".
5. Optional: "LQG has no guaranteed margins (Doyle 1978, as cited by Kashyap & Lessard ...)" can also cite FBS §13.4, p. 13-24 ("The nice robustness properties of state feedback are ... lost when the observer is added [Doy78]").

## Changes 2026-12-15 (source audit)

- SRC-V07-01: the inverted-pendulum sketch (intro and chapter 1) is mirrored to match FBS
  Fig. 5.4(b), p. 5-6 (page image read): the rod leans left, θ is measured counter-clockwise
  from the dashed vertical (the arc now has a tip), and u still pushes the pivot to the right.
  Before, the rod leaned right with θ on the right, so the drawn positive θ and positive u
  disagreed with B = [0; 1] on the same slide. Check: with the pivot accelerated to the right,
  the rod turns counter-clockwise, so u > 0 increases θ, as Eq. (5.5) (+u cos x₁) says.
  Code: `pendulum()` default th = +0.35; the label offset follows the sign of th. Test
  render of the sketch alone (manim -s): no overlap with the u arrow or label.
- Uniqueness of the single-input gain (chapter 3, "the gain for your chosen poles is
  unique"): the citation adds Müllhaupt, arXiv:2311.05750, §1 (p. 4, "in the single-input case,
  where the exact solution is uniquely defined", text layer read), as in the fixed lesson. FBS
  Theorem 7.3 states existence only. On screen: "FBS §7.2, p. 7-15, Thm 7.3, Eq. (7.21);
  Müllhaupt, arXiv:2311.05750, §1 (unique), §3, Thm 2" (11.6 scene units wide, fits the
  citation band). Sources row 12 and the lesson remark updated. No narration changed.
