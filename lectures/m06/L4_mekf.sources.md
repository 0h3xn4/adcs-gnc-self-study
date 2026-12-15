# m06.L4 — Multiplicative EKF for attitude: claims table

Lecture source: `lectures/m06/L4_mekf.py` (five ideas, each ending in a quick
check or a prediction pause; recap as a picture montage; layout, helpers and
colours from the approved M01 lectures and M06 L1–L2).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. **Markley et al. 2005** = F. L.
Markley, J. L. Crassidis, Y. Cheng, "Nonlinear Attitude Filtering Methods",
AIAA 2005-5927, NASA NTRS 20050212421 (downloaded from ntrs.nasa.gov; page
numbers "n of 32"). **Chen et al. 2023** = Z. Chen et al., "Kalman Filter
Auto-tuning through Enforcing Chi-Squared Normalized Error Distributions with
Bayesian Optimization", arXiv:2306.07225 (page numbers printed on the pages).
Pages are printed page numbers. "Page image" means that I read the passage or
equation from a rendered image of the page, not from the text layer.

Page images read in this session: M&C pp. 143, 144, 184, 188, 206, 207, 237,
238, 239, 240, 241, 242, 243, 245, 249, 251, 256, 257, 258, 260, 466; Chen et
al. 2023 p. 6. Text layer read: M&C pp. 2, 237–263 (§6.1–6.2.5, Example 6.1–6.2),
277–279 (TRACE section; not used); Markley et al. 2005 pp. 1, 6, 7, 27 and
reference list; Chen et al. 2023 pp. 6–7.

**Conventions (stated in the lecture and checked on the pages).** The course
follows the lesson and M&C: q_true = δq(δθ) ⊗ q̂ (Eq. 6.11), δq ≈ [δθ/2; 1]
(Eq. 6.16), δθ in body axes because δq is on the left (p. 239). M&C write the
error vector δϑ; the lecture writes δθ as the lesson does. The measured gyro
rate is ω in M&C and ω̃ in the course. The error dynamics on screen are the
lesson's form of M&C Eq. (6.35) with δω = −Δβ − η_v (from Eq. 4.31a and
ω̂ = ω̃ − β̂), which is the same as F and G of Eq. (6.82). In the scene code,
scipy's `Rotation` (active, scalar-last) is used with A_BN = R.as_matrix()ᵀ;
the relation A(q_true) = A(δθ) A(q̂) (Eq. 6.13) and A(δθ) ≈ I − [δθ×]
(Eq. 6.50) are asserted numerically.

**Examiner rule.** The lecture never shows or speaks H_θ, its formula or an
element of it (derivation D7, drill g_meas_jacobian): it shows only
b − b̂ ≈ H_θ δθ and the chip "H_θ: derivation D7". M&C Eq. (6.52) and Table 6.3
were read but not shown. It never shows Q_d, its formula or a value (derivation
D6, drill g_1axis_prop; M&C Eq. 6.93 was read but not shown), and it does not
write F, G or Φ as matrices (the lesson asks the learner to read them off).
The one-axis cloud shows only the sign of P_θβ (a tilt, no numbers; drill
g_bias_cross). No reset quaternion is computed with numbers (drill
g_reset_dq). The Check-yourself questions and the notebook's one-sensor
experiment are not answered; the closing card only asks the learner to
predict before running it. The bias rows of the gain, K_β = P_βθ H_θᵀ (HPHᵀ + R)⁻¹,
are read off Table 6.3 with H = [H_θ 0]; this shows no part of H_θ. In the
scene code, F and G come from central differences of the lesson's error
equations, Φ and Q_d from Van Loan's matrix exponential (M&C Eqs. 6.56–6.58,
evaluated as a power series), H_θ from central differences, and the reset uses
the rotation vector (equal to first order to [δθ/2; 1], M&C p. 239;
Markley et al. 2005 p. 6: the choices differ only at third order).

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | The filter that combines gyro and vector sensors is called the multiplicative EKF (MEKF). | M&C §6.1.3, p. 239 | text + page image |
| 2 | The idea was first applied in 1969 to SPARS (Space Precision Attitude Reference System), later developed for NASA's Multimission Modular Spacecraft, and widely applied to a great number of space missions. A survey calls the MEKF the method of choice for the great majority of applications. | M&C §6.1.3, p. 239; Markley et al. 2005, §III.C, p. 7; §XII, p. 27 | page image (M&C); text (Markley; the SPARS/MMS sentence is on p. 7 of 32, p. 6 ends with Eq. 20) |
| 3 | Recap of L3: two non-parallel vectors fix the attitude; Davenport's q-method takes the eigenvector for the largest eigenvalue; each vector gives information only across itself (no information about rotation about itself). | M&C §5.1, p. 184; §5.3.1, p. 188, Eq. (5.23); §5.5.2, pp. 206–207, Eq. (5.114) | page images |
| 4 | The obvious state includes the quaternion as four of its components (with the bias: seven numbers). | M&C §6.1.2, p. 237 (Eq. 6.1 and text) | page image |
| 5 | An additive update q̂⁺ = q̂⁻ + K[…] cannot keep the unit norm in general. | M&C §6.1.2, p. 237, Eq. (6.1) | page image; numeric example computed |
| 6 | An estimator that keeps the unit norm has a 4×4 quaternion covariance whose quadratic form along q_true becomes very small as the errors become small: ill-conditioned, not singular. | M&C §6.1.2, p. 238, Eq. (6.8) and footnote 2 | page image; condition numbers computed |
| 7 | MEKF: q_true = δq(δθ) ⊗ q̂; the estimate is a full unit quaternion (global), the error a three-component vector (local). | M&C §6.1.3, p. 239, Eq. (6.11) | page image |
| 8 | To first order δq ≈ [δθ/2; 1]; δθ has three components with no constraint; δq on the left of q̂ means δθ is in the body frame. | M&C §6.2.1.1, p. 241, Eq. (6.16); §6.1.3, p. 239 | page images |
| 9 | The filter estimates the error state [δθ; Δβ]; with three other states the covariance is 6×6 (the 6-state filter). | M&C §6.1.3, p. 239, Eq. (6.12); p. 240 ((n+3)×(n+3)); §6.2.4, p. 257 | page images |
| 10 | Quick check: q_true, δq and q̂ are all unit quaternions; δq is near the identity; the filter works on δθ. | M&C §6.1.3, p. 239 ("all properly normalized unit quaternions"); p. 245 (δq̂ equal to the identity quaternion) | page images |
| 11 | ω̂ = ω̃ − β̂. | M&C §6.2.4, p. 257, Table 6.3 | page image |
| 12 | q̂ is propagated with ω̂ by the constant-rate step (Module 1); β̂ is constant (η_u has zero mean). | M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61); §4.7.1, pp. 143–144, Eqs. (4.31b), (4.32b) | page images |
| 13 | Many attitude filters use the gyro in the dynamic model in place of a dynamics model; gyro data may be more accurate than the dynamics and torque models, and it needs much less computation. | M&C §6.2.1.4, pp. 245–246 | page image (p. 245); text (p. 246) |
| 14 | The error state is zero after each reset and stays zero during propagation; only its covariance is propagated (and grows by Q_d). | M&C §6.2.1, p. 240; §6.2.1.3, p. 245, Eq. (6.36); §12.3.7.1, p. 466, Eq. (12.131) | page images |
| 15 | Error equations δθ̇ = −[ω̂×]δθ − Δβ − η_v, Δβ̇ = η_u (lesson form). | M&C §6.2.1.3, p. 245, Eq. (6.35); §6.2.4, p. 258, Eq. (6.82) | page images |
| 16 | P⁻ = Φ P⁺ Φᵀ + Q_d; the exact one-axis Q_d is derivation D6. | M&C §12.3.7.1, p. 466, Eq. (12.131); §6.2.4, p. 258, Eq. (6.84) | page images |
| 17 | A positive bias error drives the attitude error negative, so after propagation P_θβ < 0. | M&C §6.2.4, p. 258, Eq. (6.83c) (Φ12 ≈ −I Δt for small ω̂Δt); lesson Read | page image; cloud computed (sign asserted) |
| 18 | The [ω̂×] term only rotates the error (Φ11 is orthogonal); the bias term grows it and correlates attitude and bias. | M&C §6.2.4, p. 258, Eqs. (6.83b)–(6.83c) and text ("Φ11 is an orthogonal matrix") | page image |
| 19 | A unit-vector sensor (sun sensor, magnetometer) gives b = A(q_true) r + v in body axes. | M&C §6.2.2, p. 249, Eqs. (6.48a), (6.51a); §5.1, p. 184 | page images |
| 20 | Prediction b̂ = A(q̂⁻) r; the residual is b − b̂. | M&C §6.2.2, p. 249, Eq. (6.51b) | page image; angle computed |
| 21 | To first order the residual is linear in δθ (H_θ: D7); the bias block of H is zero. | M&C §6.2.1.1, p. 241, Eq. (6.15); §6.2.4, p. 257, Table 6.3 | page images |
| 22 | With zero prior error state, Δx̂⁺ = K(b − b̂), K = P⁻Hᵀ(HP⁻Hᵀ + R)⁻¹. | M&C §6.2.1.2, p. 243, Eq. (6.24); §6.2.4, p. 257, Table 6.3 | page images |
| 23 | R = σ²I₃ is often assumed, but a unit vector has two independent pieces of information; the physically correct (QUEST) model makes the matrix to invert singular. | M&C §6.2.2, p. 249; §6.2.3, p. 254; §5.1, p. 184 | page images (pp. 249, 184); text (p. 254) |
| 24 | Shuster: with σ²I₃ one gets the same filter as one that uses only the two projected components across b̂. | M&C §6.2.3, pp. 254–256, Eqs. (6.67), (6.81) | page image (p. 256); text (pp. 254–255) |
| 25 | Quick check: one vector gives two components of information, across itself; nothing about rotation about itself. | M&C §6.2.3, p. 256, Eq. (6.81); §5.1, p. 184; §5.5.2, p. 207 | page images |
| 26 | The reset moves the update into the global state and sets the error state to zero. | M&C §6.2.1, p. 240; §6.2.1.2, pp. 242–243, Eq. (6.23) | page images |
| 27 | q̂⁺ = δq(δθ̂⁺) ⊗ q̂⁻, β̂⁺ = β̂⁻ + Δβ̂⁺, Δx̂ ← 0. | M&C §6.2.1.2, p. 242, Eqs. (6.23a), (6.23b); p. 243 | page images |
| 28 | Build δq = [δθ̂⁺/2; 1] and normalise to keep a unit quaternion. | M&C §6.2.1.2, p. 243, Eqs. (6.27)–(6.28) | page image |
| 29 | δq on the left: error in body axes (the course form); on the right (q̂ ⊗ δq′): error in the reference frame. | M&C §6.1.3, p. 239, Eq. (6.11) and text | page image |
| 30 | Quick check: in M&C's argument the reset does not change P, because the update is zero mean; not everyone agrees. | M&C §6.2.1.2, p. 243 and footnote 4 | page image |
| 31 | The MEKF iterates three steps: update, reset, propagation. The course resets after each vector update (allowed by Eq. 6.24); the notebook processes two vectors one after the other. | M&C §6.2.1, p. 240; §6.2.1.2, p. 243, Eq. (6.24); lesson L4 ("The reset") | page images |
| 32 | The bias rows of the gain are P_βθ H_θᵀ (HP⁻Hᵀ + R)⁻¹ (read off K = P⁻Hᵀ(…)⁻¹ with H = [H_θ 0]); the correlation built in propagation lets the update correct the bias. | M&C §6.2.4, p. 257, Table 6.3 | page image; algebra (block product) |
| 33 | NEES ε = eᵀP⁻¹e; for a tuned filter χ² with n_x DOF, mean n_x (= 6); average over Monte Carlo runs. | Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (7), (11), (12) | page image (p. 6); text (p. 7) |
| 34 | The average NEES inside the band [l, u] at each time is the consistency test. | Chen et al. 2023, §III.B, p. 7, Eq. (14) | text |
| 35 | Recap (key, one block): estimate = full quaternion, error = three angles; a bias error drags the attitude error (correlation); a vector measurement sees only δθ; the reset folds the correction in and zeroes the error state; average NEES near six is the sign of a consistent filter. | M&C §6.1.3, p. 239, Eq. (6.11); §6.2.4, p. 258, Eq. (6.82); §6.2.2, p. 249; §6.2.1.2, pp. 242–243, Eq. (6.23); Chen et al. 2023, §III.A, p. 6, Eq. (11) | as rows 7, 15–18, 21, 26–27, 33 |

## Computed on screen (no citation needed)

- Additive update: q̂ = (0.2, 0.3, 0.4, 0.843), K ν = (0.06, −0.04, 0.05, 0.03),
  ‖q̂ + Kν‖ = 1.05 (asserted).
- Condition number λ_max/λ_min of the 4×4 sample covariance of 200 000 unit
  quaternions with isotropic rotation-vector errors: ≈ 90 at 10° and ≈ 9 000 at
  1° per axis (scipy, asserted ranges 80–100 and 8 000–10 000).
- One-axis cloud (140 points, display units, no rate, no noise) sheared by
  δθ → δθ − T Δβ: sample covariance off-diagonal goes from ≈ 0 to negative
  (asserted); no numbers shown.
- Vector measurement: r = (0, 0.6, 0.8), an estimate, a true error of
  (0.5, −0.6, 0.3)° and noise; angle between b and b̂ = 1.0° (asserted). The
  drawing exaggerates the angle (caption "angle drawn larger").
- Reset bars: the first update Δx̂⁺ after one second of the simulated run (each group scaled to the same height, no numbers).
- One simulated MEKF run: 200 s, gyro at 10 Hz (σ_v = 1e-3 rad/s^½,
  σ_u = 3e-5 rad/s^{3/2}, true bias (0.3, −0.25, 0.1) deg/s), two unit-vector
  sensors (r₁ = (1, 0, 0), r₂ = (0, 0.6, 0.8), σ = 0.01) at 1 Hz, start error
  (5, −3, 4)° as a rotation vector, a rotation of 7.07° (asserted 6.5–7.5;
  shown as "start 7° off", spoken "about seven degrees off"), bias estimate
  starting at 0. All six errors stay inside ±3σ
  (asserted); the 3σ bound of δθ₁ shrinks by more than 2× (asserted); all
  three bias estimates are within 0.05 deg/s of the truth from T_SET on
  (asserted 10 s < T_SET < 20 s; T_SET = 16 s, dashed marker). Spoken as
  "come close to the true values in less than twenty seconds": the error
  keeps shrinking after that (0.016 deg/s at 50 s, 0.0035 deg/s at 200 s).
- Fifteen Monte Carlo runs (initial error drawn from P₀): average NEES over
  the runs at each step, mean between 5 and 7, inside the two-sided 95 % band
  [χ²₀.₀₂₅(90)/15, χ²₀.₉₇₅(90)/15] = [4.4, 7.9] in more than 85 % of the steps
  (asserted). Band from M·ε̄ ~ χ²(n M) (sum of nM unit-normal squares, Chen et
  al. 2023 Eq. 10).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L3 recap thumbnails: b₁, b₂; "top eigenvector of K"; "no information about its own axis" | M&C p. 184; p. 188, Eq. (5.23); pp. 206–207, Eq. (5.114) |
| `x = [q; β] ∈ R⁷` | M&C p. 237 (quaternion = four components of x); lesson |
| `q̂⁺ = q̂⁻ + Kν`, `‖q̂⁻ + Kν‖ = 1.05` | M&C p. 237, Eq. (6.1); number computed |
| `λmax/λmin ≈ 90`, `≈ 9 000`; "ill-conditioned, not singular" | computed; M&C p. 238, Eq. (6.8), footnote 2 |
| `q_true = δq(δθ) ⊗ q̂` | M&C p. 239, Eq. (6.11) |
| `δq ≈ [δθ/2; 1]` | M&C p. 241, Eq. (6.16) |
| `Δx = [δθ; Δβ] ∈ R⁶`, `Δβ = β_true − β̂`, `P: 6×6` | M&C p. 239, Eq. (6.12) (Δξ = ξ_true − ξ̂); p. 240; Table 6.3 |
| `I_q` (identity quaternion) | M&C p. 241, Eq. (6.16) |
| `ω̃ − β̂ = ω̂` | M&C Table 6.3, p. 257 (ω̂ = ω − β̂) |
| `β̂: constant` | M&C Eqs. (4.31b), (4.32b), pp. 143–144 |
| `Δx̂ = 0` | M&C p. 240; Eq. (6.36), p. 245 |
| `δθ̇ = −[ω̂×]δθ − Δβ − η_v`, `Δβ̇ = η_u` | M&C Eq. (6.35), p. 245 with Eq. (6.82), p. 258 (F, G, Q) |
| `P⁻ = ΦP⁺Φᵀ + Q_d` | M&C Eq. (12.131), p. 466 (Υ = I) |
| `P_θβ < 0` | M&C Eq. (6.83c), p. 258; cloud computed |
| `b = A(q_true) r + v` | M&C Eqs. (6.48a), (6.51a), p. 249 |
| `b̂ = A(q̂⁻) r`, `∠(b, b̂) = 1.0°` | M&C Eq. (6.51b), p. 249; angle computed |
| `b − b̂ ≈ H_θ δθ`, `H = [H_θ 0₃ₓ₃]` | M&C Eq. (6.15), p. 241; Table 6.3, p. 257 (H_θ itself not shown) |
| `Δx̂⁺ = K(b − b̂)`, `K = P⁻Hᵀ(HP⁻Hᵀ + R)⁻¹`, `Δx̂⁻ = 0` | M&C Eq. (6.24), p. 243; Table 6.3, p. 257 |
| `R = σ²I₃`; "exact model is singular"; "same filter as 2 components across b̂" | M&C p. 249; p. 254; p. 256, Eq. (6.81) |
| `q̂⁺ = δq(δθ̂⁺) ⊗ q̂⁻`, `β̂⁺ = β̂⁻ + Δβ̂⁺`, `Δx̂ ← 0` | M&C Eqs. (6.23a), (6.23b), p. 242; p. 243 |
| `δq = [δθ̂⁺/2; 1] → normalise` | M&C Eqs. (6.27)–(6.28), p. 243 |
| `δq ⊗ q̂: body axes`, `q̂ ⊗ δq′: reference frame` | M&C p. 239 |
| propagate → update → reset loop | M&C p. 240 |
| `K_β = P⁻_βθ H_θᵀ (HP⁻Hᵀ + R)⁻¹` | block product of Table 6.3's gain with H = [H_θ 0] |
| `ε = eᵀP⁻¹e`, `ε̄` (average NEES, 15 runs), line at 6, 95 % band | Chen et al. 2023 p. 6, Eqs. (7), (11); p. 7, Eqs. (12), (14); values computed |

## Lesson text versus book

Checked `lessons/m06/L4_mekf.md` against the pages above. The symbols and
conventions agree (Eqs. 6.11, 6.12, 6.16, 6.23–6.28, 6.24, 6.35, 6.48–6.51,
6.82, 12.131; Table 6.3; pp. 239, 243, 249, 254–256). Remarks, no disagreement:

- The lesson writes δθ for M&C's δϑ and ω̃ for M&C's measured rate ω.
- The lesson's error equation includes the gyro model; M&C Eq. (6.35) is
  written with δω, and F and G (Eq. 6.82) carry the signs. Both give
  δθ̇ = −[ω̂×]δθ − Δβ − η_v.
- The lesson cites Eq. (12.131) as P⁻ = ΦP⁺Φᵀ + Q_d; M&C write Υ Q Υᵀ for the
  last term (Υ = I here).
- Markley et al. 2005 (§III.C, p. 7) say the MEKF was first used in SPARS in 1969 and
  "discussed in detail in Refs. 6 and 7" (ref. 6 = Lefferts, Markley & Shuster
  1982), consistent with the lesson.

## Left out (no source read, or a spoiler)

- Lefferts, Markley & Shuster (1982) by name, and the MMS details: not needed.
- Example 6.1/6.2 figures and numbers (M&C pp. 252–263): book examples, not reproduced.
- One-star updates in Example 6.2 (p. 262): close to the notebook's one-sensor question.
- Murrell's delayed reset (§6.2.5): left out to keep five ideas.
- The quaternion-out measurement (Eq. 6.21–6.22) and the drone section of the lesson.
- H_θ (Eq. 6.52), Q_d (Eqs. 6.92–6.93), Φ in closed form (Eq. 6.83) as matrices: spoilers (D6, D7) or exercises.

## Narration changes for the voice (Phonon, Preston)

- "SPARS" is written "Spars" in the narration (an all-capital word would be
  spelled letter by letter); the screen shows "SPARS". The year 1969 is not
  spoken ("more than half a century ago"); it stays on screen.
- "q hat" is avoided (a lone "q" was heard as "cue" in M01 L3); the narration
  says "the estimate" or "the estimated quaternion". "q method" → "Davenport's method".

## Changes after the checks (visual check, render, frame review, listen-check)

- Narration reworded where the voice hiccuped or the recogniser flagged a
  take: "four by four covariance" → "covariance matrix"; the Φ block
  reworded; "Watch a cloud…" and "Each point…" sentences reworded;
  "It can." → "The filter finds it."; the update block now says "The update
  is the one you know from lesson one. With a zero prior error state, the
  correction is just K times the residual."
- Recap: "A full quaternion carries the estimate" → "The estimate is a full
  unit quaternion" ("quaternion" was once heard as "chronoon"). The two
  recap blocks were merged into one, to remove a 1.4 s gap between two
  "key" blocks.
- "in body axes" → "in the body frame" in the measurement block (heard as
  "body axis"; block 11 keeps "body axes", heard correctly).
- "normalise" → "normalize" on screen and in the narration.
- Screen: chip boxes now widen to fit their label (the "1969 · SPARS" and
  "NASA MMS" labels overflowed); the D6/D7 chips use math type for Q_d and
  H_θ; "b̂" in the Shuster note is set as math.
- Title card: "about 9 minutes" (rendered length 8.8 min).
- Recogniser spellings, not voice faults (listen-checked): "Shuster" is
  written "Schuster", "SPARS"/"Multimission" as "SPARS"/"multi-mission",
  "attitude reference system" as "attitude-referenced system", "six by six"
  as "6x6", "Q d" as "QD".

## Changes after verification v1

- #2: on-screen cite Markley et al. 2005 §II.C p. 6 → §III.C p. 7 (also row 2
  and "Lesson text versus book"; the section number was corrected on
  2026-12-15, see below).
- #40: the start error (5, −3, 4)° is a 7.07° rotation: narration "a start
  about seven degrees off", screen "start 7° off" (from START_DEG, asserted).
  No other number depends on it.
- #43: "settle on the true values" → "come close to the true values".
- Layout: "b" label moved inside the circle, left of the arrow (clear of the
  ring and the noise ellipse); reset check ring raised so the answer caption
  clears it; T_SET marker ends below the "β̂ (deg/s)" label; true biases drawn
  as white dashed lines on top of the estimates; the bias marker in the reset
  picture now moves in the direction of the sign of Δβ̂⁺ (all three negative,
  asserted).

## Changes after the source audit (2026-12-15)

- SRC-V05-02: the block at the gain K_β (cite M&C §6.2.4, p. 257) said "the
  correlation from chapter two", and the slide said "the link from chapter 2".
  The lecture calls its parts "ideas", and "Chapter 2" can be read as M&C
  Chapter 2 or Module 2. Narration now: "the correlation from idea two";
  slide: "the link from idea 2 (propagation)". No claim changed.
- Row 2 (on-screen cite of the SPARS block): the SPARS/MMS sentence of
  Markley et al. 2005 is in §III.C "Multiplicative EKF" (Section III is
  "Extended Kalman Filter"), p. 7, not §II.C. Cite now "Markley et al. 2005,
  §III.C, p. 7" (text of NTRS 20050212421 read at the heading).
