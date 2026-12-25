# m07.L1 Linear systems: claims table (v7)

Lecture: `L1_linear_systems.py`, script: `L1_linear_systems.script.md` (109 passages, 48 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition (fbswiki.org). Page numbers are chapter-page.
**Shi et al.** = H.-J. M. Shi, Y. Xie, M. Q. Xuan, J. Nocedal, "Adaptive Finite-Difference Interval Estimation for Noisy Derivative-Free Optimization", arXiv:2110.06380.
**TM-86382** = J. Iott, R. T. Haftka, H. M. Adelman, "Selecting Step Sizes in Sensitivity Analysis by Finite Differences", NASA TM-86382, 1985.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.2 | Balance systems: a rocket with a gimballed nozzle at the bottom, a person balancing a stick on the hand. | FBS §3.2, Example 3.2, p. 3-12 |
| words.3 | State: the variables that summarize the past for predicting the future. | FBS §3.2, p. 3-14 |
| words.5 | Model dx/dt = f(x, u). | FBS §6.4, p. 6-29, Eq. (6.33) |
| words.6 | Car: mass times acceleration = engine force minus drag. Rolling friction and slope are left out in the lecture. | FBS §4.1, p. 4-3 |
| words.8 | Equilibrium point (x_e, u_e) of the model. | FBS §6.4, p. 6-30 |
| zoom.1 | Drag ½ρC_dA v² with ρ = 1.3 kg/m³, C_d = 0.32, A = 2.4 m². The product is 0.499, spoken as "about one half". | FBS §4.1, p. 4-3 |
| zoom.4 | Linearization around an equilibrium point. | FBS §6.4, p. 6-30 |
| zoom.9 | The linear system approximates the original one near the equilibrium point. | FBS §6.4, p. 6-30 |
| boxes.2 | New variables z = x − x_e, v = u − u_e (δx, δu in the lesson). | FBS §6.4, p. 6-30 |
| boxes.7 | A = ∂f/∂x at the equilibrium: the Jacobian linearization. | FBS §6.4, p. 6-30, Eq. (6.35) |
| boxes.8 | B = ∂f/∂u at the equilibrium. | FBS §6.4, p. 6-30, Eq. (6.35) |
| boxes.9 | dz/dt = A z + B v. | FBS §6.4, p. 6-30, Eq. (6.34) |
| boxes.10 | The pendulum has a second equilibrium. | FBS §5.3, Example 5.7, p. 5-14 |
| boxes.11 | Upright (unstable) and hanging (stable) equilibrium, each with its own approximation. | FBS §5.3, Example 5.7, p. 5-14 |
| nudge.2 | Forward difference. | Shi et al. §1, p. 2, Eq. (1.2) |
| nudge.7 | Truncation error grows with the step. Round-off (condition error) is divided by the step. | TM-86382 pp. 1–2, Eqs. (2) and (3); Shi et al. §2, p. 4, Eq. (2.1) |
| nudge.9 | Central difference, error term φ⁽³⁾h²/6. | Shi et al. §3, p. 9, Eq. (3.11) |
| nudge.11 | The best step balances truncation and condition errors. | TM-86382 p. 3, Eq. (8) |
| modes.3 | Each scalar solution is e^{λt} x(0). | FBS §5.3, p. 5-12 |
| modes.4 | One term for each eigenvalue (distinct eigenvalues). | FBS §5.3, p. 5-12 |
| modes.5 | The λ are the eigenvalues of A. | FBS §5.3, p. 5-12 |
| modes.8 | Positive real part: the exponential grows. The broom is the unstable upright pendulum of Example 5.7 (p. 5-14). | FBS §9.2, p. 9-4, Fig. 9.2 |
| modes.9 | Complex exponent: oscillation, the real part decides between decay and growth. | FBS §9.2, p. 9-4, Fig. 9.2 |
| modes.10 | Theorem 5.1: asymptotically stable if and only if all real parts are strictly negative, unstable if any is strictly positive. | FBS §5.3, p. 5-13, Theorem 5.1 |
| modes.12 | Re λ ≤ 0 is not enough: q̈ = 0 has two eigenvalues at zero and grows linearly. | FBS §5.3, p. 5-13; §6.2, p. 6-11, Proposition 6.3 |
| clock.1 | Discrete-time systems: the state at the times k = 0, 1, 2, … | FBS §3.2, p. 3-14 |
| clock.3 | x_{k+1} = Φ x_k (A_d in the lesson). | M&C §12.1.3, p. 436, Eq. (12.49a) |
| clock.6 | Stable if all eigenvalues lie within the unit circle. | M&C §12.1.3, p. 436 |
| clock.7 | F with eigenvalues −1 and 0, Δt = 0.1 s, Φ with 0.9048 and 1 on the diagonal. | M&C §12.1.3, p. 436, Example 12.1 |
| clock.8 | Φ = e^{FΔt}, so its eigenvalues are e^{λΔt}. | M&C §12.1.3, p. 435, Eq. (12.47a) |
| scale.2 | Spring–mass system with viscous friction. The values 1, 1, 4 are chosen for the lecture. | FBS §3.2, Example 3.1, pp. 3-11 to 3-12 |
| scale.3 | Response of a linear system to the exponential signal e^{st}. | FBS §9.1, p. 9-2; §9.2, p. 9-3 |
| scale.5 | The transfer function is the coefficient of e^{st} in the output. | FBS §9.2, p. 9-4, Eq. (9.4) |
| scale.8 | G(s) = C(sI − A)⁻¹B + D. | FBS §9.2, p. 9-4, Eq. (9.4) |
| scale.9 | G(s) is unbounded where det(sI − A) = 0. | FBS §9.5, p. 9-24 |
| scale.10 | The poles are the eigenvalues of A. | FBS §9.5, p. 9-24 |
| scale.12 | Zero frequency gain D − CA⁻¹B, the steady-state value of the step response. | FBS §6.3, p. 6-20, Eq. (6.22) |
| scale.13 | Repeats scale.10 and scale.12. | FBS §9.5, pp. 9-23 to 9-24 |
| step.3 | Rise time from 10 % to 90 % of the final value. | FBS §6.3, p. 6-21, Fig. 6.9 |
| step.6 | Overshoot in percent of the final value. | FBS §6.3, p. 6-21, Fig. 6.9 |
| step.7 | Settling time: from then on within 2 % of the final value. | FBS §6.3, p. 6-21, Fig. 6.9 |
| dials.2 | Canonical second-order system. ω₀ in the book is ωn in the lesson. | FBS §7.3, p. 7-17, Eq. (7.22) |
| dials.4 | ζ = 0 oscillates at ω₀, 0 < ζ < 1 underdamped, ζ = 1 critically damped, ζ > 1 overdamped. | FBS §7.3, p. 7-18 |
| dials.6 | The shape depends on ζ, the speed on ω₀. Section only, because the page prints the target of D2. | FBS §7.3 |
| dials.7 | The overshoot depends only on ζ. Section only, as above. | FBS §7.3 |
| dials.8 | λ = −ζω₀ ± ω₀√(ζ² − 1), so |λ| = ω₀ and ζ = −Re λ/|λ|. | FBS §7.3, p. 7-18; p. 7-21 |
| dials.9 | T_s ≈ 4/(ζω₀) (Table 7.1). Section only, as above. | FBS §7.3 |
| dials.10 | The dominant eigenvalues are the ones closest to the imaginary axis. | FBS §7.3, p. 7-21 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| zoom.1 to zoom.8 | ½ · 400 = 200 N, slope 20; at 21 m/s line 220 N, curve 220.5 N; at 40 m/s line 600 N, curve 800 N, 25 % missing | arithmetic with ½v² |
| boxes.4 to boxes.8 | mass 1000 kg, engine lag 0.5 s (chosen): A = [−0.02, 0.001; 0, −2], B = [0; 2] | numerical derivatives of the model |
| nudge.8 | forward difference of the sine curve at 1: turns at a step of 5.6 · 10⁻⁹; error at 10⁻¹⁵ is 35 times the error at 10⁻³ | double precision, asserted in the scene file |
| modes.2, modes.6 | e⁻¹ = 37 %; after 50 s 21.8 m/s (line) and 21.7 m/s (curved model) | Runge-Kutta |
| clock.2, clock.5 | powers of one half | arithmetic |
| clock.7 | e^{−0.1} = 0.90 | arithmetic |
| scale.10, scale.12 | poles −½ ± 1.94j, G(0) = ¼ | s² + s + 4 |
| step.3 to step.7 | rise 0.6 s, first crossing after 0.9 s, settling 7.1 s | step response of the scale |
| dials.3, dials.9 | ωn = 2, ζ = ¼, 4/(ζωn) = 8 s | s² + s + 4 |

## Pictures

Sketches without data: broom, rocket, satellite, mountain path, door, window. In p_nudge_8, the error curve is the computed one.

## Not shown on purpose

Every entry of A and B of the cart with a stick and its eigenvalues (D1, drill, question of the notebook). The Jacobian of a pendulum (drill). The formula of the overshoot, its value for a damping ratio, the formula for the time of the peak (D2, drills). A good step for the central difference (the learner looks for it). The identity for the numerator (notebook).
