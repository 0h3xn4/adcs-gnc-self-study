# m06.L5 Unscented Kalman filter: claims table (v7)

Lecture: `L5_ukf.py`, script: `L5_ukf.script.md` (102 passages, 43 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vedvik & Karlgaard 2024** = S. Vedvik, C. D. Karlgaard, "Iterated Sigma-Point Kalman Filtering for Trajectory Reconstruction", NASA/TM-20240001235 (printed page = PDF page − 4). They write L for the number of states n.
**Markley et al. 2005** = F. L. Markley, J. L. Crassidis, Y. Cheng, "Nonlinear Attitude Filtering Methods", AIAA 2005-5927, NASA NTRS 20050212421 (page numbers "n of 32").
**Luo et al. 2010** = X. Luo, I. M. Moroz, I. Hoteit, "Scaled unscented transform Gaussian sum filter: theory and application", arXiv:1005.2665. They use another parameterization: their λ is the κ of the lesson, their weights are divided by α².
**Ebeigbe et al. 2021** = D. Ebeigbe et al., "A Generalized Unscented Transformation for Probability Distributions", arXiv:2104.01958.
**Chen et al. 2023** = Z. Chen et al., "Kalman Filter Auto-tuning through Enforcing Chi-Squared Normalized Error Distributions with Bayesian Optimization", arXiv:2306.07225.
**lesson** = lesson m06.L5, section "The UKF update".
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.5 | Sigma-point filters were introduced in papers during the late 1990s. The unscented Kalman filter is one of them. | Vedvik & Karlgaard 2024, §1, p. 3 |
| pizza.8 | The EKF predicts the measurement with h(x̂⁻), the function at the estimate. | M&C §12.3.7.2, p. 467, Table 12.3 |
| scouts.1 | The unscented filter works on the premise that a Gaussian is easier to approximate than an arbitrary nonlinear function. Julier and Uhlmann: first authors of the method (reference list of Vedvik & Karlgaard). | Markley et al. 2005, §VI, p. 17 |
| scouts.2 | Sigma points: the mean and points at ±√(n + λ) σ. Here n = 1 and n + λ = 2.5, so ±10 cm for σ = √40 cm. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4) and (7) |
| scouts.4 | Weights λ/(n + λ) = 0.6 and 1/(2(n + λ)) = 0.2. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7) |
| scouts.11 | Points through the nonlinear function, no linearization. Mean as a weighted average. | Markley et al. 2005, §VI, p. 17; Vedvik & Karlgaard 2024, §1, p. 3 |
| more.2 | 2n + 1 points. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (4) |
| more.5 | Points: the mean plus and minus each column of the matrix square root. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (4); Luo et al. 2010, §3.1, p. 6, Eq. (3) |
| more.6 | The square root is typically a Cholesky factor. Luo et al. write "a square root matrix". The lower factor and the order are the choice of the lesson. | Vedvik & Karlgaard 2024, §2.1, p. 5 |
| more.7 | Square root of (n + λ) P. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4) and (7) |
| more.8 | Weights of Eq. (7). The second weight of the middle point (for the covariance) comes in knobs.8. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7) |
| more.9 | The weighted mean and covariance of the points are those of x for any parameters. | Luo et al. 2010, §3.1, p. 6, Eq. (5) |
| more.10 | Repeats more.2, more.5 and more.9. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4) and (7) |
| knobs.1 | α, β and κ are tuning parameters. | Vedvik & Karlgaard 2024, §2.1, p. 5 |
| knobs.2 | λ = α²(n + κ) − n. | Vedvik & Karlgaard 2024, §2.1, p. 5 |
| knobs.6 | Table 1: α = 10⁻³ gives w₀ = 1 − 10⁶. | Vedvik & Karlgaard 2024, §2.1, p. 6, Table 1 |
| knobs.7 | Negative λ can lead to numerical errors, so that the covariance is no longer positive definite. | Vedvik & Karlgaard 2024, §2.1, p. 6 |
| knobs.8 | β only enters the covariance weight of the middle point. β = 2 is suggested for a Gaussian. | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7); Luo et al. 2010, §3.1, p. 7 |
| knobs.9 | κ = 0 in all three settings of Table 1. | Vedvik & Karlgaard 2024, §2.1, p. 6, Table 1 |
| knobs.10 | Repeats knobs.2, knobs.6, knobs.8 and knobs.9. | Vedvik & Karlgaard 2024, §2.1, pp. 5–6 |
| bend.4 | Mean and covariances are weighted sums. The formulas are left to the learner. | Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (9) |
| bend.8 | The average NEES must be close to the number of states. | Chen et al. 2023, §III.B, p. 7 |
| exact.2 | Mean and covariance of the points are exact for any parameters, so a linear map is exact. | Luo et al. 2010, §3.1, p. 6, Eq. (5) |
| exact.4 | True mean = function at the mean + second-order term with P + higher terms. The unscented mean has the same second-order term. For a square, there are no higher terms. | Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9) and (10) |
| exact.7 | The higher-order terms do not match in general. | Ebeigbe et al. 2021, §II.A, p. 3, Eq. (10) |
| exact.8 | Repeats exact.2, exact.4 and exact.7. | Luo et al. 2010, §3.1, p. 6, Eq. (5); Ebeigbe et al. 2021, §II.A, p. 3, Eq. (10) |
| filter.3 | Points through the measurement function, then the weighted average. | Vedvik & Karlgaard 2024, §2.1, p. 6, Eqs. (8) and (9) |
| filter.4 | Covariance of the predicted measurement. The noise R is added later (filter.6). | Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (9) |
| filter.5 | Cross covariance between state and measurement. | Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (9) |
| filter.6 | Innovation covariance = P^yy + R. Gain = cross covariance times its inverse. | Markley et al. 2005, §VI, pp. 17–18 |
| filter.7 | State update: Eq. (10) with one iteration. Covariance update: Eq. (88b). | Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (10); Markley et al. 2005, §VI, p. 17, Eq. (88) |
| filter.8 | Time update with propagated points, plus the covariance of the process noise. The motion model of the lesson is linear. | Luo et al. 2010, §3.2.1, p. 9, Eq. (11) |
| filter.10 | Unscented filters typically use the standard Kalman form in the update. | Markley et al. 2005, §I, p. 2 |
| limits.3 | Average relative to a reference angle and wrap each residual. | lesson |
| limits.4 | A plain implementation averages quaternions, so the unit norm is not guaranteed. The number 0.91 is computed. | Markley et al. 2005, §I, p. 2; Markley et al. 2005, §VI, p. 18 |
| limits.5 | USQUE: Crassidis and Markley, three-component attitude error and a nominal quaternion. | Markley et al. 2005, §VI, p. 18 |
| limits.6 | Magnetometer and gyro, initial errors −50°, 50° and 160°: EKF almost 8 hours to get below 0.1°, USQUE under 30 minutes. | Markley et al. 2005, §VI, p. 19 |
| limits.7 | With good initial estimates, both agree to within 1 µrad. | Markley et al. 2005, §VI, p. 19 |
| limits.8 | One matrix square root and 2n + 1 calls of h per update. | Vedvik & Karlgaard 2024, §2.1, pp. 5–6 |
| limits.9 | Mean and covariance are not enough for multi-peaked distributions. Particle filters use weighted random samples. | Markley et al. 2005, §I, p. 2 |
| limits.10 | Third ASPIRE flight on 7 September 2018 from Wallops Island, a test of the parachute system for Mars 2020. Trajectories nearly identical in large scale, second-order filters with smaller uncertainties. | Vedvik & Karlgaard 2024, §3.2, p. 21 |
| limits.11 | Repeats limits.6, limits.7 and limits.9. | Markley et al. 2005, §VI, p. 19; Markley et al. 2005, §I, p. 2 |
| recap.2 | Repeats more.8, more.9 and filter.3. | Vedvik & Karlgaard 2024, §2.1, pp. 5–6 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| pizza.4, pizza.5 | 20² = 400, 40² = 1600, average 1000 | arithmetic |
| pizza.7 | 100,000 pizzas with mean 30 and variance 40: average square 940 | simulation, fixed seed; exact value 900 + 40 |
| scouts.5 to scouts.8 | variance 0.2 · 100 + 0.2 · 100 = 40, √40 = 6.3; 540 + 80 + 320 = 940 | arithmetic |
| knobs.5 | α = 0.3, κ = 0, n = 2: weights −10.1 and 2.78 | Eq. (7) |
| bend.2 | first setting of Table 1, n = 2: √3 · 15° = 26°, √3 · 10 m = 17 m | Eqs. (4) and (7) |
| bend.6, bend.7 | middle 966 m, depth 49 m; 200,000 random ships: 966 m and 48 m | Eq. (9) and simulation, fixed seed |
| bend.8 | average NEES of the 200,000 ships: 35 for the straight ellipse, 2.0 for the new one | simulation, fixed seed |
| lane.2 to lane.8 | offset 300 m, guess 400 m, σ = 175/√2.5 = 111 m; distances 500, 375, 649 m; expected 505 m; echo 560 m with σ 20 m; gain 1.21; new guess 467 m, σ 26 m; √(560² − 300²) = 473 m | Eqs. (4), (7), (9) with β = 0 (α = 1, κ = 1.5) |
| limits.3 | reference 170°: differences 0° and 20°, average 180° | arithmetic |
| limits.4 | cos 25° = 0.91 | average of two unit quaternions 100° apart |

## Pictures

Sketches without data: the water slide, the pizzas in pizza.3, the ellipses in the chapter "Scouts in many dimensions" (invented covariance), the dials, the coast, the curves in the chapter about exactness, the two harbours, the rocket and the parachute.

## Not shown on purpose

The unscented variance of a square, its formula, and the settings that make it exact (D8). The three weighted sums as formulas. The answer to the question of the notebook (which filter is too sure at the start). Weights with numbers appear only for settings that no drill uses.
