# Verification v1: m07.L5 "Cascaded loops and allocation"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m07/L5_cascade_allocation.py (52 `say` blocks; 36 cited, 16 uncited). Render checked: lectures_v4/m07/L5.mp4 (507.3 s, built 07:31 from the .py of 07:23; all 52 narration texts in L5.json match the source; renderer: 0 visual findings, 0 style and 0 take warnings).
Claims table lectures/m07/L5_cascade_allocation.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: FBS (Åström & Murray, 2nd ed., PDF in scratchpad src/open/fbs) pp. 1-16, 1-17, 12-3, 12-4, 12-13, 12-27, 12-28; M&C p. 440 (section heading checked in the text layer: §12.2.1.1 starts p. 438, no later subsection before p. 440); Lee et al. (arXiv:1003.2005v4, PDF pages) pp. 2, 7, text p. 1; Demirbilek (arXiv:2202.07021, PDF pages) pp. 1, 2. Searched the other open sources in src/open/ for a statement of the rotor reaction torque: none found.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v75/chk.py, own code, not importing the lecture: scipy brentq for the crossover, scipy.signal.step of k ω_i/(s² + ω_i s + k ω_i) instead of the lecture's RK4, own mixer typed from the lesson table with r_i × (0, 0, −T_i)): √2 σ/Δt = 14.14°/s (sample, seed 3: 14.56°/s), 5π = 15.71°/s, max |differenced rate| 57.5°/s < 60 (plot range); ω_c = 3.980 rad/s for k = 4, ω_i = 40; step overshoot 0 %, 4.32 %, 16.30 % for ω_i = 10k, 2k, k (all curves < 1.3, final value 1); 0.315/8.004e-3 = 39.36, 0.315/0.008 = 39.4; Lee "+" layout with equal per-motor margin: roll 2dΔ vs yaw 4c_τf Δ, ratio 19.7; allocation: full command (5.36, 6.77, 3.08, 2.80) N, without yaw (3.79, 5.21, 4.64, 4.36) N, α = 0.507, result (4.59, 6.00, 3.85, 3.57) N, achieved T = 18, τ_x = 0.15, τ_y = −0.10, τ_z = 0.051 N m.
Conventions: the lecture uses the lesson's: body FRD, motors 1..4 at (+d,+d), (−d,−d), (+d,−d), (−d,+d), d = l/√2, 1 and 2 counter-clockwise, 3 and 4 clockwise seen from above (screen: x up, y right, z into the page = seen from above, correct), thrust along −z (out of the page, correct), k_yaw for Lee's c_τf, k for k_att, inner loop modelled as ω_i/(s + ω_i). The one-axis diagram omits the lesson's motor lag 1/(τ_m s + 1) (simplification, not stated; acceptable). Same symbols as lessons/m07/L5_cascade_allocation.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module seven, lesson five. A typical electrical drive in Feedback Systems" | CONFIRMED | FBS p. 1-16: "a typical example is the electrical drive system" of Fig. 1.13, "three cascaded loops", innermost current loop, middle velocity loop, outer position loop; p. 1-17 Fig. 1.13. Nested sketch and caption are generic | none |
| 2 | "The book calls such nested loops common" | CONFIRMED | FBS p. 1-16: the architecture with nested loops "is common"; it simplifies design, commissioning and operation | none |
| 3 | "This is the last lesson of the control module" | OK-uncited | course map; m07 has L1–L5; Module 10 = 6-DOF integration with m10.mixer and m10.cascade (gnclab/content/m10.py) | none |
| 4 | "First, a short look back. The PD law is a spring on the error" | CONFIRMED | M&C p. 290 Eq. (7.7), p. 291 Eq. (7.12) (pages checked in the m07.L4 verification); lesson L4 lines 121–123: the proof does not cover a saturated loop, "a limit on the commanded rate (Lesson 5)" is an option | none (optional: "that proof" has no antecedent in this lecture; say "outside the energy proof of lesson four") |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives 1–3 | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Picture your drone in a gust" | OK-uncited | scenario; L4 recap | none |
| 8 | "Here is the split. The outer loop compares the attitude" | CONFIRMED | FBS p. 1-17 Fig. 1.13: each loop's output sets the setpoint of the next inner loop; attitude/rate split = lesson L5 diagram | none |
| 9 | "Why use two loops? First, a gyro measures the rate directly" | CONFIRMED | M&C p. 440: derivative information "either through gyros or by taking a finite difference of the attitude"; a finite difference "amplifies noise since higher frequencies are amplified" | none |
| 10 | "Let's compute it. The attitude has only zero point zero five degrees" | OK-uncited | computed 14.1°/s (sample 14.6), peak 15.7 → 16 | none |
| 11 | "In plain words, a difference boosts fast jitter" | UNSUPPORTED (sentence 3) | Sentences 1–2: M&C p. 440 (higher frequencies amplified, |s| rises 20 dB per decade): CONFIRMED. "so the inner loop gets a clean rate": p. 440 says only that gyros avoid the differencing and that tight pointing needs "high quality gyros"; it never calls the gyro rate clean (gyros have their own noise) | "A gyro skips that step, so the inner loop gets a rate without that boost." |
| 12 | "Second, a well designed inner loop simply follows its command" | CONFIRMED | FBS p. 1-17: with a well-designed current controller the current follows its setpoint, and the next loop sees "approximately an integrator"; analogy stated as such ("the same point for the motor drive") | none |
| 13 | "Third, you can tune the loops one at a time" | CONFIRMED | FBS p. 1-17: "tuned sequentially starting with the inner loop"; rate mode on a test stand = lesson L5 | none |
| 14 | "Time for a quick check. What does the outer loop send" | OK-uncited | question | none |
| 15 | "It sends a rate command, omega command" | CONFIRMED | lesson L5 diagram; FBS Fig. 1.13 (outer loop sets the inner setpoint) | none |
| 16 | "The inner loop holds the rate, and it is fast" (key) | CONFIRMED | lesson L5; FBS p. 12-27: inner (roll) loop follows its reference "quickly", assumed fast relative to the outer bandwidth | none |
| 17 | "How much faster must the inner loop be? Start with the closed inner loop" | CONFIRMED | FBS p. 12-3 Eq. (12.2) T = PC/(1 + PC); p. 12-13: L = PC. Screen T_in = L_in/(1 + L_in) correct | none |
| 18 | "When the loop gain is large, the closed inner loop is almost exactly one" | CONFIRMED | FBS p. 12-4: PC → ∞ gives T → 1, PC → 0 at large s gives T → 0; p. 12-13 Fig. 12.8 (large L: good tracking; T falls at high frequency) | none |
| 19 | "Now close the outer loop with a gain k" | CONFIRMED | lesson L5 "Bandwidth separation"; FBS p. 1-17 (integrator approximation); |k/(jω)| = 1 at ω = k (computed) | none |
| 20 | "Let's compute it with the real lag" | OK-uncited | computed ω_c = 3.98 | none |
| 21 | "Put simply, a fast inner loop leaves the outer design with one gain" | CONFIRMED | lesson L5: the simple picture holds only if the outer crossover is well below the inner one | none |
| 22 | "Before I show it. What happens when the inner loop is barely faster?" | OK-uncited | question | none |
| 23 | "Let's simulate it, with the inner loop as a first order lag" | CONFIRMED | lesson L5 (model ω_i/(s + ω_i)); computed 0 %, 4.3 %, 16.3 % overshoot, no numbers shown | none |
| 24 | "The two loops start to fight. The damping falls" | CONFIRMED | lesson L5: "Its damping ratio (D8) falls as k_att approaches ω_i"; D8 only named | none |
| 25 | "Feedback Systems designs an inner loop with ten times the bandwidth" | UNSUPPORTED (general claim from one example) | FBS p. 12-28: in Example 12.9 (vectored thrust aircraft) the inner-loop bandwidth is chosen as 10 rad/s, "10 times that of the outer loop"; p. 12-27: the split is used "under the assumption" that the roll dynamics are fast relative to the outer bandwidth (p. 12-28: the approximation "may not be valid" and must be verified). The narration and the screen box "Feedback Systems: inner loop 10 × outer bandwidth" present the one design choice as the book's rule | "In one design example, Feedback Systems gives the inner loop ten times the bandwidth of the outer loop. And it treats the split as valid only when the inner loop is fast compared to the outer one." Screen: "Feedback Systems example:" / "inner loop" / "10 × outer bandwidth" |
| 26 | "Keep the outer loop well below the inner one. Feedback Systems uses a factor of ten" (key) | UNSUPPORTED (same as #25) | FBS pp. 12-27–12-28, one example | "Keep the outer loop well below the inner one. The book's example uses a factor of ten." |
| 27 | "Now for the output side. Your controllers ask for a total thrust" | CONFIRMED | Lee et al. p. 2 Eq. (1): [f; M] is a linear map of (f1..f4); lesson L5 | none |
| 28 | "Here is the workspace layout, seen from above" | CONFIRMED | lesson L5 table (FRD, (±d, ±d), d = l/√2); screen orientation correct (see conventions) | none |
| 29 | "Diagonal motors spin the same way" | CONFIRMED | lesson L5 table; Lee et al. p. 1 "two pairs of counter-rotating rotors"; p. 2: first and third clockwise, second and fourth counterclockwise (opposite rotors share a spin in the "+" layout) | none |
| 30 | "Each thrust pushes up, along minus z" | CONFIRMED | Lee et al. p. 2: thrust of each propeller along −b3, Eq. (1) roll/pitch rows from d; lesson L5 τ_i = r_i × (0, 0, −T_i) (screen verbatim). Product not expanded | none |
| 31 | "Yaw comes from drag. Each rotor needs a shaft torque" | UNSUPPORTED (sentence 2) | "Yaw comes from drag": Demirbilek p. 2, U3 = k(w1² + w3² − w2² − w4²) with k the "aerodrag coefficient": CONFIRMED (not in the cited pages). "Its size is k yaw times the thrust": Lee et al. p. 2, torque "directly proportional to its thrust", τ_i = (−1)^i c_τf f_i: CONFIRMED. "Each rotor needs a shaft torque to turn against the air, and the body feels the opposite torque": no read source states the reaction mechanism or its direction (Lee gives only a sign per rotor; lesson L5 states it without a source); the screen arrows "rotor spin" / "torque on the body" draw it | Either cite a read source for the reaction torque on the body (opposite to the spin), or reword: "Yaw comes from rotor drag. Each rotor makes a drag torque about its axis. Its size is k yaw times the thrust." and keep one arrow labelled "drag torque"; add "Demirbilek §II, p. 2" to the cite |
| 32 | "Why a fixed ratio? Thrust and drag torque both grow with the square" | CONFIRMED | Demirbilek p. 1: "Drag and thrust forces are proportional to the square of the propeller's speed"; p. 2: yaw input U3 = k Σ ±w² (torque ∝ speed²). Sign left to D7 | none (optional: cite "Demirbilek §II, pp. 1–2", since p. 1 says forces) |
| 33 | "Time for a quick check. All four motors give the same thrust" | OK-uncited | question | none |
| 34 | "There is no yaw torque. The two pairs spin in opposite ways" | WRONG (sentence 3) | Sentences 1–2: equal thrusts, two rotors each way → τ_z = 0 (computed for either sign): CONFIRMED. "That is why the diagonals share a spin" does not follow: the cancellation needs two rotors spinning each way, wherever they sit (adjacent same-spin rotors cancel just as well); it is no reason for the diagonal placement | "There is no yaw torque. The two pairs spin in opposite ways, so their drag torques cancel. That is why two rotors spin each way." |
| 35 | "Four thrusts go in. Total thrust and three torques come out" (key) | CONFIRMED | Lee et al. p. 2 Eq. (1) | none |
| 36 | "Here is a question for you. Which axis has the least authority?" | OK-uncited | question | none |
| 37 | "The answer is yaw. Let's check it on one real design" | CONFIRMED | Lee et al. p. 7: parameters "chosen to match a quadrotor UAV described in [23]", d = 0.315 m (p. 2: centre of mass to centre of each rotor), c_τf = 8.004 × 10⁻³ m. Bars drawn to scale (0.25 vs 9.9 scene units, computed) | none |
| 38 | "For the same change in thrust, roll and pitch scale with the distance d" | CONFIRMED | Lee et al. p. 2 Eq. (1): roll/pitch entries ±d, yaw entries ±c_τf per rotor; 0.315/0.008 = 39.4 → 39 (computed); screen ratio correct | none |
| 39 | "Yaw has the least authority, by far. The same thrust change buys you about thirty nine times less torque" (key) | UNSUPPORTED (sentence 2, true only per motor) | Per unit change of ONE motor's thrust: roll d vs yaw c_τf, ratio 39 (Eq. 1). For Lee's "+" vehicle with the same change on every motor, roll uses two rotors (2dΔ) and yaw four (4c_τf Δ): ratio 19.7 (computed). "least authority, by far" holds either way | "Yaw has the least authority, by far. The same change in one motor's thrust gives about thirty nine times less yaw torque than roll torque." |
| 40 | "Motors can only push, and only up to a maximum" | UNSUPPORTED (sentence 1) | lesson L5 states it without a source; Lee et al. p. 2 lets the thrust magnitude take either sign. The box t_min ≤ T_i ≤ t_max is the workspace model (lesson L5) | "In the workspace model, each motor only pushes, and only up to a maximum. So every thrust must stay inside a box, between a minimum and a maximum thrust." |
| 41 | "Let's take the notebook drone. Ask for eighteen newtons" | WRONG (spoiler, see Examiner rule) | numbers CONFIRMED: lesson "See it — with your own code" values (l = 0.125, k = 0.016, 0.3–6 N, T = 18, τ = (0.15, −0.10, τ_z)); full command max 6.77 N > 6, only one motor. But the screen shows the signed τ_z = +0.10 with four bars that a viewer reads as motors 1..4 left to right | see Examiner rule |
| 42 | "Before I show it. Which command do you give up?" | OK-uncited | question | none |
| 43 | "Give up the yaw first. The thrust points along the body's z axis" | CONFIRMED | Lee et al. p. 2: total thrust vector −f R e3 (along body −b3); yaw rotates about that axis; workspace order = lesson L5 | none |
| 44 | "Keep the thrust, the roll and the pitch. Scale only the yaw" | CONFIRMED | lesson L5 allocation step 3 and "a minimum over four motors"; α = 0.507 (computed), largest bar = 6.00 N | none (animation: see Examiner rule) |
| 45 | "In this example, about half of the yaw survives" | OK-uncited | computed: α = 0.507, T, τ_x, τ_y exact | none |
| 46 | "In plain words, the drone still goes where you steer it" | CONFIRMED | lesson L5 (yaw does not change the thrust direction); Lee et al. p. 2 | none |
| 47 | "Time for a quick check. Even zero yaw does not fit" | OK-uncited | question | none |
| 48 | "Roll and pitch, scaled down together by one factor" | CONFIRMED | lesson L5 allocation steps 1–4 (screen list matches) | none |
| 49 | "The yaw gives way first. Roll and pitch give way together" (key) | CONFIRMED | lesson L5 | none |
| 50 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 51 | "The inner loop holds the rate from the gyro" (recap, key) | UNSUPPORTED (sentence 2) | repeats #8–#16, #27–#35, #37–#38, #43–#49: CONFIRMED. "Keep the inner loop about ten times faster, or the damping drops" turns FBS's one example into a rule (as #25); thumbnail caption "inner 10 × faster" likewise | "Keep the inner loop much faster, ten times in the book's example, or the damping drops." Thumbnail: "inner much faster" |
| 52 | "Next, open the lesson notebook. Build the cascade" | OK-uncited | lesson "Do it": cascade_tfs, tune_cascade, mixer_matrix, allocate; `gnclab check m07.L5`, D7, D8 exist | none |

## Counts (52 blocks)

- CONFIRMED: 28 (1, 2, 4, 8, 9, 12, 13, 15, 16, 17, 18, 19, 21, 23, 24, 27, 28, 29, 30, 32, 35, 37, 38, 43, 44, 46, 48, 49)
- WRONG: 2 (#34 "That is why the diagonals share a spin"; #41 signed τ_z with motor-ordered bars, spoiler)
- UNSUPPORTED: 7 (#11 "clean rate"; #25, #26, #51 FBS's one example as a rule; #31 reaction torque without a source; #39 "thirty nine times less torque" per motor only; #40 "Motors can only push")
- OK-uncited: 15 (3, 5, 6, 7, 10, 14, 20, 22, 33, 36, 42, 45, 47, 50, 52)

Total 28 + 2 + 7 + 15 = 52.

## On-screen formulas and numbers

All correct: Fig. 1.13 loop order (current inside, velocity, position); −k_p δq_v − k_d ω, sign(δq4), |τ_i| ≤ τ_max; block diagram θ_ref, k_att, ω_cmd, k_p + k_i/s, τ, 1/(Js), ω, 1/s, θ, gyro, attitude estimate (lesson diagram without the motor lag); σ_θ = 0.05°, 200 Hz → σ_ω ≈ 14°/s, true peak 16°/s; "≈ 1" block; T_in = L_in/(1 + L_in) (Eq. 12.2); |L_in| ≫ 1: T_in ≈ 1; L_out ≈ k/s: ω_c = k; k = 4, ω_i = 40: ω_c = 3.98; |T_in| and |L_out| curves; T_in ≈ ω_i/(s + ω_i); step curves for 10k, 2k, k; τ_i = r_i × (0, 0, −T_i); |τ_z,i| = k_yaw T_i; thrust and drag torque ∝ speed²; τ_z = 0 for equal thrusts; d = 0.315 m, k_yaw = 8 mm, d/k_yaw = 0.315/0.008 ≈ 39; t_max = 6 N, t_min = 0.3 N, T = 18 N, τ = (0.15, −0.10, 0.10) N m; one bar over 6 N; τ_z → α τ_z, α ∈ [0, 1]; after scaling max bar = 6 N; "about half"; allocation steps 1–4. Issues only in labels: "Feedback Systems: … 10 × outer bandwidth" (#25) and "inner 10 × faster" (#51).

## Layout and frame review (rendered L5.mp4, one frame at the end of each say block, 507.3 s; full-resolution crops where needed)

- 250.7–266 s (#25–#26) and 242–250 s (#24): the caption block "Feedback Systems: / inner loop / 10 × outer bandwidth" (and before it "damping: derivation D8") sits on the same line as the x-axis label "t, 3 s", one word space to its right, so it reads "t, 3 s 10 × outer bandwidth"; "Feedback Systems:" starts right above the end of the x axis. Move the box up to the free space under the legend (about y = −1.2, where T_in ≈ ω_i/(s + ω_i) was) and d8 likewise.
- 297.7–309.6 s (#30): the green "T₁" label touches the arrow tip of rotor 1's spin arc, the ⊙ thrust symbol overlaps that arc, and the dashed lever runs through the "1" label. Move the ⊙ and "T₁" about 0.4 further right/down, outside the arc (e.g. p1 + (1.35, −0.35)), and end the lever at the rotor rim.
- 188.8–260 s (#19–#21): the |L_out| curve ends exactly on the x axis at ω = 120 (value 0.0105, axis at 0.01) and looks cut by the axis. End it at ω = 100, or set the plot's lower limit to 10^−2.3.
- 347.9–353.3 s (#35): the question "T₁ = T₂ = T₃ = T₄: τ_z = ?" stays on screen during the key sentence after it was answered. Fade it out together with the answer.
- Recap (476.9–494.8 s): captions "rate inside attitude" / "inner 10 × faster" and "yaw: least authority" / "at the limit: yaw first" are close (about 40–75 px at 1080p) but legible; no change required.
- No clipped text, no text below the phone minimum, nothing outside the frame. Silences longer than 1 s only after the six questions (2.6–3.8 s, planned) and 1.07 s at the chapter change #35 → #36; no 1.3–1.5 s gap between recap blocks.
- Audio (faster-whisper small.en on blocks 1–4, 8–13, 15, 17–21, 23–25, 27–32, 34, 35, 37–39, 41, 43, 44, 48, 51, 52): Feedback Systems, quadrotor, gyro, integrator, crossover, omega i, omega command, delta q four, damping ratio, D seven/D eight, counter clockwise, k yaw, millimeters, newtons, allocator, mixer, bandwidth all heard correctly ("its tuning" transcribed "it's tuning": recogniser spelling). Nothing to add to PHONON_RESPELL.

## Examiner rule (drills m07.cascade, m07.mixer, m07.allocation; derivations D7, D8)

- D8 / m07.cascade: no closed outer loop, polynomial, ω_n or ζ shown or said; step curves without overshoot numbers; "the damping falls as k comes close to ω_i" is the lesson's sentence. No spoiler.
- m07.mixer (hover per motor, motor thrust) / D7 matrix: no mixer rows, inverse or motor formula; no mass, no hover thrust per motor. τ_i = r_i × (0, 0, −T_i) and "opposite to the spin" are given in the lesson. The generic rotor sketch has no frame. No spoiler there.
- m07.allocation: only "about half" and "smallest of four" (lesson level); no α from given limits. No spoiler.
- **WRONG (#41, with the animation in #44): the yaw sign of D7 / Check yourself 2.** The screen shows τ = (0.15, −0.10, 0.10) N m with a positive τ_z and four bars in a row. A viewer reads the bars as motors 1..4 from left to right (the natural order; it is the true order in the code). Then the full command lifts bars 1 and 2, and in #44 scaling the yaw down lowers bars 1 and 2 and raises 3 and 4: this tells which motors speed up for a positive yaw torque, i.e. the sign of the τ_z term of D7. Required: do not show the sign of τ_z, e.g. write the command as "T = 18 N, τ_x = 0.15, τ_y = −0.10 N m, |τ_z| = 0.10 N m" and say "a strong yaw" only (the bars then show just that the two spin pairs move opposite, as the lesson says).

## Claims table

Consistent in count with the lecture (37 numbered rows + 6a, 14a, 34a for 36 cited blocks and the computed examples; 52 clips). Update with the fixes: row 6a ("gyro avoids the step" without "clean"); rows 17, 18 and 37 (FBS factor ten is one example, Example 12.9); row 23 (no source read for the reaction torque on the body; add Demirbilek p. 2 for drag as the cause of yaw); row 24 (p. 1 says forces, p. 2 gives the yaw torque); row 25 (two rotors each way, not "diagonals" as the reason); rows 28–29 (39 is per motor; full-authority ratio for Lee's "+" layout is about 20); row 30 (workspace model, not a general fact).

## Lesson issues (lessons/m07/L5_cascade_allocation.md)

1. "Why a cascade", disturbance sentence. FBS §1.5 p. 1-17 says only that the integrator model "can be used to design the velocity loop so that effects of friction and other disturbances are reduced", and that with a well-designed current loop the next loop sees approximately an integrator. It does not say that the inner loop acts on disturbances "before they reach the outer variable", and it names no gusts, motor mismatch or centre-of-gravity offset. Replace "The inner loop acts on disturbances that enter there (torque disturbances: gusts, motor mismatch, centre of gravity offset) before they reach the outer variable, and the outer loop then sees a simple, nearly ideal "rate actuator" (FBS §1.5, pp. 1-16 to 1-17, for the same idea in a motor drive)." with: "With a well-designed inner loop, the outer loop sees a simple, nearly ideal "rate actuator" followed by an integrator. The inner loop can also be designed to reduce disturbances that enter there (FBS §1.5, p. 1-17, says both for the current and velocity loops of a motor drive)."
2. "Yaw comes from the rotor drag … The body feels the opposite torque. Model: |τ_z,i| = k_yaw T_i, opposite to the spin." No cited source states the reaction torque or its direction (Lee et al. p. 2 give τ_i = (−1)^i c_τf f_i, a sign per rotor; Demirbilek p. 2 gives U3 = k(w1² + w3² − w2² − w4²) with k the "aerodrag coefficient"). Either add a read source for "opposite to the spin", or write: "Model (course choice): |τ_z,i| = k_yaw T_i, opposite to the spin (yaw from rotor drag: Demirbilek §II, p. 2)."
3. Demirbilek citation: p. 1 says drag and thrust FORCES ∝ speed²; the drag torque ∝ speed² is p. 2 (U3). Change "(… e.g. Demirbilek, arXiv:2202.07021, §II)" to "(… e.g. Demirbilek, arXiv:2202.07021, §II, pp. 1–2)".
4. "Diagonally opposite rotors spin the same way, so the reaction torques of the two pairs cancel in hover." The cancellation needs two rotors each way, not the diagonal placement. Write: "Two rotors spin each way, so the reaction torques cancel in hover; diagonally opposite rotors share a spin."
5. "FBS (§12.6) designs an inner loop with 10 times the bandwidth of the outer loop, and notes that the inner/outer split is valid only if the inner loop is fast relative to the outer one." Write: "In Example 12.9 (FBS §12.6, pp. 12-27–12-28) the inner loop gets 10 times the bandwidth of the outer loop, and the split relies on the assumption that the inner loop is fast relative to the outer one (the book says this must be verified)."
6. "Motors can only push, and only up to a maximum" (Allocation with limits) has no source (Lee et al. allow a thrust of either sign). Write: "In the workspace model, motors only push, and only up to a maximum: …".
7. PX4 statements (Controller Diagrams, Airframes Reference, MC_YAW_WEIGHT, Airmode) could not be checked: docs.px4.io is not reachable from this environment. The lecture does not use them.

## Optional points

- #4: "that proof" → "the energy proof of lesson four".
- #32: cite Demirbilek §II, pp. 1–2.
- #8–#16: the gust picture (#7) is never resolved; fine as motivation, but the lecture makes no disturbance claim (correctly, see lesson issue 1).

## Changes 2026-12-15 (source audit)

- SRC-V07-03: symbol clash fixed. The workspace slide keeps d = l/√2 (X layout). The yaw
  slides now write Lee et al.'s centre-to-rotor distance as the arm l: label "arm l = 0.315 m",
  ratio "l / k_yaw = 0.315/0.008 ≈ 39", caption "Lee et al.: a plus-layout quadrotor, drawn to
  scale"; narration "For the same change in thrust on this plus layout, roll and pitch scale
  with the whole arm, l." Source: Lee et al. §II, p. 2, Eq. (1) (rotors on b₁, b₂: the roll and
  pitch rows use d = centre-to-rotor distance; text layer read), §VII, p. 7 (values). The
  number 39 is unchanged (assert kept); on an X layout the lever would be l/√2 (ratio 27.8),
  which the lecture does not claim. The lesson text still writes "d = 0.315 m" for Lee's arm
  (noted in the sources file for the owner).
- SRC-V07-04: the drag-torque sketch no longer uses the layout's spin colours: rotor outline
  grey, the "drag torque" arc white with tips at both ends (axis only, no direction), so it
  gives no hint for the sign that D7 needs. The unused spin arc was removed. Narration
  unchanged.
