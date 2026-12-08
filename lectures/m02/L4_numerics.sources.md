# m02.L4 — Numerics and the gravity-gradient torque: claims table

Lecture source: `lectures/m02/L4_numerics.py` (five ideas, each with a
prediction pause and/or a quick check; recap as a picture montage; layout,
helpers and colours from the approved M01 lectures and M02 L1–L3).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. **Vallado** = *Fundamentals of
Astrodynamics and Applications*, 4th ed., 2013. **Fehlberg 1968** = E. Fehlberg,
NASA TR R-287 (NTRS 19680027281). **Fehlberg 1969** = E. Fehlberg, NASA TR R-315
(NTRS 19690021375). **Doehring et al. 2024** = D. Doehring et al., *Fourth-Order
Paired-Explicit Runge-Kutta Methods*, arXiv:2408.05470. Pages are printed page
numbers. "Page image" means that I read the passage or equation from a rendered
image of the page, not from the text layer.

Page images read in this session: M&C pp. 8, 79, 83, 84, 85, 90, 92, 104, 105,
114, 118; Vallado pp. 31, 529; Fehlberg 1968 p. 1 (Introduction, PDF p. 8);
Fehlberg 1969 p. 16 (PDF p. 21); Doehring et al. 2024 p. 4. Text layer read:
M&C pp. 103–105; Vallado pp. 528–531, 536–537; Fehlberg 1968 Introduction
pp. 1–2. Open-source copies: `$S/open/fehlberg1968/`, `$S/open/fehlberg1969/`,
`$S/open/doehring2024/` (scratchpad).

**Conventions (stated in the lecture and checked on the pages).** The course
follows the lesson; M&C write J for I and L for the torque τ:

- x = [q; ω] with q̇ = ½ [ω; 0] ⊗ q (scalar last) and
  ω̇ = I⁻¹(−ω × Iω + τ(t, q, ω)) (M&C Eqs. 3.79d, 3.81, p. 84; M&C write
  ½ ω ⊗ q with ω as a pure quaternion);
- H_N = A(q)ᵀ I ω: M&C Eq. (3.79b), H_B = A(q_BI) H_I, with H_B = J ω_B;
- τ_gg = 3μ/R³ n̂ × (I n̂), n̂ the unit nadir vector in body components (M&C
  Eq. 3.155 with r^{c0} = −r n; R in the course = r in M&C);
- RK4 stages at t₀, t₀ + h/2 (twice), t₀ + h, each with its own stage state
  (Vallado Eq. 8-6).

**Examiner rule.** The lecture does not show or say: the RK4 factor for
ẋ = a x (derivation D8; the oscillation test is shown only as computed points,
and no factor value or stability limit is printed or spoken); the first component
of τ_gg for a diagonal I (derivation D7; only the lesson's vector form and one
numeric example); the step-doubling factor (the lesson says "derive the factor
yourself"; the lecture says the difference "gives you the error of the finer
one" and names the factor as the learner's task); the step-for-tolerance rule
(graded `step_for_tolerance`, drill); the |τ| = 3μ/R³ |I₃ − I₁| sin θ cos θ form
for a tilt (drill `g_gg_pitch`; the example is computed from the vector form and
shown as a vector); why δH sees attitude errors and δT does not (lesson question;
δT is not plotted); and what a drift that only halves per halving means
(check-yourself 1; the lecture shows only the 16-fold case and the flat case,
both stated in the lesson's Read section).

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Gravity-gradient torques give a passive way to keep one axis of an Earth-orbiting spacecraft pointed toward the Earth; first demonstrated on the Transit Research and Attitude Control (TRAAC) spacecraft, launched in 1962. | M&C Ch. 1, p. 8 | text + page image |
| 2 | Recap of L3: for an axisymmetric body ω₃ is constant (Eq. 3.94c) and the transverse rate turns about b₃ (Eqs. 3.97–3.98); the nutation angle θ between b₃ and H is constant (Eq. 3.106) while b₃ turns about the fixed H (p. 92, text after Eq. 3.109); a torque transverse to H changes it by L Δt ≈ H Δϑ, so a large H turns only slowly (Eq. 3.82). | M&C §3.3.4.1, pp. 90–92, Eqs. (3.94), (3.106); §3.3.3.1, p. 85, Eq. (3.82) | page images |
| 3 | q and ω form one state; q̇ = ½ [ω; 0] ⊗ q and ω̇ = I⁻¹(−ω × Iω + τ); M&C: Euler's rotational equation and a kinematics equation such as the quaternion equation "provide a complete description of the motion of a rigid body". | M&C §3.3.2, p. 84, Eqs. (3.79d), (3.81) and the text after (3.81) | page image |
| 4 | Plain-words loop: ω drives q (Eq. 3.79d); the torque may depend on the attitude (lesson; e.g. Eq. 3.155 depends on n̂ in body axes, i.e. on the attitude); the torque drives ω (Eq. 3.81). | M&C §3.3.2, p. 84, Eqs. (3.79d), (3.81) | page image |
| 5 | RK4 evaluates the derivative four times per step: at t₀, twice at t₀ + h/2, at t₀ + h, each with its own trial (stage) state. | Vallado §8.5, p. 529, Eq. (8-6) and text ("four evaluations of the equations of motion to move forward one step") | page image |
| 6 | So the torque function gets the stage time and the stage state; a gravity-gradient torque depends on the orbit position (R, n̂ at time t), so the start time at every stage gives a wrong torque, and the error shows in the result. | Vallado §8.5, p. 529, Eq. (8-6) (f evaluated at the stage time and stage state); M&C §3.3.6.1, p. 104, Eq. (3.155) (τ depends on r = R n̂) | page images |
| 7 | Quick-check answer: four calls per step, one per stage. | Vallado §8.5, p. 529, Eq. (8-6) | page image; numeric (calls counted in the scene code) |
| 8 | Key: every stage gets its own time and state; normalise q after the full step "as in Module one" (course procedure, lesson L4 and M01 L4). | Vallado §8.5, p. 529, Eq. (8-6) | page image |
| 9 | RK4 has fourth-order global error (fifth-order local); so for a smooth problem and a small enough step (asymptotic range) the error behaves as C Δt⁴ and halving the step divides it by about 16. | Vallado §8.5, p. 529 (paragraph above Fig. 8-2: a fourth-order method has "fifth-order local error and fourth-order global error") | page image |
| 10 | The step size depends on the most rapidly varying component of what you integrate and how accurately you want to track it. (The slow-tumble-plus-fast-wobble curve is an illustration of sampling, labelled as such.) | Vallado §8.5.1, p. 536 | text |
| 11 | For the test ẋ = a x, one RK4 step multiplies the state by a fixed factor (a polynomial in z = aΔt; derivation D8, named only); a method is stable for a mode while |P(Δt λ)| ≤ 1; too large a step makes the factor exceed one and the solution grows. | Doehring et al. 2024, §2.2, p. 4, Eq. (2.7) (definition of absolute stability); the growth is shown as computed RK4 steps | page image; numeric (asserted) |
| 12 | Step doubling: integrate with Δt and with Δt/2 (recomputing two steps as one step of double size); narrated as "the classic way to check the step of a Runge Kutta method" (lesson wording); applied to single steps it was the standard step-size control for Runge-Kutta formulas (Fehlberg 1969: "the standard stepsize control procedure (recomputation of two steps as one step with double stepsize)"; Fehlberg 1968: Richardson's extrapolation to the limit as a step-size control device, which practically doubles the effort). With the error model C Δtᵖ the difference of the two runs gives the error of the finer run (lesson; factor left to the learner). | Fehlberg 1968, Introduction, pp. 1–2; Fehlberg 1969, p. 16 | page images (Fehlberg 1969 p. 16; Fehlberg 1968 p. 1) + text (Fehlberg 1968 p. 2) |
| 13 | Embedded methods (Runge-Kutta-Fehlberg) perform two integrations of different order at each step, compare them and adjust the step; the course uses a fixed step, chosen by a study (Vallado §8.5.1 discusses choosing a fixed step). | Vallado §8.5, pp. 530–531; §8.5.1, p. 536 | text |
| 14 | Key: measure, do not guess; halve the step and compare. | Fehlberg 1969, p. 16 | page image |
| 15 | Torque-free, the exact motion keeps the inertial angular momentum vector (Eq. 3.58: Ḣ_I = L_I, only in a non-rotating frame) and the kinetic energy (Eq. 3.77: Ė = ω·L) constant; H_N = A(q)ᵀ I ω (Eq. 3.79b). | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eqs. (3.77), (3.79b) | page images |
| 16 | Prediction answer (computed): drift 4.8e-6, 3.0e-7, 1.9e-8 for Δt = 0.4, 0.2, 0.1 s; ratios 15.9 and 16.0 = fourth order "as promised" (Vallado's global order). | Vallado §8.5, p. 529 | page image; numeric (asserted) |
| 17 | A tiny stray torque (5e-7 N m, a "bug") gives a drift that does not shrink with the step; such a drift does not come from the step size (step error ∝ Δt⁴), so look for a model error (wrong sign, wrong frame for I: lesson list). | M&C §3.3.1, p. 79, Eq. (3.58) (a torque changes H_I); Vallado §8.5, p. 529 | page images; numeric (asserted) |
| 18 | Key: drift is a free health check; with RK4 it should fall at least about 16-fold per halving, once the step is small (O(Δt⁴) global error; shown for δH: 15.9, 16.0). | Vallado §8.5, p. 529 | page image |
| 19 | Gravity falls off as μ/r² (g = −μ r / r³); so it pulls harder on the near end than on the far end; any nonsymmetrical rigid body in a gravity field is subject to a gravity-gradient torque. | M&C §3.3.6.1, pp. 103–104, Eq. (3.153) | text (p. 103) + page image (p. 104) |
| 20 | First-order expansion of gravity across the body (Eq. 3.150), spherically symmetric field: τ_gg = 3μ/R³ n̂ × (I n̂); R the orbit radius, n̂ the unit nadir vector in body components. | M&C §3.3.6.1, pp. 103–104, Eqs. (3.150), (3.153)–(3.155) | text (p. 103) + page image (p. 104) |
| 21 | Worked example at 500 km (course constants μ = 3.986004418e14 m³/s², R⊕ = 6378.137 km): I = diag(140, 160, 40) kg m², tilt 20° about b₂ → n̂_B = (−0.34, 0, 0.94), τ = (0, −118, 0) μN m; it turns b₃ back toward the Earth. | Vallado §1.3.5, p. 31 (constants); formula as row 20 | page image; numeric (asserted) |
| 22 | The torque vanishes if the radius vector is along any principal axis; the gravity-gradient torque tends to align the principal axis of minimum inertia with the nadir vector; gravity-gradient booms with a tip mass are used for passive stabilisation. | M&C §3.3.6.1, p. 104 (text after Eq. 3.155); p. 105 | page images |
| 23 | Magnitude ∝ 1/R³; for a circular orbit μ/R³ = n² (Eq. 3.180 with e = 0), so 3μ/R³ = 3n² (Eq. 3.181). | M&C §3.3.6.1, p. 104; §3.3.8, p. 114, Eqs. (3.180), (3.181) | page images; numeric (asserted) |
| 23b | At 500 km (course constants) 3μ/R³ ≈ 3.7e-6 s⁻² (computed); with inertia differences of 100 kg m² the torque is at most of order 1e-4 N m (computed: max 1.8e-4 N m for this I). | Vallado §1.3.5, p. 31 (constants) | page image; numeric (asserted) |
| 24 | Quick-check answer: the torque is perpendicular to the radius vector (so to n̂); it cannot provide stability against rotations about the nadir vector. | M&C §3.3.6.1, p. 104 (perpendicular); p. 105 (no stability about the nadir vector) | page images; numeric (τ·n̂ = 0 asserted) |
| 25 | Key: gravity gradient turns the minimum-inertia axis toward the Earth; about the nadir itself another control is needed (M&C: "controlled either by active means or by employing a momentum wheel"). | M&C §3.3.6.1, p. 105 | page image |
| 26 | Recap (key, one block): rows 3, 8, 9 ("once the step is small enough"), 18, 22. | M&C §3.3.2, p. 84; Vallado §8.5, p. 529, Eq. (8-6); M&C §3.3.6.1, p. 105 | as the rows named |

## Changes after the independent claim check

Source: lectures/m02/L4_numerics.verification.md (v1). Every WRONG,
UNSUPPORTED and layout item was applied.

| item | change |
|---|---|
| #1 WRONG (caption), UNSUPPORTED (year) | Narration: "The Transit Research and Attitude Control satellite, launched in nineteen sixty two, was the first to show it." (1962 is the launch year, M&C p. 8.) Caption "TRAAC, 1962 (sketch)" → "gravity-gradient boom (generic sketch)"; the drawing is not named after TRAAC. |
| #16 UNSUPPORTED | "So for a smooth problem and a small enough step, the error behaves like a constant, times the step to the fourth power." (C Δt⁴ holds only asymptotically: the verifier found a ratio of 8.7 for h = 2 → 1 on the oscillator.) |
| #21 UNSUPPORTED | "This is the standard way to control the step …" → the lesson wording "This is the classic way to check the step of a Runge Kutta method." |
| #29 UNSUPPORTED | Key: "With Runge Kutta four, it should fall at least about sixteen fold per halving, once the step is small." (δT falls 20–23 fold in the same case.) |
| #34 WRONG | Dumbbell now turns clockwise, `Rotate(db, angle=-np.radians(TILT), about_point=cm)`, from 20° to tilt 0, so the picture matches "tilt 0: τ = 0"; b₃ label moved 0.8 to the right of the lower ball. |
| #41 UNSUPPORTED | Recap: "… falls about sixteen fold per halving, once the step is small enough." ("while the step is stable" removed.) Thumbnail 3 is now the Δt / Δt/2 error bars with "÷16" under the caption "error ≈ C Δt⁴" (the spiral and the Doehring cite are gone from the recap). |
| layout 2:14–2:46 | Orbit stage labels "1", "2, 3", "4" moved up (buff 0.45) off the satellite squares. |
| layout 5:34 | Near-end gravity arrow shortened (1.1 instead of 1.25; far end 0.85 instead of 0.95; near still longer), tip clear of the Earth. |
| layout 6:06–6:24 | Red turn arrow drawn at radius 1.95, outside the rod and ball; the 20° angle arc and its label fade out first. |
| layout 6:25–7:23 | Dumbbell ends at tilt 0 (#34); b₃ label clear of the ball. |
| layout 7:28–7:46 | Recap captions: "7-number state"; row 2 thumbnails spread to x = ±3.3 so the two captions are far apart; thumbnail 5 nadir dashes shortened, clear of "axis". |
| silence 7:40.5 | The two recap key blocks are merged into one key block (two key blocks in a row leave pre + post + gap ≈ 1.4 s). |

Not changed (optional points): "symmetric body" (#4), extra cite for #7,
"toward the Earth" (#39, #42; M&C p. 8 wording).

## Computed on screen (no citation needed)

- One derivative of the 7-number state: I = diag(10, 15, 20) kg m², q = identity,
  ω = (0.4, 0.05, −0.3) rad/s → ẋ = (0.2000, 0.0250, −0.1500, 0.0000, 0.0075,
  −0.0800, −0.0050) (asserted; the first four are ½ω and 0 because q is the
  identity).
- RK4 stage diagram: the sample ODE y′ = 1.6 cos(2.2 t) − 0.9 y, y₀ = −0.25,
  h = 1 is integrated with the real stage formulas; the two midpoint slopes are
  different (asserted). Calls per step counted: t₀, t₀ + h/2, t₀ + h/2, t₀ + h
  (asserted).
- Orbit picture of chapter 2: positions at the three stage times on a circular
  arc, "step drawn large" (schematic, no numbers).
- Error bars Δt vs Δt/2 with height ratio 16 (schematic of row 9).
- Sampling picture: 0.85 sin(0.55 t) + 0.4 sin(4.2 t), samples every 1.5 s
  (illustration, labelled "fast part missed").
- Pure oscillation ẏ₁ = y₂, ẏ₂ = −y₁ with real RK4 steps: h = 1 s (about six
  steps per turn, 2π/1 = 6.28): 60 steps, the radius falls monotonically
  (asserted: below 0.75 after 60 steps, above 0.99 after one); h = 3 s: three
  steps, the radius grows above 3 (asserted). No factor value is shown.
  The 60 inward points (chapter 3) are drawn as dots only (yellow to orange, oldest to
  newest), with a dashed circle at the last radius; a joining line would
  draw a web, because the points lie about 57° apart.
- Drift study: same body and ω as above, 120 s, Δt = 0.4, 0.2, 0.1 s, RK4 with
  q normalised after each step: δH = 4.8e-6, 3.0e-7, 1.9e-8, ratios 15.9, 16.0
  (asserted); with a stray body torque (0, 0, 5e-7) N m: δH = 6.1e-6, 4.35e-6,
  4.34e-6 (flat, asserted).
- Gravity gradient: μ = 3.986004418e14 m³/s², R = 6378.137 km + 500 km:
  3μ/R³ = 3.67e-6 s⁻² = 3n² (asserted); I = diag(140, 160, 40) kg m², tilt 20°:
  n̂_B = (−0.34, 0.00, 0.94), τ = (0, −118, 0) μN m, τ·n̂ = 0, zero torque at
  tilt 0 (asserted); maximum |τ| over tilts about b₂ = 1.8e-4 N m with
  I₁ − I₃ = 100 kg m² (asserted, "of order 1e-4 N m at most"). The restoring
  direction: b₂ out of the screen, τ along −b₂ turns b₃ clockwise toward the
  nadir (asserted sign).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| recap: "ω₃ constant", dashed ring of ω⊥ about b₃ | M&C p. 90, Eqs. (3.94), (3.97) |
| recap: "θ constant", b₃ cone about H | M&C p. 92, Eq. (3.106) and text after Eq. (3.109) |
| recap: "turn rate = τ/H" | M&C p. 85, Eq. (3.82) (L Δt ≈ H Δϑ) |
| x = [q; ω], "7 numbers" | M&C p. 84 (quaternion 4 + rate 3) |
| ẋ = [½[ω;0] ⊗ q ; I⁻¹(−ω×Iω + τ(t, q, ω))] | M&C p. 84, Eqs. (3.79d), (3.81) (J → I, L → τ); lesson L4 |
| "kinematics (Module 1)", "Euler's equations (lesson 2)" | course structure |
| loop ω → q → τ → ω ("drives", "can change", "drives") | M&C Eqs. (3.79d), (3.81); τ(t, q, ω) of the lesson |
| numeric x and ẋ | computed (asserted) |
| stage points 1–4 on the axis t₀, t₀ + h/2, t₀ + h | Vallado p. 529, Eq. (8-6) |
| τ(t, q, ω), t = ?, "t = t_stage, x = x_stage" | Vallado Eq. (8-6) (f(t, y) at stage values) |
| "calls per step = 4" | Vallado p. 529 |
| q ← q/‖q‖ | course procedure (M01 L4, lesson L4 "normalise q") |
| error ≈ C Δt⁴, "÷16" | Vallado p. 529 (fourth-order global error) |
| "fastest motion sets the step" | Vallado p. 536 |
| "the factor: derivation D8", "step too large: grows" | Doehring et al. 2024, Eq. (2.7); computed spiral |
| x(Δt), x(Δt/2), "difference: you know it", "true value: unknown", "error of the finer run: derive the factor (lesson)" | Fehlberg 1968 p. 1–2; Fehlberg 1969 p. 16; lesson L4 |
| "embedded methods (Fehlberg): two orders in every step, step adapts to their difference" | Vallado pp. 530–531 |
| "this course: a fixed step, chosen by a study" | course instruction (lesson L4); Vallado p. 536 |
| T = const, H_N = A(q)ᵀ I ω = const | M&C p. 79, Eq. (3.58); p. 83, Eqs. (3.77), (3.79b) |
| δH = max_k ‖H_N(t_k) − H_N(t₀)‖ / ‖H_N(t₀)‖ | lesson L4 definition (course) |
| log-log plot of δH; values and ÷15.9, ÷16.0 | computed (asserted) |
| "with a stray torque", "flat drift: a model error", "sign? frame of I? torque?" | computed; lesson L4 list of model errors |
| τ_gg = 3μ/R³ n̂ × (I n̂) | M&C p. 104, Eq. (3.155) (J^c → I, r → R) |
| "R: orbit radius", "n: unit nadir vector, in B", "its components: derivation D7" | M&C p. 104 (n = body-frame nadir unit vector); lesson L4 |
| "forces not to scale" (two gravity arrows, near one longer) | M&C p. 104, Eq. (3.153) (μ/r²) |
| I = diag(140, 160, 40), n̂_B, τ in μN m, "500 km altitude" | computed (asserted) |
| "tilt 0: τ = 0" | M&C p. 104 (vanishes along a principal axis); computed |
| "minimum axis turns toward the nadir", "gravity-gradient boom: passive" | M&C p. 105 |
| 3μ/R³ = 3n², "circular orbit, n = mean motion" | M&C p. 114, Eqs. (3.180)–(3.181) with e = 0 |
| ≈ 3.7 × 10⁻⁶ s⁻² (500 km); ΔI = 100: |τ| ~ 10⁻⁴ N m | computed (asserted) from Vallado p. 31 constants |
| τ ⊥ n̂ | M&C p. 104 |
| recap captions: "7-number state", "stage time and state", "error ≈ C Δt⁴", "δH: ÷16 per halving", "minimum axis to nadir" | rows 3, 8, 9, 18, 22 |

## Lesson text versus book

Checked `lessons/m02/L4_numerics.md` (Read section) against the pages above. The
formulas agree: Eqs. (3.79d), (3.81) (p. 84), Vallado Eq. (8-6) and the order
statement (p. 529), §8.5.1 (p. 536), Doehring Eq. (2.7) (p. 4), Fehlberg 1968
Introduction and Fehlberg 1969 p. 16, Vallado pp. 530–531 (RKF), M&C Eqs.
(3.58), (3.77) (pp. 79, 83), Eq. (3.155) and its properties (p. 104), p. 105
(minimum axis, booms, no stability about the nadir vector), Eqs. (3.180)–(3.181)
(p. 114) and Eq. (3.198) (p. 118: J₃ < J₁ < J₂, i.e. I_nadir < I_roll < I_pitch).
Remarks, no disagreement:

- The lesson cites "M&C Eqs. 3.58, 3.77" for the conservation of T and H_N.
  Eq. (3.77) is the energy rate Ė = ω·L, so T is constant when L = 0; that is
  the lesson's use. The lecture cites the same.
- The lesson writes "with R the orbit radius" for M&C's r (the distance from the
  centre of the central body, M&C p. 104). Same quantity.
- M&C Eq. (3.79d) writes q̇ = ½ ω ⊗ q with ω a pure quaternion; the lesson and
  the lecture write ½ [ω; 0] ⊗ q. Same.

## Left out (no source read, or a spoiler)

- The DeBra-Delp region and the full roll/yaw stability map (M&C pp. 117–118):
  outside the lesson's Read section depth; only the p. 105 rule is used. The
  lesson's I_nadir < I_roll < I_pitch case (Eq. 3.198) is not in the lecture,
  to keep five ideas.
- Libration dampers and the timing of boom deployment (M&C p. 105): read, left
  out (side topics).
- Forward Euler's energy gain: not in the lesson's Read section; left out.
- δT (energy drift) is not plotted: in the computed example it falls by 20–27
  per halving, not 16, and the lesson asks the learner why δH and δT behave
  differently.
- The RK4 stability factor and limit (D8), the step-doubling factor, the
  step-for-tolerance rule, the D7 components, the sin θ cos θ tilt form: spoilers,
  named only.

## Narration changes for the voice (Phonon, Preston)

Changes after the first fast check (Whisper and signal checks in the take
selection):

- "RK4" in narration: the audit expands the spelled letters "R K" as an
  attitude-matrix symbol ("matrix R, K four") and then reports "matrix" as
  missing in every take. The narration now says "Runge Kutta four" (or "Runge
  Kutta" where the order is not needed); the screen keeps "RK4".
- "Runge Kutta Fehlberg" was heard "feelberg" in every take: the name is now
  only on screen (citation); the narration says "Embedded Runge Kutta methods".
  Respelling request: "Fehlberg" (German: FAIL-bairk).
- "Run twice, with delta t, and with half of it" (hiccup) → "Run the same case
  twice. Use delta t once, and half of it once."
- "You halve the step" (heard "have", hiccup) → "You cut the step in half".
- "a wrong frame for I" (heard "eye") → "a wrong frame for the inertia".
- "Let's compute it. A tumbling body …" (hiccup) → "Take a tumbling body …, and
  run it for two minutes."
- "How strong is it? …" (hiccups, in two rounds) → split into two blocks: "How strong is this
  torque? It shrinks as one over R cubed. …" and "For five hundred kilometers, the value is …
  Take inertia differences of one hundred. Then …" (the second block had hiccups as "At five
  hundred kilometers, …").
- "Use delta t once" ("t" not heard) → "Use your step once, and half of it once".
- Key "Measure, do not guess" (style check: prompt word) → "Measure the error,
  instead of assuming it."
- "In nineteen sixty two": Whisper writes the year as digits and the audit
  compares "one nine six"; recogniser ambiguity (the audio says "nineteen sixty
  two"), kept.
- Audio audit, final render (after the claim check; 42 clips, 8.1 min):
  peak 0.79, 0 clipping, 0 clicks, 0 overlaps; full-track speech check: only
  the year above (sim 0.93). Per-clip items, both normaliser artefacts, kept:
  "kilometers" -> "km" (6:09; Whisper writes the unit as an abbreviation) and
  insert "minus" (2:47.8; Whisper writes "Runge-Kutta-4", and the hyphen
  before 4 is read as a minus sign; the word "four" is heard correctly, and
  three re-transcriptions of the rendered slot give clean text).
- Silences in the final render: six intended pauses only (think pauses
  2.7–2.8 s, quick checks 3.7 s); the 1.4 s gap between two recap key blocks
  is gone (blocks merged).
