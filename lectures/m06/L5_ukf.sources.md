# m06.L5 — Unscented Kalman filter: claims table

Lecture source: `lectures/m06/L5_ukf.py` (six ideas, each with a prediction
pause or a quick check; recap as a picture montage; layout, helpers and
colours from the approved M01 lectures and the earlier M06 lectures).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014 (printed pages).
**Vedvik & Karlgaard 2024** = S. Vedvik, C. D. Karlgaard, "Iterated
Sigma-Point Kalman Filtering for Trajectory Reconstruction",
NASA/TM-20240001235, March 2024 (NTRS 20240001235; PDF in
`$S/open/vedvik2024/`; printed page = PDF page − 4).
**Markley et al. 2005** = F. L. Markley, J. L. Crassidis, Y. Cheng,
"Nonlinear Attitude Filtering Methods", AIAA 2005-5927 (NTRS 20050212421;
PDF in `$S/open/markley2005/`; page "N of 32" = PDF page N).
**Luo et al. 2010** = X. Luo, I. M. Moroz, I. Hoteit, "Scaled unscented
transform Gaussian sum filter: theory and application", arXiv:1005.2665v1
(PDF in `$S/open/luo2010/`; printed page = PDF page).
**Ebeigbe et al. 2021** = D. Ebeigbe et al., "A Generalized Unscented
Transformation for Probability Distributions", arXiv:2104.01958v2 (PDF in
`$S/open/ebeigbe2021/`; printed page = PDF page).
These are the sources the lesson cites (`sources/m06.md`); all four open
sources were downloaded in this session from ntrs.nasa.gov and arxiv.org.
"Page image" means that I read the passage or equation from a rendered
image of the page, not from the text layer. Page images read in this
session: M&C pp. 239, 240, 242, 243, 263, 465, 467; Vedvik & Karlgaard
pp. 3, 5, 6, 21, 26; Markley et al. 2005 pp. 2, 17, 18, 19; Luo et al.
pp. 2, 6, 7, 9, 10; Ebeigbe et al. p. 3. Text layer read: Vedvik &
Karlgaard pp. i–26 (abstract, §§1–4); Markley et al. 2005 §I and §VI;
Luo et al. §§1–3.2.2; Ebeigbe et al. §§I–II.A; M&C pp. 239–243, 263.

**Notation (lesson versus sources).** The lecture follows the lesson
`lessons/m06/L5_ukf.md`: n states, λ = α²(n + κ) − n, L Lᵀ = (n + λ)P with
the lower Cholesky factor, points 𝒳₀ = x̄, 𝒳ᵢ, 𝒳ₙ₊ᵢ = x̄ ± L₍:,ᵢ₎, weights
W₀ᵐ = λ/(n + λ), W₀ᶜ = W₀ᵐ + 1 − α² + β, Wᵢ = 1/(2(n + λ)). Vedvik &
Karlgaard write L (augmented length) for the lesson's n and w⁽ᵐ⁾, w⁽ᶜ⁾ for
the weights (Eqs. 4, 7); they augment the state with the process noise,
the lesson does not (it adds Q, as Luo et al. Eq. 11b/14a do). Luo et al.
use another parameterisation (their λ is the lesson's κ, their weights are
divided by α²); substituting shows that their points and weights equal the
lesson's points and mean weights, so their Eq. (5) applies (also asserted
numerically in the scene code). The update follows the lesson: S = P_zz +
R, K = P_xz S⁻¹, x̂⁺ = x̂⁻ + K(z − ẑ), P⁺ = P⁻ − K S Kᵀ; this is Markley et
al. 2005 Eqs. (88a)–(88b) with P^vv = P^yy + R (p. 18), and Vedvik &
Karlgaard Eq. (10) with one iteration (their y, ȳ = the lesson's z, ẑ).
Luo et al. Eq. (16a) writes the innovation with H(x̂ᵇ) instead of ẑ; the
lecture does not cite Eq. (16a) for the innovation. No disagreement
between the lesson and the sources was found. Recap of L4 in M&C notation
(δϑ for the lesson's δθ, Δξ for its Δβ).

**Settings used for the worked examples.** Chapter 1 (n = 1) uses α = 1,
κ = 1.5, β = 2: λ = 1.5, √(n + λ) = √2.5 ≈ 1.58 ("about one point six
sigma"), W₀ᵐ = 0.6, Wᵢ = 0.2 (lesson weights, V&K Eq. 7). The weights depend
only on α²(n + κ); 2.5 is not α²(n + κ) for any draw of drill g_ut_weights,
so no drill answer appears (asserted in the code). Chapters 3 and 5 (n = 2)
use the first column of Vedvik & Karlgaard Table 1 ("UKF1": α = √(3/n), β =
3/n − 1, κ = 0, so √(n + λ) = √3 ≈ 1.73, "about one point seven sigma"); no
weight of that setting is shown or spoken. Chapter 2 starts from α = √1.5,
κ = 0 (β = 2 in the code; it does not change the mean weights) and shrinks α
to 0.3 (λ = −1.82); numbers are shown only for α = 0.3.

**Examiner rule.** See the docstring of the lecture file. The lecture
never shows or speaks the unscented variance of a quadratic, its formula,
or which parameters make it exact (derivation D8, drill g_ut_scalar_var);
it says "exact only for some parameter choices; find out which in D8", as
the lesson does, and the scene code checks that sentence numerically
without showing it. It never writes the three transform formulas (mean,
P_yy, P_xy; the lesson's "write the three formulas yourself"); it says that
all three are weighted sums and repeats the lesson's two hints (which
deviations, its shape). Weights are shown only for α²(n + κ) = 2.5 (chapter 1) and
α = 0.3, κ = 0 (chapter 2), values that no draw of drill g_ut_weights
(α ∈ {1, 0.5, 0.8}, κ ∈ {0, 1, 2, 3 − n}) can produce; while α shrinks only
bars without numbers (square-root scale) move. No
EKF/UKF NEES run of the notebook is shown, and the notebook question
("which filter is overconfident at the start") is not answered. The
lecture does not say how the grader checks anything.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | ASPIRE, the third test flight of the Advanced Supersonic Parachute Inflation Research Experiment sounding rocket, tested the Mars 2020 parachute (Wallops Island, 7 September 2018). A NASA report (March 2024) reconstructed its trajectory from real flight data (IMU, GPS, radar, weather balloon) with sigma-point filters, the UKF and the DDF. Trajectories nearly identical in large scale to the earlier reconstruction with the iterated EKF (a linearized filter); the second-order filters have smaller uncertainties. | Vedvik & Karlgaard 2024, §3.2 and §3.2.1, p. 21; §1, p. 3 (IEKFS uses linearized approximations); abstract | page images (pp. 3, 21) |
| 2 | Recap of L4 (MEKF): the estimate is a full unit quaternion, the error a three-component rotation vector, q_true = δq(δϑ) ⊗ q̂; the filter estimates the error state [δϑ; Δξ] (attitude and bias error); after the update the reset moves the update into q̂ and sets the error to zero. | M&C §6.1.3, p. 239, Eqs. (6.11)–(6.12); §6.2.1.2, pp. 242–243, Eqs. (6.23a), (6.24) | page images |
| 3 | The unscented filter rests on the premise that, with a fixed number of parameters, it should be easier to approximate a Gaussian distribution than an arbitrary nonlinear function (in contrast to the EKF's linearization). | Markley et al. 2005, §VI, p. 17; §I, p. 2 | page images |
| 4 | Keep the function exact; propagate a cluster of points through it instead of linearizing; the mean is a weighted average of the propagated points. | Vedvik & Karlgaard 2024, §1, p. 3; §2.1, p. 5, Eqs. (4)–(6) | page images |
| 5 | One state, α = 1, κ = 1.5: points at the mean and at ±√(n + λ) σ = ±√2.5 σ ≈ 1.6 σ; centre mean weight λ/(n + λ) = 0.6, other weights 1/(2(n + λ)) = 0.2. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4), (7) | page image; numeric (asserted) |
| 6 | Key: approximate the distribution, not the function; keep the function exact. | Markley et al. 2005, §VI, p. 17 | page image |
| 7 | n states, mean, covariance; choose α, β, κ; λ = α²(n + κ) − n; points from the square root of (n + λ)P. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4), (7) and text below Eq. (7) | page image |
| 8 | Any matrix square root can be used (Luo: "an square root matrix"); the square root is typically a Cholesky factor; the course uses the lower one; the points are the mean and the mean ± each column; 2n + 1 points. | Luo et al. 2010, §3.1, p. 6, Eq. (3); Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (4); course choice: lesson L5 | page images |
| 9 | Each point has a weight; the centre point has separate mean and covariance weights; all other points share one weight. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7) | page image |
| 10 | Plain words: the weighted points reproduce the mean and covariance exactly, for any choice of the parameters. | Luo et al. 2010, §3.1, p. 6, Eq. (5) and the sentence after it | page image; numeric (asserted for 25 values of α) |
| 11 | Smaller α: the points move toward the mean and the centre weight becomes negative (computed: α = 0.3, κ = 0 gives W₀ ≈ −10.1, others ≈ 2.78); Table 1 lists α = 10⁻³ with w₀⁽ᵐ⁾ = 1 − 10⁶. | Vedvik & Karlgaard 2024, §2.1, p. 6, Table 1 (UKF2 column) | page image; numeric (asserted) |
| 12 | β enters only the centre covariance weight; β = 2 is suggested for a Gaussian; κ is another tuning parameter, κ = 0 in all three settings of Table 1; negative λ can lead to a covariance estimate that is not positive definite. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7); p. 6, text above and in Table 1; Luo et al. 2010, §3.1, p. 7 (after Eq. 6b) | page images |
| 13 | Key: small α keeps the points close and makes the centre weight large and negative. | Vedvik & Karlgaard 2024, §2.1, p. 6, Table 1 | page image; numeric |
| 14 | Five sigma points in range and bearing (UKF1, √3 ≈ 1.7 σ); the two range points differ from the centre only in range, by √3 · 5 m ≈ 9 m, so at this scale they sit on the centre point (ring on screen); pushed through the conversion they lie on the bent cloud. | Vedvik & Karlgaard 2024, §2.1, pp. 5–6, Eqs. (4), (8), Table 1 | page images; numeric (points lie on their range arcs, asserted) |
| 15 | Mean, covariance and cross-covariance are all weighted sums over the points (formulas left to the learner, as in the lesson). | Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (9) | page image |
| 16 | Linear map: exact for any α, β, κ; the weighted points carry the exact mean and covariance, so mean, covariance and cross-covariance of y = Mx + c come out exact. | Luo et al. 2010, §3.1, p. 6, Eq. (5) | page image; numeric (asserted for four parameter sets, incl. Pxy = P Mᵀ) |
| 17 | Quadratic xᵀMx: the true mean is the function at the mean plus a second-order term with P (Taylor series about the mean; higher terms need third and higher derivatives, zero for a quadratic); the unscented mean matches it up to the second-order term, so for a quadratic it is exact. | Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10) (basic UT); scaled UT mean = Ebeigbe's UT with κ → λ (substitution), so Eq. (10) applies | page image; numeric (asserted for three parameter sets) |
| 18 | The EKF uses only the function at the mean (h(x̂⁻) in the update; f(x̂) in the propagation), so it misses tr(MP); in the first example 0.2025. | M&C §12.3.7.2, p. 467, Table 12.3; Ebeigbe et al. 2021, §II.A, p. 3, Eq. (9) | page images; numeric (1.2025 − 1 = σ² asserted) |
| 19 | The variance of a quadratic is exact only for some parameter choices (which ones: D8, not said). | computed from the weights of Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7) (the equation gives only the weights; the statement itself is computed); checked numerically in the scene code for one exact and one inexact setting, not shown | numeric (asserted, hidden) |
| 20 | Key: linear maps exact; quadratic mean exact; the EKF misses the trace term. | Luo et al. 2010, Eq. (5); Ebeigbe et al. 2021, Eqs. (9)–(10) | as rows 16–18 |
| 21 | UKF update: sigma points of the prior through h; their weighted sums give ẑ, its covariance and the cross-covariance with the state; S = P_zz + R (measurement noise additive). | Vedvik & Karlgaard 2024, §2.1, p. 6, Eqs. (8)–(9); Markley et al. 2005, §VI, pp. 17–18, Eqs. (91)–(93) and P^vv = P^yy + R | page images |
| 22 | K = P_xz S⁻¹; x̂⁺ = x̂⁻ + K(z − ẑ); P⁺ = P⁻ − K S Kᵀ. | Markley et al. 2005, §VI, p. 17, Eqs. (88a)–(88b); Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (10) (one iteration) | page images; numeric (update moves toward the truth, P⁺ positive definite) |
| 23 | Quick check: for a linear h the UKF update is exactly the Kalman filter (same S, same gain). | Luo et al. 2010, §3.1, p. 6, Eq. (5); M&C §12.3.7.1, p. 465, Table 12.1 | page images; numeric (UKF S, K, P⁺ equal KF ones for three parameter sets, asserted) |
| 24 | Time update: propagate the points through f and add Q; the course's CV model is linear, so the KF prediction is already exact. | Luo et al. 2010, §3.2.1, p. 9, Eq. (11b); p. 10, Eq. (14a); exactness: row 16 | page images |
| 25 | Key: the update keeps the standard Kalman form; only the predicted moments (covariance propagation and pre-update) come from the sigma points. | Markley et al. 2005, §I, p. 2 ("standard Kalman form in the post-update") | page image |
| 26 | Cost per measurement update: one Cholesky factor (matrix square root) and 2n + 1 evaluations of h (a nonlinear time update needs a second set of sigma points, V&K p. 6); no Jacobians; applicable to non-differentiable functions. | Vedvik & Karlgaard 2024, §2.1, pp. 5–6, Eqs. (4), (8); Markley et al. 2005, §I, p. 2 | page images |
| 27 | Still Gaussian: for multi-peaked, heavy-tailed or skewed posteriors the mean and covariance are not sufficient and performance may suffer; particle filters overcome this; Gaussian sum filters are another approach for nonlinear/non-Gaussian problems. | Markley et al. 2005, §I, p. 2; Luo et al. 2010, §1, p. 2 | page images; two-peak picture computed |
| 28 | A plain UF on the quaternion forms the predicted quaternion as an averaged sum of quaternions, so the unit norm is not guaranteed (computed example: average of two unit quaternions has length 0.91). | Markley et al. 2005, §I, p. 2; §VI, p. 18 | page images; numeric (asserted) |
| 29 | The fix: Crassidis and Markley's attitude UF (USQUE) uses an unconstrained three-component attitude error (generalized Rodrigues parameters) and a reset, as the MEKF. | Markley et al. 2005, §VI, p. 18, Eqs. (94)–(95) and text; Ref. 33 = Crassidis & Markley 2003 | page image |
| 30 | Simulation (magnetometer and gyro, Earth-pointing LEO spacecraft): initial errors −50°, 50°, 160°: EKF almost 8 h to converge below 0.1°, USQUE under 30 min; with good initial estimates both agree to within 1 µrad (spoken "one millionth of a radian"). M&C: the UKF provides a more robust approach to initial condition errors. | Markley et al. 2005, §VI, p. 19; M&C §6.2.5, Example 6.2, p. 263 | page images |
| 31 | Key: the unscented filter helps with strong nonlinearity and a poor start, but still rests on one Gaussian. | Vedvik & Karlgaard 2024, §1, p. 3 (linearizations poor when highly nonlinear or initial conditions grossly inaccurate); §4, p. 26 (anticipated useful for poor initial conditions); Markley et al. 2005, §I, p. 2; §VI, p. 19 | page images |
| 32 | Recap (key, one block): distribution not function; 2n + 1 points from the Cholesky factor with weights; points follow the bend; linear exact, quadratic mean exact; Kalman form; still Gaussian. | on screen (short form): Markley et al. 2005, §§I, VI; Vedvik & Karlgaard 2024, §2.1; Luo et al. 2010, Eq. (5); Ebeigbe et al. 2021. In full: Markley et al. 2005, §VI, p. 17; §I, p. 2; Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4), (7); Luo et al. 2010, §3.1, p. 6, Eq. (5); Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10) | as rows 3–9, 14, 16–18, 25, 27 |

## Computed on screen (no citation needed)

- Chapter 1: x ~ N(1, 0.45²), y = x², α = 1, κ = 1.5; points 0.29, 1.00, 1.71 (1 ± √2.5·0.45), weights 0.6,
  0.2, 0.2; images 0.083, 1.000, 2.929; weighted mean 1.2025 → "1.20"; mean of 20 000 samples (seed 11, as in L1) 1.2037 →
  "1.20"; tangent (EKF) 1.00; difference 0.2025 = σ² (asserted).
- Chapter 2: P = [[1.6, 0.7], [0.7, 0.9]], start α = √1.5, κ = 0 (n = 2): √(n + λ) = √3, W₀ = 1/3 (bars
  only, square-root scale: height ∝ sign(W)·√|W|, no numbers);
  α → 0.3, κ = 0: λ = −1.82, spread √0.18 = 0.42 σ, W₀ = −10.1, Wᵢ = 2.78; for every α the weighted points
  give the same mean and P (asserted); Table 1, α = 10⁻³: W₀ = 1 − 10⁶ (asserted for n = 1, 2, 4).
- Chapter 3: the lesson 1 banana (range 1000 ± 5 m, bearing ± 15°, 300 samples, seed 1, same as L1):
  EKF average NEES 119.0 → "about one hundred twenty"; unscented mean (966.3, 0) m inside the arc, cloud mean
  (971.1, −26.3) m, unscented σ along the line of sight 47.9 m (EKF: 5 m); unscented average NEES 1.79 →
  "about one point eight", inside the 99 % band [1.72, 2.31] (asserted). No bias value or standard deviation is
  shown or spoken (L1 drills).
- Chapter 4: y = Mx + c with M = [[0.9, −0.5], [0.4, 0.8]]: unscented mean, covariance and cross-covariance
  equal M x̄ + c, M P Mᵀ, P Mᵀ (asserted); quadratic mean exact for three parameter sets (asserted); y = x²:
  1.00 + 0.2025 = 1.2025. D8 statement checked (UKF1 setting exact, α = 1, β = 0, κ = 0 not), not shown.
- Chapter 5: prior x̄ = (−600, 300) m, P = [[2500, 1200], [1200, 1600]] m², R = diag(10 m, 2°)², truth
  (−540, 250) m: five points, ẑ, P_zz, S, z, update to (−539.1, 265.2) m, P⁺ smaller than P⁻ (asserted);
  pictures only, no numbers. Linear h: UKF update = KF update (asserted). Bearings ±170°: raw average 0°,
  average relative to a reference with wrapped residuals 180° (asserted).
- Chapter 6: two-peak density 0.5 N(−1.6, 0.5²) + 0.5 N(1.6, 0.5²) and the Gaussian with the same mean and
  variance (asserted); two unit quaternions for ±50° about one axis, average length cos 25° = 0.906 → "0.91"
  (asserted). Bar lengths 8 h and 0.5 h are the source's numbers (simulation, Markley et al. 2005).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L4 recap: `q^true = δq(δϑ) ⊗ q̂`, `Δx = [δϑ; Δβ]`, `δϑ̂ ← 0` | M&C p. 239, Eqs. (6.11)–(6.12) (Δξ → Δβ, the course's bias error); p. 242–243, Eq. (6.23a) and text |
| `x̄ = 1, σ = 0.45`; `α = 1, κ = 1.5`; `x: 1, 1 ± 1.58σ`; `W: 0.6, 0.2, 0.2` | Vedvik & Karlgaard p. 5, Eqs. (4), (7) (L → n); values computed |
| `tangent: 1.00`, `3 points: 1.20`, `20 000 samples: 1.20` | computed (asserted) |
| `λ = α²(n + κ) − n`, `L Lᵀ = (n + λ) P` | Vedvik & Karlgaard p. 5, text under Eq. (7) and Eq. (4) (L → n) |
| `𝒳₀ = x̄, 𝒳ᵢ, 𝒳ₙ₊ᵢ = x̄ ± L₍:,ᵢ₎`, labels `L₍:,₁₎`, `L₍:,₂₎` | Vedvik & Karlgaard p. 5, Eq. (4); Luo et al. p. 6, Eq. (3) |
| `W₀ᵐ = λ/(n+λ)`, `W₀ᶜ = λ/(n+λ) + 1 − α² + β`, `Wᵢ = 1/(2(n+λ))` | Vedvik & Karlgaard p. 5, Eq. (7) |
| `W₀ ≈ −10.1`, `others ≈ 2.78`, `α = 10⁻³: W₀ = 1 − 10⁶` | computed (α = 0.3, κ = 0); Vedvik & Karlgaard p. 6, Table 1 |
| `β = 2 for a Gaussian`, `κ = 0 common`, `λ < 0: P may lose positive definiteness` | Luo et al. p. 7; Vedvik & Karlgaard p. 6 (text and Table 1) |
| `average NEES`, `EKF ≈ 120`, `unscented ≈ 1.8`, 99 % band | computed (χ² band as in L1) |
| `y = Mx + c`, "exact for any α, β, κ" | Luo et al. p. 6, Eq. (5); computed |
| `E[xᵀMx] = x̄ᵀMx̄ + tr(MP)`, braces "EKF", "missed" | lesson L5; Ebeigbe et al. p. 3, Eq. (9) (second-order term ½ Σ Pᵢⱼ ∂²λ/∂xᵢ∂xⱼ = tr(MP) for λ = xᵀMx); computed |
| `y = x²: 1.00 + 0.2025 = 1.2025` | computed |
| `S = P_zz + R`, `K = P_xz S⁻¹`, `x̂⁺ = x̂⁻ + K(z − ẑ)`, `P⁺ = P⁻ − K S Kᵀ` | Markley et al. p. 17, Eqs. (88a)–(88b), p. 18 (P^vv = P^yy + R); Vedvik & Karlgaard p. 6, Eqs. (9)–(10) |
| `+170°`, `−170°`, raw average `0°`, wrapped `180°` | computed |
| `‖q̄‖ = 0.91` | computed |
| "EKF: almost 8 h", "unscented: under 30 min", "−50°, 50°, 160°", "1 µrad" | Markley et al. p. 19 |
| `K = P_xz S⁻¹` (recap) | as above |
