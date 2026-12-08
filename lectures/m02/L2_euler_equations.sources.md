# m02.L2 — Euler's equations and spin stability: claims table

Lecture source: `lectures/m02/L2_euler_equations.py` (six ideas, each ending in a
quick check or a prediction pause; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures and M02 L1).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. Pages are printed page numbers.
**Mardešić et al. 2020** = P. Mardešić, L. Van Damme, G. J. Gutierrez Guillen,
D. Sugny, *Geometric Origin of the Tennis Racket Effect*, Phys. Rev. Lett. 125,
064301 (2020), arXiv:2003.13539v2 (with supplemental material); pages are the
PDF pages of the arXiv file.
"Page image" means that I read the passage or equation from a rendered image of
the page, not from the text layer. Page images read in this session: M&C pp. 68,
70, 78, 79, 81, 82, 83, 84, 85, 86, 87, 88, 89, 95, 96, 99, 100, 101, 102, 111,
112, 120; Mardešić et al. 2020 pp. 1, 2, 9.

**Conventions (stated in the lecture and checked on the pages).** The course
follows the lesson; M&C write J for the inertia and L for the torque, the
course writes I and τ, and drops M&C's superscripts c and BI:

- dH/dt|_N = τ about the centre of mass (M&C Eqs. 3.53, 3.58, pp. 78–79);
- transport theorem dv/dt|_N = dv/dt|_B + ω × v: M&C Eq. (3.14), p. 70, is the
  component form ẋ_G = A_GF ẋ_F − ω × x_G; with G = B, F = N it reads
  A_BN ẋ_N = ẋ_B + ω × x_B (checked numerically in the scene code);
- Euler's equations I ω̇ = −ω × (I ω) + τ (M&C Eqs. 3.80, 3.81, p. 84);
- with wheels, the course form I ω̇ = −ω × (I ω + h) − ḣ + τ, I = whole
  spacecraft with the wheels not spinning, h = wheel momentum relative to the
  body: this is M&C Problem 3.8, p. 120 (J* = J̃ + Σ J^w, H* = Σ J^∥ ω^w w).
  M&C's main text (Eqs. 3.139–3.147, pp. 100–102) splits H differently
  (absolute axial wheel momentum, J without the axial wheel inertia). The
  lecture uses only the course form and does not discuss the other split;
- T = ½ ωᵀ I ω (M&C Eq. 3.75, p. 83); principal moments ascending
  I1 ≤ I2 ≤ I3 = minor, intermediate, major (course convention, lesson L1; M&C
  label J1 < J2 < J3 on p. 87 in the same order).

**Examiner rule.** The lecture does not show or say the linearised constant k
(derivation D3, drill `g_spin_frequency`; M&C Eq. 3.84 is not shown), the
component form of Euler's equations with wheels (derivation D4; only one
numeric cross product −ω × h is shown), the proof that ‖H‖ and T are constant
(lesson exercise), why a sign error keeps both constant (check-yourself 1; the
lecture only shows a computed run where it does), or which moment H²/(2T) is
compared with (the lesson's question and drill `g_polhode`; the lecture shows
only the range of Eq. 3.86 and says "your question in the lesson"). The worked
numbers (I = diag(1, 2, 3), ω = (0.3, 0, 0.4), the full matrix, h = 0.6) are
fixed examples, not drill items. The stability result (major/minor stable,
intermediate unstable) and the major-axis rule are stated at the level of the
lesson's Read section.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | A computer onboard the Hubble Space Telescope computes the total angular momentum from the body rate (gyros) and the wheel momentum (tachometers); the wheels can change wheel and body momentum rapidly, but their sum changes only slowly. | M&C §3.3.7, pp. 111–112 | page images |
| 2 | Subtracting the computable torques from the rate of change of the total gives an apparent disturbance torque; a large value indicates a failed wheel tachometer or gyro; the test put HST into a gyroless safehold mode three times (late 2002, early 2003; years on screen only). | M&C §3.3.7, p. 112, Eq. (3.173) | page image |
| 3 | Recap of L1: H = I ω, not along ω in general; H and ω are parallel exactly for a principal axis; course order I1 ≤ I2 ≤ I3 (minor, intermediate, major). | M&C §3.3.2, pp. 81–83, Eqs. (3.66), (3.70) (p. 83: parallel iff principal axis); course order: lesson L1 | page images |
| 4 | About the CM, the angular momentum changes at the rate of the external torque; this holds even if the CM accelerates; it holds only in a non-rotating frame. | M&C §3.3.1, pp. 78–79, Eqs. (3.53), (3.58) and text after (3.58) | page images |
| 5 | A vector fixed in N, seen from the turning body frame, turns backward at the same rate (Eq. 3.14 with ẋ_F = 0: ẋ_B = −ω × x_B). | M&C §3.1.3, p. 70, Eq. (3.14) | page image; numeric (asserted) |
| 6 | Transport theorem: rate seen in N = rate seen in B + ω × v. | M&C §3.1.3, p. 70, Eq. (3.14) (component form, converted) | page image; numeric |
| 7 | Key: the rate of a vector depends on the frame; the two rates differ by ω × v. | M&C §3.1.3, p. 70, Eq. (3.14) | page image |
| 8 | With H = I ω and I constant in B, τ = I ω̇ + ω × (I ω); rearranged: Euler's equations. | M&C §3.3.2, p. 84, Eqs. (3.80), (3.81) | page image |
| 9 | Plain words: ω changes even without torque whenever H and ω are not parallel (Eq. 3.81 with L = 0; J invertible, Eq. 3.74). | M&C §3.3.2, pp. 83–84, Eqs. (3.74), (3.81) | page images |
| 10 | With off-diagonal elements, solve the linear system (J⁻¹ in Eq. 3.81); a simulator can use the full 3×3 inertia and needs no principal axes. | M&C §3.3.2, p. 84, Eq. (3.81) and the paragraph after it | page image; numeric (solve vs divide, asserted) |
| 11 | Spin exactly about a principal axis with no torque: H ∥ ω, ω × H = 0, the spin stays steady. | M&C §3.3.2, p. 83 (parallel iff principal axis); §3.3.3.1, p. 85 (ω × H_B = 0 requires a principal axis) | page images; numeric |
| 12 | Key: I ω̇ = −ω × (I ω) + τ. | M&C §3.3.2, p. 84, Eqs. (3.80), (3.81) | page image |
| 13 | A wheel stores momentum h relative to the body; total H = I ω + h with I of the whole spacecraft, wheels included but not spinning. | M&C Problem 3.8, p. 120 (J*, H*); §3.3.5.1, p. 100 (wheel inertia, spin axis) | page images |
| 14 | The same steps give I ω̇ = −ω × (I ω + h) − ḣ + τ: the wheel acts on the body through −ḣ; ω × h couples stored momentum and body rate. | M&C Problem 3.8, p. 120; §3.3.5.1, p. 102, Eq. (3.147) (negative sign = Newton's third law, in the main-text form) | page images |
| 15 | Body at rest, wheel spun up: internal torques cannot change the total momentum, so the body turns the other way (I ω + h = 0; numbers computed). | M&C §3.3.1, p. 78, Eq. (3.53) (internal forces give no net torque); §3.3.7, p. 111 (momentum-exchange torques change ω but not the system momentum) | page images; numeric (asserted) |
| 16 | A wheel at constant speed still pushes when the body turns: −ω × h ≠ 0 (numbers computed); the component form is derivation D4. | M&C Problem 3.8, p. 120 | page image; numeric (asserted) |
| 17 | Key: a wheel acts through −ḣ and through ω × h, even at constant speed. | M&C Problem 3.8, p. 120 | page image |
| 18 | Without torque and wheels: the inertial momentum vector is constant (so its length), and the kinetic energy ½ ωᵀ I ω is constant (only external torques change it for a rigid body). H_N = A_BNᵀ I ω. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eqs. (3.75)–(3.77), (3.79b) | page images |
| 19 | In body components H moves on a sphere of radius H; constant energy puts it on the ellipsoid Σ H_i²/I_i = 2T; it moves on their intersection. | M&C §3.3.3.1, pp. 85–86, Eq. (3.85); p. 87 (energy confines H_B to a path on the sphere) | page images |
| 20 | Paths circle the major or the minor axis; the separatrices between the families pass through the intermediate axis; the corresponding path of ω (on the inertia ellipsoid) is the polhode. | M&C §3.3.3.1, pp. 86–87, Eqs. (3.89), (3.90), Fig. 3.2; §3.3.3.3, p. 89 | page images; separatrix angle computed from Eq. (3.90) (asserted) |
| 21 | H²/(2T) lies between the smallest and the largest principal moment. | M&C §3.3.3.1, p. 87, Eq. (3.86) | page image |
| 22 | Quick check: only the separatrices pass through the intermediate axis; no stable motion about it. | M&C §3.3.3.1, p. 87 | page image |
| 23 | Key: constant length and constant energy; H moves where the sphere and the ellipsoid meet. | M&C §3.3.3.1, pp. 85–86, Eq. (3.85) | page images |
| 24 | Spin about the minor and the major axis stays steady; about the intermediate axis it is unstable (the simulated box flips). | M&C §3.3.3.1, pp. 85–87 | page images; numeric simulation (asserted) |
| 25 | Near the separatrix the torque-free motion is still periodic, with a long period (quarter period K(m) grows without bound as m → 1, m = 1 on the separatrix), so the flips repeat. | M&C §3.3.4.2, pp. 95–96, Eqs. (3.121), (3.126), Fig. 3.5b | page images; simulation shows three flips in 60 s (asserted) |
| 26 | Linearised around the spin, a small rate either oscillates (k > 0) or grows exponentially (k < 0); finding k is derivation D3. | M&C §3.3.3.1, p. 86 (periodic vs exponential growth; Eq. 3.84 not shown); lesson L2 for the form ω̈_j = −k ω_j | page image |
| 27 | A tennis racket (or a phone) thrown spinning about its intermediate axis makes an extra half turn; Dzhanibekov (1985, zero gravity) saw a spinning wing nut flip suddenly after many rotations. For a nearly flat object the intermediate axis lies in its plane, perpendicular to the longest side. | Mardešić et al. 2020, p. 1 (abstract, intro), p. 2 (y = intermediate axis, instability at the origin of the effect); Suppl. Sec. 1, p. 9 (book, mobile phone) | page images |
| 28 | Quick check: for a rigid body the minor axis is stable too. | M&C §3.3.3.1, pp. 85–86 | page images |
| 29 | Key: spin about the major or the minor axis is stable, about the intermediate axis it is not. | M&C §3.3.3.1, pp. 85–87 | page images |
| 30 | Real spacecraft are not perfectly rigid (flexibility always present at some level); fuel slosh and flexible parts dissipate energy; internal forces cannot change H. | M&C §3.3.5, p. 99; §3.3.5.2, p. 102; §3.3.3.2, p. 88; §3.3.1, p. 78, Eq. (3.53) | page images |
| 31 | Pure spin about axis i: T = H²/(2 I_i) (Eq. 3.85 with one component); with H fixed the largest moment gives the lowest energy; energy loss drives the body toward a major-axis spin. | M&C §3.3.3.1, pp. 86–87, Eqs. (3.85), (3.86); §3.3.3.2, p. 88 | page images; numeric (0.50, 0.25, 0.17 for H = 1) |
| 32 | With dissipation, nutation about the minor axis grows, a separatrix is crossed, then nutation about +b3 or −b3 decreases; which end depends on where the separatrix is crossed. | M&C §3.3.3.2, p. 88 | page image; the path on screen is a sketch (an added damping term, labelled) |
| 33 | Explorer 1 was pencil-shaped, intended to spin about its long (minor) axis, ended in a flat spin; this is attributed to energy dissipation in its flexible turnstile (wire) antennas. | M&C §3.3.3.2, p. 88 | page image |
| 34 | Quick check: a disk-shaped spinner with a damper stays on its symmetry axis (largest moment); spin-stabilized spacecraft are designed more disc-shaped than pencil-shaped. | M&C §3.3.3.2, p. 88 (disc vs pencil, nutation dampers); §3.3.2, p. 82, Eq. (3.73) (mass in one plane: J3 = J1 + J2, so the symmetry axis has the largest moment); disk moments computed (point cloud, M&C Eq. 3.64) | page images; numeric (asserted) |
| 35 | Key: with energy loss only the major axis is stable. | M&C §3.3.3.2, p. 88 | page image |
| 36 | Recap (key): the six takeaways above (sphere and ellipsoid: without torque or wheels). | M&C §3.1.3, p. 70; §3.3.2, p. 84; Problem 3.8, p. 120; §3.3.3, pp. 85–88 | as rows 7, 12, 17, 23, 29, 35 |

## Computed on screen (no citation needed)

- Intro momentum plot: a sketch (legend says "(sketch)"), not data.
- Transport example: ω = (0, 0, 0.5) rad/s, v_B = (0.6, 0.8, 0): ω × v = (−0.4, 0.3, 0),
  dv/dt|_B = (0.4, −0.3, 0) (asserted; Eq. 3.14 also checked by a finite difference).
- Euler example: I = diag(1, 2, 3), ω = (0.3, 0, 0.4): H = (0.3, 0, 1.2), ω × H = (0, −0.24, 0),
  ω̇ = (0, 0.12, 0) (asserted).
- Full matrix I = [[1, 0, 0], [0, 2, 0.6], [0, 0.6, 3]], same ω: solve → (0.10, 0.14, −0.05); divide by the
  diagonal → (0.10, 0.12, −0.02) (asserted).
- ω = (0, 0, 0.4) on b3: ω × Iω = 0 (asserted).
- Wheel spin-up: h = (0, 0, 0.6), I3 = 3, I ω + h = 0 → ω3 = −0.2 rad/s (asserted).
- Constant-speed wheel: ω = (0.1, 0, 0), h = (0, 0, 0.6): −ω × h = (0, 0.06, 0) (asserted).
- Sign-error run (20 s, I = diag(1, 2, 3), ω0 = (0.3, 0.2, 0.4)): ‖H‖ = 1.30 and T = 0.325 in both runs;
  H_N stays (0.30, 0.40, 1.20) with the correct sign and becomes (1.06, −0.51, 0.55) with the flipped
  sign (asserted).
- Momentum-sphere paths for I = (1, 2, 3), H = 1: closed-form intersections of Eq. (3.85) with the sphere
  (asserted on both surfaces); separatrices at 60° from b1 in the 1–3 plane (Eq. 3.90, asserted);
  ellipsoid silhouette for 2T = 0.775; a traced path from integrating Ḣ_B = −ω × H_B (Eq. 3.80).
- Three flat boxes (thin plate, sides √2 : 1, so I ∝ 1 : 2 : 3, asserted), spin 1 rad/s plus 0.01 rad/s
  wobble, 34 s: minor and major stay (spin axis stays up), intermediate flips (b2 points down,
  ω2 reaches −1) (asserted). The animation stops at t = 22 s, where the intermediate box is flipped
  (b2 · n3 < −0.99) and the other two are upright (asserted); the minor-axis quick check replays the
  same minor box to 22 s. Rate plot over 60 s: flips at about 11, 30 and 50 s (asserted ≥ 3).
- k > 0 / k < 0 sketches: cos and exp curves, no values.
- Energy of a pure spin for H = 1: 0.50, 0.25, 0.17 (asserted).
- Energy-loss path: Ḣ_B = −ω × H_B − ε (ω − (ω·Ĥ)Ĥ) with ε = 0.1 (keeps ‖H‖, lowers T; a sketch, not a
  physical model; asserted: ‖H‖ = 1, T never rises, ends on ±b3).
- Thin disk point cloud: symmetry-axis moment > 1.8 × transverse moment (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L1 recap `H = Iω`, "principal axis", `I1 ≤ I2 ≤ I3` | M&C p. 81, Eq. (3.66); p. 82, Eq. (3.70); p. 83; lesson L1 order |
| `dH/dt|_N = τ`, "about the center of mass", "the CM may accelerate", "N: a frame that does not rotate" | M&C p. 78, Eq. (3.53); p. 79, Eq. (3.58) and text |
| `dv/dt|_N = dv/dt|_B + ω × v` | M&C p. 70, Eq. (3.14), converted (see conventions) |
| `τ = dH/dt|_B + ω × H`, `τ = I ω̇ + ω × (I ω)`, `I ω̇ = −ω × (I ω) + τ` | M&C p. 84, Eqs. (3.80), (3.81) |
| "a simulator needs no principal axes" | M&C p. 84 |
| `ω × H = 0` on a principal axis | M&C p. 83; p. 85 |
| `H = Iω + h`, notes on h and I | M&C p. 120, Problem 3.8 |
| `I ω̇ = −ω × (I ω + h) − ḣ + τ` | M&C p. 120, Problem 3.8 (J* → I, H* → h, L → τ) |
| `Iω + h = 0` (body at rest, no external torque) | M&C p. 78, Eq. (3.53); p. 111 |
| `H_N = A_BNᵀ I ω`, `T = ½ ωᵀ I ω` | M&C p. 83, Eqs. (3.75), (3.79b); p. 79, Eq. (3.58) |
| `‖H_B‖ = H`, `H1²/I1 + H2²/I2 + H3²/I3 = 2T` | M&C p. 85; p. 86, Eq. (3.85) |
| "circle the minor / major axis", "boundary curves: the separatrices", "path of omega: the polhode" | M&C p. 87, Eqs. (3.89)–(3.90); p. 89 |
| `I_min ≤ H²/(2T) ≤ I_max` | M&C p. 87, Eq. (3.86), rearranged |
| `ω̈_j = −k ω_j`, "k > 0: oscillates", "k < 0: grows" | lesson L2; M&C p. 86 (Eq. 3.84 discussion) |
| "tennis racket, phone: an extra half turn", "Dzhanibekov, 1985: a spinning wing nut flips after many turns" | Mardešić et al. 2020, pp. 1–2; Suppl. p. 9 |
| `T = H²/(2 I_i)`, "largest moment: lowest energy" | M&C p. 86, Eq. (3.85); p. 87, Eq. (3.86) |
| "1. wobble grows about the minor axis, 2. crosses a separatrix, 3. settles on the major axis" | M&C p. 88 |
| "Explorer 1 (sketch)", "flat spin", "energy loss in flexible wire antennas" | M&C p. 88 |

## Lesson text versus book

Checked `lessons/m02/L2_euler_equations.md` against the pages above. The
formulas agree (J → I, L → τ). Remarks:

- The lesson cites the course wheel equation as "M&C §3.3.5.1". The course form
  (I of the whole spacecraft with non-spinning wheels, h relative to the body)
  is M&C Problem 3.8, p. 120 (as `sources/m02.md` row 27 says); §3.3.5.1
  (Eqs. 3.139–3.147) uses the other split, as the lesson's convention note
  explains. The lecture cites Problem 3.8. No disagreement in substance.
- The lesson writes "M&C Eqs. 3.80–3.81"; on p. 84 these equations come before
  the §3.3.3 heading, so they belong to §3.3.2. The lecture cites §3.3.2, p. 84.
- The lesson cites the periodic motion near the separatrix as "M&C pp. 95–96":
  this is §3.3.4.2 (triaxial symmetry), Eqs. (3.121), (3.126) and
  Fig. 3.5b. Same statement.
- "Spin stability ... (M&C §3.3.3.1)": the result is on pp. 85–87 (Eq. 3.84
  and text). Same.

## Left out (no source read, or a spoiler)

- The other wheel convention of M&C's main text (Eqs. 3.139–3.147): read, not
  explained (one more convention would overload the chapter); the lesson has it.
- Poinsot's construction, herpolhode and invariant plane (p. 89): only the word
  "polhode" is used.
- The axisymmetric case and nutation (Eqs. 3.87–3.88): lesson 3.
- The skate-board "Monster flip" (Mardešić et al. 2020, p. 1): not needed.
- Explorer 1 launch date (Pilkington 1958): not re-read in this session; not said.
- Equations (3.84), (3.90) as formulas: Eq. 3.84 is the D3 answer; Eq. 3.90 is
  only used in the code to draw the separatrices.
- The rule "compare H²/(2T) with I2" (drill g_polhode, lesson question).

## Narration changes for the voice (Phonon, Preston)

- "H N" (inertial momentum) is not spoken: the framework would read two
  capitals as an attitude-matrix symbol. The narration says "the vector H in
  inertial space".
- Years are on screen only (Whisper writes digits).
- "axes" avoided in narration ("one axis", "principal axis").
- "separatrix / separatrices" and "polhode" are on screen only. In speech the
  lecture says "boundary curves" and "the path of omega", because Whisper heard
  the voice say "separatresses", "separate tricks" and "pull hoed" in every take.
  Respelling request for PHONON_RESPELL: both words.
- "disk" is written "disc" (Whisper writes "disc"; same word).
- "one half omega transpose I omega" lost "one half" in every take; now "half
  of omega transpose I omega".
- "If k is positive / negative" became "For positive / negative k"; a few other
  sentences got a new subject ("The body turns", "the box flips") to remove
  short signal clicks ("hiccups") at the start of a clip.
- The notebook demos are called "the first demo" and "the second one".

### Changes in the continuation session (2026-12-08)

- All cited pages re-read as page images in this session (M&C pp. 70, 78, 79,
  81–89, 95, 96, 99, 100, 102, 111, 112, 120; Mardešić et al. 2020 pp. 1, 2, 9,
  re-downloaded from arXiv:2003.13539v2). No claim changed.
- Goals: "Third, predict which spins are stable" → "Third, tell which spins are
  stable" (the style check reads "predict … ." as a prompt without a question).
- Row 25: section corrected to §3.3.4.2 (Triaxial Symmetry starts on p. 94).
- Visuals: intro failure jump drawn in yellow (it was red over the red wheel
  curve) with body and wheel curves dimmed; the wheel equation is larger and its
  two boxes no longer touch; the spinning boxes stop at 22 s, when the
  intermediate box is flipped (at 34 s it had flipped back); the minor-axis quick
  check now shows the minor box spinning steadily instead of a text card; in the
  transport picture the body frame turns from −20° (was −50°), so b2 never
  crosses v and their labels never touch; after the wheel spin-up the body and
  the wheel keep turning (they stopped before, which contradicted "turns at
  minus zero point two radians per second").
- Audio audit: chapter 1 key line had a 60 ms hiccup; "A rate depends…" became
  "Every rate depends…" (new take). Recogniser ambiguities left as they are:
  "its" heard "it's"; "Fuel slosh" heard "sloshes" and an extra "it" in the
  chapter 1 example (both clips transcribe cleanly with beam search).

### Changes after the independent claim check (2026-12-08)

Source: `L2_euler_equations.verification.md` (34 CONFIRMED, 2 UNSUPPORTED, 0 WRONG).

- #12 (key, row 7): "Every rate depends on the frame you watch from" was
  stronger than Eq. (3.14) (equal rates for a vector along ω; a scalar's rate
  does not depend on the frame). Now: "The rate of a vector depends on the
  frame you watch from." The take was re-checked in the clip audit.
- #51 (recap, row 36): "Without torque, H moves where the sphere and the
  ellipsoid meet" → "Without torque or wheels, …" (Eq. 3.85 holds for the
  rigid body without wheels, as chapter 4 says).
- 110–142 s: the dashed panel divider now ends at y = 1.4, below the
  transport-theorem formula (it ran through dv/dt|_B).
- 405–418 s: the "+1" and "−1" axis labels have a larger gap (buff 0.32) to
  the tick marks.
- 326–354 s: the first traced H path circles the minor axis and is now drawn
  in the minor-axis red (it was blue, the major-axis colour of the next block).
- Optional points applied: "After a few turns" → "After about two turns" (first
  flip after about 1.7 turns); "Its energy is fixed, so it also stays on an
  ellipsoid" → "The energy is fixed too, so H also stays on an ellipsoid"; #28
  "Only the vector H …" → "Of these checks, only the vector H …"; #48 cites
  also M&C §3.3.2, p. 82, Eq. (3.73) (row 34); the inner box around
  −ω × (Iω) is tighter and the outer key box wider (#14); the wheel-equation
  label over −ω × (Iω + h) now reads "includes ω × h" (#21).
