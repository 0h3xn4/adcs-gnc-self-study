# m05.L1 — Random vectors and least squares: claims table

Lecture source: `lectures/m05/L1_least_squares.py` (five ideas, each with a
prediction pause or a question to the viewer; recap as a picture montage;
layout, helpers and colours from the approved M01 lectures and M04 L1).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014 (main source for least squares).
**Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (recap of M04 L4; correlation
coefficients). **NFBP** = J. R. Carpenter, C. N. D'Souza (eds.), "Navigation
Filter Best Practices", NASA/TP-2018-219822, 2018 (NTRS 20180003657; PDF in
`$S/open/nfbp/`; printed page numbers). **Ipsen 2025** = I. C. F. Ipsen,
"Solution of Least Squares Problems with Randomized Preconditioned Normal
Equations", arXiv:2507.18466v2 (PDF in `$S/open/ipsen2025/`; printed page
numbers = PDF page numbers). Pages are printed page numbers. "Page image"
means that I read the passage or equation from a rendered image of the page,
not from the text layer. Page images read in this session: M&C pp. 451, 452,
453, 455, 456, 460, 462, 466; Vallado pp. 233, 708, 747; NFBP pp. 11, 63,
105, 106; Ipsen pp. 1, 11, 13. Text layer read: M&C pp. 449–462, 466;
Vallado pp. 233, 262–263, 698, 708, 711, 747; NFBP pp. v (Editor's
Preface), 10–12, 63–64, 105–106; Ipsen pp. 1–5, 11, 13–15.

**Notation (lesson versus book).** The lecture follows the lesson: mean m,
covariance P = E[(x − m)(x − m)ᵀ], y = Hx + v, E[vvᵀ] = R,
J = (y − Hx)ᵀ W (y − Hx), W = R⁻¹, P = (HᵀR⁻¹H)⁻¹, thin QR H = Q₁R₁.
M&C write x^true, R ≡ E{vvᵀ} (Eq. 12.79) and J with a factor ½ and R⁻¹
(Eq. 12.80); the factor does not change the minimiser. NFBP writes μ for the
mean and ρ_xy for the correlation coefficient (Eq. 2.5); Vallado writes μ_αβ
(p. 747). Ipsen writes A, b, κ(A) for H, y, cond(H). The passive attitude
matrix A_BN with r_B = A_BN r_N is the course convention of Module 1.

**Examiner rule.** The lecture does not show or say var(a x₁ + b x₂)
(derivation D1; NFBP Eq. 2.13 is that result and is not shown) or the fused
estimate of two scalar measurements (derivation D2). It does not say which
affine map of z gives samples of N(m, P): the lesson leaves this to the
learner, and NFBP Eq. (A.6) (the zero-mean form) is not shown either; the
morph of the cloud is only a picture. It shows no numeric Cholesky factor and
no rule for its entries (drill `g_chol_entry`; only the pattern of L), no
standard deviation of an average (`g_mean_std`), no slope variance of a line
fit (`g_line_slope_var`), and no value of cond(HᵀH) for a given cond(H)
(`g_cond_square`; the plot's axis is cond(H) only). It does not substitute
H = Q₁R₁ into the normal equations and gives no formula for P from R₁ (the
lesson's two QR tasks; the lecture says "Put it into the normal equations
yourself"). It does not answer the lesson's "See it" question (fraction of
samples inside the two-sigma ellipse; the drawn ellipse is not labelled with
a probability) or the "Check yourself" questions (no N − 1, no GNSS/radar
fusion, no `inv(H.T @ H)` answer). It names D1, D2, the notebook and
`gnclab check m05.L1` instead.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Since the Gemini/Apollo era NASA navigators have designed and operated Kalman filters (EKFs) for dozens of missions, and for well over one hundred Space Shuttle missions. A filter gives an estimate and statistical measures of it (error covariances). | NFBP, Editor's Preface, p. v; M&C §12.3.1, p. 450 | text (both) |
| 2 | Factorization methods were introduced against numerical problems of Kalman filters; the earliest, Potter's square-root factorization, was used in the on-board Apollo navigation filters. | NFBP §7.1, p. 63 | page image |
| 3 | Recap of M04 L4: TLE mean elements must be used with the theory they belong to (SGP4); r_PEF = ROT3(θ_GMST1982) r_TEME, a turn about Z; elevation is the angle above the local horizontal plane: sin el = ρ_Z/ρ, cos el = horizontal part/ρ. | Vallado §9.9.1, p. 708; §3.7.4, p. 233, Eq. (3-90); §4.4.3, p. 263 | page images (pp. 233, 708); text (p. 263) |
| 4 | Measurements are never perfect; they always contain errors. | M&C §12.3.1, p. 451 | page image |
| 5 | Mean = centre, P = covariance with the variances on the diagonal and ρσ₁σ₂ off it; ρ is the correlation coefficient; a Gaussian is completely characterised by its mean and covariance. | NFBP App. A, p. 105, Eqs. (A.1)–(A.2); §2.1.1, p. 11, Eq. (2.5); Vallado §10.2.1, p. 747 | page images |
| 6 | Key: the covariance is the shape of the cloud; variances on the diagonal, correlations off it. | NFBP App. A, p. 105; §2.1.1, p. 11, Eq. (2.5) | page images |
| 7 | Transforming a covariance to another coordinate system is a standard task. | Vallado §10.2.1, p. 747 ("Section 10.8.5 shows how to transform the covariance to alternate coordinate systems") | page image |
| 8 | Linear map y = Ax + b: m_y = Am + b; P_y = A P Aᵀ. | M&C §12.3.2, p. 452, Eq. (12.83) and the expectation step after it; Example 12.4, p. 460 (E{vvᵀ} = V E{zzᵀ} Vᵀ); Eq. (12.131), p. 466 | page images; numeric (P_B asserted) |
| 9 | The constant b changes the mean only; the rules use only the linearity of the expected value, so the cloud need not be Gaussian. | M&C §12.3.2, p. 452 (E{x̂} = x^true from the linear form); Example 12.4, p. 460 (the covariance step uses only E{·} of a linear map) | page images; reasoning stated in the source steps |
| 10 | Key: mean A m + b; covariance A P Aᵀ. | M&C Example 12.4, p. 460; Eq. (12.131), p. 466 | page images |
| 11 | To simulate measurement noise v ~ N(0, R), draw realizations; a generator gives independent standard normals z ~ N(0, I); for a positive definite P the Cholesky factor (triangular, a "matrix square root") gives P = L Lᵀ; M&C: Cholesky factors a symmetric matrix into a lower triangular matrix times its transpose. | NFBP App. A, pp. 105–106, Eqs. (A.3)–(A.5); M&C §12.3.6, p. 462 | page images |
| 12 | If P is only non-negative definite, the Cholesky factorization does not exist; use P = V D Vᵀ (eigenvectors, eigenvalues). M&C diagonalise a semi-definite R by an eigen decomposition. | NFBP App. A, p. 106, Eq. (A.7); M&C Example 12.4, p. 459 | page image (NFBP); text (M&C p. 459) |
| 13 | Key: Cholesky needs a positive definite P; for a semi-definite P use the eigen decomposition. | NFBP App. A, pp. 105–106, Eqs. (A.4), (A.7) | page images |
| 14 | Least squares was developed by Gauss and Legendre in the early nineteenth century; model y = Hx + v, R = E{vvᵀ}, zero-mean noise. | M&C §12.3.2, pp. 451–452, Eqs. (12.78)–(12.79) | page images |
| 15 | Least squares minimises the weighted sum of squared residuals; setting the derivative to zero gives x̂ = (HᵀR⁻¹H)⁻¹HᵀR⁻¹y (shown as the normal equations); measurement statistics weight the relative importance of measurements. | M&C §12.3.2, p. 452, Eqs. (12.80)–(12.81); §12.3.1, p. 451 | page images |
| 16 | The estimate is unbiased for any weights, because the noise has zero mean (substitute Eq. 12.78: the step of Eq. 12.83 works for any W; M&C do it for W = R⁻¹). With W = R⁻¹ its covariance is P = (HᵀR⁻¹H)⁻¹; for Gaussian noise (likelihood of Eq. 12.92) this equals the Cramér–Rao lower bound, so the estimator is efficient: no unbiased estimator does better. | M&C §12.3.2, p. 452, Eq. (12.83); §12.3.4, pp. 454–456, Eqs. (12.92), (12.98)–(12.102) | page images |
| 17 | P does not depend on the observations; the performance can be evaluated before any measurements are taken. | M&C §12.3.4, p. 456; §12.3.6, p. 462 | page images |
| 18 | HᵀR⁻¹H is the Fisher information matrix; information from a new measurement subset adds: P⁻¹_{k+1} = P⁻¹_k + HᵀR⁻¹H. | M&C §12.3.3, p. 453, Eq. (12.86); §12.3.4, p. 456, Eq. (12.100) | page images; numeric (asserted) |
| 19 | Key: weight by the inverse covariance; information adds and P is its inverse; this is the bridge to the Kalman filter (sequential least squares). | M&C Eqs. (12.80), (12.86), (12.100), (12.102); §12.3.3, p. 453 | page images |
| 20 | The n × n matrix of the batch estimator may be ill-conditioned; this happens often when the observability is low (the lecture says only that it gets worse conditioned: cond(H) ≈ 11 here). Condition number = ‖H‖‖H†‖ (2-norm). | M&C §12.3.6, p. 462; Ipsen 2025, §1.3, p. 4 (and footnote 2, p. 1) | page image (M&C, Ipsen p. 1); text (Ipsen p. 4) |
| 21 | The normal equations have cond(HᵀH) = cond(H)²; in IEEE double precision they are numerically singular once cond(H) ≥ 10⁷. | Ipsen 2025, §1, p. 1, Eq. (1.2) and the sentence after it | page image |
| 22 | QR (or the SVD) is the preferred direct method; thin QR H = Q₁R₁ with Q₁ᵀQ₁ = I and R₁ upper triangular; it does not form HᵀH. | Ipsen 2025, §1, p. 1; Assumptions 4.1, p. 11; Algorithm 2, p. 13 | page images |
| 23 | Bierman and Thornton, in a 1976 JPL report (quoted in NFBP), compared practitioners who will switch to the more accurate and stable algorithms only if and when numerical problems occur to smokers who promise to stop later; in the analogy, scaling the variables and double precision are precautions that only lessen the danger; the remedy implied is the stable (factorization) algorithm. | NFBP §7.1, pp. 63–64 | page image (p. 63); text (p. 64) |
| 24 | Key: scaling helps but is not the cure; solve with QR, not with the normal equations. | NFBP §7.1, p. 64; Ipsen 2025, §1, p. 1 | as rows 21–23 |
| 25 | Recap (key): P, A P Aᵀ, P = L Lᵀ. | NFBP App. A, p. 105, Eq. (A.4); §2.1.1, Eq. (2.5); M&C Example 12.4, p. 460 | as rows 5, 8, 11 |
| 26 | Recap (key): weights R⁻¹, information adds, QR keeps the digits. | M&C Eqs. (12.81), (12.86), (12.102); Ipsen 2025, §1, p. 1 | as rows 15–22 |

## Computed on screen (no citation needed)

- Chapter 1: σ₁ = 2 m, σ₂ = 1 m, ρ = 0.6 → P = [[4.0, 1.2], [1.2, 1.0]] m² (asserted). The cloud: 260
  samples from one fixed set of standard normals (seed 4), kept inside the picture; their sample
  standard deviations are within 10 % of 2 m and 1 m and their correlation within 0.05 of 0.6
  (asserted). The ellipse is the contour xᵀP⁻¹x = 4 of the exact P (not labelled with a probability).
  The same samples for ρ = 0.95 and ρ = 0 (morph).
- Chapter 2: A_BN for 30° (passive, rows = b₁, b₂ in N); P_B = A_BN P A_BNᵀ = [[4.29, −0.70], [−0.70, 0.71]] m²;
  correlation in B −0.40 (sign changed; asserted). The cloud seen in B is the same samples times A_BNᵀ;
  the shift b = (1.0, 0.8) m.
- Chapter 3: the round cloud z; the target N(m, P) with m = (0.8, 0.5) m (picture only); ρ = 1 gives
  P = [[4, 2], [2, 1]]: numpy's Cholesky raises "Matrix is not positive definite" (asserted); eigenvalues
  5 and 0 (asserted).
- Chapter 4: directions 0°, 75°, 130°, σ = 0.5, 1.0, 2.0 m; noise from seed 2; W = R⁻¹ = diag(4, 1) for
  the first two (and 0.25 for the third); x̂ (two measurements) = (0.09, −0.57) m, x̂ (three) =
  (0.11, −0.63) m; the normal equations hold; P⁻¹ = F₁ + F₂ + F₃; the ellipse area falls by 9 %
  (all asserted). Estimates computed with QR on the whitened problem.
- Chapter 5: directions 0° and 10°, σ = 0.2 m: cond(H) ≈ 11; at 1° apart cond(H) > 100 (asserted).
  Error plot: 40 × 6 test matrices H = Q₁ diag(s) Vᵀ with cond(H) = 10⁰ … 10⁹, exact data y = Hx
  (zero residual, as in Ipsen's Algorithm 2), median relative error of five draws, normal equations
  (`solve(HᵀH, Hᵀy)`, capped at 1) and QR (`qr` + triangular solve). Fitted slopes on the log–log plot:
  normal equations ≈ 2, QR ≈ 1 (asserted between 1.7–2.3 and 0.7–1.3); at cond(H) = 10⁸ the normal
  equations have no correct digit left while QR keeps more than eight (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| recap: `r_PEF = R3(θ_GMST) r_TEME` | Vallado p. 233, Eq. (3-90) (ROT3 = the course's passive R3) |
| `m = E[x]`, `P = E[(x − m)(x − m)ᵀ]` | lesson; M&C p. 452, Eq. (12.79) (zero-mean case); Vallado p. 747 |
| `P = [[σ₁², ρσ₁σ₂], [ρσ₁σ₂, σ₂²]]` | NFBP p. 11, Eq. (2.5); Vallado p. 747 |
| `y = Ax + b`, `m_y = Am + b`, `P_y = A P Aᵀ` | M&C p. 452 (expectation of Eq. 12.83), p. 460, p. 466 Eq. (12.131) |
| `P_B = A_BN P_N A_BNᵀ`, numeric P_B | the line above with A = A_BN; computed |
| `m_y = b, P_y unchanged` | the rules above with m = 0, A = I |
| `z ~ N(0, I)`, `P = L Lᵀ`, L lower triangular | NFBP p. 106, Eq. (A.5); p. 105, Eq. (A.4); M&C p. 462 |
| `x = ?(z)` | the lesson's question; no source formula shown |
| `P = V D Vᵀ`, `D = diag(5, 0)` | NFBP p. 106, Eq. (A.7); eigenvalues computed |
| `y = Hx + v`, `E[v] = 0`, `E[vvᵀ] = R` | M&C p. 451–452, Eqs. (12.78), (12.79) |
| `J(x) = (y − Hx)ᵀ W (y − Hx)` | M&C p. 452, Eq. (12.80) with W = R⁻¹ (M&C have a factor ½) |
| `HᵀWH x̂ = HᵀW y` (normal equations) | M&C p. 452, Eq. (12.81) multiplied by HᵀR⁻¹H |
| `W = R⁻¹ = diag(4, 1)` | M&C Eq. (12.80); values computed |
| `P = (HᵀR⁻¹H)⁻¹` | M&C p. 456, Eq. (12.102) |
| "Gaussian noise: Cramér–Rao bound reached" | M&C p. 454, Eq. (12.92) (Gaussian likelihood); pp. 455–456, Eqs. (12.98)–(12.102) |
| `P⁻¹ = F₁ + F₂ + F₃` | M&C p. 453, Eq. (12.86); p. 456, Eq. (12.100) (F = HᵀR⁻¹H) |
| `cond(H) ≈ 11`, `1° apart: cond(H) > 100` | computed (2-norm condition number, Ipsen p. 1 footnote 2) |
| `HᵀH x̂ = Hᵀy`, `cond(HᵀH) = cond(H)²`, "numerically singular once cond(H) ≥ 10⁷ (double precision)" | Ipsen p. 1, Eq. (1.2) and the next sentence |
| error plot, `10⁷` mark | computed; the mark is Ipsen's 10⁷ |
| `H = Q₁R₁`, `Q₁ᵀQ₁ = I`, "R1: upper triangular", "never forms HᵀH" | Ipsen p. 11 (Assumptions 4.1), p. 13 (Algorithm 2, thin QR); p. 1 |
| Bierman and Thornton; "precautions: scale the variables · double precision" | NFBP pp. 63–64 (quoted report) |

## Lesson text versus book

Checked `lessons/m05/L1_least_squares.md` against the pages above. The
citations in the lesson point to the right places (M&C pp. 450, 451, 460,
462, Eqs. 12.83, 12.86, 12.98–12.102, 12.131; NFBP App. A pp. 105–106,
Eqs. A.4, A.6, A.7–A.8; §7.1 p. 64; Ipsen §1). Small remarks, no
disagreement in substance:

- The lesson writes −1 ≤ ρ ≤ 1; NFBP (p. 11) writes −1 < ρ_xy < 1 (strict).
  The lecture says only "the correlation coefficient" and uses ρ = 1 as the
  semi-definite limit, as the lesson does.
- The lesson's J has no factor ½; M&C Eq. (12.80) has one. Same minimiser.
- M&C Example 12.4 (p. 459) calls R positive semi-definite and then says its
  eigenvalues are "real and positive"; NFBP (p. 106) says the Cholesky factor
  does not exist for a semi-definite P. The lecture follows NFBP.
- NFBP Eq. (A.6) is the zero-mean case x = √P z; the lesson asks for the
  general affine map with mean m (left to the learner).

## Left out (no source read, or a spoiler)

- The N − 1 factor of the sample covariance (lesson cites Reichel 2025, not
  read in this session) and the "Check yourself" question on it.
- Whitening with W = L_w L_wᵀ (lesson; left out for time).
- Scaling example (metres versus kilometres per second): only the NFBP
  precaution "scale the variables" is said.
- UDU factorization (NFBP §7.2): named in the lesson only as an option.
- Any probability for the drawn ellipse (lesson "See it" question).

## Narration changes for the voice (Phonon, Preston)

- Products of single-letter matrices are spoken with "times" ("A, times P,
  times A transpose", "L times L transpose", "V times D times V transpose",
  "H transpose, times R inverse, times H"): two spaced capitals would be read
  as an attitude-matrix symbol ("matrix A, P A").
- "Cramér–Rao" is written "Cramer Rao" in the narration (no accent); the
  screen shows "Cramér–Rao".
- Spelled acronyms are written unspaced (TLE, SGP four, TEME, JPL, QR); the
  framework spaces them for the voice.
- Rewordings after listen and take checks: "Each filter gives its best
  estimate" (was "A filter gives": 60 ms hiccup in "filter"); "from TLE sets
  and SGP four" (no plural acronym); "Each TLE holds mean elements. They
  belong with SGP four." and "Elevation is measured ..." (an "and" was heard
  as "an"); "over one hundred flights of the Space Shuttle"; "ten to the
  seventh"; questions end with "?" and use the question tone.

## Changes after the independent claim check

The verifier's report (`L1_least_squares.verification.md`) found 2 WRONG,
2 UNSUPPORTED and 9 layout items. All are fixed:

- #4: "Elevation is the angle above the local horizon" (Vallado p. 263:
  sin el = ρ_Z/ρ); caption "el: above the local horizon" (two lines).
- #9: the bars span ±1σ, the ellipse is the 2σ contour. Narration: "Look
  at the bars beside the axes. Each bar spans plus or minus one sigma. The
  ellipse is drawn at two sigma." Screen: "ellipse: 2σ contour". No
  probability is given (the lesson's See-it question stays open).
- #35: "gets worse conditioned" and the label "worse conditioning" (M&C
  p. 462 says "may be ill-conditioned"; cond(H) ≈ 11 is far from Ipsen's
  10⁷).
- #39: "in a JPL report"; "scaling your variables and using double
  precision only reduce the danger. The cure is a stable algorithm."
  ("lessen" was heard as "lessened", so the narration paraphrases the
  source's "lessen the danger" as "reduce".) Screen: "Bierman and Thornton
  (JPL report, 1976):", "scale the variables · double precision", "only
  reduce the danger", "the cure: a stable algorithm". Key sentence: "Scaling helps,
  but it is not the cure. Solve with QR, not with the normal equations."
- Layout: "east" label below the axis with a backing box; the angle named
  in the right column ("b₁: 30° from east") instead of on the cloud; ρ and
  P dimmed while the cloud shows ρ = 0.95 and ρ = 0; b₁ label below the
  arrow tip with a backing box; the target cloud held 1.2 s before the
  ρ = 1 question; the WLS ellipse and estimate dot drawn above the third
  strip (it had made the ellipse look pale); the dashed ρ = 0.6 target ellipse removed in the ρ = 1
  part; each σ label on its own band; the 10⁷ line drawn during a new
  sentence "The dashed line marks ten to the seventh."; ellipse colour
  restored after each Indicate.
- Audio: the cached clips of the six QR/JPL blocks and of the goals block
  were deleted and synthesized again with the fixed take checker. "solved
  two ways" became "and two ways to solve them" ("solved" was heard as
  "solve").

## Render, audio audit and listen-check (final render)

- Render: 8.6 min (516 s), 44 narration blocks, 1294 words, 26 citations,
  0 visual findings, 0 narration style warnings, peak 0.906, no clipping,
  no clicks, no overlaps. The title card says "about 9 minutes".
- Silences longer than 1.2 s: six 2.7–2.8 s pauses are the intended
  prediction/question pauses (2.29, 3.41, 4.16, 4.40, 5.96, 6.52 min);
  1.2 s at 6.41 min is the chapter change to "Keep your digits: QR"; 1.4 s
  at 8.21 min is the gap before the recap's key sentence.
- The QR/JPL "matrix" take warnings were a checker bug (fixed by the
  coordinator); those six clips and the goals clip were synthesized again.
- Take checker and audio audit on the mp4 (2 items, both recogniser
  ambiguities): "over a hundred" heard as "over one hundred" (number
  normalisation; beam 5 gives "a hundred"); "Bierman" heard as "Beerman" /
  "Biermann" (spelling of the name; it is pronounced "BEER-man"). The take
  checker also reports a 30 ms hiccup at 17.5 s of the Bierman block, on
  "is" in "The cure is a stable algorithm"; the transcript of that sentence
  is exact and the gap is not audible as a break.
  Audit on the clips only (4 more items, all clean in the mp4 transcript):
  "a Gaussian" → "agossian", "axes" → "axis spaces", "A m plus b" → "am
  plus b", "adds" → "ads".
- "Cholesky" in the goals block: heard as "Tolesky" in three checks of the
  old take. With "Cholesky factor" inside a long sentence, the re-synthesized
  take still gave "Tolesky". The goal now reads "Second, draw correlated
  samples. Cholesky factors make them." and is heard correctly (beam 1 and
  beam 5, from the cache clip and from the mp4).
- Listen-check of the technical words (blocks cut from the mp4 with ffmpeg,
  faster-whisper small.en): Gemini, Kalman, TLE, SGP four, sidereal, TEME,
  local horizon, covariance, rho, sigma, Cholesky, semi definite,
  eigenvalue, eigen decomposition, Legendre, Cramer Rao, worse conditioned,
  condition number, QR, orthonormal, upper triangular, Thornton, JPL, ten to
  the seventh: all heard correctly.
- Respelling requests: none.

## Changes after the source audit (2026-12-15)

- SRC-V05-01 (row 16, chapter "4 · Weighted least squares"): the narration
  tied unbiasedness to W = R⁻¹, and the caption "Cramér–Rao bound reached"
  dropped the Gaussian-noise condition. Unbiasedness holds for any weight
  matrix (zero-mean noise, substitution as in M&C Eq. 12.83, p. 452); W = R⁻¹
  gives P = (HᵀR⁻¹H)⁻¹ (Eq. 12.102); equality with the Cramér–Rao bound needs
  Gaussian noise (§12.3.4, pp. 454–456, Eqs. 12.92, 12.98–12.102). Narration
  and caption now say this, as the fixed lesson `lessons/m05/L1` does. The
  caption is two lines ("Gaussian noise:" / "Cramér–Rao bound reached")
  because one line is wider than the right column at the 30 pt minimum.

