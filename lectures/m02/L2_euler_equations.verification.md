# Verification v1: m02.L2 "Euler's equations and spin stability"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m02/L2_euler_equations.py (52 `say` blocks incl. `key_after`; 36 cited, 16 uncited). Render checked: lectures_v4/m02/L2.mp4 (582.3 s, 1,539 words; JSON: 0 style warnings, 0 visual findings, 0 take warnings; the 8 long silences are the 8 intended pauses after #8, #17, #22, #24, #32, #35, #40, #47).
Claims table lectures/m02/L2_euler_equations.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 70, 78, 79, 81, 82, 83, 84, 85, 86, 87, 88, 89, 94, 95, 96, 99, 100, 102, 111, 112, 120; Mardešić et al. 2020 (arXiv:2003.13539v2) pp. 1, 2, 9.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m02L2/chk.py, own code): ω × v and dv/dt|_B (plus a finite-difference check of the vector form of Eq. 3.14 with an own A_BN about n3); H, ω × H, ω̇ for I = diag(1, 2, 3), ω = (0.3, 0, 0.4); solve vs divide-by-diagonal for the full I; ω × Iω on b3; spin-up ω3 = −h3/I3; −ω × h; the 20 s sign-error run with an own integrator of dA/dt = −[ω×]A and Euler's equations (‖H‖, T, H_N for both signs); separatrix angle from Eq. (3.90); 2T of the traced path; thin-box inertia ratio; the three box spins (spin rate, spin-axis elevation at 0–34 s and at 22 s, ω2 sign changes over 60 s); pure-spin energies for H = 1.
Conventions: the lecture uses the lesson's (M&C with J → I, L → τ): dH/dt|_N = τ about the CM (Eqs. 3.53, 3.58); transport theorem dv/dt|_N = dv/dt|_B + ω × v (Eq. 3.14 with G = B, F = N, rearranged: A_BN ẋ_N = ẋ_B + ω × x_B); I ω̇ = −ω × (I ω) + τ (Eqs. 3.80–3.81); with wheels I ω̇ = −ω × (I ω + h) − ḣ + τ, I = whole spacecraft with non-spinning wheels, h relative to the body (Problem 3.8, p. 120: J*, H*); T = ½ ωᵀ I ω (Eq. 3.75); H_N = A_BNᵀ I ω (Eq. 3.79b); I1 ≤ I2 ≤ I3 = minor, intermediate, major (lesson L1; M&C p. 87 labels J1 < J2 < J3 in the same order). Same as lessons/m02/L2_euler_equations.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson two. Hubble carries reaction wheels" | CONFIRMED | p.112: an onboard HST computer calculates the total system momentum by Eqs. (3.139)–(3.141) from gyro rates and wheel tachometer data; wheel and body momentum can change rapidly, "their vector sum only changes slowly". Spacecraft and plot are captioned "sketch" (no real-object caption) | none |
| 2 | "The computer removes the known torques from the change of the total" | CONFIRMED | p.112 Eq. (3.173): computable gyroscopic, magnetic and gravity-gradient torques subtracted from the rate of change of the computed momentum; a large value indicates a failed wheel tachometer or gyro; the test triggered a gyroless safehold mode three times in late 2002 and early 2003. Screen "safe mode: 3 times (2002–2003)", "gyro or wheel sensor failed?" correct | none |
| 3 | "Today you learn the equations behind that check" | OK-uncited | course map: m02.L1 Inertia, m02.L3 Axisymmetric torque-free motion, m07 Control (gnclab/content/m02.py, m07.py); Eq. (3.173) uses Ḣ_B + ω × H_B, i.e. this lesson's equations | none |
| 4 | "A quick look back at lesson one. H is I times omega" | CONFIRMED | p.81 Eq. (3.66); p.82 Eq. (3.70); p.83: momentum and rate parallel iff rotation about a principal axis. Order small to large = course convention (lesson L1). Thumbnails H = Iω (not parallel), principal axis (parallel), I1 ≤ I2 ≤ I3 bars match | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals; match the lesson objectives | none |
| 6 | "Here is the plan. Six ideas, then a short recap" | OK-uncited | agenda: 6 chapters + Recap | none |
| 7 | "Push a spacecraft with a torque, tau" | CONFIRMED | p.78 Eq. (3.53); p.79 Eq. (3.58) and text: holds even if the CM accelerates; holds only in a non-rotating frame. Screen labels match | none |
| 8 | "Here is the problem. The inertia is constant only in the body frame" | OK-uncited | question; p.81 (top): J constant in the body frame | none |
| 9 | "Take a vector that is fixed in space" | CONFIRMED | p.70 Eq. (3.14) with ẋ_F = 0: ẋ_B = −ω × x_B (turns backward at the same rate; numeric check). Animation: left frame and right v both turn 20°, opposite senses | none |
| 10 | "That is the transport theorem" | CONFIRMED | p.70 Eq. (3.14), converted to vector form (verified numerically). The name "transport theorem" is the lesson's; M&C call (3.14) "a fundamental equation" | none |
| 11 | "Here is an example. The body turns at zero point five" | OK-uncited | computed: ω × v = (−0.4, 0.3, 0), dv/dt|_B = (0.4, −0.3, 0) for v fixed in N; red arrow on the right panel points along (0.4, −0.3), clockwise, against the counter-clockwise ω arc: consistent | none |
| 12 | "Every rate depends on the frame you watch from" (key) | UNSUPPORTED ("Every rate") | Eq. (3.14): the two rates differ by ω × v, so they are equal for any vector along ω, and a scalar's rate does not depend on the frame. "Every rate" is stronger than the equation. Sentence 2: CONFIRMED | "The rate of a vector depends on the frame you watch from. The two rates differ by omega cross the vector." (re-check the take for the earlier hiccup) |
| 13 | "Now apply the theorem to H" | CONFIRMED | p.81 (J constant in B), Eq. (3.66); p.84 Eqs. (3.80), (3.81), "Euler's rotational equation". Screen lines τ = dH/dt|_B + ω × H, τ = Iω̇ + ω × (Iω), Iω̇ = −ω × (Iω) + τ correct | none |
| 14 | "In plain words, omega can change even with no torque" | CONFIRMED | p.84 Eq. (3.81) with L = 0; p.83 Eq. (3.74) (J invertible) and parallel iff principal axis | none |
| 15 | "Let's compute it. I is one, two, three" | OK-uncited | computed: H = (0.3, 0, 1.2), ω × H = (0, −0.24, 0), ω̇ = (0, 0.12, 0); columns (0.3, 0.0, 0.4), (0.3, 0.0, 1.2), (0.00, 0.12, 0.00) correct; 3-D arrows point the right way | none |
| 16 | "Here is a trap. If I has off-diagonal elements" | CONFIRMED | p.84 Eq. (3.81) (J⁻¹) and the paragraph after it: a computer handles a full 3 × 3 tensor; principal axes not advantageous for numerical integration. Computed: solve (0.096, 0.135, −0.051) → (0.10, 0.14, −0.05); divide (0.096, 0.12, −0.024) → (0.10, 0.12, −0.02) | none |
| 17 | "Time for a quick check. Spin exactly about a principal axis" | OK-uncited | question | none |
| 18 | "No. On a principal axis, H lies along omega" | CONFIRMED | p.83; p.85: ω × H_B = 0 requires a principal axis. Computed ω × Iω = 0 for ω = (0, 0, 0.4) | none |
| 19 | "Euler's equations. I omega dot equals" (key) | CONFIRMED | p.84 Eqs. (3.80), (3.81) | none |
| 20 | "Now add a reaction wheel. It stores momentum h" | CONFIRMED | p.120 Problem 3.8: J* = J̃ + Σ J^w (all wheel inertia), H* = Σ J^∥ ω^w w (spin relative to the body); p.100 Eq. (3.138) | none |
| 21 | "Repeat the same steps, and you get two new terms" | CONFIRMED | p.120 Problem 3.8 equation = screen equation (J* → I, H* → h, L → τ); p.102 Eq. (3.147): negative sign = Newton's third law; p.112 gyroscopic terms | none (optional: see "Optional points") |
| 22 | "The body is at rest. Then the motor spins the wheel up" | OK-uncited | question | none |
| 23 | "The body turns the other way. Internal torques cannot change" | CONFIRMED | p.78 Eq. (3.53): internal forces give no net torque; p.111: momentum-exchange torques change ω but not the system momentum. Computed ω3 = −0.6/3 = −0.2 rad/s; animation: body clockwise, wheel counter-clockwise, both keep turning | none |
| 24 | "Time for a quick check. The wheel now runs at constant speed" | OK-uncited | question | none |
| 25 | "Yes. Omega cross h is not zero" | CONFIRMED | p.120 Problem 3.8. Computed −ω × h = (0, 0.06, 0) for ω = (0.1, 0, 0), h = (0, 0, 0.6); green arrow along +b2 | none |
| 26 | "A wheel acts on the body through minus h dot" (key) | CONFIRMED | p.120 Problem 3.8 | none |
| 27 | "Now remove all torques and wheels. Two things stay constant" | CONFIRMED | p.79 Eq. (3.58); p.83 Eqs. (3.75), (3.77) (only external torques change a rigid body's rotational energy), Eq. (3.79b) → H_N = A_BNᵀ Iω | none |
| 28 | "Here is a trap for your simulator" | OK-uncited | computed (own integrator, 20 s): ‖H‖ = 1.30, T = 0.325 in both runs; H_N = (0.30, 0.40, 1.20) correct sign, (1.06, −0.51, 0.55) flipped; H_N(0) = (0.30, 0.40, 1.20). Same statement as the lesson's Read section | none (optional: "Of these checks, only the vector H in inertial space reveals the error.") |
| 29 | "Watch H in body components. Its length is fixed" | CONFIRMED | p.85: H_B on a sphere of radius H; p.86 Eq. (3.85); p.87: energy confines H_B to a path on the sphere. Screen ‖H_B‖ = H and Eq. (3.85) verbatim (J → I, E_k → T). Traced path: 2T = 0.775 (H = 1), inside the Eq. (3.86) range; ellipse = correct silhouette of the energy ellipsoid | none (optional: "The energy is fixed" instead of "Its energy is fixed") |
| 30 | "Here are many such paths" | CONFIRMED | p.86 Fig. 3.2b; p.87: separatrices = two great circles through ±e2, separating motion about ±e1 from ±e3; p.89: each closed path maps onto a polhode on the inertia ellipsoid. Separatrices drawn at 60° from b1 (Eq. 3.90: H3/H1 = √3, computed) | none |
| 31 | "One number tells you the family" | CONFIRMED | p.87 Eq. (3.86) rearranged: I_min ≤ H²/(2T) ≤ I_max | none |
| 32 | "Time for a quick check. Does any path circle the intermediate axis?" | OK-uncited | question | none |
| 33 | "No. Only the two boundary curves pass through the intermediate axis" | CONFIRMED | p.87: no stable motion about ±e2, only the separatrices pass through it | none |
| 34 | "Constant length and constant energy" (key) | CONFIRMED | pp.85–87, Eq. (3.85) | none |
| 35 | "Three flat boxes spin, one about each principal axis" | OK-uncited | question; drawn box (half sizes 0.85, 0.6, 0.08): I ratio 1 : 1.99 : 2.95 (computed), simulated with exactly (1, 2, 3); spin axes drawn on the right box axes (minor = long side, intermediate = in-plane short side, major = normal) | none |
| 36 | "Watch them. The boxes on the minor and the major axis" | CONFIRMED | p.86 (periodic vs exponential growth), p.87. Computed: minor and major spin rates stay > 0.999, spin axes stay up (elevation > 0.997); intermediate b2 points down first at 10.9 s and at 22 s (b2·n3 = −0.9997), where the animation stops | none (optional: the flip comes after about 1.7 spin turns; "After a few turns" → "After about two turns") |
| 37 | "Here are the body rates of the flipping box" | CONFIRMED | p.94 (two regimes; separatrix as limiting case), p.95 Eq. (3.121) (m = 1 on the separatrix), p.96 Eq. (3.126) and Fig. 3.5b (quarter period grows without bound as m → 1). Computed: ω2 between +1.00 and −1.00, sign changes at 10.9, 30.5, 50.0 s in 60 s | none |
| 38 | "Why does this happen? Linearize Euler's equations near the spin" | CONFIRMED | p.86 Eq. (3.84) text: periodic if the product is negative, exponential growth if positive; ω̈_j = −k ω_j form from the lesson; k not given (D3) | none |
| 39 | "You can see this on Earth. Throw a tennis racket or a phone" | CONFIRMED | Mardešić p.1: racket thrown with a full turn shows an extra half-turn; Dzhanibekov, 1985, wing nut in zero gravity, flips suddenly after many rotations; p.2: y (in the head plane) is the intermediate axis; Suppl. p.9: also a book or mobile phone; for a flat object the intermediate axis lies in its plane, perpendicular to the largest side. Phone sketch: dashed intermediate axis horizontal in plane, extra half turn about the long axis: correct | none |
| 40 | "Time for a quick check. A rigid body spins about its minor axis" | OK-uncited | question | none |
| 41 | "Yes. For a rigid body, the minor axis is stable too" | CONFIRMED | p.86 (J3 smallest → periodic); p.88: stable rotation about either a major or a minor axis | none |
| 42 | "Spin about the major or the minor axis is stable" (key) | CONFIRMED | pp.85–87; "rigid, no energy loss" stays on screen | none |
| 43 | "Real spacecraft are not perfectly rigid" | CONFIRMED | p.99: flexibility always present at some level; p.102: energy dissipated by sloshing liquid; p.88: flexible antennas, H_I constant without external torques; p.78 Eq. (3.53) | none |
| 44 | "For a pure spin about one axis, the energy is H squared" | CONFIRMED | p.86 Eq. (3.85) with one component; p.87 Eq. (3.86); p.88: energy decreases to its minimum, stable rotation about the major axis. Ladder heights from 0.50, 0.25, 0.17 (H = 1, computed); no numbers shown | none |
| 45 | "Watch it on the sphere. Near the minor axis, the wobble slowly grows" | CONFIRMED | p.88: increasing nutation about ±e1, crossing a separatrix, then decreasing nutation about e3 or −e3 depending on where it is crossed. Three spoken steps = three on screen; "sketch, damping added" label | none |
| 46 | "That is what happened to Explorer one, from lesson one" | CONFIRMED | p.88: pencil-shaped, intended to spin about its longitudinal axis, entered a flat spin, attributed to energy dissipation in the flexible turnstile antenna wires; minor-axis case. Explorer 1 is in the M02 L1 lecture. Pencil captioned "Explorer 1 (sketch)" | none |
| 47 | "Time for a quick check. A disc-shaped spinner has a damper" | OK-uncited | question | none |
| 48 | "Yes. For a flat disc, the symmetry axis has the largest moment" | CONFIRMED | p.88: spin-stabilized spacecraft designed "more nearly disc-shaped than pencil-shaped", nutation dampers produce the major-axis result; largest moment for a flat disc follows from p.82 Eq. (3.73) (equality for mass in one plane: J3 = J1 + J2) | none (optional: add p.82, Eq. (3.73) to the citation) |
| 49 | "With energy loss, only the major axis is stable" (key) | CONFIRMED | p.88 | none |
| 50 | "Here are the six ideas again, one picture each" | OK-uncited | transition; six thumbnails | none |
| 51 | "The rate seen in space is the rate seen in the body, plus omega cross" (recap, key) | UNSUPPORTED (sentence 4, "Without torque") | Eq. (3.85) and the sphere/ellipsoid picture are for a rigid body without wheels (chapter 4 says "remove all torques and wheels"); with stored wheel momentum and no torque the body's energy surface is not this ellipsoid. Other five sentences repeat #12 (vector form), #19, #26, #33/#42, #49: CONFIRMED. Thumbnails match their captions | "Without torque or wheels, H moves where the sphere and the ellipsoid meet." |
| 52 | "Next, open the lesson notebook" | OK-uncited | gnclab/viz_m02.py: polhode_explorer() has an I2 slider; intermediate_axis_demo(axis=1) plots the flipping rates; D3, D4 and `gnclab check m02.L2` match the lesson | none |

## Counts (52 blocks)

- CONFIRMED: 34 (1, 2, 4, 7, 9, 10, 13, 14, 16, 18, 19, 20, 21, 23, 25, 26, 27, 29, 30, 31, 33, 34, 36, 37, 38, 39, 41, 42, 43, 44, 45, 46, 48, 49)
- WRONG: 0
- UNSUPPORTED: 2 (#12 "Every rate depends on the frame"; #51 "Without torque, H moves where the sphere and the ellipsoid meet")
- OK-uncited: 16 (3, 5, 6, 8, 11, 15, 17, 22, 24, 28, 32, 35, 40, 47, 50, 52)

Total 34 + 0 + 2 + 16 = 52.

## On-screen formulas and numbers

All correct: dH/dt|_N = τ (Eqs. 3.53, 3.58); dv/dt|_N = dv/dt|_B + ω × v (Eq. 3.14 converted); ω = (0, 0, 0.5), v_B = (0.6, 0.8, 0), ω × v = (−0.4, 0.3, 0), dv/dt|_B = (0.4, −0.3, 0); the three Euler lines (Eqs. 3.80, 3.81); I = diag(1, 2, 3), ω = (0.3, 0.0, 0.4), H = (0.3, 0.0, 1.2), ω̇ = (0.00, 0.12, 0.00), τ = 0; full I = [[1, 0, 0], [0, 2, 0.6], [0, 0.6, 3]], solve (0.10, 0.14, −0.05), divide (0.10, 0.12, −0.02) "wrong"; ω × H = 0 on b3; H = Iω + h; Iω̇ = −ω × (Iω + h) − ḣ + τ (Problem 3.8); Iω + h = 0, h3 = 0.6, I3 = 3, ω3 = −0.2 rad/s; −ω × h = (0, 0.06, 0); H_N = A_BNᵀ Iω, T = ½ ωᵀ Iω; sign-error table 1.30/1.30, 0.325/0.325, (0.30, 0.40, 1.20)/(1.06, −0.51, 0.55), H_N(0) = (0.30, 0.40, 1.20); ‖H_B‖ = H, Σ H_i²/I_i = 2T (Eq. 3.85); I_min ≤ H²/(2T) ≤ I_max (Eq. 3.86); "flat box, I = diag(1, 2, 3)"; rate plot ±1 over 60 s; ω̈_j = −k ω_j, k > 0 oscillates, k < 0 grows; T = H²/(2 I_i); energy ladder order; recap formulas. No "−0" entries.

## Examiner rule (drills g_omega_dot, g_energy, g_polhode, g_unstable_axis, g_dissipation_axis, g_spin_frequency; derivations D3, D4)

No spoiler found. Not shown or spoken: the linearised constant k or Eq. (3.84) (D3, g_spin_frequency; only "find k: derivation D3"); the component form of Euler's equations with wheels or any ω̇1 expression (D4; only the vector equation that the lesson's Read section shows, and one numeric −ω × h along b2); which moment H²/(2T) is compared with, or the direction of the rule (g_polhode; screen says "compare with which moment? your question in the lesson"); why a sign error keeps both scalars constant (check-yourself 1; only the computed table). The stability results (major/minor stable, intermediate unstable; with energy loss only major) are stated at the level of the lesson's Read section. Note: the quick checks #24–#25 and #44 answer check-yourself questions 2 and 3 at the level the lesson's Read section already states them; these are not drill answers or derivation targets. Worked examples (diag(1, 2, 3), the full matrix, h = 0.6, the 20 s run) are not drill items.

## Frame review (one frame at the end of each block, plus 1 frame/s at 98–110, 253–267, 326–339 and 395–405 s, and full 1920 × 1080 frames at 130, 163, 183, 416, 566 s)

- 110–142 s (#10–#12): the dashed panel divider (x = 0, up to y = 2.5) runs through the transport-theorem formula at the top: it crosses "dv/dt|_B" between the fraction and its evaluation bar. Required: end the divider below the formula (top at about y = 1.4) or fade it out when the formula appears.
- 405–418 s (#37): the y-axis labels "+1" and "−1" touch the tick marks of the axis. Required: larger buff (about 0.3) for both labels.
- 326–354 s (#29–#30): colour meaning changes. The first traced H path circles the minor axis but is drawn in the H colour (#58c4dd), which is also the major-axis colour; one block later blue means "circle the major axis". Recommended: draw the #29 path in the minor-axis red (or white).
- 157–164 s (#14): the inner box around −ω × (Iω) sits about 10 px (1080p) inside the outer key box and next to "="; legible, but close. Optional: smaller buff on the inner box or a larger one on the outer box.
- 236–245 s (#21): the yellow box labelled "couples h to the body rate" encloses all of −ω × (Iω + h), including the rigid term; the narration speaks only of ω × h. Optional: label "includes omega × h" or box only the h part.
- No clipped or tiny text, no empty frames. Captions stay until their blocks end; every slide change is at a block start. Thumbnails match their captions; generic sketches are captioned "sketch" (intro spacecraft, Explorer 1).

## Claims table

Consistent in count with the lecture (36 rows = 36 cited blocks). Row 7 says "a rate depends on the frame"; the lecture now says "Every rate": change the lecture (#12). Row 36 (recap) needs the "or wheels" qualifier with #51. Optional: row 34 add M&C p.82, Eq. (3.73).

## Optional points

- #10: the name "transport theorem" comes from the lesson; M&C p.70 do not name Eq. (3.14). No change needed.
- #28: "Of these checks, only the vector H in inertial space reveals the error" (other tests, e.g. against a reference solution, also reveal it).
- #29: "The energy is fixed" (the energy belongs to the body, not to H).
- #36: the box flips after about 1.7 spin turns (first at 10.9 s, 1 rad/s): "After about two turns".
- #48: cite p.82, Eq. (3.73) for "a flat disc: symmetry axis has the largest moment".
