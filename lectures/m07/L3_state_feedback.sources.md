# m07.L3 State feedback: claims table (v7)

Lecture: `L3_state_feedback.py`, script: `L3_state_feedback.script.md` (99 passages, 47 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition (fbswiki.org). Page numbers are chapter-page.
**Kashyap** = M. Kashyap, L. Lessard, "Guaranteed Stability Margins for Decentralized Linear Quadratic Regulators", arXiv:2304.07576.
**Müllhaupt** = Ph. Müllhaupt, "A quotient framework for single-input pole placement and associated algorithms", arXiv:2311.05750.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.5 | Balance systems: Segway, rocket, cart with a pendulum (Figure 3.6). | FBS §3.2, Example 3.2, p. 3-12 |
| all.2 | u = −Kx (without the reference term k_f r). | FBS §7.2, p. 7-10, Eq. (7.10) |
| all.4 | The negative sign is a convention. Kashyap and Lessard write u = Fx. | FBS §7.2, p. 7-10 |
| all.5 | dx/dt = (A − BK)x. | FBS §7.2, p. 7-10, Eq. (7.11) |
| all.6 | The eigenvalues of A − BK decide the motion. | FBS §7.2, p. 7-11 |
| reach.2 | Cart with two equal pendula and one input. | FBS §7.1, p. 7-6, Fig. 7.3 |
| reach.3 | Two identical systems with the same input cannot be made to do something different. | FBS §7.1, p. 7-6 |
| reach.4 | The book says "reachable", the lesson "controllable". | FBS §7.1, p. 7-4 |
| reach.6 | Reachable if and only if [B AB … A^{n−1}B] has full rank. | FBS §7.1, p. 7-4, Eq. (7.3), Theorem 7.1 |
| reach.7 | As reach.3. The rank of the example (2 of 4) is computed. | FBS §7.1, p. 7-6 |
| reach.10 | The size of the input can be very large. The numbers are from the simulation. | FBS §7.1, p. 7-4 |
| reach.11 | Stabilizable if and only if the unreachable part is stable. | FBS §14.1, pp. 14-2 to 14-3 |
| places.2 | Eigenvalue assignment by state feedback. The coefficients are real, so complex poles come in pairs. | FBS §7.2, p. 7-15, Theorem 7.3 |
| places.3 | One input: the solution is unique (§1). Ackermann's formula is Theorem 2. | Müllhaupt §1, p. 4; §3, p. 15, Theorem 2 |
| places.4 | K = e_nᵀ W_c⁻¹ Φ(A), Φ is the desired characteristic polynomial. | Müllhaupt §3, p. 15, Theorem 2, Eq. (2) |
| places.5 | Ackermann's formula can be used for numeric computations. For high order, "place" is better conditioned. | FBS §7.2, p. 7-15 |
| places.7 | Large eigenvalues need large control signals. The factors 4 and 8.5 are computed. | FBS §7.3, p. 7-22 |
| places.8 | Input "almost three times the force of gravity at its peak". The redesign is slower by about a factor of 3. | FBS §7.3, Example 7.7, pp. 7-23 to 7-24 |
| places.9 | It can be difficult to decide where to place the eigenvalues, especially for systems of higher dimension. | FBS §7.3, p. 7-24 |
| price.3 | J = ∫(xᵀQx + uᵀRu)dt. The book writes Q_x and Q_u. | FBS §7.5, p. 7-28, Eq. (7.29) |
| price.4 | Diagonal weights describe how much each state and input (squared) contributes. | FBS §7.5, pp. 7-28 to 7-29 |
| price.6 | K = R⁻¹BᵀP with the algebraic Riccati equation. | FBS §7.5, p. 7-28, Eqs. (7.30) and (7.33) |
| price.7 | The optimal cost is xᵀSx (Exercise 7.17). Unique stabilizing solution (Proposition 1). | FBS Exercise 7.17, p. 7-36; Kashyap §2, p. 2, Proposition 1 |
| price.8 | Linear quadratic regulator. | FBS §7.5, p. 7-28 |
| price.10 | A higher weight of the input makes the response more sluggish. The numbers are from the simulation of the cart. | FBS §7.5, p. 7-30, Fig. 7.13 |
| price.11 | Bryson's rule: inverse squares of the maxima. | FBS Exercise 7.16, p. 7-36 |
| price.13 | Then modify the elements to obtain a compromise. | FBS Exercise 7.16, p. 7-36 |
| walk.3 | The force is negative at first (caption of Figure 7.11). | FBS §7.3, p. 7-24, Fig. 7.11 |
| gift.3 | Kalman inequality for one input: |1 − L| ≥ 1 with L = F(sI − A)⁻¹B, so |1 + K(sI − A)⁻¹B| ≥ 1. | Kashyap §2, p. 2, Eq. (2) |
| gift.4 | Gain margin from ½ to ∞, phase margin 60°. FBS: at least 60° and infinite gain margin. | Kashyap §2, p. 2; FBS §13.4, p. 13-23 |
| gift.5 | Seemingly reasonable pole placement can lead to loops that are not robust. | FBS §14.5, pp. 14-20 to 14-21 |
| gift.6 | As gift.5. The distance is computed. | FBS §14.5, pp. 14-20 to 14-21 |
| wind.2 | Without integral action, the correct steady state needs an exact calibration. | FBS §7.4, p. 7-24 |
| wind.3 | dz/dt = y − r as an additional state. | FBS §7.4, p. 7-25, Eq. (7.26) |
| wind.4 | u = −Kx − k_i z. | FBS §7.4, p. 7-25, Eq. (7.27) |
| wind.5 | Constant disturbances are compensated. The numbers are from the simulation. | FBS §7.4, pp. 7-25 to 7-26 |
| wind.7 | At equilibrium dz/dt = 0, so y = r, whatever A, B and K are. | FBS §7.4, p. 7-25 |
| guess.3 | dx̂/dt = Ax̂ + Bu + L(y − Cx̂). | FBS §8.2, p. 8-7, Eq. (8.8) |
| guess.4 | L(y − Cx̂) is proportional to the difference between the observed and the predicted output. | FBS §8.2, p. 8-7, Eq. (8.8) |
| guess.6 | de/dt = (A − LC)e. | FBS §8.2, p. 8-7 |
| guess.7 | Duality: A ↔ Aᵀ, B ↔ Cᵀ, K ↔ Lᵀ. | FBS §8.2, pp. 8-7 to 8-8, Eq. (8.9) |
| guess.9 | If the system is observable, the characteristic polynomial of the error can be chosen. | FBS §8.2, p. 8-8, Theorem 8.2 |
| guess.11 | The Kalman filter has the same structure as this observer, its gain comes from an optimization. | FBS §13.4, p. 13-23 |
| both.2 | Closed loop in the coordinates (x, e). The book calls the matrix block diagonal, it is block triangular. | FBS §8.3, p. 8-12, Eq. (8.18) |
| both.3 | The characteristic polynomial is the product of the two. | FBS §8.3, pp. 8-12 to 8-13, Theorem 8.3 |
| both.4 | LQG = linear quadratic control with a Kalman filter. | FBS §13.4, p. 13-23 |
| both.6 | No guaranteed margins for LQG compensators (J. C. Doyle 1978, cited there). | Kashyap §2, p. 3; FBS §13.4, p. 13-23 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| all.8 | broom of 1 m (point mass, 9.81 m/s²): doubling time ln 2/√(g/l) = 0.22 s; from 5° the lean stays below 0.5° after 1.9 s | matrix exponential |
| reach.7, reach.9, reach.10 | rank 2 of 4 for equal brooms; second broom 50 % shorter: at most 3.9°, 10 % shorter: 21°, peak push 6.5 times as large (same prices Q = I, R = 1) | rank and matrix exponential |
| places.7 | stick with poles at 1 and 4 (damping 0.7): settling time ratio 4.0, peak push ratio 8.5 | closed form |
| price.10 | cart of 1 m: 5 % band after 0.92 s (R = 0.01) and 2.9 s (R = 1), peak push ratio 10 | Riccati equation |
| price.12, price.13 | Q = diag(1/(10°)², 0, 1/0.3², 0), R = 1/5²; peak push 8.6 m/s² from 5° | simulation |
| walk.4, walk.5 | hand to −15 cm, lean 10.7°, then −4.7°; the gain on the place of the hand has the sign that pushes away from home | simulation |
| gift.2, gift.6 | shortest distance to −1: 1.00 (LQR), 0.23 (poles at −0.5 ± 0.5j and −1 ± 1j) | frequency response |
| wind.2, wind.5 | cart with R = 1: 0.50 m and 1.00 m off; with the integral 0.18 m, below 2 cm after 4.8 s | simulation |
| guess.10, both.5 | sensors: angle and place of the hand; observer poles 3 times the controller poles; error of the guess below 2 % after 0.95 s; phase margin 61° and 23° | matrix exponential, frequency response |

## Pictures

Sketches without data: hand, brooms, rocket, person, cars, satellite. In p_all_7 the poles belong to a stick in scaled units (poles ±1 without control). In p_both_3 the poles of the broom are computed, but their imaginary parts are drawn at 45 % of their size. In p_walk_4, the hand and the broom move as in the simulation.

## Not shown on purpose

Any gain K or L as numbers, a determinant of a controllability matrix (drills). The gain and the pole of the scalar LQR problem (D5). The augmented matrices (notebook). What happens when only the angle of the rod is measured (question of the lesson). The slowest pole of a loop with an observer (drill). The entries of A and B (D1, drill).
