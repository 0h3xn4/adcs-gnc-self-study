# m07.L2 — PID and loop shaping: claims table

Lecture source: `lectures/m07/L2_pid_loop_shaping.py` (five ideas, each ending in a
quick check, a prediction pause or a key sentence; recap as a picture montage; layout,
helpers and colours from the approved M01 lectures and the later ones).

Keys: **FBS** = K. J. Åström, R. M. Murray, *Feedback Systems: An Introduction for
Scientists and Engineers*, 2nd ed., electronic edition v3.1.5 (2020-07-24), free from
fbsbook.org (pages are printed chapter-page numbers, e.g. 10-16). **M&C** = Markley &
Crassidis 2014 (printed pages). **Chen** = Chen et al., "A Novel αβ-Approximation Method
Based on Numerical Integration for Discretizing Continuous Systems", arXiv:2601.09549
(12 pages; printed page numbers). **NTRS** = E. A. Parrish, G. Cook, E. S. McVey, "Real
Time Flight Simulation Methodology", Semi-Annual Report UVA/528085/EE76/103, University
of Virginia for NASA Langley, August 1976, NTRS 19760023114 (report page numbers).

"Page image" means that I read the passage or equation from a rendered image of the page,
not from the text layer. Page images read in this session: FBS pp. 6-13, 6-27, 6-30,
9-24, 10-15, 10-16, 10-17, 11-2, 11-18, 11-19, 11-20, 12-3, 12-14; Chen pp. 3, 4;
NTRS pp. 2, 3, 13. Text layer read: FBS pp. 6-27–6-28, 9-4, 9-35, 10-13–10-19, 11-1–11-3,
11-15–11-24, 11-26, 12-1–12-4, 12-8–12-14, 12-16; M&C pp. 435–436; Chen pp. 1–4;
NTRS pp. 2–13.

**Notation.** The lecture follows the lesson: plant G (FBS writes P), L = C G (FBS
L = P C), S = 1/(1 + L), T = L/(1 + L), e = r − y, filtered derivative
k_d s/(τ_d s + 1) (FBS k_d s/(1 + s T_f)), τ_d = (k_d/k_p)/N (FBS T_f = (k_d/k_p)/N),
back-calculation İ = k_i e + k_aw (u_sat − v) (FBS p. 11-18: dx/dt = k_i(r − y_f) +
k_aw(u − u_a), u = F(u_a)). Chen's α is the share of the backward rectangle
(α = 0 forward Euler, α = 1 backward Euler, α = 1/2 Tustin).

**Examiner rule.** The lecture does not show or say the gain crossover of
ω_n²/(s(s + 2ζω_n)) (derivation D3) and uses no loop of that form (the example loop
C = 2 + 1/s, G = 8/((s+1)(s+2)(s+4)) has no pole–zero cancellation). It does not map a
pole with Tustin or with the zero-order hold to a number (derivation D4; drills
m07.discretization); the only pole mapped to a number is forward Euler (z = −2) and, in
the code only, backward Euler. It shows no zero of the PI controller and no difference
equation or coefficient of the discrete derivative filter (drill m07.pid; lesson
exercise; the scene code integrates the filter in continuous time). It computes no gain
margin of a loop k/(s(s+a)(s+b)) (drill m07.margins), no delay margin, no pre-warp
formula or value. It names D3, D4, the notebook and `gnclab check m07.L2` instead.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | A NASA-funded study (1976) took a simplified model of the pitch-attitude autopilot of a four-engine jet transport and compared the analog autopilot with a digital version at several sampling periods. At T = 0.1 s the overshoot was 41.0 % (continuous 27.3 %) and the phase margin 21.0° (continuous 27.4°). | NTRS §1.0–1.1, pp. 2–3; Tables 1.1, 1.2, p. 13 | page images |
| 2 | The zero-order hold introduces phase lag, which increases overshoot; the relative stability decreases, the sampling time should be based on the allowed decrease in phase margin. | NTRS §1.0, p. 2 | page image |
| 3 | Recap of L1: Jacobian linearisation about an equilibrium; poles of G(s) = C(sI−A)⁻¹B + D are the eigenvalues of A; continuous: stable with negative real parts; discrete: eigenvalues of Φ inside the unit circle. | FBS §6.4, p. 6-30, Eqs. (6.34)–(6.35); §9.5, p. 9-24; M&C §12.1.3, p. 436 | page images (FBS); text (M&C) |
| 4 | Loop: controller C and process in a feedback loop; the loop transfer function is the product of process and controller. | FBS §12.1, pp. 12-1–12-2, Fig. 12.1 | text |
| 5 | S = 1/(1 + L), T = L/(1 + L); S takes the reference to the error and measurement noise to the measured output; T takes the reference to the output (F = 1); S + T = 1. | FBS §12.1, p. 12-3, Table 12.1, Eq. (12.2); p. 12-4 | page image (p. 12-3); text (p. 12-4) |
| 6 | Where L is large, S is small (disturbances attenuated, tracking good); where L is small, T is small (measurement noise not injected / from w to the process output is −T). | FBS §12.1, p. 12-3 (Table 12.1, row w, column η: −PC/(1+PC)), p. 12-4; §12.3, p. 12-14 | page images; numeric (curves computed) |
| 7 | Loop shaping: L large at low frequency, small at high frequency, unit gain at the gain crossover with good margins; the crossover frequency sets bandwidth and response time. | FBS §12.3, pp. 12-13–12-14, Fig. 12.8 | text; page image (p. 12-14) |
| 8 | Where \|L\| > 100, disturbances are attenuated by about a factor of 100 and the tracking error is below 1 %. | FBS §12.3, p. 12-14 | page image; numeric (\|S\| = 0.010 at \|L\| = 100, asserted) |
| 9 | The closed loop is in danger when the Nyquist curve L(jω), ω > 0, comes close to −1 (stability margin = shortest distance to −1). | FBS §10.3, pp. 10-14–10-15, Fig. 10.11 | text; page image (p. 10-15) |
| 10 | Gain margin: at the phase crossover (phase −180°), GM = 1/\|L\|; it is the smallest factor of the loop gain that makes the system unstable. Phase margin: at the gain crossover (\|L\| = 1), PM = 180° + ∠L; the phase lag needed to reach the stability limit. | FBS §10.3, pp. 10-15–10-16, Eqs. (10.5), (10.6), Fig. 10.11 | page images |
| 11 | Example values GM ≈ 4.3, PM ≈ 54°. | computed (root-found, asserted) | numeric |
| 12 | M_s is the peak of \|S\|; its inverse is the shortest distance from the Nyquist curve to −1 (s_m = 1/M_s); the curve stays outside the circle of radius s_m around −1. | FBS §10.3, p. 10-16; §12.2, pp. 12-9–12-10, Fig. 12.5 | page image (p. 10-16); text |
| 13 | M_s = 2 (s_m = 1/2) gives GM ≥ 2 and PM ≥ 2 arcsin(1/4) ≈ 29°; reasonable values PM 30–60°, GM 2–5 (s_m 0.5–0.8). | FBS §10.3, p. 10-16, Eq. (10.7); p. 10-17 | page images; numeric (29°, asserted) |
| 14 | Trap: GM and PM can both look fine while the curve is close to −1 and the step response is highly oscillatory; both GM and PM are needed, the stability margin catches it. | FBS §10.3, pp. 10-16–10-17 (Example 10.8 and the text before it) | page images |
| 15 | Doubling the controller gain expands the Nyquist curve radially (every point twice as far from the origin); GM halves; computed PM drops to ≈ 25°. | FBS §10.3, p. 10-15 ("An increase in controller gain expands the Nyquist plot radially"); values computed | page image; numeric (asserted) |
| 16 | Key: a margin is a distance to −1; check GM, PM and M_s together. | FBS §10.3, pp. 10-15–10-17 | as rows 10–14 |
| 17 | PID: u = k_p e + k_i ∫e + k_d de/dt; P depends on the present error, I on past errors, D on anticipated future errors. | FBS §11.1, pp. 11-1–11-2, Eq. (11.1) | page image (11-2); text (11-1) |
| 18 | An ideal derivative has high gain at high frequency, so measurement noise causes large control variations; replace k_d s by k_d s/(1 + sT_f) (a low-pass filtered derivative), whose gain levels off at k_d/T_f. | FBS §11.5, p. 11-19 (level k_d/T_f: limit of the filter for s → ∞, as in the lesson; also FBS p. 12-12, "max \|CS\| ≈ k_d/T_f") | page image; numeric (curves computed) |
| 19 | T_f = (k_d/k_p)/N with N typically 5–20. | FBS §11.5, p. 11-19 | page image |
| 20 | Derivative of the reference gives a large initial peak in the control signal (derivative kick); avoided when D acts only on the process output (γ = 0). | FBS §11.5, p. 11-20, Eq. (11.15); Fig. 11.1b, p. 11-2 | page images; numeric (simulated u(t), asserted) |
| 21 | With different setpoint weights the closed loop responds to load disturbances and measurement noise in the same way; only the reference response changes. | FBS §11.5, p. 11-20 | page image |
| 22 | Key: filter D, let it act on the measurement. | FBS §11.5, pp. 11-19–11-20 | as rows 18–21 |
| 23 | Actuators saturate; at the limit the loop is broken (open loop) and the integral term keeps building up; large transients (integrator windup). | FBS §11.4, p. 11-15 | text |
| 24 | Windup demonstration (output stuck at the limit long after the reference changes) — FBS Example 11.5 shows the effect on cruise control; the lecture's numbers are its own simulation. | FBS §11.4, pp. 11-15–11-16 (Example 11.5); numbers computed | text; numeric |
| 25 | Back-calculation: the difference between controller output and actuator model is fed to the integrator input through k_aw; the output then changes as soon as the error changes sign. | FBS §11.4, pp. 11-16–11-17, Fig. 11.11; p. 11-18 (equation) | page images (11-17 text, 11-18) |
| 26 | Quick-check answer: with back-calculation the command leaves the limit at once and settles ≈ 6 s after the drop (without: ≈ 18 s). | computed (asserted) | numeric |
| 27 | k_aw: a reasonable choice is a multiple of k_i; conditional integration (update the integral only under a condition) is another method; the workspace uses clamping (lesson). | FBS §11.4, p. 11-16; Exercise 11.11, p. 11-26; lesson L2 | text |
| 28 | A computer controller samples periodically: read the sensor, compute, send the output (held until the next sample by the D/A); the hold adds phase lag, the lag decreases as the sample rate increases. | FBS §11.5, p. 11-22; NTRS §1.0, p. 2 | text (FBS); page image (NTRS) |
| 29 | Generalised substitution s = (1/T)(z−1)/(αz + 1 − α); α = 0 forward Euler (lesson; Eq. 7 at α = 0), α = 1 backward rectangle ("Euler" in Chen's Table I), α = 1/2 Tustin. | Chen §II-A, p. 2, Eq. (7); §II-C, Table I, p. 4 | page images (pp. 3–4; Eq. (7) re-derived) |
| 30 | Image of the stable half-plane: disc with centre 1 − 1/(2α) and radius 1/(2α) (α = 1: centre ½, radius ½; α = ½: the unit disc); stable only for α ≥ ½. Forward Euler (α = 0): the half-plane Re z < 1 (computed from z = 1 + sT). | Chen §II-B, pp. 3–4, Eqs. (14)–(15), Fig. 3 | page images; numeric (circle points asserted) |
| 31 | Prediction: s = −30, T = 0.1 s, forward Euler: z = 1 + sT = 1 + (−30)(0.1) = −2, outside the unit circle → unstable (marker drawn at −2 to scale). | computed (asserted) | numeric |
| 32 | Zero-order-hold sampling is exact at the sampling instants when u is constant over each interval: A_d = e^{AT}; an eigenvector of A with eigenvalue λ gives e^{AT}v = e^{λT}v, so each pole maps to z = e^{sT}. | FBS §6.3, pp. 6-27–6-28, Eq. (6.28); §6.2, p. 6-13 | page images |
| 33 | Tustin keeps stability (unit disc) but introduces frequency warping, strongest near the Nyquist frequency / for a resonance near it; pre-warping corrects one chosen frequency. | Chen §I, pp. 1–2, Fig. 1; §II-C, p. 4, Eqs. (16), (19); lesson L2 | text; page image (p. 4) |
| 34 | Back to the study: phase margin 27.4° (continuous) → 21.0° at T = 0.1 s; check the margin of the discrete loop, hold and delay included (a pure delay adds phase −ωτ without changing the gain). | NTRS Table 1.2, p. 13; §1.0, p. 2; FBS §9.6, p. 9-35 | page images (NTRS); text (FBS) |
| 35 | Recap (key): the five takeaways. | as rows 7, 16, 22, 25–27, 30–34 | as above |

## Computed on screen (no citation needed)

- Example loop C = 2 + 1/s, G = 8/((s+1)(s+2)(s+4)) (DC gain 1): gain curves of |L|, |S|,
  |T| over 0.003–20 rad/s (all inside the plot, asserted); ω_gc = 1.35 rad/s; quick check:
  |L| = 100 at ω ≈ 0.01 rad/s, where |S| = 0.010.
- Margins: GM = 4.25 (shown 4.3) at ω_pc = 3.30 rad/s, PM = 53.7° (shown 54°) at
  ω_gc = 1.35 rad/s, M_s = 1.72 (shown 1.7); one crossing of each kind; no RHP open-loop
  poles; closed loop stable (asserted). Doubled gain: GM = 2.13 (2.1), PM = 25.1° (25°),
  closed loop still stable.
- M_s = 2 ⇒ GM ≥ 2, PM ≥ 2 arcsin(1/4) = 28.96° (29°).
- Derivative gain curves for k_d = 0.5, τ_d = (k_d/k_p)/N = 0.05 s, N = 5 (the level
  k_d/τ_d is shown only as a symbol).
- Derivative kick: PID k_p = 2, k_i = 1, k_d = 0.5, N = 5, unit reference step: command
  peak 12.0 with D on e, 2.1 with D on −y (asserted); both outputs reach 1.
- Windup: PI k_p = 2, k_i = 1, |u| ≤ 1.1, reference 1.5 (out of reach), then 0.8 at
  t = 8 s: without anti-windup the integral reaches 5.1 and the command stays at the limit
  11.4 s (shown "≈ 11 s"), settled (±0.02) 18.4 s after the drop; with back-calculation,
  k_aw = 2 k_i: off the limit at once, settled 6.3 s after the drop (asserted).
- Forward Euler pole z = 1 + sT = −2 for s = −30, T = 0.1 s; (code only) backward Euler
  1/(1 − sT) = 0.25; points jω of the s axis map onto Chen's circles (asserted).
- Staircase picture of a sampled sine (illustration).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| NTRS table: T, overshoot 27 / 33 / 41 %, PM 27° / 24° / 21° (rounded) | NTRS Tables 1.1, 1.2, p. 13 (27.3, 33.2, 41.0 %; 27.4, 24.3, 21.0°) |
| L1 recap: `A = ∂f/∂x|*`, `poles = λ(A)`, `Re λ < 0`, `|λ| < 1` | FBS p. 6-30, Eq. (6.35); p. 9-24; M&C p. 436 |
| `L = C G`, loop diagram r, e, u, y | FBS Fig. 12.1, p. 12-2; lesson |
| `S = 1/(1+L)`, `T = L/(1+L)`, `S + T = 1`; "r → e, noise → measured y", "r → y" | FBS p. 12-3, Eq. (12.2), Table 12.1; p. 12-4 |
| `C = 2 + 1/s`, `G = 8/((s+1)(s+2)(s+4))` | example (lecture's own) |
| `|L| = 100 ⇒ |S| ≈ 0.01 ≈ 1 %` | computed; FBS p. 12-14 |
| `ω_gc`, `ω_pc`, `−1/GM`, `PM` arc on the Nyquist plot | FBS p. 10-15, Eqs. (10.5)–(10.6), Fig. 10.11 |
| `GM ≈ 4.3`, `PM ≈ 54°`, `M_s ≈ 1.7`, `1/M_s` | computed; FBS p. 10-16 (s_m = 1/M_s) |
| `M_s = 2: GM ≥ 2, PM ≥ 29°`; "reasonable: PM 30–60°, GM 2–5" | FBS p. 10-16, Eq. (10.7); p. 10-17 |
| `GM: 4.3 → 2.1`, `PM: 54° → 25°` | computed |
| `u = k_p e + k_i ∫e dt + k_d ė`, `e = r − y`, now / past / future | FBS p. 11-2, Eq. (11.1); p. 11-1 |
| `k_d s`, `k_d s/(τ_d s + 1)`, `→ k_d/τ_d` | FBS p. 11-19 (T_f → τ_d); lesson |
| `τ_d = (k_d/k_p)/N, N = 5 … 20` | FBS p. 11-19 |
| "D on e", "D on −y", "kick" | FBS p. 11-20, Eq. (11.15) with γ = 1 and γ = 0 |
| `İ = k_i e + k_aw (u_sat − v)` | FBS p. 11-18 (dx/dt = k_i(r − y_f) + k_aw(u − u_a)); lesson |
| "stuck ≈ 11 s", "stuck ≈ 0 s, settled after ≈ 6 s (not 18 s)" | computed |
| `s = (1/T)(z−1)/(αz + 1 − α)`, α = 0, 1, ½ ↔ forward Euler, backward Euler, Tustin | Chen p. 2, Eq. (7); p. 4, Table I |
| half-plane, disc (½, ½), unit disc | Chen pp. 3–4, Eq. (14); forward Euler computed |
| `s = −30, T = 0.1 s`, `z = 1 + sT = 1 + (−30)(0.1) = −2` | computed |
| s-plane pole p → z-plane `e^{pT}` sketch (unlabelled illustration, p = −1 + 2j, T = 0.5 in the code) | FBS p. 6-13 (e^{At}v = e^{λt}v) |
| `A_d = e^{AT}, z = e^{sT}`, "exact if u is constant over each step" | FBS pp. 6-27–6-28, Eq. (6.28); p. 6-13 |
| "Tustin bends the frequency axis; pre-warp …" | Chen pp. 1–2, 4 |
| PM bars 27°, 27°, 27°, 24°, 21° for analog, 0.001, 0.01, 0.05, 0.1 s | NTRS Table 1.2, p. 13 (27.4, 27.4, 26.7, 24.3, 21.0) |

## Lesson text versus sources

Checked `lessons/m07/L2_pid_loop_shaping.md` against the pages above. Symbols agree
(lesson G ↔ FBS P; τ_d ↔ T_f). Remarks, no contradiction that changes the lecture:

- The lesson cites the three substitutions as Chen's cases α = 0, 1, ½. Chen's Eq. (7)
  allows α ∈ [0, 1]; Chen's Table I calls α = 1 the "Euler method" (it is the backward
  rectangle, s = (1/T)(z−1)/z). The lecture says "backward Euler" for α = 1, as the lesson.
- The lesson cites FBS §6.3 for "the eigenvalues of e^{AT} are e^{λT}". FBS §6.3 gives
  Φ = e^{Ah} (Eq. 6.28) but the eigenvalue statement itself is on p. 6-13 (§6.2,
  e^{At}v = e^{λt}v). The lecture cites both.
- The lesson cites Chen §II-C for the warping relation ω_c = (2/T) tan(ω_d T/2). Chen
  gives the pre-warp factor K_pw = tan(ω_n T/2)/(ω_n T/2) (Eq. 19), not the relation
  itself. The lecture shows no formula for it (also a drill item).
- FBS Example 11.6 says k_i = 0.2 while the caption of Fig. 11.10 says k_i = 0.1 (FBS
  internal). Not used.

## Left out (no source read, or a spoiler)

- The X-29 example (FBS Example 14.2): read, but the NASA autopilot study fits the lesson
  better.
- Delay margin and the phase −ωτ of a pure delay (FBS p. 9-35, p. 10-17): read; left out
  for length (drill m07.margins).
- Tustin frequency-warping formula and pre-warp values: drill m07.discretization.
- Mapping a pole with Tustin or ZOH to a number: derivation D4 / drills.
- Discrete form of the derivative filter (FBS Eq. 11.18): lesson exercise / drill.
- Simplified Nyquist criterion (FBS Theorem 10.1): only asserted in the code (no RHP
  poles, one crossing of each kind), not stated.

## Narration changes for the voice (Phonon, Preston)

- "Bode" is not spoken ("gain curves"); FBS is spoken "Feedback Systems".
- "M s" is spoken once, after "the sensitivity peak"; elsewhere "the sensitivity peak".
- The study year (1976) is on screen; the narration says "an old NASA study".
- Changes after the take checks: "minus one eighty" → "minus one hundred eighty degrees"
  (Whisper inserted "hundred"); "a hundredfold" → "one hundred times"; "eigenvalues of A" →
  "of the matrix A"; "read the gain margin" ("game") → "read the two classic margins";
  "suggests" (final -s dropped) → "A good choice for k a w is …"; "replace s by a function
  of z" (s heard as z) → "rewrite it in terms of z"; "z is one plus s T" → "puts z at one,
  minus thirty times a tenth"; "each pole s goes to e to the s T" ("pulse") → "every pole
  lands exactly at e to the power of the pole times T"; "The filtered derivative" (-ed
  dropped) → "With a filter, the derivative …"; "Pick tau d" ("pictile") → "For tau d, take
  …"; "where the noise lives" ("lies") → "where the sensor noise is"; "a guess about the
  future" (style warning on "guess") → "which anticipates the future"; hiccups reworded in
  the loop-shaping, key and forward-Euler blocks.
- "Tustin" at the start of a sentence was heard "Tusting" in every take (also before
  "gives"); mid-sentence ("the Tustin method") it is heard correctly. Respelling requested.
- Two recap key blocks were merged (a 1.4 s gap between them).

## Changes after the independent claim check (verification.md)

- Windup (#29, WRONG): the limit and the "stuck" bar were drawn on the y plot without a u
  curve. The chapter now has three panels (y, u, integral); the command u (with and without
  back-calculation) is drawn on the u panel with the "u limit" line and "stuck ≈ 11 s".
- Margin key and recap (#21, #43): "Every margin measures how far the curve stays from minus
  one"; on screen "A margin measures how far the curve is from −1."
- Windup intro (#28): "Every actuator saturates" → "Real actuators have limits."
- Back-calculation (#30): "the output turns" → "the command leaves the limit as soon as the
  error changes sign".
- Tustin warping (#40): "a notch or the crossover" → "a resonance" (Chen's example); cite now
  "§I, pp. 1–2, Fig. 1; §II-C, p. 4, Eqs. (16), (19)".
- Back to the jet (#41): cite adds FBS §9.6, p. 9-35 (a pure delay adds phase −ωτ, gain
  unchanged; text read) for "with the hold and the delay included".
- "a tenth (of a second)" (#38, heard "a 10") → "zero point one (seconds)" in three blocks.
- Layout: "−1/GM" written inline and placed clear of the imaginary axis and the unit
  circle; the "−1" label moves outside (left of) the M_s circle while it is shown;
  α = 1/2 written inline; recap caption of the z-plane picture → "choose the map".
- Listen-check of the changed blocks (faster-whisper small.en on the clips): all heard as
  written ("Real actuators have limits", "the command leaves the limit", "like a resonance",
  "0.1 seconds", "measures how far the curve stays from minus 1").

## Audit result (final render)

Rendered 8.8 min (528.2 s), 44 say blocks, 1,474 words, 32 citations. Clip audit: 0 of 44
clips with problems. Video audit: 1 item, 0:44.4 "an" → "in" ("Near an equilibrium"):
known recogniser ambiguity. Long silences: only the two quick-check pauses (2:30, 6:11) and
the two prediction pauses (4:07, 7:20).
