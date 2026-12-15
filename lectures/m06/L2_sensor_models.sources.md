# m06.L2 — Sensor models and Allan variance: claims table

Lecture source: `lectures/m06/L2_sensor_models.py` (six ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures, M04 L1 and M06 L1).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. **Wheeler et al. 2022** = J. M.
Wheeler, J. N. Chamoun, V. Dangui, M. J. F. Digonnet, "Analytic Method for
Estimating Aircraft Fix Displacement from Gyroscope's Allan-Deviation
Parameters", arXiv:2202.09360 (pages = PDF pages 1–8). **Malkin 2016** = Z.
Malkin, "Application of the Allan Variance to Time Series Analysis in Astrometry
and Geodesy: A Review", arXiv:1607.04712 (printed pages). **Solà 2017** = J.
Solà, "Quaternion kinematics for the error-state Kalman filter",
arXiv:1711.02508 v1 (printed pages). **De Silva & Mann 2016** = O. De Silva,
G. K. I. Mann, "The Right Invariant Nonlinear Complementary Filter for Low Cost
Attitude and Heading Estimation of Platforms", arXiv:1611.10346 v2 (PDF pages).
**NFBP** = NASA navigation filter best practices, NASA/TP-2018-219822 (printed
pages). All open sources were downloaded to the scratchpad `src/open/`.

"Page image" means that I read the passage or equation from a rendered image of
the page, not from the text layer. Page images read in this session: M&C pp.
125, 128, 136, 143, 144, 184, 239, 242, 261; Wheeler et al. pp. 1, 2, 3, 4;
Malkin p. 5; Solà p. 55; De Silva & Mann pp. 2, 3; NFBP p. 2. Text layer read:
M&C pp. 125, 128, 135–136, 143–147, 184, 239, 242, 261, 467, 469; Wheeler et
al. pp. 1–5; Malkin pp. 1–6; Solà pp. 54–55; De Silva & Mann pp. 2–3; NFBP
pp. 2, 43–44.

**Notation (lesson versus sources).** The lecture follows the lesson: measured
rate ω̃ (M&C write ω for the measured and ω^true for the true rate), bias β,
white noises η_v, η_u with spectral densities σ_v², σ_u² (M&C Eqs. 4.31–4.32).
Wheeler et al. write N for the white-noise amplitude and K for the drift
amplitude; the lesson's table sets N = σ_v and K = σ_u, and the lecture says so.
Malkin's slopes µ are slopes of the Allan *variance* (white −1, flicker 0,
random walk +1); the lecture shows slopes of the Allan *deviation* (−1/2, 0,
+1/2), as Wheeler et al. do (σ_N ∝ τ^(−1/2), slope +1/2 for the drift).
Solà's R_t is the active body-to-world matrix, so R_tᵀ = A_BN (sources/m06.md).
De Silva & Mann write y_a = −R_qᵀ g_e + ν_a (their g_e is the gravity reference);
the lecture uses Solà's form with the lesson's frames (N = NED, B = FRD,
g_N = [0, 0, +g]).

**Examiner rule.** The lecture never says or shows how the white-noise sample
or the bias step scales with Δt (the lesson's open question before
`simulate_gyro`; drills g_sample_std, g_arw_convert). It states only, as the
lesson does, that one spread scales with 1/√Δt and the other with √Δt, asks
"which is which?", and points to M&C §4.7.1 for after the learner has answered.
The simulated gyro samples once per second, so no Δt factor appears in the code.
It shows no Allan-variance formula for white noise or a random walk (D3, D4):
only the slopes, N read at τ = 1 s (the lesson's table), and "where to read K →
D4"; no +1/2 line is anchored to K and σ_u is never shown as a number. No ARW
unit conversion and no angle error in degrees (drills g_angle_rw,
g_arw_convert): the √t growth is shown as a ratio of simulated spreads. No
reading at another τ (drills g_allan_white_read, g_allan_rrw_read). No
accelerometer reading of a tilted drone and no roll/pitch formula (drills
g_accel_reading, g_accel_tilt): only the level case of the lesson and a pure
yaw. It does not answer the "Check yourself" questions (doubled sample rate; why
two-sensor filters miss yaw is the lesson's own text; why the overlapping
estimator is preferred is not stated — only the two counts of the lesson are
computed) or the notebook question on where the curve leaves the −1/2 line.
Inside the file the Allan deviation is computed from second differences of the
integrated angle (checked against the cluster-mean difference at sample
points), not with the lesson's cluster-mean recipe.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Picture a 10-h flight over an ocean without satellite navigation; on many trans-oceanic routes the FAA requires RNP 10: a 95 % confidence interval below 10 nmi for the position error; for a 10-h flight this is 1 nmi/h. | Wheeler et al. 2022, §I, p. 1 | page image |
| 2 | Without external fixes (GNSS-denied), the gyroscope errors set the limit for the long-term INS performance; the literature states that a gyro is navigation grade if its bias drift is below 0.01 deg/h ("by a common rule"). | Wheeler et al. 2022, §I, pp. 1–2 | page images |
| 3 | Recap of L1: in the EKF the mean goes through the nonlinear functions and the covariance through the Jacobians ("mean rides the curve, covariance the tangent"); the EKF assumes the true state is sufficiently close to the estimate ("the tangent works only close to the estimate"). "Wrap every angle innovation" is the lesson-one rule (instruction). | M&C §12.3.7.2, p. 467, Table 12.3 | text; lesson m06 L1 |
| 4 | A widely used rate-gyro model (ref. [20] = Farrenkopf 1978): ω = ω^true + β^true + η_v, β̇^true = η_u, independent zero-mean Gaussian white noises with E{η η^T} = σ² δ(t − τ) I. A gyro senses rotation relative to inertial space, so a gyro on a table turns with the Earth (M&C p. 141; Earth rate p. 139); the lecture says "a gyro that does not turn at all, not even with the Earth", so the true rate is zero (picture: simulated, "no rotation"). | M&C §4.7, p. 141; §4.7.1, p. 143, Eq. (4.31); p. 144, Eq. (4.32) | page images |
| 5 | Names: the white-noise amplitude gives the angle random walk (ARW N, read at τ = 1 s); each drift contribution is a rate random walk process; units σ_v rad/s^(1/2), σ_u rad/s^(3/2). | Wheeler et al. 2022, §II, pp. 3–4; M&C Example 6.2, p. 261 | page images |
| 6 | (Computed after the prediction) 2000 simulated gyros, white noise only: the angle spread grows like the square root of time (variance N² t); four times longer → spread × 2.0. | Wheeler et al. 2022, §III.A, p. 4, Eq. (7); computed | page image; numeric (asserted) |
| 7 | Key: white rate noise becomes a random walk in angle; its spread grows like σ_v √t. | Wheeler et al. 2022, Eq. (7) | page image |
| 8 | E[w(t) wᵀ(τ)] = Q δ(t − τ): Q is a power spectral density, the δ is the Dirac delta ("a density, not a variance"); a digital sample is (roughly) the rate averaged over Δt (M&C divide Eq. 4.31a by Δt and integrate over the interval). | NFBP §1.1.1, p. 2, Eq. (1.5); M&C §4.7.1, p. 144, Eqs. (4.32), (4.35) | page images |
| 9 | Two questions (spread of the average; bias step over one interval) — questions only. | lesson ("From continuous to discrete") | none (questions) |
| 10 | One standard deviation scales like √Δt, the other like 1/√Δt (the variances scale with Δt and 1/Δt: M&C Eqs. 4.39, 4.50); screen order does not follow the std(average)/std(bias step) order; a wrong scaling makes the simulated sensor change with the sample rate; answer before writing the simulator. | lesson; M&C §4.7.1, pp. 144–147 (the answers are there; the lecture does not give them) | text |
| 11 | M&C §4.7.1 derives the full discrete model, a little richer than the notebook's simple form (mean of two bias values, extra RRW term in the white-noise variance: lesson and workspace docstring). | M&C §4.7.1, pp. 146–147, Eqs. (4.53)–(4.54) | text |
| 12 | To measure the noises, record the gyro output over an extended period (hours or days) without rotation and compute the Allan variance. | Wheeler et al. 2022, §II, p. 3 | page image |
| 13 | Clusters of m samples, τ = m Δt; mean of each cluster; Allan variance = ½ ⟨(ȳ_i − ȳ_(i+1))²⟩ of neighboring means (screen in the lesson's form ½ E[(ȳ_(k+m) − ȳ_k)²]). | Malkin 2016, §2, p. 5, Eq. (6); lesson | page image |
| 14 | Plain words: how much the average changes from one block to the next; plotted as a function of τ; the Allan deviation is its root ("in the units of the rate": lesson). | Wheeler et al. 2022, §II, p. 3 | page image |
| 15 | The overlapping estimator uses every start index (Wheeler et al. integrate over every start time t0, Eq. 4). | Wheeler et al. 2022, §II, p. 3, Eq. (4) | page image |
| 16 | (Computed) 6 h at 1 Hz, clusters of 1 h: back to back N/m − 1 = 5 differences; every start N − 2m + 1 = 14 401 (formulas from the lesson; counts asserted against the array length). | computed | numeric |
| 17 | Key: the Allan variance compares neighboring cluster means; the overlapping estimator uses every start index. | Malkin 2016, Eq. (6); Wheeler et al. 2022, Eq. (4) | page images |
| 18 | White noise gives the line σ_N(τ) = N τ^(−1/2) (slope −1/2) at the left; the ordinate at τ = 1 s gives the ARW N (= σ_v, lesson). Malkin: white noise µ = −1 in log σ² = µ log τ. Computed: σ(1 s) = 1.01 µrad/s for σ_v = 1.00 µrad/s^(1/2). | Wheeler et al. 2022, §II, p. 4; Malkin 2016, §2, p. 5, Eq. (7) | page images; numeric (asserted) |
| 19 | The drift appears at longer τ and makes the curve reach a minimum, then rise with slope +1/2; it is the rate random walk (the wandering bias); its coefficient K = σ_u (lesson); where to read it: D4. | Wheeler et al. 2022, §II, p. 4; lesson table | page image |
| 20 | Malkin's review (astrometry and geodesy, not gyros) classifies a third type, flicker noise, with µ = 0 (flat Allan curve); the lesson's gyro model does not contain it (lesson). Screen: sketch with the three slopes, captioned "sketch". | Malkin 2016, §2, p. 5, Eq. (7), Fig. 4 (p. 6) | page image |
| 21 | The Allan numbers go into the filter's noise (lesson); the proper process and measurement covariances are not straightforward to choose; filters are then tuned, most often using actual measured observations. The earlier "only a starting point" is dropped (no source). | M&C §12.3.7.4, p. 469 | text |
| 22 | Quick-check answer: slope +1/2 = rate random walk (wandering bias); white noise falls with slope −1/2. | Wheeler et al. 2022, §II, p. 4 | page image |
| 23 | An accelerometer measures specific force: a_m = R_tᵀ(a_t − g_t) + bias + noise, in body frame; with R_tᵀ = A_BN: f_B = A_BN (a_N − g_N). | Solà 2017, §5.3.1, p. 55, Eq. (231) | page image |
| 24 | Drone: N = NED, B = FRD, g_N = [0, 0, +g]; at rest and level f_B = [0, 0, −g] (computed with g = 9.81, the course value); "the floor pushes up" (lesson). | Solà 2017, Eq. (231); lesson frames; computed | page image; numeric |
| 25 | (Computed) a quarter turn in yaw leaves f_B unchanged; each unit vector carries only two independent pieces of attitude information (three needed); the attitude about the vector is then free (p. 184: parallel vectors leave a rotation about them). | M&C §5.1, p. 184; computed | page image; numeric (asserted) |
| 26 | Key: gravity fixes roll and pitch, but not yaw. | M&C §5.1, p. 184 | page image |
| 27 | For low-cost attitude estimation, the platform's inertial accelerations are absorbed in the accelerometer noise term ("treated as noise"); course rule: check ‖f‖ ≈ g and trust it less otherwise (lesson's design choice). Computed: 3 m/s² gives ‖f‖ = 10.26 m/s². | De Silva & Mann 2016, §2.1, p. 3; lesson | page image; numeric |
| 28 | Magnetometers measure the ambient field plus local fields of the vehicle, from ferromagnetic materials or current loops (e.g. electric motors); known local fields can be compensated; attitude use needs a field model; indoors the magnetometer gets less confidence (local disturbances). The course models only the constant part of the local fields, as an offset b_hi ("hard iron"; course model, as in `lessons/m06/L2`, not an M&C statement); screen label "vehicle's field: constant part". Screen m_B = A_BN m_N + b_hi + noise (lesson). | M&C §4.5, pp. 135–136; De Silva & Mann 2016, §2.1, p. 3; PDF p. 10 (magnetometer mainly for yaw; hard-iron distortion calibrated first) | page images (136, De Silva 3); text (135; De Silva p. 10, verifier) |
| 29 | A star tracker is basically a digital camera; many ("many of which", p. 125) match tracked stars with an internal catalog and compute the attitude; many modern devices such as star trackers have quaternion-out capability (p. 242). Screen: "many: match stars with a catalog", "often: the full attitude, as a quaternion". | M&C §4.2.1, p. 125; §6.2.1, p. 242 | page images |
| 30 | Error as a small rotation on the left: q^true = δq(δϑ) ⊗ q̂ (6.11), "δq on the left means the error vector is in the body frame"; quaternion-out model q_k ⊗ q̂_k⁻¹ = δq(δϑ_k) (6.21). Screen: q_meas = δq(δθ) ⊗ q_true (lesson). | M&C §6.1.3, p. 239, Eq. (6.11); §6.2.1, p. 242, Eq. (6.21) | page images |
| 31 | Larger errors for rotation about the boresight; z axis = boresight; tilt moves all stars alike; roll needs a lever arm (separation between stars). | M&C §4.2.1, p. 125; §4.2.3, p. 128 | page images |
| 32 | Roll accuracy is reduced relative to cross-axis accuracy by the RMS star distance from the boresight (radians), β_RMS = 2β_max/√6 (Eq. 4.7); ratio of Eqs. (4.8)/(4.6) = 1/β_RMS. Computed for a 10° × 10° FOV: β_RMS = 4.1°, ratio ≈ 14 (own example; M&C's examples use 20° and 8°). | M&C §4.2.3, p. 128, Eqs. (4.6)–(4.8) | page image; numeric (asserted, also by sampling) |
| 33 | Key: diagonal covariance in body axes with the largest entry about the boresight (lesson: δθ ~ N(0, diag(σ1², σ2², σ3²)) in body axes). | M&C §6.1.3, p. 239; §4.2.1, p. 125; lesson | page images |
| 34–35 | Recap (one key block): bias + white noise; √t spread; a sample is roughly an average over Δt (M&C Eqs. (4.31), (4.35); Wheeler et al. Eq. (7)); the Allan plot sorts the noises by slope; gravity fixes roll and pitch, not yaw; a star tracker is worst about its boresight. | Wheeler et al. §II, p. 4; M&C p. 184; p. 128 | as rows 4, 7, 8, 18–19, 26, 31 |

## Computed on screen (no citation needed)

- Allan excerpt in chapter 3: samples 4907–4946 (K0 = 4907), chosen so that all four neighbouring cluster-mean differences exceed 1 µrad/s (asserted) and the difference arrows are visible.
- Simulated gyro (σ_v = 1.0 µrad/s^(1/2), σ_u = 2 × 10⁻⁸ rad/s^(3/2), one sample per second, 6 h = 21 600 samples, true rate 0, seed 31): the bias wander exceeds twice the sample noise (asserted). The record is one realisation; at long τ the estimate scatters from record to record (few independent clusters), and this seed was chosen so that its long-τ slope (0.50) matches the expected +1/2 (checked: fitted slope over τ ≥ 1500 s within 0.15 of +0.5; over τ ≤ 20 s within 0.05 of −0.5).
- Allan deviation of that record at 32 cluster sizes (34 log-spaced values, 32 after rounding and np.unique) from 1 s to 5400 s, via second differences of the integrated angle (equal to ȳ_(k+m) − ȳ_k, asserted at four sample points): σ(1 s) = 1.006 µrad/s (screen "1.01"; within 3 % of σ_v, asserted); minimum at τ = 84 s; the end value is more than three times the minimum (asserted).
- Counts for 6 h at 1 Hz and m = 3600: N − 2m + 1 = 14 401 (equals the array length used), N/m − 1 = 5 (asserted).
- 2000 integrated white-noise runs, 400 s: std at 400 s / std at 100 s = 2.0 (asserted 1.9–2.1); std at 400 s within 5 % of σ_v √t (asserted). 28 runs drawn; envelope ± σ_v √t.
- A 150-point illustration of white noise and its three window averages; a random-walk illustration (no scale, no numbers).
- Accelerometer with g = 9.81 m/s²: level at rest f_B = [0, 0, −9.81]; after a 90° yaw the same (asserted to 1e-12); a = 3 m/s² north gives ‖a − g‖ = 10.26 m/s².
- Star tracker, 10° × 10° FOV: β_RMS = 2β_max/√6 = 4.08° (checked by sampling 200 000 uniform points, within 1 %); 1/β_RMS = 14.0.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| intro: "error < 10 nautical miles (95 %)", "10 h flight: 1 nautical mile per hour", "the gyro errors set the limit", "navigation grade: drift < 0.01 deg/h", "source: Wheeler et al. 2022" | Wheeler et al. pp. 1–2 (page images) |
| L1 thumbnails: "mean: curve · P: tangent", "wrap angle innovations", "good only near the estimate" | M&C p. 467, Table 12.3; lesson m06 L1 |
| ω̃ = ω + β + η_v, β̇ = η_u | M&C p. 143, Eq. (4.31) (lesson's ω̃ for M&C's measured ω) |
| σ_v: angle random walk, rad/s^(1/2); σ_u: rate random walk, rad/s^(3/2) | M&C p. 261 (units); Wheeler et al. pp. 3–4 (names) |
| ± σ_v √t; "4× longer: spread × 2.0" | Wheeler et al. p. 4, Eq. (7); computed |
| E[η_v(t) η_v(s)] = σ_v² δ(t − s); "σ_v²: a density, not a variance"; "one sample = the average over Δt" | M&C p. 144, Eqs. (4.32a), (4.35); NFBP p. 2, Eq. (1.5) |
| std(average) = ?, std(bias step) = ?; "one std ∝ √Δt, the other ∝ 1/√Δt, which is which?" (order not matched to the questions) | lesson (questions only) |
| "then read §4.7.1 in Markley and Crassidis" (spoken: "the gyro section") | M&C pp. 144–147 |
| τ = m Δt; σ²(τ) = ½ E[(ȳ_(k+m) − ȳ_k)²] | Malkin p. 5, Eq. (6); lesson |
| "start at every sample k" | Wheeler et al. p. 3, Eq. (4) |
| back to back: N/m − 1 = 5; every start: N − 2m + 1 = 14 401 | lesson (formulas); computed |
| log-log axes τ (s), σ(τ) (µrad/s); "slope −1/2"; σ(1 s) = 1.01 µrad/s; N = σ_v = 1.00 µrad/s^(1/2) | Wheeler et al. p. 4; lesson table; computed |
| "slope +1/2" (triangle, not anchored to K); "K = σ_u: where to read it? → D4" | Wheeler et al. p. 4; lesson table |
| sketch: "white: −1/2", "flicker: 0", "rate random walk: +1/2"; "flicker: not in this lesson's gyro model" | Malkin p. 5, Eq. (7), Fig. 4; Wheeler et al. p. 4; lesson |
| "Allan plot → filter noise → tune with data" | M&C p. 469; lesson |
| f_B = A_BN (a_N − g_N); "specific force, in body axes" | Solà p. 55, Eq. (231) with R_tᵀ = A_BN |
| "N: north, east, down", "B: front, right, down"; g_N = [0, 0, 9.81]; f_B = [0, 0, −9.81]; "the floor pushes up" | lesson; computed |
| "yaw 0°", "yaw 90°" with equal f_B (top view turns clockwise: +yaw about down, seen from above); "the same: rotation about g"; "roll and pitch: yes · yaw: no" | M&C p. 184; computed |
| ‖f‖ = ‖a − g‖ = 10.26 m/s², g = 9.81 m/s²; "filters treat the extra part as noise"; "course: check ‖f‖ ≈ g, else trust it less" | De Silva & Mann p. 3; lesson; computed |
| m_B = A_BN m_N + b_hi + noise; "Earth's field (from a model)", "vehicle's field: constant part", "magnetic parts, motor currents", "compensate it first", "indoors: trust it less" | lesson; M&C pp. 135–136; De Silva & Mann p. 3 |
| "boresight", "many: match stars with a catalog", "often: the full attitude, as a quaternion" | M&C p. 125 ("many of which"); p. 242 ("many modern-day devices") |
| q_meas = δq(δθ) ⊗ q_true; "on the left: error in body axes" | M&C p. 239, Eq. (6.11); p. 242, Eq. (6.21); lesson |
| "tilt: every star moves alike", "roll: stars near the centre barely move", "roll needs a lever arm" | M&C p. 128 |
| β_RMS = 2β_max/√6 ≈ 4.1°; Δθ_roll/Δθ_cross = 1/β_RMS ≈ 14; "10° × 10° field of view" | M&C p. 128, Eqs. (4.6)–(4.8); computed |
| P_δθ = diag(σ1², σ2², σ3²) in body axes, σ3 (boresight) largest | lesson; M&C pp. 125, 239 |

## Lesson text versus sources

Checked `lessons/m06/L2_sensor_models.md` against the pages above. The verifier
(v1) confirmed the four remarks below; the coordinator is changing the lesson to
match (standard deviations scale; flicker noise from Malkin's astrometry and
geodesy review, no "bias instability"; Wheeler's drift is first-order Markov,
+1/2 only for τ ≪ T_c; two independent pieces per unit vector). The lecture
already states these points in the corrected form. Symbols and
equations agree (M&C Eqs. 4.31–4.32, 4.35, 6.11, 6.21; Malkin Eq. 6; Wheeler et
al. Eqs. 4, 7; Solà Eq. 231). Remarks:

- The lesson asks for the **variance** of the average and of the bias step, then
  says "One scales with 1/√Δt, the other with √Δt". Those are the scalings of the
  standard deviations (the variances scale with 1/Δt and Δt). The lecture asks
  for the *spread* (standard deviation), so the statement is exact. Suggest
  "One standard deviation scales with …" in the lesson.
- "One vector leaves the rotation about itself free (M&C §5.1, p. 184)": p. 184
  says each unit vector carries only two independent pieces of attitude
  information and that parallel vector pairs leave the rotation about them
  undetermined; it does not state the single-vector case in those words. The
  lecture states the information count and shows the rotation computed.
- "Real gyros also show a flat part … from flicker noise (Malkin 2016, §2)":
  Malkin classifies flicker noise by its zero slope but does not speak about
  gyros; the name "bias instability" is not in the sources read. The lecture
  says only that Malkin's review adds flicker noise with slope zero and that the
  lesson's model does not contain it.
- "hard iron" and the symbol b_hi are the lesson's; M&C §4.5 speak of local
  fields from ferromagnetic materials and current loops. The lecture shows the
  lesson's formula, says "the vehicle's own fields", and says that the course
  models their constant part as an offset (since 2026-12-15).
- Wheeler et al. model the drift as a first-order Markov process (their curve
  rolls off again for τ ≫ T_c); the lesson's model is a pure random walk. The
  lecture cites Wheeler et al. only for the slopes and the reading at 1 s, which
  hold for τ ≪ T_c.

## Left out (no source read, or a spoiler)

- The scaling of the white-noise sample and of the bias step with Δt (lesson
  question, drills), the Allan variance of white noise and of a random walk (D3,
  D4), where K is read, any datasheet unit conversion, ARW to angle in degrees,
  the accelerometer reading of a tilted drone and roll/pitch from f_B (drills).
- Why the overlapping estimator is preferred (Check yourself 3), what happens
  when the sample rate doubles (Check yourself 1), where the notebook curve leaves
  the −1/2 line (notebook question).
- "Bias instability" as a name, the conversion √h = 60 √s and the
  deg/√h datasheet unit (lesson): no further source read; dropped for length.
- Gyro scale factors and misalignments (M&C Eq. 4.34), the IGRF field model
  (M&C §11.1) and magnetometer bias estimation (M&C §6.4): side topics.

## Narration choices for the voice (Phonon, Preston)

- Symbols are spoken as words: "sigma v", "sigma u", "eta v", "eta u", "beta",
  "tau", "delta t", "D four". "A B N" is not spoken in this lecture.
- "FAA" and "RMS" are written as acronyms (spelled by the framework).
- "geodesy" was misread in all six takes ("godc"); the narration says "the
  measurement of the Earth" instead (Malkin's field: astrometry and geodesy).
- "Markley and Crassidis" is spoken by name; "Malkin's review" once. The section
  number 4.7.1 is shown on screen only ("four point seven point one" lost a
  "point" in the recogniser check).
- Numbers are spoken as words; "fourteen thousand four hundred and one" may be
  transcribed as digits by the recogniser.

## Render

Final render after the verifier v1 findings (scratchpad `lectures_v4/m06/L2.mp4`):
8.3 min (500 s), 46 narration blocks (recap key blocks merged), 1321 words, 32
citations, 8 chapters, 0 visual findings, 0 style warnings, 9 take warnings (all
recognizer spellings, see below). Long silences: the six prediction pauses
(2.7–2.8 s) and the one quick-check pause (4.2 s); the 1.4 s recap gap is gone.
Frame review: a frame at the end of every block, and 1 frame/s over the fan, the
clusters and difference arrows, the sliding pair, the yaw turn (now clockwise
seen from above), the star tracker and the star tilt and roll. Every `fitw`
shrink was checked against the size minimums (Text 30, MathTex 44).

Verifier v1 changes: #7 "a gyro that does not turn at all, not even with the
Earth" (caption "6 h, no rotation"); #34 yaw turn clockwise; #28 "these numbers
go into your filter … filters are then tuned" and chip "filter noise"; #38
"basically a digital camera", "many modern trackers", screen "many: …",
"often: …"; #5 "angle random walk and a wandering bias"; #37 De Silva & Mann PDF
p. 10 in the cite; #45 "roughly an average"; #14 "one standard deviation", hint
order no longer matches the question order; layout L1 (fan labels), L2 (excerpt
K0 = 4907, visible difference arrows), L4/L5 (tracker label and stars), L6
(recap merged), L7 (goal indents). Lesson alignment: standard deviations scale;
Malkin's review "from astrometry and the measurement of the Earth"; "two
independent pieces of attitude information".

Audio: peak 0.81. No clipping, clicks or overlaps. Speech findings are
recognizer spellings, none audible: "Allan" written "Allen" (7 blocks), numbers
written as digits ("two thousand", "fourteen thousand four hundred and one"),
and once "Markley" as "Markle" in the full-track pass (the clip check hears
"Markley"). Listen check of every changed block (faster-whisper small.en, clips
cut from the mp4): all words heard as written.

## Changes after the source audit (2026-12-15)

- Row 28 (magnetometer block): the narration called all local fields "that
  offset", and the screen labelled b_hi "the vehicle's own field". M&C §4.5,
  p. 136 says only that local fields come from ferromagnetic materials and
  current loops and can be compensated if known; they need not be constant.
  As in the fixed lesson `lessons/m06/L2`, the course models their constant
  part as an offset. New sentence: "This course models their constant part
  as an offset. Compensate it first." Label under b_hi: "vehicle's field:
  constant part". The label now fades in with that sentence (with the
  b_hi highlight); the drone and "magnetic parts, motor currents" stay on
  the previous sentence.

