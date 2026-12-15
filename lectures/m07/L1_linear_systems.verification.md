# Verification v1: m07.L1 "Linear systems"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m07/L1_linear_systems.py (49 `say` blocks incl. `key_after`; 30 cited, 19 uncited). Render: scratchpad lectures_v4/m07/L1.mp4 (508.3 s, 49 narration clips; the JSON texts match the current .py).
Claims table lectures/m07/L1_linear_systems.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES (rendered by this verifier from the PDFs): FBS (Åström & Murray, Feedback Systems, 2nd ed., scratchpad src/open/fbs/fbs.pdf) pp. 3-12, 3-14, 4-3, 5-12, 5-13, 5-14, 6-11, 6-20, 6-21, 6-24, 6-29, 6-30, 7-18, 7-19, 7-20, 7-21, 9-2, 9-4, 9-23, 9-24; M&C p. 436; Shi et al. arXiv:2110.06380v2 pp. 2, 4, 8, 9; NASA TM-86382 pp. 1, 2, 3; Vedvik & Karlgaard NASA/TM-20240001235 pp. 5, 6. Text layer: FBS full text searched for "unit circle" (no discrete-time stability statement); M&C searched for "unit circle".
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v07L1/chk.py: own drag model, own forward-difference sweep, own step response by `solve_ivp` (not the lecture's matrix exponential), own eigenvalues and characteristic polynomial): F(20) = 199.7 N, slope 19.97 N/(m/s), tangent error at 21 m/s 0.499 N, at 40 m/s 599.0 vs 798.7 N = 25.0 % low; forward difference of sin at 1 on 57 steps 10⁻¹…10⁻¹⁵: best h = 5.6 × 10⁻⁹, error at 10⁻¹⁵ 5.9 × 10⁶ times the minimum; e⁴ = 54.6, 0.5¹⁰ = 9.8 × 10⁻⁴, 1.08¹⁰ = 2.16, e^0.96 = 2.61; double integrator e^{3A}[0, 1] = [3, 1]; spring m = 1, c = 1, k = 4: char. polynomial s² + s + 4, eig = −0.5 ± 1.936j, G(0) = 0.25, y(12 s) = 0.2503; normalized T_r = 0.630 s, T_s(2 %) = 7.06 s, peak 1.444 at 1.62 s; ζ = 0.25, ωn = 2, |λ| = 2, −Re λ/|λ| = 0.25, 4/(ζωn) = 8 s; ωn = 4: same peak 1.444 at 0.81 s.
Conventions: the lecture uses the lesson's: ẋ = f(x, u), f(x*, u*) = 0, δẋ = A δx + B δu with A = ∂f/∂x|*, B = ∂f/∂u|* (FBS Eqs. 6.34–6.35 with z, v → δx, δu), G(s) = C(sI − A)⁻¹B + D (FBS Eq. 9.4), standard system ωn²/(s² + 2ζωn s + ωn²) (FBS Eq. 7.22, k = 1, ω0 → ωn), x_{k+1} = A_d x_k (M&C Eq. 12.49a, Φ → A_d). Same as lessons/m07/L1_linear_systems.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module seven, on control. Picture a rocket standing on its engine" | CONFIRMED | FBS p.3-12 (image), Example 3.2: balance system = centre of mass balanced above a pivot point; rocket with a gimballed nozzle at the bottom that stabilizes the body above it; a person balancing a stick on their hand is another example; Fig. 3.6 caption: forces at the bottom keep it upright. Screen "balance systems (sketch)", generic sketches | none (see layout L1 for #2) |
| 2 | "Left alone, the upright position is unstable" | CONFIRMED | p.3-14 Example 3.3: inverted pendulum = stabilizing a rocket's upright orientation; p.5-14 Example 5.7: straight-up equilibrium is unstable; p.6-29: controllers can be designed from approximate linear models | none |
| 3 | "This is Module seven, lesson one" | OK-uncited | course map; m07.L2 PID, L3 state feedback, L4 attitude control; m06 = filters (gnclab/content/m06.py, m07.py); the highlighted items match | none |
| 4 | "First, a short look back at the unscented filter" | CONFIRMED | V&K p.5 (image) Eq. (4): 2L+1 sigma points, mean ± columns of the square root of (L+λ)P; Eq. (5)/(8) each point through the nonlinear model; Eq. (6), (9) weighted mean and covariances, P_yy includes R; p.6 Eq. (10) K = P_xy P_yy⁻¹. Screen S = P_zz + R, K = P_xz S⁻¹ = lessons/m06/L5_ukf.md notation | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals match the lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Start with something simple. A car drives at twenty meters per second" | CONFIRMED | FBS p.4-3 (image): F_a = ½ρC_dA\|v\|v, "proportional to the square of the speed"; typical ρ = 1.3, C_d = 0.32, A = 2.4 m². Computed 199.7 N → "about two hundred" | none |
| 8 | "Now zoom in close to twenty meters per second" | CONFIRMED | p.6-30 (image): the linearization approximates the original system near the equilibrium point; p.6-29: cruise control at v_e = 20 m/s is the book's own operating point | none |
| 9 | "Let's compute it. The slope is about twenty newtons" | OK-uncited | computed: 19.97 N/(m/s), 0.499 N | none |
| 10 | "Before I show it. At forty meters per second" | OK-uncited | question | none |
| 11 | "Not good. The line says six hundred newtons" | OK-uncited | computed: 599.0 / 798.7 N, 25.0 % (screen 599, 799, "25 % too low") | none |
| 12 | "The same idea works for a whole state vector" | CONFIRMED | p.6-30 (image) Eqs. (6.33)–(6.35): deviations from (x_e, u_e), nonlinear terms = higher-order Taylor terms, A = ∂f/∂x, B = ∂f/∂u at the equilibrium. Screen formulas match (lesson symbols) | none |
| 13 | "In plain words, column j of A tells you how all the rates change" (plain) | OK-uncited | restatement of Eq. (6.35); lesson: column j = ∂f/∂x_j | none |
| 14 | "Your notebook does this for a cart with a pendulum" | CONFIRMED | lesson m07 L1 "The cart-pole": θ from the upward vertical, upright is an equilibrium, D1; FBS p.3-12 Fig. 3.6c. No A/B entry shown | none (see layout L6) |
| 15 | "A linear model is the tangent at an equilibrium" (key) | CONFIRMED | p.6-30; p.6-29/6-30 Fig. 6.14 nonlinear vs linear simulation | none |
| 16 | "You can derive A by hand. You can also let the computer nudge each state" | CONFIRMED (cite page wrong) | Shi p.2 (image) Eq. (1.2) forward difference; Eq. (3.11) central difference (f(t+h) − f(t−h))/(2h) is on **p. 9** (Example 1), not p. 8 (p. 8 is Algorithm 3.1) | citation: "Shi et al., arXiv:2110.06380, §1, p. 2, Eq. (1.2); §3, p. 9, Eq. (3.11)" |
| 17 | "Both have a truncation error from the Taylor series" | CONFIRMED (cite page wrong) | Shi p.4 Eq. (2.1) truncation term \|φ''\|h/2; p.9 Example 1: φ'''h²/6; TM-86382 p.2 Eq. (2) T(h) = (h/2)f''. Example 1 is on **p. 9** | citation: "Shi et al., §2, p. 4, Eq. (2.1); §3, p. 9, Example 1; NASA TM-86382, p. 2, Eq. (2)" |
| 18 | "So make the step as small as you can?" | OK-uncited | question | none |
| 19 | "Here is the trap. Each value of f carries a tiny round off error" | CONFIRMED | TM-86382 p.1 (image): condition errors from round-off, increase with decreasing step; p.2 Eq. (3) C(h) = 2ε_A/h; Shi p.2 Eq. (1.3), p.4 Eq. (2.1) T2 = 2ε_f/h | none (see layout L2) |
| 20 | "Let's read the computed curve. Too big, and truncation wins" | OK-uncited | computed: best h = 5.6 × 10⁻⁹ ("near ten to the minus eight", screen h ≈ 10⁻⁸); falls along \|f''\|h/2 for large h | none |
| 21 | "Where is the sweet spot for the central difference?" | OK-uncited | lesson: find h for the central difference yourself; grader asks for 10⁻⁸ accuracy | none |
| 22 | "The best step balances the truncation error against the round off error" (key) | CONFIRMED | TM-86382 p.3 (image) Eq. (8) and the sentence after it ("balances the truncation and condition errors"); Shi p.2: optimal h makes the two errors equal | none |
| 23 | "Now the big question. Does the linear system return to its equilibrium" | UNSUPPORTED ("one for each eigenvalue", unqualified) | FBS p.9-23 (image): unforced motion is a weighted sum of modes e^{pt}; p.5-12: x_j = e^{λ_j t}x_j(0) only for the diagonal case. With a repeated eigenvalue the modes carry polynomials in t (lesson says so; the lecture's own #26 shows q0 + q̇0 t, which is not a sum of e^{λt}) | "…is a sum of modes, e to the lambda t, one for each eigenvalue lambda of A, when the eigenvalues are distinct." |
| 24 | "Watch one mode, as lambda moves" | CONFIRMED | p.9-4 Fig. 9.2 caption: negative real part decays, positive grows; complex exponent oscillates; p.5-12 block form e^{σt}cos ωt | none |
| 25 | "This is theorem five point one in the textbook" | CONFIRMED | p.5-13 (image) Theorem 5.1: asymptotically stable iff all eigenvalues have strictly negative real part. Screen matches | none |
| 26 | "Right on the imaginary axis, a mode at best keeps oscillating" | CONFIRMED | p.5-13: Re λ ≤ 0 not enough, q̈ = 0, λ = 0, x1 = x1,0 + x2,0 t; p.6-11 Proposition 6.3 (stable only with scalar Jordan blocks). Screen "q̈ = 0: λ = 0, 0", "q(t) = q0 + q̇0 t" | none |
| 27 | "Discrete time is different. The state is multiplied by A d at every step" | UNSUPPORTED ("It must lie inside") | M&C p.436 (image) Eq. (12.49a); the system "can be shown to be stable if all eigenvalues of Φ lie within the unit circle": a sufficient condition only. FBS has no discrete-time stability test (text search). "must" states necessity | "So the test is the size of each eigenvalue. If every eigenvalue lies inside the unit circle, the system is stable." |
| 28 | "Time for a quick check. An eigenvalue is plus one half" | OK-uncited | question | none |
| 29 | "It depends on the clock" | OK-uncited | computed: e^{t/2} = 54.6 at t = 8, (½)¹⁰ < 10⁻³ | none |
| 30 | "Continuous time needs a negative real part. Discrete time needs a magnitude below one" (key) | UNSUPPORTED (discrete half) | continuous: Theorem 5.1 (iff, asymptotic stability): CONFIRMED. Discrete: M&C p.436 gives "stable if" only (see #27) | "…Discrete time is stable when every magnitude is below one." |
| 31 | "Often you care about one input and one output. Take the Laplace transform" | CONFIRMED | p.9-2 (image): ratio of Laplace transforms of output and input with zero initial state; p.9-4 Eq. (9.4) G(s) = C(sI − A)⁻¹B + D | none |
| 32 | "G blows up where the matrix in brackets cannot be inverted" | CONFIRMED | p.9-24 (image): G(s) unbounded when s is an eigenvalue, det(sI − A) = 0, sI − A noninvertible; poles = eigenvalues of A | none (audio A1) |
| 33 | "Let's compute an example. A mass on a spring, with damping" | CONFIRMED | p.3-12 (image) Example 3.1: x = (q̇, q), A = [−c/m −k/m; 1 0], B = [1/m; 0], output y = q, viscous friction. Values m = 1, c = 1, k = 4 are the lecture's; screen A = [−1 −4; 1 0], B = [1; 0], C = [0 1] correct | none |
| 34 | "Here is G. Its denominator is a quadratic" | OK-uncited | computed: s² + s + 4, poles −0.5 ± 1.936j = eig(A) (screen −½ ± 1.94j) | none (see layout L5) |
| 35 | "Before I show it. You push with a constant force of one" | OK-uncited | question | none |
| 36 | "At G of zero, which is one quarter" | CONFIRMED | p.6-20 (image) Eq. (6.22) steady-state term D − CA⁻¹B, transient decays if all eigenvalues have negative real parts; p.6-24 M0 = G(0) = −CA⁻¹B + D; p.9-23. Computed 0.25 | none |
| 37 | "Two facts to keep. The poles of G are the eigenvalues of A" (key) | UNSUPPORTED (sentence 3) | p.9-24: poles = eigenvalues: CONFIRMED. "G of zero is the final value of a step" drops both conditions of #36 and p.6-20: a stable system and a UNIT step (a step of size a ends at a·G(0)) | "And for a stable system, G of zero is the final value of a unit step." |
| 38 | "Three numbers describe the shape of a step response" | CONFIRMED | p.6-21 (image): rise time 10 % → 90 % of the final value; overshoot = how far the signal initially rises above the final value; settling time = stays within 2 %; Fig. 6.9 | none |
| 39 | "Let's measure them on our spring, divided by its final value" | OK-uncited | computed: T_r = 0.630 s ("six tenths", screen 0.6), T_s = 7.06 s ("about seven", screen 7.1) | none |
| 40 | "Our spring is now the standard second order system" | CONFIRMED | FBS Eq. (7.22) (text; k = 1, ω0 = ωn); p.7-18 (image) λ = −ζω0 ± ω0√(ζ²−1), complex for ζ < 1; p.7-21 ζ = −Re λ/\|λ\|. Computed: 4/(s² + s + 4) = ωn²/(…) with ζ = ¼, ωn = 2; \|λ\| = 2. Screen λ = −ζωn ± jωn√(1−ζ²) correct for ζ < 1 | none |
| 41 | "For our spring, zeta is one quarter, and omega n is two" | OK-uncited | computed | none |
| 42 | "Before I show it. Double omega n, and keep zeta" | OK-uncited | question | none |
| 43 | "Nothing. The poles move straight out, twice as far" | CONFIRMED | p.7-19 (image): shape set by ζ, speed by ω0 (time axis ω0t), faster for larger ω0; M_p depends on ζ only. Computed: same peak 1.444, peak time 1.62 → 0.81 s | none |
| 44 | "The overshoot depends only on zeta. Derive the formula yourself" | CONFIRMED | p.7-19 M_p as a function of ζ alone (formula not shown in the lecture); lesson D2 | none |
| 45 | "A rule of thumb gives the settling time as four over zeta omega n" | CONFIRMED | p.7-20 (image) Table 7.1 T_s ≈ 4/(ζω0), 0 < ζ ≤ 1. Computed 8 s vs 7.06 s | none |
| 46 | "Zeta sets the shape, and omega n sets the speed" (key) | CONFIRMED | p.7-19; lesson (measure on the response) | none (see layout L7) |
| 47 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 48 | "A linear model is the tangent at an equilibrium. For the finite difference step" (recap, key) | UNSUPPORTED (sentence 3, discrete half) | repeats #15, #22, #30, #32, #43: CONFIRMED except "Stable means … in discrete time, magnitudes below one" (M&C p.436 gives "if" only, see #27). Thumbnails match captions | "Stable means negative real parts. In discrete time, magnitudes below one are enough." |
| 49 | "Next, open the lesson notebook. Write the five functions" | OK-uncited | lesson: linearize, cartpole_linear, is_stable, ss_to_tf, step_metrics (five); `gnclab check m07.L1`; D1, D2 | none |

## Counts (49 blocks)

- CONFIRMED: 25 (1, 2, 4, 7, 8, 12, 14, 15, 16, 17, 19, 22, 24, 25, 26, 31, 32, 33, 36, 38, 40, 43, 44, 45, 46; #16 and #17 need a citation fix, p. 8 → p. 9)
- WRONG: 0
- UNSUPPORTED: 5 (#23 "one for each eigenvalue"; #27 "must lie inside"; #30 "needs a magnitude below one"; #37 "final value of a step"; #48 "Stable means … magnitudes below one")
- OK-uncited: 19 (3, 5, 6, 9, 10, 11, 13, 18, 20, 21, 28, 29, 34, 35, 39, 41, 42, 47, 49)

Total 25 + 0 + 5 + 19 = 49.

## On-screen formulas and numbers

Correct (page images and own computation): F = ½ρC_dA v² (p.4-3, v > 0); F(20 m/s) ≈ 200 N; slope ≈ 20 N/(m/s); v = 21: off by 0.5 N; line 599 N, true 799 N, 25 % too low; ẋ = f(x, u), f(x*, u*) = 0, δẋ = A δx + B δu, A = ∂f/∂x|*, B = ∂f/∂u|* (Eqs. 6.33–6.35); x = [p θ ṗ θ̇]ᵀ; forward and central difference quotients (Shi Eqs. 1.2, 3.11), error ∝ h, ∝ h²; computed error curve, h ≈ 10⁻⁸; "best step: truncation = round-off" (TM Eq. 8); e^{λt}; Theorem 5.1; q̈ = 0: λ = 0, 0; q(t) = q0 + q̇0 t; x_{k+1} = A_d x_k ⇒ x_k = A_d^k x_0; λ^k; λ = +½: e^{t/2} grows, (½)^k shrinks; G(s) = Y/U = C(sI − A)⁻¹B + D; det(sI − A) = 0; poles of G = eigenvalues of A; spring A, B, C, x = (q̇, q); G(s) = 1/(s² + s + 4); −½ ± 1.94j; G(0) = −CA⁻¹B + D = 0.25; 10 %, 90 %, T_r ≈ 0.6 s, ±2 %, T_s ≈ 7.1 s; ωn²/(s² + 2ζωn s + ωn²); λ = −ζωn ± jωn√(1−ζ²); |λ| = ωn; ζ = ¼, ωn = 2 → 4; T_s ≈ 4/(ζωn) = 8 s, measured 7.1 s. The two dashed guide lines (|f''|h/2 and 2ε|f|/h) are drawn correctly but run below the plot's x axis (layout L2). No "−0" entries. On-screen citations of #16 and #17 name p. 8 of Shi et al.; the cited equation and example are on p. 9.

## Examiner rule (drills m07 pendulum Jacobian, cart-pole entry, eig max real, spectral radius, char poly, DC gain, overshoot, peak time, ζ from overshoot; derivations D1, D2)

No spoiler found. Not shown or spoken: any cart-pole A or B entry or eigenvalue (D1, cart-pole drill; only the sketch, the state vector and "A, B about upright = ?"); the pendulum Jacobian; the overshoot formula or a numeric overshoot (D2, overshoot and ζ-from-overshoot drills; the ζ = ¼ curves have no value on the y axis apart from 10 %, 90 % and 1); the peak time t_p; the 2×2 characteristic-polynomial rule (only the numeric s² + s + 4 of the lecture's own example); the central-difference best step. G(0) = −CA⁻¹B + D (DC-gain drill rule) and the pole formula −ζωn ± jωn√(1−ζ²) are stated at the level of the lesson's Read section. The worked examples (drag at 20 m/s, sin at 1, spring 1/4/1) are not drill items.

## Layout findings (frames at the end of all 49 blocks, 1 fps over 255–291 s and 438–448 s, full 1920×1080 crops)

No text below the size minimums, no empty frames, no clipped text. Long silences: only the 5 intended think pauses (2.7 s ×4, 3.8 s).
- L1, 20–26.9 s (#2): the tilted rocket's nose touches the "g" of "design tools of this module: linear models" (about 5 px at 1080p). Move the line up or right, or tilt the rocket less.
- L2, 206.4–240.3 s (#19–22): the yellow round-off guide line runs below the x axis and ends on the "10⁻⁴" tick label; the blue truncation guide also continues below the axis near 10⁻⁹–10⁻¹⁰. Clip both guides at error = 10⁻¹⁰ (the axis).
- L3, 199–240 s (#18–22): the y tick labels "10⁰" and "10⁻⁵" touch their tick marks (the superscript sits on the tick). Increase the buff.
- L4, 228.1–235.6 s (#21): the axis label "error" and the green "central difference: its sweet spot?" sit on one line about 0.3 units apart and read as one phrase. Move the question box down/right.
- L5, 352–364 s (#34): the pole value "−½ ± 1.94 j" sits at the far left under the spring sketch, about 5 units from the pole crosses it names. Put it next to the pole plot.
- L6, 153.9–165.7 s (#14), optional: the pendulum is drawn at 28° while the label says "upright, at rest, u = 0: an equilibrium". Caption the angle as "θ (drawn tilted)" or show the upright pose when the label appears.
- L7, 467.4–473.0 s (#46), optional: key "Zeta sets the shape, and omega n sets the speed" while the screen shows only the settling-time card. Bring back the two step curves.

## Audio (faster-whisper small.en on every clip, word timestamps where unclear)

All technical terms heard correctly: Jacobian, eigenvalue(s), Laplace, unscented, covariance, gimbal, truncation, round off, epsilon, asymptotically, integrator, zeta, omega n, PID, D one/D two ("D1/D2"). Recogniser ambiguities only: "an equilibrium" → "in equilibrium" (#14), "A d" → "a D" (#27), #22 start cut in the per-clip window (a wider window gives the full sentence).
- A1, 338.1–338.5 s (#32): "…the eigenvalues of A." is heard as "of A pay" / "of APE" in three different windows, including a 2.3 s cut around it; the energy shows one extra syllable after "A" (338.1–338.4 s). Listen-check; if real, re-take the block or end the sentence on another word ("…exactly at the eigenvalues of A, and nowhere else."). No PHONON_RESPELL entry needed for other words.

## Lesson issues

1. Discrete-time stability (lesson "Stability from eigenvalues"): "The test is |λ_i| < 1 … (M&C §12.1.3, p. 436)". M&C p. 436 says only "stable if all eigenvalues of Φ lie within the unit circle" (sufficient). The lesson reads as a test in both directions. Suggest: "The system is stable if every |λ_i| < 1, inside the unit circle (M&C §12.1.3, p. 436)."
2. Minor: "The solution of ẋ = Ax is a sum of terms e^{λ_i t}" carries the correct "times polynomials in t when eigenvalues repeat" qualifier; the lecture (#23) dropped it.

## Claims table

Consistent in count with the lecture (39 rows = 30 cited blocks + computed rows). Rows 12, 13 and the "Page images read" list give Shi et al. p. 8 for Eq. (3.11)/Example 1: it is p. 9. Rows 22 and 24 correctly quote "stable if", but the lecture says "must"/"needs" (#27, #30, #48). Row 18 gives the diagonal case, the lecture generalizes it (#23). Row 30 notes "of a stable system", the lecture's key sentence drops it (#37).

## Optional points

- #8: the drag curve at 20 m/s is an operating point of the force, not an equilibrium of a model; FBS's equilibrium is the cruising car (p.6-29). The key #15 "tangent at an equilibrium" over the drag plot is acceptable; "the operating point" (as in #8) would be more exact on that picture.
- #32/#37/#48: FBS states poles = eigenvalues without exception; the lesson adds that some may cancel with zeros (Lesson 3). Fine for this lecture.
- #45: "rule of thumb" for Table 7.1's "≈" is fair; the table is for 0 < ζ ≤ 1.

## Changes 2026-12-15 (source audit, SRC-V07-05)

- D2 slide ("the formula: your derivation D2"): the on-screen citation is now "lesson m07 L1;
  FBS §7.3" (was "…, p. 7-19"). Reason: p. 7-19 prints the overshoot formula that D2 asks for;
  a slide that announces a derivation cites at section level only. The page stays in the
  sources table (row 36). No narration or number changed.
