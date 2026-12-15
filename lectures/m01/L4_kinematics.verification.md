# Verification v1: m01.L4 "Attitude kinematics and integration"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m01/L4_kinematics.py (47 `say` blocks incl. `key_after`; 30 cited, 17 uncited). Rendered video: scratchpad lectures_v4/m01/L4.mp4 (525 s; title card "about 9 minutes": OK).
Claims table lectures/m01/L4_kinematics.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 18, 27, 38, 39, 45, 47, 59, 67, 68, 69, 71, 75, 140, 222, 251, 252; Vallado pp. 528, 529; Solà 2017 (arXiv:1711.02508) pp. 51, 52; Blaha & Gilmore 1973 (NASA CR-135484) pp. v, 3-11, 4-20, 4-21, 5-15, 5-16, 5-21. Text layer: M&C pp. 240, 246, 250 (section headings of §6.2), Blaha p. ii.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad l4v/chk.py: own ⊗ typed from the matrix [q⊗] of Eq. 2.85, own Ω(ω) from Eq. 2.97a, own A(q) from Eq. 2.125, scipy expm and solve_ivp as independent integrators): ωΔt = 0.05 rad = 2.86°; Ȧ = −[ω×]A reproduced from Eq. 3.18 through A(q); qᵀq̇ = 0; spin about n3 at 0.5 rad/s: ‖q̇‖ = 0.25 and (q̇4, q̇3) tangent, counter-clockwise; ω = (0.3, 0, 0.4): ‖ω‖ = 0.5, e = (0.6, 0, 0.8), φ = 0.05, δq = (0.0150, 0, 0.0200, 0.9997), ‖δq‖ = 1, δq ⊗ q = expm(½Ω(ω)Δt) q, Θ̄ of Eq. 6.61 = [δq⊗]; y′ = y, h = 1: slopes 1, 1.5, 1.75, 2.75, RK4 2.7083, Euler 2, e = 2.7183; plain RK4 on q with the lesson's ω(t), h = 0.5 s, 60 s: ‖q‖ = 1.000673 (max of ‖q‖−1 = 6.7e−4 < plot top 8e−4), normalised run 2e−16; coning ω_B = (0.5 cos 2t, 0.5 sin 2t, 0), 4 cycles by solve_ivp: 44.3° about (0.243, 0, 0.970); Blaha Eq. (4.3.8) with amplitudes 0.25 rad: 0.0625 rad/s → 45.0°; 90° about 1 then 2 versus reverse differ (‖ΔA‖ = 2.45), body rows checked against both pictures; 180°/180° about perpendicular axes commute (see #39).
Conventions: the lecture uses M&C's throughout: passive A, ω = ω^{BN}_B (Eq. 3.4, p. 71), Ȧ = −[ω×]A (Eq. 3.3), scalar last, q̇ = ½[ω;0] ⊗ q (Eq. 3.18; M&C write ω ⊗ q, same by Eq. 2.96), newest turn on the left (Eq. 3.17, Eq. 6.60), Solà's Hamilton step converted to the other side. Same as lessons/m01/L4_kinematics.md. Lesson discrepancy: the lesson (and the lecture) cite "§6.2.1, p. 251" for the MEKF propagation step; Eqs. (6.60)–(6.62) on p. 251 are in §6.2.2 "Gyro Calibration Kalman Smoother" (starts p. 246); §6.2.1 (p. 240) only says that all their attitude filters use some variant of the MEKF.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson four, the last lesson of Module one. In a NASA test program at the Draper Laboratory" | CONFIRMED | p. v (image): a three-axis inertial system "packaged in an Apollo gimbal fixture" for strapdown evaluation; "first-order quaternion algorithm"; p. ii: NASA MSC contract with Draper Lab; p. 5-15: two algorithm orders "evaluated at 100 iterations per second" in the coning tests ("in key tests": OK). Screen "Draper Lab report for NASA, 1973", "100 per s": OK (report dated Feb 1973) | none (see #2 for the "rates" arrow label) |
| 2 | "In a strapdown system, the gyros are attached to the body" | UNSUPPORTED (sentence 3 and the arrow label "rates") | M&C p. 140 (image): spacecraft gyros "almost exclusively" strapdown, solidly attached: CONFIRMED. But p. 140 names two classes: rate gyros read rates, rate-integrating gyros measure integrated rates or angular displacements. The Draper system on screen uses pulsed integrating gyros (Blaha p. 3-11, Gyro Model), so "the computer gets rates" and the arrow label "rates" are too narrow for the system shown | Narration: "So the computer gets rates, or their integrals, and it has to work out the attitude." Screen arrow label: "gyro data" |
| 3 | "This is where you are. Module one, lesson four" | OK-uncited | course map; m02 "Rigid-body dynamics" adds torques (Euler's equations, gravity-gradient torque), m06 "EKF, MEKF and UKF" (gnclab/content) | none |
| 4 | "Let's look back at lesson three. The quaternion is the axis times the sine of half the angle" | CONFIRMED | p. 45 Eq. (2.124); p. 47: q and −q give the same matrix; Eq. (2.133) and "order of quaternion multiplication is identical to the order of matrix multiplication". Thumbnails (half-angle point, q/−q opposite, q_CN = q_CB ⊗ q_BN, "newest turn: left") match the sentences | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals match the lesson's three goals | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Your spacecraft's gyros measure how fast the body turns" (question) | OK-uncited | question set-up; true for rate gyros (M&C p. 140) | none (optional: see list) |
| 8 | "This is kinematics. It describes the motion, without any forces or torques" | CONFIRMED | p. 67 (image): kinematics covers motion "without consideration of forces or torques"; with them "the realm of dynamics" | none |
| 9 | "The rate vector, omega, is the rate of the body frame, B, relative to N" | CONFIRMED | p. 69 Eq. (3.4) ω^{GF}_G; p. 71: rate for A_GF is ω^{GF}_G (G = B, F = N) | none |
| 10 | "Now zoom in on one short step, delta t" | CONFIRMED | p. 68 Eqs. (3.1)–(3.3): A_GF(t+Δt)A_FG(t) ≈ I − [Δϑ×], limit Ȧ = −[ω×]A; p. 69 Eq. (3.4) Δϑ/Δt → ω. Screen A(t+Δt) ≈ (I − [ωΔt×])A(t) ⇒ Ȧ = −[ω×]A: correct | none |
| 11 | "In plain words, the new attitude is the old one, with one small turn stacked on top" (plain) | CONFIRMED | p. 68 Eq. (3.1)/(3.2) (small rotation multiplies A(t) from the left); p. 27 Eq. (2.47) chain order | none |
| 12 | "Let's compute one step. The rate is zero point five radians per second" | OK-uncited | computed 0.05 rad = 2.86° → "≈ 2.9°", "about three degrees" | none |
| 13 | "The rate of the attitude matrix is minus the cross product matrix of omega" (key) | CONFIRMED | p. 68 Eq. (3.3); p. 69 Eq. (3.4) | none |
| 14 | "You store a quaternion, not a matrix. So how does q move?" | OK-uncited | question | none |
| 15 | "Use the same trick. As a quaternion, the small turn is half of omega delta t" | CONFIRMED | p. 71 Eq. (3.17) q(t+Δt) = exp[(Δϑ/2)⊗]q ≈ q + [(Δϑ/2)⊗]q, i.e. δq ≈ [ωΔt/2; 1] on the left; p. 59 Eq. (2.184) (small-angle identification); Eq. (3.18) limit. Screen formulas correct | none |
| 16 | "This is the quaternion kinematic equation. It is linear in q" | CONFIRMED | p. 71 Eq. (3.18) = ½Ω(ω)q (linear; no trigonometric function, no division, read from the equation) | none |
| 17 | "Compare that with the Euler angle rates of lesson two. At gimbal lock, they become infinitely large" | UNSUPPORTED | p. 75 (image): "both ψ̇ and φ̇" (two of the three rates) become infinitely large as sin(θ−θ0) → 0 "unless" ω is orthogonal to a certain axis. "they" (all rates, always) is stronger than the source; same for the label | Narration: "At gimbal lock, two of them can become infinitely large." Screen: "Euler angle rates (lesson 2):" / "two can become infinite at gimbal lock" |
| 18 | "It is also linear in omega, through a four by three matrix" | CONFIRMED | p. 71 Eq. (3.20) q̇ = ½Ξ(q)ω; p. 38 Eq. (2.88): Ξ is 4 × 3. Ξ not written out; D6 only named | none |
| 19 | "Here is a picture of it. The body spins about n three" | CONFIRMED | p. 45 Eq. (2.124): q = (0, 0, sin φ/2, cos φ/2) moves at φ/2; p. 71 Eq. (3.19): q̇ ⟂ q (tangent). Computed: ‖q̇‖ = 0.25, counter-clockwise; readouts φ, φ/2 and point positions match | none (layout: see below) |
| 20 | "Here is a question for you. If the velocity is always tangent" | OK-uncited | question | none |
| 21 | "It stays at one. The dot product of q and q dot is zero" | CONFIRMED | p. 71 Eq. (3.19) and "preserves the quaternion norm"; "a numerical integrator only approximates it" as in the lesson; pointer to Check-yourself Q3 (not answered) | none |
| 22 | "q dot is one half of omega times q, with the book's product" (key) | CONFIRMED | p. 71 Eqs. (3.18), (3.19) | none |
| 23 | "The gyros give you one rate per step" (question) | OK-uncited | question set-up | none |
| 24 | "No. With a constant rate, the body turns about one fixed axis" | WRONG (citation only; claim CONFIRMED) | Solà p. 51 Eq. (228) (fixed axis; Hamilton, right side) and §4.6.2 heading p. 50: OK. M&C p. 251 Eq. (6.60) q_{k+1} ≈ Θ̄ q_k, p. 251–252 Eqs. (6.61)–(6.62): Θ̄ = [δq⊗] with δq = [sin(½‖ω‖Δt) ω/‖ω‖; cos(½‖ω‖Δt)] (verified numerically) → left composition: CONFIRMED. But Eqs. (6.60)–(6.62) are in §6.2.2, not §6.2.1 | Cite: "Solà 2017, §4.6.2, p. 51, Eq. (228) (Hamilton: other side); M&C §6.2.2, pp. 251–252, Eqs. (6.60)–(6.62); Eq. (2.124)" (also fixes the clipped cite, see layout) |
| 25 | "Markley and Crassidis propagate the quaternion with this step, in their multiplicative Kalman filter" | WRONG (citation only; claim CONFIRMED) | p. 251: "the estimated angular velocity is used to propagate the quaternion kinematic model", Eq. (6.60); p. 240 (§6.2.1): "Our attitude filters all use some variant of the MEKF". The equations are in §6.2.2 (gyro calibration filter) | Cite: "M&C §6.2.1, p. 240; §6.2.2, pp. 251–252, Eqs. (6.60)–(6.62)" |
| 26 | "Let's compute one step. Omega is zero point three, zero, and zero point four" | OK-uncited | computed: 0.5, 0.05 rad, δq = (0.0150, 0.0000, 0.0200, 0.9997); "just under one": OK | none |
| 27 | "And here is the bonus. Delta q and q both have length one" (plain) | CONFIRMED | Solà p. 52: zeroth-order integrators give unit quaternions "by construction" (product of two unit quaternions); also M&C p. 39 Eq. (2.93) | none |
| 28 | "Time for a quick check. What goes wrong in this step when omega is zero?" | OK-uncited | question | none |
| 29 | "The axis is omega divided by its length, and that divides by zero" | CONFIRMED | p. 39 Eq. (2.90) identity quaternion; p. 45 Eq. (2.124) at φ = 0; lesson "Watch ω = 0" | none |
| 30 | "For a constant rate, turn by the length of omega times delta t" (key) | WRONG (citation only; claim CONFIRMED) | as #24, #27; exactness = matrix exponential (computed) and Solà Eq. (228) | Cite: "M&C §6.2.2, pp. 251–252, Eqs. (6.60)–(6.62); Solà 2017, pp. 51–52" |
| 31 | "When the rate changes inside the step, the exact step is no longer exact" | CONFIRMED | Solà p. 51 Eq. (227): second-order correction that vanishes only when ω_n, ω_{n+1} are collinear; p. 52 varying axis. Vallado p. 528 Eq. (8-5): Euler = first-order Taylor series, slope at the starting point | none (optional: see list) |
| 32 | "The classic fourth order Runge Kutta method does better" | CONFIRMED | Vallado p. 529 Eq. (8-6): four slopes at t, t+h/2 (twice), t+h; weights 1, 2, 2, 1 over 6. Screen k1…k4 and x₊ match Eq. (8-6) in the lesson's notation; slope segments 1, 1.5, 1.75, 2.75 at the right points (computed) | none |
| 33 | "Let's compute it for the case where the rate of y equals y" | OK-uncited | computed 2.72 / 2.00 / 2.71 | none |
| 34 | "This method is of fourth order. Its global error is of fourth order" | CONFIRMED | Vallado p. 529: a method is termed fourth-order if it has "fourth-order global error" | none |
| 35 | "Now apply it to the quaternion, with q dot as the slope" (question) | OK-uncited | question | none |
| 36 | "Let's check. Here the rate varies, and the run lasts sixty seconds" | OK-uncited | computed with the lesson's ω(t): ‖q‖ = 1.000673 → "1.0007"; curve shape matches | none |
| 37 | "So check the norm over time, and normalize q after each step" | CONFIRMED | Solà p. 52: check the evolution of the norm over time, re-normalise with q ← q/‖q‖; M&C p. 222: estimates "explicitly normalized" after each update "for numerical precision" (one of their filters: OK) | none |
| 38 | "When the rate varies, take a Runge Kutta step on q dot, and then normalize" (key) | CONFIRMED | Vallado p. 529; Solà p. 52 | none |
| 39 | "One last trap. Rotations do not commute" | UNSUPPORTED (true in general, not always) | M&C p. 18: matrix products "not commutative in general"; p. 38: quaternion product likewise "in general". Rotations about one axis commute (M&C Eq. 2.134), and 180° turns about perpendicular axes commute (computed), so "you end up somewhere else" is not always true | Narration: "Rotations do not commute, in general. Turn about one axis and then another, and you usually end up somewhere else than in the reverse order." |
| 40 | "Now let two body axes oscillate, ninety degrees out of phase" | CONFIRMED | Blaha p. 5-15: two orthogonal axes oscillated with 90° phase displacement impose a coning environment; p. 4-20: the third axis traces a cone. Rate vector circling in B: computed | none |
| 41 | "Over each cycle, every rate component averages to zero" (question) | OK-uncited | computed (each component integrates to zero over a cycle) | none |
| 42 | "Let's compute it with tiny exact steps. After four cycles" | OK-uncited | computed 44.3° about (0.24, 0, 0.97); cross-check Blaha Eq. (4.3.8) 45° | none |
| 43 | "A strapdown attitude algorithm compensates for this drift" | UNSUPPORTED (sentence 1 and the screen title) | Blaha p. 3-11: coning errors "inherently compensated in the system attitude algorithm"; p. 5-15: "The strapdown algorithm detects the oscillatory inputs … to cancel the coning drift" (this system). The report is about one algorithm; sentence 1 states it for any strapdown algorithm. Sentence 2: p. 5-21 and Fig. 4.3.8 (p. 4-21): coning error (percent of the coning drift) rises with f·Δt: CONFIRMED | Narration: "In the Draper report, the attitude algorithm compensates for this drift. The error that remains grows with the frequency of the motion, times the step size." Screen: "Draper algorithm:" instead of "strapdown algorithm:" |
| 44 | "When the rate vector turns, the order of the small turns matters. That is coning, and strapdown algorithms compensate" (key) | UNSUPPORTED (sentence 2: general claim about practice from one report) | M&C p. 38 (non-commutative); Blaha pp. 3-11, 5-15 as #43 | Narration: "When the rate vector turns, the order of the small turns matters. That is coning, and the Draper algorithm compensates for it." |
| 45 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 46 | "Body rates drive the attitude. q dot is one half of omega times q" (recap, key) | WRONG (citation only; claim CONFIRMED) | repeats #13, #22, #30, #38, #44 (the recap sentence on coning does not repeat the compensation claim). Thumbnails (Ȧ = −[ω×]A / "ω in B"; circle with tangent / q̇ formula; q₊ = δq ⊗ q / "constant rate: exact"; q ← q/‖q‖ / "RK4, then normalize"; cone / "coning") match their captions | Cite: "M&C §3.1.1, §3.2.1, pp. 68–71; §6.2.2, p. 251; Vallado §8.5, p. 529; Blaha & Gilmore 1973, p. 5-15" |
| 47 | "Next, open the lesson notebook. Write the four functions" | OK-uncited | instruction; lesson: quat_dot, quat_step_exact, rk4_step, propagate_attitude, `gnclab check m01.L4`, D6, `gnclab drill m01.L4`, `gnclab next` → project and exam | none |

## Counts (47 blocks)

- CONFIRMED: 21 (1, 4, 8, 9, 10, 11, 13, 15, 16, 18, 19, 21, 22, 27, 29, 31, 32, 34, 37, 38, 40)
- WRONG: 4, citation only (#24, #25, #30, #46: §6.2.1 → §6.2.2 for M&C Eqs. 6.60–6.62)
- UNSUPPORTED: 5 (#2 "the computer gets rates" / label "rates"; #17 "they become infinitely large"; #39 "Rotations do not commute" without "in general"; #43 "A strapdown attitude algorithm compensates"; #44 "strapdown algorithms compensate")
- OK-uncited: 17 (3, 5, 6, 7, 12, 14, 20, 23, 26, 28, 33, 35, 36, 41, 42, 45, 47)

Total 21 + 4 + 5 + 17 = 47.

## On-screen formulas and numbers

All correct: A(t+Δt) ≈ (I − [ωΔt×])A(t), Ȧ = −[ω×]A (Eqs. 3.1–3.4); 0.5 rad/s × 0.1 s = 0.05 rad ≈ 2.9°; δq ≈ [ωΔt/2; 1], q(t+Δt) = δq ⊗ q(t) (Eq. 3.17); q̇ = ½[ω; 0] ⊗ q (Eq. 3.18); q̇ = ½Ξ(q)ω, 4 × 3 (Eqs. 3.20, 2.88); (q4, q3) circle at φ/2 with tangent q̇; qᵀq̇ = 0 ⇒ ‖q‖ = 1 (Eq. 3.19); e = ω/‖ω‖, φ = ‖ω‖Δt, δq = [e sin(φ/2); cos(φ/2)], q₊ = δq ⊗ q (Eqs. 6.60–6.62, 2.124); ω = (0.3, 0, 0.4), ‖ω‖ = 0.5, φ = 0.05 rad, δq = (0.0150, 0.0000, 0.0200, 0.9997); ‖δq ⊗ q‖ = 1; ω = 0 → δq = (0, 0, 0, 1) (Eq. 2.90); RK4 k1…k4 and x₊ (Eq. 8-6); ẏ = y: 2.72 / 2.00 / 2.71; "global error ∼ h⁴"; ‖q‖ = 1.0007 after 60 s, plot range 0…8×10⁻⁴, normalised run flat at 0; q ← q/‖q‖; the two 90° pictures; ω̄1 = ω̄2 = 0; "4 cycles: 44°". Label issues: #2 ("rates"), #17 ("infinite at gimbal lock"), #43 ("strapdown algorithm:").

## Frame review (end of every block, plus 1 frame per 2 s in the moving passages and full-resolution crops)

1. 257.8–272.4 s (#24): the citation is clipped at the left frame edge; it starts "2017, §4.6.2 …", "Solà" is cut off. Shorten the cite (fix above makes it longer: drop "(Hamilton: other side)" from the cite or split it).
2. ~211.5–212.3 s (#19): the q̇ tangent arrow fades in at the φ = 0 position (on the q4 axis, pointing up), detached from the moving point, then jumps to the point. Create the arrow at the current point (e.g. add it before the motion, or FadeIn a static copy).
3. ~212–216 s (#19): at φ/2 ≈ 45°–75° the q̇ arrow tip and the q̇ label touch the q3 axis label.
4. ~79.5–81.5 s (#7): the growing ω arrow runs through the b3 label (b3 starts along n3, next to ω).
5. 106–156 s (#10–#13): the b3 label touches the ghost b3 arrowhead; the grey n3 arrowhead shows inside the ω shaft.
6. 124–134 s (#11): the highlight box around (I − [ωΔt×]) touches both parentheses (buff 0.08).
7. 439–489 s (#40–#44): the b3 label sits on the blue b3 cone trace (ellipse runs through the label).
8. 392–430 s (#35–#38): "norm stays 1?" and then "‖q‖ = 1.0007" sit directly under the axis label "‖q‖ − 1", about 10 px apart; they read as one label. Move the result lower or to the right of the plot.
9. 355–369 s (#32): the dimmed "Euler" label ends about 20 px left of the k3 equation; near-touch.
10. 44–59 s (#4) and 494–511 s (#46): the half-angle fractions in the L3 thumbnail (\tfrac φ/2) and the ½ in the recap q̇ caption are small for a phone (below the 44 MathTex size in effect).

No overlaps of text with text otherwise; no tiny Text; no content outside the grid except item 1. Citations stay until the end of every cited block; uncited blocks clear them. All thumbnails match their captions. Visuals match the narration except item 2 (and, minor, #12: "0.05 rad ≈ 2.9°" appears about 1 s before it is spoken).

## Examiner rule (drills m01.quat-kinematics, m01.integration; derivation D6)

No spoiler found. Not shown or spoken: Ξ(q) written out (g_quat_dot needs it; only "a 4 × 3 matrix: write it out (lesson)"), q̇4 in components (D6; only "derivation D6: the rate of q4"; the tangent picture is the special case of a spin about axis 3, no formula), any product in components, the error factor for a divided step (g_integrator_order; only "global error ∼ h⁴", which the lesson's Read section states with the factor 16), measured slopes. The constant-rate step (g_constant_spin) is shown at the level of the lesson's Read section. Check-yourself Q1 is answered as in the lesson text; Q2 and Q3 are not answered (Q3 only named).

## Claims table

Same count as the lecture (30 rows = 30 cited blocks). Rows 16, 17, 20, 30 and the conventions paragraph say §6.2.1 for Eqs. (6.60)–(6.62): change to §6.2.2 (and §6.2.1, p. 240 for "all filters use a variant of the MEKF"). Row 2 needs the rate/integrating-gyro qualifier with #2; row 11 "two of the rates … can" with #17; row 26 "in general" with #39; rows 28 and 29 must scope compensation to the Draper algorithm with #43, #44.

## Optional points

- #7: add "M&C §4.7, p. 140" and say "rate gyros" if the block keeps the statement.
- #31: Vallado calls Euler "simply a first-order Taylor series"; "The simplest is Euler's" is a fair paraphrase but "The simplest one here is Euler's" is closer.
- #12: show "0.05 rad ≈ 2.9°" at the start of sentence 3, not during sentence 2.
- Lesson text: "M&C … MEKF propagates the quaternion with the estimated rate (§6.2.1, p. 251)" should read §6.2.2, p. 251 (tool work, not this lecture).
- After the render, "cone-ing" was changed to "coning" in the narration (expected; framework respelling).

## Change 2026-12-15 (source audit SRC-M01-11, same fix as the lesson)

- Chapter 4, block after the norm-drift plot: the narration "So check the norm
  over time, and normalize q after each step", cited to Solà p. 52, read as if
  Solà prescribed normalising after every step. Solà p. 52 says to check the
  norm over time and re-normalise "if needed"; M&C §5.8, p. 222 normalise
  filter estimates "for numerical precision". New narration: "In this course,
  the rule is simple: normalize q after each step. Divide q by its length. The
  quaternion notes cited here only say to check the norm over time, and to
  normalize again if needed. Markley and Crassidis normalize the estimates of
  one of their filters, for numerical precision." Screen: new line "course
  rule: after each step" above q ← q/‖q‖. This matches
  lessons/m01/L4_kinematics.md (fixed in the same audit). No number changed.
  Lead: check the frame (about 06:55 in the old cut) that the new line does not touch the
  "‖q‖ = 1.0007" label or the red drift curve.
