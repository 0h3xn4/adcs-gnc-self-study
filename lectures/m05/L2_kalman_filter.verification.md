# Verification v1: m05.L2 "Recursive least squares and the Kalman filter"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m05/L2_kalman_filter.py (49 `say` blocks; 29 cited, 20 uncited). Rendered video: lectures_v4/m05/L2.mp4 (500.5 s), narration times from L2.json.
Claims table lectures/m05/L2_kalman_filter.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 453, 454, 460, 462, 463, 464, 465, 466, 467, 468; NFBP pp. 2, 3, 5, 6, 26, 105; Åström and Murray pp. 8-18, 8-19 (free edition, chapter 8); Chen et al. 2018 p. 2. Vallado §10.5 pp. 772–773 from the text layer only (optional point #8).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad vm05L2/chk.py: own batch WLS of the three lesson-one measurements (seed 2) and the gain-form recursion M&C Eqs. 12.88–12.90 in the orders 1, 2 → 3 and 3, 1 → 2; own F P Fᵀ + Q, determinants, x̂⁻; ν, S, √S; gain-form update with K from Eq. 12.126 and a numeric trace minimisation; diagonal-prior and 4P⁻ variants; Joseph and short form for K = (0.5, 0.5); own Monte Carlo with another seed (11); float32 update for P = [[10⁴, 90], [90, 1]], R = 10⁻⁴; scalar curves for p = 4, r = 1; random constant (seed 7) with a weighted-mean batch, not QR; innovation band).
Conventions: the lecture uses the lesson's: x_(k+1) = F x_k + w_k, w ~ N(0, Q); z_k = H x_k + v_k, v ~ N(0, R); minus = before the measurement, plus = after; ν = z − H x̂⁻; S = H P⁻ Hᵀ + R; x̂⁺ = x̂⁻ + K ν; information form (P⁺)⁻¹ = (P⁻)⁻¹ + HᵀR⁻¹H. Same as lessons/m05/L2_kalman_filter.md. M&C write Φ for F and y for z (Eqs. 12.128–12.131, Table 12.2); NFBP writes Φ, i, Sᵢ and r for the innovation (pp. 3–5).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson two of Module five. The Space Shuttle's navigation filter updated its covariance one measurement at a time" | CONFIRMED | NFBP §2.3.1 p. 26: Schmidt's "stable form" of the non-Joseph update (Algorithm 2.1) was successfully used by the Space Shuttle, processes each scalar element of the measurement vector one at a time; "extensive and successful flight heritage", but it "cannot guarantee numerical stability and positive definiteness of the covariance". Screen facts and "source: NFBP, NASA 2018" match | none (optional: "one scalar measurement at a time", as the source says) |
| 2 | "Today you build that filter. And you will see why the form of one single line matters" | UNSUPPORTED (sentence 1) | "that filter" points back to the Shuttle's navigation filter. NFBP p. 26 describes it as an EKF with Schmidt's non-Joseph stable-form update (Algorithm 2.1); the lesson builds a linear Kalman filter with the Joseph update. The sentence equates the two | "Today you build a Kalman filter." |
| 3 | "This is Module five, lesson two. Lesson one gave you covariance and least squares" | OK-uncited | course map; m05.L3 "From continuous to discrete models"; Module 6 = EKF, MEKF for attitude, UKF (gnclab/content/m06.py) | none |
| 4 | "First, a short look back. The covariance is the shape of the error cloud" | CONFIRMED | NFBP App. A p. 105 (variances on the diagonal, covariances off it); M&C p. 460 E{vvᵀ} = V E{zzᵀ} Vᵀ; M&C p. 453 Eq. (12.86). Thumbnails match captions. See layout finding L1 (F₁, F₂, F₃ against F) | none for the claim |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives 1–3. Listen-check: see "Audio" | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "In lesson one, the least squares fit used all three measurements at once" | CONFIRMED | M&C §12.3.6 p. 462: many observations "may substantially increase computer storage"; sequential estimators keep storage to a minimum. Åström and Murray p. 8-18: the filter is recursive, "we do not need to keep track of old values of the output". Three measurements = M05 L1 (same directions, σ, seed) | none |
| 8 | "Here is the trick. Your current estimate is itself a measurement of x" | CONFIRMED | M&C §12.3.3 p. 453: the batch problem "can be run as a sequential process", a sequential estimate "based on the previous estimate". The step "prior = one more measurement" is the lesson's device; it is not printed on p. 453, but chapter 1 demonstrates it numerically (prior from measurements 1–2 plus measurement 3 = batch of all three, computed: max difference 3e−17 in x̂, 6e−17 in P) | none (optional: add Vallado §10.5, p. 773, where the previous state estimate is combined with the new data by Bayes' rule) |
| 9 | "Information adds. The new inverse covariance is the old one, plus H transpose, times R inverse, times H" | CONFIRMED | M&C p. 453 Eq. (12.86) P⁻¹ₖ₊₁ = P⁻¹ₖ + HᵀR⁻¹H (screen line 1, with P_k → P⁻, P_k+1 → P⁺); screen line 2 follows from Eqs. (12.84)–(12.86) and equals the batch result (computed) | none |
| 10 | "In plain words, the old ellipse and the new strip are two pieces of information" (plain) | CONFIRMED | M&C p. 462 (storage kept to a minimum); Åström and Murray p. 8-18 | none |
| 11 | "Before I show it. Does the order of the measurements matter?" | OK-uncited | question | none |
| 12 | "Let's compute it. Now the third one comes first" | OK-uncited | computed: order 3, 1 → 2 gives (0.109, −0.627) = batch (0.11, −0.63) of M05 L1, same P (max diff 6e−16) | none |
| 13 | "One more step gives the form that a filter uses. The matrix inversion lemma" | CONFIRMED | M&C p. 453 Eqs. (12.87)–(12.90): the lemma gives the covariance recursion form, which inverts [H P Hᵀ + R], the size of the measurement subset; p. 462: the n × n inverse "can be reduced to a scalar inverse" | none |
| 14 | "Your old estimate is one more measurement. Information adds" (key) | CONFIRMED | as #8, #9 | none |
| 15 | "Now the state moves. Picture a drone, flying along a straight corridor" | OK-uncited | illustration; x̂⁺ = (0, 2), P⁺ = diag(4, 1) on screen | none |
| 16 | "The model has two lines. The next state is F times x, plus a process noise w" | CONFIRMED | M&C p. 467 Table 12.2 (Model row: w ~ N(0, Q), v ~ N(0, R)); p. 465 Eq. (12.128): w_k zero-mean Gaussian white noise; p. 464: v_k white. NFBP pp. 2–3 Eqs. (1.5), (1.8), (1.9), (1.13)–(1.16): white noises, uncorrelated with each other and the initial state. Screen correct | none |
| 17 | "Before I show it. With no measurement, what does the ellipse do?" | OK-uncited | question | none |
| 18 | "Watch. F moves each position by its velocity, times one second" | OK-uncited | computed: F P⁺ Fᵀ = [[5, 1], [1, 1]], det 4 = det P⁺ (area same, det F = 1); det P⁻ = 5.5625 > 4 (grows). See layout finding L2 (ellipse collapses mid-transform) | none for the claim |
| 19 | "That is the linear map rule of lesson one, plus Q" | CONFIRMED | M&C p. 465 Eq. (12.129) (Γu = 0), p. 466 Eq. (12.131) (Υ = I), p. 464: superscripts − and + = just before and just after a measurement update. Screen formulas and "minus: prior, before z / plus: posterior, after z" correct | none |
| 20 | "Let's compute it. The position variance grows from four to five point two five" (plain) | OK-uncited | computed: P⁻ = [[5.25, 1.00], [1.00, 1.25]]; off-diagonal 1 → correlated | none |
| 21 | "The prediction step pushes the cloud through F, and Q adds new uncertainty" (key) | CONFIRMED | M&C Eqs. (12.129), (12.131) | none |
| 22 | "Now a measurement arrives. The position sensor reads four meters" | CONFIRMED | M&C p. 464 Eq. (12.122) (residual y − H x̂⁻); NFBP p. 5: innovation rᵢ = Yᵢ − h(X̂ᵢ⁻). Computed ν = 4 − 2 = 2 m; H = [1 0], R = 1 m² correct | none |
| 23 | "The covariance of nu is S. That is H, times P minus, times H transpose, plus R" | CONFIRMED | Chen et al. p. 2 Eq. (9) S = HPHᵀ + R, Eq. (13) e_z ~ N(0, S) for a consistent filter; M&C Eq. (12.126) bracket. Computed S = 6.25 m², √S = 2.5 > 2 | none |
| 24 | "Then you correct the prediction. The new estimate is x hat minus, plus a gain K, times nu" | CONFIRMED | M&C p. 464 Eqs. (12.122), (12.125) ("optimal gain is determined by minimizing the trace"); p. 463. Numeric trace minimum = gain of Eq. (12.126), (0.84, 0.16) (computed, not shown) | none |
| 25 | "Let's see what it does. The estimate moves toward the measurement, but only part of the way" | OK-uncited | computed: x̂⁺ = (3.68, 2.32): position 2 → 3.68 < 4; velocity 2.00 → 2.32 m/s; with a diagonal P⁻ the velocity stays 2.00 | none |
| 26 | "In plain words, the filter moves from its prediction toward the measurement" (plain) | OK-uncited | restatement of #24–#25 | none |
| 27 | "Before I show it. Your prediction is very uncertain. Who gets more weight?" | OK-uncited | question | none |
| 28 | "The measurement. With a wide ellipse, the estimate jumps almost onto the strip" | WRONG (sentence 2 does not match the screen) | M&C pp. 453–454: a large covariance puts more reliance on the residual, a small one more weight on the previous estimate: CONFIRMED (sentences 3–4). Computed with 4P⁻: x̂⁺ = (3.91, 2.36), 0.09 m from z. But the strip on screen is the band z ± σ = 3 … 5 m, and the normal update of block 25 (3.68 m) already lies inside it (frames 281 s and 306.8 s). "Almost onto the strip" therefore names no change the viewer can see; the change is that the estimate moves almost to the centre line z = 4 m | "With a wide ellipse, the estimate jumps almost all the way to the measurement line." (or "almost to four meters"). See also layout finding L4 |
| 29 | "The update adds K times the surprise. The more uncertain the prediction, the more the measurement counts" (key) | CONFIRMED | M&C pp. 453–454; Eq. (12.122) | none |
| 30 | "Now the covariance after the update. Write the new error with the old error and the noise" | CONFIRMED | M&C p. 464: substituting Eqs. (12.121), (12.122) into (12.123) gives (12.124), "valid for any gain"; NFBP p. 6 Eqs. (1.39)–(1.41): "Joseph's Formula, and it holds for any gain". No formula shown | none |
| 31 | "Put in the optimal gain, and simplify. You get the short form" | CONFIRMED | M&C p. 465: substituting (12.126) into (12.124) gives (12.127) P⁺ = [I − KH]P⁻; NFBP p. 6 and p. 26: only for the optimal gain (and true covariance) does (1.41) reduce to (1.33) | none |
| 32 | "This matters. In the extended filter of Module six, the gain cannot be exactly optimal" | CONFIRMED | NFBP p. 6: Kᵢ "cannot be the optimal gain", so (1.33) holds only approximately; M&C p. 467: the EKF is "not precisely optimum" | none (optional: NFBP p. 26 adds that the short form's cancellations still hold for an internally consistent EKF; the Monte Carlo of #34 uses an arbitrary gain, not an EKF gain) |
| 33 | "Before I show it. Your gain is off. Can you still trust the short form?" | OK-uncited | question | none |
| 34 | "Let's compute it with a gain that is off, and simulate ten thousand errors" | OK-uncited | computed with K = (0.5, 0.5): Joseph P = [[1.5625, −0.5625], [−0.5625, 1.8125]]; own Monte Carlo (other seed) [[1.570, −0.594], [−0.594, 1.819]] fits; (I − KH)P⁻ = [[2.625, 0.500], [−1.625, 0.750]], not symmetric | none (optional: the screen shows 2.62 and −1.62 for exactly 2.625 and −1.625 (round half to even); show 2.63 and −1.63 or three decimals) |
| 35 | "Round-off is the second reason. Joseph's form is a sum of symmetric terms" | CONFIRMED | NFBP p. 6: "Because of its symmetric and additive form, (1.41) is much less likely (but not impossible!)" to give a non-positive-definite P⁺; M&C p. 468: the update may become non-positive definite through numerical instabilities, overcome by the Joseph form | none |
| 36 | "Let's compute it in single precision. The prior sigma is a hundred meters" | OK-uncited | computed in float32: K₁ = 1.0 exactly, short form σ_p² = 0.0; Joseph 1.0 × 10⁻⁴ m²; exact (double) 9.9999999 × 10⁻⁵ → 1.0 × 10⁻⁴; Joseph eigenvalues (1e−4, 0.19) > 0 | none |
| 37 | "There is a third reason. Here is the true variance against the gain, in a scalar example" | CONFIRMED | Åström and Murray p. 8-19 (proof of Theorem 8.4): the completed square (L − APCᵀR_ε⁻¹)R_ε(…)ᵀ makes a gain error enter at second order → flat at the best gain. The rest computed (p = 4, r = 1): K* = 0.8, both curves 0.8 there, true-variance slope 0, short form (1 − K)·4 has slope −4 (first order) and is < 0 for K > 1 | none |
| 38 | "The Joseph form is right for any gain, and safer with round-off. It costs a few more matrix products" (key) | CONFIRMED | M&C p. 453 Eq. (12.91) "requires more computations"; p. 464 "valid for any gain"; NFBP p. 6 | none |
| 39 | "Last idea. Set Q to zero. Then every state is F to the k, times x zero" | CONFIRMED | follows from the model with w = 0 (M&C Eq. 12.128); M&C p. 453 (batch run sequentially); p. 464 (gain identical to sequential least squares). The prior as one more measurement: lesson device, demonstrated in #42 | none |
| 40 | "Let's compute it. A constant, measured twenty five times with noise" | OK-uncited | 25 dots; yellow line = Kalman filter (colour checked) | none |
| 41 | "Before I show it. How far from this line is batch least squares?" | OK-uncited | question | none |
| 42 | "Nowhere. The rings sit on the line. The largest gap is round-off" | CONFIRMED | M&C p. 464: "a gain that is identical to the sequential least-squares problem"; p. 453. Computed (own batch as a weighted mean): largest gap 2.2 × 10⁻¹⁶; the screen's 7 × 10⁻¹⁶ (QR route) is the same round-off level | none |
| 43 | "In plain words, the filter does not beat least squares" (plain) | CONFIRMED | M&C p. 462; Åström and Murray p. 8-18 | none |
| 44 | "The same run shows the surprises, with a band of two square roots of S" | CONFIRMED | Chen et al. p. 2 Eqs. (13)–(15): zero mean, covariance S, white for a consistent filter; Åström and Murray p. 8-18: the residual of the Kalman filter is white. Computed: 25/25 innovations inside ±2√S_k. m05.L4 = "Tuning, consistency and smoothing" | none |
| 45 | "With Q equal to zero, the Kalman filter is batch least squares, one measurement at a time" (key) | CONFIRMED | M&C p. 464; p. 453 | none |
| 46 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 47 | "Information adds, so your old estimate is one more measurement" (recap, key) | CONFIRMED | as #9, #21, #29. Thumbnails match captions | none |
| 48 | "The Joseph form holds for any gain. And without process noise, the filter is least squares" (recap, key) | CONFIRMED | as #30, #45 | none |
| 49 | "Next, open the lesson notebook. Write the four functions" | OK-uncited | instruction; four functions, `gnclab check m05.L2`, indexing convention, D3, D4 match the lesson | none |

## Counts (49 blocks)

- CONFIRMED: 28 (1, 4, 7, 8, 9, 10, 13, 14, 16, 19, 21, 22, 23, 24, 29, 30, 31, 32, 35, 37, 38, 39, 42, 43, 44, 45, 47, 48)
- WRONG: 1 (#28 "jumps almost onto the strip" while the normal update already lies inside the strip)
- UNSUPPORTED: 1 (#2 "Today you build that filter": the Shuttle's EKF with the stable-form update is not the lesson's linear filter)
- OK-uncited: 19 (3, 5, 6, 11, 12, 15, 17, 18, 20, 25, 26, 27, 33, 34, 36, 40, 41, 46, 49)

Total 28 + 1 + 1 + 19 = 49.

## On-screen formulas and numbers

All correct: (P⁺)⁻¹ = (P⁻)⁻¹ + HᵀR⁻¹H (Eq. 12.86); (P⁺)⁻¹x̂⁺ = (P⁻)⁻¹x̂⁻ + HᵀR⁻¹z (from Eqs. 12.84–12.86, numeric); order 3, 1, 2 = batch of lesson 1; model lines, "white, uncorrelated" (Table 12.2, Eq. 12.128; NFBP Eqs. 1.5, 1.8, 1.9, 1.16); F = [[1, 1], [0, 1]], Δt = 1 s; x̂⁺ = (0, 2), P⁺ = diag(4, 1); x̂⁻_k+1 = F x̂⁺_k, P⁻_k+1 = F P⁺_k Fᵀ + Q (Eqs. 12.129, 12.131); P⁻ = [[5.25, 1.00], [1.00, 1.25]]; H = [1 0], R = 1 m², ν = 4 − 2 = 2 m; S = HP⁻Hᵀ + R = 5.25 + 1 = 6.25 m², ±√S; x̂⁺ = x̂⁻ + Kν, "K: the smallest trace of P⁺" (Eq. 12.125); velocity 2.00 → 2.32 m/s; P⁺ = (I − KH)P⁻ (Eq. 12.127), "equal to Joseph only for the optimal K"; "Module 6, EKF: the gain is never exactly optimal" (NFBP p. 6); Monte Carlo cloud and Joseph ellipse; (I − KH)P⁻ = [[2.62, 0.50], [−1.62, 0.75]] (exact 2.625, −1.625: rounding note at #34); single precision σ_p² = 0, 1.0 × 10⁻⁴, 1.0 × 10⁻⁴ m²; scalar curves and K*; Q = 0, x_k = F^k x₀, z_k = HF^k x₀ + v_k; largest gap 7 × 10⁻¹⁶; ν_k, ±2√S_k. Spoken against screen: only #28 (strip) disagrees.

## Layout and frame review (one frame at the end of each block, 5 contact sheets; 1080p crops; 1 frame/s at 181–193 s and 296–308 s)

- L1 (36.6–50.7 s, block 4): the recap caption "P⁻¹ = F₁ + F₂ + F₃" uses F for the Fisher information; from 160 s on, F is the state transition matrix [[1, 1], [0, 1]]. Two meanings of one letter in one lecture. Change the caption to "information adds" or "P⁻¹ = Σ Hᵢᵀ Rᵢ⁻¹ Hᵢ".
- L2 (≈ 181.5–182.5 s, block 18): during Transform(e0, e1) the ellipse first collapses to a small ellipse near (1, 2) and then opens again (the point order of the two polylines differs: eigenvector order or sign of sqrt_cov). The picture contradicts "its area stays the same". Build both ellipses with the same parametrisation (e.g. map e0's points through F), or use a ValueTracker.
- L3 (181–314 s, chapters 2–3): the 2σ ellipses of P⁻ (v down to −0.24 m/s) and of the start cloud dip below the position axis and cross the tick marks at 0 and 2 (1080p crop at 238.9 s). The cloud is cut at v > 0.15, so dots stop at a line inside the ellipse. Move the position axis lower (e.g. to v = −1) or raise P_ORG.
- L4 (296.6–313.6 s, blocks 28–29): the wide 4P⁻ ellipse, clipped to the plot box, is drawn as a yellow shape with straight edges on the position axis, on the left edge and at x ≈ 6.9 m; it reads as a box, not an ellipse. Its bottom edge lies on the axis, and the white posterior ellipse is also cut flat at the axis. At 298 s a stray white stroke appears at (2, 3.5) during Create. Use a smaller factor (e.g. 2.5 P⁻) or a larger plot area so that both ellipses stay whole.
- L5 (82–131 s, blocks 8–11): the "P⁻" of the label "x̂⁻, P⁻" touches the ellipse. Move the label 0.3 left or up.
- L6 (432.7–466.9 s, blocks 42–43): the ring at k = 0 touches the tick label "0" of the value axis. Move the label left.
- L7 (482.9–488.3 s, block 48): the captions "Joseph: any gain" and "Q = 0: least squares" stand close together (gap ≈ 0.3 units). Optional: shorten or narrow them.
- Silences: besides the five intended think pauses (118.9, 178.8, 293.9, 345.2, 430.0 s), the JSON lists 1.3 s at 221.6 s (after block 20) and 1.4 s at 481.5 s (after block 47). Optional: shorten.
- No clipped text, no text below the size limits, nothing outside the grid, visual_findings and style_warnings empty. Captions stay until their block ends.

## Audio

- Listen-check "batch least squares" (faster-whisper small.en, beam 1 and 5): all four cues (blocks 5, 39, 41, 45) cut from the mp4 as whole blocks read "batch least squares" (8 of 8). In 1.8 s windows around the words, blocks 41 and 45 stay clean, but block 5 reads "Batch Lee's squares" (both beams) and block 39 reads "Batchly squares" (beam 1). The voice joins "batch" and "least" closely and weakens the final "t" of "least". Recogniser ambiguity in context; optional: in block 5 say "…is least squares on the whole batch".
- Take warnings: "nu" heard as "new" (homophone) and "ten thousand" written as digits; both are recogniser or checker effects, not voice errors.

## Examiner rule (drills m05.kf-update: g_scalar_gain, g_scalar_update; m05.kf-predict: g_cv_predict; m05.joseph: g_joseph_scalar; m05.kf-batch: g_random_constant; derivations D3, D4)

No spoiler found. Not shown or spoken: any gain formula, scalar or matrix (D3, g_scalar_gain); a numeric gain (only the velocity change 2.00 → 2.32, which is not a drill item); the scalar posterior variance formula (g_scalar_update); the Joseph formula or the true variance for an arbitrary gain (D4, g_joseph_scalar: only "P⁺ for any gain K", a cloud with its ellipse, and unlabelled scalar curves without values); an element-wise F P Fᵀ (g_cv_predict: numbers only); 1/P_N for a random constant (g_random_constant: a plot without values of P); e⁺ in terms of e⁻ and v (#30 names the method at the level of the lesson's steps 1–2). The "Check yourself" questions and the notebook question on Q = 0 are not answered. The fix proposed for #28 gives no gain.

## Claims table

Consistent in count with the lecture (29 cited rows = 29 cited blocks; row 13a is uncited). Row 13 is right for #28's sentences 3–4; the wrong sentence is a computed statement, so fix the lecture. Row 7: Table 12.2 has no "white"; the white-noise statements are on p. 464 and p. 465 (Eq. 12.128); add those pages. Row 1: add that NFBP describes the Shuttle's update inside an EKF context, so the narration must not call the lesson's filter "that filter" (#2).

## Lesson versus sources

- Confirmed the writer's remarks: M&C Table 12.2 is the steady-state filter (its Model row is the model); M&C p. 468 says the update "may become non-positive definite chiefly due to numerical instabilities" and does not name the short form; Theorem 8.4 is stated on p. 8-18 and proved on p. 8-19, and Åström and Murray's L is a one-step predictor gain.
- Additional: M&C p. 465 calls the short form Eq. (12.127) "the preferred form for the covariance update" and the Joseph form an option "when numerical instabilities are a concern"; M&C p. 453 says Eq. (12.91) "guarantees" positive definiteness, NFBP p. 6 says only "much less likely". The lesson and the lecture follow NFBP (Joseph preferred, not a guarantee). Not a contradiction in the lecture, but the lesson's "Three reasons to prefer Joseph in flight code" is stronger than M&C's own preference.

## Optional points

- #1: "one scalar measurement at a time" (NFBP p. 26).
- #8: cite Vallado §10.5, p. 773 for "the previous estimate is combined with the new data".
- #32: NFBP p. 26 nuance on internally consistent EKFs.
- #34: rounding of 2.625 / −1.625.
- Audio: block 5 "batch least squares" in short windows.
