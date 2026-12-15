# m07.L1 — Linear systems: claims table

Lecture source: `lectures/m07/L1_linear_systems.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures and M04 L1).

Keys: **FBS** = K. J. Åström and R. M. Murray, *Feedback Systems: An
Introduction for Scientists and Engineers*, 2nd ed. (free electronic edition,
v3.1.x, fbswiki.org); pages are the printed chapter-page numbers (e.g. 6-30).
**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014 (printed pages). **Shi et al.** =
H.-J. M. Shi, Y. Xie, M. Q. Xuan, J. Nocedal, "Adaptive finite-difference
interval estimation for noisy derivative-free optimization", arXiv:2110.06380v2
(2022), printed page numbers of the preprint. **TM-86382** = J. Iott, R. T.
Haftka, H. M. Adelman, "Selecting step sizes in sensitivity analysis by finite
differences", NASA TM-86382, 1985 (NTRS 19850025225), printed pages.
**V&K** = S. Vedvik and C. D. Karlgaard, "Iterated Sigma-Point Kalman Filtering
for Trajectory Reconstruction", NASA/TM-20240001235, 2024 (recap only).
"Page image" means that I read the passage or equation from a rendered image of
the page, not from the text layer. Page images read in this session: FBS
pp. 3-12, 4-3, 5-12, 5-13, 6-11, 6-20, 6-21, 6-24, 6-30, 7-18, 7-19, 7-20, 7-21,
9-2, 9-4, 9-23, 9-24 (pp. 3-11, 3-13, 3-14, 5-14, 6-23, 6-29: text layer only); M&C p. 436; Shi et al. pp. 2, 3, 4, 8, 9; TM-86382 pp. 2, 3;
V&K pp. 5, 6. Text layer read: FBS pp. 3-11 to 3-14, 5-11 to 5-14, 6-10, 6-11,
6-20 to 6-24, 6-29 to 6-33, 7-17 to 7-21, 9-2 to 9-4, 9-23 to 9-24, 9-27, 9-13;
Shi et al. §§1–3; TM-86382 pp. 1–3; V&K §2.1.

**Notation (lesson versus book).** The lecture follows the lesson. FBS writes
x_e, u_e for the equilibrium (lesson x*, u*) and z, v for the deviations
(lesson δx, δu); ω0 for the natural frequency (lesson ωn); λ(A) for the set of
eigenvalues. M&C write Φ for the discrete-time state matrix (lesson A_d) and
F for the continuous one. Shi et al. write φ for the true function and ε_f for
the noise level; TM-86382 calls the round-off part the "condition error".

**Examiner rule.** The lecture shows no entry of the cart-pole A or B (D1;
drill m07 cart-pole entries) and no cart-pole eigenvalue: the cart-pole
appears only as a sketch with its state vector, "A, B about upright = ?" and
"your derivation D1". It shows no pendulum Jacobian (drill m07 pendulum), no
overshoot formula and no overshoot value for a given ζ (D2 and the overshoot
drills; the plot's vertical axis has only the ticks 10 %, 90 % and 1, and the
narration says "derive the formula yourself, in derivation D two"), no peak-time
formula (drill), and no good step size or error curve for the central
difference (the lesson asks the learner to find it; only the forward-difference
curve is shown). The DC-gain formula G(0) = −CA⁻¹B + D is shown as in the lesson,
evaluated only on the lecture's own spring example. Matrix determinant lemma
and ss_to_tf method: not shown (notebook work). It does not pose the
check-yourself questions.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | A rocket standing on its engine is a balance system: centre of mass above a pivot; a gimballed nozzle at the bottom stabilizes the body above it; a person balancing a stick on the hand is another balance system. Screen: "balance systems (sketch)", rocket and cart-pendulum sketches. | FBS §3.2, Example 3.2, p. 3-12, Fig. 3.6 | page image |
| 2 | Left alone, the upright position is unstable (inverted pendulum, the model for stabilizing a rocket's upright orientation; Example 5.7: the straight-up equilibrium is unstable); controllers can be designed from approximate linear models (cruise-control illustration). Screen: "design tools of this module: linear models" (lesson). | FBS §3.2, Example 3.3, p. 3-14; §5.3, Example 5.7, p. 5-14; §6.4, p. 6-29 | text |
| 3 | Recap of M06 L5: 2n+1 sigma points (mean ± columns of a square root of (n+λ)P); each point pushed through the nonlinear function, then weighted mean and covariance; gain K = P_xy P_yy⁻¹ with P_yy including R (lesson: S = P_zz + R, K = P_xz S⁻¹). | V&K §2.1, pp. 5–6, Eqs. (4), (6), (9), (10) | page images |
| 4 | Aerodynamic drag F = ½ρC_dA v² (FBS: ½ρC_dA|v|v); typical ρ = 1.3 kg/m³, C_d = 0.32, A = 2.4 m²; at 20 m/s ≈ 200 N (computed: 199.7 N). | FBS §4.1, p. 4-3 | page image; numeric (asserted) |
| 5 | Near the operating point the curve looks straight; the tangent is the linear model; it approximates the original system near the equilibrium. | FBS §6.4, p. 6-30 | page image |
| 6 | (Computed) slope dF/dv = ρC_dA v = 19.97 N per m/s ("about twenty"); at 21 m/s the line is off by 0.50 N. | computed | numeric (asserted) |
| 7 | (Computed, after the prediction) at 40 m/s: line 599 N, true 799 N, 25 % too low. | computed | numeric (asserted) |
| 8 | ẋ = f(x, u); equilibrium f(x*, u*) = 0; deviations; keep the first-order (linear) terms of the Taylor expansion; A = ∂f/∂x, B = ∂f/∂u at the equilibrium. | FBS §6.4, p. 6-30, Eqs. (6.33)–(6.35) | page image |
| 9 | Plain words: column j of A = how all the rates change when state j is nudged (column j = ∂f/∂x_j; lesson). | FBS Eq. (6.35) (definition of the Jacobian); lesson | page image |
| 10 | The notebook's cart with a pendulum: angle from straight up; upright at rest with u = 0 is an equilibrium (lesson; sin 0 = 0, θ̇ = 0 make the lesson's equations hold with p̈ = θ̈ = 0); its A and B are derivation D1. State [p, θ, ṗ, θ̇]. | lesson m07 L1 (cart-pole, FBS Eq. (3.9) without friction, J = 0, opposite sign of θ); FBS p. 3-13 | lesson text; FBS text |
| 11 | Key: a linear model is the tangent at an equilibrium; it holds near that point; far away, check it against the nonlinear model (FBS: the linearization approximates the system near the equilibrium; Fig. 6.14 compares nonlinear and linear simulations; the drag example above shows the failure far away). | FBS §6.4, p. 6-30 | page image |
| 12 | Forward difference: one small step ahead, divide the change by the step, (f(x+h) − f(x))/h; central difference: step both ways, divide by twice the step, (f(x+h) − f(x−h))/(2h). | Shi et al. §1, p. 2, Eq. (1.2); §3, p. 9, Eq. (3.11) | page images |
| 13 | Truncation error from the Taylor series: forward ∝ h (|φ''|h/2), central ∝ h² (φ'''h²/6); TM-86382: truncation error proportional to the step, T(h) = (h/2) f''. | Shi et al. §2, p. 4, Eq. (2.1); §3, p. 9, Example 1; TM-86382 p. 2, Eq. (2) | page images |
| 14 | Each computed f value carries a small error (round-off; "condition error", loss of precision, subtracting nearly equal numbers); divided by h it grows like ε/h as h shrinks. | TM-86382 pp. 1–2, Eq. (3); Shi et al. §1, p. 2, Eq. (1.3); §2, p. 4, Eq. (2.1) | page images (pp. 2, 4); text (TM p. 1) |
| 15 | (Computed) forward difference of sin at x = 1, h = 10⁻¹ … 10⁻¹⁵: falls with h like the truncation line, rises again for small h; best step on the grid 5.6 × 10⁻⁹ ("near ten to the minus eight"). | computed | numeric (asserted) |
| 16 | The central difference's sweet spot is left to the notebook; the grader asks for 10⁻⁸ accuracy. | lesson m07 L1 | lesson text |
| 17 | Key: the best step balances truncation and round-off (condition) errors. | TM-86382 p. 3, Eq. (8) and the sentence after it; Shi et al. §1, p. 2 | page image |
| 18 | The free (unforced) motion is a weighted sum of modes e^{λt}, one per eigenvalue when the eigenvalues are distinct (narration says so; FBS p. 5-13: distinct eigenvalues allow the diagonal form; repeated ones bring polynomial factors, p. 6-10, Eq. 6.11) (diagonal case x_j = e^{λ_j t} x_j(0); a pole p gives the mode e^{pt}). | FBS §5.3, p. 5-12; §9.5, p. 9-23 | page images |
| 19 | A mode decays when the real part of λ is negative and grows when it is positive; an imaginary part adds an oscillation (e^{(σ+iω)t} = e^{σt}(cos ωt + i sin ωt)). | FBS §9.2, p. 9-4, Fig. 9.2 caption; §6.2, p. 6-10 | page image (9-4); text (6-10) |
| 20 | Theorem 5.1: asymptotically stable iff all eigenvalues of A have strictly negative real part. Screen "asympt. stable ⟺ Re λ_i < 0 for all i". | FBS §5.3, p. 5-13, Theorem 5.1 | page image |
| 21 | Re λ ≤ 0 is not enough: right on the imaginary axis a mode at best keeps oscillating (Prop. 6.3: stable in the sense of Lyapunov only with scalar Jordan blocks); the double integrator q̈ = 0 has λ = 0 (twice) and x1 = x1,0 + x2,0 t grows linearly. | FBS §5.3, p. 5-13; §6.2, p. 6-11, Proposition 6.3 | page images |
| 22 | Discrete time x_{k+1} = A_d x_k (difference equation), so x_k = A_d^k x_0; stable if all eigenvalues lie within the unit circle. | M&C §12.1.3, p. 436, Eq. (12.49a); FBS §3.2, p. 3-14 | page image (M&C); text (FBS) |
| 23 | (Quick-check answer, computed) λ = +½: continuous e^{t/2} grows ("the exponential grows"), discrete (½)^k shrinks ("the powers of one half"). | computed | numeric (asserted) |
| 24 | Key: continuous time needs a negative real part; discrete time is stable when every magnitude is below one (sufficient condition, as M&C p. 436). | FBS §5.3, p. 5-13, Theorem 5.1; M&C §12.1.3, p. 436 | page images |
| 25 | Transfer function = ratio of the Laplace transforms of output and input with zero initial state; G(s) = C(sI − A)⁻¹B + D (narration: "on screen, you see how to build it from A, B, C and D"). | FBS §9.1, p. 9-2; §9.2, p. 9-4, Eq. (9.4); §6.3, p. 6-23, Eq. (6.24); §9.5, p. 9-24 | page images |
| 26 | G(s) is unbounded where sI − A cannot be inverted (det(sI − A) = 0, on screen), which is precisely the set of eigenvalues of A, the system matrix; so these eigenvalues are the poles of G. | FBS §9.5, p. 9-24 | page image |
| 27 | Example: spring–mass system with viscous friction, state x = (q̇, q), A = [−c/m −k/m; 1 0], B = [1/m; 0], output y = q; values m = 1, c = 1, k = 4 are the lecture's choice. | FBS §3.2, Example 3.1, pp. 3-11 to 3-12 | page image (3-12); text (3-11) |
| 28 | (Computed) G(s) = 1/(s² + s + 4) (narration: "its denominator is a quadratic, with coefficients one, one and four"); poles −½ ± 1.94j = eig(A). | computed (scipy ss2tf, numpy) | numeric (asserted) |
| 29 | G(0) = −CA⁻¹B + D (zero-frequency gain); the ratio of the steady-state output to a step input; the transient decays when all eigenvalues have negative real parts, so G(0) is the final value of a unit step if the system is stable. Computed G(0) = 0.25. | FBS §6.3, p. 6-20, Eq. (6.22); p. 6-24; §9.5, p. 9-23 | page images; numeric (asserted) |
| 30 | Key ("two facts to keep"): poles of G = eigenvalues of A; for a stable system, G(0) = final value of a unit step (screen: "stable system: final value of a unit step"). | FBS §9.5, pp. 9-23 to 9-24 | page images |
| 31 | Rise time 10 % → 90 % of the final value; overshoot: how far the signal first rises above the final value; settling time: stays within 2 % of the final value. (FBS lists these with the steady-state value as the key properties.) | FBS §6.3, p. 6-21, Fig. 6.9 | page image |
| 32 | (Computed) normalized spring step response: T_r ≈ 0.63 s ("about six tenths"), T_s ≈ 7.06 s ("about seven seconds"). | computed | numeric (asserted) |
| 33 | Divided by its final value the spring is the standard second-order system ωn²/(s² + 2ζωn s + ωn²) (lesson form; FBS Eq. 7.22 with k = 1); poles −ζωn ± jωn√(1−ζ²) (lesson; FBS p. 7-18: λ = −ζω0 ± ω0√(ζ²−1)); they lie at distance ωn from the origin (computed), and ζ = −Re λ/|λ| sets their angle. | lesson; FBS §7.3, p. 7-18, Eq. (7.22); p. 7-21 | page images; numeric (asserted) |
| 34 | (Computed) for the spring ζ = ¼, ωn = 2. | computed | numeric (asserted) |
| 35 | (After the prediction) doubling ωn at fixed ζ: poles move straight out (computed); the shape is set by ζ and the speed by ω0, faster for larger ω0 (time axis ω0 t); computed: same peak, peak time halved. | FBS §7.3, p. 7-19, Fig. 7.8 and text | page image; numeric (asserted) |
| 36 | The overshoot depends only on ζ (Table 7.1 / p. 7-19 give it as a function of ζ alone; the formula is not shown); derivation D2. | lesson; FBS §7.3, p. 7-19 (on screen: "lesson m07 L1; FBS §7.3", section only, because p. 7-19 prints the D2 result; SRC-V07-05) | page image |
| 37 | Settling time (2 %) T_s ≈ 4/(ζω0) (Table 7.1, an approximation: "≈"); 8 s for the spring vs 7.1 s measured (computed). | FBS §7.3, p. 7-20, Table 7.1 | page image; numeric (asserted) |
| 38 | Key: ζ sets the shape, ωn the speed; measure the metrics on the response itself (lesson's advice; the table value is approximate, as row 37 shows). | FBS §7.3, p. 7-19 | page image |
| 39 | Recap (one key block, started inside the transition block to avoid a pause): rows 11, 17, 24, 26, 35; discrete half worded as a sufficient condition ("magnitudes below one are enough"). | FBS §6.4, p. 6-30; TM-86382, p. 3; FBS Thm. 5.1, p. 5-13; M&C p. 436; FBS pp. 9-24, 7-19 | as those rows |

## Computed on screen (no citation needed)

- Drag F = ½ · 1.3 · 0.32 · 2.4 · v² = 0.4992 v²: F(20) = 199.7 N ("about two hundred"), slope 19.97 N/(m/s) ("about twenty"), error of the tangent at 21 m/s 0.50 N, at 40 m/s tangent 599 N vs 799 N, exactly 25 % low (asserted).
- Forward difference of sin at 1 in double precision, 57 step sizes from 10⁻¹ to 10⁻¹⁵: best h on the grid 5.6 × 10⁻⁹; error at 10⁻¹⁵ more than 10⁶ times the minimum; for large h the error follows |f''|h/2 within 6 % (asserted). Dashed guide lines: |f''|h/2 and 2ε|f|/h (ε = machine epsilon).
- Modes e^{σt}cos ωt for σ = −0.5 → +0.12 → −0.3, ω = 0 → 1.5, then σ = 0; λ^k for λ = 0.8 → 1.08 → 0.8 (1.08^10 = 2.16 stays inside the plot); double integrator e^{A t}[0, 1] = [t, 1] (asserted).
- Quick check λ = ½: e^{t/2} > 50 at t = 8, (½)^10 < 10⁻³ (asserted).
- Spring example m = 1, c = 1, k = 4: ss2tf → G = 1/(s² + s + 4); eig(A) = −0.5 ± 1.936j = roots of the denominator; G(0) = 0.25; step response by the matrix exponential (FBS Eq. 6.22) ends within 0.005 of 0.25 at t = 12 s; T_r = 0.63 s, T_s(2 %) = 7.06 s, measured on a 0.1 ms grid (asserted).
- ζ = c/(2√(km)) = 0.25, ωn = √(k/m) = 2; −ζωn + jωn√(1−ζ²) equals the eigenvalue; |λ| = ωn, −Re λ/|λ| = ζ; 4/(ζωn) = 8 s > 7.06 s (asserted).
- ωn = 4 at ζ = ¼: same peak value (within 0.002) and half the peak time (asserted).
- Recap sigma points: P = [[0.30, 0.10], [0.10, 0.12]], λ = 1, n = 2: five points from the Cholesky factor of 3P (asserted); the bent cloud is a sketch of a polar-to-x, y map.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| "balance systems (sketch)", "rocket on a gimbal nozzle", "cart and pendulum" | FBS p. 3-12, Fig. 3.6 |
| 2n+1 sigma points; weighted mean and covariance; S = P_zz + R, K = P_xz S⁻¹ | V&K pp. 5–6, Eqs. (4), (6), (9), (10); lesson m06 L5 |
| F = ½ρC_dA v², "textbook car values", F(20 m/s) ≈ 200 N | FBS p. 4-3; computed |
| slope dF/dv ≈ 20 N/(m/s); v = 21: off by 0.5 N; line 599 N, true 799 N, 25 % too low | computed |
| ẋ = f(x, u), f(x*, u*) = 0; δẋ = A δx + B δu; A = ∂f/∂x|*, B = ∂f/∂u|* | FBS p. 6-30, Eqs. (6.33)–(6.35) |
| x = [p θ ṗ θ̇]ᵀ; "θ from straight up"; "upright, at rest, u = 0: an equilibrium" | lesson m07 L1 |
| forward (f(x+h) − f(x))/h, error ∝ h; central (f(x+h) − f(x−h))/(2h), error ∝ h² | Shi et al. pp. 2, 4, 9, Eqs. (1.2), (2.1), (3.11) |
| "truncation", "round-off" guide lines; h ≈ 10⁻⁸ | Shi et al. Eq. (2.1); computed |
| "best step: truncation = round-off" | TM-86382 p. 3, Eq. (8) |
| e^{λt}; Re λ, Im λ; Theorem 5.1: asympt. stable ⟺ Re λ_i < 0 for all i | FBS pp. 5-12, 5-13 |
| q̈ = 0: λ = 0, 0; q(t) = q0 + q̇0 t | FBS p. 5-13 |
| x_{k+1} = A_d x_k ⇒ x_k = A_d^k x_0; unit circle; λ^k | M&C p. 436, Eq. (12.49a) |
| λ = +½: e^{t/2} grows; (½)^k shrinks | computed |
| G(s) = Y(s)/U(s) = C(sI − A)⁻¹B + D, "zero initial state" | FBS pp. 9-2, 9-4 (Eq. 9.4), 6-23 (Eq. 6.24), 9-24 |
| det(sI − A) = 0; poles of G = eigenvalues of A | FBS p. 9-24 |
| spring sketch m, c, k, u, q; A = [−1 −4; 1 0], B = [1; 0], C = [0 1], x = (q̇, q) | FBS pp. 3-11 to 3-12 (Example 3.1); computed |
| G(s) = 1/(s² + s + 4); −½ ± 1.94j | computed |
| G(0) = −CA⁻¹B + D = 0.25 | FBS p. 6-24; computed |
| 10 %, 90 %, T_r ≈ 0.6 s, overshoot, ±2 %, T_s ≈ 7.1 s; y/y∞ | FBS p. 6-21; computed |
| ωn²/(s² + 2ζωn s + ωn²); λ = −ζωn ± jωn√(1−ζ²); |λ| = ωn | lesson; FBS pp. 7-18, 7-21; computed |
| ζ = ¼, ωn = 2 → 4 | computed |
| "overshoot: a function of ζ only", "the formula: your derivation D2" | FBS p. 7-19 (Table 7.1 p. 7-20); lesson |
| T_s ≈ 4/(ζωn) = 8 s; measured 7.1 s | FBS p. 7-20, Table 7.1; computed |

## Lesson text versus book

Checked `lessons/m07/L1_linear_systems.md` against the pages above. The
Jacobian linearization (Eqs. 6.34–6.35), Theorem 5.1, the double-integrator
remark and Proposition 6.3, the step-response definitions (p. 6-21), G(0)
(p. 6-24), the poles-equal-eigenvalues statement (p. 9-24), the second-order
pole formula and the settling-time rule (§7.3) agree with FBS. Remarks:

- The lesson cites "FBS §9.5" for "the denominator is det(sI − A)": FBS p. 9-24
  states it as "G(s) is unbounded where det(sI − A) = 0"; no disagreement.
- The lesson's pole formula −ζωn ± jωn√(1−ζ²) is FBS's λ = −ζω0 ± ω0√(ζ²−1)
  rewritten for ζ < 1 (FBS p. 7-18); FBS writes ω0 for ωn.
- FBS Table 7.1 states the overshoot as a fraction (Mp); the lesson defines it in
  percent. Same quantity.
- Discrete stability: the lesson cites M&C p. 436 ("stable if all eigenvalues
  of Φ lie within the unit circle"); the lecture says the same.

## Left out (no source read, or a spoiler)

- All cart-pole A, B entries and its eigenvalue (D1, drills); the pendulum
  Jacobian (drill); the overshoot formula and per-ζ overshoot values (D2,
  drills); the peak time t_p (drill); the central-difference best step (lesson
  task); the matrix determinant lemma (notebook work).
- Pole–zero cancellation and controllability (Lesson 3).
- FBS's cruise-control linearization numbers (a = 0.01 etc.): the lecture uses
  only the drag term with FBS's typical parameters, so its own slope differs;
  FBS's figure is not reproduced.

## Narration choices for the voice (Phonon, Preston)

- "Åström and Murray" is not spoken: "the textbook Feedback Systems".
- The letter "s" is not spoken at the start of a phrase: the voice merges it into
  the word before or drops it ("is s squared" → "is squared", "in s" was heard as
  "incest", "s I minus A" as "i"). The narration therefore says "on screen, you
  see how to build it from A, B, C and D", "the matrix in brackets cannot be
  inverted" and "its denominator is a quadratic, with coefficients one, one and
  four"; "G of s" (s at the end) is fine. **Respelling request:** a lone
  lowercase "s" as a symbol ("ess").
- "h" for the step was heard as "hours": the narration says "the step",
  "twice the step", "epsilon over the step" (the screen keeps h).
- "grader" was heard as "greater": the narration says "the lesson check".
- A key-tone take of "… are the eigenvalues of A." repeated "values of A"
  (word timestamps showed real speech); the recap sentence now reads "The
  eigenvalues of A are the poles of the transfer function."
- "zeta", "omega n", "Laplace", "Jacobian", "eigenvalues", "gimbal", "epsilon",
  "unscented", "covariance", "integrator" were transcribed correctly by
  faster-whisper small.en in their clips. No new respelling needed apart from "s".
- "j" (imaginary unit) is not spoken ("a complex pair, with real part minus
  one half").

## Render

Final render after the verifier's report (scratchpad `lectures_v4/m07/L1.mp4`):
8.6 min (517 s), 49 narration blocks, 1391 words, 30 citations, 0 visual
findings, 0 style warnings, 0 take warnings. Long silences: the four
prediction pauses (2.7 s) and the quick-check pause (3.7 s) only. Title card
"about 8 minutes" (the 517 s render, rounded down).

Changes after the verification (lectures/m07/L1_linear_systems.verification.md):
#23 "… one for each eigenvalue lambda of A, when the eigenvalues are distinct";
#27 "If every eigenvalue lies inside the unit circle, the system is stable";
#30 "Discrete time is stable when every magnitude is below one"; #37 "for a
stable system, G of zero is the final value of a unit step" (on screen:
"stable system: final value of a unit step"); #48 "Stable means negative real
parts. In discrete time, magnitudes below one are enough"; #32 reworded
("… at the eigenvalues of A, the system matrix. So these eigenvalues are the
poles of G.") after Whisper heard "of A pay". Shi et al. Eq. (3.11)/Example 1
cited on p. 9 (page image read). Layout: the "design tools" line was moved off
the rocket nose; the guide lines were clipped at 10⁻¹⁰ (they end on the x
axis); the tick labels have more space; "error" and the central-difference
question were separated; "−½ ± 1.94j" sits next to its pole; the cart-pole
caption reads "θ = 0, at rest, u = 0"; the ζ/ωn key keeps the two step
responses on screen.

Frame review: a frame at the end of every block, 1 frame/s over the moving
modes, λ^k and the ωn doubling, and the changed slides again after the final
render.

Audio audit (`gnclab.audio_audit`): peak 0.81, no clipping, clicks or
overlaps. Full track: one item, "difference" → "different" (recap, similarity
0.98). Per clip: the same item plus "its" → "it's" (cart-pole block). Both are
recognizer ambiguities. Listen-check of the six changed blocks with
faster-whisper small.en: all transcribed as written, with no "A pay".
