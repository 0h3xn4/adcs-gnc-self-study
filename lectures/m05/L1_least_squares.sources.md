# m05.L1 Random vectors and least squares: claims table (v7)

Lecture: `L1_least_squares.py`, script: `L1_least_squares.script.md` (134 passages, 93 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**NFBP** = J. R. Carpenter, C. N. D'Souza (eds.), "Navigation Filter Best Practices", NASA/TP-2018-219822, 2018.
**Ipsen 2025** = I. C. F. Ipsen, "Solution of least squares problems with randomized preconditioned normal equations", arXiv:2507.18466v2.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Piazzi discovered Ceres in Palermo on 1 January 1801 and followed it until 11 February, when the Sun obscured it. | Vallado §7.1, p. 425 |
| open.2 | The observations covered about 9° of the orbit. Gauss predicted where Ceres would come back. On 7 December 1801, von Zach and Olbers saw it very near to the prediction. Vallado notes that the first prediction may have been partly heuristic. | Vallado §7.1, p. 425; §10.1, p. 731 |
| open.3 | Measurements are never perfect, they always contain errors. | M&C §12.3.1, p. 451 |
| open.5 | An estimator gives estimates from measurements and a model. A filter also gives statistical measures of them. | M&C §12.3.1, p. 450 |
| noise.1 | True value, measured value, estimated value. | M&C §12.3.1, p. 451 |
| noise.2 | Measured value = true value + measurement error v. The true value and v are never known in practice. | M&C §12.3.1, p. 451 |
| noise.4 | Noise is the scatter about the measured mean. The standard deviation measures the dispersion. | Vallado §10.2.1, p. 740; p. 743 |
| noise.5 | Gaussian density. ±1σ holds 68.3 % in one dimension. | Vallado §10.2.1, p. 744, Fig. 10-3 |
| noise.6 | The variance is the expected squared distance from the mean. | Vallado §10.2.1, p. 743 |
| noise.7 | A bias is a constant offset from the true value. The bathroom scale is our own example. | Vallado §10.2.1, p. 740; p. 741, Fig. 10-2 |
| noise.8 | In general, least squares doesn't remove a bias of the instrument, although a bias can be estimated as part of the state. | Vallado §10.2.1, p. 740 |
| noise.9 | Residual = measured minus estimated value. It is known, the error isn't. | M&C §12.3.1, p. 451 |
| marble.1 | The example of the marble with sensors along the axes, eight data points. | Vallado §10.2, p. 734; p. 735, Fig. 10-1 |
| marble.2 | The data of the example. | Vallado §10.2.1, Example 10-1, p. 739 |
| marble.3 | Possible solution 1: a seventh-order polynomial through the eight points. | Vallado §10.2, p. 734 |
| marble.6 | An arbitrary curve may fit the data well and still have no value for prediction. | Vallado §10.2, p. 734; p. 750 |
| marble.7 | Possible solution 2: a model from physics, a straight line y = a + b x. | Vallado §10.2, p. 734; p. 735 |
| marble.8 | The fit "as well as possible" needs a measure. | Vallado §10.2, p. 735 |
| marble.9 | J is the sum of the squared residuals. | Vallado §10.2, p. 735, Eq. (10-1) |
| marble.14 | The cost function is a bowl with only one minimum. | Vallado §10.2, p. 736 |
| marble.15 | Least squares: minimise the sum of the squared residuals. The factor ½ in M&C doesn't change the minimum. | M&C §12.3.2, p. 452; Vallado §10.2, p. 735 |
| solve.1 | Both partial derivatives are zero at the minimum. | Vallado §10.2, p. 736 |
| solve.2 | The two conditions: Σ r_i = 0 and Σ r_i x_i = 0. | Vallado §10.2, pp. 736–737 |
| solve.3 | The five sums 8, 36, 204, 24, 136. | Vallado §10.2.1, Example 10-1, p. 739 |
| solve.4 | AᵀA and Aᵀb of the example, written as two equations. | Vallado §10.2.1, Example 10-1, p. 739 |
| solve.5 | a = 0, b = 0.667. | Vallado §10.2.1, Example 10-1, p. 739 |
| solve.6 | RMS 0.408 for this line. J = 8 · 0.408² = 1.33. | Vallado §10.2.1, p. 743 |
| solve.7 | Observations and state as columns. | Vallado §10.2, pp. 737–738; M&C §12.3.2, p. 451, Eq. (12.78) |
| solve.8 | y = H x_true + v. H is the m × n observation matrix. | M&C §12.3.2, pp. 451–452, Eq. (12.78) |
| solve.9 | The normal equations trace their history back to Gauss. | Vallado §10.2, p. 738 |
| solve.10 | AᵀA stays 2 × 2 for any number of observations. For an orbit there are six elements. | Vallado §10.2, p. 738 |
| solve.11 | AᵀA can be inverted only if it is positive definite. This is also the observability requirement. | Vallado §10.2, p. 738 |
| solve.12 | The same. The Hessian HᵀR⁻¹H is positive definite when H has rank n. | Vallado §10.2, p. 738; M&C §12.3.2, p. 452 |
| weight.1 | Observation 7 is 7 and not 4. | Vallado §10.2.1, Example 10-2, p. 748 |
| weight.3 | The new line is −0.429 + 0.845 x. | Vallado §10.2.1, Example 10-2, p. 749 |
| weight.4 | Data with large residuals can be rejected, but this can be very tricky with sparse data. | Vallado §10.2.1, pp. 748–750 |
| weight.5 | Two sensor types, one accurate, one cheap. The values of σ are our own. | Vallado §10.2.2, p. 750 |
| weight.6 | The residuals are weighted with 1/σ. | Vallado §10.2.2, p. 750 |
| weight.7 | W holds the squared weights. M&C: J with R⁻¹. | Vallado §10.2.2, p. 751; M&C §12.3.2, p. 452, Eq. (12.80) |
| weight.9 | The quotation from Theoria Motus (1809). | Vallado §10.1, p. 732 |
| weight.10 | R = E[vvᵀ], W = R⁻¹, and the weighted normal equations. | M&C §12.3.2, p. 452, Eqs. (12.79)–(12.81); Vallado §10.3, p. 752, Eq. (10-9) |
| weight.11 | The known statistics of the measurement errors weight the relative importance of the measurements. | M&C §12.3.1, p. 451 |
| cloud.4 | The two coefficients of the line have an inverse correlation. | Vallado §10.3, p. 752 |
| cloud.6 | The covariance matrix of the estimate holds the variances and the covariances. | Vallado §10.2.1, p. 747; M&C §12.3.4, p. 456 |
| cloud.8 | P = E[(x − x̄)(x − x̄)ᵀ]. | NFBP App. A, p. 105; M&C §12.3.2, p. 452 |
| cloud.9 | The variances are on the diagonal. | NFBP App. A, p. 105; Vallado §10.2.1, p. 747 |
| cloud.10 | ρσ₁σ₂ off the diagonal. ρ = 1 and −1 are the limits (lesson). | NFBP §2.1.1, p. 11, Eq. (2.5); Vallado §10.2.1, p. 747 |
| cloud.12 | The semi-major axis and c_D are highly correlated, because drag depends on the altitude. | Vallado §10.2.1, p. 747 |
| cloud.13 | Error ellipsoid from the eigenvectors and eigenvalues of P. The normal density is completely characterised by its mean and covariance. | Vallado §10.2.1, p. 747; NFBP App. A, p. 105 |
| cloud.15 | Repeats cloud.9 and cloud.10. | NFBP App. A, p. 105 |
| turn.1 | The covariance can be transformed to other coordinate systems. | Vallado §10.2.1, p. 747 |
| turn.3 | Substitute y = m x + b into the definition and take m out of the expectation. | Vallado §10.2.1, p. 746, Eq. (10-8); M&C Example 12.4, p. 460 |
| turn.4 | P_y = m P_x mᵀ. | Vallado §10.2.1, p. 746, Eq. (10-8); M&C Example 12.4, p. 460 |
| turn.8 | The constant b cancels in the covariance and moves the mean. | Vallado §10.2.1, pp. 745–746; M&C §12.3.2, p. 452 |
| turn.9 | The derivation uses only the expectation of a linear map. | M&C Example 12.4, p. 460 |
| trust.1 | x̂ = (HᵀR⁻¹H)⁻¹HᵀR⁻¹y. | M&C §12.3.2, p. 452, Eq. (12.81) |
| trust.2 | x̂ = x_true + (HᵀR⁻¹H)⁻¹HᵀR⁻¹v. The step works for any W. | M&C §12.3.2, p. 452, Eq. (12.83) |
| trust.3 | v has zero mean, so the estimate is unbiased. | M&C §12.3.2, p. 452 |
| trust.4 | E[vvᵀ] = R leads to the covariance. | M&C §12.3.4, p. 456, Eqs. (12.101)–(12.102) |
| trust.5 | P = (HᵀR⁻¹H)⁻¹. | M&C §12.3.4, p. 456, Eq. (12.102) |
| trust.6 | P doesn't depend on the observations. | M&C §12.3.4, p. 456 |
| trust.7 | The performance can be evaluated before any measurement is taken. | M&C §12.3.4, p. 456 |
| trust.8 | The formula assumes E[v] = 0 and E[vvᵀ] = R. That a broken sensor breaks this is our own remark. | M&C §12.3.4, p. 456 |
| trust.9 | Cramér–Rao inequality for unbiased estimates. Least squares with Gaussian noise reaches it (efficient). | M&C §12.3.4, pp. 454–456, Eqs. (12.98)–(12.102) |
| trust.10 | F = HᵀR⁻¹H is the Fisher information matrix. | M&C §12.3.4, p. 456, Eq. (12.100) |
| trust.14 | P⁻¹ of the new step = P⁻¹ of the old step + HᵀR⁻¹H. | M&C §12.3.3, p. 453, Eq. (12.86) |
| trust.15 | In Example 12.4, the small angle between the two vectors makes one error ten times larger. The strips are our own example. | M&C Example 12.4, p. 461 |
| trust.16 | Two body vectors 5.74° apart: the yaw errors are an order of magnitude larger than roll and pitch. | M&C Example 12.4, pp. 459–461 |
| make.1 | Realizations of measurement noise v ~ N(0, R). | NFBP App. A, p. 105, Eq. (A.3) |
| make.2 | z ~ N(0, I) from the normal random number generators. | NFBP App. A, pp. 105–106, Eq. (A.5) |
| make.4 | Cholesky: a symmetric matrix is a lower triangular matrix times its transpose, a "matrix square root". | NFBP App. A, p. 105, Eq. (A.4); M&C §12.3.6, p. 462 |
| make.6 | If P is only non-negative definite, the Cholesky factorization doesn't exist. | NFBP App. A, p. 106, Eq. (A.7) |
| make.7 | P = V D Vᵀ with eigenvectors and eigenvalues. | NFBP App. A, p. 106, Eqs. (A.7)–(A.8); Vallado §10.2.1, p. 747 |
| digits.7 | cond(H) = ‖H‖ ‖H†‖. | Ipsen 2025, §1.3, p. 4 |
| digits.8 | cond(HᵀH) = cond(H)². Numerically singular in double precision once cond(H) ≥ 10⁷. | Ipsen 2025, §1, p. 1 |
| digits.10 | Thin QR factorization, QᵀQ = I. | Ipsen 2025, §1, p. 1; §4, p. 11 |
| digits.11 | QR and SVD are the preferred direct methods. cond(R₁) = cond(H), because Q₁ has orthonormal columns. | Ipsen 2025, §1, p. 1 |
| digits.14 | Scaling the variables is one of the precautions in the quoted report. Counting from the first measurement is our own advice. | NFBP §7.1, p. 64 |
| digits.15 | Bierman and Thornton, JPL report 1976, quoted in NFBP: practitioners who will switch if and when numerical problems occur are like a smoker who promises to stop when symptoms are detected. The lecture paraphrases it. | NFBP §7.1, pp. 63–64 |
| digits.16 | The Potter square root factorization was used in the on-board Apollo navigation filters. | NFBP §7.1, p. 63 |
| digits.17 | Repeats digits.8, digits.10 and digits.14. | Ipsen 2025, §1, p. 1; NFBP §7.1, p. 64 |
| orbit.2 | Nonlinear observation model y = h(x_true) + v. The three lighthouses are our own example. | M&C §12.3.5, p. 456, Eq. (12.103) |
| orbit.3 | With a nonlinear h, a closed-form solution isn't possible in general. | M&C §12.3.5, p. 456 |
| orbit.5 | A first estimate x_c and a first-order Taylor series. H = ∂h/∂x at x_c. | M&C §12.3.5, p. 457, Eqs. (12.105)–(12.107) |
| orbit.6 | Residual before the correction, and the correction from least squares. | M&C §12.3.5, p. 457, Eqs. (12.109)–(12.111) |
| orbit.7 | The algorithm repeats until the change is small. | M&C §12.3.5, p. 458, Fig. 12.8 |
| orbit.8 | Gauss method, differential correction. Nonlinear least squares is the general problem in orbit determination. | M&C §12.3.5, p. 459; Vallado §10.2, p. 734 |
| orbit.9 | A fairly accurate first estimate is needed. Convergence isn't guaranteed otherwise. | M&C §12.3.5, p. 459; Example 12.4, p. 461 |
| recap.1 | Repeats noise.2 and marble.9. | M&C §12.3.1, p. 451; Vallado §10.2, p. 735 |
| recap.2 | Repeats weight.10. | M&C §12.3.2, p. 452, Eq. (12.81) |
| recap.3 | Repeats turn.4, trust.5 and trust.7. | Vallado §10.2.1, p. 746, Eq. (10-8); M&C §12.3.4, p. 456, Eq. (12.102) |
| recap.4 | Repeats digits.8 and digits.10. | Ipsen 2025, §1, p. 1 |
| recap.7 | Sequential least squares updates the last estimate with a new measurement. NASA has used Kalman filters since the days of Gemini and Apollo. | M&C §12.3.3, p. 453; NFBP p. v |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| marble.5 | seventh-order polynomial through the points: 69 at x = 9 and 427 at x = 10 | the data |
| marble.13 | J = 20 (y = 3), 7 (y = x/2), 3 (y = 1 + x/2) | the data |
| solve.6 | J = 1.33, y(10) = 6.7 | the data |
| weight.8 | σ = 0.5 for seven points, σ = 2 for point 7: slope 0.73 | weighted normal equations |
| cloud.2 to cloud.6 | 400 fits with noise of σ = 0.5. Correlation of a and b: −36/√(8·204) = −0.89 | normal equations |
| cloud.9, cloud.10 | σ = 2 m and 1 m, ρ = 0.6: P = [4, 1.2; 1.2, 1] m² | the definition |
| turn.6, turn.7 | turned by 30°: [4.29, −0.70; −0.70, 0.71] m², σ = 2.07 m and 0.84 m, ρ = −0.40 | A P Aᵀ |
| trust.14 | directions 0°, 75°, 130° with σ = 0.5, 1, 2 m: the third strip makes the ellipse 9 % smaller (area) | P⁻¹ adds |
| trust.15 | σ = 0.2 m, 90° and 10° apart: the long axis grows from 0.20 m to 1.62 m | the same |
| make.7 | ρ = 1: eigenvalues 5 and 0 m² | the definition |
| digits.4 to digits.6 | clock at 100 000 000 s: Σx² = 80 000 007 200 000 204, stored as ...208. 8Σx² − (Σx)² = 384 instead of 336, slope 0.583. At 200 000 000 s it is 0 | IEEE double precision, one operation after the other |
| digits.12 | QR (Gram–Schmidt, twice) with the same numbers: 0.667 | the same |
| orbit.7 | stations at (0, 0), (10, 0), (3, 8) km, distances 7.3, 5.6, 5.1 km, first guess (2, 1) km: steps of 4.09 km, 1.08 km, 34 m, 0.35 m | Gauss method |

## Pictures

The bowl (marble.14) shows the shape only. The orbit of Ceres, the arc of 9° and the position in December (open.1, open.2) are sketches.

## Not shown on purpose

The variance of a x₁ + b x₂ (D1), the fused estimate of two measurements of one number (D2), the map from standard normals to samples of N(m, P), a numeric Cholesky factor, the standard deviation of an average, the variance of a fitted slope, the condition number of HᵀH for a given one of H, what is left when H = Q₁R₁ is put into the normal equations, P from R₁, and the share of points inside a two-sigma ellipse. The questions of "Check yourself" aren't answered.

M&C p. 459 calls R semi-definite and its eigenvalues positive. The lecture follows NFBP p. 106: a semi-definite P has eigenvalues of zero and no Cholesky factor.
