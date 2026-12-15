# m01.L4 — Attitude kinematics and integration: claims table

Lecture source: `lectures/m01/L4_kinematics.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved L1–L3 lectures).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. **Vallado** = *Fundamentals of
Astrodynamics and Applications*, 4th ed., 2013. **Solà 2017** = J. Solà,
"Quaternion kinematics for the error-state Kalman filter", arXiv:1711.02508v1
(open; Hamilton convention). **Blaha & Gilmore 1973** = R. J. Blaha, J. P.
Gilmore, *Strapdown System Performance Optimization Test Evaluations (SPOT)*,
Vol. I, MIT Charles Stark Draper Laboratory R-743, NASA CR-135484, 1973,
https://ntrs.nasa.gov/citations/19730022877 (open). Pages are printed page
numbers. "Page image" means that I read the passage or equation from a rendered
image of the page, not from the text layer.

Page images read in this session: M&C pp. 38, 59, 67, 68, 69, 71, 75, 140, 222,
251, 252; Vallado pp. 528, 529; Solà pp. 51, 52; Blaha & Gilmore pp. v, 3-11,
4-20, 4-21, 5-15, 5-16, 5-21. Text layer read: M&C pp. 18, 67–74, 140, 222,
251–252; Blaha & Gilmore abstract, ToC, pp. ii–v; Solà pp. 50–53.

**Conventions (stated in the lecture and checked on the pages).** The course
follows the lesson and M&C: scalar-last quaternion (Eq. 2.124), product ⊗ with
A(q ⊗ p) = A(q) A(p) (Eq. 2.133), ω = ω^{BN}_B, the rate of B relative to N in B
components (Eq. 3.4 and p. 71: for A_GF the rate is ω^{GF}_G), Ȧ = −[ω×]A
(Eq. 3.3), q̇ = ½ ω ⊗ q (Eq. 3.18; M&C write ω for the pure quaternion [ω; 0], the
lesson and the lecture write [ω; 0]). Solà uses the Hamilton product, so his
exact step q_{n+1} = q_n ⊗ q{uωΔt} (Eq. 228) composes on the other side; the
lecture uses the M&C form q₊ = δq ⊗ q (M&C Eq. 6.60, p. 251). The scene code
asserts that Eq. (3.18) reproduces Eq. (3.3) through A(q) (Eq. 2.125), that
qᵀq̇ = 0, and that the exact step equals the matrix exponential of the
constant-rate kinematics, all with an M&C product typed from Eq. (2.82a) and
checked against scipy (passive = transpose).

**Examiner rule.** The lecture does not write out Ξ(q) (the lesson's "Write Ξ
out yourself"; M&C Eq. 2.88), the scalar rate q̇4 (derivation D6), any
quaternion product in components, or a measured order slope (the notebook asks
the learner to predict it before running). It does not answer the lesson's
"Check yourself" questions 2 and 3 (it names question 3 as the place to work
out why forward Euler makes the norm grow). Q1 (why δq composes on the left) is
answered in the lesson's Read section itself, and the lecture says it at that
level. "Global error of fourth order" is stated as in the lesson's Read section
(Vallado p. 529); the drill's numeric factors are not given. The worked numbers
(0.5 rad/s for 0.1 s; ω = (0.3, 0, 0.4) rad/s; y′ = y; the lesson's ω(t) for the
norm plot; the coning run) are fixed examples, not drill items. The zero-rate
quick check says what goes wrong mathematically and that zero rate means the
identity quaternion; the lesson itself says "Watch ω = 0".

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | A NASA-sponsored Draper Laboratory program packaged a strapdown inertial system in an Apollo gimbal fixture; its attitude algorithm is a quaternion algorithm (first- and third-order expansions); in the coning tests the algorithms ran at 100 iterations per second (narration: "in key tests it ran a hundred times a second"). Report dated 1973 (screen). | Blaha & Gilmore 1973, Abstract p. v; Acknowledgment p. ii; §5.2.2.a, p. 5-15; p. 5-21 | page images (pp. v, 5-15, 5-21); text (p. ii) |
| 2 | Strapdown = gyro solidly attached to the spacecraft; spacecraft gyros are almost exclusively used in strapdown mode; rate gyros read angular rates, rate-integrating gyros measure integrated rates (angular displacements); hence "the computer gets rates, or their integrals" and the arrow label "gyro data" (the Draper system used pulsed integrating gyros, Blaha p. 3-11). | M&C §4.7, p. 140; Blaha & Gilmore 1973, p. 3-11 | page image |
| 3 | Spacecraft rate gyros measure how fast the body turns (question set-up). | M&C §4.7, p. 140 | page image |
| 4 | Recap of L3: q = [e sin(φ/2); cos(φ/2)]; q and −q give the same attitude; with M&C's product quaternions chain in the order of the matrices, newest turn on the left. | M&C §2.9.3, pp. 45, 47, Eqs. (2.124), (2.133) | as in L3 sources (page images there) |
| 5 | Kinematics covers motion without consideration of forces or torques; with forces and torques one is in dynamics (Module 2). | M&C Ch. 3, p. 67 | page image |
| 6 | ω is the rate of frame B relative to N, with components in B. | M&C §3.1.1, p. 69, Eq. (3.4); §3.2, p. 71 | page images |
| 7 | Over a short step the body turns by the small rotation vector ωΔt; a small rotation is I − [Δϑ×]; in the limit Ȧ = −[ω×]A. | M&C §3.1.1, pp. 68–69, Eqs. (3.1)–(3.4) | page images; numeric (Eq. 3.18 ↔ 3.3 asserted) |
| 8 | Plain words: new attitude = small turn applied to the old one, on the left, as the newest turn in a chain. | M&C §3.1.1, p. 68, Eq. (3.1) (A(t+Δt) A(t)ᵀ is the small rotation); §2.4, p. 27, Eq. (2.47) | page image (p. 68); L1 sources (p. 27) |
| 9 | Key: Ȧ = −[ω×]A; body rates drive the attitude. | M&C §3.1.1, pp. 68–69, Eqs. (3.3), (3.4) | page images |
| 10 | As a quaternion, the small turn is δq ≈ [ωΔt/2; 1]; it composes on the left, q(t+Δt) = δq ⊗ q(t); the limit gives q̇ = ½[ω; 0] ⊗ q. | M&C §2.10, p. 59, Eq. (2.184); §3.2.1, p. 71, Eqs. (3.16)–(3.18) | page images; numeric |
| 11 | Eq. (3.18) is linear in q (q̇ = ½Ω(ω)q); it contains no sine, cosine or division. | M&C §3.2.1, p. 71, Eq. (3.18) | page image (description of the equation) |
| 12 | Two of the Euler angle rates (ψ̇ and φ̇) can become infinitely large at gimbal lock (sin(θ−θ0) → 0, unless ω is orthogonal to a certain axis); Eq. (3.18) has no such point. | M&C §3.2.5, p. 75, Eqs. (3.38)–(3.39); §3.2.1, p. 71 | page images |
| 13 | q̇ is also linear in ω through a 4×3 matrix: q̇ = ½Ξ(q)ω. (Ξ not written out: lesson exercise; D6 named.) | M&C §3.2.1, p. 71, Eq. (3.20) | page image |
| 14 | Picture: spin about n3 at 0.5 rad/s; on the (q4, q3) circle q sits at half the body angle, and q̇ is tangent to the circle. | M&C §2.9.3, p. 45, Eq. (2.124); §3.2.1, p. 71, Eqs. (3.18), (3.19) | page images; numeric (|q̇| = 0.25, q·q̇ = 0 asserted) |
| 15 | qᵀq̇ = 0, so the exact solution keeps ‖q‖ = 1; a numerical integrator only approximates it (why forward Euler grows the norm: lesson's Check-yourself Q3). | M&C §3.2.1, p. 71, Eq. (3.19); lesson L4 | page image |
| 16 | Key: q̇ = ½[ω; 0] ⊗ q with M&C's product; linear; norm-preserving. | M&C §3.2.1, p. 71, Eqs. (3.18), (3.19) | page image |
| 17 | Constant rate over the step: the body turns about the fixed axis ω/‖ω‖ by ‖ω‖Δt; build that quaternion and compose on the left. | Solà 2017, §4.6.2, p. 51, Eq. (228) (constant axis; Hamilton, other side); M&C §6.2.2, pp. 251–252, Eqs. (6.60)–(6.62); §2.9.3, p. 45, Eq. (2.124) | page images; numeric (equals matrix exponential, asserted) |
| 18 | M&C use this discrete step (Eqs. 6.60–6.62) to propagate the quaternion in their multiplicative extended Kalman filter, driven by the estimated angular velocity (narration: "multiplicative Kalman filter"). | M&C §6.2.1, p. 240 (all their attitude filters use a variant of the MEKF); §6.2.2, pp. 251–252, Eqs. (6.60)–(6.62) | page images |
| 19 | Plain: product of two unit quaternions has unit norm, so the zeroth-order (constant-rate) integrator gives unit quaternions by construction. | Solà 2017, §4.6.2, p. 52 | page image; numeric (asserted) |
| 20 | Quick check ω = 0: the axis ω/‖ω‖ divides by zero; no rate means no turn, the identity quaternion. | M&C §2.7, p. 39, Eq. (2.90); §2.9.3, p. 45, Eq. (2.124) (φ = 0) | as in L3 sources; numeric |
| 21 | Key: constant rate → exact step, composed on the left, norm-preserving. | M&C §6.2.2, pp. 251–252, Eqs. (6.60)–(6.62); Solà 2017, pp. 51–52 | page images |
| 22 | With a varying rate (varying axis) the constant-rate step is no longer exact (Solà's correction term); a general integrator is needed; the simplest, Euler, is a first-order Taylor series: slope at the start times the step. | Solà 2017, §4.6.2, pp. 51–52, Eq. (227); Vallado §8.5, p. 528, Eq. (8-5) | page images |
| 23 | Classical RK4: four slope evaluations (start, two at the midpoint, end), weighted 1, 2, 2, 1 over 6. | Vallado §8.5, pp. 528–529, Eq. (8-6) | page image |
| 24 | RK4 is a fourth-order method: fourth-order global error. | Vallado §8.5, p. 529 | page image |
| 25 | Course rule (lesson L4): normalise q ← q/‖q‖ after each step (screen "course rule: after each step"). Solà only says to check the norm over time and to re-normalise "if needed"; M&C explicitly normalise the quaternion estimates of a simple filter "for numerical precision". (Reworded 2026-12-15, SRC-M01-11: the earlier wording read as if Solà prescribed per-step normalising.) | Solà 2017, §4.6.2, p. 52; M&C §5.8, p. 222; lesson L4 | page images |
| 26 | Key: varying ω → RK4 step on q̇, then normalise. | Vallado §8.5, p. 529, Eq. (8-6); Solà 2017, p. 52 | page images |
| 27 | Rotations (matrix and quaternion products) do not commute in general (narration: "in general", "you usually end up somewhere else"); rotations about one axis commute (M&C Eq. 2.134). | M&C §2.1, p. 18; §2.7, p. 38 | text (p. 18); page image (p. 38); numeric (90°/90° example asserted) |
| 28 | Two body axes oscillating 90° out of phase is a coning environment; the third axis traces a cone. | Blaha & Gilmore 1973, §4.3.5.c, p. 4-20; §5.2.2.a, p. 5-15 | page images |
| 29 | In the Draper report, the attitude algorithm compensates coning (detects the oscillatory inputs and cancels the coning drift); the remaining coning error grows with coning frequency × update interval (normalised response vs fΔt). | Blaha & Gilmore 1973, §3.2.3, p. 3-11; §5.2.2.a, pp. 5-15, 5-21; Fig. 4.3.8, p. 4-21 | page images |
| 30 | Key: when the rate vector turns, the order of small turns matters; the Draper algorithm compensates (scoped to the one report). | M&C §2.7, p. 38; Blaha & Gilmore 1973, pp. 3-11, 5-15 | page images |
| 31 | Recap (key): the five takeaways above. | M&C §3.1.1, §3.2.1, pp. 68–71; §6.2.2, p. 251; Vallado §8.5, p. 529; Blaha & Gilmore 1973, p. 5-15 | as rows 9, 16, 21, 26, 30 |

## Computed on screen (no citation needed)

- Chapter 1: ‖ω‖ = 0.5 rad/s, Δt = 0.1 s → ‖ω‖Δt = 0.05 rad ≈ 2.9° (asserted).
- Chapter 2: spin about n3 at 0.5 rad/s; q = [0, 0, sin(φ/2), cos(φ/2)]; q̇ from
  Eq. (3.18) is tangent to the (q4, q3) circle with |q̇| = 0.25 (asserted).
- Chapter 3: ω = (0.3, 0, 0.4) rad/s, ‖ω‖ = 0.5, e = (0.6, 0, 0.8), Δt = 0.1 s,
  φ = 0.05 rad, δq = (0.0150, 0.0000, 0.0200, 0.9997), ‖δq ⊗ q‖ = 1 (asserted);
  δq at ω = 0 is (0, 0, 0, 1).
- Chapter 4: y′ = y, y(0) = 1, h = 1: exact e = 2.72, Euler 2.00, RK4 2.71; the four
  slopes 1, 1.5, 1.75, 2.75 (asserted). Plain RK4 on q with the lesson's
  ω(t) = (0.3 cos 2t, 0.3 sin 2t, 0.1), h = 0.5 s, 60 s: ‖q‖ = 1.0007 at the end
  (curve of ‖q‖ − 1 plotted); with normalisation after each step ‖q‖ − 1 = 0
  (asserted).
- Chapter 5: 90° about axis 1 then 2 versus the reverse gives different
  attitudes (asserted). Coning ω_B = (0.5 cos 2t, 0.5 sin 2t, 0) rad/s, each
  component averages to zero over a cycle (asserted); integrated with 16,000
  exact small steps over 4 cycles: net turn 44° about (0.24, 0, 0.97), i.e.
  mostly about the third axis (asserted). Cross-check, not shown: Blaha's
  drift-rate formula (Eq. 4.3.8, p. 4-20) with angle amplitudes 0.25 rad gives
  0.0625 rad/s, 45° over 4 cycles.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L3 recap: `q = [e sin(φ/2); cos(φ/2)]`, `A(−q) = A(q)`, `q_CN = q_CB ⊗ q_BN` | M&C p. 45, Eq. (2.124); p. 47, Eq. (2.133) |
| "ω: rate of B relative to N, components in B" | M&C p. 69, Eq. (3.4); p. 71 |
| `A(t+Δt) ≈ (I − [ωΔt×]) A(t)` ⇒ `Ȧ = −[ω×]A` | M&C p. 68, Eqs. (3.1)–(3.3) (G = B, F = N) |
| `δq ≈ [ωΔt/2; 1]` | M&C p. 59, Eq. (2.184); p. 71, Eq. (3.17) |
| `q(t+Δt) = δq ⊗ q(t)` | M&C p. 71, Eq. (3.17) |
| `q̇ = ½ [ω; 0] ⊗ q` | M&C p. 71, Eq. (3.18) |
| `q̇ = ½ Ξ(q) ω`, "a 4 × 3 matrix" | M&C p. 71, Eq. (3.20); p. 38, Eq. (2.88) (4 × 3) |
| "Euler angle rates: infinite at gimbal lock" | M&C p. 75, text after Eq. (3.39) |
| (q4, q3) circle, φ and φ/2 readouts, tangent `q̇` | Eq. (2.124); Eqs. (3.18), (3.19); computed |
| `qᵀq̇ = 0 ⇒ ‖q‖ = 1` | M&C p. 71, Eq. (3.19) |
| `e = ω/‖ω‖`, `φ = ‖ω‖Δt`, `δq = [e sin(φ/2); cos(φ/2)]`, `q₊ = δq ⊗ q` | M&C pp. 251–252, Eqs. (6.60)–(6.62) (ψ = sin(½‖ω‖Δt) ω/‖ω‖); Eq. (2.124); Solà p. 51, Eq. (228) |
| `‖δq‖ = 1, ‖q‖ = 1 ⇒ ‖δq ⊗ q‖ = 1` | Solà p. 52; numeric |
| `ω = 0: e = ω/‖ω‖ = ?`, `δq = (0, 0, 0, 1)` | M&C p. 39, Eq. (2.90) |
| Euler step on the plot | Vallado p. 528, Eq. (8-5) |
| `k1 … k4`, `x₊ = x + h/6 (k1 + 2k2 + 2k3 + k4)` | Vallado p. 529, Eq. (8-6) (Vallado writes ẏ1…ẏ4; lesson notation k, x) |
| "4th order: global error ∼ h⁴" | Vallado p. 529 ("fourth-order global error") |
| `q ← q/‖q‖` | Solà p. 52 |
| "90° about 1, then about 2" vs reverse | computed; M&C pp. 18, 38 |
| ω-circle in B, b3 cone trace | Blaha p. 4-20; computed |
| `ω̄1 = 0, ω̄2 = 0`, `4 cycles: 44°` | computed (asserted) |
| "Draper algorithm: compensates coning", "error grows with f · Δt" | Blaha pp. 3-11, 5-15; Fig. 4.3.8, p. 4-21; p. 5-21 |

## Lesson text versus book

Checked `lessons/m01/L4_kinematics.md` against the pages above. Symbols and
conventions agree (ω in B, Ȧ = −[ω×]A, δq ≈ [ωΔt/2; 1] composed on the left,
q̇ = ½[ω; 0] ⊗ q, qᵀq̇ = 0, Vallado Eq. 8-6, normalisation, Solà's opposite side).
Remarks, no disagreement:

- M&C write ω ⊗ q for the pure quaternion [ω; 0]; the lesson writes [ω; 0]
  explicitly. Same equation.
- The lesson cites M&C Eq. (2.184) for δq ≈ [ωΔt/2; 1]; Eq. (2.184) gives
  δϑ = 2δq_{1:3} (small angles), and Eq. (3.17) gives the same first-order form.
- The lesson says the global error "scales with h⁴"; Vallado p. 529 says
  "fourth-order global error". Same statement.

## Left out (no source read, or a spoiler)

- Ξ(q) written out (Eq. 2.88): lesson exercise. q̇4: derivation D6.
- Any measured order slope or the drill's error factors: notebook and drill.
- Why forward Euler increases ‖q‖ (Check-yourself Q3) and which integrator at
  100 Hz (Q2): learner's questions.
- Solà's second-order correction term (Eq. 227) in detail, and higher-order
  coning algorithms: preview only.

## Narration changes for the voice (Phonon, Preston)

- No years in the narration (Whisper writes digits); 1973 stays on screen.
- "RK4" and "EKF" are never spoken: the voice expands spaced capitals to "matrix R K four". Narration says "Runge Kutta" and "Kalman filter"; the screen keeps "RK4".
- "coning": the voice said "counting", "canning", "conning". PHONON_RESPELL in the framework now respells it; the narration text says "coning".
- "strapdown" was heard as "strapped down" in some sentences; the narration uses it only in "a strapdown system", which tests clean.
- "Your gyro gives" was heard as "diro"; now "The gyros give". "normalize after" was heard as "normalized"; now "normalize q after". Two sentences with 80 ms hiccups were reworded to get new takes. "y dot equals y" lost the word "dot"; the narration now says "the rate of y equals y" (the screen shows ẏ = y).
- Possessives and "transposed" reworded where Whisper misheard them; numbers are spoken as words ("just under one", "two point seven one").
- "normalize" (American spelling) in the narration; the screen shows q ← q/‖q‖.
- The 4 × 3 matrix is not named "Xi" aloud.

### Changes after the independent claim check (2026-12-08)

- M&C Eqs. (6.60)–(6.62) are in §6.2.2 (p. 251), not §6.2.1: all cites changed. The MEKF statement now also cites §6.2.1, p. 240. The exact-step cite drops "(Hamilton: other side)" so it fits the frame (the side is stated in the conventions above).
- Gyros: "So the computer gets rates" became "rates, or their integrals" (M&C p. 140: rate and rate-integrating gyros; Draper used integrating gyros, Blaha p. 3-11). Arrow label "rates" became "gyro data". The opening question says "rate gyros" and cites M&C p. 140.
- Gimbal lock: "they become infinitely large" became "two of them can become infinitely large"; label "two can become infinite at gimbal lock" (M&C p. 75: ψ̇ and φ̇, unless ω is orthogonal to a certain axis).
- Commutation: "Rotations do not commute, in general … you usually end up somewhere else" (M&C pp. 18, 38: "in general"; one-axis rotations commute).
- Coning compensation scoped to the one report: "In the Draper report, the attitude algorithm compensates for this drift"; key: "the Draper algorithm compensates for it"; screen "Draper algorithm:".
- "The simplest is Euler's" became "The simplest one here is Euler's" (Vallado p. 528).
- Layout: b3 no longer starts along ω (chapter 1 starts at 30°); the b3 label is shifted left so it clears the ghost arrowhead; ω drawn on top of the N frame; wider box around (I − [ωΔt×]); "≈ 2.9°" appears with the sentence that says it; q̇ arrow appears at the moving point; smaller circle with a longer q3 axis so the q̇ arrow and label clear the q3 label; b3 label in the coning picture pinned beside the cone trace; norm-plot labels moved away from the axis label; RK4 equations moved right of the dimmed "Euler"; thumbnail fractions written as sin(φ/2) and a full-size ½.
