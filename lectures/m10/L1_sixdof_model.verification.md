# Verification v1: m10.L1 "The 6-DOF quadrotor model"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m10/L1_sixdof_model.py (51 `say` blocks incl. `key_after`; 32 cited, 19 uncited). Render checked: lectures_v4/m10/L1.mp4 (525.9 s, rendered after the last edit of the .py; narration in L1.json identical to the code).
Claims table lectures/m10/L1_sixdof_model.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 55, 70, 71, 79, 80, 83, 84, 99 (text layer pp. 81–82); Vallado p. 529; Malyuta survey (arXiv:2108.02335v2) pp. 20, 34; Faessler et al. (arXiv:1712.02402v3) p. 2 (text p. 1: affiliations, 2018). Text: Gundy-Burlet 2013 (NTRS 20130011682) pp. 1–5 (abstract, §§I–VI).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad m10v/chk.py, own code: closed-form slide with T = mg tilted 1°, own rotor cross products, own RK4 of Euler's equation with Ω(ω) and own A(q) from M&C, own convergence run): east 0.0856 / 0.3424 / 0.7704 m at 1 / 2 / 3 s, 6.72 mm lower → "77 cm sideways, 7 mm lower"; 0.8 · 9.81 / 4 = 1.962 N → "≈ 1.96 N", "about two newtons"; rotor 1 lever (−a, +a, 0) → L < 0, M > 0; equal thrusts: lever sum 0, Σs_i = 0; tumble J = diag(4, 7, 10)·10⁻³, ω0 = (3, 0.5, 1.5): |H_N| and E_rot relative change 2.3·10⁻¹² and 5.6·10⁻¹² (< 1e-8 on screen), vector H_N = A(q)ᵀJω constant to 3·10⁻¹², ω ranges x 1.84..3.04, y −2.58..2.58, z −1.53..1.50 (all swing > 1 rad/s, |ω| < 4), H²/(2E) = 6.33·10⁻³, 0.67·10⁻³ below J2 (minor-axis tumble, not the notebook's intermediate-axis case); RK4 errors after 2 s vs 0.5 ms reference: ratios 16.02, 16.02 → "÷ 16.0", "÷ 16.0".
Conventions: the lecture uses the lesson's (lessons/m10/L1_sixdof_model.md, "Frames"): N = NED, g = +g e3, h = −z; B = FRD at the CoM; q = q_BN scalar last, ω = rate of B relative to N in B (M&C p. 71, ω^{GF}_G). Side views checked right-handed (looking west: north right, east out of the screen, z down; FRD: forward right, right wing out, z down). Top view = seen from above (z_B into the screen): screen-CCW arcs on rotors 1, 2 and screen-CW arcs on 3, 4 match the lesson; positive yaw about +z down = clockwise seen from above. Rear view (looking north): right side down tilts the thrust to the east. Same as the lesson; Euler and kinematics equations same as M&C Eqs. (3.81), (3.18).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module ten. In Module nine, a convex solver planned a landing for a point mass" | WRONG (screen caption only) | Survey p. 34 (image): in a 3-year 7-flight test campaign, the Masten Xombie sounding rocket demonstrated onboard real-time optimization; G-FOLD solves a tailored Problem 63: narration CONFIRMED. But the caption "Masten test rocket · 7 flights" sits directly under the generic point-mass sketch (trajectory, dot, pad) and reads as a label of that picture | Separate the caption from the sketch and mark the sketch: e.g. caption "later flown on: Masten test rocket, 7 flights" in its own place (not under the pad), and "Module 9: a point (sketch)" |
| 2 | "The same survey names the limit. A three DOF plan cannot include attitude constraints" | CONFIRMED | p. 34: 3-DoF PDG cannot include attitude constraints other than those on the thrust vector, "an attitude proxy"; an extensive simulation campaign is required to validate the trajectory on a "fundamentally 6-DoF lander" | none (optional: the picture is a quadrotor while the narration says "lander"; the label "a real vehicle" keeps it generic) |
| 3 | "This is Module ten, lesson one. Modules two, seven and nine" | OK-uncited | course map; lesson "Why one more simulator"; L2 closes the loops | none |
| 4 | "First, a look back. The thrust ring with a hole is not convex" | CONFIRMED | p. 20 (image) Eqs. (37)–(38): lower bound nonconvex, lossless convexification with slack, lifted set convex; p. 34 Fig. 11 (b): 3-DoF thrust-only profile max–min–max. Screen ρ1 ≤ ‖T‖ ≤ ρ2; ‖T‖ ≤ Γ, ρ1 ≤ Γ ≤ ρ2 = M09 L3 notation | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Every source picks its own axes. Markley and Crassidis warn you" | CONFIRMED | M&C p. 55: the reader consulting any source should be careful to understand its conventions | none |
| 8 | "The world frame N is north, east, down" | CONFIRMED | lesson "Frames" (course definition): g = +g e3, h = −z, 1 m up is z = −1. Picture right-handed | none |
| 9 | "The body frame B is forward, right, down" | CONFIRMED | lesson "Frames"; M&C p. 55: roll about the axis closest to the direction of motion (1), yaw about the axis closest to local gravity (3), pitch the remaining one (2) | none |
| 10 | "Watch out for this trap. A quadrotor paper from Zurich" | CONFIRMED | Faessler p. 2 (image) §II: gravity "in the −z_W direction", Fig. 2 z_W up; Eq. (2) v̇ = −g z_W + c z_B − …: screen correct; p. 1: Univ. of Zurich / ETH Zurich, arXiv v3 2018 | none |
| 11 | "Time for a quick check. Your drone climbs two meters" | OK-uncited | question | none |
| 12 | "It shrinks. z goes from zero to minus two" | OK-uncited | h = −z (lesson); 0 → −2 | none (layout, see below) |
| 13 | "In north, east, down, up is minus z" (key) | OK-uncited | repeats #8 | none |
| 14 | "The state holds thirteen numbers" | CONFIRMED | lesson "The state and the equations"; M&C p. 71: rate vector of A_GF is ω^{GF}_G. 3 + 3 + 4 + 3 = 13 | none |
| 15 | "Newton's law holds in an inertial frame" | CONFIRMED | M&C p. 79: "in an inertial frame, we have F_I = M v̇"; footnote: Eq. (3.58) only in a non-rotating frame; p. 70 Eq. (3.15): centripetal and Coriolis terms of a rotating frame. Treating N as inertial = lesson. Screen ṗ = v, v̇ = g e3 + F_N/m = lesson | none |
| 16 | "Each rotor pushes along minus z of the body" | CONFIRMED | lesson: F_B = [0, 0, −T]ᵀ; direction of the rotation left to the learner, grader tests the wrong one. Screen "F_N = ?" | none |
| 17 | "For the rotation, use the body frame. There, the inertia J is constant" | CONFIRMED | M&C p. 84 (image): external torques "more easily computed in the body frame", Eqs. (3.79d), (3.80), (3.81); p. 71 Eq. (3.18). Screen Jω̇ = τ − ω×Jω = J·Eq. (3.81) (L_B → τ); q̇ = ½[ω;0]⊗q = Eq. (3.18). "J constant in B" is on pp. 80–81 (rigid body: r_B constant; MOI expressed in the body frame "because it is constant in that frame"), not in the cite | none (optional: add "§3.3.2, pp. 80–81" to the cite) |
| 18 | "In plain words, translation lives in N, and rotation lives in B" | OK-uncited | restates #15–#17 (lesson) | none |
| 19 | "This model leaves out air drag, motor dynamics, rotor gyroscopic torques and ground effect" | UNSUPPORTED ("They are real", sentence 2) | lesson: the model has none of the four: CONFIRMED. Faessler p. 2 Eq. (2) (rotor drag D, A, B) and Eq. (4) (τ_g "gyroscopic torques from the propellers"): CONFIRMED for those two. "They are real" covers all four; no cited source treats motor dynamics or ground effect (the lesson says only rotor drag and propeller gyroscopic torques are real effects, citing Faessler) | "This model leaves out air drag, motor dynamics, rotor gyroscopic torques and ground effect. Two of them are real effects in a Zurich paper. It models rotor drag, and the gyroscopic torques of the propellers." |
| 20 | "Before I show it. You release the drone at hover thrust" | OK-uncited | question | none |
| 21 | "Let's compute it. Nothing pulls it back" | OK-uncited | computed: 0.770 m east and 6.7 mm lower after 3 s (closed form, matches the code's RK4); "tilt drawn 12× larger" captioned; tilt and thrust lean east for right side down (correct) | none |
| 22 | "In plain words, a drone has no wing to push it sideways" | CONFIRMED | lesson: forces in the model are F_B = [0, 0, −T]ᵀ and gravity, no drag | none (optional: "In this model, its only forces are…") |
| 23 | "Translation and rotation are coupled" (key) | CONFIRMED | lesson "Why one more simulator": to move, the vehicle must first tilt | none |
| 24 | "Your vehicle is a quad X. Rotor one is front right" | CONFIRMED | lesson table: 1 (+a,+a) front right, 2 (−a,−a) rear left, 3 (+a,−a) front left, 4 (−a,+a) rear right, a = l/√2 | none (layout, see below) |
| 25 | "Rotors one and two turn counter clockwise, seen from above" | CONFIRMED | lesson "Rotors and the mixer"; f_i ≥ 0 along −z_B. Arc directions on screen checked | none |
| 26 | "Each rotor makes two torques. The first is the lever" | WRONG (sentence 5 and the label "internal torque, as for a reaction wheel") | Lever r_i × [0,0,−f_i]ᵀ and reaction s_i c_τ f_i e3: lesson, screen formula = lesson. But M&C p. 99 (image, the cited source) defines internal (momentum-exchange) torques as exchanging angular momentum between parts "without a change in the net system momentum". In this model the reaction term is part of τ in Jω̇ = τ − ω×Jω and changes H_N (the lecture's own test 3 needs τ = 0 for H_N to stay constant). The steady yaw torque on the vehicle comes from the air drag on the propeller, i.e. it acts as an external torque on the whole vehicle. The lesson (Rotors and the mixer) has the same sentence | Narration: "The second is a reaction. The motor drives the propeller against the air drag, and the motor pushes back on the body. So the body is turned the other way." Remove the screen text "internal torque, as for a reaction wheel" (e.g. "drag on the propeller, motor pushes the body back"). Drop "M&C §3.3.5, p. 99" from this cite and from the recap cite (#50). Report the lesson sentence to the tool owner |
| 27 | "Rotor one spins counter clockwise. So the body feels a clockwise torque" | CONFIRMED | lesson; right-hand rule about +z_B (down): positive = clockwise seen from above; s1 = +1 | none |
| 28 | "Before I show it. Only rotor one pushes" | OK-uncited | question | none |
| 29 | "Let's take the cross product. The right front corner goes up" | CONFIRMED | lesson sanity check: rolls left (L < 0), nose up (M > 0); computed r1 × [0,0,−1]ᵀ = (−a, a, 0) | none |
| 30 | "Stack the total thrust and the three torques" | CONFIRMED | lesson: [T, L, M, N]ᵀ = B f, B ∈ ℝ⁴ˣ⁴, column by column, D1 asks for one row. "B = ?" | none |
| 31 | "B is invertible. So Lesson two can also go backwards" | CONFIRMED | lesson: B invertible, allocation in Lesson 2 | none |
| 32 | "Time for a quick check. All four rotors push equally" | OK-uncited | question | none |
| 33 | "Zero. The lever torques of opposite rotors cancel" | CONFIRMED | lesson test 3 "Equal thrusts give zero torque"; computed (lever sum 0, Σs_i = 0); dashed pairs 1–2 and 3–4 are the opposite rotors | none |
| 34 | "Equal thrusts give pure thrust, and no torque" (key) | OK-uncited | repeats #33 | none |
| 35 | "You do not have flight data yet. But physics gives exact answers" | UNSUPPORTED (sentence 3: "studied", "in a similar way") | Gundy-Burlet abstract (text): LADEE "will orbit the moon in order to measure" the lunar dust environment (paper written before launch); §II p. 2: the spacecraft simulation (GSSE) was developed to develop and test the flight software; §VI p. 5: requirements document comparison of the simulation with analysis or similar simulation or test results; "depending on the type of model, refinement studies, sensitivity analyses, comparison with analysis, … or outside recognized tools" (sentence 4: CONFIRMED). The source does not say these checks are "similar" to exact answers in special cases (refinement studies and outside tools are not), and does not report what the mission did | "A NASA moon mission, built to study lunar dust, documented how it checked its spacecraft simulation." (keep sentence 4) |
| 36 | "Test one is equilibrium. Level, with every rotor at m g over four" | CONFIRMED | lesson test 1; 0.8 kg → 1.962 N (computed) | none (layout, see below) |
| 37 | "Test two is free fall" | CONFIRMED | lesson test 2: v̇ = g e3 at every attitude | none (layout, see below) |
| 38 | "With the rotors off, the total energy stays constant too" | CONFIRMED | lesson test 3: E = ½m‖v‖² + ½ωᵀJω − m g z constant with rotors off | none |
| 39 | "Time for a quick check. Why does m g z carry a minus sign?" | OK-uncited | question | none |
| 40 | "Because z points down. As the drone falls, z grows" | CONFIRMED | lesson "Frames" (z down, h = −z) and test 3; screen "falls: z grows, m g z grows" consistent with "−m g z drops" | none |
| 41 | "In north, east, down, falling means z grows" (key) | OK-uncited | repeats #40 | none |
| 42 | "Test three is conservation. With equal thrusts, there is no torque" | CONFIRMED | M&C p. 79 Eq. (3.58) Ḣ_I = L_I; p. 84 §3.3.3.1: H_I constant without external torques; p. 83 Eq. (3.77) Ė_k = ω·L = 0 | none |
| 43 | "Let's simulate a tumble. The three body rates swing back and forth" | OK-uncited | computed (see header). The plot shows only the magnitude |H_N|, which is frame-independent (|Jω|); it does not exercise q | none (optional: plot the three components of A(q)ᵀJω; computed flat to 3·10⁻¹², and it then matches "the angular momentum, seen in N") |
| 44 | "Your step function uses RK4, with each rotor's thrust held constant" | CONFIRMED | lesson "Integration": RK4, thrusts held over the step, normalise q, the grader checks that 4 ms is accurate enough (stated in the lesson) | none |
| 45 | "Before I show it. You cut the RK4 step in half" | OK-uncited | question | none |
| 46 | "RK4 has a fourth order global error" | CONFIRMED | Vallado p. 529 (image): RK4 truncation error O(h⁵); a fourth-order method has fifth-order local and fourth-order global error; 2⁴ = 16 (lesson). Ratios 16.0, 16.0 recomputed | none (layout, see below) |
| 47 | "Test five compares with an independent model" | UNSUPPORTED (screen label "needs real flight data") | lesson test 5; Gundy-Burlet §III p. 3: verification = how well the computational model reflects the governing equations, validation = how well it reflects reality (CONFIRMED). The narration says "data from the real vehicle" (lesson); the screen narrows it to flight data, which neither source says | Screen: "needs data from the real vehicle" |
| 48 | "Verify first, with exact answers. Validate later" (key) | OK-uncited | restates #47 | none |
| 49 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 50 | "Write the frames down first. In north, east, down, up is minus z" (recap, key) | CONFIRMED | repeats #7–#8, #14, #23, #26 (lever + reaction only, no "internal"), #30, #36–#47 | Drop "§3.3.5, p. 99" from the cite with #26 (layout, see below) |
| 51 | "Next, open the lesson notebook. Write the five functions" | OK-uncited | lesson "Do it": five functions; `gnclab check m10.L1`, D1, D2, `gnclab drill m10.L1` | none |

## Counts (51 blocks)

- CONFIRMED: 27 (2, 4, 7, 8, 9, 10, 14, 15, 16, 17, 22, 23, 24, 25, 27, 29, 30, 31, 33, 36, 37, 38, 40, 42, 44, 46, 50)
- WRONG: 2 (#1 Masten caption under the generic point-mass sketch; #26 reaction torque called an internal torque like a reaction wheel)
- UNSUPPORTED: 3 (#19 "They are real" for all four effects; #35 "studied", "in a similar way"; #47 screen "needs real flight data")
- OK-uncited: 19 (3, 5, 6, 11, 12, 13, 18, 20, 21, 28, 32, 34, 39, 41, 43, 45, 48, 49, 51)

Total 27 + 2 + 3 + 19 = 51.

## On-screen formulas and numbers

All correct: ρ1 ≤ ‖T‖ ≤ ρ2; ‖T‖ ≤ Γ, ρ1 ≤ Γ ≤ ρ2; max·min·max (sketch); g = +g e3; h = −z; 1 m up: z = −1 m; v̇ = +g e3 + … vs v̇ = −g z_W + … (Faessler Eq. 2); z = 0 → −2 m; state table and 3 + 3 + 4 + 3 = 13; ṗ = v, v̇ = g e3 + F_N/m; F_B = [0, 0, −T]ᵀ; F_N = ?; Jω̇ = τ − ω×Jω; q̇ = ½[ω;0]⊗q; 77 cm sideways, 7 mm lower; rotor table and a = l/√2; f_i ≥ 0 along −z_B; τ_i = r_i×[0,0,−f_i]ᵀ + s_i c_τ f_i e3; z down: N > 0; L < 0 rolls left, M > 0 nose up; [T; L; M; N] = B f, B = ?; f1 = f2 = f3 = f4 → τ = 0; f_i = mg/4, 0.8 kg → 1.96 N; v̇ = g e3; E = ½m‖v‖² + ½ωᵀJω − m g z; relative change < 1e-8; ÷16.0, ÷16.0; 16, 8, 4 ms. Only text issues: #1 caption, #26 "internal torque" label, #47 "flight data".

## Frame review (one frame at the end of each block, contact sheets; zoomed crops where needed)

- 0.0–28.9 s (#1–#2): "Masten test rocket · 7 flights" placed under the point-mass sketch (see #1).
- 128.3–135.4 s (#12–#13): "z = −2 m" overlaps the right rotor disc of the climbed drone. Cause: z2_ is centred on the old "z = 0" label but is wider. Fix: `z2_.next_to(drone, RIGHT, buff=0.35)` after the move.
- 174.7–194.0 s (#17–#18): the ω arc (radius 1.9) runs through the left and lower rotor discs after the 40° turn; the arrowhead sits on the lower disc. Fix: radius about 2.3, or smaller top view.
- 246.6–295.4 s (#24–#27): the yellow arm line l is drawn over the hub and through the "1" in rotor 1. Fix: put the arm under the discs and hub (z-index) or end it at the disc edge.
- 228.6–245.7 s (#21–#23): the 0 s and 1 s drones overlap (true data, 8.6 cm apart). Acceptable; optional: show 0, 2, 3 s only.
- 370.4–389.9 s (#36–#37): f_i = mg/4 uses \tfrac; numerator and denominator are small on a phone. Optional: `\frac` or "mg / 4".
- 383.2–389.9 s (#37): the free-fall drone, turned to vertical, puts its upper rotor disc over the title "2 · free fall". Fix: move fc down about 0.6 or end the turn at a smaller angle.
- 460.4–470.1 s (#46): each "÷16.0" almost touches the right edge of the taller bar, so the pair it belongs to is unclear. Fix: centre it over the gap, above both bars.
- 497.6–515.0 s (#50): recap "mixer B" caption touches the lower spin arcs; the upper arcs nearly touch "3+3+4+3 = 13". Fix: smaller mixer thumbnail or lower caption.
- No clipped text, no curve clipped by an axis (ω curves within ±3.1 rad/s of a ±4 rad/s axis). Long silences (2.7–3.8 s at 124.6, 213.0, 300.3, 338.4, 402.5, 457.7 s) are the planned question pauses; recap gaps 0.9 s and 0.8 s.

## Listen check (faster-whisper small.en on the cut clips)

Heard correctly: Masten ("Mastin", same sound), Markley and Crassidis ("Crassides", same sound), Zurich, Coriolis, centripetal, gyroscopic, quad X, root two ("route two", same sound), counter clockwise, reaction wheel, refinement studies, RK4, four millisecond, D one. No word needs a PHONON_RESPELL entry. The take warning "hiccup at 2.39 s" in #35 is not audible in the transcript.

## Examiner rule (drills m10.mixer, m10.hover, m10.euler-eq; derivations D1, D2; notebook prediction)

No spoiler found. Not shown or spoken: any row, column or entry of B or the roll/pitch/yaw torque in f1..f4 (D1, m10.mixer); the tilt–acceleration relation or the D2 result (the slide example uses T = mg with roll, shows only the computed distance); the direction of the rotation F_B → F_N ("F_N = ?"); allocation formulas; the answer to the notebook's intermediate-axis prediction (the tumble is a minor-axis case, H²/2E below J2, ω_x keeps its sign). Shown at the level of the lesson's Read section only: the τ_i formula, the rotor table, the rotor-1 sign check, f_i = mg/4 (the 0.8 kg → 1.96 N example is the m10.hover per-rotor computation, but the lesson states the formula), Euler's equation, and the two grader facts that the lesson states.

## Claims table

Consistent in count with the lecture (32 cited blocks; row numbering skips 12, harmless). Row 17 must drop "internal (momentum-exchange) torque" and M&C p. 99 with #26. Row 14 needs "two of them" with #19. Row 23 needs "built to study", "documented how it checked" with #35. Row 28 / the screen list: "needs data from the real vehicle" with #47. Its m09 note is right: Fig. 11 is printed on p. 34 (image).

## Lesson vs. book

lessons/m10/L1_sixdof_model.md, "Rotors and the mixer": "an internal torque, as for a reaction wheel: M&C §3.3.5" disagrees with M&C p. 99 (internal torques do not change the net system momentum), while the model puts this term into τ. Report to the tool owner; not changed here.

## Optional points

- #2: the picture is a quadrotor; the narration says "lander".
- #17: add M&C §3.3.2, pp. 80–81 for "J is constant in B".
- #22: "In this model, its only forces are the thrust and gravity."
- #43: plot the components of A(q)ᵀJω instead of |H_N|.
