# m05.L3 — From continuous to discrete models: claims table

Lecture source: `lectures/m05/L3_discretization.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout,
helpers and colours from the approved M01 lectures and M05 L1/L2).
Rendered length 8.7 min (524.3 s), 1,406 words of narration, 48 say blocks;
final render (after the independent claim check): 0 visual findings, 0 style
warnings, only the five intended think pauses; audio audit of the mp4: no
clipping, clicks or overlaps; remaining speech items are listed below
(recogniser spellings and two respelling requests).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. **NFBP** = J. R. Carpenter,
C. N. D'Souza (eds.), "Navigation Filter Best Practices",
NASA/TP-2018-219822, 2018 (NTRS 20180003657; PDF in `$S/open/nfbp/`;
printed page = PDF page − 18). Pages are printed page numbers. "Page image"
means that I read the passage or equation from a rendered image of the page,
not from the text layer. Page images read in this session: M&C pp. 144, 145,
146, 251, 434, 435, 436; NFBP pp. 2, 6, 16, 17, 18, 43, 44, 45. Text layer
read: M&C pp. 144–147, 246, 250–251, 263, 434–437; NFBP pp. 2, 6–7, 15–18,
42–46.

**Notation (lesson versus sources).** The lecture follows the lesson:
ẋ = A x + B u + G w, Φ = e^{AΔt}, x_{k+1} = Φ x_k + Γ u_k with
Γ = (∫₀^Δt e^{As} ds) B, E[w(t) w(s)ᵀ] = Q_c δ(t − s), Q_d = ∫₀^Δt e^{As} G
Q_c Gᵀ e^{Aᵀs} ds (s = time left in the step; on screen "s: time left"). M&C write F for the
continuous system matrix A (Eqs. 12.44–12.51, 6.56–6.59), Q for Q_c and Q_k
for Q_d, and 𝒜, ℬ for Van Loan's M and e^M (Eqs. 6.56–6.57). NFBP writes
Φ(tᵢ, τ), B(τ) for G, Q(τ) for Q_c and Sᵢ for Q_d (Eqs. 1.42, 2.44), q for the
noise density of a bias model (Eqs. 5.12, 5.25). M&C's gyro model writes
σ_v² for the density of the white rate noise and σ_u² for the bias random
walk (Eqs. 4.32); the lesson writes N² and K². The lecture uses σ_v² for the
gyro (as M&C) and K² for the random walk (as the lesson).

**Examiner rule.** The lecture never shows or says the discrete
process-noise matrix of the constant-velocity model or any element of it
(derivation D5, drill `g_cv_qd`); the Monte Carlo cloud and the exact 2σ
ellipse are drawn without numbers or axis ticks. It does not show or say the
exact discrete Gauss–Markov form, its Φ, its q_d or its stationary variance
(derivation D6, drills `g_gm`, `g_gm_qc`): the Gauss–Markov band is drawn
without numbers and the model is given only as ẋ = −x/τ + w. It shows no
closed form of Γ for a scalar system (drill `g_zoh_scalar`); the worked ZOH
example shows only Φx₀ and Γu₀ as numbers for the cart. It does not show the
block matrix of the zero-order-hold trick (the lesson's hint is said in
words: "treat u as a state that never changes"). It shows Van Loan's M and
e^M with blocks E₁₁, E₁₂, E₂₂ and says, as the lesson does, that one block is
Φᵀ and another Φ⁻¹Q_d, but never which is which or how they combine ("find
out which", D5). It does not compute the gyro noise per sample from a
datasheet value or the bias change after a given time (drills `g_arw`,
`g_rrw`): the gyro is given only as σ_v²/Δt, the random walk only as K² t
and K² Δt (both stated in the lesson's Read section). The "Check yourself"
questions: the lecture teaches the Read section, so the density nature of
Q_c, its units, and the fact that the first-order Q_d gives no position
variance for the cart are shown (as in the Read section). It never works the
100 Hz → 400 Hz case of question 3, and it states no factor for a change of
the step. In the scene code, Γ and Q_d are computed only from the lesson's
integrals by numerical quadrature, Φ with `expm`, and the Gauss–Markov
stationary variance with a generic Lyapunov solver; no closed form and no Van
Loan block formula appears in the code. It names D5, D6, the notebook and
`gnclab check m05.L3`.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | NFBP describes SNC-style process noise for errors in the direction of a manoeuvre (burn), with an intensity q_θ of the direction noise in the continuous model (2.44); a version of this method was used by the Space Shuttle during powered flight with IMU-sensed accelerations. | NFBP §2.2.3.2, p. 18, Eqs. (2.50)–(2.51) | page image |
| 2 | A process-noise covariance chosen without regard for the dynamics (e.g. a diagonal matrix of user parameters): its tuning is invalidated by a change in the time step. | NFBP §2.2.3, p. 17 | page image |
| 3 | Recap of lesson 2: predict P⁻ = F P⁺ Fᵀ + Q, update x̂⁺ = x̂⁻ + Kν, with Q = 0 the filter is (sequential) batch least squares. | M&C §12.3.7.1, pp. 464–466, Eqs. (12.122), (12.129), (12.131); §12.3.3, p. 453 | as in the L2 sources (page images there) |
| 4 | Over one step the state (no input) is multiplied by Φ = e^{AΔt}; series Φ = I + AΔt + ½A²Δt² + …. | M&C §12.1.3, pp. 435–436, Eqs. (12.46), (12.47a), (12.50) | page images |
| 5 | I + AΔt is a first-order approximation; NFBP says Lear's first-order Taylor method (I + AΔt) "appears to be a poor choice for many applications" (hedge kept in narration and on screen). | M&C §6.2.2, p. 251, Eq. (6.59a) ("first-order approximation"); NFBP §2.2.2, p. 16, Table 1 and the text after it | page images |
| 6 | Key: Φ = e^{AΔt} (shown in yellow in this block). | M&C §12.1.3, p. 435, Eq. (12.47a) | page image |
| 7 | Digital computers process sampled data; numbers go to the system input through a digital-to-analog (D/A) converter; a zero-order hold keeps the sampled value constant over the interval. | M&C §12.1.3, pp. 434–435, Fig. 12.2 | page images |
| 8 | With constant F, B and an input held over the step, x(Δt) = Φx(0) + Γu(0), x_{k+1} = Φx_k + Γu_k, Γ = (∫₀^Δt e^{Ft} dt) B. | M&C §12.1.3, pp. 435–436, Eqs. (12.44)–(12.49) | page images |
| 9 | The step is exact when the input is held (no approximation in the derivation). | M&C §12.1.3, p. 435, Eqs. (12.44)–(12.46) (solution of the ODE for constant u(0)); numeric (RK4 with 400 substeps lands on x₁ to 10⁻¹²) | page image; numeric |
| 10 | Key: hold the input, and Φ and Γ give the next state exactly. | M&C §12.1.3, pp. 435–436, Eqs. (12.44), (12.47b), (12.49a) | page images |
| 11 | Continuous white noise: E[w(t)] = 0, E[w(t)wᵀ(τ)] = Q δ(t − τ), Q is the power spectral density of w. | NFBP §1.1.1, p. 2, Eq. (1.5) | page image |
| 12 | The variance of white noise averaged over Δt is (density)/Δt. | M&C §4.7.1, pp. 144–146, Eqs. (4.35), (4.48), (4.50) (the σ_v²/Δt term); numeric (Monte Carlo, 40 000 windows, within 3 %) | page images; numeric |
| 13 | Plain: the variance of an average depends on the window, Q_c does not; Q_c is a density, not a covariance; units (units of w)² · s. | NFBP §1.1.1, p. 2 (power spectral density); §2.2.3.1, p. 18 (√q in m/s^{3/2} for velocity random walk, i.e. q in (m/s²)²·s); M&C Eq. (4.50), p. 146 (σ_v²/Δt is a variance, so σ_v² carries variance × time) | page images |
| 14 | Gyro: rate noise η_v is white with spectral density σ_v²; the discrete measurement is the rate averaged over Δt; the white part of its variance is σ_v²/Δt. | M&C §4.7.1, pp. 144–146, Eqs. (4.32a), (4.35), (4.50); §6.3, p. 263 ("spectral density σ_v²") | page images (pp. 144–146); text (p. 263) |
| 15 | Key: Q_c is a density; divided by Δt it gives the variance of an average. | NFBP Eq. (1.5), p. 2; M&C Eq. (4.50), p. 146 | page images |
| 16 | The discrete process noise is the integral of Φ(tᵢ, τ) B Q Bᵀ Φᵀ(tᵢ, τ) over the step (one integral survives because of the Dirac delta). | NFBP §1.1.5, p. 6, Eq. (1.42); §2.2.3, p. 17, Eq. (2.44) | page images |
| 17 | For a small step, Q_d ≈ Δt G Q Gᵀ. | M&C §6.2.2, p. 251, Eq. (6.59b) | page image |
| 18 | For the double integrator with white acceleration noise (random run), the exact discrete noise covariance has a non-zero position part and a position–velocity correlation; the shortcut G Q_c Gᵀ Δt has none (computed: its (1,1) and (1,2) elements are 0). | NFBP §5.2.2, p. 44, Eq. (5.17) (random run) and Eq. (5.21) (S(t) non-zero in every element; not shown); numeric (2000 Monte Carlo carts, all drawn, fit the quadrature Q_d within 0.08) | page image; numeric |
| 19 | Plain: the shortcut misses the correlation that builds up during the step. | restatement of row 18 (numeric) | numeric |
| 20 | Van Loan's method: the 2n × 2n matrix [[−F, GQGᵀ], [0, Fᵀ]]Δt and one matrix exponential (ref. [40] = van Loan, IEEE TAC AC-23(3), 1978). | M&C §6.2.2, p. 251, Eqs. (6.56)–(6.57); p. 285, ref. 40 | page image (p. 251); text (p. 285) |
| 21 | One block of e^M is Φᵀ, another Φ⁻¹Q_d (which one is not said). | M&C §6.2.2, p. 251, Eq. (6.57) | page image |
| 22 | The method is valid only for constant system and covariance matrices (a good approximation for small Δt). | M&C §6.2.2, p. 251 | page image |
| 23 | White acceleration noise on position and velocity (velocity error as a random walk) is "State Noise Compensation"; SNC and DMC have proven useful in both ground and onboard orbit determination. | NFBP §2.2.3, p. 17; §2.2.3.1, pp. 17–18 | page images |
| 24 | Key: Q_d is the noise integrated through the dynamics; one matrix exponential gives it exactly. | NFBP Eq. (1.42), p. 6; M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58) | page images |
| 25 | The gyro bias is not constant: it drifts and is typically modelled using a random walk process. | M&C §6.2.2, p. 246 | text |
| 26 | Random walk ḃ = w with density q (K²): variance grows as q t; recursively add a noise of variance q Δt. | M&C §4.7.1, p. 145, Eqs. (4.39)–(4.40); NFBP §5.2.1, p. 43, Eqs. (5.12)–(5.15) | page images |
| 27 | First-order Gauss–Markov (compared with the random walk, it adds a pull back toward zero) ḃ = −b/τ + w; τ is the correlation time over which the correlation fades to 1/e. | NFBP §5.2.4, p. 45, Eq. (5.25) and the text after it | page image |
| 28 | Random-walk variance becomes infinite with time and, if the noise density q is large, can overflow in a long gap between measurements; the FOGM variance approaches a finite steady-state value. | NFBP §5.2.1, p. 44; §5.2.4, p. 45 | page images |
| 29 | The FOGM is recommended as a best practice for bias modelling in sequential navigation filters; the random walk finds frequent application when continuous measurements keep the bias observable, such as GPS data (narration: "is often used when the bias stays observable through frequent measurements, such as GPS data"; screen: "random walk: often used when frequent data"). | NFBP §5.2.4, p. 45; §5.2.1, p. 44 | page images |
| 30 | Random walk and Gauss–Markov are linear systems ẋ = Ax + Gw, so Van Loan's method applies (constant matrices). | NFBP Eqs. (5.12), (5.18), (5.25), pp. 43–45; M&C §6.2.2, p. 251 | page images |
| 31 | Recap (key): one step = one matrix exponential; hold the input, and Φ and Γ give the next state exactly; Q_c is a density. | M&C Eqs. (12.47a), (12.47b), (12.49a); NFBP Eq. (1.5), p. 2 | as above |
| 32 | Recap (key): Q_d is the noise integrated through the dynamics; biases as random walks or Gauss–Markov processes. | NFBP Eq. (1.42), p. 6; §5.2.1, p. 43; §5.2.4, p. 45 | as above |

## Computed on screen (no citation needed)

- Chapter 1: the cart A = [[0, 1], [0, 0]]: A² = 0, so Φ = I + AΔt; for Δt = 0.5 s,
  Φ = [[1, 0.5], [0, 1]] (`expm`, asserted). A 5 × 5 grid of states (p ∈ [−1, 1], v ∈ [0, 2]) is
  sheared: each position grows by 0.5 v (asserted).
- Chapter 1, trap: a mass on a spring, A = [[0, 1], [−1, 0]] (ω = 1 rad/s), 21 steps per cycle
  (Δt = 2π/21 s). The exact Φ (`expm`) keeps the radius 1 and returns to the start after 21 steps
  (asserted); (I + AΔt)²¹ grows the radius by 2.47 → "about two and a half times" ("× 2.5" on
  screen, asserted).
- Chapter 2: the cart with B = [0, 1]ᵀ, Δt = 1 s, x₀ = (0 m, 1 m/s), u₀ = 2 m/s² held: Φx₀ = (1, 1),
  Γu₀ = (1, 2), x₁ = (2 m, 3 m/s); Γ from the integral by quadrature; a fourth-order Runge–Kutta
  integration with 400 substeps lands on x₁ to 10⁻¹² (asserted). det A = 0 (asserted).
- Chapter 3: white noise of density Q_c = 1 simulated on 2 ms steps (variance Q_c/2 ms), averaged over
  windows of 0.02 s (90 windows) and 0.18 s (10 windows, the averages of the short ones, asserted).
  Monte Carlo (40 000 windows): the variances of the averages are Q_c/Δt within 3 % for both windows
  (asserted); the long window has the smaller spread (asserted). The noise trace at the top is a sketch
  (labelled).
- Chapter 4: the cart with G = [0, 1]ᵀ, white acceleration of density 1 m²/s³, one step of 1 s:
  Q_d by quadrature of the lesson's integral; its position variance is positive and the
  position–velocity correlation is above 0.8 (asserted, not shown); the shortcut G Q_c Gᵀ Δt has
  zero position variance and zero correlation (asserted). 2000 Monte Carlo carts (400 exact substeps
  each, seed 21): their sample covariance matches Q_d within 0.08 (asserted). Drawn: all 2000
  points (no clipping; scale chosen so that every point is inside the axes, asserted), the 2σ ellipse of Q_d (no numbers), the shortcut as a 2σ segment on the velocity axis.
- Chapter 5: random walk with K² = 1 and Gauss–Markov with τ = 10 s and the same density, step 0.5 s,
  100 s, five traces each (seed 38); envelopes ±2√(K² t) and ±2√P_k with P_{k+1} = Φ²P_k + q_d
  (Φ from `expm`, q_d by quadrature, both internal); P_k rises and levels off at the Lyapunov
  steady state (asserted); the random-walk envelope at 100 s is more than four times wider than the
  Gauss–Markov band (asserted). One scale for both rows. No numbers on screen.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| recap: `P⁻ = F P⁺ Fᵀ + Q`, `x̂⁺ = x̂⁻ + Kν`, "Q = 0: least squares" | M&C pp. 464–466, Eqs. (12.122), (12.129), (12.131) (L2 sources) |
| `ṗ = v`, `v̇ = 0`, `ẋ = A x`, `A = [[0, 1], [0, 0]]` | the cart model (lesson); same matrix as NFBP Eq. (5.4)/(5.17), pp. 42, 44 |
| `x_{k+1} = Φ x_k`, `Φ = e^{AΔt} = I + AΔt + ½A²Δt² + …` | M&C pp. 435–436, Eqs. (12.47a), (12.48)–(12.50) with u = 0 |
| `A² = 0`, `Φ = I + AΔt = [[1, 0.5], [0, 1]]`, `Δt = 0.5 s` | computed |
| "Φ = the F of your filter" | lesson ("In this course, F of the discrete filter is Φ") |
| `Φ ≈ I + AΔt`, "first order only", NFBP "appears to be a poor choice for many applications" | M&C p. 251, Eq. (6.59a); NFBP p. 16 |
| `Φ = e^{AΔt}` (key of chapter 1) | M&C p. 435, Eq. (12.47a) |
| "D/A converter holds each number until the next sample", "zero-order hold" | M&C pp. 434–435, Fig. 12.2 |
| `x_{k+1} = Φ x_k + Γ u_k`, `Γ = (∫₀^Δt e^{As} ds) B` | M&C pp. 435–436, Eqs. (12.47b), (12.49a) |
| `x₀ = (0 m, 1 m/s)`, `u₀ = 2 m/s², Δt = 1 s`, `Φx₀ = (1, 1)`, `Γu₀ = (1, 2)`, `x₁ = (2, 3)` | computed |
| `Γ = A⁻¹(Φ − I)B ?` (crossed out), `det A = 0` | lesson (the formula not to use); computed |
| `[x; u], u̇ = 0`, "one bigger exponential holds Φ and Γ" | lesson (hint) |
| `E[w(t)] = 0`, `E[w(t) w(s)ᵀ] = Q_c δ(t − s)`, "Q_c: power spectral density" | NFBP p. 2, Eq. (1.5) |
| `var(average) = Q_c/Δt`, "window 0.02 s / 0.18 s" | M&C p. 146, Eq. (4.50); computed |
| "Q_c: a density, not a covariance", "units: (units of w)² · s" | NFBP pp. 2, 18; M&C p. 146 |
| "gyro: rate noise, density σ_v²", "white part of its variance: σ_v²/Δt" | M&C pp. 144, 146, Eqs. (4.32a), (4.35), (4.50); p. 263 |
| `Q_d = ∫₀^Δt e^{As} G Q_c Gᵀ e^{Aᵀs} ds`, "s: time left" (time left in the step) | NFBP p. 6, Eq. (1.42); p. 17, Eq. (2.44) (with s = tᵢ − τ and Φ(tᵢ, τ) = e^{A(tᵢ − τ)} for constant A) |
| `Q_d ≈ G Q_c Gᵀ Δt` | M&C p. 251, Eq. (6.59b) |
| `G = [0; 1]`, cloud, "exact Q_d (2σ)", "shortcut: no spread in position" | computed |
| `M = [[−A, G Q_c Gᵀ], [0, Aᵀ]] Δt`, `e^M = [[E₁₁, E₁₂], [0, E₂₂]]`, "one block: Φᵀ", "another: Φ⁻¹Q_d", "which is which?" | M&C p. 251, Eqs. (6.56)–(6.57) |
| "assumes A, G, Q_c constant over the step" | M&C p. 251 |
| "white acceleration noise: state noise compensation, useful in orbit determination, on the ground and on board" | NFBP pp. 17–18 |
| `ḃ = w`, density K², `var(b(t) − b(0)) = K² t`, `b_{k+1} = b_k + w_k`, `var(w_k) = K²Δt` | M&C p. 145, Eqs. (4.39)–(4.40); NFBP p. 43, Eqs. (5.12)–(5.15) |
| `ẋ = −x/τ + w`, "correlation fades to 1/e over τ" (τ: the time constant) | NFBP p. 45, Eq. (5.25) |
| "random walk: grows without limit", "Gauss–Markov: levels off" | NFBP pp. 44–45; computed |
| "NFBP best practice for biases in sequential filters: Gauss–Markov", "random walk: often used when frequent data (such as GPS) keep the bias observable" | NFBP pp. 44–45 |
| "D6: the exact discrete Gauss–Markov must hold also for Δt > τ" | lesson |
| `ẋ = A x + G w`, "Van Loan covers both" | NFBP Eqs. (5.12), (5.18), (5.25); M&C p. 251 |

## Lesson text versus sources

Checked `lessons/m05/L3_discretization.md` against the pages above. No
disagreement in substance. Remarks:

- The lesson gives Q_c as "NFBP p. 2" a PSD "not a covariance". NFBP p. 2
  says "power spectral density"; "not a covariance" is the lesson's
  conclusion (the lecture shows it with the window averages and M&C Eq. 4.50).
- The lesson cites "M&C Eq. 12.120" for the scalar Lyapunov equation. The
  lecture does not use it (the stationary variance is a drill answer).
- The lesson cites "Hu et al. 2026" for the gyro variance N²/Δt and for
  datasheet units. I did not read that source; the lecture uses M&C
  Eq. (4.50) only and says nothing about datasheet units.

## Left out (no source read, a spoiler, or time)

- Datasheet units of the angle random walk (deg/√h) and the factor 60
  (Hu et al. 2026 not read; also close to drill `g_arw`).
- The piecewise-constant noise model ΓWΓᵀ (NFBP Eq. 2.46) and its Δt⁴/4
  corner: time; the lecture keeps to the continuous model.
- The Allan deviation (Module 6, Lesson 2).
- Lear's step-size numbers of NFBP Table 1: only the verdict on the
  first-order method is used.

## Narration changes for the voice (Phonon, Preston)

- Products of single-letter matrices are spoken with commas or "times"
  ("G, times Q c, times G transpose"): two spaced capitals would be read as
  an attitude-matrix symbol.
- "GPS" is written unspaced (spaced capitals would become a matrix symbol).
- "Phi x" was heard as "the ax": now "Phi times x", "Gamma times u".
- A sentence that ended on a single letter ("... plus w.", "... joins Phi.")
  got a spoken "dot" or was misheard: the Gauss–Markov block says "plus white
  noise"; the closing block says "x dot equals A x, plus G w, and their
  matrices are constant. So one matrix exponential gives their Q d as well";
  the recap says "Phi and Gamma give the next state exactly".
- "Each kick, s seconds before ..." lost the "s": now "Each kick is carried
  forward by e to the A s, where the letter s is the time left in the step".
- Detached final consonants ("trap.", "delta t.", "shortcut,", "second.")
  and a detached first word ("A cleaner", "Its units") were flagged as
  hiccups: reworded ("The trap is to keep only the first two terms, the
  identity plus A delta t", "a window, delta t long", "a shortcut
  approximation", "The cart moves at one meter per second, from position
  zero", "One cleaner way treats the input as a state", "And the units of
  Q c are ...").
- "u" was heard as "you": "treats the input as a state".
- "NASA's report recommends this model ..." (the name Gauss–Markov is in the
  sentence before and on screen; see the respelling request below).
- "keep the bias observable" was heard "absorbable": now "when the bias stays
  observable through frequent measurements, such as GPS data".
- The recap key lines and the "Next" lines are one block (a key block is
  followed by a 1.4 s gap; one block removes it).
- "every delta t seconds" became "once per time step, delta t"; "NASA's
  report calls Q c the power spectral density of the noise" (not "of w").

### Listen-check and respelling requests

Clips cut from the mp4 and transcribed with faster-whisper small.en:
- "Phi" is spoken "fee" and then heard as "V" ("V times x", "fee carries").
  Respelling requested: "fie".
- "Gauss" was heard "Goss" in some takes; the coordinator added "Gauss" →
  "Gowss" to PHONON_RESPELL (block 43 synthesized again and listen-checked).
- "Van Loan" is heard "Van Lohn" / "Van Loen" (same sound as "loan"; a
  recogniser spelling of a name). No respelling needed.
- "two thousand" is written "2000" by the recogniser (number format).
- "the cart's" is heard "kartz" (recogniser).
- "where the letter s" / "where s" may be heard "whereas" (recogniser).
- Heard correctly: Gamma, tau, Dirac delta, x dot, A squared, e to the A,
  digital to analog, zero order hold, spectral density, sigma v squared,
  K squared, state noise compensation, transpose, GPS, shears.
