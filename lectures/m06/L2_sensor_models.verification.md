# Verification v1: m06.L2 "Sensor models and Allan variance"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m06/L2_sensor_models.py (47 `say` blocks; 33 cited, 14 uncited). Render checked: scratchpad `lectures_v4/m06/L2.mp4` + `.json` (491.2 s, rendered after the last edit of the .py).
Claims table lectures/m06/L2_sensor_models.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 125, 128, 135, 136, 143, 144, 145, 146, 147, 184, 239, 242, 261, 467, 469; Wheeler et al. 2022 (arXiv:2202.09360) pp. 1, 2, 3, 4; Malkin 2016 (arXiv:1607.04712) pp. 5, 6; Solà 2017 (arXiv:1711.02508) p. 55; De Silva & Mann 2016 (arXiv:1611.10346) PDF p. 3; NFBP (NASA/TP-2018-219822) p. 2 (PDF p. 20). Text layer: M&C pp. 139, 140, 141, 260; De Silva & Mann PDF p. 10; NFBP §6.6.3 (Eq. 6.23); Malkin and Wheeler full text (searched for "overlap", "gyro", "flicker", "specific force").
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m06L2/chk/chk.py: the same random draws regenerated from the lecture's seeds, but an own overlapping Allan deviation from cluster means (not the lecture's second-difference code); own 3-2-1 DCM; own β_RMS by formula and by a 2001×2001 grid; M&C's p.128 example values re-derived to fix the meaning of β_max).
Conventions: the lecture uses the lesson's: ω̃ = ω + β + η_v, β̇ = η_u (M&C Eq. 4.31 with M&C's measured ω written ω̃), E[η(t)η(s)] = σ²δ(t − s) (Eq. 4.32), τ = mΔt, σ²(τ) = ½E[(ȳ_(k+m) − ȳ_k)²] (Malkin Eq. 6 in index form), f_B = A_BN(a_N − g_N) with N = NED, B = FRD, g_N = [0, 0, +g] (Solà Eq. 231 with R_tᵀ = A_BN), q_meas = δq(δθ) ⊗ q_true (δq on the left = body frame, M&C Eq. 6.11, 6.21). Same as lessons/m06/L2_sensor_models.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module six, lesson two. Picture a ten hour flight across an ocean" | CONFIRMED | Wheeler p.1 (image): for many trans-oceanic routes the FAA requires the INS to meet RNP 10, a 95 %-confidence interval below 10 nmi; a 10-h flight → 1 nmi/h (computed 10/10). GNSS-denied scenario on p.1 | none |
| 2 | "Without outside fixes, the gyro errors set this limit" | CONFIRMED | Wheeler pp.1–2: absent external measurements, Schuler tuning bounds accelerometer but not gyro errors, "hence the gyroscope errors set the limit" for long-term INS performance; p.2: the literature calls a gyro navigation grade if its bias drift is below 0.01 deg/h ("by a common rule" is fair) | none |
| 3 | "This is Module six, lesson two. Lesson one gave you the extended Kalman filter" | OK-uncited | course map; m06.L4 = "Multiplicative EKF for attitude" (gyro propagation + vector updates, gnclab/content/m06.py) | none |
| 4 | "First, a short look back. The mean rides the curve" | CONFIRMED | p.467 Table 12.3 (x̂ through f, P through F = ∂f/∂x); p.467: EKF assumes the true state is "sufficiently close" to the estimate. "Wrap every angle innovation" = lessons/m06/L1_ekf.md "Angles need wrapping" (not on p.467; fine as a recap of the lesson rule). Thumbnails match | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives | none (optional: "a bias and two random walks" counts the bias twice, since the wandering bias is the rate random walk; "with angle random walk and a wandering bias" is exact) |
| 6 | "Here is the plan. Six short ideas, then a recap" | OK-uncited | agenda: 6 chapters + Recap | none |
| 7 | "Put a gyro on a table. The true rate is zero, but the output is not" | WRONG (sentence 2) | A gyro senses rotation relative to inertial space (M&C p.141: Sagnac effect for a path "rotating with respect to inertial space"); a table turns with the Earth, 7.292115 × 10⁻⁵ rad/s (M&C p.139) = 15.04 deg/h (computed), which Solà p.55 fn. 23 (the page this lecture cites in ch. 5) calls directly measurable with high-end IMUs. That is 1500 × the 0.01 deg/h navigation-grade drift shown in the intro, and 73 µrad/s against the simulated bias of 4 µrad/s. Rest of block: p.143 Eq. (4.31a/b) "widely used" model, p.144 Eq. (4.32): CONFIRMED; screen ω̃ = ω + β + η_v, β̇ = η_u correct | "Picture a gyro that does not turn at all, not even with the Earth. The true rate is zero, but the output is not." (Allan analysis is unaffected: a constant rate cancels in the cluster differences; no other change needed.) |
| 8 | "Each noise has a name. Sigma v sets the angle random walk" | CONFIRMED | Wheeler p.4: ordinate at τ = 1 s gives the "ARW N"; p.3: each drift contribution "is a rate random walk process"; M&C p.261 (Example 6.2, p.260): σ_u in rad/s^(3/2), σ_v in rad/s^(1/2). N = σ_v, K = σ_u: lesson table | none |
| 9 | "Before I show it. Integrate the noise into an angle" | OK-uncited | question | none |
| 10 | "Let's simulate two thousand gyros at rest, with white noise only" | CONFIRMED | Wheeler p.4 Eq. (7): angle variance N²t → spread ∝ √t. Computed: std(400 s)/std(100 s) = 2.007 → "× 2.0"; std(400 s)/(σ_v√400) = 0.998; envelope ±σ_v√t correct; tick labels t, 4t at 100 s and 400 s | none |
| 11 | "White rate noise becomes a random walk in angle" (key) | CONFIRMED | Wheeler p.4 Eq. (7) and the name ARW (p.4) | none |
| 12 | "Here is a trap. Sigma v squared multiplies a Dirac delta" | CONFIRMED | M&C p.144 Eqs. (4.32a), (4.33) Dirac delta; NFBP p.2 Eq. (1.5): Q is the power spectral density; M&C p.144 Eqs. (4.35)–(4.36): divide by Δt, integrate over the interval, "approximating" → "roughly the average". Screen E[η_v(t)η_v(s)] = σ_v²δ(t − s) correct | none |
| 13 | "That raises two questions. How large is the spread of this average?" | OK-uncited | questions (lesson) | none |
| 14 | "One spread scales like one over the square root of delta t" | CONFIRMED | M&C p.145 Eq. (4.39)/(4.40): bias-step std σ_u Δt^(1/2); p.146–147 Eqs. (4.50), (4.52)–(4.53): white term std (σ_v²/Δt + …)^(1/2). "Spread" = standard deviation, so the lecture is exact (the lesson is not, see Lesson corrections). Sample-rate dependence: direct consequence | none (optional: the two "one ∝" lines are stacked in the same order as std(average)/std(bias step), which matches the answer; swap the two lines so the layout gives no hint) |
| 15 | "Then read the gyro section of Markley and Crassidis" | CONFIRMED | M&C p.147 Eqs. (4.53)–(4.54): mean of two bias values plus a (1/12)σ_u²Δt term; lesson: workspace uses the simpler docstring form | none |
| 16 | "How do you measure sigma v and sigma u? Leave the gyro at rest" | CONFIRMED | Wheeler p.3: record the output over an extended period T (hours or days) in the absence of rotation. Computed: 21 600 samples at 1 Hz | none |
| 17 | "Cut the record into clusters of m samples" | CONFIRMED | Malkin p.5 Eq. (6): AVAR = ½⟨(ȳ_i − ȳ_(i+1))²⟩, ȳ_i averages over the interval τ. Screen τ = mΔt and ½E[(ȳ_(k+m) − ȳ_k)²] (lesson form) correct; 5 cluster means of 8 samples recomputed | none (see layout L2) |
| 18 | "In plain words, it asks how much the average changes" | CONFIRMED | Wheeler p.3: expectation of the difference between the means over two consecutive intervals τ, plotted as a function of τ; Allan deviation = root of the Allan variance | none |
| 19 | "The overlapping estimator starts a cluster at every sample" | CONFIRMED | Wheeler p.3 Eq. (4): average over every start time t₀ ∈ [0, T − 2τ]. The name "overlapping estimator" is the lesson's (no source uses it; Malkin and Wheeler searched) | none |
| 20 | "Here is a question for you. Six hours of data, clusters of one hour" | OK-uncited | question | none |
| 21 | "Let's count. Back to back clusters give only five differences" | OK-uncited | computed: N = 21 600, m = 3600: N/m − 1 = 5; own overlapping code gives 14 401 = N − 2m + 1 differences | none |
| 22 | "The Allan variance compares neighboring cluster means" (key) | CONFIRMED | Malkin p.5 Eq. (6); Wheeler p.3 Eq. (4) | none |
| 23 | "Let's compute the Allan deviation of our six hour record" | OK-uncited | computed: 32 cluster sizes 1…5400 s (np.unique of 34 log-spaced values; 14 shown first, τ ≤ 60 s) | none |
| 24 | "On the left, white noise dominates. The curve falls with a slope of minus one half" | CONFIRMED | Wheeler p.4: σ_N(τ) = Nτ^(−1/2), slope −1/2; ordinate at τ = 1 s gives ARW N; Malkin p.5: white noise µ = −1 for σ² (−1/2 for σ). Computed: σ(1 s) = 1.006 µrad/s → "1.01", σ_v = "1.00"; fitted slope τ ≤ 20 s = −0.495; dashed line through (1 s, σ_v) correct | none |
| 25 | "Before I show it. At long tau, does the curve keep falling?" | OK-uncited | question | none |
| 26 | "No. It turns, and rises with a slope of plus one half" | CONFIRMED | Wheeler p.4: drift line rises with slope +1/2 after a minimum (Wheeler's drift is a first-order Markov process that rolls off again for τ > T_c; the narration speaks of "our curve", a pure random walk: fine). Computed: minimum at τ = 84 s, slope τ ≥ 1500 s = +0.505, end/min = 7.5. Triangle slope +1/2 in equal decades; not anchored to K. K = σ_u and D4: lesson | none |
| 27 | "Malkin's review adds a third type, flicker noise" | CONFIRMED | Malkin p.5: flicker noise µ = 0; p.6 Fig. 4: white → flicker (flat) → random walk, the same order as the sketch (σ² slopes; the lecture halves them for σ, captioned "sketch") | none |
| 28 | "These numbers are only a starting point for your filter" | UNSUPPORTED (sentence 1) | M&C p.469: proper process and measurement covariances "may not be straightforward to choose"; tuning adjusts the process noise, "most often using actual measured observations": sentence 2 CONFIRMED. No source read says the Allan values are "only a starting point" (screen chip "starting values" says the same) | "These numbers go into your filter. In practice, filters are then tuned, most often with real measured data." Chip "starting values" → "filter noise" |
| 29 | "Time for a quick check. A curve rises with a slope of plus one half" | OK-uncited | question | none |
| 30 | "The wandering bias, the rate random walk" (key) | CONFIRMED | Wheeler p.4 (+1/2 drift, −1/2 noise); colouring: τ ≥ 84 s yellow, τ ≤ 20 s blue (computed) | none |
| 31 | "An accelerometer does not measure acceleration. It measures specific force" | CONFIRMED | Solà p.55 Eq. (231): a_m = R_tᵀ(a_t − g_t) + bias + noise, in body frame; with R_tᵀ = A_BN the screen formula is correct | none (optional: the term "specific force" is in none of the cited sources; NFBP §6.6.3, Eq. 6.23 calls the accelerometer quantity "non-gravitational acceleration") |
| 32 | "Take a drone. N points north, east and down" | CONFIRMED | Eq. (231) with lesson frames; computed f_B = [0, 0, −9.81] for a level drone at rest, g_N = [0, 0, 9.81]; the up arrow f matches −g on the FRD third axis | none |
| 33 | "Before I show it. Yaw the drone by a quarter turn" | OK-uncited | question | none |
| 34 | "Nothing. Let's compute it. The reading stays exactly the same" | WRONG (screen only) | Claim CONFIRMED: M&C p.184 (image): each unit vector "contains only two independent scalar pieces of attitude information"; f_B for yaw 0°, ±90°, 37° all [0, 0, −9.81] (own DCM). But the top view ("seen from above", "g: into the screen") turns the nose from right to up, counter-clockwise; seen from above, a positive yaw about the down axis is clockwise. The picture shows yaw −90° under the label "yaw 90°" | `Rotate(top, angle=-PI / 2, ...)` (clockwise), or label the column "yaw −90°" |
| 35 | "Gravity fixes roll and pitch, but not yaw" (key) | CONFIRMED | p.184 (two pieces per vector) + the computed yaw invariance; lesson | none |
| 36 | "When the drone accelerates, the reading is no longer pure gravity" | CONFIRMED | Eq. (231); De Silva & Mann PDF p.3 (image): for low-cost attitude estimation the platform's inertial accelerations are absorbed in the accelerometer noise term. Computed ‖a − g‖ = 10.258 → 10.26 m/s² for a = 3 m/s² north. "In this course you check ‖f‖ ≈ g": lesson design rule | none |
| 37 | "For yaw, add a magnetometer" | CONFIRMED | M&C p.136: ambient field plus local fields from ferromagnetic materials or current loops (electric motors); known local fields can be compensated; p.135–136: needs a well-modelled field. De Silva & Mann PDF p.3: indoors the magnetometer gets less confidence. "For yaw": De Silva & Mann PDF p.10 (magnetometer forced to "primarily affect the yaw estimate"; hard-iron distortion calibrated before the experiments), not at the cited p.3 | none (optional: add "De Silva & Mann 2016, PDF p. 10" to the citation) |
| 38 | "A star tracker is a digital camera. It matches the stars it sees with a catalog" | UNSUPPORTED (general claim) | M&C p.125: "basically a digital camera"; "many of which" autonomously match tracked stars with an internal catalog and compute the attitude; p.242: "Many modern-day devices, such as star trackers, provide quaternion-out capabilities". The lecture (and the screen "output: the full attitude, a quaternion") states it for every star tracker | "A star tracker is basically a digital camera. Many modern trackers match the stars they see with a catalog, and give the full attitude, as a quaternion." Screen: "often: the full attitude, as a quaternion" |
| 39 | "Model its error as a small rotation, delta theta, on the left" | CONFIRMED | M&C p.239 Eq. (6.11) and "δq on the left … attitude error vector is defined in the body reference frame"; p.242 Eq. (6.21) quaternion-out measurement. Screen q_meas = δq(δθ) ⊗ q_true (lesson form) correct; "the tracker's own axes" assumes B = tracker frame, as the lesson does | none |
| 40 | "Before I show it. About which axis is the tracker worst?" | OK-uncited | question | none |
| 41 | "About its boresight, the camera's line of sight" | CONFIRMED | M&C p.125: larger errors for rotation about the boresight; z axis = optical axis = boresight; p.128: roll needs separation between stars "to provide a lever arm". Tilt/roll motion = description of the animation | none |
| 42 | "So roll is worse, by one over the RMS star distance from the boresight" | CONFIRMED | M&C p.128 Eqs. (4.6)–(4.8) (image): roll accuracy reduced relative to cross-axis by the RMS star distance (rad); β_RMS = 2β_max/√6. β_max is the half width (M&C's 20°/8° examples give 3.14/1.26 arcsec and 22.07 arcsec with it, computed). 10° × 10°: β_RMS = 4.082° (grid 4.085°) → "4.1°", ratio (4.8)/(4.6) = 1/β_RMS = 14.03 → "14" | none (optional: show "β_max = 5°" under "10° × 10° field of view") |
| 43 | "So give the tracker a diagonal covariance in body axes" (key) | CONFIRMED | p.239 (body frame), p.125/p.128 (boresight worst); lesson δθ ~ N(0, diag(σ1², σ2², σ3²)); axis 3 = boresight (p.125) | none |
| 44 | "Here are the six ideas again, one picture each" | OK-uncited | transition | none |
| 45 | "A gyro adds a wandering bias and white noise" (recap, key) | CONFIRMED | repeats #7, #11, #12 (pp.143–144, Wheeler Eq. 7); thumbnails match | none (optional: "each sample is roughly an average", as in #12) |
| 46 | "The Allan plot sorts the noises by slope" (recap, key) | CONFIRMED | repeats #24, #26, #35, #41; thumbnails (V-shaped curve "−½: N, +½: K", drone + ⊗ "gravity: not yaw", FOV with roll arc) match | none |
| 47 | "Next, open the lesson notebook. Answer the two scaling questions first" | OK-uncited | instruction; six functions, `gnclab check m06.L2`, D3, D4 match the lesson | none |

## Counts (47 blocks)

- CONFIRMED: 29 (1, 2, 4, 8, 10, 11, 12, 14, 15, 16, 17, 18, 19, 22, 24, 26, 27, 30, 31, 32, 35, 36, 37, 39, 41, 42, 43, 45, 46)
- WRONG: 2 (#7 "The true rate is zero" for a gyro on a table; #34 picture turns yaw −90° under "yaw 90°")
- UNSUPPORTED: 2 (#28 "only a starting point" / chip "starting values"; #38 every star tracker matches a catalog and outputs a quaternion)
- OK-uncited: 14 (3, 5, 6, 9, 13, 20, 21, 23, 25, 29, 33, 40, 44, 47)

Total 29 + 2 + 2 + 14 = 47.

## On-screen formulas and numbers

All correct: RNP 10 "error < 10 nautical miles (95 %)", "1 nautical mile per hour"; "drift < 0.01 deg/h"; ω̃ = ω + β + η_v, β̇ = η_u (Eq. 4.31); units rad/s^(1/2), rad/s^(3/2) (p.261); ±σ_v√t and "4× longer: spread × 2.0" (2.007); E[η_v(t)η_v(s)] = σ_v²δ(t − s) (Eq. 4.32a); τ = mΔt; σ²(τ) = ½E[(ȳ_(k+m) − ȳ_k)²] (Malkin Eq. 6); N/m − 1 = 5, N − 2m + 1 = 14 401; log-log axes, 32 dots, σ(1 s) = 1.01 µrad/s, N = σ_v = 1.00 µrad/s^(1/2), slopes −1/2 and +1/2; sketch slopes −1/2, 0, +1/2; f_B = A_BN(a_N − g_N) (Solà Eq. 231); g_N = [0, 0, 9.81], f_B = [0, 0, −9.81] at yaw 0° and 90°; |f| = 10.26 m/s², g = 9.81 m/s²; m_B = A_BN m_N + b_hi + noise (lesson); q_meas = δq(δθ) ⊗ q_true (Eq. 6.11/6.21 form); β_RMS = 2β_max/√6 ≈ 4.1° (Eq. 4.7), Δθ_roll/Δθ_cross = 1/β_RMS ≈ 14 ((4.8)/(4.6)); P_δθ = diag(σ1², σ2², σ3²), σ3 boresight. Only issues: the yaw direction (#34) and the chip/caption wording in #28, #38.

## Layout and frame review

Frames at the end of all 47 blocks (contact sheets), 1 frame/s over the plane (1–17 s), the fan (113–126 s), the clusters (190–202 s), the sliding pair (216–221 s), the yaw turn (352–362 s) and the star tilt/roll (421–434 s), and full 1920×1080 frames at 126.5, 202.3, 319.7, 404.3 and 433.9 s.

| # | time | finding | required change |
|---|---|---|---|
| L1 | 113–134 s (#10–#11) | The time-axis label "t" touches the right white double arrow (at 4t) and sits on the axis tip; the label ±σ_v√t lies on top of the runs; one run crosses "4× longer: spread × 2.0". At ~125 s "error ∝ t ?" and the result line cross-fade at the same spot (both legible for about 1 s, overlapped) | Stop the runs and the 4t arrow 0.4 units before the axis tip (or move "t" below the axis end); put ±σ_v√t above the runs' maximum; fade out the question before the result fades in |
| L2 | 190–216 s (#17–#18) | The four red difference arrows between cluster means are almost invisible: two are shorter than their stroke width, all sit on the dashed separators. The narration "difference between neighboring means" has no visible object | Pick an excerpt (K0) whose four mean differences are each ≥ 0.6 µrad/s, or draw the differences as offset double arrows beside the boundaries at 3× scale |
| L3 | 352–362 s (#34) | Yaw turn is counter-clockwise seen from above (= −90°), label "yaw 90°" (see table) | as #34 |
| L4 | 397–404 s (#38) | "boresight" label nearly touches the lens corner (≈ 15 px) and a star nearly touches its end | Shift the label 0.3 right and the star at (−1.1, 1.2) up |
| L5 | 416–449 s (#40–#42) | The centre star (0.15, 0.1) touches the yellow boresight cross | Move it to about (0.25, 0.2) (it still "barely moves") |
| L6 | 469.4 s | 1.4 s unplanned silence between the two recap key blocks #45 and #46 (lesson learned: merge them) | Merge #45 and #46 into one `say` block |
| L7 | 57–72 s (#5) | Goal continuation lines lose their leading spaces, so "and two random walks" etc. align with the numbered items | Indent with `.shift(0.45 * RIGHT)` instead of spaces |
| L8 | 247–320 s | Minor: the τ = 1 s dot sits on the y axis; "slope −1/2" and "slope +1/2" (#26) stand side by side on one line and read as one phrase | optional |

No clipped or tiny text found; all text is inside the content area; citations stay in the bottom band. Visuals match the narration elsewhere.

## Listen check

faster-whisper small.en on every block cut from the mp4 (scratchpad v_m06L2/chk/asr.json). Every technical term was heard correctly: FAA, nautical miles, sigma v/u, eta v/u, beta, tau, delta t, Dirac delta, angle/rate random walk, Markley and Crassidis ("Crassides", spelling), Malkin, overlapping estimator, log-log, D four ("d4"), flicker, specific force, accelerometer, magnetometer, star tracker, boresight ("bore sight"), quaternion, delta theta, RMS, diagonal covariance. Only ambiguity: #14 "One spread scales" transcribed "One spreads scales" (sibilant run; not a term; reword to "The first spread scales…" if it is audible). No new PHONON_RESPELL entry needed. The take warnings in the JSON are recogniser spellings: "Allan" → "Allen" (7 blocks), numbers written as digits ("two thousand", "fourteen thousand four hundred and one").

## Examiner rule (drills g_arw_convert, g_sample_std, g_angle_rw, g_allan_white_read, g_allan_rrw_read, g_accel_reading, g_accel_tilt; derivations D3, D4)

No spoiler found. Not shown or spoken: the per-sample std σ_v/√Δt or the bias step σ_u√Δt (only "one ∝ 1/√Δt, one ∝ √Δt, which is which?", as in the lesson; Δt = 1 s in all code); any ARW unit conversion; any reading at τ ≠ 1 s; σ²(τ) for white noise or a random walk (D3, D4) as a formula; K's reading point (the +1/2 triangle is not anchored; σ_u never shown); any tilted accelerometer reading or roll/pitch from f_B. The dashed −1/2 line through (1 s, σ_v) and "spread ∝ σ_v√t" are at the lesson's level (lesson table, lesson "See it" plot `sv / np.sqrt(taus)`, lesson "σ_v√t"). Optional: the stacking order in #14 (see table).

## Claims table

Consistent in count with the lecture (35 rows: 33 cited blocks; rows 9 and 16 are uncited blocks). Fix with the lecture: row 4 needs the "does not turn, not even with the Earth" wording (#7); row 21 "starting point" (#28); row 29 "many modern trackers" (#38). "Computed on screen": "34 cluster sizes" is 32 after np.unique (the plot shows 32 dots). Row 28: add De Silva & Mann PDF p.10 (yaw, hard iron).

## Lesson corrections

The writer's four lesson-vs-source remarks, checked against the page images:

1. **Variance vs standard deviation: confirmed, lesson wrong.** M&C p.145 Eq. (4.39): bias-step variance σ_u²Δt; p.146 Eq. (4.50): white-noise part of the sample variance σ_v²/Δt; so the variances scale with Δt and 1/Δt, the standard deviations with √Δt and 1/√Δt. Lesson "From continuous to discrete", replace "One scales with $1/\sqrt{\Delta t}$, the other with $\sqrt{\Delta t}$." with "One **standard deviation** scales with $1/\sqrt{\Delta t}$, the other with $\sqrt{\Delta t}$." (keeps the question open).
2. **Malkin is not about gyros: confirmed.** Malkin 2016 reviews AVAR for astrometric and geodetic time series; the word "gyro" does not occur; p.5 Eq. (7) and p.6 Fig. 4 classify flicker noise by µ = 0. "Bias instability" is in no source read (Wheeler p.4 only says the first minimum "is often used as a measure of the drift"). Lesson "The gyro model", replace "Real gyros also show a flat part in the Allan plot (see below). It comes from flicker noise (Malkin 2016, §2), and gyro specifications call its level **bias instability**." with "Many noise processes also show a flat part in the Allan plot: flicker noise, with slope 0 (Malkin 2016, §2, Eq. 7, Fig. 4; Malkin's review covers astrometry and geodesy, not gyros)." In the slope table write "Flicker noise" without "("bias instability")", and in "Go deeper" drop "bias instability" unless a source for the term is added.
3. **Wheeler's drift is a first-order Markov process: confirmed.** Wheeler p.3: each drift contribution is "modeled herein as a first-order Markov process" (Eq. 3, time constant T_c); p.4: the Allan deviation rises with +1/2 and "rolls off again with a slope of −1/2" for τ beyond T_c. Lesson "Allan variance", add after the table: "Wheeler et al. model the drift as a first-order Markov process with time constant T_c. Its +1/2 slope holds for τ well below T_c; the pure random walk of this lesson is the limit of a very long T_c." In "Go deeper", "Allan plot of white noise and rate random walk" → "Allan plot of white noise and a first-order Markov drift".
4. **M&C p.184 does not state the single-vector case: confirmed.** p.184 says each unit vector carries "only two independent scalar pieces of attitude information" and that parallel or antiparallel pairs leave a rotation about the pair undetermined. Lesson "Vector sensors", replace "One vector leaves the rotation about itself free (M&C §5.1, p. 184)" with "Each unit vector carries only two independent pieces of attitude information (M&C §5.1, p. 184), so one vector leaves the rotation about itself free".

Further lesson points found in this check:

5. Lesson "Star tracker": "A star tracker gives a full attitude quaternion." M&C p.242 says "Many modern-day devices, such as star trackers, provide quaternion-out capabilities" and p.125 "many of which" match a catalog. Replace with "Many modern star trackers give a full attitude quaternion (M&C p. 242)."
6. Lesson "hard iron" has a source after all: De Silva & Mann 2016, PDF p.10 (hard-iron distortion of the compass identified and calibrated before the experiments). Optional: cite it next to b_hi.
7. Lesson "specific force": the term is in none of the cited sources (NFBP §6.6.3, Eq. 6.23: "non-gravitational acceleration"). Optional: cite NFBP §6.6.3 or a source that uses the term.

## Optional points

- #5: "a bias and two random walks" counts the bias twice.
- #14: swap the stacking order of the two "one ∝" lines.
- #31: source for the term "specific force".
- #37: add De Silva & Mann PDF p.10 to the citation.
- #42: show β_max = 5°.
- #45: "roughly an average", as in #12.

## Source audit fixes (2026-12-15)

- Magnetometer block (sources row 28): "Compensate that offset first." treated
  all local fields as an offset. Now: "This course models their constant part
  as an offset. Compensate it first." (M&C §4.5, p. 136, page text read: local
  fields from ferromagnetic materials and current loops, compensated if
  known; agrees with the fixed lesson m06 L2). Label under b_hi: "the
  vehicle's own field" → "vehicle's field: constant part" (width 6.0, right
  edge x ≈ 5.1 < 6.6; the existing assert still holds). The block has five
  sentences now; the label and the b_hi highlight move to sentence 3, the
  two notes to sentences 4 and 5. Check the frame of this block.

