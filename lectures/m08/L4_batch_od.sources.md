# m08.L4 — Batch least-squares orbit determination: claims table

Lecture source: `lectures/m08/L4_batch_od.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures and M04/M05/M08 L1–L2).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (the source the lesson cites).
**CMW** = D. Cunningham, B. Margolis, D. Woffinden, "Preserving Symplectic
Structure in Higher Order Expansions of Relative Flow", AAS 26-795, NTRS
20260005716 (PDF in `$S/open/ntrs_symp/`; page = printed page = PDF page).
**Chen 2018** = Z. Chen, C. Heckman, S. Julier, N. Ahmed, "Weak in the NEES?:
Auto-tuning Kalman Filters with Bayesian Optimization", arXiv:1807.08855v1
(PDF in `$S/open/nees/`). **Chen 2023** = Z. Chen, H. Biggie, N. Ahmed,
S. Julier, C. Heckman, "Kalman Filter Auto-tuning through Enforcing
Chi-Squared Normalized Error Distributions with Bayesian Optimization",
arXiv:2306.07225v1 (PDF in `$S/open/chen2023/`). **lesson** =
`lessons/m08/L4_batch_od.md`. Vallado pages are printed page numbers (PDF
page − 27). "Page image" means that I read the passage or equation from a
rendered image of the page, not from the text layer. Page images read in this
session: Vallado pp. 260, 339, 757, 763, 768, 780, 805; CMW p. 4; Chen 2023
p. 6. Text layer read: Vallado pp. 246, 434, 454, 462, 734, 755–763, 768–772, 779–780,
800–805, 825, 827, 828; Chen 2018 p. 2 (§II, Eqs. 17–19, text layer; the equation is the
same form as Chen 2023 Eq. 7, read from the page image).

**Notation (lesson versus book).** The lecture follows the lesson. Vallado
writes the observation partials as H, the error state transition matrix as Φ
and the Jacobian of the dynamics as F (Eq. 10-25); the lesson and the lecture
write H̃ for the observation partials, A for the Jacobian and H_k = H̃_k Φ for
Vallado's A = HΦ (Eq. 10-16). Vallado's normal equations δx̂ = (AᵀWA)⁻¹AᵀWb̃
(Eq. 10-14) are the lesson's Λ δx̂0 = Σ H_kᵀW_k y_k with Λ = Σ H_kᵀW_kH_k and
b̃ = residuals y. Vallado's weighted RMS (Eq. 10-18) divides by n_meas·N; the
lesson's rms divides by 2m (two measurement types, m times): the same
definition. Vallado §10.6 pages carry the section header "10.6 Kalman
Filtering" (pp. 779–780) although the PDF bookmarks put them under §10.4.2;
the lecture cites §10.6 as the lesson does. No disagreement between lesson and
book found.

**Examiner rule (gnclab/content/m08.py).** The lecture shows A = [[0, I],
[G, 0]] as blocks but no element of the gravity gradient G (derivation D5:
"Its elements are your derivation, D five") and no element of H̃ (D6: "One of
its elements is your derivation, D six"); the code forms both only inside the
integration and the fit. It computes no range rate from given vectors (drill
m08.od-models), no element of a product of transition matrices (the
composition property is asserted in the code only), no two-sensor weighted
mean (drill m08.lsq). It does not show the eigenvectors of P0 or say which
direction is weakest with one station (the lesson's prediction for the
project; Vallado's along-track rule of p. 772 is not used), and it does not
pose the check-yourself questions as such.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Example 10-4: observations of GEOS-III from Kaena Point, Hawaii, 29 January 1995 (Table 10-2); the book uses the first ten observations; final 1σ of r_I, r_J, r_K 270 m, 201 m, 328 m, "for a total of 470 m". Screen: "GEOS-III, January 1995", "station in Hawaii", "10 observations", "≈ 470 m (1σ)"; narration "ten of those observations" (sketch captioned "sketch"). | Vallado §10.4, pp. 769–771 (Example 10-4, Table 10-2) | text; numeric (√(270² + 201² + 328²) = 470, asserted) |
| 2 | Comparison with the actual experiment: Phillips Laboratory used 30–50 observations per pass from a single station, about 10 m accuracy (AFSPC: 3–5 per pass, a few sensors, 400 m). Narration: "In the actual experiment, one station took thirty to fifty observations per pass. That gave about ten meters. More data, and a more precise force model, gave the better orbit." (p. 772: the main differences arise from the precise propagation in the differential correction and the quantity of data). | Vallado §10.4, p. 772 | text |
| 3 | Where you are: lesson 3 makes a first orbit (IOD) that a batch fit needs; this lesson uses all data at once (batch); lesson 5 relative motion. | lesson; Vallado §10.3, p. 756; lessons/m08/L3, L5 | text |
| 4 | Recap of M08 L3: Gibbs is a geometrical solution (p. 454); Herrick–Gibbs expands r(t) in a Taylor series about the middle time with the two-body acceleration (p. 462); with angles only, the slant ranges are unknown (p. 434) and Gauss's technique finds them (§7.3.2). | Vallado §7.5, p. 454; §7.5.2, p. 462; §7.3, p. 434; §7.3.2, pp. 439–442 | text |
| 5 | Batch: least squares processes groups of data (batches), "batch least squares"; Kalman filtering is more sequential (Vallado p. 734); lesson: batch OD uses all data at once, one estimate at epoch; the Kalman filter of Module 5 processes the data sequentially. Screen: the six computed passes on a 12 h time line, "all passes at once → one state at epoch", "Kalman filter (Module 5): updates as the data arrive" (arrows step from pass to pass). | Vallado §10.1, p. 734; lesson | text; lesson |
| 6 | ρ = r − R (slant-range vector from the site), range ρ = |ρ|. | Vallado §4.4, p. 260 (Algorithm 26); lesson | page image |
| 7 | Range rate ρ̇ = ρ·ρ̇_vec/ρ with ρ̇_vec = v − v_site (projection of the relative velocity on the line of sight); the site velocity v_site = ω⊕ × r_site. | Vallado §4.4, p. 260 (Algorithm 26); §6.4, p. 339, Eq. (6-14); lesson | page images |
| 8 | A real system also models signal delay (increases range uncertainty, p. 246), sensor biases (§10.8.6, p. 828) and the site location (an error is aliased into the orbit, p. 827); the lesson ignores them. | Vallado §4.2.1, p. 246; §10.8.5, p. 827; §10.8.6, p. 828; lesson | text |
| 9 | Quick-check answer: the range rate is zero at closest approach, where the range stops falling (ρ̇ is the time derivative of ρ, Algorithm 26; computed: the sign changes exactly at the sampled range minimum). Key: range = how far, range rate = how fast that distance changes. | Vallado §4.4, p. 260 (Algorithm 26); computed | page image; numeric (asserted) |
| 10 | True state = reference + small deviation (Y = X + δx, Eq. 10-23); to first order δx(t) = Φ(t, t0) δx0 (Eq. 10-26), Φ the (error) state transition matrix. | Vallado §10.6, p. 779, Eqs. (10-23), (10-26); lesson | text; lesson |
| 11 | Plain words: Φ "represents the partial derivatives of the state at time t with respect to the state at t_o": a table of sensitivities (screen: 6 × 6 grid, ∂x(t)/∂x0). | Vallado §10.6, p. 779 | text |
| 12 | Φ̇ = F Φ, Φ(t0, t0) = I (lesson: A for F); F = ∂f/∂X, the Jacobian of the state rates (Eq. 10-25), along the reference. | Vallado §10.6, pp. 779–780, Eqs. (10-25), (10-27); lesson | page image (780); text (779) |
| 13 | Two-body F: upper right 3×3 identity, upper left and lower right zero, lower left the partials of the acceleration with respect to position (Eq. 10-41); lesson: G = gravity gradient, derivation D5. | Vallado §10.7, p. 805, Eq. (10-41); lesson. On screen: "Vallado §10.7; lesson m08 L4" (section only: Eq. 10-41 prints the D5 elements; SRC-V07-05) | page image |
| 14 | The STM is often obtained by integrating Eq. (10-27) along with the equations of motion; lesson: integrate the 6 + 36 = 42 equations together because A depends on the state. | Vallado §10.6, p. 780; lesson | page image |
| 15 | (Computed, after the prediction) 100 m radial nudge at epoch, one orbit (94.6 min): gap 1.89 km; Φ δx0 and two full nonlinear runs agree to 2.7 cm ("a few centimeters"). | computed | numeric (asserted) |
| 16 | Quick-check answer and key: a symplectic map satisfies MᵀJM = J (Eq. 9), so det M = 1; Hamiltonian flows are symplectic (Eqs. 10–11), the STM is the Jacobian of the flow; lesson: two-body motion in [r, v] per unit mass is a Hamiltonian flow; this property helps to find bugs. Computed: det Φ after one orbit = 1.0000000000 (10 decimals). | CMW p. 4, Eqs. (9)–(11); lesson | page image; numeric (asserted) |
| 17 | The measurement model gives predicted range and range rate; H̃ = ∂h/∂x is 2 × 6 (lesson); Vallado's observation partials and the chain rule. One element: D6. | lesson; Vallado §10.4.1, pp. 762–763 | text |
| 18 | H_k = H̃_k Φ(t_k, t0) (Vallado A = HΦ); the partials relate observations at many times to the state at one epoch (p. 762). | Vallado §10.4.1, pp. 762–763, Eq. (10-16); lesson | page image (763); text (762) |
| 19 | Residuals y_k = z_k − h(x*(t_k)) (observed minus computed); W_k = R_k⁻¹ (lesson; Vallado weights 1/σ², p. 771); minimising the weighted sum gives Λ δx̂0 = Σ H_kᵀW_k y_k, Λ = Σ H_kᵀW_kH_k (Eq. 10-14 as AᵀWA). | Vallado §10.3, p. 757, Eq. (10-14); lesson | page image; lesson |
| 20 | Λ is the information matrix (lesson); each measurement adds a term to the sum; computed 75 × 2 = 150 measurements build one 6 × 6 system for six unknowns. | lesson; computed | lesson text; numeric |
| 21 | Quick-check answer: the covariance (AᵀWA)⁻¹ "is not dependent on actual data" (p. 757); covariance analysis is done in mission planning to evaluate how the amount and distribution of data affect the estimate (p. 757). Narration: "So you can compute it before any data arrive." Computed: Λ from noisy and noiseless data at the same orbit is identical (asserted). | Vallado §10.3, p. 757 | page image; numeric |
| 22 | (Computed, key) position σ = √tr P_rr with the first 1…6 passes: 1 pass: Λ singular to double precision (condition number 1.1 × 10¹⁹), screen "not determined (Λ singular)", narration "the state is not fully determined" (some directions are determined), no number quoted (the inverse is round-off); the one-pass bar is clipped at the top of the 1–1000 m log axis and carries an axis-break mark (two background-coloured gaps), so it does not read as 1000 m (2026-12-15, SRC-V07-06); 2 passes 111 m, all six 10 m. | computed | numeric (asserted) |
| 23 | The problem is nonlinear; iterate: solve for the correction, update the nominal, re-propagate, recompute residuals and partials (steps 1–7, p. 756; Algorithm 67, pp. 768–769); "this process is termed differential correction". | Vallado §10.3, p. 756; lesson | text |
| 24 | Plain words: each loop finds the small epoch change that best explains all residuals (the least-squares correction of Eq. 10-14), applies it, and repeats (steps 5–7, p. 756). | Vallado §10.3, pp. 756–757 | text; page image |
| 25 | Stop when the RMS of the residuals stops changing (Eq. 10-13); weighted RMS (Eq. 10-18; lesson form √(Σ yᵀWy / 2m)). | Vallado §10.3, p. 757, Eq. (10-13); §10.4, p. 768, Eq. (10-18); lesson | page images |
| 26 | (Computed, after the prediction) guess 2.7 km and 2.7 m/s off: weighted RMS 12,131 → 2,408 → 2,033 → 34.0 → 2.08 → 0.99 after five corrections; the sixth changes it by < 10⁻⁶ relative. Vallado: "We seldom require more than six or seven iterations to achieve convergence if a satisfactory initial estimate is available". | computed; Vallado §10.3, p. 757 | numeric (asserted); page image |
| 27 | Trap and key: the initial nominal must be near the minimum, otherwise the iteration may diverge or converge on an incorrect value (p. 756). Computed: a guess five times farther away diverges (RMS 5.7 × 10⁴ → 5.1 × 10⁵ → 3.4 × 10⁷ → 6 × 10¹⁰, drawn on its own log axis 10⁴…10¹¹). The IOD of lesson 3 gives the close guess (lesson L3, Vallado p. 761 footnote). | Vallado §10.3, p. 756; computed | text; numeric (asserted) |
| 28 | P0 = Λ⁻¹ (Vallado P = (AᵀWA)⁻¹, Eq. 10-14). Computed: σ_x, σ_y, σ_z = 3.9, 4.9, 7.9 m; position ≈ 10 m (1σ, √trace). | Vallado §10.3, p. 757, Eq. (10-14); lesson; computed | page image; numeric |
| 29 | "These statistical values will be accurate only if our choice of models matches reality". | Vallado §10.3, p. 757 | page image |
| 30 | Normalised residuals: each residual divided by its σ; rms near 1 means the residuals match the assumed noise (lesson; Eq. 10-18 divides by σ²). Computed: final rms 0.99. | lesson; Vallado §10.4, p. 768, Eq. (10-18); computed | lesson; page image; numeric |
| 31 | (Computed, after the prediction) true noise 3 × the assumed σ: rms 3.0; lesson: much larger rms = a model error or optimistic sigmas; the covariance then understates the error by a factor of three in σ; narration "the covariance then gives sigmas that are three times too small" (P0 computed with the assumed σ, true noise 3σ). | lesson; Vallado §10.3, p. 757; computed | lesson text; numeric |
| 32 | NEES ε = eᵀP⁻¹e (Chen 2018 Eq. 18; Chen 2023 Eq. 7); for a consistent (tuned) estimator ε is χ² with n_x degrees of freedom (Chen 2018 p. 2; Chen 2023 Eq. 10) and E[ε] ≈ n_x (Chen 2023 Eq. 11); n_x = 6 here (lesson). | Chen 2018 §II, p. 2, Eq. (18); Chen 2023 §III.A, p. 6, Eqs. (10)–(11); lesson | text (Chen 2018); page image (Chen 2023) |
| 33 | (Computed) 1000 runs with new noise, mean NEES 6.02; each run is one linearised correction from the true orbit (two of them checked against full nonlinear fits: equal to 10⁻³ σ); screen caption "(linearised fits)". | computed; Chen 2023 p. 6, Eq. (11) | numeric (asserted) |
| 34 | Key: P only reflects the models used (p. 757); a sensor location off by 500 m puts at least that error into the orbit unless the OD picks up this bias (p. 827; screen "station off by 500 m → orbit off by ≥ 500 m, unless estimated"); "Even if our original state-space answer was perfect, it would still degrade over time due to force model errors" (p. 825). | Vallado §10.8.5, p. 827; §10.8.4, p. 825; §10.3, p. 757 | text; page image |
| 35 | Recap (one key block, five pictures) of rows 5–34; the recap says "the transition matrix carries a small error". | as rows 5–34 | as above |

## Computed on screen (no citation needed)

- Scenario (all chapters): two-body, μ = 3.986004418 × 10¹⁴ m³/s², circular
  orbit 500 km high, inclination 51.6°, epoch state on the x axis; one station
  at 48° latitude on a spherical Earth (R_E = 6378.137 km) turning at
  ω⊕ = 7.2921159 × 10⁻⁵ rad/s (Vallado Eq. 6-15); range and range rate every
  30 s while the elevation (angle above the horizon) exceeds 10°; 12 h span:
  6 passes, 75 times, 150 measurements (asserted). σ = 10 m and 0.05 m/s.
  Integration: scipy `solve_ivp` DOP853, rtol 10⁻¹¹ (with the STM) and 10⁻¹²
  (state only).
- Chapter 1: the third pass, 7.0 min from first to last sample; range
  0.59–1.9 × 10³ km, range rate within ±6.7 km/s; the range rate changes sign
  at the range minimum (5 s grid, asserted).
- Chapter 2: 100 m radial nudge, one orbit: gap 1.89 km (STM and nonlinear),
  largest difference 2.7 cm; det Φ = 1.0000000000 (|det Φ − 1| = 9 × 10⁻¹²);
  ΦᵀJΦ = J to 10⁻⁶ relative; Φ(T, T/2) Φ(T/2, 0) = Φ(T, 0) (code only).
- Chapter 3: position σ for 1–6 passes at the true orbit: 1 pass singular
  (condition number > 10¹⁷ asserted, no value shown), 111 m,
  57 m, 28 m, 11 m, 10.1 m; Λ from noisy and noise-free data identical.
- Chapter 4: weighted RMS per iteration (as row 22); the 5× guess diverges.
- Chapter 5: P0 σ's 3.9, 4.9, 7.9 m, total 10.1 m; final rms 0.99 (75 × 2
  normalised residuals, all within ±3.5); with 3 × noise (seed 9) rms 3.0;
  1000 NEES runs (seed 3), mean 6.02; the histogram with the χ²₆ density
  (scipy.stats) scaled to 1000 runs.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| "≈ 470 m (1σ)", "30–50 per pass, one station", "≈ 10 m" | Vallado pp. 771–772 (text) |
| time line: six computed passes in 12 h, "all passes at once → one state at epoch", x̂0, "Kalman filter (Module 5): updates as the data arrive" (arrows step from pass to pass) | Vallado p. 734 (text); lesson; computed pass times |
| "left out: signal delays, sensor biases, site errors" | Vallado pp. 246, 827, 828 (text); lesson |
| ρ = r − R; ρ = |ρ|; ρ̇ = ρ·(v − Ṙ)/ρ | Vallado p. 260, Algorithm 26 (page image); lesson |
| Ṙ = ω_E × R | Vallado p. 339, Eq. (6-14) (page image); lesson |
| x = x* + δx; δx(t) = Φ(t, t0) δx0 | Vallado p. 779, Eqs. (10-23), (10-26) (text); lesson |
| 6 × 6 grid labelled ∂x(t)/∂x0 | Vallado p. 779 (text: partials of the state at t with respect to the state at t_o) |
| Φ̇(t, t0) = A(t) Φ(t, t0); Φ(t0, t0) = I; A = ∂F/∂x at x*(t) | Vallado p. 780, Eq. (10-27) (page image); p. 779, Eq. (10-25); lesson |
| A = [0 I; G 0], "each block 3 × 3", "G: gravity gradient", "its elements: derivation D5" | Vallado p. 805, Eq. (10-41) (page image); lesson |
| [x; Φ], 6 + 36 = 42 equations | lesson; Vallado p. 780 |
| ΦᵀJΦ = J, det Φ = 1.0000000000 | CMW p. 4, Eq. (9) (page image); computed |
| δx0 → Φ(t_k, t0) → δx(t_k) → H̃_k → δz_k; H̃_k = ∂h/∂x: 2 × 6; "one element: derivation D6" | lesson; Vallado p. 763 |
| H_k = H̃_k Φ(t_k, t0) | Vallado p. 763, Eq. (10-16) (page image) |
| y_k = z_k − h(x*(t_k)); W_k = R_k⁻¹; Λ = Σ H_kᵀW_kH_k; Λ δx̂0 = Σ H_kᵀW_k y_k | Vallado p. 757, Eq. (10-14) (page image); lesson |
| loop: integrate x*, Φ → residuals y_k, H_k → solve for δx̂0 → x0* ← x0* + δx̂0 | Vallado p. 756 (steps 1–7), pp. 768–769 (Algorithm 67) |
| rms = √(Σ y_kᵀW_k y_k / 2m); |(rms_old − rms_new)/rms_old| ≤ ε | Vallado p. 768, Eq. (10-18); p. 757, Eq. (10-13) (page images); lesson |
| P0 = Λ⁻¹ | Vallado p. 757, Eq. (10-14) (page image); lesson |
| "accurate only if the models match reality" | Vallado p. 757 (page image) |
| ε = eᵀP0⁻¹e; e = x̂0 − x0,true; "χ², 6 degrees of freedom: mean 6" | Chen 2018 Eq. (18); Chen 2023 Eqs. (7), (10), (11) (page image); lesson |
| "P knows only your models", "force-model errors grow with time" | Vallado pp. 757, 825 |

## Lesson text versus book

- The lesson's "(Vallado §10.6, Eqs. 10-25 to 10-27)" agrees with the pages
  read (pp. 779–780, header §10.6); the lesson's A is Vallado's F.
- The lesson's weighted rms with 1/(2m) is Vallado's Eq. (10-18) with
  n_meas = 2.
- The lesson's "(mean 6)" for the NEES is supported by Chen 2023 Eq. (11)
  (E[ε] ≈ n_x); Chen 2018 Eq. (18), cited by the lesson, gives the definition
  and the χ² law.

## Left out (no source read, or a spoiler)

- The elements of G (D5) and of H̃ (D6); a numeric range rate from given
  vectors; a product of two given STMs (drills).
- The weakest direction with one station and Vallado's along-track rule
  (p. 772): the lesson asks the learner to predict this before the project.
- Earth-orientation details (precession, nutation; lesson §3.7 pointer):
  not in the lecture. Signal delays, biases and site errors are named once
  (row 8) and left out of the model, as in the lesson.
- Finite-difference testing of the STM is only implied by the nudge test
  (two full runs against Φ δx0); the step-size advice is left to the lesson.

## Narration choices for the voice (Phonon, Preston)

- "Vallado" is never spoken ("the book").
- Acronyms written unspaced: RMS, NEES. "Geos three" is written as a word
  (the satellite name GEOS-III is on screen).
- "linearize" in the narration (American spelling for the voice); the screen
  keeps the lesson's "linearise".
- Avoided by the style check: "guess" and "predict" in statements (the
  checker reads them as prompts); "Your first orbit at epoch", "a start close
  to the truth", "decide which direction".
- "two by six" was heard "2x6"; the narration says "a matrix with two rows
  and six columns". "A depends on" was heard "it depends on"; now "The matrix
  A depends on". "The sixth changes nothing" was heard "six"; now "The next
  one changes nothing". "at time t moves" was heard "team"; reworded.
- Listen check (cut clips of the render, faster-whisper small.en, no prompt):
  Geos three, Herrick Gibbs, Gauss's, Hamiltonian, symplectic, Lambda, NEES,
  chi square, covariance, differential correction and epoch were heard as
  written. "Phi" was heard "phi" in most clips, but "pi" (block ending
  "the state transition matrix, Phi.", also a CUT-END flag) and "fehse"
  ("In plain words, Phi is ...") once each: those two blocks now say "It is
  called Phi, the state transition matrix." and "this matrix is a table of
  sensitivities". Respelling request: Phi -> "fye" (not added by me).
  "six by six system" was heard "6x6" in the plain block; it now says "one
  system for six unknowns" (the screen keeps Λ: 6 × 6).
  After the verifier round: "range rate" in the goals block was heard
  "range tree" in two renders; the block now says "linearize range, and range
  rate" (heard right). "H tilde" was heard "H tilled" in two renders; the
  block now says "Its partials form the matrix H tilde". "by a factor of three
  in sigma" was heard "and sigma"; now "sigmas that are three times too
  small". PHONON_RESPELL now maps Phi -> "fee": Phi heard "phi" in every
  checked clip.

## Render

Final render (scratchpad `lectures_v4/m08/L4.mp4`): see the end of this
file for the render after the verifier round. Earlier render: 8.5 min (511 s),
46 narration blocks, 1324 words, 32 citations, 0 visual findings, 0 style
warnings. Long silences: the three prediction pauses (2.7 s each) and the
three quick-check pauses (3.7–4.2 s) only. Frame review: a frame at the end
of every block (four contact sheets) and one frame every 2 s over the
time-line, station-sketch and iteration/divergence passages; fixes made
after the first render: station sketch redrawn (labels off the arrows),
axis labels moved to the arrow tips (no overlap with bars or curves), the
divergent fit on its own log axis (the growth is visible), "left out" note
replaces ρ = r − R instead of crowding it, larger dots on the nudge plot.

Audio: the per-clip and full-track audits (46 cues, peak 0.784, no
clipping, clicks or overlaps) list only recogniser number normalisation
("nineteen ninety five", "twelve thousand"); the cut clips are heard
"1995" and "12,000". Listen check of the reworded blocks: heard as written.

### Render after the verifier round (L4_batch_od.verification.md)

Fixes: #30 one pass shown as "not determined (Λ singular)" (no number;
assert on the condition number only); #1 "ten of those observations",
"10 observations"; #2 "More data, and a more precise force model, gave the
better orbit."; #41 "sigmas that are three times too small"; the ten yellow
dots drawn on top of the blue ones; Kalman label "updates as the data
arrive" (arrows step from pass to pass); the divergence axis titled
"weighted RMS"; "…, unless estimated" on screen.

Final render (after the conductor check: "With one pass, the state is not fully determined."): 8.6 min (514.0 s), 46 blocks, 1332 words, 32 citations,
0 visual findings, 0 style warnings, 6 intended pauses (2.7–4.2 s). Audio
audit: 46 cues, peak 0.779, no clipping, clicks or overlaps; 2 items, both
recogniser number normalisation ("nineteen ninety five" heard "1995",
"twelve thousand" heard "12,000"). Changed blocks heard as written.

On-screen citation strings were measured (manim Text, font 18) after the
conductor check: the NEES block's citation was 15.5 units wide and was
clipped at the left edge; it now reads "Chen 2018 (arXiv:1807.08855),
Eq. (18); Chen 2023 (arXiv:2306.07225), p. 6, Eqs. (10)–(11); lesson"
(12.7 units; Chen 2018 Eq. 18 is on p. 2, see row 32). The symplectic block
now cites "Cunningham et al., AAS 26-795, NTRS 20260005716, p. 4,
Eqs. (9)–(11); lesson m08 L4" (11.1 units). Every other citation is at most
10.5 units wide (the frame allows about 13.9).
