# Verification v1: m07.L4 "Attitude control"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m07/L4_attitude_control.py (45 `say` blocks; 30 cited, 15 uncited). Render checked: lectures_v4/m07/L4.mp4 (498.2 s, built from the current .py; all 45 narration texts in L4.json match the source).
Claims table lectures/m07/L4_attitude_control.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 47, 241, 287, 289, 290, 291, 294, 337, 338, 438, 439; Su & Zhang (arXiv:2206.15077, PDF pages = printed top-right numbers) pp. 2, 8, 9. Text layer: FBS (Åström & Murray, 2nd ed.) p. 7-15 (Theorem 7.3) and p. 8-13 (Theorem 8.3); FBS p. 7-28 and M&C p. 45 (Eq. 2.124) as already checked from page images in the m07.L3 and m01.L3 verifications.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v74/chk.py, own code, not importing the lecture: own M&C product Eq. 2.82a, own rigid-body model integrated with scipy solve_ivp at rtol 1e-10 instead of the lecture's RK4): sin 5° = 0.0872, cos 5° = 0.9962, 5° = 0.0873 rad, cos 90° = 0; 150° slew about (1, −2, 0.5)/|·| with J = diag(10, 12, 8), k_p = 2, k_d = 6: angle 150° → 0.0001° at 60 s, never above 150°, M&C V (Eq. 7.9) non-increasing; |τ(0)| = 2 sin 75° = 1.93 N m = 38.6 × 0.05 N m; one axis J = 10 from 300°: plain law ends at 0.00° (min −0.01°), signed law ends at 360.00°; δq4(300°) = cos 150° = −0.866; 300/60 = 5; chattering signal (seed 7, σ = 0.01, 10 Hz, 179° → 181° in 20 s): 95 sign flips, h (δ = 0.05) 0 flips, max |measurement| 0.024; |u × Ju| = 1.633 for u = (1,1,1)/√3, equal to 0.05 N m at 10.03°/s; per-axis clip of (3, 1) at 1.25: 18.4° → 38.7°, scaled vector 18.4°; sign(−δq4)(−δq_v) = sign(δq4)δq_v on random unit quaternions.
Conventions: the lecture uses the lesson's: scalar-last q, δq = q ⊗ q_ref⁻¹ (M&C Eq. 7.2 with q_c → q_ref), δq = [δq_v; δq4] (M&C δq_{1:3}), τ for M&C's L, J ω̇ = −ω × (Jω) + τ (M&C Eq. 7.1b), scalar gains k_p, k_d; Su & Zhang's scalar-first η is converted to δq4. Same as lessons/m07/L4_attitude_control.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module seven, lesson four. A space telescope such as Hubble" | CONFIRMED | M&C p. 289: regulation = bring the attitude to a fixed location and the angular velocity to zero; p. 294: this "has applications to inertially pointing spacecraft like the Hubble Space Telescope". Caption "a space telescope (sketch)" is correct | none |
| 2 | "Large turns are the hard part" | CONFIRMED | M&C p. 287: large-angle slews are difficult: highly nonlinear equations, control rate and saturation constraints and limits | none (optional: "copes with both" is generous, since chapter 5 says the proof does not cover the limits; e.g. "Today you build a controller for both, and learn how to check it.") |
| 3 | "This is lesson four of the control module" | OK-uncited | course map; m07 L3 = state feedback, L5 = cascaded loops and allocation with inner rate / outer attitude loop (lessons/m07/L5_cascade_allocation.md) | none |
| 4 | "First, a short look back. Feed back the whole state" | CONFIRMED | FBS p. 7-15, Theorem 7.3 (eigenvalue assignment, closed-loop polynomial of A − BK); p. 7-28, Eqs. (7.29)–(7.30) (state deviation vs control cost); p. 8-13, Theorem 8.3: λ(s) = det(sI − A + BK) det(sI − A + LC). Thumbnails match | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives 1–3 | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Your spacecraft points one way, and the target lies another way" | CONFIRMED | M&C p. 289, Eq. (7.2) δq = q ⊗ q_c⁻¹; screen formula verbatim with q_ref | none |
| 8 | "Its vector part points along the error axis" | CONFIRMED | M&C p. 45, Eq. (2.124); p. 337, Problem 7.1: δq = [Δe sin(δϑ/2); cos(δϑ/2)]. Screen matches | none |
| 9 | "Let's compute it for a ten degree error" | OK-uncited | computed 0.087, 0.996 | none |
| 10 | "Now take half the angle, five degrees, in radians" | CONFIRMED | M&C p. 241, Eq. (6.16) δq ≈ [δϑ/2; 1]; 0.0873 rad (computed) | none |
| 11 | "Time for a quick check. The error grows to one hundred eighty degrees" | OK-uncited | question | none |
| 12 | "Zero. Half of one hundred eighty is ninety degrees" | CONFIRMED | Eq. (2.124); cos 90° = 0 | none |
| 13 | "The vector part points along the axis of the turn" (key) | CONFIRMED | Eq. (2.124), for 0 ≤ φ ≤ 180° as shown | none |
| 14 | "Your plant is the rigid body from Module two" | CONFIRMED | M&C p. 289, Eqs. (7.1a)–(7.1b); screen = Eq. (7.1b) with L → τ | none (optional: the kinematics, spoken in sentence 3, is not on screen) |
| 15 | "Here is the law. Push back toward the target, like a spring" | CONFIRMED | M&C p. 290, Eq. (7.7), "k_p and k_d are positive scalar gains" | none |
| 16 | "On one axis, with small errors, this is the classic mass, spring and damper" | CONFIRMED | M&C pp. 438–439, Eqs. (12.55)–(12.58): J θ̈ = u, PD gives J s² + k_d s + k_p; p. 241, Eq. (6.16): δq_v ≈ δϑ/2. No ω_n or ζ formula shown (D6 only named) | none |
| 17 | "Before I show it. Does this law still work for a large error" | OK-uncited | question | none |
| 18 | "Yes. Here is a simulation, with a turn about a tilted axis" | CONFIRMED | M&C p. 290, Eqs. (7.9)–(7.11): V = ¼ωᵀJω + spring-like terms ≥ 0, V̇ = −½k_d ωᵀω ≤ 0; p. 291: with LaSalle the law reorients the spacecraft "from an arbitrary initial orientation" (δq4 = ±1 are the same attitude). V is ½(kinetic energy + 2k_p(1 − δq4)), so "kinetic plus spring energy" is right up to a factor. Curves recomputed | none |
| 19 | "In plain words, picture a ball that rolls in a bowl" | CONFIRMED | analogy for Eqs. (7.9)–(7.11), V̇ ≤ 0 from the k_d term only | none |
| 20 | "Now look at the torque this asked for" | OK-uncited | computed 1.93 N m, 38.6 × 0.05 N m → "almost forty" | none (optional: say "with these gains"; the hidden simulation gains set the number) |
| 21 | "The PD law is a spring on the error and a damper on the rate" (key) | CONFIRMED | M&C p. 290, Eqs. (7.7), (7.9)–(7.11) | none |
| 22 | "Now a trap. q and minus q describe the same attitude" | CONFIRMED | M&C p. 47: q(e, ϑ + 2π) = −q(e, ϑ); q and −q give the same attitude matrix | none |
| 23 | "Start at three hundred degrees on one axis" | OK-uncited | question | none |
| 24 | "The short way is sixty degrees forward" | CONFIRMED | M&C p. 291: Eq. (7.7) does not guarantee the shortest path when the initial δq4 is negative; Su & Zhang p. 8 (Fig. 6) and p. 2: "unwinding phenomenon". 300° back, 60° on, ratio 5 (computed) | none |
| 25 | "At three hundred degrees, the last part of the error is negative" | CONFIRMED | cos 150° = −0.87 (computed). Su & Zhang p. 8: without the switch, q = (1,0,0,0) is stabilized and (−1,0,0,0) is an "unstable saddle point" — written there for the kinematic law ω = −ε; p. 2 states it for the rigid body (full rotation "from the unstable saddle point to another stable equilibrium point") | none (optional: add "Su & Zhang §I, p. 2" to the cite, since p. 8 treats the rate-input model) |
| 26 | "You fix it with one sign" | CONFIRMED | M&C p. 291, Eq. (7.12): if δq4 < 0 a positive feedback term gives the shorter path; screen = Eq. (7.12). Visual issue: see layout (good path ends on the red "saddle" marker) | layout fix below |
| 27 | "Time for a quick check. Your software flips the sign of q" | OK-uncited | question | none |
| 28 | "No. The sign and the vector part both flip" (key) | CONFIRMED | algebra (computed); δq is bilinear in q (Eq. 2.82a); M&C p. 291: "both signs produce the same attitude" | none |
| 29 | "The sign has a price. At exactly one hundred eighty degrees" | CONFIRMED | Su & Zhang p. 9 (item 2): switching at Φ = π "is not robust, i.e., any noise may affect the measurement of η causing chattering at the discontinuity" | none |
| 30 | "Markley and Crassidis note that an error of exactly one hundred eighty degrees" | CONFIRMED | M&C p. 291: Eq. (7.12) preferred "unless δq4 = 0 exactly, which is not a concern for practical applications"; noise near it: Su & Zhang p. 9 | none |
| 31 | "This is not a tuning problem. No continuous law can make one attitude globally stable" | UNSUPPORTED (sentence 2) | Su & Zhang p. 2: no continuous feedback on SO(3) makes an equilibrium globally ASYMPTOTICALLY stable ("there must be one other unstable equilibrium point"); best is almost global stability. The narration drops "asymptotically" and "on the attitude" — and the lecture itself just showed a continuous law (7.7, continuous in q, not a function of the attitude) bring the body to the target from any attitude (#18, M&C p. 291), so the unqualified sentence contradicts #18. Sentence 3 (switch not both global and robust): p. 2, CONFIRMED. Screen lines CONFIRMED | "No law that is continuous in the attitude can pull every starting attitude to the target. There is always a second balance point." (screen unchanged) |
| 32 | "You fix it with memory. Keep a variable h" | CONFIRMED | Su & Zhang p. 9 (item 3): h ∈ {−1, 1}, reset at hη = −δ, 0 < δ < 1, used in place of the sign; p. 2: "binary logic variable h". Screen rule = lesson form, equivalent | none |
| 33 | "Before I show it. With a band of zero point zero five" | OK-uncited | question | none |
| 34 | "Not once. Let's count" | OK-uncited | computed 95 and 0 flips | none |
| 35 | "In plain words, h remembers which way the body was told to turn" | CONFIRMED | Su & Zhang p. 9 | none |
| 36 | "This fix has a small price, a detour" (key) | CONFIRMED | Su & Zhang p. 2 and §III-B p. 9: hysteresis half-width trades "hysteresis-induced inefficiency" against robustness to measurement noise; "longer way by a little" = the lesson's reading | none |
| 37 | "Euler's equation has one more term, omega cross J omega" | CONFIRMED | M&C pp. 289–290, Eqs. (7.1b), (7.8)–(7.11): the term enters ω̇ but not V̇ (ωᵀ(ω × Jω) = 0, computed). "out of the page" correct for the drawn ω, Jω (z component > 0) | none |
| 38 | "But it grows with the square of the rate" | OK-uncited | computed 10.03°/s, 0.05 N m (lesson notebook J and limit) | none |
| 39 | "So the book's exercises add this term to the law" | UNSUPPORTED (screen formula vs cite) | M&C p. 337 Problem 7.1: L = −k_p J δq_{1:3} − k_d J ω + [ω×]Jω; p. 338 Problem 7.2: same with sign(δq4). Narration CONFIRMED. But the screen shows τ = ω × (Jω) − k_p s δq_v − k_d ω (the lesson's form, gains not scaled by J) under the cite "M&C Problems 7.1–7.2", so the viewer reads it as the book's law. "only as good as your inertia matrix": p. 294 (controllers "typically require knowledge of the inertia matrix"), CONFIRMED | Either show the book's form `τ = ω×(Jω) − k_p s Jδq_v − k_d Jω`, or keep the formula and change the cite to "lesson L4 form; M&C Problems 7.1–7.2, pp. 337–338 (gains × J); §7.3, p. 294" |
| 40 | "Now the limits. A big error with stiff gains" | CONFIRMED | M&C p. 287 (saturation constraints in large slews); torque demand vs limit computed in #20; directions 18° → 39° and 18° → 18° computed (geometry, no source needed) | none |
| 41 | "Time for a quick check. Does the energy proof still cover a loop with torque limits?" | OK-uncited | question | none |
| 42 | "No. The proof assumes the exact law, without any limits" (key) | UNSUPPORTED (sentence 2) | Sentence 1: M&C p. 290 substitutes Eq. (7.7) itself into V̇: CONFIRMED. Sentence 2 "So check every large turn in a nonlinear simulation, with the real limits" is a claim about practice with no source (M&C ch. 7 searched for "saturat": only p. 287, wheels, magnetic torquers, sliding mode; the lesson states it without a source) | "No. The proof assumes the exact law, without any limits. So the proof cannot vouch for that loop. In the notebook, you test large turns in a simulation with the real limits." (screen: "Test large turns / in the notebook simulation.") |
| 43 | "Here are the five ideas again" | OK-uncited | transition | none |
| 44 | "The error quaternion gives the axis and the size of the turn" (recap, key) | UNSUPPORTED (last sentence) | repeats #7–#13, #21, #26, #32–#36, #37–#40: CONFIRMED. "Then simulate every large turn." is the same unsourced practice claim as #42 | "...the torque limits with care, and test large turns in the notebook simulation." |
| 45 | "Next, open the lesson notebook" | OK-uncited | lesson "Do it": quat_pd_torque, hysteresis_sign, saturate_torque, simulate_attitude; D6 and `gnclab check m07.L4` exist | none |

## Counts (45 blocks)

- CONFIRMED: 26 (1, 2, 4, 7, 8, 10, 12, 13, 14, 15, 16, 18, 19, 21, 22, 24, 25, 26, 28, 29, 30, 32, 35, 36, 37, 40)
- WRONG: 0
- UNSUPPORTED: 4 (#31 "No continuous law can make one attitude globally stable"; #39 screen law under the M&C cite without the J factor; #42 and #44 "simulate every large turn" without a source)
- OK-uncited: 15 (3, 5, 6, 9, 11, 17, 20, 23, 27, 33, 34, 38, 41, 43, 45)

Total 26 + 0 + 4 + 15 = 45.

## On-screen formulas and numbers

All correct: δq = q ⊗ q_ref⁻¹ (Eq. 7.2); δq = [e sin(φ/2); cos(φ/2)] (Eq. 2.124); φ = 10°, |δq_v| = sin 5° = 0.087, δq4 = cos 5° = 0.996, φ/2 = 5° = 0.087 rad; δq_v ≈ δϑ/2 (Eq. 6.16); δq4 = cos 90° = 0; J ω̇ = −ω × (Jω) + τ (Eq. 7.1b); τ = −k_p δq_v − k_d ω, k_p, k_d > 0 (Eq. 7.7); error angle 150° → 0 in 60 s and non-increasing V (Eq. 7.9); |τ(0)| ≈ 1.9 N m; A(−q) = A(q) (p. 47); 300°, δq4 < 0 region, "300° back", "60° on"; τ = −k_p sign(δq4) δq_v − k_d ω (Eq. 7.12); sign(−δq4)(−δq_v) = sign(δq4)δq_v; hysteresis rule (Su & Zhang p. 9, lesson form); ±δ band, "95 flips", "0 flips"; ωᵀ(ω × Jω) = 0; |ω × Jω| curve crossing 0.05 N m near 10°/s; clip 18° → 39°, scale 18° → 18°. Only issue: #39 (lesson-form law under the M&C Problems cite).

## Layout and frame review (rendered L4.mp4, one frame at the end of each say block, 498.2 s; full-resolution crops where needed)

- 282–311 s (#26–#28) and recap thumbnail 3 (462–497 s): on the half-angle circle the law WITH the sign ends its green path on the red open circle at −1, the marker that #25 labelled "−1 a saddle". The good law appears to end on the bad point; the narration never says that −1 is the same attitude and stable with the sign. Required: at the start of #26 turn the −1 marker into a green filled dot (as +1) and add a short label "−1: same attitude" (or "with the sign: ±1 = target"); in recap thumbnail 3 draw the −1 end green too.
- 254–292 s (#24–#26): the trail arcs (radius R + 0.3) start on top of the "300°" label: the red arc runs through the top of "300°" in #24–#25, the green arc touches it in #26. Move l300 to c + (R + 0.95)(cos 300°, sin 300°) or inside the dial.
- 75–145 s (#7–#13): the "t" of the green "target" label touches the dial circle. Move it about 0.2 to the right (c + (R + 0.85, −0.6)).
- 156–169 s (#15): the captions "spring" and "damper" are only one word space apart and read as one phrase. Optional: more gap, or one caption above the law.
- 381.5 s: a 1.3 s unplanned silence between #35 (tone plain) and #36 (tone key). Merge the two blocks or shorten the gap.
- No clipped text, no text below the phone minimum, no curve clipped by an axis, renderer 0 visual findings, 0 style and 0 take warnings. Other silences only after questions (2.7–4.2 s, planned).
- Audio (faster-whisper small.en on blocks 1, 4, 5, 14, 15, 16, 18, 24, 25, 26, 29, 30, 31, 32, 36, 37, 39, 44, 45): Hubble, quaternion, regulation, LQR, observer, unwinding, hysteresis, gyroscopic, Euler's, damper, damping ratio, D six, delta q four, chattering, inertia matrix all heard correctly. "Crassidis" transcribed "Crassity's" / "Crassides" (recogniser spelling of a name, as in earlier lectures). Nothing to add to PHONON_RESPELL.

## Examiner rule (drills m07.attitude-pd, m07.unwinding, m07.torque-terms; derivation D6)

No spoiler found. Not shown or spoken: ω_n, ζ or any gain formula of the small-error loop (D6 target and drill m07.attitude-pd; only "spring on half the angle" and "keep the one half", which the lesson says, and M&C's ζ formula on p. 439 is not shown); no PD torque for a given quaternion (m07.unwinding); no hysteresis update from given h, δ, δq4 (only flip counts of a simulated signal); no numeric ω × (Jω) vector (only its size against the rate); no saturated torque vector (directions in degrees only); the simulation gains are not shown or derivable from the screen. The hysteresis rule and vector scaling are stated at the level of the lesson's Read section.

## Claims table

Rows match the lecture's cited blocks. Changes needed with the lecture fixes: row 15 (add Su & Zhang §I, p. 2 for the rigid-body saddle statement); row 19 ("globally asymptotically", continuous on SO(3)); row 25 (screen form is the lesson's; M&C multiply both gains by J); row 27 (simulation advice is course advice, not M&C). "Page images read" should also list M&C p. 294 if it is cited for Hubble.

## Lesson issues (lessons/m07/L4_attitude_control.md)

1. Gyroscopic term: the lesson writes "their end-of-chapter problems for §7.2 add it to the PD law:" followed by τ = ω×(Jω) − K_p s δq_v − K_d ω. M&C Problems 7.1–7.2 (pp. 337–338) write L = −k_p J δq_{1:3} − k_d J ω + [ω×]Jω (7.1, no sign) and L = −k_p sign(δq4) J δq_{1:3} − k_d J ω + [ω×]Jω (7.2). Replace the sentence with: "their end-of-chapter problems for §7.2 add it to the PD law, with both gains multiplied by J (M&C Problems 7.1–7.2, pp. 337–338). With plain gains, as in the workspace:" and keep the formula.
2. Torque saturation: "Per-axis clipping ... the torque direction changes" and "Vector scaling ... The direction stays the same" have no source; they are geometry. Add: "(geometry, no source needed: clipping (3, 1) at 1.25 per axis turns it from 18° to 39°)". "Always check large slews in a nonlinear simulation with the real limits." has no source: write "Check large slews in a nonlinear simulation with the real limits (course advice: the Lyapunov argument does not cover the saturated loop; M&C §7.1, p. 287, name saturation constraints as a difficulty of large slews)."
3. Optional: "No continuous feedback can make an attitude globally asymptotically stable" → "No feedback that is continuous on SO(3), i.e. a continuous function of the attitude, can make an attitude globally asymptotically stable (Su & Zhang §I, p. 2). The law −K_p δq_v is continuous in q but is not a function of the attitude, which is why M&C §7.2 can prove convergence from any attitude." This removes the apparent contradiction with M&C p. 291.

## Optional points

- #2: "copes with both" vs chapter 5 (no proof with limits).
- #14: the kinematics is spoken but not shown.
- #20: "with these gains" (the number depends on the hidden simulation gains).
- #25: add Su & Zhang §I, p. 2 to the cite.

## Changes 2026-12-15 (source audit)

- SRC-V07-02: the saturation slide ("Clip each axis, and the direction of the torque turns.
  Scale the whole vector, and the direction stays.") cited only M&C §7.1, p. 287, which names
  saturation limits but does not compare clipping with scaling. The citation is now
  "M&C §7.1, p. 287 (limits); lesson m07 L4, Torque saturation; angles computed": the
  direction claim is geometry, shown by the computed angles (18° → 39° clipped, 18° scaled,
  asserted). Sources row 26 updated.
- SRC-V07-05: D6 slide ("Derivation D six asks you for the damping ratio"): on-screen
  citation is now "M&C §12.2.1.1; §6.2.1.1" (was pp. 438–439, Eqs. (12.55)–(12.58); p. 241,
  Eq. (6.16)), because pp. 438–439 print the single-axis damping ratio. Pages stay in the
  sources table (row 10). No narration or number changed.
