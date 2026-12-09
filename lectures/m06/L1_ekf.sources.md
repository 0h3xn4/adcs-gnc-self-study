# m06.L1 — Extended Kalman filter: claims table

Lecture source: `lectures/m06/L1_ekf.py` (five ideas, each with a prediction
pause or a quick check; recap as a picture montage; layout, helpers and
colours from the approved M01 lectures and the M05 lectures).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. **Vallado** = D. A. Vallado,
*Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm 2013
(the narration says "the orbit book of Module three"; the voice mispronounces
the name). **NFBP** = J. R. Carpenter, C. N. D'Souza (eds.), "Navigation
Filter Best Practices", NASA/TP-2018-219822, 2018 (NTRS 20180003657; PDF in
`$S/open/nfbp/`; the Editor's Preface is PDF page 13, printed page v).
**Chen 2023** = Z. Chen, H. Biggie, N. Ahmed, S. Julier, C. Heckman, "Kalman
Filter Auto-tuning through Enforcing Chi-Squared Normalized Error
Distributions with Bayesian Optimization", arXiv:2306.07225v1 (PDF in
`$S/open/chen2023/`; printed page = PDF page). **Wang & Bao 2020** = S. Wang,
Q. Bao, "Decorrelated Unbiased Converted Measurement for Bistatic Radar
Tracking", arXiv:2004.00793v1 (downloaded in this session to
`$S/open/wangbao2020/`; printed page = PDF page). **NumPy** = docstring of
`numpy.arctan2`, NumPy 2.5.5 (the course venv), section "Returns".
Pages are printed page numbers. "Page image" means that I read the passage
or equation from a rendered image of the page, not from the text layer.
Page images read in this session: M&C pp. 2, 258, 464, 465, 466, 467, 468,
469; Vallado pp. 763, 764, 782; NFBP p. v (PDF 13); Chen 2023 pp. 6, 7;
Wang & Bao 2020 pp. 1, 2. Text layer read: NFBP pp. v, 1 (Ch. 1 intro);
Wang & Bao pp. 1–2; Chen 2023 §III (pp. 6–7); M&C pp. 2, 251, 258,
462–469; Vallado pp. 763–765, 782, 801, 803.

**Notation (lesson versus sources).** The lecture follows the lesson
`lessons/m06/L1_ekf.md`: z for the measurement (M&C: y), Q for the discrete
process noise (M&C Eq. 12.131: Υ Q Υᵀ), F and H for the Jacobians, F
evaluated at x̂⁺ and H at x̂⁻ (M&C Table 12.3: F ≡ ∂f/∂x at x̂ in the
continuous propagation, H ≡ ∂h/∂x at x̂⁻), the discrete predict step of the
lesson x̂⁻ = f(x̂⁺), P⁻ = F P⁺ Fᵀ + Q (M&C give the discrete linear form
in Eqs. 12.129 and 12.131 and the continuous EKF propagation in Table
12.3). Bearing = atan2(d_y, d_x), counter-clockwise from +x. NEES
ε = eᵀP⁻¹e with e = x − x̂ (Chen 2023 Eq. 7). No disagreement between the
lesson and the sources was found; the lesson's claim that the converted
mean lies closer to the sensor is a computed result in the lecture (Wang &
Bao state only that the polar-to-Cartesian conversion is biased).

**Examiner rule.** See the docstring of the lecture file. The lecture never
shows a row of the range/bearing Jacobian or its numbers (D1, drills
g_range_row, g_bearing_row); it says that one row lies along the line of
sight and one across (as the lesson does) and leaves which is which to D1.
It never shows an element of Q of the CV model (D2, drill g_cv_q). It never
gives a wrapped bearing innovation in degrees (drill g_bearing_innovation).
It never gives the conversion bias or a standard deviation of the banana as
a number or formula (drills g_polar_mean_bias, g_polar_y_std): the
histogram along the line of sight has no number ticks; only average NEES
values appear. No scalar update with numbers (drill g_scalar_update). The
"Check yourself" questions are not posed as quiz questions. Inside the file,
Jacobians come from central differences and the reference Jacobian from
mpmath's numerical derivative; Q comes from numerical quadrature.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Narration and card: "dozens of missions in the Gemini and Apollo era". NASA navigators designed and operated EKFs for dozens of Gemini/Apollo-era missions, well over one hundred Space Shuttle missions and numerous robotic missions, without a failure ever attributed to an EKF. | NFBP, Editor's Preface, p. v | page image (PDF p. 13) |
| 2 | The EKF does not have the guaranteed convergence of the linear Kalman filter; the threat of divergence made attitude control engineers initially slow to adopt it. | M&C Ch. 1, p. 2 | page image |
| 3 | Recap of M05 L4: NEES = error in units of the covariance; averaged over Monte Carlo runs it must stay inside the χ² bounds; above the upper bound the filter is optimistic (overconfident). | Chen 2023 §III.A–B, pp. 6–7, Eqs. (7), (11)–(14) | page images; thumbnails computed (χ² samples) |
| 4 | A large class of orbit and attitude estimation problems involve nonlinear models; the probability density is altered as it passes through nonlinear elements. "Lopsided, no longer a bell" describes the computed histogram of y = x². | M&C §12.3.7.2, pp. 466–467 | page images; numeric (skewness asserted) |
| 5 | The EKF assumes the true state is sufficiently close to the estimate; the error dynamics are then represented by a linearized first-order Taylor series. | M&C §12.3.7.2, p. 467 | page image |
| 6 | The slopes are the Jacobians: F = ∂f/∂x at the estimate, H = ∂h/∂x at the predicted state x̂⁻. | M&C §12.3.7.2, p. 467, Table 12.3 | page image |
| 7 | The mean goes through f and h (full nonlinear model for propagation, residual y − h(x̂⁻)); the covariance uses F and H with the same propagation/update equations as the linear filter. Table: x̂⁻ = f(x̂⁺), P⁻ = FP⁺Fᵀ + Q, ν = z − h(x̂⁻), x̂⁺ = x̂⁻ + Kν, S = HP⁻Hᵀ + R, K = P⁻HᵀS⁻¹; the gain K = P⁻HᵀS⁻¹ (Eq. 12.126) also contains H, so the narration says "the covariance and the gain use the Jacobians" (column header "covariance and gain: F and H"). | M&C §12.3.7.2, p. 467, Table 12.3 and text; §12.3.7.1, p. 466, Eq. (12.131); p. 464, Eq. (12.126) | page images |
| 8 | Plain words: the estimate rides the curve, its uncertainty the tangent line. | restates row 7 | — |
| 9 | Joseph form P⁺ = (I − KH)P⁻(I − KH)ᵀ + KRKᵀ is valid for any gain; with the optimal gain it reduces to (I − KH)P⁻; it can be used when numerical instabilities are a concern; numerical instabilities can make the covariance non-positive definite and the Joseph form helps. | M&C §12.3.7.1, p. 464, Eq. (12.124); p. 465, Eq. (12.127) and text; §12.3.7.4, p. 468 | page images |
| 9a | Square root methods guarantee positive definiteness, but typically require 50–150 % more computational time than the standard Kalman filter. | M&C §12.3.7.4, p. 469 | page image |
| 10 | Quick check answer: with linear f and h the EKF is the linear Kalman filter; each Jacobian is the model matrix. | M&C §12.3.7.1, p. 465, Table 12.1 versus §12.3.7.2, p. 467, Table 12.3 and "same covariance propagation and update equations" | page images; numeric (central-difference Jacobian of Φx equals Φ, asserted) |
| 11 | Key: the EKF is the linear filter run on tangent lines; the nominal values are replaced by the current estimates. | M&C §12.3.7.2, p. 467 | page image |
| 12 | The range/bearing example, state, h(x) and the notebook target's z = (670.8 m, 153.4°). | course example (lesson m06 L1); numbers computed | numeric (asserted) |
| 13 | H has one row along the line of sight and one across (which is which: D1). | lesson m06 L1 "Jacobians"; computed with central differences (asserted, not shown) | numeric |
| 14 | The CV model is linear, so F is exact. | computed (Jacobian of Φx = Φ, asserted) | numeric |
| 15 | Velocity noise reaches the position during one step; the one-step cloud matches the Q integral; Q is not zero in the position rows; derive the entry (D2). | M&C §6.2.4, p. 258, Eq. (6.84) (conversion of a spectral density to a discrete covariance); simulation computed | page image; numeric (sample covariance vs quadrature asserted) |
| 16 | Central differencing: perturb each state by +δ and −δ, divide the difference by 2δ. | Vallado §10.4.1, p. 764, Eq. (10-17) | page image |
| 17 | Orbit determination finds partial derivatives (and H) by finite differencing; central differencing is more accurate but needs more computation (more trajectories/function calls) than the one-sided form; for a six-parameter state the book needs twelve trajectories. | Vallado §10.4.1, pp. 763–764, Eq. (10-17); §10.6, p. 782 | page images |
| 18 | Computed: error of central differences falls with smaller steps down to about 2 mm, then grows again; the one-sided difference never gets as close. | computed at the notebook state, reference Jacobian from mpmath (40 digits) | numeric (asserted) |
| 19 | Key: trust a hand-derived Jacobian only when central differences agree, over several step sizes. | Vallado §10.4.1, p. 764, Eq. (10-17); "several step sizes" = lesson instruction | page image |
| 20 | atan2 returns angles in [−π, π]. | NumPy 2.5.5 `arctan2` docstring, "Returns" | text (docstring) |
| 21 | Computed: the bearing of a target crossing the −x axis jumps from +π to −π. | computed | numeric (asserted) |
| 22 | Computed: raw innovation almost −2π; one update with it moves the estimate about 3 km; wrapped into [−π, π) the update lands next to the truth. | computed (EKF update with central-difference H) | numeric (asserted) |
| 23 | Key: wrap every angle innovation (instruction). | lesson m06 L1 "Angles need wrapping" (instruction) | — |
| 24 | EKF assumption restated (true state close enough to the estimate for the linear approximation). | M&C §12.3.7.2, p. 467 | page image |
| 25 | Computed: 1° bearing error → thin cloud, the straight ellipse fits; 15° → the cloud bends into an arc. | computed (300 samples) | numeric (asserted) |
| 26 | The cloud mean lies closer to the sensor (computed); converting polar measurements to Cartesian is biased; the first-order expansion shows no bias, the second-order term does. | Wang & Bao 2020, §III.A, p. 2, Eqs. (7)–(8) and text (monostatic polar-to-Cartesian bias named there) | page image; numeric (mean asserted) |
| 27 | Computed: along the line of sight the ellipse is 20 m thick (2σ), the cloud spreads far toward the sensor; P is too small there, so the filter is overconfident. | computed; "overconfident" = covariance too small relative to the true error (Chen 2023 §III.B, p. 7) | numeric (asserted) |
| 28 | NEES of the 300 samples against the ellipse: about 1.8 (inside the 99 % band) at 1°, about 120 at 15°. | Chen 2023 §III.A–B, pp. 6–7, Eqs. (7), (11), (12), (14); values computed | page images; numeric (asserted) |
| 29 | Key: the straight ellipse cannot follow the curved cloud; its mean is off and, along the line of sight, its P is too small (computed: across the line of sight the linearized std 261.8 m exceeds the true 253.1 m, so the restriction is needed); ask how accurate the linearized model is. | M&C §12.3.7.4, p. 469 | page image |
| 29a | Attitude example: the quaternion kinematic model loses normalization in a straightforward linearization ("later in this module you meet it again" = lesson m06 L4 (MEKF)). | M&C §12.3.7.4, p. 469 | page image |
| 30 | Recap keys: rows 7, 17, 23, 26–28. | as those rows | — |

## Computed on screen (no citation needed)

- Recap thumbnails of M05 L4: averages of 100 χ²(2) values per step (consistent) and four times that
  (overconfident) against the lesson's 95 % band [1.63, 2.41] (asserted).
- x ~ N(1, 0.45²) through y = x²: histogram of 20 000 samples, peak left of f(mean), skewness > 0.8 (asserted).
- Tangent of x² at x̂ = 1: slope 2 (asserted by a central difference).
- Notebook target x = (−600, 300, 10, −2), sensor at the origin: r = 670.8 m, θ = 153.4° (asserted).
- One CV step (Δt = 1 s, q = 1): 600 simulated runs (400 substeps) against the quadrature of the Q
  integral; the 2σ ellipse is drawn without numbers (asserted to match).
- Central and one-sided difference errors for ε from 10² m to 10⁻¹² m; best central step 1.8 mm ("about
  2 mm"), central minimum more than 100 times smaller than the one-sided minimum (asserted).
- Target from (−600, 250) m with velocity (2, −5) m/s: bearing jumps at t = 50 s (asserted).
- Prediction (−500, 30), truth (−500, −30), P⁻ = diag(20², 20², 2², 2²), R = diag(5², (0.5°)²): raw
  innovation −2π + 0.12 rad, jump 2.9 km ("about 3 km"); wrapped update within 10 m of the truth
  (asserted).
- One fix, r = 1000 m ± 5 m, bearing σ 1° and 15°, 300 samples: average NEES 1.80 inside the 99 % band
  [1.72, 2.31]; 119 ("about 120") at 15° (asserted). 2σ thickness of the ellipse along the line of sight
  20 m (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| `ε = eᵀP⁻¹e` (recap) | Chen 2023 p. 6, Eq. (7) |
| `F = ∂f/∂x |x̂⁺`, `H = ∂h/∂x |x̂⁻` | M&C p. 467, Table 12.3 (F at x̂; lesson: x̂⁺) |
| table: `x̂⁻ = f(x̂⁺)`, `P⁻ = FP⁺Fᵀ + Q`, `ν = z − h(x̂⁻)`, `x̂⁺ = x̂⁻ + Kν`, `S = HP⁻Hᵀ + R`, `K = P⁻HᵀS⁻¹` | M&C p. 467, Table 12.3; p. 466, Eq. (12.131); p. 464, Eq. (12.126) |
| `P⁺ = (I − KH)P⁻(I − KH)ᵀ + KRKᵀ`; optimal K: `P⁺ = (I − KH)P⁻` | M&C p. 464, Eq. (12.124); p. 465, Eq. (12.127) |
| `∂(Φx)/∂x = Φ`, `∂(Hx)/∂x = H` | M&C Tables 12.1 and 12.3; numeric |
| `x = [p_x, p_y, v_x, v_y]`, `h(x) = [√(d_x² + d_y²); atan2(d_y, d_x)]`, `d = p − s` | lesson m06 L1 (course example) |
| `Q = ∫₀^Δt Φ(s) G q Gᵀ Φ(s)ᵀ ds` | M&C p. 258, Eq. (6.84) (G Q Gᵀ with the spectral density q) |
| `∂h/∂x_j ≈ [h(x + εe_j) − h(x − εe_j)] / (2ε)` | Vallado p. 764, Eq. (10-17) |
| `ν_θ = z_θ − h_θ(x̂⁻) = ?`, `≈ −2π`, `wrap into [−π, π)` | computed; lesson instruction |
