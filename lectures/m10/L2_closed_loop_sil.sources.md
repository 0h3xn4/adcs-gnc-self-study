# m10.L2 — Closed-loop software-in-the-loop: claims table

Lecture source: `lectures/m10/L2_closed_loop_sil.py` (six ideas, each ending in a
quick check, a prediction pause or a key sentence; recap as a picture montage;
layout, helpers and colours from the approved M01 lectures and M06 L2).

Keys and open sources (downloaded in this session to `$S/open/`):

- **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
  Determination and Control*, Springer 2014. Printed page numbers.
- **FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., electronic
  edition v3.1.5 (fbs-public_24Jul2020.pdf from www.cds.caltech.edu, in
  `$S/open/fbs/`). Printed page numbers (chapter-page, e.g. 15-24).
- **Martin & Sarras 2016** = P. Martin, I. Sarras, *A semi-global model-based
  state observer for the quadrotor using only inertial measurements*,
  arXiv:1510.03249v2 (in `$S/open/martin2016/`; printed page = PDF page).
- **Gundy-Burlet 2013** = K. Gundy-Burlet, *Validation and Verification of LADEE
  Models and Software*, AIAA 2013, NTRS 20130011682 (in `$S/open/ladee/`; page
  numbers as printed at the page foot).
- **NPO-30689** = M. Shahabuddin, W. Reinholtz (JPL), *Simulation Testing of
  Embedded Flight Software*, NASA Tech Briefs, NTRS 20110016745 (one page, in
  `$S/open/npo30689/`).

"Page image" means that I read the passage or equation from a rendered image of
the page, not from the text layer. Page images read in this session: M&C pp. 27,
55, 79, 184, 251, 289, 291; FBS pp. 12-28, 15-19, 15-24; Martin & Sarras p. 2.
Text layer read: FBS pp. 11-4, 12-27, 12-28, 15-17 to 15-19, 15-23, 15-24;
Martin & Sarras pp. 1–2; Gundy-Burlet 2013 pp. 1, 4–5; NPO-30689 (whole page and
NTRS abstract).

**Conventions (lesson m10 L1/L2, kept exactly).** N = NED (z down), B = FRD,
gravity +g e3, altitude h = −z, thrust along −z_B (F_B = [0, 0, −T]), q = q_BN
scalar last, A(q) = A_BN passive (M&C), δq = q ⊗ q_cmd⁻¹ (M&C Eq. 7.2 with
q_c → q_cmd), f = a − g. M&C name the first angle of the 3-2-1 sequence φ
(Eq. 2.164); the course calls the heading ψ (as `sources/m10.md` notes).
Martin & Sarras use body axes with η = third column of the Earth-to-body
rotation matrix and a_z = −T/m, the same z-down body convention as FRD.
Martin & Sarras say "specific acceleration"; the lesson and the lecture say
"specific force" (same quantity: all external forces except gravity, per unit
mass). No lesson-versus-source discrepancy found.

**Examiner rule.** Not shown or spoken: the steady-state error of the PD
altitude loop with a wrong mass (D3, drill g_mass_error), the steady-state tilt
error under a gyro bias (D4, drill g_cf_bias), any conversion of k into a time
constant (drill g_cf_time_constant; the decay is drawn against the step number
only), PD gain design (g_pd_gains), the tilt or thrust for level acceleration
(L1 drill g_tilt_for_accel; the example also climbs and is computed from
F = m(a_cmd − g e3) only), any mixer entry (D1), the exact heading construction
the lesson asks for (only the lesson's own warning about y_B = z_B × x_c is
repeated), the "Check yourself" questions as asked in the lesson, the notebook
question about the pitch estimate while accelerating, and how the grader runs
its scenarios. The filter trade-off is shown as two unlabelled simulated curves
(no bias, gain or error value on screen). The −T/m reading is stated as the
lesson's Read section states it.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | LADEE (NASA) was to measure the lunar dust environment; its flight software was developed as models and tested in stages: workstation simulation (models only), processor-in-the-loop on flight-like processors, hardware-in-the-loop with flight-avionics engineering development units. | Gundy-Burlet 2013, abstract, p. 1; §V, pp. 4–5 | text |
| 2 | Recap of L1: N = NED, B = FRD; rotors push along −z_B; the mixer maps four rotor thrusts to T and three torques (course model); Newton's law in an inertial frame. | lesson m10 L1 (course model); M&C §3.3.1, p. 79 | text; page image (p. 79) |
| 3 | SIL: flight software runs on a workstation, not its target CPU, in a closed loop with simulation software; target-CPU testing needs an expensive test bed and has few real-time debugging tools. | NPO-30689 (NASA Tech Briefs, JPL) | text (one page + NTRS abstract) |
| 4 | Cascade: one actuator, several sensors; the primary (outer) controller sets the reference of the secondary (inner) one. A quadrotor has four inputs, six degrees of freedom, moves sideways only by tilting (lesson L1/L2 model). | FBS §15.4, p. 15-18 | text |
| 5 | The inner loops must be faster so that the outer loop can treat them as ideal; FBS Example 12.9 (vectored thrust aircraft) chooses an inner bandwidth of 10 rad/s, 10 times that of the outer loop. | FBS Example 12.9, pp. 12-27–12-28 | text + page image (p. 12-28) |
| 6 | Design is done loop by loop starting with the inner loop; integral action makes the steady-state error zero if a steady state exists (example: wrong mass, lesson; D3 named). | FBS §15.4, p. 15-19; §11.1, p. 11-4 | text + page image (p. 15-19); text (p. 11-4) |
| 7 | Key: inner loops fast, outer loops slow; tune from the inside out. | FBS §15.4, p. 15-19; Ex. 12.9, p. 12-28 | as rows 5–6 |
| 8 | The rotors push only along −z_B; Newton's law in N (treated as inertial) gives the needed force F = m a_cmd − m g e3. | M&C §3.3.1, p. 79 (F_I = M v̇); course frames (lesson m10 L1) | page image; numeric |
| 9 | Heading free, set by the yaw angle as in 3-2-1 Euler angles; the body axes are the rows of A_BN; the simple construction y_B = z_B × x_c is slightly off ψ when tilted (lesson warning; the exact construction is left to the learner). | M&C §2.9.6, p. 55, Eq. (2.164) (yaw about the axis closest to gravity); §2.4, p. 27 (rows and columns of a DCM are the basis vectors of one frame in the other) | page images |
| 10 | Attitude loop: error quaternion δq = q ⊗ q_cmd⁻¹; a proportional law gives a rate command; the sign choice (sign(δq4)) gives the shorter path. | M&C §7.2, p. 289, Eq. (7.2); p. 291, Eq. (7.12) and text | page images |
| 11 | Key: one force vector sets thrust and tilt; only the heading is free. | M&C §3.3.1, p. 79 (with the course model) | page image; numeric |
| 12 | An accelerometer measures specific force: all external forces except gravity, per unit mass; f = a − g follows from Newton's law with the external force split into gravity and the rest. | Martin & Sarras 2016, §II, p. 2; M&C §3.3.1, p. 79 | page images |
| 13 | On a table (a = 0) the reading is −g along the down axis, [0, 0, −g] in FRD; in free fall (a = g) it is zero. | from row 12 (computed) | numeric |
| 14 | Control laws relying only on inertial sensors usually assume the accelerometer measures gravity in body coordinates; this is a rather poor dynamic approximation (Martin & Sarras citing their ref. [1]; §II: "rather crude approximation"). | Martin & Sarras 2016, §I, p. 1 (and §II, p. 2) | text; page image (p. 2) |
| 15 | With thrust as the only non-gravitational force (drag terms −cu, −cv set to zero), the reading is (0, 0, −T/m) in body axes, at any tilt; example −11.22 m/s². | Martin & Sarras 2016, §II, p. 2 (a_x, a_y, a_z) = (−cu, −cv, −T/m) | page image; numeric |
| 16 | Key: no tilt information; it points up only on average (a vehicle holding position has zero mean acceleration: lesson reasoning); real rotors add small drag forces (rotor drag "rather small" but dominant in the accelerometer), ignored here. | Martin & Sarras 2016, §I, p. 1; §II, p. 2 | text; page image |
| 17 | Complementary filter, step 1: propagate the estimate with the gyro over one step (exact constant-rate quaternion step, M&C Eqs. 6.60–6.61). Complementary filtering fuses sensors. | M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61); FBS §15.4, p. 15-23 | page image (p. 251); text |
| 18 | Step 2 (course algorithm, gnc.h, lesson): if ‖f‖ ≈ g, compare measured down −f/‖f‖ with predicted down = third column of A(q), rotate a fraction k toward it. Third column of A_BN = n3 (down) in B. | M&C §2.4, p. 27; course algorithm (lesson m10 L2) | page image |
| 19 | The drifting sensor goes through a high-pass, the zero-mean-noise sensor through a low-pass; G1 + G2 = 1 explains the name. | FBS §15.4, pp. 15-23–15-24, Eq. (15.9) | text + page image (p. 15-24) |
| 20 | Key: yaw gets no correction: one unit vector carries only two independent pieces of attitude information; a rotation about it is not determined. Yaw drifts with the gyro bias (lesson). | M&C §5.1, p. 184 | page image |
| 21 | Recap (key, one block): rows 3, 7, 11, 15/16, 19 and the requirement check (computed). | NPO-30689; FBS pp. 15-19, 12-28, 15-24; M&C p. 79; Martin & Sarras 2016, p. 2 | as above |

Notes: the mission is written "Ladee" in the narration so that the voice says it
as a word (all-capital words are spelled letter by letter); the screen shows
"LADEE (NASA)". The intro recap uses the previous lesson in course order,
M10 L1 (lesson Markdown). The lecture says "the Feedback Systems book" instead
of the authors' names (pronunciation).

Uncited blocks: course map, goals, agenda; the two-worlds picture and the rules
"sensors only, nominal parameters, keep the worlds apart" (course rules from the
lesson's Read section, given as instructions); the chain of loops (the course
architecture); the quick checks and predictions; the computed simulations; the
three requirements (course requirements R-HOVER, R-STEP, R-EST from the lesson);
the notebook pointer.

## Computed on screen (no citation needed)

- Example command: m = 1.2 kg, a_cmd = (3, 0, −1) m/s² (NED: 3 north, 1 up),
  g = 9.81: F = m(a_cmd − g e3) = (3.60, 0.00, −12.97) N, T = ‖F‖ = 13.46 N,
  z_B = −F/T = (−0.27, 0.00, 0.96), tilt 15.5°, nose down (asserted). Force
  triangle m a_cmd + (−m g e3) = F (asserted).
- Accelerometer: table (0, 0, −9.81), free fall (0, 0, 0), flying example
  (0, 0, −T/m) = (0, 0, −11.22) m/s²; checked as A_BN(a_N − g_N) with the
  example attitude, and −f/‖f‖ = (0, 0, 1) ("level") (asserted).
- Cascade: outer PD on a double integrator (fixed generic gains), inner loop as
  a first-order lag with τ = 0.1 s (10× faster) and τ = 1 s (as slow as the
  outer loop): overshoot 5 % and 39 % (asserted).
- Decay (1 − k)^n for k = 0.05 and k = 0.01, n = 0…150 (against n only).
- Complementary filter on one axis, level and still, gyro bias and noisy
  accelerometer, k small and k large: the small-k estimate is smooth but offset,
  the large-k estimate is centred but noisy (asserted ratios; no values shown).
- Bode magnitudes of 1/(s + 1) and s/(s + 1); 1/(jω + 1) + jω/(jω + 1) = 1
  (asserted).
- Example step (second-order response, ζ = 0.45, ω_n = 1.1 rad/s; not a SIL):
  overshoot 0.21 m ≤ 0.25 m, peak at 3.2 s, so the error after 3 s is 0.21 m >
  0.15 m: fails R-STEP (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L1 recap: n1, n3 (down), g e3; −z_B thrust; [T L M N]ᵀ = B f | lesson m10 L1 (course model) |
| `m a = F + m g e3`, `F = m(a_cmd − g e3)` | M&C p. 79 (F_I = M v̇) with the course NED gravity +g e3 |
| `T = ‖F‖`, `z_B = −F/T` | course model (thrust along −z_B), numbers computed |
| ψ, rows of A_BN, `y_B = z_B × x_c` (lesson's warning) | M&C p. 55 (yaw), p. 27 (rows) |
| `δq = q ⊗ q_cmd⁻¹` | M&C p. 289, Eq. (7.2) |
| `f = a − g` | Martin & Sarras p. 2 (definition) with M&C p. 79 |
| f_B vectors (0, 0, −9.81), (0, 0, 0), (0, 0, −11.22) | Martin & Sarras p. 2, (−cu, −cv, −T/m) with c = 0; computed |
| `−f/‖f‖`, "third column of A(q)" | M&C p. 27 |
| `1/(s+1) + s/(s+1) = 1`, low pass / high pass | FBS p. 15-24, Eq. (15.9) |
| `e_n = (1 − k)^n e_0` | lesson m10 L2 (stated there); computed |
| "10× the bandwidth" | FBS p. 12-28 |
| R-HOVER, R-STEP, R-EST values | lesson m10 L2, "Sensors and requirements" |

## Changes after the independent claim check

Verifier report: `lectures/m10/L2_closed_loop_sil.verification.md`.

| verifier item | change |
|---|---|
| #34 WRONG (screen "rotate a fraction k toward f") | Screen now "rotate a fraction k toward −f/\|f\|" (the measured down); the narration ("toward the measurement") already matched. |
| #6 UNSUPPORTED ("few debugging tools") | Narration: "…and has few tools for debugging in real time." Screen: "target test bed: expensive, few real-time debug tools" (NPO-30689 wording). |
| #31 UNSUPPORTED ("always", unqualified) | Narration: "Along the body's z axis. In an ideal drone, the only force except gravity is the thrust. …" (Martin & Sarras p. 2 add the drag terms −cu, −cv). |
| #39 UNSUPPORTED (R-EST without its condition) | Narration: "…And in hover, the attitude estimate stays within two degrees of the truth." |
| Layout 396–420 s (k = 0.05 curve on the x axis) | Both decay curves are drawn on a y range from −0.12, so zero lies above the axis. |
| Layout 109–117 s (peek arrow tip on the rotor) | The arrow now points at m_true with a 0.2 gap; the cross sits on the wall. |
| Layout 45–58 s (goal second lines lost their indent) | Second lines shifted right by 0.55. |
| Layout 359–368 s (estimate ray unlabelled) | Label "predicted down" appears with the ray; it is highlighted when the third column of A(q) is named. |
| 30.8–33 s (heading alone for 2 s) | The first L1 picture fades in with the heading at the block start. |
