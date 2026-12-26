# m05.L3 From continuous to discrete models: claims table (v7)

Lecture: `L3_discretization.py`, script: `L3_discretization.script.md` (128 passages, 60 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**NFBP** = J. R. Carpenter, C. N. D'Souza (eds.), "Navigation Filter Best Practices", NASA/TP-2018-219822, 2018.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.4 | If the process noise is chosen without regard for the dynamics, for example as a diagonal matrix of user parameters, "whatever careful tuning has been done … will be invalidated by a change in the time step". | NFBP §2.2.3, p. 17 |
| film.2 | Digital computers process sampled data. An A/D converter supplies the numbers, a D/A converter sends numbers to the system. | M&C §12.1.3, p. 434 |
| film.5 | The model of a value and its constant rate, ẋ = A x with A = [0, 1; 0, 0]. | NFBP §5.1.2, p. 42, Eqs. (5.4)–(5.5) |
| film.6 | The input u enters through B (M&C write F for A). | M&C §12.1.3, p. 435, Eq. (12.44) |
| film.7 | White noise enters the rate only, through [0; 1] (NFBP write B for G). | NFBP §5.2.2, p. 44, Eqs. (5.17)–(5.18) |
| grow.7 | x(Δt) = e^(AΔt) x(0) for u = 0. | M&C §12.1.3, p. 435, Eqs. (12.46), (12.47a) |
| grow.9 | Series of the exponential: I + AΔt + (AΔt)²/2! + (AΔt)³/3! + … | M&C §12.1.3, p. 436, Eq. (12.50) |
| grow.11 | Φ = [1, Δt; 0, 1] for this model. | NFBP §5.1.2, p. 42, Eq. (5.9) |
| grow.13 | Φ = e^(AΔt). The name "state transition matrix" is on the same pages. | M&C §12.1.3, p. 435, Eq. (12.47a) |
| spiral.1 | Φ ≈ I + AΔt is a first-order approximation. "Often adequate results are provided." | M&C §6.2.2, p. 251, Eq. (6.59a) |
| spiral.7 | Lear propagated a covariance for one revolution on a circular orbit and compared the largest steps for 1 % relative error. First-order Taylor: 0.125 s. | NFBP §2.2.2, p. 16, Table 1 |
| spiral.8 | Second order without the change of A: 1.0 s. With it: 16 s (method H, 16 s, has almost the same cost as the second-order method). | NFBP §2.2.2, p. 16, Table 1 |
| spiral.9 | The first-order method "appears to be a poor choice for many applications", but it is used in approximations of the process noise. | NFBP §2.2.2, p. 16 |
| hold.1 | The numbers go to the system through a D/A converter. The zero-order hold keeps the sampled value during the interval. | M&C §12.1.3, pp. 434–435, Fig. 12.2 |
| hold.2 | The same. | M&C §12.1.3, p. 435 |
| hold.9 | x(Δt) = e^(AΔt)x(0) + ∫e^(A(Δt−τ))dτ B u(0). Δt − τ is the time that is left. | M&C §12.1.3, p. 435, Eqs. (12.44)–(12.47b) |
| hold.10 | Γ = (∫₀^Δt e^(As) ds) B. | M&C §12.1.3, p. 435, Eq. (12.47b) |
| hold.11 | x_(k+1) = Φx_k + Γu_k. The numbers are computed. | M&C §12.1.3, pp. 435–436, Eqs. (12.46), (12.49a) |
| hold.12 | Question about the derivation of Eqs. (12.44) to (12.46). | M&C §12.1.3, p. 435, Eqs. (12.44)–(12.46) |
| hold.13 | The solution of the differential equation for a constant input. No approximation is made. | M&C §12.1.3, p. 435, Eqs. (12.44)–(12.46) |
| hold.14 | Repeats grow.13 and hold.10. | M&C §12.1.3, pp. 435–436, Eqs. (12.47b), (12.49a) |
| trick.5 | The input is constant in the interval, so its derivative is zero. | M&C §12.1.3, p. 435 |
| rain.7 | E[w(t)w(τ)ᵀ] = Q δ(t − τ), Q is the power spectral density. Velocity variance grows linearly in time. | NFBP §1.1.1, p. 2, Eq. (1.5); §2.2.3.1, p. 18 |
| rain.10 | √q has the unit m/s^(3/2) for white acceleration noise, so q has m²/s³. | NFBP §2.2.3.1, p. 18 |
| rain.11 | White noise: the Dirac delta in its covariance. | NFBP §1.1.1, p. 2, Eq. (1.5); §5.2.1, p. 43 |
| rain.12 | White noise isn't physically realizable (unlike noise with a finite bandwidth). It is the limit of independent changes in shorter and shorter intervals. | NFBP §5.2.1, p. 43; §5.2.4, p. 45 |
| rain.13 | The gyro sample is the rate averaged over Δt. | M&C §4.7.1, pp. 144–146, Eqs. (4.35), (4.50) |
| rain.14 | Variance of the averaged white noise: σ_v²/Δt. | M&C §4.7.1, pp. 144–146, Eqs. (4.35), (4.48), (4.50) |
| rain.15 | Repeats rain.7 and rain.14. | NFBP §1.1.1, p. 2, Eq. (1.5); M&C §4.7.1, p. 146, Eq. (4.50) |
| cloud.3 | Discrete process noise: the integral of Φ B Q Bᵀ Φᵀ over the step. One of the two integrals disappears because of the delta function. | NFBP §1.1.5, p. 6, Eq. (1.42); §2.2.3, p. 17, Eq. (2.44) |
| cloud.4 | The same formula with s = t_i − τ and constant A. | NFBP §1.1.5, p. 6, Eq. (1.42); §2.2.3, p. 17, Eq. (2.44) |
| cloud.8 | Q_k ≈ Δt G Q Gᵀ, first-order approximation, "often adequate". | M&C §6.2.2, p. 251, Eq. (6.59b) |
| cloud.14 | Repeats cloud.4. That every cut of the time gives the same covariance is the semigroup property, checked with numbers. | NFBP §1.1.5, p. 6, Eq. (1.42) |
| loan.1 | Ref. 40: van Loan, C.F., "Computing integrals involving the matrix exponential", IEEE Trans. Autom. Control AC-23(3), 1978. | M&C §6.2.2, p. 251; p. 285, ref. 40 |
| loan.2 | The 2n × 2n matrix [−A, G Q Gᵀ; 0, Aᵀ] Δt. | M&C §6.2.2, p. 251, Eq. (6.56) |
| loan.3 | The blocks of the exponential. The lecture names Φᵀ and Φ⁻¹Q_d, and doesn't say which block is which. | M&C §6.2.2, p. 251, Eq. (6.57) |
| loan.6 | Question about the assumption of the method. | M&C §6.2.2, p. 251 |
| loan.7 | "Only valid for constant system and covariance matrices, but this is a good approximation for small Δt." | M&C §6.2.2, p. 251 |
| loan.9 | Φ and Q from the blocks. | M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58) |
| three.1 | State noise compensation takes the velocity error as a random walk. | NFBP §2.2.3, p. 17; §2.2.3.1, pp. 17–18 |
| three.2 | SNC and DMC "have proven useful in both ground- and onboard-OD applications". | NFBP §2.2.3, p. 17; §2.2.3.1, pp. 17–18 |
| three.3 | Process noise increments that are constant in the interval: S = Γ W Γᵀ. | NFBP §2.2.3, p. 17, Eq. (2.46) |
| three.6 | If the time step is changed, W must be tuned again. The numbers are computed. | NFBP §2.2.3, p. 17 |
| three.7 | The same. | NFBP §2.2.3, p. 17 |
| leash.1 | Gyro model: measured rate = true rate + bias + white noise. | M&C §4.7.1, p. 144, Eq. (4.31) |
| leash.2 | White rate noise, spectral density σ_v². Its part in the variance of an averaged sample is σ_v²/Δt. | M&C §4.7.1, pp. 144–146, Eqs. (4.32a), (4.50) |
| leash.3 | The bias is driven by white noise, so its variance grows with time. | M&C §4.7.1, pp. 144–145, Eqs. (4.32b), (4.39) |
| leash.4 | Random walk: ḃ = w, variance p₀ + q(t − t₀), discrete increments with variance qΔt. | NFBP §5.2.1, p. 43, Eqs. (5.12)–(5.15); M&C §4.7.1, p. 145, Eqs. (4.39)–(4.40) |
| leash.6 | Zero mean for all time. The variance becomes infinite with time. | NFBP §5.2.1, pp. 43–44 |
| leash.7 | It can overflow in a long gap between measurements. With measurements from which the bias is observable, the random walk is used often. | NFBP §5.2.1, p. 44 |
| leash.8 | First-order Gauss–Markov process: ḃ = −b/τ + w. | NFBP §5.2.4, p. 45, Eq. (5.25) |
| leash.9 | τ is the correlation time, over which the correlation fades to 1/e. | NFBP §5.2.4, p. 45 |
| leash.10 | The variance approaches a finite steady state. | NFBP §5.2.4, p. 45 |
| leash.11 | "For these reasons, the FOGM is recommended as a best practice for bias modeling in sequential navigation filters." | NFBP §5.2.4, p. 45 |
| leash.13 | All three models are ẋ = A x + B w with constant matrices. | NFBP §5.2, pp. 43–45, Eqs. (5.12), (5.18), (5.25); M&C §6.2.2, p. 251 |
| leash.14 | Repeats leash.4 and leash.8. | NFBP §5.2.1, p. 43; §5.2.4, p. 45 |
| recap.1 | Repeats grow.13. | M&C §12.1.3, p. 435, Eq. (12.47a) |
| recap.2 | Repeats hold.10 and hold.11. | M&C §12.1.3, pp. 435–436, Eqs. (12.47b), (12.49a) |
| recap.3 | Repeats rain.7 and cloud.4. | NFBP §1.1.1, p. 2, Eq. (1.5); §1.1.5, p. 6, Eq. (1.42) |
| recap.4 | Repeats loan.2 and cloud.14. | M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58) |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| open.2, open.3, three.5, three.6 | 10 s without measurements, exact start, q = 0.25: σ of the place 8.6 m and 29.1 m (fixed Q = 0.25 I per step), 9.1 m and 2.9 m (held push), 9.1 m and 9.1 m (Q_d from the integral), for 1 and 10 steps per second | P ← ΦPΦᵀ + Q |
| grow.2 to grow.5 | (1 + 1/n)ⁿ for n = 1, 2, 12, 365: 2.00, 2.25, 2.613, 2.7146. Limit e = 2.71828 | |
| spiral.3 to spiral.6 | mass on a spring, 21 steps per turn: I + AΔt gives a radius of 1.044 after one step and 2.46 after 21 steps, e^(AΔt) gives 1 | |
| spiral.8 | 16 s / 0.125 s = 128 | NFBP Table 1 |
| hold.4 to hold.11 | x₀ = (0 m, 1 m/s), u = 2 m/s², Δt = 1 s. Ten slices with the time left at their middle: 19, 17, …, 1 cm, together 1 m. x₁ = (2 m, 3 m/s) | integral of e^(As) |
| rain.3 to rain.6 | n independent kicks with the variance σ²/n have the same sum | |
| rain.14 | averages of the same white noise over short and long steps (drawn from a fixed seed) | |
| cloud.5 to cloud.10 | 2000 carts with 200 steps of white acceleration in 1 s. Their covariance agrees with the integral within 0.05 | simulation |
| cloud.12, cloud.13 | ten steps of 0.1 s and one step of 1 s: the same covariance for Q_d from the integral, a much larger one for the fixed Q | P ← ΦPΦᵀ + Q |
| leash.6, leash.10 | five random walks and five Gauss–Markov processes with the same noise, τ = 10 s, 100 s. Bands ±2σ | simulation, fixed seed |

## Pictures

The clouds, the ellipses and the bands carry no numbers. Sketches without data: the gust of rain.12, the held pushes of three.3 and three.4, the sigma with a gap in leash.7.

## Not shown on purpose

The process noise matrix of the constant velocity model or one of its elements (D5), the exact discrete Gauss–Markov step, its Φ, its noise and its stationary variance (D6), Γ of a scalar system, the bigger matrix of the held command, which block of Van Loan's exponential is which, the conversion of a datasheet value, the bias change after a given time. From "Check yourself": the case of 100 Hz and 400 Hz isn't worked, and no factor is given for it.
