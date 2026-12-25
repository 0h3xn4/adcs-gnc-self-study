# m05.L2 Recursive least squares and the Kalman filter: claims table (v7)

Lecture: `L2_kalman_filter.py`, script: `L2_kalman_filter.script.md` (124 passages, 73 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**NFBP** = J. R. Carpenter, C. N. D'Souza (eds.), "Navigation Filter Best Practices", NASA/TP-2018-219822, 2018.
**Åström and Murray** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., chapter 8 (free edition of 24 July 2020). They write A, C, L for F, H, K.
**Chen et al. 2018** = Z. Chen, C. Heckman, S. Julier, N. Ahmed, "Weak in the NEES?: Auto-tuning Kalman Filters with Bayesian Optimization", arXiv:1807.08855. They define the innovation with the opposite sign.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The train of Example 10-6: 600 m to the platform, −45 m/s, it brakes. 45 m/s = 162 km/h. | Vallado §10.6.1, Example 10-6, pp. 786–787 |
| open.2 | A radar measures the range to the platform (σ = 5 m), readings every 5 s. The state isn't measured completely. | Vallado §10.6.1, Example 10-6, pp. 786–788 |
| open.4 | Recursive algorithm for orbit determination. The filter is a sequential process that uses a state model for dynamic propagation. | Vallado §10.1, p. 732; M&C §12.3.7, pp. 462–463 |
| open.5 | Swerling 1958, Kalman 1960, "Swerling wrote to the AIAA Journal and complained". Recursive formulations are "a variation on the fundamental contributions of Gauss and Legendre". | Vallado §10.1, p. 732 |
| open.6 | Kalman filters flew on the Apollo command module and lunar module (Kachmar quotation in the front matter), on well over one hundred Shuttle missions, "without a failure ever attributed to an EKF". NFBP writes of the extended Kalman filter. | NFBP p. v; NFBP §7.1, p. 63 |
| old.1 | Batch estimators process all observations together. | M&C §12.3.6, p. 462 |
| old.2 | A large number of observations increases the storage. The row counts are ours: 3600 s and 86 400 s. | M&C §12.3.6, p. 462 |
| old.4 | The sequential estimate uses the previous estimate and its covariance. "The old estimate is a measurement" is the lesson's wording of the same equations. | M&C §12.3.3, p. 453 |
| old.6 | P⁻¹ of the new step = P⁻¹ of the old step + HᵀR⁻¹H. | M&C §12.3.3, p. 453, Eq. (12.86) |
| old.7 | Follows from Eqs. (12.84) to (12.86): (P⁺)⁻¹x̂⁺ = (P⁻)⁻¹x̂⁻ + HᵀR⁻¹z. | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86) |
| old.9 | The batch problem can be run as a sequential process. The Kalman gain is identical to the sequential least squares gain. | M&C §12.3.3, p. 453; §12.3.7.1, p. 464 |
| old.10 | With sequential estimators, the storage is kept to a minimum. | M&C §12.3.6, p. 462 |
| old.11 | The matrix inversion lemma gives the covariance recursion form, which inverts H P Hᵀ + R. | M&C §12.3.3, p. 453, Eqs. (12.87)–(12.90) |
| old.12 | The inverse of an n × n matrix can be reduced to a scalar inverse. | M&C §12.3.6, p. 462 |
| old.13 | Repeats old.4 and old.6. | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86) |
| model.1 | Least squares is for static problems. A varying state needs dynamic methods. | M&C §12.3.7, p. 462 |
| model.4 | We almost never measure all state components directly. The future state depends on the past only through the present value (Markov property, p. 3). | NFBP §1.1.2, p. 2 |
| model.5 | x_(k+1) = Φ x_k. The lecture writes F, as in the lesson. | M&C §12.3.7.1, p. 465, Eq. (12.128); NFBP §1.1.3, p. 3, Eq. (1.13) |
| model.6 | Process noise w reflects the uncertainty in the dynamics, covariance Q (discrete model). | M&C §12.3.7.1, p. 465, Eq. (12.128); NFBP §1.1.1, p. 1 |
| model.7 | The same. Vallado: atmospheric conditions and gravity anomalies aren't known completely. | NFBP §1.1.1, p. 1; Vallado §10.1, p. 733 |
| model.8 | y = H x + v, v is zero-mean Gaussian white noise with covariance R. | M&C §12.3.7.1, p. 464, Eq. (12.121) |
| model.9 | v and w have zero mean, are uncorrelated in time, and are uncorrelated with each other. | NFBP §1.1, pp. 2–3, Eqs. (1.8), (1.9), (1.16) |
| model.11 | The model of the discrete filter: Φ, Q, H, R. | M&C Table 12.2, p. 467 |
| model.12 | − and + are the times just before and just after the measurement update. | M&C §12.3.7.1, p. 464, Eq. (12.122) |
| model.13 | Propagation and update. | M&C §12.3.7.1, pp. 464–466 |
| predict.4 | x̂⁻ = Φ x̂⁺. The points of the cloud move in the same way. | M&C §12.3.7.1, p. 465, Eq. (12.129) |
| predict.6 | Covariance of a linear map, and the propagation of P. | M&C Example 12.4, p. 460; §12.3.7.1, p. 466, Eq. (12.131) |
| predict.8 | P⁻ = Φ P⁺ Φᵀ + Q (with Υ = I). | M&C §12.3.7.1, p. 466, Eq. (12.131) |
| predict.9 | Both propagation equations. | M&C §12.3.7.1, pp. 465–466, Eqs. (12.129), (12.131) |
| predict.12 | Repeats predict.8. | M&C §12.3.7.1, p. 466, Eq. (12.131) |
| surprise.2 | The predicted measurement is H x̂⁻. | M&C §12.3.7.1, p. 464, Eq. (12.122) |
| surprise.3 | The innovation is the measurement minus the predicted measurement. | NFBP §1.1.5, p. 5; M&C §12.3.7.1, p. 464, Eq. (12.122) |
| surprise.6 | S = H P⁻ Hᵀ + R. In M&C it is the bracket in the gain. | Chen et al. 2018, §II.A, p. 2, Eqs. (9), (13); M&C §12.3.7.1, p. 464, Eq. (12.126) |
| surprise.10 | The innovation has zero mean and covariance S. | Chen et al. 2018, §II.A, p. 2, Eqs. (9), (13) |
| gain.3 | x̂⁺ = x̂⁻ + K (y − H x̂⁻). | M&C §12.3.7.1, p. 464, Eq. (12.122) |
| gain.5 | Large covariance: more weight on the residual. Small covariance: more weight on the previous estimate. | M&C §12.3.3, pp. 453–454 |
| gain.6 | The same, with numbers of our own. | M&C §12.3.3, pp. 453–454 |
| gain.13 | The optimal gain minimises the trace of the updated covariance. | M&C §12.3.7, p. 463; §12.3.7.1, p. 464, Eq. (12.125) |
| gain.14 | The same. The gain itself isn't shown (derivation D3). The bowl shows the shape only. | M&C §12.3.7.1, p. 464, Eqs. (12.125)–(12.126) |
| gain.15 | Repeats gain.3 and gain.13. | M&C §12.3.7.1, p. 464, Eqs. (12.122), (12.125) |
| train.1 | The example with all numbers. | Vallado §10.6.1, Example 10-6, pp. 786–787 |
| train.2 | State: range, velocity, acceleration. Initial values 600 ± 15 m, −45 ± 5 m/s, 1.5 ± 1 m/s². | Vallado §10.6.1, Example 10-6, pp. 786–787 |
| train.3 | Prediction at 5 s: 393.75 m. Variance 1007.25 m², so σ = 31.7 m. | Vallado §10.6.1, Example 10-6, p. 788 |
| train.4 | Reading 385 m, residual −8.75 m. | Vallado §10.6.1, Example 10-6, p. 788 |
| train.6 | Speed −37.50 m/s before and −39.09 m/s after the update. σ of the range 4.94 m. | Vallado §10.6.1, Example 10-6, pp. 788–789 |
| train.7 | The prediction and the update repeat. The variances 1007 → 24.4 → 952 → 24.4 m² are in the example. | Vallado §10.6.1, Example 10-6, pp. 789–790, Table 10-3 |
| train.8 | σ of the velocity from 5 m/s to 1.346 m/s, σ of the acceleration from 1 to 0.20 m/s². | Vallado §10.6.1, Table 10-3, p. 790 |
| train.9 | Third residual −46.7687 m. Its expected σ (20.1 m) is computed. | Vallado §10.6.1, Example 10-6, pp. 789–790, Table 10-3 |
| train.10 | State at 20 s: −0.396 m and −15.08 m/s. "Notice that the train has passed the barrier." | Vallado §10.6.1, Example 10-6, p. 789 |
| train.11 | The covariance recursion doesn't depend on the measurements, so the gain sequence can be computed off-line. | NFBP §1.1.3, pp. 3–4 |
| train.12 | The same. | NFBP §1.1.3, pp. 3–4 |
| train.13 | The same. That P can't see a wrong model is our own conclusion. | NFBP §1.1.3, p. 3 |
| break.1 | P⁺ = (I − K H) P⁻. | M&C §12.3.7.1, p. 465, Eq. (12.127); NFBP §1.1.5, p. 6 |
| break.2 | The short form holds only for the optimal gain and the true covariance. | NFBP §1.1.5, p. 6; M&C §12.3.7.1, pp. 464–465 |
| break.3 | In the extended filter, the covariance is approximate, so the gain can't be the optimal one. | NFBP §1.1.5, p. 6 |
| break.6 | The Joseph form is valid for any gain. The lecture doesn't show it (derivation D4). | M&C §12.3.7.1, p. 464, Eq. (12.124); NFBP §1.1.5, p. 6, Eq. (1.41) |
| break.11 | Round-off can make P non-positive definite, and the condition number measures the risk. These problems were seen almost as soon as Kalman filters were used. | M&C §12.3.7.4, p. 468; NFBP §7.1, p. 63 |
| break.12 | Symmetric and additive form, "much less likely (but not impossible!)" to give a non-positive definite P. More computations. | NFBP §1.1.5, p. 6; M&C §12.3.3, p. 453 |
| break.13 | Potter square root factorization in the on-board Apollo navigation filters, UDU factorization in the Orion navigation system. M&C: square root and UDUᵀ forms. | NFBP §7.1, p. 63; M&C §12.3.7.4, p. 469 |
| break.14 | The Joseph form is preferred when numerical instabilities are a concern. | NFBP §1.1.5, p. 6; M&C §12.3.7.1, p. 464 |
| same.2 | The eight points and the line of the example. | Vallado §10.2.1, Example 10-1, p. 739 |
| same.7 | The Kalman update is identical to sequential least squares. | M&C §12.3.7.1, p. 464; §12.3.3, p. 453 |
| same.8 | Differential correction finds one state at one epoch, the filter finds a state at each observation time. | Vallado §10.6, p. 778, Fig. 10-7 |
| same.9 | Smoothing uses all data, also later data, for each past state. | M&C §12.3.7.3, p. 468 |
| same.10 | The same identity. The tolerances are those of the lesson. | M&C §12.3.7.1, p. 464 |
| white.3 | The residuals of the Kalman filter are white, with covariance S. 95 % within ±2σ is the Gaussian value (95.45 %). | Åström and Murray §8.4, p. 8-18; Chen et al. 2018, §II.A, p. 2, Eqs. (13)–(15) |
| white.5 | "There is no remaining dynamic information content in the error." | Åström and Murray §8.4, p. 8-18 |
| white.8 | Measurement time tags are not equal to the filter time in general. The delay must be accounted for. | NFBP §3.1, p. 29 |
| white.10 | Repeats white.3 and white.5. | Åström and Murray §8.4, p. 8-18 |
| recap.1 | Repeats old.4 and old.6. | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86) |
| recap.2 | Repeats predict.9. | M&C §12.3.7.1, pp. 465–466, Eqs. (12.129), (12.131) |
| recap.3 | Repeats gain.3. | M&C §12.3.7.1, p. 464, Eq. (12.122) |
| recap.4 | Repeats break.2, break.6 and break.12. | NFBP §1.1.5, p. 6; M&C §12.3.7.1, p. 464 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| predict.1 to predict.8 | x̂ = (0 m, 2 m/s), P = diag(4, 1), F = [1, 1; 0, 1], Q = diag(0.25, 0.25): F P Fᵀ = [5, 1; 1, 1], P⁻ = [5.25, 1; 1, 1.25] | propagation equations |
| predict.11 | σ of the place without measurements: 2.3 m after 1 s, 13.3 m after 10 s, 145.5 m after 60 s | the same, repeated |
| surprise.3 to surprise.9 | z = 4 m, R = 1 m²: ν = 2 m, S = 6.25 m², √S = 2.5 m. A reading of 40 m is 15.2 σ away | S = H P⁻ Hᵀ + R |
| gain.6 | the same update with P⁻ scaled to σ = 10 m and 0.1 m: 3.98 m and 2.02 m | update |
| gain.7 to gain.12 | x̂⁺ = (3.68 m, 2.32 m/s), σ = 0.92 m and 1.04 m/s (before: 2.29 m and 1.12 m/s) | update |
| train.7, train.9 | σ of the range between the readings: Φ over a part of the step and the same part of Q. Expected σ of the residuals: 32.1, 31.3, 20.1, 15.9 m | Example 10-6 |
| break.4, break.5 | short form with a gain that isn't optimal: [2.62, 0.50; −1.62, 0.75] | Eq. (12.127) |
| break.7 | 400 samples with the exact sample covariance P⁻ and R, corrected with the same gain. Their covariance is the Joseph form | simulation |
| break.9 to break.12 | single precision, P⁻ = [10⁴, 90; 90, 1], R = 10⁻⁴ m²: the short form gives [0, 0; 7.6·10⁻⁶, 0.19], the Joseph form a variance of 1.0·10⁻⁴ m² | IEEE single precision |
| same.4 to same.7 | the marble through a filter with Q = 0 and P₀ = 10⁸ I: slopes 0, 0.50, 0.70, 0.60, 0.63, 0.57, 0.667, last height 5.33. After each point it is the least squares line of all points until then | update equations |
| white.2, white.3 | 60 steps, Q = diag(0.01, 0.04), R = 9 m²: 57 of 60 innovations inside ±2√S, correlation of neighbours 0.01 | simulation, fixed seed |
| white.6 | the same filter, the boat also moves by 7 m · sin(2πk/14): correlation of neighbours 0.65 | simulation, fixed seed |

## Pictures

All ellipses and strips in one picture have the same number of sigmas (two). The bowl of gain.14, the Moon flight (open.6) and the surprises of white.4 are sketches.

## Not shown on purpose

A formula or a number for the Kalman gain (D3), the Joseph form and the true variance for any gain (D4), the updated error in terms of the old one, an element-wise formula for F P Fᵀ + Q, a process noise matrix of the constant velocity model (lecture 3), the variance of a random constant after k measurements. The questions of "Check yourself" aren't answered: no list of the reasons for the Joseph form, nothing about the gain for Q = 0 or a target that manoeuvres, nothing about steps without a measurement.
