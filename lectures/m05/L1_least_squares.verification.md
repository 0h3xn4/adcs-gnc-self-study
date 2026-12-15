# Verification v1: m05.L1 "Random vectors and least squares"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m05/L1_least_squares.py (44 `say` blocks; 26 cited, 18 uncited). Rendered video: lectures_v4/m05/L1.mp4 (504.3 s), narration times from L1.json.
Claims table lectures/m05/L1_least_squares.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 450, 451, 452, 453, 455, 456, 459, 460, 462, 466 (text layer p. 454 for the Gaussian likelihood, Eqs. 12.92–12.94); Vallado pp. 233, 263, 708, 747; NFBP pp. 11, 63, 64, 105, 106 (Editor's Preface p. v from the text layer, PDF p. 13); Ipsen 2025 pp. 1, 11, 13 (text layer p. 4, §1.3).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad vm05L1/chk.py: own P from σ1 = 2, σ2 = 1, ρ = 0.6; own passive A_BN for 30° (rows b1, b2 in N); P_B and ρ_B; extent of the drawn 2σ contour against the ±σ bars; eigenvalues and numpy Cholesky of the ρ = 1 matrix; WLS with the normal equations (not QR) for the three strips, the same noise seed; area ratio of the ellipses; cond(H) for 10° and 1°; cond(HᵀH) = cond(H)²; eps; an own error study with another seed, 9 draws per condition number).
Conventions: the lecture uses the lesson's: m, P = E[(x − m)(x − m)ᵀ], y = Hx + v, E[vvᵀ] = R, J without M&C's factor ½ (same minimiser), W = R⁻¹, P = (HᵀR⁻¹H)⁻¹, thin QR H = Q1R1; passive A_BN with r_B = A_BN r_N (Module 1). Same as lessons/m05/L1_least_squares.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module five. Since the days of Gemini and Apollo, NASA navigators have flown Kalman filters" | CONFIRMED | NFBP Editor's Preface p. v: NASA navigators designed and operated EKFs for "dozens of missions in the Gemini/Apollo era" and "well over one hundred Space Shuttle missions". Screen "Gemini, Apollo: dozens", "Shuttle: over 100 missions", "source: NFBP, NASA 2018" match. M&C p. 450: filters provide statistical measures such as estimate error covariances | none (optional: M&C says filters "often" provide them; "each Kalman filter" is fine because the covariance is part of the filter) |
| 2 | "And Apollo's onboard filters already used a square root factorization" | CONFIRMED | NFBP §7.1 p. 63: factorization methods introduced against numerical problems; the earliest, Potter's square-root factorization, was used in the on-board Apollo navigation filters | none |
| 3 | "This is Module five, lesson one. Module four ended with real orbit data" | OK-uncited | course map; m05.L2 "Recursive least squares and the Kalman filter"; lesson: Module 6 extends to nonlinear models and attitude | none |
| 4 | "First, a look back. Each TLE holds mean elements" | WRONG (sentence 4 and caption 3) | Vallado p. 708: analytical theories need data consistent with that theory (TLE with SGP4): CONFIRMED. p. 233 Eq. (3-90): r_PEF = ROT3(θ_GMST1982) r_TEME, a rotation about Z: CONFIRMED. But p. 263: sin(el) = ρ_Z/ρ, cos(el) = horizontal part/ρ, so elevation is measured from the local horizontal plane, not from the up direction (the lesson m04 L4 says the same: angle between d and the local horizontal plane). The thumbnail's own arc starts at the dashed horizon line, so the caption "el: from local up" also contradicts the picture | Narration: "Elevation is the angle above the local horizon." Caption: "el: above the local horizon" (or "el: from the horizon") |
| 5 | "By the end, you can do four things" (key) | OK-uncited | goals = lesson objectives 1–4. AUDIO: "Cholesky" heard as "Tolesky" in the full block, in a 6 s window and in a 1.6 s word clip (faster-whisper small.en, 3 of 3; the word lasts 0.36–0.40 s here against 0.44–0.58 s in blocks 20, 24, 25, which are heard as "Cholesky") | Re-take block 5 (e.g. "Second, draw correlated samples, using a Cholesky factor.") and listen-check again; if it stays "Tolesky", ask for a PHONON_RESPELL entry for "Cholesky" |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Measurements are never perfect. Picture the position error of a drone" | CONFIRMED | M&C §12.3.1 p. 451: measurements are never perfect, they always contain errors | none |
| 8 | "Two things describe the cloud. The mean m is its center" | CONFIRMED | NFBP App. A p. 105: P holds the variances on the diagonal, covariances off it; normal density "completely characterized" by mean and covariance (Eqs. A.1–A.2). NFBP p. 11 Eq. (2.5): off-diagonal ρσxσy. Vallado p. 747: correlation coefficient. Screen m = E[x], P = E[(x−m)(x−m)ᵀ], P = [[σ1², ρσ1σ2], [ρσ1σ2, σ2²]] correct | none |
| 9 | "Let's put in numbers. East has a sigma of two meters" (plain) | WRONG (sentences 4–5 vs the screen) | numbers correct: P = [[4.0, 1.2], [1.2, 1.0]] m² (computed). But the yellow bars span ±σ (±2 m east, ±1 m north) while the ellipse on screen is the 2σ contour (`n_sig=2`): its shadow on east spans ±4 m, twice the bar (computed; at 1080p the bar is ±134 px, the ellipse ±272 px). Calling the ±σ bars "the shadows" equates unlike things and tells the viewer the drawn ellipse is the one-sigma ellipse | "Look at the bars beside the axes. Each one spans plus or minus one sigma." and add "The ellipse is drawn at two sigma." (no probability: the lesson's See-it question stays open); or draw the bars as the true shadow of the ellipse and label them ±2σ |
| 10 | "Before I show it. What happens to the cloud when rho gets close to one?" | OK-uncited | question | none |
| 11 | "The cloud collapses toward a line. The two errors now move together" | OK-uncited | same samples with ρ = 0.95 and ρ = 0 (code); P diagonal for ρ = 0, so the axes of the ellipse lie on east and north (computed). See layout finding L2 (stale ρ = 0.6 numbers) | none for the claim |
| 12 | "The covariance is the shape of the cloud" (key) | CONFIRMED | NFBP p. 105; p. 11 Eq. (2.5) | none |
| 13 | "Here is a typical task. You know this error in the frame N" | CONFIRMED | Vallado p. 747: the covariance is transformed "to alternate coordinate systems" (§10.8.5) | none |
| 14 | "Any linear map, y equals A x plus b, moves the cloud" | CONFIRMED | M&C p. 452: expectation of the affine form Eq. (12.83) (mean rule); p. 460: E{vvᵀ} = V E{zzᵀ} Vᵀ; p. 466 Eq. (12.131) ΦPΦᵀ + ΥQΥᵀ (covariance rule). No page states the general rule in one line; it follows from these steps, as the lesson says | none |
| 15 | "Let's compute it, with A B N for the thirty degree turn" | OK-uncited | computed: P_B = [[4.2892, −0.6990], [−0.6990, 0.7108]] → 4.29, −0.70, 0.71; ρ_B = −0.40 (sign changed). Screen formula P_B = A_BN P_N A_BNᵀ correct for the passive convention | none |
| 16 | "The cloud itself did not move. Only your point of view did" (plain) | OK-uncited | animation turns the picture by −30° so b1 points right; consistent | none |
| 17 | "Before I show it. You add a constant b to every sample. Does P change?" | OK-uncited | question | none |
| 18 | "No. The whole cloud slides, and its shape stays" | CONFIRMED | derived from linearity of E (M&C p. 452, expectation step after Eq. 12.83; p. 460 covariance step uses only E of a linear map); lesson states the same. Screen m_y = b, P_y unchanged is the rule with A = I, m = 0 (the error cloud has zero mean) | none |
| 19 | "Mean, A m plus b. Covariance, A times P times A transpose" (key) | CONFIRMED | as #14 | none |
| 20 | "To simulate measurement noise, you draw random samples with a given covariance" | CONFIRMED | NFBP pp. 105–106 Eqs. (A.3)–(A.5): noise realizations, z ~ N(0, I), Cholesky factor of a strictly positive definite P (A.4); M&C §12.3.6 p. 462: Cholesky factors a symmetric matrix into a lower triangular matrix times its transpose. Screen P = LLᵀ, L pattern [[*, 0], [*, *]] | none |
| 21 | "Here is a question for you. Which linear map of z, plus a shift" | OK-uncited | question; answer not given (see examiner rule) | none |
| 22 | "Use the rule from chapter two, and write the answer down yourself" | OK-uncited | instruction; picture only. See layout finding L5 | none |
| 23 | "Before I show it. What if rho is exactly one?" | OK-uncited | question | none |
| 24 | "Let's try it. The Cholesky routine refuses" | CONFIRMED | NFBP p. 106: if P ≥ 0 only, the Cholesky factorization does not exist; P = VDVᵀ (A.7). M&C Example 12.4 p. 459: eigen decomposition of a semi-definite R. Computed: numpy raises "Matrix is not positive definite"; eigenvalues 0 and 5 → screen D = diag(5, 0) correct. "One direction is known perfectly" follows from the zero eigenvalue (zero variance along its eigenvector) | none |
| 25 | "Cholesky needs a positive definite P" (key) | CONFIRMED | NFBP pp. 105–106 Eqs. (A.4), (A.7) | none |
| 26 | "In the early nineteenth century, Gauss and Legendre developed least squares" | CONFIRMED | M&C §12.3.2 p. 451: developed by Gauss and Legendre in the early nineteenth century; Eq. (12.78); p. 452 Eq. (12.79), zero-mean noise with covariance R | none |
| 27 | "Let's make it concrete. You want a position in the plane" | OK-uncited | illustration; strips drawn as ±σ bands along u_i (code) | none |
| 28 | "Least squares with weights picks the x that makes the misfit J smallest" | CONFIRMED | M&C p. 452 Eqs. (12.80)–(12.81): minimise the weighted sum of squared residuals, derivative set to zero; p. 451: measurement statistics weight the relative importance of measurements. Screen J (no ½, as the lesson), HᵀWH x̂ = HᵀWy (= Eq. 12.81 multiplied out), W = R⁻¹ = diag(4, 1) (computed from σ = 0.5, 1 m) | none |
| 29 | "With W equal to R inverse, the estimate is unbiased" | CONFIRMED | M&C p. 452 Eq. (12.83) unbiased; p. 456 Eq. (12.102) P = (HᵀR⁻¹H)⁻¹, equality in Eq. (12.98) → efficient; Gaussian likelihood p. 454 Eq. (12.92). Computed x̂ = (0.0945, −0.5665) → (0.09, −0.57) by the normal equations (lecture uses QR: same) | none (optional: add "p. 454, Eq. (12.92)" for the Gaussian assumption) |
| 30 | "Look at this formula once more. It holds no measured values" (plain) | CONFIRMED | M&C p. 456: covariance "does not depend on the observations", performance can be evaluated before any measurements are taken; p. 462 | none |
| 31 | "Here is a prediction for you. A poor third measurement arrives" | OK-uncited | question. See layout finding L6 | none |
| 32 | "It shrinks, a little. H transpose, times R inverse, times H, is the Fisher information" | CONFIRMED | M&C p. 456 Eq. (12.100) F = HᵀR⁻¹H; p. 453 Eq. (12.86) information of a new measurement subset adds. Computed: x̂ = (0.1091, −0.6270) → (0.11, −0.63); area ratio 0.912 → "−9 %" (8.8 %) | none |
| 33 | "Weight each measurement by its inverse covariance" (key) | CONFIRMED | M&C Eqs. (12.80), (12.86), (12.100), (12.102); p. 462: the Kalman filter is a sequential process (bridge = sequential least squares, §12.3.3; lesson says the same) | none |
| 34 | "Before I show it. Two measurement directions are only ten degrees apart" | OK-uncited | question | none |
| 35 | "Long and thin. One direction is barely observed, and the matrix to invert becomes ill conditioned" | UNSUPPORTED (sentence 2 and the label "ill-conditioned") | M&C p. 462: the n × n matrix "may be ill-conditioned", which "occurs frequently" when observability is low: a tendency, not a property of this example. Here cond(H) = 11.4 and cond(HᵀH) = 131 (computed): about two digits lost in double precision, far from ill-conditioned in Ipsen's sense (p. 1: trouble from cond(H) ≈ 10⁷). "about eleven" and "over a hundred" (114.6) at 1°: CONFIRMED (computed) | "One direction is barely observed, and the matrix to invert gets worse conditioned." Label: "low observability" / "worse conditioning" |
| 36 | "The normal equations form H transpose H. That squares the condition number" | CONFIRMED | Ipsen §1 p. 1, Eq. (1.2): κ(AᵀA) = κ(A)², numerically singular in IEEE double precision once κ(A) ≥ 10⁷; footnote 2: 2-norm condition number. Screen correct | none |
| 37 | "Let's compute it. Here are test problems with exact data, solved two ways" | OK-uncited | computed. Own study (seed 123, 9 draws): NE error 2.4e−13, 1.6e−9, 8.9e−6, 2.3e−3, 0.4, 1.0 at cond 10², 10⁴, 10⁶, 10⁷, 10⁸, 10⁹ (slope ≈ 2); QR 1.9e−15 … 1.4e−8 (slope ≈ 1, consistent with Ipsen p. 13 Eq. 5.1 for zero residual). Plot shape and both sentences match. See layout finding L7 (10⁷ mark) | none |
| 38 | "QR is a preferred direct method. It writes H as Q one, times R one" | CONFIRMED | Ipsen p. 1: "The preferred direct solution method is a QR or Singular Value Decomposition"; p. 11 Assumptions 4.1: thin QR, QᵀQ = I_n; p. 13 Algorithm 2: R upper triangular, thin QR. "Never forms HᵀH" is a property of the method (lesson task left open: no substitution shown). Upper-triangle shading of R1 correct | none |
| 39 | "Back to Apollo, and its square root filters. Bierman and Thornton, at JPL" | UNSUPPORTED (sentences 2–3, screen "precautions:") | NFBP §7.1 pp. 63–64: the source is "a 1976 JPL Report" (it does not say where the authors worked); the smoker analogy targets practitioners who switch to stable (factorization) algorithms only when trouble appears: CONFIRMED. But scaling the variables and double precision appear in the analogy as precautions that only "lessen the danger" (paired with low-tar cigarettes); the authors' point is to use the stable algorithms. "Their precautions are ..." presents them as the recommended cure | "Bierman and Thornton, in a JPL report, once compared ... In their analogy, scaling your variables and using double precision only lessen the danger. The cure is a stable algorithm." Screen: "Bierman and Thornton (JPL report, 1976):" and "precautions that only lessen the danger:" |
| 40 | "Scale the states first. Then solve with QR, not with the normal equations" (key) | CONFIRMED | NFBP p. 64 (scaling reduces the dynamic range); Ipsen p. 1 (normal equations "usually not recommended", QR preferred); order "first" = the lesson's advice | none |
| 41 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 42 | "P is the shape of the cloud. A linear map gives A, times P, times A transpose" (recap, key) | CONFIRMED | as #8, #14, #20. Thumbnails (cloud + ellipse, turned cloud with P_B, round → ellipse) match captions | none |
| 43 | "Least squares weights by R inverse, and the information adds" (recap, key) | CONFIRMED | as #28, #32, #36, #37. Thumbnails (three strips + ellipse; two error curves) match captions | none |
| 44 | "Next, open the lesson notebook. Write the four functions" | OK-uncited | instruction; four functions, `gnclab check m05.L1`, "normal equations first, then QR", D1, D2 match the lesson | none |

## Counts (44 blocks)

- CONFIRMED: 23 (1, 2, 7, 8, 12, 13, 14, 18, 19, 20, 24, 25, 26, 28, 29, 30, 32, 33, 36, 38, 40, 42, 43)
- WRONG: 2 (#4 "Elevation is measured from the local up direction" and caption "el: from local up"; #9 ±σ bars called the "shadows" of a cloud drawn with a 2σ ellipse)
- UNSUPPORTED: 2 (#35 "becomes ill conditioned" for cond(H) ≈ 11; #39 "at JPL" and "Their precautions are ..." against the analogy's "lessen the danger")
- OK-uncited: 17 (3, 5, 6, 10, 11, 15, 16, 17, 21, 22, 23, 27, 31, 34, 37, 41, 44)

Total 23 + 2 + 2 + 17 = 44.

## On-screen formulas and numbers

All correct: m = E[x]; P = E[(x−m)(x−m)ᵀ]; P = [[σ1², ρσ1σ2], [ρσ1σ2, σ2²]] (NFBP Eq. 2.5); σ1 = 2 m, σ2 = 1 m, ρ = 0.6, P = [[4.0, 1.2], [1.2, 1.0]] m²; y = Ax + b, m_y = Am + b, P_y = APAᵀ; P_B = A_BN P_N A_BNᵀ = [[4.29, −0.70], [−0.70, 0.71]] m²; m_y = b, P_y unchanged; z ~ N(0, I); P = LLᵀ, L lower triangular; ρ = 1, P = [[4.0, 2.0], [2.0, 1.0]], "not positive definite", P = VDVᵀ, D = diag(5, 0); y = Hx + v, E[v] = 0, E[vvᵀ] = R; J(x) = (y − Hx)ᵀW(y − Hx); HᵀWHx̂ = HᵀWy; W = R⁻¹ = diag(4, 1); P = (HᵀR⁻¹H)⁻¹; x̂ = (0.09, −0.57) m, then (0.11, −0.63) m; P⁻¹ = F1 + F2 + F3; area −9 %; cond(H) ≈ 11; 1° apart cond(H) > 100; HᵀHx̂ = Hᵀy; cond(HᵀH) = cond(H)²; 10⁷ (double precision); error plot slopes; H = Q1R1, Q1ᵀQ1 = I, R1 upper triangular; recap R3(θ_GMST) r_TEME (Vallado Eq. 3-90). Wrong only: caption "el: from local up" (#4); the ±σ bars as "shadows" (#9); label "ill-conditioned" (#35); "precautions:" framing (#39). Minor: F1, F2, F3 are named only in the narration ("Fisher information"), not on screen.

## Layout and frame review (one frame at the end of each block, 4 contact sheets; 1080p crops; dense frames at 254–261 s and 426–429 s)

- L1 (94–150 s, 152–176 s, 222–285 s): the "east" label touches cloud dots and the right end of the ellipse (solid, later the dashed target ellipse). Move the label below the axis or further right.
- L2 (136.7–144.6 s, block 11): σ1, σ2, "ρ = 0.6" and P = [[4.0, 1.2], [1.2, 1.0]] stay on screen while the cloud and the label show ρ = 0.95, then ρ = 0. Dim or replace the numbers during this block.
- L3 (152–176 s, blocks 13–14): the "30°" label box sits on the b1 arrow and touches the ellipse.
- L4 (203–221 s, blocks 18–19): the "b1" label touches the shifted ellipse and its dots.
- L5 (254.8–257.7 s, block 22): the morph to the target cloud ends with the narration (blue circle still a ghost at 256.8 s); the finished target cloud is visible for under 1 s before the ρ = 1 collapse starts at 257.7 s. Start the morph earlier or hold it.
- L6 (348–354 s, block 31): the "σ = 2 m" label sits in the top-left corner outside its diagonal strip; "σ = 0.5 m" lies on the third strip. Put the σ = 2 m label on the third band.
- L7 (≈ 427–428.5 s, end of block 37): the dashed 10⁷ line and its label are created after the narration ends and fade out with the next swap; the line is half drawn at the block end and the mark is never named. Draw it during the sentence, or say "The dashed line is ten to the seventh."
- L8 (from 345 s, blocks 31–33): after Indicate(e2, WHITE) the ellipse stays pale (mean colour (213, 211, 134) against (242, 214, 116) before). Restore EC.
- L9 (257.7–285 s): the dashed ρ = 0.6 target ellipse stays, unlabelled, while P shows ρ = 1. Optional: fade it.
- No clipped text, no text below the size limits, nothing outside the grid. The last tile of sheet 5 is empty (44 frames), not a black frame.

## Examiner rule (drills m05.covariance, m05.cholesky, m05.wls, m05.conditioning; derivations D1, D2)

No spoiler found. Not shown or spoken: var(a x1 + b x2) (D1, g_lin_var); the fused estimate of two scalars (D2, g_fuse_two); the affine map of z that samples N(m, P) (g_sample; only "x = ?(z)" and a morph picture); any Cholesky entry or rule (g_chol_entry; only the pattern of L); s/√N (g_mean_std); a slope variance (g_line_slope_var); log10 cond(HᵀH) for a given cond(H) (g_cond_square; the general rule cond(HᵀH) = cond(H)² is in the lesson's Read section and is shown at that level only; the 10° example shows cond(H) only); H = Q1R1 substituted or P from R1 (the lesson's two QR tasks); the fraction inside the 2σ ellipse (See it); the Check-yourself answers. The fix proposed for #9 ("drawn at two sigma") gives no probability.

## Claims table

Consistent in count with the lecture (26 rows = 26 cited blocks). Row 3 must change with #4 (elevation is measured from the horizontal plane, p. 263). Row 20 says "may be ill-conditioned", but the lecture says "becomes" (#35): fix the lecture. Row 23 must say that scaling and double precision only lessen the danger, and that the source is a JPL report (#39). The listen-check note ("Cholesky" in block 5 clean in a 1.5 s word clip) was not reproduced: 3 of 3 transcriptions give "Tolesky".

## Optional points

- #1: M&C p. 450 says filters "often" provide error covariances; fine for a Kalman filter.
- #29: add M&C p. 454, Eq. (12.92) to the citation for "For Gaussian noise".
- #32: show "F_i = H_iᵀR_i⁻¹H_i" or "F = Fisher information" next to P⁻¹ = F1 + F2 + F3.
- Lesson vs book: the lesson writes −1 ≤ ρ ≤ 1, NFBP p. 11 writes −1 < ρ < 1; the lecture's ρ = 1 case is the semi-definite limit, as in the lesson. No other disagreement.

## Source audit fixes (2026-12-15)

- SRC-V05-01 (#29): narration was "With W equal to R inverse, the estimate
  is unbiased. ... For Gaussian noise, no unbiased estimator can do better.
  That is the Cramer Rao bound." Now: "The estimate is unbiased for any
  weights, because the noise has zero mean. With W equal to R inverse, its
  covariance is H transpose, times R inverse, times H, inverted. For Gaussian
  noise, this covariance is the Cramer Rao bound. No unbiased estimator can
  do better." Caption "Cramér–Rao bound reached" → two lines "Gaussian
  noise:" / "Cramér–Rao bound reached", top-aligned with the faded J line
  (new asserts: clear of the normal equations below and of y = Hx + v above).
  Sources: M&C p. 452, Eq. (12.83) (same step for any W); p. 454, Eq. (12.92);
  pp. 455–456, Eqs. (12.98)–(12.102). Agrees with the fixed lesson m05 L1.
  The question caption of the next block ("poor third: shrink or grow?") is
  centred on the two-line caption. Check the frame at about 05:27–05:45.

