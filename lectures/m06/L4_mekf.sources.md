# m06.L4 Multiplicative EKF for attitude: claims table (v7)

Lecture: `L4_mekf.py`, script: `L4_mekf.script.md` (99 passages, 54 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Markley et al. 2005** = F. L. Markley, J. L. Crassidis, Y. Cheng, "Nonlinear Attitude Filtering Methods", AIAA 2005-5927, NASA NTRS 20050212421 (page numbers "n of 32").
**Chen et al. 2023** = Z. Chen et al., "Kalman Filter Auto-tuning through Enforcing Chi-Squared Normalized Error Distributions with Bayesian Optimization", arXiv:2306.07225.
**lesson** = lesson m06.L4, section about the drone.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.5 | The idea was first used for the Space Precision Attitude Reference System (SPARS) in 1969 and has since been applied to a great number of missions. The survey of 2005 calls the filter the method of choice for the great majority of applications. | M&C §6.1.3, p. 239; Markley et al. 2005, §III.C, p. 7; Markley et al. 2005, §XII, p. 27 |
| blind.7 | Angular rates can come from a dynamics model. Many filters use the gyro in place of the dynamics model. | M&C §6.2.1.4, pp. 245–246 |
| add.1 | A state with the four components of the quaternion. | M&C §6.1.2, p. 237 |
| add.2 | Additive form: estimate plus error. | M&C §6.1.2, p. 237, Eq. (6.1) |
| add.6 | Normalising by hand is one of the methods in use. The covariance stays a problem. | M&C §6.1.2, p. 238 |
| add.9 | The covariance of the four components of a quaternion is ill-conditioned, because a unit quaternion has three free directions. The two ratios are computed. | M&C §6.1.2, p. 238, Eq. (6.8) |
| add.10 | The covariance is ill-conditioned, although it is not exactly singular (footnote 2). It gets worse when the estimate gets better. | M&C §6.1.2, p. 238, Eq. (6.8) and footnote 2 |
| add.11 | The local representation has three components. | M&C §6.1.3, p. 240 |
| add.12 | Repeats add.2 and add.9. | M&C §6.1.2, pp. 237–238 |
| split.3 | The unit quaternion is the global representation of the attitude. | M&C §6.1.3, p. 239, Eq. (6.11) |
| split.4 | Three components are the local representation of the error. | M&C §6.1.3, p. 239, Eq. (6.11) |
| split.5 | q_true = δq(δθ) ⊗ q̂. | M&C §6.1.3, p. 239, Eq. (6.11) |
| split.6 | δq ≈ [δθ/2; 1] to first order. | M&C §6.2.1.1, p. 241, Eq. (6.16) |
| split.7 | δq on the left: the error vector is in the body frame. | M&C §6.1.3, p. 239 |
| split.8 | Error state: three attitude errors and the other errors, here three errors of the gyro bias. | M&C §6.1.3, p. 239, Eq. (6.12); M&C §6.2.4, p. 257 |
| split.9 | The covariance has the attitude errors in radians (or degrees), so the diagonal can be read as angles. | M&C §6.1.3, p. 240 |
| split.11 | Repeats split.5. | M&C §6.1.3, p. 239, Eq. (6.11) |
| carry.1 | Three steps: propagation, measurement update, reset. The book lists them in another order. | M&C §6.2.1, p. 240 |
| carry.2 | ω̂ = ω̃ − β̂. The book writes ω for the measured rate. | M&C §6.2.4, p. 257, Table 6.3 |
| carry.3 | Discrete propagation of the quaternion with a constant rate. | M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61) |
| carry.5 | The expected value of the error stays zero during the propagation. | M&C §6.2.1.3, p. 245, Eq. (6.36) |
| carry.6 | First term of the error equation: −ω̂ × δθ. | M&C §6.2.1.3, p. 245, Eq. (6.35); M&C §6.2.4, p. 258, Eq. (6.82) |
| carry.7 | The bias error enters the attitude error with a minus sign (F). | M&C §6.2.1.3, p. 245, Eq. (6.35); M&C §6.2.4, p. 258, Eq. (6.82) |
| carry.8 | G and the spectral densities σ_v² and σ_u². | M&C §6.2.4, p. 258, Eq. (6.82) |
| carry.9 | δθ̇ = −ω̂ × δθ − Δβ − η_v. This is Eq. (6.35) with the gyro model. | M&C §6.2.1.3, p. 245, Eq. (6.35); M&C §6.2.4, p. 258, Eq. (6.82) |
| carry.10 | P⁻ = Φ P⁺ Φᵀ + Q. | M&C §12.3.7.1, p. 466, Eq. (12.131) |
| carry.11 | Repeats carry.2, carry.5 and carry.7. | M&C §6.2.4, p. 257, Table 6.3; M&C §6.2.1.3, p. 245, Eq. (6.36) |
| secret.3 | F has −I between the bias error and the attitude error, so the covariance between them becomes negative. The numbers are not shown. | M&C §6.2.4, p. 258, Eqs. (6.82) and (6.83) |
| secret.9 | Repeats secret.3. | M&C §6.2.4, p. 258, Eqs. (6.82) and (6.83) |
| look.1 | b̂ = A(q̂) r. | M&C §6.2.2, p. 249, Eq. (6.51) |
| look.3 | Sensitivity matrix with respect to the error state. | M&C §6.2.1.1, p. 241, Eq. (6.15); M&C §6.2.4, p. 257, Table 6.3 |
| look.5 | With a reset after each update, the new error estimate is the gain times the residual. | M&C §6.2.1.2, p. 243, Eq. (6.24) |
| look.7 | The errors of unit vectors are not isotropic. The QUEST measurement model gives a singular matrix. | M&C §6.2.2, p. 249; M&C §6.2.3, p. 254 |
| look.8 | Shuster: the QUEST measurement model can be replaced by σ² I, and the filter is the same. | M&C §6.2.3, pp. 254–256, Eq. (6.81) |
| look.9 | Repeats look.1 and look.5. | M&C §6.2.2, p. 249, Eq. (6.51); M&C §6.2.1.2, p. 243, Eq. (6.24) |
| reset.2 | The reset moves the update into the global state and sets the error state to zero. | M&C §6.2.1, p. 240; M&C §6.2.1.2, p. 242, Eq. (6.23) |
| reset.3 | q̂⁺ from [δθ/2; 1] ⊗ q̂⁻, followed by a normalisation. | M&C §6.2.1.2, p. 243, Eqs. (6.27)–(6.28) |
| reset.4 | The reset does not change the overall estimate. | M&C §6.2.1.2, p. 242, Eq. (6.23) |
| reset.5 | δq on the left: body frame. Some authors write it on the right: reference frame. | M&C §6.1.3, p. 239 |
| reset.7 | The covariance is not affected by the reset, because the update has zero mean. Footnote 4: "Not everyone agrees with this statement". | M&C §6.2.1.2, p. 243 and footnote 4 |
| reset.8 | Update with a reset after each measurement. The lesson does it for one vector after the other. | M&C §6.2.1.2, p. 243, Eq. (6.24) |
| reset.9 | Repeats reset.2 and reset.5. | M&C §6.2.1.2, pp. 242–243, Eq. (6.23) |
| trial.6 | NEES and its expected value, the number of states. | Chen et al. 2023, §III.A, pp. 6–7, Eqs. (7) and (11) |
| trial.7 | Average NEES over the runs and its interval from the chi-squared distribution. | Chen et al. 2023, §III.B, p. 7, Eqs. (12) and (14) |
| trial.9 | The EKF assumes that the estimate is close to the true state, so that a first-order expansion is good enough. | M&C §12.3.7.2, p. 467 |
| trial.10 | Repeats trial.6. | Chen et al. 2023, §III.A, pp. 6–7, Eq. (11) |
| drone.1 | b = −f/|f| and r = (0, 0, 1) in the NED frame. | lesson |
| drone.2 | Unit vectors of the measured and the modelled field. | lesson |
| drone.4 | Check the length of the specific force. Increase σ or skip the update. | lesson |
| drone.5 | The same check for the magnetometer. | lesson |
| drone.7 | Repeats drone.1, drone.2 and drone.4. | lesson |
| recap.1 | Repeats split.5 and split.8. | M&C §6.1.3, p. 239, Eqs. (6.11) and (6.12) |
| recap.2 | Repeats carry.1. | M&C §6.2.1, p. 240 |
| recap.3 | Repeats secret.3. | M&C §6.2.4, p. 258, Eq. (6.82) |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| blind.1 | bias (0.3, −0.25, 0.1) °/s: 0.40 °/s, 40° after 100 s | arithmetic |
| blind.3, blind.6 | two arrows with 0.01 rad per axis (0.57°), (1, 0, 0) and (0, 0.6, 0.8): one snapshot 0.9° RMS, filter 0.3° RMS in the second 100 s | simulation, fixed seed |
| add.3 | (0.2, 0.3, 0.4, 0.843) + (0.06, −0.04, 0.05, 0.03) has the length 1.05 | arithmetic |
| add.9 | width over thickness of the cloud of quaternions: 9 for 10° per axis, 93 for 1° | 100,000 random turns |
| carry.2, carry.7 | 2.3 − 0.3 = 2.0; 0.1 °/s for 10 s: 1° | arithmetic |
| trial.1 to trial.5 | gyro at 10 Hz with σ_v = 1e-3 rad/s^0.5 and σ_u = 3e-5 rad/s^1.5, arrows at 1 Hz, start error (5, −3, 4)° = 7.1°, bias estimate 0: bias within 0.05 °/s after 16 s, within 0.01 °/s at 200 s, all six errors inside 3σ | simulation, one run, fixed seed |
| trial.7 | 15 runs of 200 s: 95 % interval 4.4 to 7.9, average NEES inside for 90 % of the time, above for the last 10 s. 150 other runs: average 5.96 | simulation, fixed seed |
| trial.8 | 40 starts with 30° per axis and 1 °/s: largest start error 88°, all below 1° after 60 s | simulation, fixed seed |

## Pictures

Sketches without data: the room, the address and the note, the pancakes (the thickness is to scale in add.9), the rings in carry.5, the two hands in carry.7 (error drawn larger), the cloud in the chapter about the bias (random points in display units, sheared by the waiting time), the gap between the arrows in look.2 (drawn larger than 1°).

## Not shown on purpose

The attitude block of the measurement matrix (D7). The discrete process noise (D6). F, G and Φ as matrices. The size of the covariance between attitude and bias, only its sign. A reset with numbers. What happens with only one arrow (notebook).
