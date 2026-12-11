# Verification v1: m06.L1 "Extended Kalman filter"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m06/L1_ekf.py (47 `say` blocks; 23 cited, 24 uncited). Render checked: scratchpad `lectures_v4/m06/L1.mp4` + `.json` (500.1 s, rendered 12:26, after the last edit of the .py at 12:03; 0 visual findings, 0 style warnings, 0 take warnings).
Claims table lectures/m06/L1_ekf.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 2, 258, 464, 465, 466, 467, 468, 469; Vallado pp. 763, 764, 782; NFBP (NASA/TP-2018-219822) Editor's Preface p. v (PDF p. 13); Chen et al. 2023 (arXiv:2306.07225) pp. 6, 7; Wang & Bao 2020 (arXiv:2004.00793) p. 2. Text: NumPy 2.5.5 `arctan2` docstring ("Returns"); Wang & Bao text layer (searched "bias", "polar", "monostatic"); lessons/m05/L3_discretization.md (Q_d integral), lessons/m06/L4 (normalise step), lessons/m03 (Vallado is the Module 3 orbit book).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m06L1/chk/chk.py: own analytic range/bearing gradients as the reference instead of the lecture's mpmath derivative, own central and one-sided loops on the lecture's 57-step grid and on a 401-step grid, own closed-form CV Q, own crossing track, own EKF update with the analytic H, the banana regenerated from the lecture's seeds with an own NEES, seeds 1–10 for spread, closed-form E[x] and std of r cos θ, r sin θ at 15°, χ² bands).
Conventions: the lecture uses the lesson's: x = [p_x, p_y, v_x, v_y], d = p − s, h = [‖d‖; atan2(d_y, d_x)], bearing counter-clockwise from +x; x̂⁻ = f(x̂⁺), P⁻ = FP⁺Fᵀ + Q (M&C Eq. 12.131 with ΥQΥᵀ → Q), F at x̂⁺, H at x̂⁻ (Table 12.3: F at x̂ in the continuous propagation), ν = z − h(x̂⁻) (M&C y → z), S = HP⁻Hᵀ + R, K = P⁻HᵀS⁻¹ (Eq. 12.126), Joseph form (Eq. 12.124), Q = ∫Φ G q Gᵀ Φᵀ ds (Eq. 6.84), NEES ε = eᵀP⁻¹e, e = x − x̂ (Chen Eq. 7). Same as lessons/m06/L1_ekf.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module six. NASA's navigation best practice report opens with a remarkable record" | UNSUPPORTED (sentence 3 and the first card) | NFBP p. v (image): NASA navigators designed and operated EKFs "in support of dozens of missions in the Gemini/Apollo era", well over one hundred Space Shuttle missions and numerous robotic missions, without a failure ever attributed to an EKF. The source counts missions of an era; the narration "dozens of Gemini and Apollo missions" and the card "Gemini and Apollo · dozens of missions" make them all Gemini and Apollo flights. Shuttle, robotic, "no failure": CONFIRMED | Narration: "...for dozens of missions in the Gemini and Apollo era, and for well over one hundred Shuttle missions." Card: "Gemini and Apollo era · dozens of missions" |
| 2 | "Yet Markley and Crassidis add a warning" | CONFIRMED | M&C p. 2 (image): the attitude filter is a quasi-linear EKF that does not have the guaranteed convergence of the linear Kalman filter; the threat of divergence made attitude control engineers initially slow to adopt it. Screen text matches | none |
| 3 | "This is Module six, lesson one. Module five gave you the linear Kalman filter" | OK-uncited | course map; m06.L4 = "Multiplicative EKF for attitude" | none |
| 4 | "First, a short look back. NEES measures the error in units of the covariance" | CONFIRMED | Chen p. 6 Eqs. (7), (9)–(10) (b = P^(−1/2)e), Eq. (11); p. 7 Eqs. (12), (14): run average inside [l, u]; above u "optimistic (overconfident)". Thumbnails ε = eᵀP⁻¹e, "inside the band", "above the band · overconfident" match | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives | none (optional: narration "test it with NEES", screen "test consistency with NEES"; say "test consistency with NEES") |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Many orbit and attitude problems use nonlinear models" | CONFIRMED | M&C p. 466 (image): "A large class of orbit and attitude estimation problems involve nonlinear models"; p. 467: a density is altered as it passes through nonlinear elements. Computed: y = x², x ~ N(1, 0.45²): mean 1.20 > 1, skewness 1.24 → "lopsided, no longer a bell" | none |
| 8 | "The extended Kalman filter makes one bet" | CONFIRMED | M&C p. 467: the true state is sufficiently close to the estimate, so the error dynamics are represented by a linearized first-order Taylor series. Tangent of x² at 1 = 2x − 1 (computed) | none |
| 9 | "Its slopes are the Jacobians. F is the derivative of the motion model f" | CONFIRMED | M&C p. 467 Table 12.3: F ≡ ∂f/∂x at x̂, H ≡ ∂h/∂x at x̂⁻. Screen F at x̂⁺ = lesson's discrete form | none |
| 10 | "Here is the whole rule. The mean goes through the real functions" | UNSUPPORTED (sentence 3 and the column header) | Table 12.3 and p. 467: the EKF uses the full nonlinear model for propagation and h(x̂⁻) in the residual (sentence 2 CONFIRMED), "but uses the same linear correction as the linear Kalman filter". The gain K = P⁻HᵀS⁻¹ (Eq. 12.126) contains H, and the mean update x̂⁺ = x̂⁻ + Kν uses K. "Only the covariance uses the Jacobians" is stronger than the source; the table puts K under "covariance: F and H". Table formulas themselves: CONFIRMED (Eqs. 12.126, 12.131, Table 12.3) | Narration: "The mean goes through the real functions, f and h. The covariance and the gain use the Jacobians." Header: "covariance and gain: F and H" |
| 11 | "In plain words, the estimate rides the curve" (plain) | OK-uncited | restates #10 at the level of the propagation (fine) | none |
| 12 | "For the covariance update, use the Joseph form" | CONFIRMED | M&C p. 464 Eq. (12.124) "valid for any gain"; p. 465 Eq. (12.127) for the optimal gain, and the Joseph form "can still be used ... when numerical instabilities are a concern"; p. 468: the covariance may become non-positive definite, chiefly through numerical instabilities, overcome by the Joseph form. Screen formulas match (12.124), (12.127) | none (optional: p. 465 calls (12.127) "the preferred form"; the opening imperative is the course rule of the lesson) |
| 13 | "Square root filters go one step further" | CONFIRMED | M&C p. 469: square root methods guarantee positive definiteness but typically need 50–150 % more computational time than the standard Kalman filter. Screen matches | none |
| 14 | "Time for a quick check. Suppose f and h are linear" | OK-uncited | question | none |
| 15 | "The Kalman filter of Module five. Each Jacobian is then just the model matrix" | CONFIRMED | M&C Table 12.1 (p. 465) vs Table 12.3 (p. 467): same propagation and update equations; ∂(Φx)/∂x = Φ, ∂(Hx)/∂x = H. Curve → straight line on the tangent | none |
| 16 | "The EKF is the linear filter, run on tangent lines" (key) | CONFIRMED | M&C p. 467: same linear correction; nominal values replaced by the current estimates | none |
| 17 | "Here is the example of this lesson. A sensor sits at s" | OK-uncited | course example (lesson). Listen check: "sits at s" is unclear (see Listen check) | "A sensor sits at a fixed point, and a target moves in the plane." (keeps the label s on screen; no lone letter) |
| 18 | "The state holds position and velocity" | OK-uncited | lesson h(x); computed r = 670.82 m → "670.8", θ = 153.43° → "153.4" ("about six hundred seventy one", "about one hundred fifty three") | none |
| 19 | "The Jacobian H has one row for the range, and one for the bearing" | OK-uncited | lesson "Jacobians"; computed with own analytic gradients: range row ∥ LOS, bearing row · LOS = 0; which is which left to D1 | none |
| 20 | "The target flies at nearly constant velocity" | OK-uncited | lesson CV model; Φ = [[1, Δt], [0, 1]], linear so F = Φ exactly | none |
| 21 | "Before I show it. Does the position get any noise during one step?" | OK-uncited | question | none |
| 22 | "Yes. Let's simulate one step many times" | CONFIRMED | M&C p. 258 Eq. (6.84) (image): Q_k = ∫₀^Δt Φ G Q Gᵀ Φᵀ dt; screen form with q for Q (lesson). "The integral from Module five": lessons/m05/L3 Q_d integral. Computed: the cloud's correlation is +0.87 (own closed form), so it tilts up-right; ellipse drawn without numbers | none |
| 23 | "A hand derived H can hide a sign error. So test it against finite differences" | CONFIRMED | Vallado p. 764 Eq. (10-17) (image): central differencing with ±δ_i, divided by 2δ_i; screen formula = Eq. (10-17) with δ_i → εe_j. "sign error": lesson ("sign errors are easy"), a possibility, not a claim of fact | none |
| 24 | "Orbit determination uses the same trick. The orbit book of Module three" | CONFIRMED | Vallado pp. 763–764: finite differencing for the OD partials; central differencing "more accurate" but needs more computational time, "twelve trajectories (for a six-parameter state space)"; p. 782: H can also be approximated with finite differencing. Screen "fewer function calls" for one-sided: consistent | none |
| 25 | "Before I show it. Does a smaller step always give a better match?" | OK-uncited | question | none |
| 26 | "Let's compute it at your notebook's target" | OK-uncited | computed: central error 3.9e-3 at 100 m, minimum 9.5e-12 at 1.78 mm on the 57-step grid ("about 2 mm"; a 401-step grid puts the noisy minimum at 2.8 mm), 1.5e-2 at 1e-12 m; one-sided minimum 3.0e-9 at 1e-5 m, 316 × the central minimum | none |
| 27 | "Trust a hand derived Jacobian only when central differences agree" (key) | CONFIRMED | Eq. (10-17) as #23; "over several step sizes" is the lesson's instruction (Vallado does not state the rule; instruction, no claim) | none |
| 28 | "Now a trap that looks harmless. The two-argument arc tangent returns angles" | CONFIRMED | NumPy 2.5.5 `arctan2` docstring, Returns: angles in radians "in the range [-pi, pi]". Computed track: jump at t = 50 s | none (optional: a NumPy docstring is not in the source list of docs/sources-policy.md) |
| 29 | "At the crossing, the bearing jumps from plus pi to minus pi" | OK-uncited | computed: +π → −3.139 at t = 50 s, one jump only | none |
| 30 | "Here is a question for you. The prediction lies just above the line" | OK-uncited | question | none |
| 31 | "Almost minus two pi, although the real error is tiny" | OK-uncited | computed (own analytic H): raw ν_θ = −6.163 = −2π + 0.120 rad; raw update moves the estimate 2.95 km ("about three kilometers") to (−324, 2971) | none |
| 32 | "One line of code fixes it. Wrap every angle innovation" | OK-uncited | lesson "Angles need wrapping"; computed: wrapped update lands 4.4 m from the truth | none |
| 33 | "Wrap every angle innovation, before it reaches the filter" (key) | OK-uncited | instruction (lesson) | none |
| 34 | "Back to the bet from chapter one" | CONFIRMED | M&C p. 467 (as #8) | none |
| 35 | "With one degree of bearing error, the possible positions form a thin line" | OK-uncited | computed: 1° cloud std 4.9 m along, 16.1 m across; the 2σ ellipse fits (NEES 1.80) | none (see layout L2) |
| 36 | "Now make the bearing error fifteen degrees" | OK-uncited | question | none |
| 37 | "The cloud bends into an arc, a banana" | OK-uncited | computed (300 samples, seed 1) | none |
| 38 | "Now look at the middle. The mean of the cloud sits inside the arc" | CONFIRMED | Wang & Bao p. 2 §III.A (image): monostatic polar-to-Cartesian conversion has a (multiplicative) bias; first-order expansion gives no bias, second-order expansion Eq. (8) shows it. Computed: cloud mean x = 971.1 m (exact E = r e^(−σ²/2) → bias −33.7 m), i.e. closer to the sensor | none (optional: "It first appears at second order" is more exact than "only appears"; Eqs. (7)–(8) are written for the bistatic conversion, the monostatic sentence is §III.A ¶1) |
| 39 | "Now look along the line of sight. There, the ellipse is only twenty meters thick" | OK-uncited | computed: 2σ along LOS = ±10 m = 20 m; cloud std along LOS 46.0 m (exact 46.8 m); "overconfident" = P too small (Chen p. 7) | none |
| 40 | "The NEES test from Module five sees it too" | CONFIRMED | Chen p. 6 Eq. (7), p. 7 Eqs. (12), (14). Computed (own NEES, same seeds): 1° → 1.802, inside the 99 % band [1.715, 2.310] (also inside 95 % [1.780, 2.233]); 15° → 119.0 → "about 120". Seeds 1–10 give 1.75–2.07 and 110–152: the stated values are this draw's | none |
| 41 | "A straight ellipse cannot follow a curved cloud. Its mean is off, and its P is too small" (key) | UNSUPPORTED (sentence 2 and the screen line "mean off, P too small") | True only along the line of sight. Across it, at 15° the linearized std r σ_θ = 261.8 m is LARGER than the true std r √((1 − e^(−2σ²))/2) = 253.1 m (computed). #39 and the screen "the EKF's P here" say "in that direction"; the key drops it. Sentence 3: M&C p. 469 ("how accurate is the linearized model?"): CONFIRMED | Narration: "Its mean is off, and along the line of sight its P is too small." Screen: "mean off, P too small along the line of sight" |
| 42 | "Markley and Crassidis give an attitude example" | CONFIRMED | M&C p. 469: the quaternion kinematic model loses normalization in a straightforward linearization. "meet it again": lesson m06 L4 normalise step | none (optional: "a direct linearization", since "straight" means the tangent line elsewhere in this lecture) |
| 43 | "Lesson five comes back to this picture, with the unscented transform" | OK-uncited | course pointer; lesson "Lesson 5 reduces them with the unscented transform"; course map L5 = UKF | none |
| 44 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 45 | "The mean rides the curve, and the covariance rides the tangent line" (recap, key) | CONFIRMED | repeats #8–#10, #23 (p. 467 Table 12.3; Vallado Eq. 10-17). Thumbnails match | none |
| 46 | "Wrap every angle innovation. And when the cloud bends" (recap, key) | CONFIRMED | repeats #32, #38–#40 (Wang & Bao p. 2; Chen p. 7). "biased and overconfident" is fine here: NEES 119 shows overall overconfidence | none |
| 47 | "Next, open the lesson notebook. Write the seven functions" | OK-uncited | instruction; seven functions (rb_measure … run_rb_ekf), `gnclab check m06.L1`, D1, D2 match the lesson | none |

## Counts (47 blocks)

- CONFIRMED: 20 (2, 4, 7, 8, 9, 12, 13, 15, 16, 22, 23, 24, 27, 28, 34, 38, 40, 42, 45, 46)
- WRONG: 0
- UNSUPPORTED: 3 (#1 "dozens of Gemini and Apollo missions" vs "missions in the Gemini/Apollo era"; #10 "Only the covariance uses the Jacobians" while K contains H; #41 "its P is too small" without "along the line of sight")
- OK-uncited: 24 (3, 5, 6, 11, 14, 17, 18, 19, 20, 21, 25, 26, 29, 30, 31, 32, 33, 35, 36, 37, 39, 43, 44, 47)

Total 20 + 0 + 3 + 24 = 47.

## On-screen formulas and numbers

All correct: "Module 6 · about 8 minutes" (500.1 s = 8.3 min); NFBP card values (dozens / well over 100 / numerous; only the "Gemini and Apollo" label, #1); ε = eᵀP⁻¹e (Chen Eq. 7); y = x²; F = ∂f/∂x|x̂⁺, H = ∂h/∂x|x̂⁻ (Table 12.3, lesson form); x̂⁻ = f(x̂⁺), P⁻ = FP⁺Fᵀ + Q, ν = z − h(x̂⁻), x̂⁺ = x̂⁻ + Kν, S = HP⁻Hᵀ + R, K = P⁻HᵀS⁻¹ (Eqs. 12.126, 12.131, Table 12.3); P⁺ = (I − KH)P⁻(I − KH)ᵀ + KRKᵀ (12.124), optimal K: P⁺ = (I − KH)P⁻ (12.127); "50–150 %" (p. 469); f = Φx ⇒ F = Φ, h = Hx ⇒ Jacobian = H; x = [p_x, p_y, v_x, v_y], h(x) = [√(d_x² + d_y²); atan2(d_y, d_x)], d = p − s (lesson); r = 670.8 m, θ = 153.4°; Q = ∫₀^Δt Φ(s) G q Gᵀ Φ(s)ᵀ ds (Eq. 6.84); ∂h/∂x_j ≈ [h(x + εe_j) − h(x − εe_j)]/(2ε) (Eq. 10-17); log-log error curves, "best: about 2 mm"; ±π, jump at 50 s; ν_θ = z_θ − h_θ(x̂⁻) = ?, ≈ −2π, "jumps about 3 km", "wrap into [−π, π)"; "range 1000 m ± 5 m", "bearing error 1°/15°" (σ); 2σ ellipses; histogram without ticks; NEES axis 0/2/4, 99 % band [1.72, 2.31], "1°: about 1.8", "15°: about 120". The along-LOS Gaussian is drawn at 3.9 units peak; on the histogram's scale it would be 4.07 (close; it is a shape sketch). Only issues: the header in #10 and the key line in #41.

## Layout and frame review

Frames at the end of all 47 blocks (four contact sheets); full 1920×1080 frames at 155.9, 220.9, 233.5, 253.5, 265.6, 301.7, 383.9, 384.9, 385.2, 385.5, 385.9, 411.7 and 425.9 s.

| # | time | finding | required change |
|---|---|---|---|
| L1 | 384.8–385.4 s (#36) | "1° → 15°" change: the end state reads cleanly ("bearing error 15°" alone from 385.5 s), but the 1 s cross-fade with a 0.2 shift overlaps the two labels for about 0.5 s (both half-visible, glyphs on top of each other) | Fade out "bearing error 1°" (0.4 s) before "bearing error 15°" fades in (0.6 s), or transform only the number |
| L2 | 376.8–384.0 s (#35) | The 1° cloud and its ellipse are a blue smudge of about 20 × 50 px at 1080p under the "m" of "range 1000 m ± 5 m" (top of the ellipse about 5 px from the label). "A thin line" and "fits them well" cannot be seen on a phone | Add a ×10 inset (box) of the 1° cloud with its ellipse, or at least move the range label below the line |
| L3 | 397.6–411.8 s (#38) | "cloud mean" sits about 10 px above "ellipse centre" and overlaps it horizontally; the pair reads as one phrase "cloud mean ellipse centre" | Put "cloud mean" left of the yellow line and "ellipse centre" right of the blue line at the same height, or add 0.25 buff between them |
| L4 | 289.0–308.4 s (#26–#27) | The y tick label "10⁰" touches the y-axis arrowhead | End the y axis 0.3 higher, or drop the 10⁰ tick |
| L5 | 254.2–282.1 s (#23–#24) | "sketch, large step" touches the upper end of the secant/tangent lines; the yellow secant and the blue tangent coincide (slopes differ by 5 %), so the "large step" sketch shows no visible difference | Move the label 0.3 up-left; optional: larger e (about 0.9) so the secant visibly differs |
| L6 | 230.8–237.1 s (#21) | The red dashed segment lies exactly on the grey velocity axis and has no label; its meaning ("noise enters the velocity only") is not clear | Shift it 0.15 right of the axis and add "noise: velocity only" |
| L7 | 481.2 s | 1.4 s unplanned silence between the two recap key blocks #45 and #46 (lesson learned: merge them) | Merge #45 and #46 into one `say` block |
| L8 | 212.3 s (#19) | 1.3 s pause inside #19 after "...one for the bearing." (sentence gap of this take) | optional: re-take, or join the first two sentences |
| L9 | 397.6 s (#38) | Minor: the yellow cloud-mean dot on the banana (0.12 units left of the ellipse centre) overlaps the blue ellipse outline; the histogram carries the message | optional |

No clipped or tiny text found; all text is inside the content area; citations stay in the bottom band. Visuals match the narration elsewhere (cloud tilt #22, jump arrow #31, banana #37, NEES dots #40, recap thumbnails). Optional: #31–#32 label the white point "measurement" while the narration and the text say "the truth" (the measurement is noise-free, so they coincide); "measurement (truth)" would remove the doubt.

## Listen check

faster-whisper small.en on every block cut from the mp4 (scratchpad v_m06L1/chk/asr.log), plus word timestamps for the extra items (asr2.py). Every technical term was heard correctly: Gemini, Apollo, Shuttle, EKF, NEES, chi-square, Jacobians, Taylor series, Joseph form, positive definiteness, square root filters, counterclockwise, theta, arc tangent, D1, D2, central differencing, trajectories, pi, banana, linearization, quaternion kinematics, normalization, unscented transform.

- "sits at s" (#17, 183.5 s): with the full block as context Whisper writes "S" (p = 0.53); the clip 182.7–184.6 s alone is heard "sits at SaaS" (p = 0.62). The writer's report is confirmed: the lone letter is unclear. Reword as in the table ("A sensor sits at a fixed point, and a target moves in the plane."). No respelling needed.
- "Crassidis" is spoken three times (#2 at 19.0 s, #12 at 138.0 s, #42 at 453.0 s): heard "Crassides", "Crassidy", "Crassides". The stress and the syllables are right; the vowel of the last syllable is slightly open. Acceptable (same result as in m06.L2); a respelling is low priority.

No new PHONON_RESPELL entry needed.

## Examiner rule (drills g_range_row, g_bearing_row, g_scalar_update, g_bearing_innovation, g_polar_mean_bias, g_polar_y_std, g_cv_q; derivations D1, D2)

No spoiler found. Not shown or spoken: any row of the range/bearing Jacobian, its formula, its numbers or which row lies along the line of sight (D1, g_range_row, g_bearing_row; only "one along, one across, which is which? D1", as in the lesson); any element of the CV Q (D2, g_cv_q; the integral form is the lesson's, the cloud and ellipse carry no numbers; the visible tilt gives only the sign of the cross term); a wrapped bearing innovation in degrees (g_bearing_innovation; only "almost minus two pi", as in the lesson); the polar-to-Cartesian bias or any banana standard deviation as a number or formula (g_polar_mean_bias, g_polar_y_std; histogram without ticks, "second order" names no formula and its second-order value would not pass the drill tolerance); a scalar update with numbers (g_scalar_update); numeric NEES bounds (the 99 % band for n = 2, N = 300 is drawn without numbers and is not a drill case).

## Claims table

Rows 1–30 plus 9a and 29a (32 rows) cover the 23 cited blocks and the computed uncited blocks. Row 1 has the correct "Gemini/Apollo-era" wording: fix the lecture (#1), not the row. Row 7: add "the gain K also contains H" with #10. Row 29 / #41: add "along the line of sight" to the key. Row 20: optional note that a NumPy docstring is not in the policy's source list. "Computed on screen": the best central step is 1.8 mm on the 57-step grid only (2.8 mm on a 401-step grid); "about 2 mm" is fair, "a few millimeters" would be robust.

## Lesson corrections

1. Lesson "From KF to EKF": "Only the **covariance** uses the Jacobians" is stronger than M&C p. 467 (the EKF "uses the same linear correction as the linear Kalman filter"; K = P⁻HᵀS⁻¹, Eq. 12.126). Replace with "The **covariance** and the **gain** use the Jacobians." Check-yourself question 1 depends on this.

## Optional points

- #5: narration "test it with NEES" vs screen "test consistency with NEES".
- #12: M&C p. 465 call the short form (12.127) "the preferred form"; the opening imperative is the course rule.
- #28: NumPy docstring as a source (policy list).
- #31–#32: "measurement" label vs "the truth" in narration.
- #38: "It first appears at second order."
- #42: "a direct linearization" instead of "a straight linearization".
