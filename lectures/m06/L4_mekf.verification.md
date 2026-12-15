# Verification v1: m06.L4 "Multiplicative EKF for attitude"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m06/L4_mekf.py (49 `say` blocks; 35 cited, 14 uncited). Render checked: scratchpad `lectures_v4/m06/L4.mp4` + `.json` (526.6 s, rendered 17:47 after the last edit of the .py at 17:16; 0 visual findings, 0 style warnings, 6 long silences = the 6 intended think pauses after #8, #14, #22, #31, #37, #42; 1 take warning, "Shuster", see #30).
Claims table lectures/m06/L4_mekf.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 143, 144, 184, 188, 206, 207, 237, 238, 239, 240, 241, 242, 243, 245, 246, 249, 251, 254, 255, 256, 257, 258, 466; Markley et al. 2005 (NTRS 20050212421) pp. 6, 7, 27 of 32; Chen et al. 2023 (arXiv:2306.07225) pp. 6, 7. Text layer: Markley et al. 2005 (searched for SPARS, Multimission, "method of choice"); lessons/m06/L1_ekf.md (NEES section), L3_wahba.md, L4_mekf.md.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m06L4/chk/: chk1.py own scalar-last quaternion algebra typed from M&C Eqs. 2.82a/2.125, own Φ11/Φ12 typed from Eq. 6.83b/c; chk2.py reads the lecture's simulation arrays and derives the spoken quantities; chk3.py/chk3b.py an independent MEKF: analytic H = [[b̂×] 0] (Eq. 6.53/Table 6.3), closed-form Φ (6.83), Q_d by quadrature of Eq. 6.84, Rodrigues reset (6.27–6.28), short-form P update): ‖q̂ + Kν‖ = 1.0484 → 1.05 (q̂4 = 0.8426); λmax/λmin of the 4×4 covariance of unit quaternions with isotropic per-axis errors: analytic small-angle 87.5 (10°) and 8 754 (1°), own sampling 88.1 and 8 755, lecture 88.1 and 8 846 → "≈ 90", "≈ 9 000"; ∠(b, b̂) = 0.956° → 1.0° (noise-free 0.66°); Φ12 → −IΔt for small ω̂, Φ11 orthogonal; start attitude error ‖(5, −3, 4)°‖ = 7.07°; max |e|/σ over the run = 2.96; σ(δθ1) 0.48° → 0.20° (×2.4); bias error max over all three axes: 0.091 (10 s), 0.033 (20 s), 0.016 (50 s), 0.0035 deg/s (200 s), below 0.05 deg/s from 16.0 s on (third axis at 20 s: 0.125 vs true 0.097 deg/s); band [χ²₀.₀₂₅(90), χ²₀.₉₇₅(90)]/15 = [4.38, 7.88] → [4.4, 7.9]; lecture average NEES: mean 5.51, 89.7 % of steps inside, 8.9 % below, 1.5 % above. Own MEKF on the same seeds (100–114): mean 5.51, 89.6 % inside, 8.9 % below (the same random draws give the same result, so the lecture's filter is confirmed); seeds 500, 700, 900: mean 6.54/6.10/5.72, 96–98 % inside. K_β = P_βθ H_θᵀ(HPHᵀ + R)⁻¹ checked as the block product of Table 6.3's gain with H = [H_θ 0].
Conventions: the lecture uses the lesson's: q_true = δq(δθ) ⊗ q̂ (M&C Eq. 6.11, δϑ written δθ), δq ≈ [δθ/2; 1] (6.16), δθ in body axes (p. 239), Δx = [δθ; Δβ], Δβ = β_true − β̂ (6.12), ω̂ = ω̃ − β̂ (Table 6.3, M&C's measured ω written ω̃), δθ̇ = −[ω̂×]δθ − Δβ − η_v, Δβ̇ = η_u (F, G of Eq. 6.82), P⁻ = ΦP⁺Φᵀ + Q_d (Eq. 12.131 with Υ = I), b = A(q_true) r + v, b̂ = A(q̂⁻) r (6.51), reset Eqs. 6.23, 6.27–6.28. Same as lessons/m06/L4_mekf.md. The scene code's scipy use (active, A_BN = Rᵀ) is consistent with Eq. 6.13 (asserted in the code, re-derived in chk1.py).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module six, lesson four. Today the gyro, the vector sensors and the snapshot solution come together" | CONFIRMED | p.239 (image): "multiplicative EKF (MEKF)". The snapshot solution enters the course's MEKF as the initialiser (lesson "Initialise with Lesson 3: q-method"); the chips show gyro → vectors → one filter | none (optional: the lecture never says where the snapshot enters; "...and the snapshot solution, which starts it, come together") |
| 2 | "The idea was first applied more than half a century ago, in an attitude reference system called Spars" | WRONG (citation location) | M&C p.239 (image): "This idea was first applied to the Space Precision Attitude Reference System (SPARS) in 1969, was later developed for NASA's Multimission Modular Spacecraft (MMS) [27], and has been widely applied to a great number of space missions": CONFIRMED; "the idea", "it", never "that filter": correct. Markley et al. p.27 (image), §XII: the EKF, "especially in the form known as the multiplicative extended Kalman filter, remains the method of choice for the great majority of applications": CONFIRMED. But the on-screen cite "Markley et al. 2005, §II.C, p. 6" is wrong: the SPARS/MMS sentence is on p. 7 of 32 (p. 6 ends with Eq. 20). Chips "1969 · SPARS", "NASA MMS", "many missions" fit their boxes (full-size frame) and sit under the "generic sketch" caption | cite "M&C §6.1.3, p. 239; Markley et al. 2005, §II.C, p. 7; §XII, p. 27" (also row 2 and "Lesson text versus book" of the sources file) |
| 3 | "This is lesson four. Lesson one gave you the EKF" | OK-uncited | course map; m06 L1 EKF, L2 sensor models, L3 static attitude, L5 UKF | none |
| 4 | "First, a short look back. Two directions that are not parallel fix the attitude" | CONFIRMED | p.184: two unit vectors determine the attitude, not if parallel or antiparallel; p.188 Eq. (5.23): eigenvector of K for the largest eigenvalue; p.206 Eq. (5.114) F = Σσ⁻²[I − bbᵀ], p.207: each term is the information from one vector (none along b). Thumbnails match | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives | none |
| 6 | "Here is the plan. Five short ideas, then a recap" | OK-uncited | agenda 5 + Recap | none |
| 7 | "Start with the obvious idea. Put the quaternion and the gyro bias into one state, seven numbers" | CONFIRMED | p.237 (image): state vector "that includes the quaternion as four of its components" (Eq. 6.1); with three bias components = 7 (lesson) | none |
| 8 | "Before I show it. The update adds a correction to a unit quaternion" | OK-uncited | question | none |
| 9 | "Let's compute one. The sum has a norm of one point zero five" | CONFIRMED | p.237 Eq. (6.1): q̂⁺ and q̂⁻ cannot both be unit norm "unless there is some special relation"; "the filter update can spoil the normalization". Computed 1.048 → 1.05 | none |
| 10 | "There is a deeper trap. Say you keep the norm at one anyway" | CONFIRMED | p.238 Eqs. (6.6)–(6.8): for a unit-norm (biased) estimator (q_true)ᵀP_qq q_true "becomes very small as the attitude errors become small", covariance "ill-conditioned in that limit"; footnote 2 "But not singular". Ratios ≈ 90 / ≈ 9 000 recomputed | none (optional: the errors are 10° and 1° per axis, the total RMS angle is 17° and 1.7°; label "error 10° per axis") |
| 11 | "The MEKF splits the attitude in two. The estimate is a full unit quaternion" | CONFIRMED | p.239 Eq. (6.11); "global" quaternion and three-component "local" error | none |
| 12 | "To first order, delta q is delta theta over two, with a one at the end" | CONFIRMED | p.241 Eq. (6.16); p.239: δq on the left of q̂ means the error vector is defined in the body reference frame | none |
| 13 | "So the filter never estimates the quaternion itself" (plain) | CONFIRMED | p.239 Eq. (6.12) and "q̂ is not actually part of the EKF"; p.257: "The 6-state EKF"; p.240 (n+3)×(n+3) covariance | none |
| 14 | "Time for a quick check. Which of these are unit quaternions?" | OK-uncited | question | none |
| 15 | "All three are unit quaternions, and the error sits near the identity" (key) | CONFIRMED | p.239: q_true, δq, q̂ "are all properly normalized unit quaternions"; p.239–240 the reset keeps the error quaternion small; p.245 δq̂ = identity during propagation | none |
| 16 | "Between measurements, the gyro drives the estimate. Subtract the estimated bias" | CONFIRMED | p.257 Table 6.3 ω̂ = ω − β̂; math chips ω̃, β̂, ω̂ legible at full size | none |
| 17 | "Then turn the estimated quaternion with omega hat, using the exact constant rate step" | CONFIRMED | p.251 Eqs. (6.60)–(6.61) (constant-rate step); p.143 Eq. (4.31b), p.144 Eq. (4.32b): η_u zero mean, so β̂ stays constant | none |
| 18 | "Many attitude filters use the gyro this way, in place of a dynamics model" | CONFIRMED | p.245: "A great number of attitude filters incorporate gyro information as part of the dynamic model"; p.246: gyro data "may well be much more accurate" than the models of dynamics and torques; "requires much less computation" | none |
| 19 | "And the error state? It starts at zero after every reset, and it stays zero" | CONFIRMED | p.240: error state "identically zero over the propagation step"; p.245 Eq. (6.36); p.466 Eq. (12.131) | none |
| 20 | "To first order, the error obeys these two equations" | CONFIRMED | p.245 Eq. (6.35) with p.258 Eq. (6.82a–c): F = [−[ω̂×] −I; 0 0], G = [−I 0; 0 I] give exactly the screen equations; tags under the right terms | none |
| 21 | "Read off F and G from them. Then propagate P through the transition matrix Phi" | CONFIRMED | p.466 Eq. (12.131) (Υ = I); p.258 Eq. (6.84). Q_d not shown (chip "Q_d: derivation D6", math type legible) | none |
| 22 | "Before I show it. A positive bias error, held for a while" | OK-uncited | question | none |
| 23 | "Watch a cloud of possible errors. Each point with a positive bias error slides" | CONFIRMED | p.258 Eq. (6.83c): Φ12 → −IΔt for small ω̂ (re-derived); cloud starts uncorrelated (cov 0.003), ends at −0.26 (computed); "one axis, no rate, no noise" on screen | none |
| 24 | "The turning term only rotates the error. It never stretches it" (key) | CONFIRMED | p.258: "show that Φ11 is an orthogonal matrix" (verified numerically); Φ12 couples bias into attitude; in the shown cloud the δθ variance grows 0.20 → 0.65 | none (optional: "grows it" holds when attitude and bias are not already positively correlated; "spreads it" is exact for the picture) |
| 25 | "Now a measurement arrives. A sun sensor or a magnetometer gives a unit vector b" | CONFIRMED | p.249 Eqs. (6.48a), (6.51a); p.184: Sun and magnetic-field unit vectors | none |
| 26 | "The filter predicts b hat, the estimated attitude matrix times r" | CONFIRMED | p.249 Eq. (6.51b); computed 0.96° → "1.0°", "one degree apart"; "angle drawn larger" on screen | none |
| 27 | "To first order, the residual is linear in delta theta" | CONFIRMED | p.241 Eq. (6.15); p.249 Eq. (6.52); p.257 Table 6.3 H = [[A(q̂⁻)r×] 0₃ₓ₃]. Only "H_θ: derivation D7" shown | none (optional: b includes v, so "b − b̂ ≈ H_θ δθ + v"; the lesson omits v in the same way) |
| 28 | "The update is the one you know from lesson one" | CONFIRMED | p.243 Eq. (6.24); p.257 Table 6.3 gain | none |
| 29 | "Here is a trap. The noise model R is sigma squared times the identity" | CONFIRMED | p.249: "We often make the simplifying assumption" R_i = σ_i²I₃; errors of unit vectors not isotropic, QMM "should be used instead. But this produces a singular matrix to be inverted"; p.254 Eq. (6.63)–(6.64) null vector; p.184 two independent pieces of information per unit vector | none (optional: "The usual noise model R...", as the book says "often") |
| 30 | "Shuster found a way out. With sigma squared times the identity" | CONFIRMED | p.254: "Malcolm Shuster found a way out of this dilemma"; p.256 Eq. (6.81): QMM "can be effectively replaced by σ²I₃, in the sense that it leads to the same filter that uses the projected measurements in Eq. (6.67)" (two components nearly perpendicular to A r, χ = b̂⁻). Listen check: unprompted Whisper writes "Schuster" (p = 0.88); with the prompt "Malcolm Shuster" it writes "Shuster" (p = 0.54): the two spellings are homophones, the name sounds right. Screen b̂ in math type, legible | none (no respelling needed) |
| 31 | "Time for a quick check. One vector arrives" | OK-uncited | question | none |
| 32 | "Two, the components across the vector" (key) | CONFIRMED | p.256 Eq. (6.81); p.206 Eq. (5.114) [I − bbᵀ] (cite says §5.5.2, p. 207; the interpretation is on p.207, the equation on p.206: acceptable) | none |
| 33 | "After the update, the correction sits in the error state" | CONFIRMED | p.240; p.242 "A reset procedure is used to move the update information..."; Eq. (6.23) | none |
| 34 | "In symbols, the attitude gets the small rotation, multiplied on the left" | CONFIRMED | p.242 Eqs. (6.23a), (6.23b); p.243 reset to zero | none |
| 35 | "Build delta q from delta theta over two and a one, then normalize" | CONFIRMED | p.243 Eqs. (6.27)–(6.28); the reset "has to preserve the quaternion norm" | none |
| 36 | "Mind the side. Delta q on the left matches an error in body axes" | CONFIRMED | p.239: δq on the left → body frame, "the most widely used form"; "some authors write q_true = q̂ ⊗ δq′ ... reference frame" | none |
| 37 | "Time for a quick check. The reset turns the estimate" | OK-uncited | question | none |
| 38 | "In the book's argument, no. The update has zero mean" (key) | CONFIRMED | p.243: "because the update is zero mean, the mean rotation caused by the reset is actually zero, and so the covariance is in fact not affected"; footnote 4 "Not everyone agrees" | none |
| 39 | "So the MEKF runs a loop of three steps. Propagate, update, reset" | CONFIRMED | p.240: iteration of measurement update, reset, propagation; p.243 Eq. (6.24) reset after each update; lesson notebook loops mekf_update per vector | none |
| 40 | "Does it work? Let's simulate one run. ... and a start about five degrees off" | WRONG (number) | computed: start error e0 = (5, −3, 4)° is a rotation of ‖e0‖ = 7.07°, not 5°; narration "about five degrees off" and screen "start 5° off" both understate it. Rest (2 vectors at 1 Hz, gyro at 10 Hz, biased) matches the code | Narration "...and a start about seven degrees off."; screen "biased gyro at 10 Hz · start 7° off" (or change e0 to a 5° rotation, e.g. (3, −2.4, 3.2)°, norm 5.0°, and re-run the asserts) |
| 41 | "Here is one attitude error, with its three sigma bounds" | OK-uncited | computed: every error within 2.96σ; σ(δθ1) shrinks ×2.4 | none |
| 42 | "Before I show it. The bias never appears in H" | OK-uncited | question; H = [H_θ 0] (Table 6.3) | none |
| 43 | "The filter finds it. The three bias estimates start at zero, and settle on the true values in less than twenty seconds" | UNSUPPORTED (stronger than the computed result) | computed: the worst bias error falls below 0.05 deg/s at 16.0 s (dashed marker) and stays there, but this is 17–50 % of the true biases (0.1–0.3 deg/s); at 20 s the third axis reads 0.125 vs 0.097 deg/s; the error keeps shrinking (0.016 deg/s at 50 s, 0.0035 at 200 s), so "settle on the true values" by 20 s overstates it | "The three bias estimates start at zero, and come close to the true values in less than twenty seconds." |
| 44 | "The path is the correlation from chapter two. The bias rows of K are" (plain) | CONFIRMED | p.257 Table 6.3 K = P⁻Hᵀ(HP⁻Hᵀ + R)⁻¹ with H = [H_θ 0₃ₓ₃] → bias rows P_βθ H_θᵀ(·)⁻¹ (block product checked); "the same inverse" correct | none |
| 45 | "One run can be lucky. In simulation you know the truth, so use the NEES test" | CONFIRMED | Chen p.6 (image) Eq. (7) NEES = eᵀP⁻¹e, needs the true state ("only ... in simulation"); "If the filter is tuned" χ² with n_x DOF; Eq. (11) E[ε] ≈ n_x; p.7 Eq. (12) average over N Monte Carlo runs at each time step. Stated no stronger than the paper. Lesson L1 has a NEES section | none |
| 46 | "Here it is. The average stays near six, and inside the band most of the time" (key) | CONFIRMED | Chen p.7 Eq. (14): declared consistent if ε̄ inside [l, u] with probability 100(1 − α) at each time. Computed: mean 5.51, inside 89.7 %, below 8.9 % (slightly pessimistic), above 1.5 %; independent MEKF on the same draws gives the same numbers, other seed sets 96–98 % inside. "most of the time" matches the screen | none (optional: the nominal fraction for a 95 % band is 95 %; this seed set gives 90 %, so "near six, and inside the band nearly all the time" would need a luckier seed set; the current wording is honest) |
| 47 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 48 | "The estimate is a full unit quaternion, and three small angles carry the error" (recap, key) | CONFIRMED | repeats #11, #23–24, #27, #33–34, #45–46; thumbnails (split on circle, tilted ellipse with P_θβ < 0, residual b − b̂ ≈ H_θ δθ, bars "fold in, then zero", NEES band) match | none |
| 49 | "Next, open the lesson notebook. Derive D six and D seven on paper first" | OK-uncited | instruction; lesson: vector_meas_jacobian, mekf_propagate, mekf_update (three functions), D6, D7, `gnclab check m06.L4`, the one-sensor prediction | none |

## Counts (49 blocks)

- CONFIRMED: 34 (1, 4, 7, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 38, 39, 44, 45, 46, 48)
- WRONG: 2 (#2 on-screen cite "Markley et al. 2005, §II.C, p. 6" → p. 7; #40 "start about five degrees off" / "start 5° off" for a 7.1° start error)
- UNSUPPORTED: 1 (#43 "settle on the true values in less than twenty seconds")
- OK-uncited: 12 (3, 5, 6, 8, 14, 22, 31, 37, 41, 42, 47, 49)

Total 34 + 2 + 1 + 12 = 49.

## On-screen formulas and numbers

Correct (page images and own computation): x = [q; β] ∈ R⁷; q̂⁺ = q̂⁻ + Kν (Eq. 6.1); ‖q̂⁻ + Kν‖ = 1.05; λmax/λmin ≈ 90 and ≈ 9 000 (per-axis 10°, 1°); "4 × 4 covariance: ill-conditioned, not singular" (Eq. 6.8, fn. 2); q_true = δq(δθ) ⊗ q̂ (6.11); δq ≈ [δθ/2; 1] (6.16); Δx = [δθ; Δβ] ∈ R⁶, Δβ = β_true − β̂, P: 6 × 6 (6.12, Table 6.3); I_q; ω̃ − β̂ = ω̂ (Table 6.3); β̂ constant; Δx̂ = 0; δθ̇ = −[ω̂×]δθ − Δβ − η_v, Δβ̇ = η_u (6.35 with 6.82); P⁻ = ΦP⁺Φᵀ + Q_d (12.131); P_θβ < 0 (6.83c); b = A(q_true) r + v, b̂ = A(q̂⁻) r (6.48a, 6.51); ∠(b, b̂) = 1.0°; b − b̂ ≈ H_θ δθ, H = [H_θ 0₃ₓ₃] (6.15, Table 6.3); Δx̂⁺ = K(b − b̂), K = P⁻Hᵀ(HP⁻Hᵀ + R)⁻¹, Δx̂⁻ = 0 (6.24); R = σ²I₃ (p.249); reset q̂⁺ = δq(δθ̂⁺) ⊗ q̂⁻, β̂⁺ = β̂⁻ + Δβ̂⁺, Δx̂ ← 0 (6.23); δq = [δθ̂⁺/2; 1] → normalize (6.27–6.28); δq ⊗ q̂ body axes, q̂ ⊗ δq′ reference frame (p.239); propagate → update → reset; K_β = P⁻_βθ H_θᵀ(HP⁻Hᵀ + R)⁻¹; ε = eᵀP⁻¹e, line at 6, 95 % band [4.4, 7.9] (band drawn, numbers not shown). Only number error: "start 5° off" (#40).

## Examiner rule (drills m06.g_1axis_prop, g_bias_cross, g_reset_dq, g_meas_jacobian, g_nees_value, g_nees_bounds; derivations D6, D7)

No spoiler found. Not shown or spoken: Q_d or any of its terms (D6, g_1axis_prop: only the chip "Q_d: derivation D6"); Φ, F or G as matrices; H_θ, its form or an element (D7, g_meas_jacobian: only "b − b̂ ≈ H_θ δθ" and the chip); A(δθ) ≈ I − [δθ×] (only asserted in the code, never on screen); a numeric reset quaternion (g_reset_dq: only the lesson-level formula δq = [δθ̂⁺/2; 1] → normalize, as in the lesson's Read section); a value of P_θβ (g_bias_cross: the sign only, which the lesson states); the band numbers or the χ²(nM)/M rule (g_nees_bounds; the drawn band is for n = 6, M = 15, and M = 15 is not a drill choice anyway); a NEES value (g_nees_value). Check-yourself 1 (why three states) and 2 (other side of the reset) are answered only at the level of the lesson's Read section (pp. 239, 243 statements the lesson already makes); 3 (causes of a high NEES) not touched. The one-sensor experiment is not run or described.

## Layout findings (frames at the end of all 49 blocks; 1 fps over 0–31 s, 183–205 s, 246–258 s, 348–357 s, 425–447 s, 476–512 s; full 1920×1080 crops of the chips, the measurement circle, the reset check and the plots)

No clipped text, no text below the size minimums, no empty frames. The widened chips ("1969 · SPARS", "NASA MMS", "many missions") fit with margin; the math-type chips ("Q_d: derivation D6", "H_θ: derivation D7", ω̃/β̂/ω̂) and the b̂ in "2 components across b̂" render cleanly at full size.
- L1, 310.0–347.7 s (#29–#32): the green noise ellipse at the tip of b crosses the "b" label; from 279.4 s (#26) the "b" glyph also sits on the grey circle. Move the "b" label further out (e.g. 0.6 beyond the tip along the radius, or to the left of the arrow) so neither the circle nor the ellipse touches it.
- L2, 394.1–403.1 s (#38): the caption "no, in the book's argument:" touches the bottom of the ring (ring bottom y = −1.85). Move the caption to y ≈ −2.6 or shrink/raise the ring.
- L3, about 444–460.7 s (#43–#44): the green dashed T_SET marker (y −2.9 … −0.4) runs through the axis label "β̂ (deg/s)". End the marker at y ≈ −0.8 or move the label right of x = T_SET.
- L4, 439.9–460.7 s (#43–#44): the label "truth" sits at the end of the top yellow estimate curve, while the white truth lines (width 4, opacity 0.7) are hidden under the yellow estimates (width 6); it reads as if the yellow curve were the truth. Label the yellow curves "estimate" (or draw the truth dashed and on top).
- L5, 349–356 s (#33): the bias marker moves right (β̂ increases) while all three Δβ̂⁺ bars it folds in are negative (DX0[3:] < 0). Move the marker left (or take the sign from DX0) so the picture matches the bars.

## Listen check (faster-whisper small.en, clips cut from the mp4)

Heard correctly: multiplicative EKF / MEKF, Spars (as "SPARS"), Multimission Modular Spacecraft ("multi-mission"), Davenport's, eigenvector, quaternion, seven numbers, ill conditioned, delta theta, omega hat, magnetometer, transition matrix Phi, P theta beta, b hat, K times the residual, sigma squared, normalize, NEES, three sigma. Recogniser spellings only: "Q d" → "QD", "six by six" → "6x6", "D seven" → "D7", "Shuster" → "Schuster" (homophone, see #30). No word needs a PHONON_RESPELL entry.

## Claims table

Consistent in count with the lecture (35 rows = 35 cited blocks). Row 2 and "Lesson text versus book" cite Markley et al. 2005 p. 6 for the SPARS sentence: it is on p. 7. "Computed on screen" lists the start error as (5, −3, 4)° correctly but the lecture calls it 5° (#40); the bias claim "within 0.05 deg/s from T_SET on" is right, the narration overstates it (#43).

## Optional points

- #1: say where the snapshot solution enters (initialisation), or drop it from the opening sentence.
- #10: "error 10° / 1°" are per-axis standard deviations (total RMS 17° / 1.7°).
- #24: "spreads it" instead of "grows it".
- #27: the residual also carries the noise v.
- #29: "The usual noise model R..." (the book says "often").
- #46: 90 % in band for this seed set versus 95 % nominal; wording "most of the time" is honest.

## Source audit fixes (2026-12-15)

- SRC-V05-02 (#44): "the correlation from chapter two" → "the correlation
  from idea two"; slide "the link from chapter 2" → "the link from idea 2
  (propagation)". The lecture names its parts ideas 1–5 (agenda and recap);
  P_θβ is built in idea 2 "Propagate with the gyro". The new label is wider
  than K_β, so the white box grows (about 8.2 units wide, centred at x = 0.6;
  inside the content area). Check the frame at the K_β block.
- #2 (cite): "Markley et al. 2005, §II.C, p. 7" → "§III.C, p. 7". The
  paper's Section III is "Extended Kalman Filter", subsection C
  "Multiplicative EKF" holds the SPARS/MMS sentence (NTRS 20050212421 text).
  Sources row 2 and its notes updated.

