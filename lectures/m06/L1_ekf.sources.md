# m06.L1 Extended Kalman filter: claims table (v7)

Lecture: `L1_ekf.py`, script: `L1_ekf.script.md` (113 passages, 39 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = D. A. Vallado, "Fundamentals of Astrodynamics and Applications", 4th ed., Microcosm 2013.
**NFBP** = J. R. Carpenter, C. N. D'Souza (eds.), "Navigation Filter Best Practices", NASA/TP-2018-219822, 2018.
**Chen et al. 2023** = Z. Chen, H. Biggie, N. Ahmed, S. Julier, C. Heckman, "Kalman Filter Auto-tuning through Enforcing Chi-Squared Normalized Error Distributions with Bayesian Optimization", arXiv:2306.07225v1, 2023.
**Wang & Bao 2020** = S. Wang, Q. Bao, "Decorrelated Unbiased Converted Measurement for Bistatic Radar Tracking", arXiv:2004.00793v1, 2020.
**ADAC** = "Bremsweg berechnen: Mit dieser Formel geht's", www.adac.de, read 2026-12-25.
**NumPy** = documentation of `numpy.arctan2`.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.4 | The linear filter needs linear models. Many orbit and attitude problems are nonlinear. | M&C §12.3.7, p. 463; M&C §12.3.7.2, pp. 466–467 |
| open.7 | NFBP: discovery and development of the EKF in the 1960s, Gemini and Apollo, well over one hundred Space Shuttle missions. M&C: applied with success to many nonlinear systems, though not exactly optimal. | NFBP, Editor's Preface, p. v; M&C §12.3.7.2, p. 467 |
| bend.2 | The rule of thumb (speed / 10) × (speed / 10) = braking distance, with the example 50 km/h and 25 m. www.adac.de/verkehr/rund-um-den-fuehrerschein/erwerb/bremsweg-berechnen/. The 100 m are the same rule for 100 km/h. | ADAC, Bremsweg berechnen |
| bend.7 | The probability density changes its form when it passes through nonlinear elements. The lopsided form is computed. | M&C §12.3.7.2, p. 467 |
| bend.9 | Same source: the linear filter can't be used there. | M&C §12.3.7.2, pp. 466–467 |
| tangent.7 | Linearized first-order Taylor series at the estimate. | M&C §12.3.7.2, p. 467 |
| tangent.8 | The assumption: the true state is sufficiently close to the estimate. | M&C §12.3.7.2, p. 467 |
| tangent.9 | The nominal values are replaced by the current estimates, so the gain is computed online and not in advance. | M&C §12.3.7.2, p. 467 |
| tangent.10 | Repeats tangent.7 and tangent.9. | M&C §12.3.7.2, p. 467 |
| roads.2 | F and H are the partial derivatives of f and h at the estimate. | M&C §12.3.7.2, p. 467, Table 12.3 |
| roads.6 | Full nonlinear model for the propagation, linear covariance equations. | M&C §12.3.7.2, p. 467, Table 12.3 |
| roads.7 | Table 12.3 gives the propagation in continuous time. The discrete covariance is Eq. (12.131), with the noise matrix of the lesson, Q, for Υ Q Υᵀ. | M&C §12.3.7.2, p. 467, Table 12.3; M&C §12.3.7.1, p. 466, Eq. (12.131) |
| roads.8 | The residual y − h(x̂⁻). The lesson writes z and ν. | M&C §12.3.7.2, p. 467, Table 12.3 |
| roads.9 | Gain and update of the state. | M&C §12.3.7.1, p. 464, Eq. (12.126); M&C §12.3.7.2, p. 467, Table 12.3 |
| roads.10 | The EKF uses the same covariance equations as the linear filter. | M&C §12.3.7.2, p. 467 |
| roads.11 | Linear f and h: Table 12.3 becomes Table 12.1. Checked with numbers. | M&C §12.3.7.1, p. 465, Table 12.1; M&C §12.3.7.2, p. 467 |
| roads.12 | Repeats roads.6. | M&C §12.3.7.2, p. 467, Table 12.3 |
| radar.5 | numpy.arctan2: angle in the correct quadrant from the signs of both arguments. | NumPy arctan2 |
| radar.9 | Conversion of a spectral density to a discrete covariance. | M&C §6.2.4, p. 258, Eq. (6.84) |
| slopes.2 | H is the matrix of the partial derivatives of h. | M&C §12.3.7.2, p. 467, Table 12.3 |
| slopes.8 | Central differencing: positive and negative deviation from the nominal state, divided by 2δ. | Vallado §10.4.1, pp. 763–764, Eq. (10-17) |
| slopes.9 | More accurate, but twelve trajectories and not six for a state of six numbers. | Vallado §10.4.1, p. 764, Eq. (10-17) |
| slopes.13 | Repeats slopes.8. The several step sizes are an instruction of the lesson. | Vallado §10.4.1, p. 764, Eq. (10-17) |
| clock.3 | numpy.arctan2 returns angles in the interval from −π to π. | NumPy arctan2 |
| voyage.6 | NEES, its mean (the number of states), and the average over Monte Carlo runs at each step. | Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (7)–(14) |
| voyage.7 | Consistent if the average stays inside the bounds with the given probability. | Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (11)–(14) |
| voyage.10 | Repeats tangent.8. | M&C §12.3.7.2, p. 467 |
| banana.7 | The second-order part of the expansion shows that the conversion from polar to Cartesian coordinates is biased. The paper derives it for a bistatic radar, and names the monostatic case as the known one. The direction (closer) is computed. | Wang & Bao 2020, §III.A, p. 2, Eqs. (7)–(8) |
| banana.8 | Covariance too small compared to the real error: overconfident. The values are computed. | Chen et al. 2023, §III.B, p. 7 |
| banana.10 | "How accurate is the linearized model?" | M&C §12.3.7.4, p. 469 |
| sure.6 | Large state errors and very precise measurements: the covariance falls faster than the real error, and the filter begins to ignore new measurements. Shuttle, early seventies. | NFBP §4.1, pp. 33–34 |
| sure.7 | Lear's method: U = β H P Hᵀ is added to the innovation covariance. Shuttle: β = 0.2 while the root of the trace of the position covariance is above 1,000 m. | NFBP §4.3.3, p. 39, Eq. (4.36) |
| sure.9 | Joseph form, valid for any gain. Numerical errors can make the covariance non-positive definite. | M&C §12.3.7.1, pp. 464–465, Eqs. (12.124) and (12.127); M&C §12.3.7.4, p. 468 |
| sure.10 | The EKF does not have the guaranteed convergence of the linear Kalman filter. The threat of divergence made attitude control engineers slow to adopt it. | M&C Ch. 1, p. 2 |
| sure.11 | Gemini and Apollo, Shuttle, robotic missions, "without a failure ever attributed to an EKF". That the reason is careful testing is a summary of the purpose of that document. | NFBP, Editor's Preface, p. v |
| recap.1 | Repeats tangent.7. | M&C §12.3.7.2, p. 467 |
| recap.2 | Repeats roads.6. | M&C §12.3.7.2, p. 467, Table 12.3 |
| recap.3 | Repeats slopes.8. | Vallado §10.4.1, p. 764, Eq. (10-17) |
| recap.4 | Repeats banana.10. | M&C §12.3.7.4, p. 469 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| bend.4, bend.8 | speeds with σ = 2 km/h and 15 km/h around 50 km/h: average distance 25.0 m and 27.2 m | mean of (v/10)² = 25 + σ²/100, and 10,000 samples |
| tangent.3 to tangent.6 | tangent at 50 km/h: slope 1 m per km/h. 52 km/h: 27 m and 27.04 m. 80 km/h: 55 m and 64 m | (v/10)² |
| radar.2 to radar.4 | ship at (−600 m, 300 m): 670.8 m, 153.4° | right triangle |
| radar.7 | 0.5° at 671 m: 5.9 m | arc length |
| slopes.10, slopes.12 | error of the slope: 2·10⁻³ (100 m), 2·10⁻⁷ (1 m), 3·10⁻¹¹ (1 cm), best near 1 mm, worse again below | central differences against a derivative with 40 digits |
| clock.6, clock.10 | ship from (−600 m, 200 m) with (1, −5) m/s: without the wrap the error goes from 3.3 m to 960 m in one step and to 1.9 km at most. With the wrap it stays below 10 m after the start | simulation, fixed seed |
| clock.5, clock.11 | in 100 tries without the wrap the filter jumps in a bit more than half of them, whenever the prediction and the echo lie on different sides of the line | simulation, fixed seeds |
| voyage.3, voyage.4 | σ after 10 s: 2.9 m and 0.64 m/s | covariance equations: Δt = 1 s, q = 0.05 m²/s³, σ = 5 m and 0.5°, P₀ = diag(50², 50², 5², 5²) |
| voyage.7, voyage.8 | average NEES of 100 runs, over 120 steps: 4.0. At the first echo 5.6. 95 % band 3.46 to 4.57, 114 of 120 steps inside, the first three above | simulation, fixed seeds, χ² distribution |
| banana.3, banana.8 | 300 samples at 1,000 m, 10 m, measured with the linearized covariance: 2.0 for 1°, 32 for 15° | simulation, fixed seed |
| sure.3 | first echo with σ = 1 m and 0.5° at 1,000 m after a guess with σ = 100 m: the filter says 1.3 m along the line of sight, the real error is 8.4 m | 4,000 simulations |
| sure.5 | circle of 1,000 m and its tangent, 100 m to the side: 5.0 m apart | geometry |
| sure.8 | the same with 20 % underweighting: 17 m and 18 m | 4,000 simulations |

## Pictures

Sketches without data: the fog and the pulses in open.1, the curve of tangent.7 and tangent.9, the sector in radar.7 (the angle is drawn larger), the diverging path in sure.10, the two clouds in banana.10. In sure.5 the circle is drawn with a smaller radius, so that the bend can be seen.

## Not shown on purpose

A row of the range and bearing Jacobian, its numbers, or which of the two arrows belongs to which row (D1). An element of the Q of the constant velocity model (D2). A wrapped innovation in degrees. The size of the bias or the spread of the banana. A scalar update with numbers. The reason why the bounds change their shape while the ship passes (the question of the notebook).
