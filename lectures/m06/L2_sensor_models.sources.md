# m06.L2 Sensor models and Allan variance: claims table (v7)

Lecture: `L2_sensor_models.py`, script: `L2_sensor_models.script.md` (102 passages, 58 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Wheeler et al. 2022** = J. M. Wheeler, J. N. Chamoun, V. Dangui, M. J. F. Digonnet, "Analytic Method for Estimating Aircraft Fix Displacement from Gyroscope's Allan-Deviation Parameters", arXiv:2202.09360 (pages of the PDF).
**Malkin 2016** = Z. Malkin, "Application of the Allan Variance to Time Series Analysis in Astrometry and Geodesy: A Review", arXiv:1607.04712.
**Solà 2017** = J. Solà, "Quaternion kinematics for the error-state Kalman filter", arXiv:1711.02508v1.
**De Silva & Mann 2016** = O. De Silva, G. K. I. Mann, "The Right Invariant Nonlinear Complementary Filter for Low Cost Attitude and Heading Estimation of Platforms", arXiv:1611.10346v2.
**NFBP** = J. R. Carpenter, C. N. D'Souza (eds.), "Navigation Filter Best Practices", NASA/TP-2018-219822, 2018.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Inertial navigation takes over when satellite navigation is not available. The flight in the script is an invented example. | Wheeler et al. 2022, §I, p. 1 |
| open.2 | The gyroscopes measure the rotation rate of the aircraft, and the angle comes from the integral of the rate. | Wheeler et al. 2022, §I, pp. 1–2 |
| open.4 | RNP 10: position known within 10 nautical miles with a probability of 95 %. For a flight of ten hours this is an error of 1 nautical mile per hour. | Wheeler et al. 2022, §I, p. 1 |
| table.5 | Measured rate = true rate + bias + white noise. The bias drifts. The curve is a sketch. | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32) |
| table.6 | ω(t) = ω^true(t) + β^true(t) + η_v(t). The lesson writes ω̃ for the measured rate. | M&C §4.7.1, p. 143, Eq. (4.31a) |
| table.7 | dβ^true/dt = η_u(t). | M&C §4.7.1, p. 143, Eq. (4.31b) |
| table.8 | Gyroscopes measure the rate relative to an inertial frame. | M&C §4.7, p. 141 |
| table.9 | Rate relative to an inertial frame. Rotation rate of the Earth 7.292115·10⁻⁵ rad/s, which is 15.04° per hour. | M&C §4.7, p. 141; M&C §4.6, p. 139 |
| table.10 | Repeats table.6 and table.7. | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32) |
| walk.5 | The variance of the accumulated angle grows with t, so its σ grows with √t. | Wheeler et al. 2022, §III.A, p. 4, Eq. (7) |
| walk.6 | N is the angle random walk. Units of σ_v in Example 6.2: rad/s^(1/2). | Wheeler et al. 2022, §II, p. 4; M&C Example 6.2, p. 261 |
| walk.8 | σ_u, unit rad/s^(3/2) in Example 6.2. The name "rate random walk" is the name of the lesson. | M&C Example 6.2, p. 261 |
| walk.9 | 0.01° per hour as the drift of a gyro for this task. 60 nautical miles for one degree of arc. | Wheeler et al. 2022, §I, p. 2 |
| walk.11 | Repeats walk.5. | Wheeler et al. 2022, §III.A, p. 4, Eq. (7) |
| paper.1 | MEMS gyros: low cost, low mass, low performance. Ring laser gyros: 0.001° per hour. | M&C §4.7, p. 143 |
| paper.2 | N in (deg/h)/√Hz. deg/√h is the unit of the lesson and of many datasheets. | Wheeler et al. 2022, §II, pp. 2–4 |
| paper.8 | Repeats walk.6. | M&C Example 6.2, p. 261 |
| sample.1 | White noise is uncorrelated between any two moments. Its covariance is a Dirac delta, which is infinite at zero. | NFBP §1.1.1, p. 2, Eq. (1.5); M&C §4.7.1, p. 144, Eqs. (4.32)–(4.33) |
| sample.2 | σ_v² is a spectral density and not a variance. | NFBP §1.1.1, p. 2, Eq. (1.5) |
| sample.3 | A sample is the integral of the rate over Δt, divided by Δt. | M&C §4.7.1, p. 144, Eq. (4.35) |
| sample.6 | The two scalings are named, but not assigned. The derivation is on the cited pages. | M&C §4.7.1, pp. 144–147 |
| sample.8 | Pointer to the derivation and to the simulation equations. | M&C §4.7.1, pp. 144–147 |
| sample.9 | Repeats sample.2. | NFBP §1.1.1, p. 2, Eq. (1.5) |
| blocks.1 | An Allan deviation curve is measured to characterize the noise and the drift of a gyro. | Wheeler et al. 2022, §II, p. 3 |
| blocks.5 | Definition with the averages of neighbouring intervals. The Allan variance was first made for frequency standards (p. 1). | Malkin 2016, p. 1; §2, p. 5, Eq. (6) |
| blocks.6 | The definition with small numbers. | Malkin 2016, §2, p. 5, Eq. (6) |
| blocks.7 | The factor one half of the definition. The deviation is the root. | Malkin 2016, §2, p. 5, Eq. (6) |
| blocks.9 | σ²(τ) = ½ ⟨(ȳ_i − ȳ_{i+1})²⟩. | Wheeler et al. 2022, §II, p. 3, Eq. (4); Malkin 2016, §2, p. 5, Eq. (6) |
| blocks.10 | The averages can start at any time of the record. | Wheeler et al. 2022, §II, p. 3, Eq. (4) |
| blocks.12 | Repeats blocks.9. | Malkin 2016, §2, p. 5, Eq. (6); Wheeler et al. 2022, §II, p. 3, Eq. (4) |
| curve.4 | The noise makes a line with the slope −1/2 at short times. | Wheeler et al. 2022, §II, p. 4 |
| curve.5 | The drift makes the curve reach a minimum and rise with the slope +1/2. | Wheeler et al. 2022, §II, p. 4 |
| curve.7 | Repeats curve.4 and curve.5. | Wheeler et al. 2022, §II, p. 4 |
| curve.8 | The value at τ = 1 s gives the angle random walk N. | Wheeler et al. 2022, §II, p. 4 |
| curve.9 | The height of the rising line is given by K. Where to read K is derivation D4. | Wheeler et al. 2022, §II, p. 4 |
| curve.10 | Slopes of the variance: −1 white noise, 0 flicker noise, +1 random walk. | Malkin 2016, §2, p. 5, Eq. (7) and Fig. 4 |
| curve.11 | Wheeler et al. get N and K from the curve. M&C: tuning of the filter. | Wheeler et al. 2022, §II, p. 4; M&C §12.3.7.4, p. 469 |
| curve.12 | Repeats curve.4 and curve.5. | Wheeler et al. 2022, §II, p. 4 |
| floor.3 | The accelerometer measures the acceleration minus gravity, in body axes. | Solà 2017, §5.3.1, p. 55, Eq. (231) |
| floor.5 | a_m = Rᵀ(a − g) + bias + noise, with Rᵀ = A. | Solà 2017, §5.3.1, p. 55, Eq. (231) |
| floor.8 | One direction gives two of the three numbers of the attitude. | M&C §5.1, p. 184 |
| floor.9 | Filters often treat the acceleration of the vehicle as noise. | De Silva & Mann 2016, §2.1, p. 3 |
| floor.11 | Repeats floor.3 and floor.8. | Solà 2017, §5.3.1, p. 55, Eq. (231); M&C §5.1, p. 184 |
| north.1 | Magnetometers measure the field of the Earth, which is compared with a model. | M&C §4.5, pp. 135–136 |
| north.2 | The sensor also measures the magnetic fields of the spacecraft. | M&C §4.5, p. 136 |
| north.6 | Magnetometers sit on a boom, away from the spacecraft. Indoors the field is disturbed. | M&C §4.5, p. 136; De Silva & Mann 2016, §2.1, p. 3 |
| north.7 | Repeats north.2. | M&C §4.5, p. 136 |
| stars.1 | Digital camera and star catalogue, full attitude. | M&C §4.2.1, p. 125 |
| stars.2 | Accuracy of a few arcseconds. Star trackers put out quaternions. | M&C §4.2.1, p. 125; M&C §6.2.1, p. 242 |
| stars.3 | The accuracy around the boresight is worse than across it. | M&C §4.2.1, p. 125 |
| stars.5 | A turn around the boresight moves the stars near the centre very little. | M&C §4.2.3, p. 128 |
| stars.6 | The ratio of the two errors follows from the mean angle of the stars from the boresight. The value 14 is computed. | M&C §4.2.3, p. 128, Eqs. (4.6)–(4.8) |
| stars.7 | q ⊗ q̂⁻¹ = δq. With δq on the left, the error is in the body frame. | M&C §6.2.1, p. 242, Eq. (6.21); M&C §6.1.3, p. 239 |
| stars.8 | With δq on the right, the error is in the reference frame. | M&C §6.1.3, p. 239 |
| stars.9 | Repeats stars.3. | M&C §4.2.3, p. 128 |
| recap.1 | Repeats table.6 and table.7. | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32) |
| recap.2 | Repeats curve.4 and curve.5. | Wheeler et al. 2022, §II, pp. 3–4 |
| recap.3 | Repeats floor.8, north.2 and stars.3. | M&C §5.1, p. 184; M&C §4.5, p. 136; M&C §4.2.3, p. 128 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| table.9 | 7.292115·10⁻⁵ rad/s = 15.04° per hour | unit conversion |
| walk.5 | σ after 400 steps / σ after 100 steps = 2.0 | 2,000 simulated random walks, fixed seed |
| walk.9 | 0.01° per hour × 60 nautical miles per degree = 0.6 nautical miles per hour | arithmetic |
| walk.10 | hour hand: 360° in 12 h = 30° per hour, 3,000 times 0.01° per hour | arithmetic |
| blocks.6, blocks.7 | averages 3, 5, 4: changes 2 and −1, mean square 2.5, half 1.25, root 1.12 | arithmetic |
| blocks.10 | 6 h at one sample per second, blocks of 1 h: 5 changes, or 21,600 − 7,200 + 1 = 14,401 with every start | counting |
| blocks.1 to curve.12 | record of 6 h, one sample per second, noise 1° per hour in each sample, bias step 0.02° per hour: bias from −1.8 to 2.5, Allan deviation 1.0 at 1 s, valley 0.15 at about 80 s | simulation, fixed seed. The strengths are free choices for a cheap gyro |
| floor.10 | 9.81 up and 3 sideways: length 10.26 m/s², 17° | right triangle |
| stars.2 | 1″ at 4 km: 2 cm | arc length |
| stars.6 | mean square angle from the boresight in a field of 10° × 10°: (4.08°)², ratio 14 | integral over the square |

## Pictures

Sketches without data: the flight in open.1, the gyro line of table.5, the river of noise in sample.1, the rain and the numbers above the buckets in sample.3, the blocks in blocks.5, the flat valley in curve.10, the circle in north.5, the stars in stars.1 and stars.5 (the shift is drawn much larger than in reality), the three bars in stars.7. In blocks.1 to curve.1 the line shows every 36th sample.

## Not shown on purpose

Which spread of one sample grows with Δt and which one shrinks (the open question of the lesson). A formula of the Allan variance for white noise or a random walk (D3, D4). The place where K is read (D4), and a number for σ_u. A reading of the curve at another τ than one second as a value of N. A converted angle random walk in radians. The reading of a tilted accelerometer at rest, and a formula for roll or pitch. Why the overlapping changes are preferred is not discussed beyond the count.
