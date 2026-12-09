# m05.L2 — Recursive least squares and the Kalman filter: claims table

Lecture source: `lectures/m05/L2_kalman_filter.py` (five ideas, each with a
prediction pause; recap as a picture montage; layout, helpers and colours
from the approved M01 lectures and M05 L1).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014 (main source for the filter).
**NFBP** = J. R. Carpenter, C. N. D'Souza (eds.), "Navigation Filter Best
Practices", NASA/TP-2018-219822, 2018 (NTRS 20180003657; PDF in
`$S/open/nfbp/`; printed page numbers). **Åström and Murray** = K. J.
Åström, R. M. Murray, *Feedback Systems*, 2nd ed., chapter 8 "Output
Feedback", free edition `fbs-outputfbk_24Jul2020.pdf` from
www.cds.caltech.edu/~murray/books/AM08/pdf/ (in `$S/open/fbs/`; chapter-page
numbers 8-17 … 8-19). **Chen et al. 2018** = Z. Chen, C. Heckman, S. Julier,
N. Ahmed, "Weak in the NEES?: Auto-tuning Kalman Filters with Bayesian
Optimization", arXiv:1807.08855 (in `$S/open/chen2018/`; §II.A on PDF p. 2).
Pages are printed page numbers. "Page image" means that I read the passage
or equation from a rendered image of the page, not from the text layer.
Page images read in this session: M&C pp. 453, 463, 464, 465, 466, 467, 468;
NFBP pp. 4, 6, 26; Åström and Murray p. 8-17; Chen et al. 2018 p. 2. Text
layer read: M&C pp. 453–454, 462–469; NFBP pp. 1–7, 17, 26; Åström and
Murray pp. 8-17 … 8-19; Chen et al. 2018 pp. 1–2.

**Notation (lesson versus sources).** The lecture follows the lesson:
x_(k+1) = F x_k + w_k, w ~ N(0, Q); z_k = H x_k + v_k, v ~ N(0, R); minus =
before the measurement, plus = after; ν = z − H x̂⁻; S = H P⁻ Hᵀ + R;
x̂⁺ = x̂⁻ + K ν. M&C write Φ for F, y for z and add Γu and Υw (Table 12.2,
Eqs. 12.128–12.131; the lecture has no input and Υ = I). NFBP writes Φ, i
for the step, Sᵢ for the process-noise covariance and r for the innovation
(Algorithm 1.1, p. 4; p. 5). Åström and Murray write A, C, R_v, R_w and L
for the gain (Eqs. 8.22–8.27). Chen et al. define the innovation with the
opposite sign, e_z = ẑ − z (p. 2); its covariance S is the same.

**Examiner rule.** The lecture never shows or says a formula for the
Kalman gain, scalar or matrix (derivation D3; drills `g_scalar_gain`,
`g_scalar_update`); it shows no numeric gain. It never shows the Joseph form
as a formula, or the true variance for an arbitrary gain (derivation D4;
drill `g_joseph_scalar`): the Joseph matrix is computed inside the code
only, and the screen shows a box "Joseph form: P⁺ for any gain K, derive it
yourself: D4", a Monte Carlo cloud and its ellipse. It does not write e⁺ in
terms of e⁻ and v (step 1 of the lesson's derivation). It shows a numeric
F P Fᵀ + Q but no element-wise formula (drill `g_cv_predict`), and no
process-noise matrix of the constant-velocity model (Lesson 3, D5; the
example uses Q = diag(0.25, 0.25)). It shows the random-constant filter as a
plot without the posterior-variance formula (drill `g_random_constant`).
It does not answer the "Check yourself" questions: no list of "three
reasons" (the reasons appear one at a time, as in the lesson's Read
section), nothing on what Q = 0 does to the gain or to a manoeuvring target
(and no "fading memory"), nothing on a sensor slower than the filter. It
does not answer the notebook question about the gain with Q = 0. It names
D3, D4, the indexing convention, the notebook and `gnclab check m05.L2`.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | The Space Shuttle used Schmidt's "stable form" of the non-Joseph covariance update, which processes one scalar measurement at a time; it has an extensive and successful flight heritage, but it cannot guarantee numerical stability and positive definiteness of the covariance. | NFBP §2.3.1, p. 26 | page image. NFBP describes this update inside the Shuttle's extended Kalman filter (Algorithm 2.1); the narration says "Today you build a Kalman filter", not "that filter". |
| 2 | Recap of lesson 1: the covariance describes the cloud (variances on the diagonal); P_y = A P Aᵀ; information of independent measurements adds. | NFBP App. A, p. 105; M&C Example 12.4, p. 460; §12.3.3, p. 453, Eq. (12.86) | page image (M&C p. 453); M05 L1 sources (pp. 105, 460) |
| 3 | A batch estimate needs storage for many observations; a sequential estimator keeps storage to a minimum; the Kalman filter is recursive, so old outputs need not be kept. | M&C §12.3.6, p. 462; Åström and Murray §8.4, p. 8-18 | text |
| 4 | The batch problem can be run sequentially: add an observation and derive a new estimate from the previous estimate. | M&C §12.3.3, p. 453 | page image |
| 5 | Information form of recursive least squares: P⁻¹ₖ₊₁ = P⁻¹ₖ + HᵀR⁻¹H; x̂ₖ₊₁ = x̂ₖ + K(y − Hx̂ₖ) with K = Pₖ₊₁HᵀR⁻¹ (the state line on screen, (P⁺)⁻¹x̂⁺ = (P⁻)⁻¹x̂⁻ + HᵀR⁻¹z, follows from Eqs. 12.84–12.86 and is the lesson's form). | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86) | page image; numeric (recursive = batch asserted) |
| 5a | Plain restatement: the prior and the new measurement are two pieces of information that least squares merges; the old measurements need not be stored. | M&C §12.3.6, p. 462 (sequential estimators keep storage to a minimum) | text |
| 5b | The matrix inversion lemma gives the covariance recursion form, which inverts only the m × m matrix H P Hᵀ + R (the measurement's size). | M&C §12.3.3, p. 453, Eqs. (12.87)–(12.90) | page image |
| 6 | Key: the old estimate is one more measurement; information adds. | M&C §12.3.3, p. 453, Eq. (12.86) | page image |
| 7 | Discrete linear model with process noise w ~ N(0, Q) and measurement noise v ~ N(0, R); both white; w, v and the initial state uncorrelated. | M&C Table 12.2, p. 467 (model); p. 464 and p. 465, Eq. (12.128) (white noises); NFBP §1.1, pp. 2–3, Eqs. (1.5), (1.8), (1.9), (1.13)–(1.16) | page image (M&C); text (NFBP) |
| 8 | Prediction: x̂⁻ₖ₊₁ = F x̂⁺ₖ, P⁻ₖ₊₁ = F P⁺ₖ Fᵀ + Q; superscripts − and + mean just before and just after a measurement update. | M&C §12.3.7.1, pp. 464–466, Eqs. (12.122) (text after it), (12.129), (12.131) | page images |
| 9 | Key: predict pushes the cloud through F, and Q adds new uncertainty. | M&C Eqs. (12.129), (12.131), pp. 465–466 | page images |
| 10 | The update uses the residual (innovation) between the measurement and the predicted measurement H x̂⁻. | M&C §12.3.7.1, p. 464, Eq. (12.122); NFBP §1.1.5, p. 5 (innovation defined) | page image (M&C); text (NFBP) |
| 11 | S = H P⁻ Hᵀ + R is the covariance of the innovation; ν ~ N(0, S). | Chen et al. 2018, §II.A, p. 2, Eqs. (9), (13); M&C Eq. (12.126), p. 464 (S is the bracket) | page images |
| 12 | Update x̂⁺ = x̂⁻ + K ν; the optimal gain minimises the trace of the updated covariance. | M&C §12.3.7.1, pp. 463–464, Eqs. (12.122), (12.125) | page images |
| 13 | If the estimate covariance is large, more weight is given to the residual; as it decreases, more weight is placed on the previous estimate. | M&C §12.3.3, pp. 453–454 | page image (p. 453); text (p. 454) |
| 13a | Plain restatement (no citation): the estimate moves from the prediction toward the measurement; the gain sets how far, for each state component. | restatement of rows 12–13; computed (velocity 2.00 → 2.32 m/s) | numeric |
| 14 | Key: the update adds K times the surprise; the more uncertain the prediction, the more the measurement counts. | M&C §12.3.3, pp. 453–454; Eq. (12.122), p. 464 | as rows 12–13 |
| 15 | Taking the covariance of the updated error gives the Joseph form, which is valid for any gain. | M&C §12.3.7.1, p. 464, Eq. (12.124) and "valid for any gain"; NFBP §1.1.5, p. 6, Eqs. (1.39)–(1.41) | page images |
| 16 | Substituting the optimal gain gives the short form P⁺ = (I − KH)P⁻; the two agree only for the optimal gain. | M&C Eq. (12.127), p. 465; NFBP §1.1.5, p. 6; §2.3.1, p. 26 | page images |
| 17 | In the extended Kalman filter the gain is computed with an approximate covariance, so it cannot be the optimal gain. | NFBP §1.1.5, p. 6 | page image |
| 18 | Because of its symmetric and additive form, the Joseph form is much less likely, but not impossible, to produce a non-positive-definite covariance; the covariance update may become non-positive definite through numerical instabilities. | NFBP §1.1.5, p. 6; M&C §12.3.7.4, p. 468 | page images |
| 18a | Third reason: the true variance against the gain is flat at the best gain (a gain error enters at second order, the completed square of the proof); the short form changes at first order. | Åström and Murray §8.4, p. 8-19 (proof of Theorem 8.4, completed square); lesson; plotted from the computed scalar example | text; numeric (asserted) |
| 19 | Key: the Joseph form is right for any gain and safer with round-off; it requires more computations. | M&C §12.3.3, p. 453, Eq. (12.91) ("requires more computations"); §12.3.7.1, p. 464; NFBP §1.1.5, p. 6 | page images |
| 20 | With Q = 0 the filter's gain is that of sequential least squares, and sequential least squares is the batch problem processed one observation at a time. | M&C §12.3.3, p. 453; §12.3.7.1, p. 464 ("identical to the sequential least-squares problem") | page images |
| 21 | The rings sit on the line: the Kalman gain is the gain of sequential least squares. | M&C §12.3.7.1, p. 464; §12.3.3, p. 453 | page images; numeric (asserted) |
| 21a | Plain restatement: the filter gives the same answer as least squares without storing the old data. | M&C §12.3.6, p. 462; Åström and Murray §8.4, p. 8-18 | text |
| 22 | For a correct (consistent) filter the innovations have zero mean and covariance S and form a white sequence; for the Kalman filter the residual is white, with no dynamic information left. | Chen et al. 2018, §II.A, p. 2, Eqs. (13)–(15); Åström and Murray §8.4, p. 8-18 | page image (Chen); text (Åström and Murray) |
| 23 | Key: with Q = 0 the Kalman filter is batch least squares, one measurement at a time. | M&C §12.3.7.1, p. 464; §12.3.3, p. 453 | page images |
| 24 | Recap (key, one block): information adds; predict F and Q; update K ν; Joseph holds for any gain; without process noise the filter is least squares. | M&C Eqs. (12.86), (12.122), (12.124), (12.129), (12.131); NFBP §1.1.5, p. 6 | as above |
| 25 | (merged into row 24: one key block, so no 1.4 s pause between two key blocks) | — | — |

## Computed on screen (no citation needed)

- Chapter 1: the three measurements of M05 L1 (directions 0°, 75°, 130°, σ = 0.5, 1, 2 m, noise seed 2).
  The estimate from the first two (prior) plus the third through the information form equals the batch
  estimate of all three, (0.11, −0.63) m, and its covariance (asserted to 1e−12). The order 3, 1, 2 gives
  the same estimate and covariance (asserted).
- Chapter 2: F = [[1, 1], [0, 1]] (Δt = 1 s), x̂⁺ = (0, 2), P⁺ = diag(4, 1), Q = diag(0.25, 0.25):
  F P⁺ Fᵀ = [[5, 1], [1, 1]] with the same determinant as P⁺ (det F = 1: "the area stays the same"),
  P⁻ = [[5.25, 1.00], [1.00, 1.25]] (determinant larger: "it grows"), x̂⁻ = (2, 2) (all asserted). The cloud:
  220 samples from fixed normals (seeds 5, 6), moved by F and then by Q. For display only, samples that
  would leave the plot area (velocity below −1.15 m/s, beyond about 3σ, or position outside −4.5 … 8.4 m at
  any stage) are skipped. The phase plane is an L-shaped frame (position axis at v = −1.3 m/s, velocity axis
  at p = −4.8 m), so every 2σ ellipse of chapters 2–3, including the wide case, is drawn whole. The F step is
  drawn as e0's points mapped through I + t(F − I), whose determinant is 1 for every t (asserted): the area
  stays constant during the animation.
- Chapter 3: H = [1, 0], R = 1 m², z = 4 m: ν = 2 m, S = 6.25 m², |ν| < √S (asserted). The update (computed
  with the information form) moves the position part of the way to z and the velocity from 2.00 to
  2.32 m/s; with a diagonal P⁻ the velocity would not change (asserted). With 2 P⁻ (a very uncertain
  prediction) the estimate lands at 3.83 m, within 0.2 m of z = 4 m (asserted): "almost all the way to the
  measurement line". The code also asserts that x̂⁻ + Kν with K from M&C Eq. (12.126) gives the
  same update and that this K minimises the trace (internal; K is not shown).
- Chapter 4: a gain K = (0.5, 0.5) (off): 10 000 simulated errors e⁺; their sample covariance matches the
  Joseph covariance within 0.1 (asserted; the plot shows 300 of them, inside the plot area); the short form (I − KH)P⁻ = [[2.62, 0.50], [−1.62, 0.75]] is not
  symmetric (asserted). Single precision (float32): P⁻ = [[10⁴, 90], [90, 1]] (σ 100 m, 1 m/s, ρ 0.9),
  R = 10⁻⁴ m² (σ 1 cm): the short form returns a position variance of exactly 0; the Joseph form returns
  1.0 × 10⁻⁴ m², within 0.1 % of the double-precision information-form value 1.0 × 10⁻⁴ m², and stays
  positive definite (asserted).
- Chapter 4, third reason: a scalar example (h = 1, prior variance 4, R = 1; the numbers are not shown):
  the true variance against the gain (computed with the Joseph form inside the code) and the short form
  (1 − K)·4. They meet at the best gain K*, where the true curve is flat; the short form is below zero for
  K > 1 (asserted). Axis tick "1" only; K* is a dashed line without a value.
- Chapter 5: a constant 1.2, prior 0 with variance 4, 25 measurements with variance 1 (seed 7). Kalman
  filter (F = 1, Q = 0, H = 1) versus batch WLS on x₀ with the prior as a pseudo-measurement (QR, all data
  up to each step): largest gap 7 × 10⁻¹⁶ (asserted < 10⁻¹⁴). Innovations of the same run with the band
  ±2√Sₖ: all 25 inside (asserted ≥ 90 %).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| recap: `P_y = A P Aᵀ`, caption "information adds" (no symbol: F is the transition matrix later) | M&C p. 460 (Example 12.4), p. 453 Eq. (12.86) |
| `(P⁺)⁻¹ = (P⁻)⁻¹ + HᵀR⁻¹H` | M&C p. 453, Eq. (12.86) |
| `(P⁺)⁻¹x̂⁺ = (P⁻)⁻¹x̂⁻ + HᵀR⁻¹z` | M&C p. 453, Eqs. (12.84)–(12.86) combined; lesson; numeric |
| `x_{k+1} = F x_k + w_k`, `w_k ~ N(0, Q)`, `z_k = H x_k + v_k`, `v_k ~ N(0, R)`, "white, uncorrelated" | M&C p. 467, Table 12.2; NFBP pp. 2–3, Eqs. (1.5), (1.8), (1.9), (1.13)–(1.16) |
| `F = [[1, 1], [0, 1]]`, `Δt = 1 s` | example values (constant velocity: position += velocity · Δt) |
| `x̂⁻_{k+1} = F x̂⁺_k`, `P⁻_{k+1} = F P⁺_k Fᵀ + Q`, "minus: before · plus: after" | M&C p. 465 Eq. (12.129), p. 466 Eq. (12.131) (Φ = F, Υ = I), p. 464 (superscripts) |
| `ν = z − H x̂⁻` | M&C p. 464, Eq. (12.122) (the bracket); Chen p. 2 (opposite sign) |
| `S = H P⁻ Hᵀ + R` | Chen p. 2, Eq. (9); M&C p. 464, Eq. (12.126) (the bracket) |
| `x̂⁺ = x̂⁻ + K ν`, "K: the smallest trace of P⁺" | M&C p. 464, Eqs. (12.122), (12.125) |
| "Joseph form: P⁺ for any gain K" (no formula) | M&C p. 464, Eq. (12.124) and the sentence after it; NFBP p. 6 |
| `P⁺ = (I − KH) P⁻`, "equal to Joseph only for the optimal K" | M&C p. 465, Eq. (12.127); NFBP p. 6, p. 26 |
| "Module 6, EKF: the gain is never exactly optimal" | NFBP p. 6 ("Kᵢ cannot be the optimal gain") |
| "Joseph is a sum of symmetric terms", "much less likely, not impossible" | NFBP p. 6 ("symmetric and additive form") |
| "matrix inversion lemma: invert only a matrix of the measurement's size" | M&C p. 453, Eqs. (12.87)–(12.90) |
| plot "true variance (Joseph)", "short form", `K*` | computed; Åström and Murray p. 8-19 (completed square) |
| `Q = 0`, `x_k = F^k x_0`, `z_k = H F^k x_0 + v_k` | lesson; follows from the model with w = 0 |
| `ν_k`, `±2√S_k` | Chen p. 2, Eq. (13); computed |

## Lesson text versus sources

Checked `lessons/m05/L2_kalman_filter.md` against the pages above. The
citations point to the right places. Remarks, no disagreement in substance:

- The lesson cites "M&C Table 12.2" for the discrete model. Table 12.2 is
  the steady-state (autonomous) filter; its "Model" row is the model, with
  Φ, Γu, Υw. The time-varying discrete model is Eq. (12.128), p. 465.
- The lesson writes the information form of the state update; M&C print
  the gain form (12.84)–(12.85). Both are the same (checked numerically).
- The lesson cites M&C §12.3.7.4, p. 468, for "the short form can lose
  symmetry and definiteness through round-off". M&C p. 468 says that the
  covariance update and propagation "may become non-positive definite
  chiefly due to numerical instabilities" and that the Joseph form or
  square-root methods overcome it; it does not name the short form or
  symmetry. NFBP p. 6 and p. 26 support the comparison with the short form.
- The lesson cites Åström and Murray "Theorem 8.4, p. 8-19": in the
  24 Jul 2020 free edition the theorem is stated on p. 8-18 and proved
  (completed square) on p. 8-19. Their gain L is the one-step predictor
  gain (x̂[k+1] from y[k]); it is not the same as M&C's update gain.

## Left out (no source read, a spoiler, or time)

- The gain formula, the Joseph formula and the error equation e⁺(e⁻, v)
  (derivations D3, D4).
- Smoothing (M&C §12.3.7.3), the steady-state filter and the Riccati
  equation, square-root and U-D filters: not in this lecture.
- Fading memory and process noise (M&C p. 463): closely tied to the
  "Check yourself" question on Q = 0; not said.
- The Space Shuttle's stable-form algorithm itself (NFBP Algorithm 2.1):
  it contains the scalar gain, so it is not shown.

## Narration changes for the voice (Phonon, Preston)

- After the verification: "Today you build that filter" became "Today you
  build a Kalman filter" (the Shuttle's filter was an EKF); "the estimate
  jumps almost onto the strip" became "…almost all the way to the
  measurement line" (the normal update already lies inside the strip);
  goal 3 says "least squares on the whole batch" (the voice joined "batch
  least"); the computation block before the key block of chapter 2 is now
  normal tone, and the two recap key blocks are one block (removes the
  1.3 s and 1.4 s tone pauses).

- "In lesson one, batch least squares used…" (heard "batchley's") became
  "you solved least squares…" (heard "solve": the voice dropped the "-ed"),
  then "In lesson one, the least squares fit used all three measurements at
  once".
- "predict" in a sentence without a question mark triggers the style check
  ("prompt to the viewer"); "the predict and update steps" and "the
  predict step" became "the prediction … step(s)".
- Hiccups: the model sentence now has "plus a process noise w. Its
  covariance is Q."; "with ten thousand simulated errors, and a gain that
  is off" became "with a gain that is off, and simulate ten thousand
  errors"; "The prior is a hundred meters, the sensor one centimeter"
  became two sentences with "sigma".
- Left as is, explained: "nu" is heard "new" by Whisper (a homophone, the
  take sounds right); "ten thousand" is transcribed as digits, and the take
  checker's number format reports it (checker false positive).
- Video pass of the audit: at 1:22 it reports "minus" missing in "with
  covariance P minus". The same cue, cut from the mp4 and transcribed on
  its own (small.en, beam 1 and 5), reads "with covariance p minus": a
  long-form alignment artefact, not a dropped word.
- Listen-check (cue cut from the mp4, faster-whisper small.en): Kalman,
  Joseph, innovation, covariance, positive definite, transpose, matrix
  inversion lemma, trace, symmetric, single precision, sigma, drone: all
  heard as written. "nu" is heard "new" in one cue and "nu" in another.
- Clip pass of the audit: "batch least squares" at 0:51 and 7:06 is
  transcribed "batchley's" / "bache lise". All four cues with "batch least
  squares", cut from the mp4, read "batch least squares" at beam 1 and 5;
  the voice joins the two words closely. Listen again if the voice or the
  recogniser changes.
- Final render (after the verification): the changed blocks (Kalman filter
  sentence, goal 3 "least squares on the whole batch", the chapter 2
  computation block, "almost all the way to the measurement line", the
  merged recap) read as written at beam 1 and 5. Audit items left: 7:07
  question "batch least squares" ("batched" / "bache lise"), and 2:12
  "measurement's" heard "measurement" (possessive s weak). Candidate
  rewordings if wanted: "How far from this line is the batch solution?";
  "a matrix as big as the measurement".
- Products of single-letter matrices are spoken with "times" ("H, times P
  minus, times H transpose", "I minus K times H, all times P minus"): two
  spaced capitals would be read as an attitude-matrix symbol.
