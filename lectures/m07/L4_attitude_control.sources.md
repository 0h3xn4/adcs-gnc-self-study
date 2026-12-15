# m07.L4 — Attitude control: claims table

Lecture source: `lectures/m07/L4_attitude_control.py` (five ideas, each ending in a
quick check, a prediction pause or a key sentence; recap as a picture montage; layout,
helpers and colours from the approved M01 lectures and M07 L2).

Keys: **M&C** = Markley & Crassidis 2014 (printed pages). **FBS** = K. J. Åström,
R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition (printed chapter-page
numbers, e.g. 7-28). **Su & Zhang** = H. Su, D. Zhang, "Attitude Control of Rigid Bodies:
A Survey of Representations, Topological Obstructions, and Stabilization Techniques",
arXiv:2206.15077 (13 pages; page numbers of the PDF, which are printed in the top right
corner). Su & Zhang write the quaternion with the scalar first, q = (η, ε); the lecture
converts to the course convention (scalar last, δq4 = η).

"Page image" means that I read the passage or equation from a rendered image of the page,
not from the text layer. Page images read in this session: M&C pp. 45, 241, 289, 290,
291, 337; FBS pp. 7-28, 8-13; Su & Zhang pp. 8, 9. Text layer read: M&C pp. 47,
287–297, 337–338, 438–439; FBS pp. 7-15, 7-28–7-29, 8-13; Su & Zhang pp. 1–3, 8–9.

**Notation.** The lecture follows the lesson: δq = q ⊗ q_ref⁻¹ (M&C Eq. 7.2 writes
q_c for q_ref), δq = [δq_v; δq_4] (M&C δq_{1:3}, δq_4), τ for the torque (M&C writes
L), k_p, k_d scalar gains, Euler J ω̇ = −ω × (Jω) + τ (M&C Eq. 7.1b writes −[ω×]Jω + L).
The hysteresis variable h and band δ are the lesson's (Su & Zhang: h ∈ {−1, 1}, reset at
hη = −δ, 0 < δ < 1).

**Examiner rule.** The lecture does not show or say the natural frequency, damping ratio
or gain formulas of the small-error loop (derivation D6; drills m07.attitude-pd). It says
only that the spring acts on the vector part, which is half the angle for small errors
(lesson text and M&C Eq. 6.16), and names D6. It shows no V̇ formula for the lesson's
Lyapunov function (lesson exercise) and does not show M&C's Eq. (7.11) result either;
it says only that the energy "can never grow" (V̇ ≤ 0). It computes no PD torque for a
given quaternion (drill m07.unwinding), no hysteresis update from given numbers (drill;
the chapter-4 demonstration runs the rule on a simulated signal and reports only the
number of flips), no numeric ω × Jω vector (drill m07.torque-terms; the plot shows only its
size against the rate) and no numeric saturated torque vector (drill; the picture shows
directions in degrees only). The simulation gains (k_p = 2, k_d = 6) are not shown; they
are not the notebook's D6 values.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Regulation: bring the attitude to a fixed attitude and the angular velocity to zero; this applies to inertially pointing spacecraft such as the Hubble Space Telescope. | M&C §7.2, p. 289; §7.3, p. 294 | page image (p. 289); text (p. 294) |
| 2 | Large-angle slews are difficult: highly nonlinear equations, control rate and saturation constraints and limits. | M&C §7.1, p. 287 | text |
| 3 | Recap of L3: u = −Kx assigns the closed-loop eigenvalues (characteristic polynomial det(sI − A + BK)); LQR trades state deviation against control cost (J = ∫ xᵀQ_x x + uᵀQ_u u, u = −Kx); with an observer the closed-loop polynomial is det(sI − A + BK)·det(sI − A + LC) (separation principle). | FBS §7.2, p. 7-15, Thm 7.3; §7.5, p. 7-28, Eqs. (7.29)–(7.30); §8.3, p. 8-13, Thm 8.3 | page images (7-28, 8-13); text (7-15) |
| 4 | Error quaternion δq = q ⊗ q_ref⁻¹. | M&C §7.2, p. 289, Eq. (7.2) | page image |
| 5 | q(e, φ) = [e sin(φ/2); cos(φ/2)]: the vector part points along the axis with length sin(φ/2); the last part is cos(φ/2). Applied to δq (axis and angle of the error rotation). | M&C §2.9.3, p. 45, Eq. (2.124); §7.2, p. 289, Eq. (7.2); M&C Problem 7.1, p. 337 (δq = [Δe sin(δϑ/2); cos(δϑ/2)]) | page images |
| 6 | Small errors: δq ≈ [δϑ/2; 1], the vector part is half the error angle (radians). | M&C §6.2.1.1, p. 241, Eq. (6.16) | page image; numeric (sin 5° = 0.0872, 5° = 0.0873 rad, both 0.087) |
| 7 | Quick check: at 180°, δq4 = cos 90° = 0; key: δq4 is 1 at the target and falls to 0 at 180°. | M&C §2.9.3, p. 45, Eq. (2.124) | page image; numeric |
| 8 | Plant: quaternion kinematics and Euler's equation J ω̇ = −[ω×]Jω + L. | M&C §7.2, p. 289, Eq. (7.1) | page image |
| 9 | PD law L = −k_p δq_{1:3} − k_d ω with positive scalar gains k_p, k_d. | M&C §7.2, p. 290, Eq. (7.7) | page image |
| 10 | One axis: J θ̈ = u; PD control gives the second-order closed loop J s² + k_d s + k_p (mass, spring and damper). With the quaternion law the spring acts on δq_v ≈ δϑ/2 (half the angle). Names derivation D6. | M&C §12.2.1.1, pp. 438–439, Eqs. (12.55)–(12.58); §6.2.1.1, p. 241, Eq. (6.16); lesson L4 (on screen: "M&C §12.2.1.1; §6.2.1.1", section only, because pp. 438–439 print the single-axis damping ratio; SRC-V07-05) | text (pp. 438–439); page image (p. 241) |
| 11 | Large errors: Lyapunov function V = ¼ωᵀJω + ½k_p δq_vᵀδq_v + ½k_p(1 − δq4)² ≥ 0 (kinetic plus spring-like energy), V̇ ≤ 0 (Eq. 7.11); with LaSalle the law reorients the spacecraft to the desired attitude from an arbitrary initial orientation. Simulation shown: 150° about a tilted axis, J = diag(10, 12, 8). | M&C §7.2, pp. 290–291, Eqs. (7.7)–(7.11) | page images; numeric (angle → 0, V non-increasing, asserted) |
| 11a | Plain words: ball in a bowl with friction; spring energy = height, kinetic energy = speed; the damper only removes energy (V̇ ≤ 0), so the body settles at the target. | M&C §7.2, p. 290, Eqs. (7.9)–(7.11) | page image (analogy for V and V̇ ≤ 0) |
| 11b | The torque the slew asks for at the start: \|τ(0)\| = k_p sin 75° ≈ 1.9 N m, almost 40 times the 0.05 N m limit of chapter 5. | computed | numeric (asserted) |
| 12 | Key: spring on the error, damper on the rate; the energy never grows. | M&C §7.2, p. 290, Eqs. (7.7), (7.9)–(7.11) | as rows 9, 11 |
| 13 | q and −q give the same attitude matrix; a 360° rotation changes the sign of q (720° is the identity in quaternion space). | M&C §2.9.3, p. 47 | text |
| 14 | Law (7.7) does not guarantee the shortest path; an issue when the initial δq4 is negative. Without the sign the continuous law stabilises (1, 0, 0, 0) and leaves (−1, 0, 0, 0) as an unstable saddle; the body can unnecessarily rotate the long way (unwinding). Shown: one axis from 300°: plain law 300° back to 0°. | M&C §7.2, p. 291; Su & Zhang §III-A, p. 8 (Fig. 6), §I, p. 1 | page images; numeric (simulated, asserted) |
| 15 | Why: at 300° δq4 = cos 150° < 0; the plain law treats −1 as a separate equilibrium, an unstable saddle, and leaves it. | Su & Zhang §III-A, p. 8; M&C §7.2, p. 291 | page image; numeric |
| 16 | Fix: L = −k_p sign(δq4) δq_{1:3} − k_d ω; if δq4 < 0 a positive feedback term gives the shorter path. Shown: 60° on to 360°. | M&C §7.2, p. 291, Eq. (7.12) | page image; numeric (simulated, asserted) |
| 17 | Quick-check answer: sign(−δq4)(−δq_v) = sign(δq4)δq_v; the signed law gives the same torque for q and −q (both signs give the same attitude). | M&C §7.2, p. 291, Eq. (7.12) and "both signs produce the same attitude"; algebra checked numerically | page image; numeric |
| 18 | At δq4 = 0 (180°) the sign switches; noise in the measurement of the scalar part causes chattering at the discontinuity. M&C note δq4 = 0 exactly is not a concern in practice (noise-free statement). | Su & Zhang §III-A, p. 9 (item 2, discrete control); M&C §7.2, p. 291 | page image |
| 18a | M&C: Eq. (7.12) is preferred unless δq4 = 0 exactly, "which is not a concern for practical applications"; the trouble is measurement noise near it (chattering). | M&C §7.2, p. 291; Su & Zhang §III-A, p. 9 | page images |
| 19 | No feedback continuous in the attitude makes an attitude globally asymptotically stable (there is always another equilibrium; narration: "can pull every starting attitude to the target"); no discontinuous feedback can stabilise an attitude both robustly and globally (small measurement noise can exploit the decision boundary). | Su & Zhang §I, p. 2 | text |
| 20 | Hysteresis: a logic variable h ∈ {−1, 1}, reset only at hη = −δ, 0 < δ < 1, used in place of sign(η); robust to noise and global. Lesson form: h⁺ = h if h δq4 ≥ −δ, else sign(δq4). | Su & Zhang §III-A, p. 9 (item 3, hybrid control); lesson L4 | page image |
| 21 | Demonstration: measured δq4 near 180° with noise; plain sign flips 95 times in 20 s, h (δ = 0.05) never flips. | computed | numeric (asserted) |
| 21a | Plain words: h keeps the last decision and switches only when h·δq4 is below −δ (clearly past the band). | Su & Zhang §III-A, p. 9; lesson L4 | page image |
| 22 | Price: the hysteresis half-width trades a small hysteresis-induced inefficiency (longer way inside the band) against robustness to measurement noise. | Su & Zhang §I, p. 2; §III-B, p. 9 | text (p. 2); page image (p. 9) |
| 23 | Euler's equation contains the gyroscopic term (−[ω×]Jω); in V̇ the term drops out (ωᵀ(ω × Jω) = 0: perpendicular to ω, no work), so the PD law converges without compensating it. | M&C §7.2, pp. 289–290, Eqs. (7.1b), (7.8)–(7.11) | page images; numeric (ωᵀ(ω × Jω) = 0 asserted) |
| 24 | The term is quadratic in the rate; for J = diag(10, 12, 8) and a rate about (1, 1, 1)/√3 it equals 0.05 N m at about 10°/s. | computed | numeric (asserted) |
| 25 | M&C's end-of-chapter problems for §7.2 add [ω×]Jω to the PD law (cancelling the gyroscopic term; their gains are multiplied by J); such controllers are model based and need the inertia matrix. | M&C Problems 7.1–7.2, pp. 337–338; §7.3, p. 294 | page image (p. 337); text (p. 338, p. 294) |
| 26 | Actuators have saturation limits (large slews); a big error with stiff gains asks for more torque than available. Per-axis clipping turns the torque direction (18° → 39°), scaling the vector keeps it (18°). | M&C §7.1, p. 287 (limits only); lesson m07 L4, "Torque saturation" (clip turns the direction, scaling keeps it: geometry); angles computed. On screen: "M&C §7.1, p. 287 (limits); lesson m07 L4, Torque saturation; angles computed" (SRC-V07-02: p. 287 does not discuss clipping versus scaling) | text; numeric (asserted) |
| 27 | Quick check: the Lyapunov proof is made for the law as written (no saturation), so it does not cover the saturated loop; the notebook tests large turns in a simulation with the limits (instruction, not a practice claim). | M&C §7.2, pp. 290–291, Eqs. (7.7)–(7.11); lesson L4 | page images |
| 28 | Recap (key): the five takeaways. | as rows 5–7, 11–12, 14–17, 18–22, 23–27 | as above |

## Computed on screen (no citation needed)

- Error quaternion of a 10° error: |δq_v| = sin 5° = 0.0872 (0.087), δq4 = cos 5° = 0.9962
  (0.996); half the angle 5° = 0.0873 rad (0.087). 180°: δq4 = cos 90° = 0.
- Large slew: J = diag(10, 12, 8) kg m², start 150° about (1, −2, 0.5)/|…|, ω0 = 0, law
  (7.7) with k_p = 2, k_d = 6 (not shown), RK4 with the law in every stage, dt = 0.05 s:
  error angle 150° → below 0.1° at 60 s; M&C's V (Eq. 7.9) non-increasing (asserted).
- One axis, J = 10, start 300°: plain law (7.7) → 0° (turns 300° back), signed law (7.12)
  → 360° (turns 60° on) (asserted). Half-angle circle: δq4 = cos(θ/2), δq_v = sin(θ/2).
- Chattering: δq4 = cos(θ/2) with θ from 179° to 181° in 20 s, white noise σ = 0.01
  (seed 7), 10 Hz: sign flips 95 times; hysteresis with δ = 0.05, h0 = +1: no flip
  (asserted).
- Gyroscopic term: |ω × Jω| = |ω|²·|u × Ju| = 1.633 |ω|² for u = (1, 1, 1)/√3; equal to
  0.05 N m at 10.0°/s (asserted); ωᵀ(ω × Jω) = 0 (asserted).
- Saturation sketch: commanded (3, 1), limit 1.25 per axis / 1.25 in norm: clipped
  (1.25, 1.0) at 38.7° (39°); scaled along 18.4° (18°) (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L3 recap: `u = −Kx: λ(A − BK)`, `∫ xᵀQx + uᵀRu`, `λ(A − BK), λ(A − LC)` | FBS p. 7-28, Eqs. (7.29)–(7.30) (Q_x, Q_u → Q, R as in the lesson); p. 8-13, Thm 8.3 |
| `δq = q ⊗ q_ref⁻¹` | M&C p. 289, Eq. (7.2) (q_c → q_ref) |
| `δq = [e sin(φ/2); cos(φ/2)]`, labels δq_v, δq_4 | M&C p. 45, Eq. (2.124); p. 337 (Problem 7.1) |
| `φ = 10°`, `|δq_v| = sin 5° = 0.087`, `δq_4 = cos 5° = 0.996`, `φ/2 = 5° = 0.087 rad` | computed |
| `δq_v ≈ δϑ/2` | M&C p. 241, Eq. (6.16) |
| `φ = 180°: δq_4 = ?`, `δq_4 = cos 90° = 0` | computed from Eq. (2.124) |
| `J ω̇ = −ω × (Jω) + τ` | M&C p. 289, Eq. (7.1b) (L → τ) |
| `τ = −k_p δq_v − k_d ω`, `k_p, k_d > 0`, "spring", "damper" | M&C p. 290, Eq. (7.7) |
| mass–spring–damper sketch with `J`, `δϑ`; `δq_v ≈ δϑ/2`; "ζ in terms of J, kp, kd: derivation D6" | M&C pp. 438–439 (single axis PD); p. 241, Eq. (6.16); gnclab D6 named, not solved |
| error angle and energy V curves (150°, 60 s) | computed (V = M&C Eq. (7.9)) |
| `A(−q) = A(q)` | M&C p. 47 ("q and −q give the same attitude matrix") |
| dial with `300°`, `δq_4 < 0` half; half-angle circle with `+1` (stable), `−1` (saddle) | computed; Su & Zhang p. 8 (stable / unstable saddle) |
| `τ = −k_p sign(δq_4) δq_v − k_d ω` | M&C p. 291, Eq. (7.12) |
| `sign(−δq_4)(−δq_v) = sign(δq_4) δq_v` | algebra (checked numerically) |
| `h⁺ = h if h δq_4 ≥ −δ, sign(δq_4) otherwise`, band `±δ` | Su & Zhang p. 9 (reset at hη = −δ, 0 < δ < 1); lesson |
| "95 flips", "0 flips", `δ = 0.05` | computed |
| `ωᵀ(ω × Jω) = 0`, "out of the page" | vector identity (checked numerically); M&C pp. 289–290 |
| `|ω × Jω|` versus rate, `0.05 N m` line, crossing near 10°/s | computed |
| `τ = ω × (Jω) − k_p s δq_v − k_d ω`, `s = sign(δq_4) or h` | lesson L4 form (cite on screen says so); M&C p. 337 Problems 7.1–7.2 (gains × J) |
| torque plane: box (per-axis), circle (norm), `18° → 39°`, `18° → 18°` | computed |

## Lesson text versus sources

Checked `lessons/m07/L4_attitude_control.md` against the pages above. Symbols agree with
M&C (q_c ↔ q_ref, L ↔ τ, δq_{1:3} ↔ δq_v). Remarks, none changes the lecture:

- M&C's gyroscopic-compensation laws in Problems 7.1–7.2 multiply both gains by J
  (L = −k_p sign(δq4) J δq_{1:3} − k_d J ω + [ω×]Jω); the lesson writes the law with plain
  gains. The lecture shows the lesson's form and says only that "the book's exercises add
  this term".
- The lesson's Lyapunov function is twice M&C's Eq. (7.9) written for one sign region (the
  lesson says so). The lecture shows neither function.
- The lesson gives no source for per-axis clipping versus vector scaling; the lecture
  shows it as a computed picture.

## Narration changes for the voice (Phonon, Preston)

- "one eighty" written "one hundred eighty" (Whisper expects the full number).
- "brake the rate" (heard "break") → "slow the rate down".
- "plain law", "plain sign", "plain switch" (heard "plane") → "the law without the sign",
  "the simple sign", "a simple switch"; screen "law without the sign:", "simple switch".
- "signed law" (heard "sign", "sine") → "the law with the sign"; "With the sign, the law
  sees one attitude".
- "It couples the axes" (heard "axis") → "It couples one axis to the others".
- "assumes the law as written" (heard "is") → "assumes the exact law, without any limits".
- "slews" (heard "sloughs") → "turns" in narration; the screen says "large turns".
- Clips with short detached sounds ("hiccups") were reworded at their start
  ("Your plant is…", "You fix it with…", "This fix has a small price…"); the "why"
  block now starts "At three hundred degrees, the last part of the error is negative", and
  the recap says "Hysteresis keeps noise near one hundred eighty degrees from flipping it".
- Listen check (faster-whisper small.en on clips cut from the render): Hubble, quaternion,
  hysteresis, chattering, unwinding, gyroscopic, Euler, damper, delta q four, k p, k d,
  D six, LQR, PD all heard correctly. "Crassidis" is transcribed "Crassity's" /
  "Crassides" (recogniser spelling of the name; same as in earlier lectures).

## Changes after the independent claim check (verification v1)

- #31: "No continuous law can make one attitude globally stable" → "No law that is continuous
  in the attitude can pull every starting attitude to the target. There is always a second
  balance point." (Su & Zhang p. 2; no longer conflicts with M&C p. 291 for law 7.7).
- #39: the screen keeps the lesson's law (plain gains); the cite now says "lesson L4 form; M&C
  Problems 7.1–7.2, pp. 337–338 (gains × J); §7.3, p. 294".
- #42, #44: the unsourced practice claim "check / simulate every large turn" is removed.
  Now: "So the proof cannot vouch for that loop. In the notebook, you test large turns in a
  simulation with the real limits." Screen: "Test large turns in the / notebook simulation."
  Recap: "Finally, take care with the gyroscopic term, and with the torque limits." (shorter
  clip: the longer versions had a detached sound in every take); the notebook pointer adds
  "Test large turns there, with the torque limits."
- Layout: with the sign, the −1 marker of the half-angle circle turns green and reads
  "−1: same attitude" (signed-law block, quick check, recap thumbnail); "300°" label moved
  off the trail arcs; "target" label moved off the dial; "spring" and "damper" labels
  separated.
- Audio: the 1.3 s silence between the "In plain words, h remembers…" block and the key
  block is removed (the first block now uses the normal tone).

## Left out (no source read, or a spoiler)

- Natural frequency, damping ratio and gain choice of the small-error loop (D6, drills).
- The sampled (zero-order hold) simulation: named only in the notebook pointer.
- Reaction-wheel form (M&C Eq. 7.16) and the nonlinear damping laws (7.13)–(7.14): read,
  left out to keep five ideas.
