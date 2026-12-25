# m08.L4 Batch orbit determination: claims table (v7)

Lecture: `L4_batch_od.py`, script: `L4_batch_od.script.md` (97 passages, 42 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | GEOS-III observed from Kaena Point (Hawaii) on 29 January 1995, first ten observations. 1σ of 270, 201 and 328 m, "for a total of 470 m". | Vallado §10.4, Example 10-4, pp. 769–771 |
| open.2 | Phillips Laboratory used 30 to 50 observations per pass from a single station, giving about 10 m. The main differences come from precise propagation formulas and the quantity of data. | Vallado §10.4, Example 10-4, p. 772 |
| car.5 | The marble example of the book: many observations with errors, and a model that fits them "as well as possible" (least squares). | Vallado §10.2, p. 734 |
| see.3 | Algorithm 26: ρ is the length of the slant-range vector. | Vallado §4.4, Algorithm 26, p. 260 |
| see.4 | Algorithm 26: slant-range vector = r − r_site. The lesson writes R for r_site. | Vallado §4.4, Algorithm 26, p. 260 |
| see.6 | Algorithm 26: the range rate is the projection of the relative velocity on the line of sight. The ambulance is a picture of the author. | Vallado §4.4, Algorithm 26, p. 260 |
| see.7 | Algorithm 26: ρ̇ = ρ · ρ̇_vec / ρ with ρ̇_vec = v − v_site. | Vallado §4.4, Algorithm 26, p. 260 |
| see.8 | Eq. (6-14), v = ω⊕ × r_site. The value 311 m/s is computed. | Vallado §6.4, Eq. (6-14), p. 339 |
| see.12 | A delay of the signal increases the uncertainty of the range (p. 246). Errors of the site and sensor biases go into the orbit (pp. 827–828). | Vallado §4.2.1, p. 246; §10.8.5–10.8.6, pp. 827–828 |
| tiny.5 | Y = X + δx and δx = Φ(t, t₀) δx₀. | Vallado §10.6, Eqs. (10-23) and (10-26), p. 779 |
| tiny.6 | Φ is the error state transition matrix, the partial derivatives of the state at t with respect to the state at t₀. | Vallado §10.6, Eq. (10-26), p. 779 |
| tiny.9 | The two trajectories must stay close, so that the higher-order terms can be neglected. | Vallado §10.6, pp. 779–780 |
| tiny.10 | Φ̇ = F Φ and Φ(t₀, t₀) = I. The lesson writes A for F. | Vallado §10.6, Eqs. (10-25) and (10-27), pp. 779–780 |
| tiny.11 | The matrix for two-body motion has zero blocks, the identity block and the partials of the acceleration, which depend only on the position. The elements are not shown (D5). | Vallado §10.7, p. 805 |
| tiny.13 | Φ is often obtained by integrating its equation along with the equations of motion. | Vallado §10.6, p. 780 |
| tiny.15 | Finite differences: six additional trajectories, one for each component of the state. The remark about the size of the nudge is from the lesson. | Vallado §10.4.1, p. 763 |
| tiny.16 | A symplectic map satisfies MᵀJM = J, therefore det M = 1. Hamiltonian flows preserve the volume in phase space (Liouville). | Cunningham, Margolis and Woffinden, AAS 26-795, Eqs. (9)–(11), p. 4 |
| vote.2 | The partials relate observations at many times to a state vector at one epoch. | Vallado §10.4.1, p. 762 |
| vote.3 | ∂observations/∂X, called H in the book and H with a tilde in the lesson. No element is shown (D6). | Vallado §10.4.1, Eq. (10-16), p. 763 |
| vote.4 | Eq. (10-16), A = HΦ. The lesson writes H_k = H̃_k Φ(t_k, t₀). | Vallado §10.4.1, Eq. (10-16), p. 763 |
| vote.6 | The weights are 1/σ² of each type of observation. | Vallado §10.4, p. 771 |
| vote.7 | Eq. (10-14) with the weighting matrix W. The lesson uses W_k = R_k⁻¹. | Vallado §10.3, Eq. (10-14), p. 757 |
| vote.8 | The goal is to minimise the sum of the squared residuals. | Vallado §10.3, p. 756 |
| vote.9 | Eq. (10-14), right side AᵀWb̃. | Vallado §10.3, Eq. (10-14), p. 757 |
| vote.10 | Eq. (10-14), AᵀWA. The name information matrix is from the lesson. | Vallado §10.3, Eq. (10-14), p. 757 |
| again.2 | The equation is approximate (truncated Taylor series), so we iterate. Steps 1 to 7 of the general form. | Vallado §10.3, p. 756 |
| again.3 | "Because we're correcting the state on each iteration, this process is termed differential correction." | Vallado §10.3, p. 756 |
| again.4 | In practice, the changes to the state rarely become identically zero. | Vallado §10.3, p. 756 |
| again.5 | Eq. (10-13), stop when the RMS stops changing. Eq. (10-18), the weighted RMS, with n_meas = 2 here. | Vallado §10.3, Eq. (10-13), p. 757; §10.4, Eq. (10-18), p. 768 |
| again.9 | "We seldom require more than six or seven iterations" with a satisfactory initial estimate. | Vallado §10.3, p. 757 |
| again.11 | Without a nominal state near the minimum, the iteration may diverge. | Vallado §10.3, p. 756 |
| trust.2 | P = (AᵀWA)⁻¹ is the covariance matrix. | Vallado §10.3, Eq. (10-14), p. 757 |
| trust.4 | See trust.5. | Vallado §10.3, p. 757 |
| trust.5 | The covariance is not dependent on actual data. Covariance analysis is often done as part of mission planning. | Vallado §10.3, p. 757 |
| trust.7 | These values are accurate only if the models match reality. | Vallado §10.3, p. 757 |
| trust.8 | Eq. (10-18), each residual divided by its σ. "Near 1" is from the lesson. | Vallado §10.4, Eq. (10-18), p. 768 |
| trust.10 | ε = eᵀP⁻¹e (NEES). For a tuned filter it is χ² distributed. | Chen et al., arXiv 1807.08855, Eq. (18), p. 2; Chen et al., arXiv 2306.07225, Eqs. (7), (10), (11), p. 6 |
| trust.11 | E[ε] ≈ n_x, here 6. | Chen et al., arXiv 2306.07225, Eq. (11), p. 6 |
| trust.12 | A site that is off by 500 m puts at least this error into the orbit, unless it is picked up (p. 827). Even a perfect state degrades through force model errors (p. 825). | Vallado §10.8.4, p. 825; §10.8.5, p. 827 |
| enough.3 | The covariance indicates the observability from the available data.  With a short fit span the data may be insufficient (p. 816). | Vallado §10.3, p. 757; §10.8, p. 816 |
| enough.6 | The covariance indicates observability and is used to evaluate type, amount, quality and distribution of the data. | Vallado §10.3, p. 757 |
| enough.8 | The longer the fit span, the greater the potential error of the propagation. A "correct" fit span is difficult to find. | Vallado §10.8, p. 816 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| car.4, car.5 | 30 m + 25 m/s · t with 6 m of noise (13 points, fixed seed): two points give 26.3 m/s and 76 m of error after 60 s, the best line is wrong by 0.1 m/s and 4 m | normal equations |
| car.6, vote.4 | after 60 s: 1 m per 1 m of the start, 60 m per 1 m/s | arithmetic |
| car.7, car.8 | against the guess 0 m and 20 m/s: 30 m at the start, 319 m at the end, 4.9 m more in each second | arithmetic |
| see.1, see.2 | circle at 500 km, 51.6°, station at 48° latitude, more than 10° above the horizon, every 30 s, 12 h: 94.6 min per round, 6 passes of 3 to 7 min, 75 moments | flight integrated |
| see.5, see.8 | 7.6 km/s, station 311 m/s | arithmetic |
| see.9 | third pass: range 1635, 594, 1534 km, range rate −6.5 to +6.4 km/s | flight integrated |
| tiny.3 | start 100 m further outside, same velocity: 1888 m after one round | two flights |
| tiny.8 | error of the straight rule after one round: 26 cm, 26 m, 2.6 km for 100 m, 1 km, 10 km (length of the difference of the vectors) | central differences |
| tiny.16 | det Φ = 1.0000000000 with the 42 equations (lecture run), 1.0000 from nudged flights | both |
| vote.5, vote.6 | noise 10 m and 0.05 m/s: 0.1 and 20 times | arithmetic |
| again.6, again.7 | guess 2.7 km and 2.7 m/s off, largest range error 170 km. RMS 12131, 2408, 2033, 34.0, 2.08, 0.99, 0.99 | Gauss-Newton without Φ |
| again.8, again.9 | the start is wrong by 2.7 km, 48.9 km, 1.7 km, 1.4 km, 4 m | the same |
| again.10, again.11 | five times further (13.5 km): RMS 5.7 · 10⁴, 5.1 · 10⁵, 3.4 · 10⁷ | the same |
| trust.3 | σ 3.9, 4.9, 7.9 m, together 10 m, error 4 m | the same |
| trust.9 | three times the noise: RMS 3.0 | the same |
| trust.11 | 1000 fits (one linear step each): mean NEES 6.02 | projection with QR |
| enough.2, enough.3 | first pass: 7 moments. In the weakest direction, 1 km of the start changes the range by less than 1 m and the rate by about 0.01 m/s | singular vectors |
| enough.5 | σ of the place after 2 to 6 passes: 111, 57, 28, 11, 10 m. Pass 2 comes 1.6 h after pass 1 | the same |

## Pictures

The passes, the ranges and the gap of the two satellites are computed. The residuals in p_trust_8 and p_trust_9 are the real range residuals of the example fits. The cloud in p_tiny_16, the curve in p_tiny_15 and the curves in p_enough_8 are sketches. The numbers in p_open_3 and p_tiny_14 are random.

## Not shown on purpose

No element of G (D5) and none of H with the wave (D6). The page of Vallado that prints the elements of G is cited in the sources, the lecture says only that G has them. No range rate from given vectors, no product of two transition matrices and no weighted mean of two sensors (drills). Not which direction is weakest with one station (prediction for the project), and the direction in p_enough_3 is not named. No answers to the three questions at the end of the lesson. The picture file holds no gravity gradient, no transition matrix, no measurement partials and no fit of an orbit, only results.
