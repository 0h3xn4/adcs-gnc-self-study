# Verification v1: m10.L2 "Closed-loop software-in-the-loop"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m10/L2_closed_loop_sil.py (45 `say` blocks; 21 cited, 24 uncited). Render checked: lectures_v4/m10/L2.mp4 (511.4 s), its .json is newer than the .py and its narration matches the .py text.
Claims table lectures/m10/L2_closed_loop_sil.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 27, 55, 79, 184, 251, 289, 291. Open sources read (text layer, layout checked): FBS pp. 11-4, 12-27, 12-28, 15-18, 15-19, 15-23, 15-24 (Eq. 15.9 read from the page with its layout); Martin & Sarras 2016 pp. 1–2 (§I, §II, accelerometer model (a_x, a_y, a_z) = (−cu, −cv, −T/m) and the "crude approximation"); Gundy-Burlet 2013 abstract, §I p. 1, §V pp. 4–5; NPO-30689 (whole item, NASA Tech Briefs Feb. 2004, p. 5).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m10L2/chk.py, own code: F = m(a_cmd − g e3), T, z_B, tilt, x_B (nose), f_B = A_BN(a − g) with A_BN built from the body axes, table / free-fall readings, −f/‖f‖ and column 3 of A; the y_B = z_B × x_c heading offset for one tilted example; the cascade as the transfer function kp/(τs³ + s² + kd s + kp) with scipy step; (1 − k)^n; the second-order step (overshoot, peak time, worst deviation for t ≥ 3 s); 1/(s+1) + s/(s+1) = 1; an own one-axis complementary-filter run with another seed).
Conventions: the lecture uses the lesson's (lessons/m10/L2_closed_loop_sil.md and L1): N = NED, B = FRD, gravity +g e3, thrust along −z_B, A(q) = A_BN passive, δq = q ⊗ q_cmd⁻¹ (M&C Eq. 7.2 with q_c → q_cmd), f = a − g, predicted down = third column of A(q). Heading called ψ (M&C Eq. 2.164 calls the first 3-2-1 angle φ; sources/m10.md records this). No lesson-versus-book discrepancy found.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module ten, lesson two. NASA built the Ladee spacecraft" | CONFIRMED | Gundy-Burlet 2013 abstract: LADEE will measure the density, composition and variability of the "lunar dust environment"; flight software developed as models; §V p. 4–5: Workstation Simulation (Simulink models only, early), PIL on inexpensive "flight-like" processors, HIL with flight avionics Engineering Development Units (highest fidelity). Chips "workstation → flight-like CPU → avionics units" match | none (optional: "NASA's Ladee mission"; the paper does not say who built the spacecraft) |
| 2 | "You are in Module ten, lesson two. Lesson one gave you the plant" | OK-uncited | course map; lesson: rate loop "moves to C in Lesson 3" | none |
| 3 | "First, a short look back. N points north, east and down" | CONFIRMED | lesson m10 L1: N = NED, B = FRD, rotors push along −z_B, mixer [T L M N]ᵀ = B f; M&C p. 79 F_I = M v̇ in an inertial frame. Thumbnails match | none |
| 4 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives 1–3 | none |
| 5 | "Here is the plan. Six ideas, then a recap" | OK-uncited | agenda: 6 chapters + Recap | none |
| 6 | "In software in the loop, your flight software runs on a workstation" | UNSUPPORTED (sentence 3 scope) | NPO-30689: VRT runs embedded flight software on a workstation, with closed-loop simulation software, instead of in its target CPU: CONFIRMED. The listed disadvantages of the target CPU are an expensive test bed, testers taking turns, and "the lack of software tools for debugging in a real-time environment". The narration and the screen ("few debug tools") drop the real-time qualifier | Narration: "Testing on the target needs an expensive test bed, and has few tools for debugging in real time." Screen: "target test bed: expensive, few real-time debug tools" |
| 7 | "Picture two worlds, with a wall between them" | OK-uncited | course rule, lesson Read "Software-in-the-loop" | none |
| 8 | "The flight software also uses the nominal vehicle parameters" | OK-uncited | lesson Read | none |
| 9 | "Time for a quick check. Which side of the wall may read the true state?" | OK-uncited | question | none |
| 10 | "Only the plant, and the sensor models that sample it" | OK-uncited | lesson Read ("If the controller reads the true mass, your SIL proves nothing") | none |
| 11 | "The flight software sees sensors, never the truth" (key) | OK-uncited | lesson Read | none |
| 12 | "Your quadrotor has four inputs, but six degrees of freedom" | CONFIRMED | FBS §15.4 p. 15-18: cascade = one actuator, two or more sensors; the primary controller manipulates the reference of the secondary one ("each loop commands the one inside it"). Four inputs / six DOF / sideways by tilting: lesson (course model) | none |
| 13 | "Position gives an acceleration command" | OK-uncited | lesson cascade diagram; chips and signal labels (a_cmd; T, q_cmd; ω_cmd; τ; f) match it | none |
| 14 | "The inner loops must be faster" | CONFIRMED | FBS Ex. 12.9 pp. 12-27–12-28: inner (roll) loop assumed fast relative to the outer bandwidth, outer design assumes inner control "perfect"; inner bandwidth "10 rad/s (10 times that of the outer loop)" | none |
| 15 | "Before I show it. What happens if the inner loop is as slow as the outer one?" | OK-uncited | question | none |
| 16 | "Let's simulate a simple case" | OK-uncited | computed: outer PD kp = 1, kd = 1.4 (ω_n = 1 rad/s) with inner lag τ = 0.1 s / 1 s: overshoot 4.7 % / 39.0 % → screen "5 %", "39 %" correct; gains not shown | none |
| 17 | "Design and tune loop by loop, from the inside out" | CONFIRMED | FBS p. 15-19 "Design is done loop by loop starting with the inner loop"; p. 15-18 "designed, commissioned, and tuned loop by loop"; FBS §11.1 p. 11-4: integral action gives zero error "if a steady state exists". D3 named only | none |
| 18 | "Inner loops fast, outer loops slow. Tune from the inside out" (key) | CONFIRMED | as #14, #17 | none |
| 19 | "The position loop asks for an acceleration" | CONFIRMED | M&C p. 79 (image): F_I = M v̇ in an inertial frame; lesson: F = m(a_cmd − g e3), thrust along −z_B. Screen m a = F + m g e3 (F = non-gravity force), F = m(a_cmd − g e3) correct | none (optional: "Newton's law in N, treated as inertial," as lesson L1 says) |
| 20 | "Let's compute one. The drone has a mass of one point two kilograms" | OK-uncited | computed: F = (3.600, 0.000, −12.972) N → (3.60, 0.00, −12.97); a_cmd (3.0, 0.0, −1.0) "3 north, 1 up (z = −1)"; force triangle m a_cmd + (−m g e3) = F | none |
| 21 | "One vector now fixes two things" | OK-uncited | computed: T = 13.462 → 13.46 N; z_B = (−0.267, 0, 0.964) → (−0.27, 0.00, 0.96); tilt 15.51° → 15.5° | none |
| 22 | "The heading is still free. You set it with the yaw angle" | CONFIRMED | M&C p. 55 (image): yaw about the body axis closest to local gravity, 3-2-1 sequence Eq. (2.164); p. 27 (image): rows and columns of a DCM are the basis vectors of one frame in the other. Trap = lesson warning; checked numerically: z_B tilted, ψ = 30° → y_B = z_B × x_c gives heading 29.43°. Exact construction not shown | none |
| 23 | "The attitude loop compares the estimate with this command" | CONFIRMED | M&C p. 289 (image) Eq. (7.2) δq = q ⊗ q_c⁻¹; p. 291 (image): Eq. (7.7) does not guarantee the shortest path, Eq. (7.12) with sign(δq4) does. "Rate command" output = lesson cascade | none |
| 24 | "Time for a quick check. The drone faces north and must speed up northward" | OK-uncited | question | none |
| 25 | "Down. The thrust must lean forward" | OK-uncited | computed: x_B = (0.964, 0, 0.267): nose points north and down; z_B leans back (south) | none |
| 26 | "One force vector sets the thrust and the tilt" (key) | CONFIRMED | as #19, #21 | none |
| 27 | "An accelerometer measures specific force" | CONFIRMED | Martin & Sarras §II p. 2: the accelerometer measures the "specific acceleration vector (i.e. all the external forces except gravity)"; f = a − g from M&C p. 79 with the force split into gravity and the rest | none |
| 28 | "On a table, a is zero" | CONFIRMED | from #27 (computed): f = −g e3 = (0, 0, −9.81) in FRD level; free fall a = g → 0. Arrow up on the table = −9.81 along down: consistent | none |
| 29 | "Many control laws that use only inertial sensors assume something simple" | CONFIRMED | Martin & Sarras §I p. 1: in control laws relying solely on inertial sensors it is "usually assumed" the accelerometer measures gravity in body coordinates; "rather poor dynamic approximation" (citing their ref. [1]); §II p. 2: the crude approximation (g sθ, −g sφ cθ, −g cφ cθ) points up and contains the tilt | none |
| 30 | "Before I show it. Your drone tilts and speeds up toward the north" | OK-uncited | question | none |
| 31 | "Along the body's z axis, always. The only force except gravity is the thrust" | UNSUPPORTED ("always", unqualified) | Martin & Sarras §II p. 2: (a_x, a_y, a_z) = (−cu, −cv, −T/m); the rotor-drag terms are "rather small" but "dominant in the accelerometer measurements" (§I and §II). (0, 0, −T/m) "at any tilt" holds only for the ideal model c = 0 (the lesson says "an ideal quadrotor"); the narration states it as a fact and only #32 adds the drag caveat. Number: T/m = 11.219 → −11.22 correct | "In an ideal drone, the only force except gravity is the thrust. So the reading is zero, zero, minus T over m, at any tilt." (first sentence: "Along the body's z axis.") |
| 32 | "So the reading carries no tilt information" (key) | CONFIRMED | follows from #31 in the ideal model; drag "rather small" (Martin & Sarras p. 1–2) and ignored, stated; "points up only on average" = lesson reasoning | none |
| 33 | "So how do you estimate the attitude? With a complementary filter" | CONFIRMED | M&C p. 251 (image) Eqs. (6.60)–(6.61): quaternion propagated with the rate over Δt; FBS p. 15-23: complementary filtering fuses sensors | none |
| 34 | "Then, if the size of f is close to g, compare two down directions" | WRONG (screen label) | Narration correct: M&C p. 27 (column 3 of A_BN = n3 in B); lesson algorithm; computed −f/‖f‖ = (0, 0, 1) and column 3 = (0.27, 0, 0.96) in the example. But the screen says "rotate a fraction k toward f": f points up, the measurement is −f/‖f‖ (down); the label equates unlike vectors | Screen: "rotate a fraction k toward −f/|f|" (or "…toward the measured down") |
| 35 | "Why the name? The integrated gyro drifts" | CONFIRMED | FBS pp. 15-23–15-24 Eq. (15.9): y_f = 1/(s+1) y1 + s/(s+1) y2, w1 zero mean, w2 may drift, G1 + G2 = 1 "explains the name". Gyro ↔ drifting sensor, accelerometer ↔ zero-mean sensor = lesson. Screen equation and curves correct (sum verified) | none |
| 36 | "Let's compute how fast a tilt error dies" | OK-uncited | lesson (1 − k)^n; computed n = 100: 0.0059 (k = 0.05) and 0.37 (k = 0.01); against step n only (no time constant: g_cf_time_constant safe) | none |
| 37 | "Here is the trade off, simulated in hover" | OK-uncited | lesson Read; own run (other seed): k = 0.004 mean 0.99°, sd 0.05°; k = 0.1 mean 0.04°, sd 0.47°: captions "smooth, but the gyro bias leaks in" / "bias held, but noisy" correct; no values on screen | none |
| 38 | "The yaw gets no correction at all" (key) | CONFIRMED | M&C p. 184 (image): a unit vector carries only two independent pieces of attitude information; with parallel vectors the attitude is determined only up to a rotation about them. Yaw drift and "short hover" = lesson | none |
| 39 | "A SIL run is useful only against requirements. Here are three" | UNSUPPORTED (R-EST spoken without its condition) | lesson "Sensors and requirements": R-HOVER, R-STEP correct; R-EST is "within 2 deg of the truth in hover", and the screen says "in hover", but the narration says it generally | "…And in hover, the attitude estimate stays within two degrees of the truth." |
| 40 | "Time for a quick check. Here is one example step" | OK-uncited | question | none |
| 41 | "No. The overshoot is fine, at zero point two one meters" | OK-uncited | computed: overshoot 0.2053 → 0.21 m ≤ 0.25; peak at 3.198 s → 3.2 s; worst deviation for t ≥ 3 s = 0.21 > 0.15 → fails R-STEP | none |
| 42 | "A requirement turns a plot into a pass or a fail" (key) | OK-uncited | summary | none |
| 43 | "Here are the six ideas again, one picture each" | OK-uncited | 6 thumbnails | none |
| 44 | "Flight software sees sensors, never the truth" (recap, key) | CONFIRMED | repeats #11, #18, #26, #32, #35, #42; thumbnails match their captions | none (optional: "…of an ideal flying quadrotor…", same scope as #31) |
| 45 | "Next, open the lesson notebook" | OK-uncited | lesson Do it: 8 functions, `gnclab check m10.L2`, D3 and D4 | none |

## Counts (45 blocks)

- CONFIRMED: 18 (1, 3, 12, 14, 17, 18, 19, 22, 23, 26, 27, 28, 29, 32, 33, 35, 38, 44)
- WRONG: 1 (#34 screen "rotate a fraction k toward f")
- UNSUPPORTED: 3 (#6 "few debugging tools" without "real-time"; #31 "always" / "only force" without "ideal"; #39 R-EST without "in hover")
- OK-uncited: 23 (2, 4, 5, 7, 8, 9, 10, 11, 13, 15, 16, 20, 21, 24, 25, 30, 36, 37, 40, 41, 42, 43, 45)

Total 18 + 1 + 3 + 23 = 45.

## On-screen formulas and numbers

All correct apart from #34's label: F = m(a_cmd − g e3), m a = F + m g e3; m = 1.2 kg, a_cmd = (3.0, 0.0, −1.0); F = (3.60, 0.00, −12.97) N; T = 13.46 N; z_B = −F/T = (−0.27, 0.00, 0.96); 15.5°; nose down; δq = q ⊗ q_cmd⁻¹ (Eq. 7.2); y_B = z_B × x_c "slightly off ψ" (verified, 29.43° vs 30° in one example); f = a − g; f_B = (0, 0, −9.81), (0, 0, 0), (0, 0, −11.22); −f/‖f‖ and column 3 of A(q); 1/(s+1) + s/(s+1) = 1 (Eq. 15.9); e_n = (1 − k)^n e_0 with k = 0.05 / 0.01; overshoot 5 % / 39 %; "10× the bandwidth" (p. 12-28); R-HOVER / R-STEP / R-EST = lesson; overshoot 0.21 m, peak 3.2 s, 0.21 > 0.15 m. No "−0" entries. No unit on the −11.22 vector (optional: add m/s²).

## Examiner rule (drills g_pd_gains, g_mass_error, g_cf_time_constant, g_cf_bias, g_specific_force; derivations D3, D4)

No spoiler found. D3 and D4 are only named. No PD gains or gain formula on screen (the cascade gains stay in the code). The decay is drawn against n only (no time constant). The filter trade-off has no bias, gain or error value (its small-k offset is the D4 quantity, but unlabelled, without a scale). The −T/m reading at any tilt (g_specific_force) is stated at the level of the lesson's Read section, which states it in the same words; the worked −11.22 follows from the chapter 3 example. The L1 tilt-for-acceleration drill is not shown (the example climbs and is computed from F only). Mixer entries and the exact heading construction are not shown. Note: #34/#37 ("false level hint", measured down = level while tilted) touch the notebook question on the pitch estimate while accelerating, but only as far as the lesson's Read section does.

## Frame review (end of each block, plus full-resolution frames at 115.9, 173.5, 344.5, 406.4, 407.6 s)

- 396–420 s (#36–#37): the k = 0.05 decay curve lies on the x axis for n ≳ 90 (curve merges with the axis line). Draw the curves from y0 + small offset or scale yr to start below 0 so the tail stays visible above the axis.
- 383 s (#34): label "rotate a fraction k toward f" (see WRONG #34).
- 109–117 s (#10–#11): the red "peek" arrow's tip touches the right rotor of the drone in the plant box, and it points at the drone, not at m_true (the narration says "reads the true mass"). Optional: end the arrow at m_true with a small gap.
- 45–58 s (#4): the continuation lines of the goals lost their indent (leading spaces dropped), so "with a mixer and an attitude filter" and "accelerometer measures" look like separate items flush with the numbers. Optional: indent with a shift, not spaces.
- 359–368 s (#33): the blue estimate ray has no label until #34. Optional.
- 432–476 s (#40–#42): no value marks on the step plot (no "1 m" target or y scale). Optional.
- Recap 480–501 s: the "F sets T and tilt" triangle thumbnail is small. Optional.
- No overlaps, clipped text or tiny text otherwise; long silences are only the 5 intended question pauses (2.7–3.9 s); recap blocks are 1.0 s apart.

## Listen check (faster-whisper small.en on clips 1, 2, 6, 9, 10, 12, 14, 23, 27, 29, 31, 33, 34, 35, 37, 38, 39, 44)

All technical terms heard correctly: "LADEE", "software in the loop", "SIL", "6 DOF", "quadrotor", "vectored thrust", "error quaternion", "specific force", "accelerometer", "inertial sensors", "complementary filter", "gyro", "high pass", "low pass", "D4". Recogniser ambiguities only: "complimentary" (#44, homophone), "gravity and body axes" (#29, "in"/"and"). No new PHONON_RESPELL entry needed.

## Claims table

21 rows = 21 cited blocks, in order. Row 3 already says "few real-time debugging tools": fix the lecture (#6), not the row. Row 15 should name the ideal (no-drag) model with #31. Add the R-EST "in hover" wording to the requirement list with #39.
