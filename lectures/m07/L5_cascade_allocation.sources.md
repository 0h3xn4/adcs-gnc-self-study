# m07.L5 — Cascaded loops and allocation: claims table

Lecture source: `lectures/m07/L5_cascade_allocation.py` (five ideas, each ending in a
quick check, a prediction pause or a key sentence; recap as a picture montage; layout,
helpers and colours from the approved M01 lectures and M07 L4).

Keys: **FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., electronic
edition v3.1.5 (printed chapter-page numbers, e.g. 12-28). **M&C** = Markley & Crassidis
2014 (printed pages). **Lee et al.** = T. Lee, M. Leok, N. H. McClamroch, "Control of
Complex Maneuvers for a Quadrotor UAV using Geometric Methods on SE(3)", arXiv:1003.2005v4
(PDF page numbers). **Demirbilek** = B. H. Demirbilek, "QuadSim: A Quadcopter Rotational
Dynamics Simulation Framework For Reinforcement Learning Algorithms", arXiv:2202.07021 (PDF
page numbers). **Lesson L5** = `lessons/m07/L5_cascade_allocation.md` (course design
choices: workspace geometry, inner-loop model, allocation order).

"Page image" means that I read the passage or equation from a rendered image of the page,
not from the text layer. Page images read in this session: FBS pp. 1-17, 12-3, 12-4, 12-13,
12-28; M&C pp. 290, 291, 440; Lee et al. pp. 2, 7; Demirbilek p. 1. Text layer read: FBS
pp. 1-16–1-17, 12-3–12-4, 12-13–12-14, 12-27–12-30; Lee et al. pp. 1–2, 7; Demirbilek
pp. 1–2; M&C p. 440.

**Notation.** The lecture follows the lesson: θ_ref, k_att (spoken "k"), ω_cmd, PI rate
controller k_p + k_i/s, plant 1/(Js), T_in = L_in/(1 + L_in) (FBS Eq. 12.2 writes
T = PC/(1 + PC)), inner loop modelled as ω_i/(s + ω_i), body FRD, motors 1–4 as in the
lesson table, k_yaw for the yaw coefficient (Lee et al. write c_τf and use a "+" layout with
d the rotor distance from the centre; the lesson's X layout has d = l/√2). On the yaw slides the
lecture writes Lee's centre-to-rotor distance as the arm l ("arm l = 0.315 m", ratio l/k_yaw) and
says "plus layout", so d keeps one meaning (the X-layout coordinate) in the whole lecture
(SRC-V07-03).

**Examiner rule.** The lecture does not show or say T_out, the closed outer-loop
polynomial, its damping ratio or natural frequency (derivation D8; drill m07.cascade); the
step responses are curves without overshoot numbers, and D8 is named. It does not show the
mixer matrix, its rows or inverse, or any motor-thrust formula (D7; drill m07.mixer); it
shows only τ_i = r_i × (0, 0, −T_i) (given in the lesson) and says "expand it yourself". It
does not give the yaw-torque sign of a counter-clockwise rotor in FRD (lesson exercise); the
rotor-drag picture is a generic rotor without axes, and the screen says "sign in FRD: yours
to find (D7)". It does not say which motors speed up for a yaw torque (Check yourself 2);
the allocation bars carry no motor numbers. No hover thrust per motor (drill), no numeric
yaw factor α (drill m07.allocation; the example says "about half").

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | A typical electrical drive (position control) has three cascaded loops: current inside, velocity, position outside. | FBS §1.5, pp. 1-16–1-17, Fig. 1.13 | page image (1-17); text (1-16) |
| 2 | The nested-loop architecture is common (it simplifies design, commissioning and operation). | FBS §1.5, pp. 1-16–1-17 | text |
| 3 | Recap of L4: PD law L = −k_p δq_{1:3} − k_d ω (spring and damper); sign(δq4) gives the shorter path; Lesson L4: the Lyapunov argument does not cover the saturated loop; "a limit on the commanded rate (Lesson 5)" is one of the other options. | M&C §7.2, p. 290, Eq. (7.7); p. 291, Eq. (7.12); lesson L4 "Torque saturation" | page images |
| 4 | Cascade: outer loop attitude error → rate command; inner loop rate error → torque (structure of nested loops with setpoints from the next outer loop). | FBS §1.5, pp. 1-16–1-17, Fig. 1.13 (generic nested loops, setpoints); lesson L5 (attitude/rate split) | page image |
| 5 | Derivative (rate) information comes from gyros or from a finite difference of the attitude; a finite difference amplifies noise (higher frequencies amplified). | M&C §12.2.1.1, p. 440 | page image |
| 6 | Worked example: σ_θ = 0.05° at 200 Hz → differenced-rate noise ≈ √2 σ/Δt ≈ 14°/s; true rate peak 16°/s. | computed | numeric (asserted; sample std 14.6°/s) |
| 6a | Plain words: a difference boosts fast jitter (the faster the wiggle, the larger the false rate); the gyro skips that step, so the inner loop gets a rate without that boost (not "a clean rate": gyros have their own noise). | M&C §12.2.1.1, p. 440 (finite difference amplifies higher frequencies; magnitude of s rises 20 dB per decade) | page image |
| 7 | With a well-designed inner (current) loop, the next loop sees approximately an integrator; same idea for the rate loop ("almost ideal rate actuator, then one integrator"). | FBS §1.5, p. 1-17 | page image |
| 8 | The loops can be tuned sequentially, starting with the inner loop. ("Rate mode on the test stand" = the course's test-stand lab.) | FBS §1.5, p. 1-17 | page image |
| 9 | Quick check: the outer loop sends a rate command to the inner loop; it does not set the torque. | lesson L5 (structure); FBS Fig. 1.13 (setpoint of the inner loop) | as rows 4 |
| 10 | Key: inner loop = rate, fast; outer = attitude, slower. | lesson L5; FBS §12.6, p. 12-27 (inner loop fast relative to outer) | text |
| 11 | Closed loop: T = PC/(1 + PC) (complementary sensitivity) → T_in = L_in/(1 + L_in). | FBS §12.1, p. 12-3, Eq. (12.2) | page image |
| 12 | Where the loop gain is large, T ≈ 1 (good tracking); at high frequency T → 0 (falls away above crossover). | FBS §12.1, p. 12-4; §12.3, p. 12-13, Fig. 12.8; p. 12-14 (|L| > 100 → tracking error < 1 %) | page images |
| 13 | With T_in = 1 the outer loop sees k/s; |k/(jω)| = 1 at ω = k (outer crossover ≈ k). | lesson L5; FBS §1.5, p. 1-17 (integrator approximation); crossover computed | numeric |
| 14 | With the real lag (k = 4, ω_i = 40 rad/s): crossover 3.98 rad/s. | computed | numeric (asserted, bisection) |
| 14a | Plain words: with a fast inner loop the outer design is one gain on an integrator, outer speed ≈ k; holds only while k ≪ ω_i. | lesson L5 "Bandwidth separation" | text |
| 15 | Simulation with T_in = ω_i/(s + ω_i), k = 4: ω_i = 10k settles without overshoot, 2k overshoots a little, k overshoots clearly. | lesson L5 (model); computed | numeric (asserted: 0 %, 4.3 %, 16.3 %; numbers not shown) |
| 16 | The damping falls as k approaches ω_i; D8 asks for the damping ratio. | lesson L5 "Bandwidth separation"; consistent with row 15 | numeric |
| 17 | In one design example (Example 12.9, vectored thrust aircraft) FBS gives the inner loop 10 times the bandwidth of the outer loop, and uses the split under the assumption that the inner loop is fast relative to the outer loop (p. 12-28: to be verified). Screen: "book example: inner loop 10 × outer bandwidth". | FBS §12.6, pp. 12-27–12-28 (Example 12.9) | page image (12-28); text (12-27) |
| 18 | Key: keep the outer loop well below the inner one; the book's example uses a factor of ten. | FBS §12.6, pp. 12-27–12-28 | as row 17 |
| 19 | Total thrust and moment vector are a linear (invertible) map of the four rotor thrusts. | Lee et al. §II, p. 2, Eq. (1) | page image |
| 20 | Workspace layout: FRD (x forward, y right, z down), motors on the diagonals at (±d, ±d), d = l/√2. | lesson L5 (table) | text |
| 21 | Diagonal (opposite) rotors spin the same way; two pairs of counter-rotating rotors. Lesson: motors 1, 2 counter-clockwise; 3, 4 clockwise. | lesson L5; Lee et al. §I, p. 1 ("two pairs of counter-rotating rotors"); §II, p. 2 (first and third clockwise, second and fourth counterclockwise, "+" layout) | page image (p. 2); text (p. 1) |
| 22 | Each thrust acts along −z (−b3); its torque about the centre is r_i × (0, 0, −T_i), giving roll and pitch. | Lee et al. §II, p. 2; lesson L5 | page image |
| 23 | Yaw comes from rotor drag; each rotor makes a drag torque about its axis; |τ_z,i| = k_yaw T_i (torque proportional to thrust). The reaction-torque mechanism ("body feels the opposite torque") is not claimed: no read source states it. | Demirbilek §II, p. 2 (U3 = k(w1² + w3² − w2² − w4²), k the aerodrag coefficient); Lee et al. §II, p. 2 (τ_i = (−1)^i c_τf f_i); lesson L5 | page images |
| 24 | Thrust and drag both proportional to the square of the propeller speed → fixed ratio. | Demirbilek §II, pp. 1–2 | page image |
| 25 | Quick check: equal thrusts → the two pairs' drag torques cancel (τ_z = 0); that is why two rotors spin each way. | lesson L5; Lee et al. §II, p. 2 | numeric (asserted for either sign convention) |
| 26 | Key: four thrusts ↔ total thrust and three torques, one linear map. | Lee et al. §II, p. 2, Eq. (1) | page image |
| 27 | Lee et al.'s example quadrotor (a "+" layout, rotors on the body axes b₁, b₂): arm l = 0.315 m (Lee's d, centre to rotor), c_τf = 8.004 × 10⁻³ m. | Lee et al. §VII, p. 7; §II, p. 2, Eq. (1) (layout) | page image |
| 28 | On this "+" layout, for the same thrust change roll/pitch scale with the whole arm l (Lee's d in the Eq. 1 rows), yaw with k_yaw; l/k_yaw = 39. (On an X layout the lever would be l/√2, ratio about 28; the lecture quotes the "+" vehicle only.) | Lee et al. §II, p. 2, Eq. (1); ratio computed | page image; numeric (39.4) |
| 29 | Key: yaw has the least authority; the same change in ONE motor's thrust gives about 39 times less yaw torque than roll torque (per motor; with all motors used, Lee's "+" layout gives about 20). | lesson L5; Lee et al. §II Eq. (1), §VII | numeric |
| 30 | In the workspace model each motor only pushes, up to a maximum: t_min ≤ T_i ≤ t_max (Lee et al. allow either sign; this is the course model). | lesson L5 | text |
| 31 | Notebook example (l = 0.125 m, k_yaw = 0.016 m, 0.3–6 N, T = 18 N, τ_x = 0.15, τ_y = −0.10, |τ_z| = 0.10 N m; screen shows only |τ_z|, bars sorted by size, no motor identity: examiner rule for the D7 yaw sign): one motor needs 6.8 N. | computed | numeric (asserted) |
| 32 | Thrust vector along the body z axis (−b3); roll/pitch tilt it; yaw rotates about it and leaves its direction unchanged → give up yaw first. | Lee et al. §II, pp. 1–2 (thrust −f R e3); lesson L5 | page image |
| 33 | Keep T, τ_x, τ_y; scale τ_z by the largest α ∈ [0, 1] that fits; each motor thrust linear in α → minimum over four motors. | lesson L5 (allocation steps 3) | text; numeric |
| 34 | Example result: T, τ_x, τ_y exact; about half the yaw kept. | computed | numeric (α = 0.507, asserted 0.45–0.55) |
| 34a | Plain words: the drone still goes where it is steered (thrust direction kept); only the heading turns more slowly. | lesson L5 (yaw does not change the thrust direction); Lee et al. §II | as row 32 |
| 35 | Quick check / order: 1 clip T, 2 full command if it fits, 3 scale yaw, 4 scale roll and pitch together. | lesson L5 | text |
| 36 | Key: yaw gives way first, roll and pitch together only when needed. | lesson L5 | text |
| 37 | Recap (key): the five takeaways; "much faster, ten times in the book's example"; caption "inner much faster". | as rows 4–10, 11–18, 19–26, 27–29, 30–36 | as above |

## Computed on screen (no citation needed)

- Rate noise: θ = 5° sin(πt), white noise σ = 0.05° (seed 3), Δt = 0.005 s, 2 s:
  differenced rate noise √2 σ/Δt = 14.1°/s (sample 14.6°/s), true peak 5π = 15.7°/s
  (shown 16); all |rate| < 60°/s (plot range).
- Bode sketch: |T_in| = ω_i/√(ω² + ω_i²), ω_i = 40; |L_out| = (k/ω)|T_in|, k = 4;
  crossover 3.98 rad/s (bisection, asserted).
- Step responses θ'' = ω_i(k(1 − θ) − θ'), k = 4, ω_i = 40, 8, 4, RK4 dt = 1 ms, 3 s:
  overshoot 0, 4.3 %, 16.3 % (asserted; not shown).
- Lee et al. ratio 0.315/0.008004 = 39.4 (shown 39).
- Allocation: mixer built from the lesson model (not shown); full command → motors
  (5.36, 6.77, 3.08, 2.80) N, without yaw (3.79, 5.21, 4.64, 4.36) N; α = 0.507; result
  max = 6.0 N; achieved T, τ_x, τ_y exact, τ_z = 0.051 N m (about half; asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| nested loops "current / velocity / position" | FBS p. 1-17, Fig. 1.13 |
| L4 recap: `−k_p δq_v − k_d ω`, `sign(δq_4)`, `|τ_i| ≤ τ_max`, "rate limit?" | M&C p. 290, Eq. (7.7); p. 291, Eq. (7.12); lesson L4 |
| block diagram θ_ref, k_att, ω_cmd, k_p + k_i/s, τ, 1/(Js), ω, 1/s, θ, gyro, attitude estimate | lesson L5 (one-axis diagram; motor lag omitted on screen) |
| `σ_θ = 0.05°, 200 Hz → σ_ω ≈ 14°/s`, true peak 16°/s | computed |
| "≈ 1" block in place of the inner loop | FBS p. 1-17 (inner loop follows its setpoint) |
| `T_in = L_in/(1 + L_in)` | FBS p. 12-3, Eq. (12.2) |
| `|L_in| ≫ 1: T_in ≈ 1` | FBS p. 12-4; p. 12-13, Fig. 12.8 |
| `L_out ≈ k/s: ω_c = k`; `k = 4, ω_i = 40: ω_c = 3.98` | lesson L5; computed |
| `T_in ≈ ω_i/(s + ω_i)`; legend `ω_i = 10k, 2k, k` | lesson L5 (model); computed curves |
| "book example: inner loop 10 × outer bandwidth" | FBS p. 12-28 (Example 12.9) |
| mixer box `T_1..T_4 → T, τ_x, τ_y, τ_z` | Lee et al. p. 2, Eq. (1) (structure only) |
| `motors at (±d, ±d)`, `d = l/√2`, spins | lesson L5 table |
| `τ_i = r_i × (0, 0, −T_i)` | lesson L5; Lee et al. p. 2 (thrust along −b3) |
| `|τ_z,i| = k_yaw T_i`; generic rotor (neutral grey/white, not a layout spin colour) with one two-headed arc "drag torque" (axis only, no direction: the sign is D7; SRC-V07-04) | lesson L5; Lee et al. p. 2 (τ_i = ±c_τf f_i); Demirbilek p. 2 |
| "thrust ∝ speed², drag torque ∝ speed²" | Demirbilek p. 1 |
| "Lee et al.: a plus-layout quadrotor, drawn to scale", `arm l = 0.315 m`, `k_yaw = 8 mm`, `l/k_yaw = 0.315/0.008 ≈ 39` | Lee et al. p. 7; p. 2, Eq. (1) ("+" layout); computed |
| `t_max = 6 N`, `t_min = 0.3 N`, `T = 18 N, |τ_z| = 0.10 N m`, `τ_x = 0.15, τ_y = −0.10 N m`; bars sorted by size | lesson L5 notebook values |
| `τ_z → α τ_z, α ∈ [0, 1]`; allocation steps 1–4 | lesson L5 |

## Lesson text versus sources

Checked `lessons/m07/L5_cascade_allocation.md` against the pages above. Remarks:

- The lesson cites FBS §1.5, pp. 1-16–1-17 for disturbance rejection in the inner loop
  "before they reach the outer variable". FBS says only that the velocity loop can be
  designed so that friction and other disturbances are reduced; the lecture does not make
  the disturbance claim.
- PX4 claims (Controller Diagrams, Airframes Reference, MC_YAW_WEIGHT, Airmode) could not be
  checked: docs.px4.io is not an allowed host. The lecture leaves PX4 out.
- Lee et al. use a "+" layout (d = rotor distance, c_τf); the lesson's X layout has
  d = l/√2. The lecture's ratio l/k_yaw is quoted for Lee's "+" vehicle only (arm l = Lee's d).
  The lesson text ("Lee et al. (§VII) give k_yaw … with d = 0.315 m") still uses d for Lee's arm
  next to the X-layout d = l/√2: owner to decide (lesson not changed here).

## Changes after the independent claim check (verification v1)

- #11: "a clean rate" → "a rate without that boost".
- #25, #26, #51: FBS factor ten presented as one design example ("In one design example…",
  "The book's example uses a factor of ten", "much faster, ten times in the book's example");
  screen "book example:", recap caption "inner much faster".
- #31: reaction-torque claim dropped; "Each rotor makes a drag torque about its axis"; one
  arrow "drag torque"; cite Demirbilek §II, p. 2 added (pp. 1–2 for #32).
- #34: "That is why two rotors spin each way."
- #39: "The same change in one motor's thrust gives about thirty nine times less yaw torque
  than roll torque."
- #40: "In the workspace model, each motor only pushes…".
- #41/#44 (spoiler): only |τ_z| shown; bars sorted by size ("motor thrusts, sorted"); the sorted
  order is asserted not to change while yaw is scaled.
- Layout: FBS box and D8 caption moved off the "t, 3 s" line; ⊙ and T₁ moved clear of rotor 1's
  spin arc, lever ends at the rotor rim; |L_out| ends at ω = 100 (above the axis); the answered
  quick-check question fades with the answer; recap bottom-row captions widened.

## Narration changes for the voice (Phonon, Preston)

- "Why two loops?" (heard "Y") → "Why use two loops?"; "differenced rate" (heard
  "difference") → "the rate from those differences".
- "T in", "L in" (heard "tn", "ln") → "the closed loop … the loop gain, over one plus the
  loop gain"; "k over s" (lone "s" heard "ses") → "the gain k times an integrator".
- "r cross the thrust" (heard "across") → "the arm vector crossed with the thrust";
  "expand the cross product" → "expand this product".
- "One linear map" (heard "math") → "One linear mapping links them".
- "t min and t max" (heard "maxx") → "a minimum and a maximum thrust".
- "Thrust, roll and pitch come out…" (heard "For us") → "The thrust, the roll and the
  pitch…"; "x points forward" at sentence start (heard "dot x") → "The x axis points forward".
- Clips starting with one-word sentences ("Yaw.", "No.") reworded ("The answer is yaw.",
  "Give up the yaw first.", "There is no yaw torque.").
- Clips with short detached sounds (hiccups) reworded at the flagged place.
- "Lee and co-authors" (heard "ly") → "A paper by Lee and colleagues".
- Listen check (faster-whisper small.en on every clip cut from the final render): all 52
  clips heard as written (numbers as digits). The whole-file audit hears "quadrotor" as
  "quadruder", "thrust" as "frust"/"thrusts", "yaw" as "ja" and "its" as "it's" once each;
  the per-clip check hears all of them correctly (recogniser ambiguities).
- A plain-words block in chapter 4 was dropped (it left a 1.3 s gap before the key).

## Left out (no source read, or a spoiler)

- PX4 practice and Airmode (host not reachable); the collective-thrust shift (lesson
  project) is not discussed.
- Motor/ESC lag and the PI zero placement of the notebook tuning (named only as the
  notebook's `tune_cascade`).
- The closed outer loop, its damping ratio (D8), the mixer matrix and its inverse (D7),
  the yaw sign in FRD.
