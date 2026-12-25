# m05.L4 Tuning, consistency and smoothing: claims table (v7)

Lecture: `L4_consistency.py`, script: `L4_consistency.script.md` (115 passages, 57 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**NFBP** = J. R. Carpenter, C. N. D'Souza (eds.), "Navigation Filter Best Practices", NASA/TP-2018-219822, 2018.
**Chen et al. 2018** = Z. Chen, C. Heckman, S. Julier, N. Ahmed, "Weak in the NEES?: Auto-tuning Kalman Filters with Bayesian Optimization", FUSION 2018, arXiv:1807.08855.
**Chen et al. 2023** = Z. Chen, H. Biggie, N. Ahmed, S. Julier, C. Heckman, "Kalman Filter Auto-tuning through Enforcing Chi-Squared Normalized Error Distributions with Bayesian Optimization", arXiv:2306.07225v1, 2023.
**Åström and Murray** = K. J. Åström, R. M. Murray, "Feedback Systems", chapter 8 (output feedback). Second edition, version v3.1.5 (2020-07-24), fbsbook.org.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Relative navigation of the Shuttle, early seventies: underweighting, for very precise measurements that come early, while the state uncertainty is still large. | NFBP §4.1, pp. 33–34 |
| open.2 | A large initial covariance and a precise measurement make the covariance shrink quickly, while the real error doesn't follow. | NFBP §4.1, pp. 33–34 |
| open.3 | The filter "begins to ignore new measurements". | NFBP §4.1, p. 34 |
| honest.3 | Consistency conditions: the error has zero mean, and its covariance is P. | Chen et al. 2018, §II.A–B, p. 2, Eqs. (11)–(12) |
| honest.4 | A consistent filter is aware of how wrong it could actually be. | Chen et al. 2018, §II.A–B, p. 2 |
| honest.7 | Repeats honest.3. | Chen et al. 2018, §II.A–B, p. 2 |
| ruler.6 | Whitening: b = P^(−1/2) e has a covariance equal to the identity. | Chen et al. 2023, §III.A, p. 6, Eqs. (9)–(10) |
| ruler.7 | eᵀP⁻¹e = bᵀb, the sum of the squared components. | Chen et al. 2023, §III.A, p. 6, Eqs. (7)–(10) |
| ruler.8 | Definition of the normalized estimation error squared. | Chen et al. 2023, §III.A, p. 6, Eq. (7) |
| ruler.10 | Independent components with unit variance, so the mean is the number of states. | Chen et al. 2023, §III.A, p. 6, Eqs. (10)–(11) |
| ruler.11 | Definition and mean value. | Chen et al. 2023, §III.A, p. 6, Eqs. (7), (11) |
| hundred.3 | χ² distribution with as many degrees of freedom as there are states. | Chen et al. 2023, §III.A, p. 6, Eqs. (10)–(11) |
| hundred.5 | Monte Carlo runs with a truth model, averaged at each time step. | Chen et al. 2023, §III.B, p. 7, Eq. (12); Chen et al. 2018, §II.B, p. 2 |
| hundred.8 | Upper and lower bounds for the average at a given probability. The numbers are computed. | Chen et al. 2018, §II.B, p. 3; Chen et al. 2023, §III.B, p. 7, Eq. (14) |
| hundred.10 | The filter is declared consistent if the average stays inside the bounds with the given probability. | Chen et al. 2018, §II.B, p. 3; Chen et al. 2023, §III.B, p. 7, Eq. (14) |
| hundred.11 | With more runs the variation of the average gets smaller, and the bounds get tighter. | Chen et al. 2023, §III.B, p. 7 |
| hundred.12 | Repeats hundred.5 and hundred.8. | Chen et al. 2023, §III.B, pp. 6–7 |
| sure.3 | Average above the bound: the covariance is too small. | Chen et al. 2023, §III.B, p. 7; Chen et al. 2018, §II.B, p. 3 |
| sure.4 | "Optimistic", overconfident. "Filter smugness" is the word of NFBP §2.3.2. | Chen et al. 2023, §III.B, p. 7; NFBP §2.3.2, p. 27 |
| sure.5 | Average below the bound: "pessimistic", the covariance is too large. | Chen et al. 2023, §III.B, p. 7; Chen et al. 2018, §II.B, p. 3 |
| sure.9 | Tuning: choose the noise so that the consistency conditions hold. | Chen et al. 2018, §II.B, p. 2 |
| sure.10 | Repeats sure.3 and sure.5. | Chen et al. 2023, §III.B, p. 7 |
| flight.1 | NEES needs the true state, so it can only be computed in simulation or with an external validation system. | Chen et al. 2023, §III.A, p. 6 |
| flight.3 | Innovation and its covariance, and the squared ratio of the two. | NFBP §9.1, p. 93, Eqs. (9.1)–(9.2); Chen et al. 2023, §III.A, p. 6, Eq. (8) |
| flight.4 | Definition of NIS and its mean, the number of measurements. | Chen et al. 2023, §III.A, p. 6, Eqs. (8), (11) |
| flight.5 | In flight, the average over the runs is replaced by an average over time (ergodicity). | Chen et al. 2018, §II.B, p. 2, footnote 1 |
| flight.9 | The innovations of a consistent filter are uncorrelated in time. | Chen et al. 2018, §II.A, p. 2, Eqs. (13)–(15) |
| flight.11 | Measurement editing: compare the squared ratio with a threshold. | NFBP §9.1, p. 93, Eq. (9.2) |
| flight.14 | Repeats flight.1, flight.3 and flight.9. | Chen et al. 2023, §III.A, p. 6; Chen et al. 2018, §II.A–B, p. 2 |
| lost.3 | As the covariance decreases, more weight is placed on the previous estimate, and the correction by the residual gets smaller. | M&C §12.3.3, p. 454 |
| lost.7 | p. 450: filters may be prone to divergence. p. 454: see lost.3. | M&C §12.3.1, p. 450; M&C §12.3.3, p. 454 |
| lost.8 | Process noise "gives the filter a fading memory". | M&C §12.3.7, p. 463 |
| lost.10 | Underweighting: the cause is the neglected second-order part of the measurement update. Used on the Shuttle and on Orion (EFT-1). | NFBP §4.1, pp. 33–34 |
| lost.11 | Repeats sure.4 and lost.3. | NFBP §2.3.2, p. 27; M&C §12.3.3, p. 454 |
| blind.3 | One vector observation: the rotation about this vector is not observable. | M&C §5.6.1, p. 213, Eq. (5.140) |
| blind.4 | Eigenvalues of the Fisher information matrix for one vector: 0, σ⁻², σ⁻². The eigenvector of the zero is the vector itself. | M&C §5.6.1, p. 213, Eq. (5.140) |
| blind.6 | A constant without process noise keeps its variance if no measurement sees it. With process noise (random walk), the variance grows. | NFBP §5.1.1, pp. 41–42; NFBP §5.2.1, pp. 43–44 |
| blind.8 | Outputs at the following steps: H x, H F x, H F² x, … (Åström and Murray derive it in continuous time with A). | Åström and Murray §8.1, p. 8-3; NFBP §1.1.3, p. 4, Eq. (1.25) |
| blind.9 | Observability matrix. | NFBP §1.1.3, p. 4, Eq. (1.25) |
| blind.10 | Observable if the observability matrix has full rank. | Åström and Murray §8.1, p. 8-3, Theorem 8.1; NFBP §1.1.3, p. 4, Eq. (1.25) |
| blind.12 | Two vectors that aren't parallel: no zero eigenvalue, fully observable. | M&C §5.6.1, p. 213, Eq. (5.141) |
| blind.13 | Repeats blind.9 and blind.10. | NFBP §1.1.3, p. 4, Eq. (1.25); Åström and Murray §8.1, p. 8-3 |
| settle.1 | Autonomous system: the covariance reaches a steady state (algebraic Riccati equation). | M&C §12.3.7.1, p. 466 |
| settle.5 | The gain is then constant. NFBP: a steady state is reached if the system is detectable. | M&C §12.3.7.1, p. 466; NFBP §1.1.3, p. 4 |
| settle.7 | The conditions of the steady state: time-invariant and detectable. | NFBP §1.1.3, p. 4 |
| back.6 | The fixed-interval smoother of Rauch, Tung and Striebel. NFBP gives the year 1965. | M&C §12.3.7.3, p. 468; NFBP Ch. 10, p. 95 |
| back.7 | The backward pass starts with the last estimate of the filter. | M&C §12.3.7.3, p. 468, Eq. (12.138) |
| back.8 | Backward pass. Forward estimates and covariances must be stored, measurements need not. | M&C §12.3.7.3, p. 468, Eq. (12.139) |
| back.9 | Gain, state and covariance of the backward pass. M&C write a script K for the gain, the lesson writes C. | M&C §12.3.7.3, p. 468, Eq. (12.139) |
| back.12 | Start value of the backward pass. The covariance of the smoother is never larger than the one of the filter. | M&C §12.3.7.3, p. 468, Eq. (12.138) |
| back.13 | Not for real time. NFBP: best estimated trajectories and tuning. M&C §6.2.2: gyro calibration with this smoother. | M&C §12.3.7.3, p. 468; NFBP Ch. 10, p. 95; M&C §6.2.2, p. 246 |
| back.14 | NFBP: numerical difficulties of the RTS form, recommends the form with a forward and a backward filter (Fraser and Potter). | NFBP Ch. 10, p. 95 |
| back.15 | Repeats back.6. | M&C §12.3.7.3, p. 468 |
| recap.1 | Repeats honest.3 and flight.9. | Chen et al. 2018, §II.A–B, p. 2, Eqs. (11)–(15) |
| recap.2 | Repeats chapters 2 to 5. | Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (7)–(14) |
| recap.3 | Repeats lost.3 and lost.8. | M&C §12.3.3, p. 454; M&C §12.3.7, p. 463 |
| recap.4 | Repeats blind.9 and back.6. | NFBP §1.1.3, p. 4, Eq. (1.25); M&C §12.3.7.3, p. 468 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| hundred.1, hundred.2 | one flight of an honest filter: 2.0, 0.7, 1.4, …, 7.1 near the end | simulation, fixed seed: constant velocity, Δt = 1 s, q = 0.1 m²/s³, R = 1 m², P₀ = diag(10, 1), 50 steps |
| hundred.3, hundred.4 | 5,100 values of 100 flights. P(χ² > 6) = 5.0 % for two states, 2.5 of 50 steps | χ² distribution, simulation |
| hundred.8, hundred.10 | 95 % band of the average for two states and 100 flights: 1.63 to 2.41. 2 of 51 averages lie outside | χ² distribution, simulation |
| hundred.11 | the same band for 10, 100 and 1,000 flights | χ² distribution |
| sure.3, sure.5 | the filter believes a quarter of the wind: average 4.6. Four times the wind: 1.3 | simulation, 100 flights |
| flight.6, flight.10 | average NIS over 4,000 steps: 1.0, 1.4, 0.8. Lag-1 correlation: 0.0, and 0.5 for a wind that is ten times too weak | simulation, fixed seed |
| lost.5 | wind believed 1,000 times too weak: largest error 11.3 m in 150 s, 2σ of the filter 0.73 m at the end | simulation, fixed seed |
| lost.9 | weights of 20 measurements in a filter for one number, with q/R = 0.15 and with q = 0 | K_i ∏(1 − K_j) |
| back.3, back.10 | q = 0.02 m²/s³, no measurement in steps 20 to 35: σ of the filter 6.9 m at the end of the tunnel, σ of the smoother 1.2 m in the middle | covariance equations |

## Pictures

Sketches without data: the two curves of open.2, the balance in settle.4, the saw teeth of settle.1 to settle.3 (no numbers on the axes), the ellipses of chapters 2 and 7.

## Not shown on purpose

A NEES value worked out from a given two-dimensional error and P, the number of degrees of freedom of the sum over the flights (the lecture asks for it), the rank or the null direction of a concrete state space model, the solution of the steady state balance (D7), numbers of a scalar smoother step. From "Check yourself": the case of a wrong average NEES isn't worked.
