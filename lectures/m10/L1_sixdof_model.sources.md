# m10.L1 — The 6-DOF quadrotor model: claims table

Lecture source: `lectures/m10/L1_sixdof_model.py` (five ideas, each ending in a
quick check or a prediction pause; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures and M04 L1).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. **Vallado** = *Fundamentals of
Astrodynamics and Applications*, 4th ed., 2013. **Survey** = D. Malyuta, Y. Yu,
P. Elango, B. Açıkmeşe, "Advances in Trajectory Optimization for Space Vehicle
Control", arXiv:2108.02335v2 (printed preprint pages). **Faessler** =
M. Faessler, A. Franchi, D. Scaramuzza, "Differential Flatness of Quadrotor
Dynamics Subject to Rotor Drag…", arXiv:1712.02402v3. **Gundy-Burlet** =
K. Gundy-Burlet, "Validation and Verification of LADEE Models and Software",
AIAA 2013, NTRS 20130011682 (printed pages of the NTRS PDF). Pages are printed
page numbers. "Page image" means that I read the passage or equation from a
rendered image of the page, not from the text layer.

Page images read in this session: M&C pp. 55, 70, 71, 79, 83, 84, 99, 100 (pp. 99–100 no longer cited);
Vallado p. 529; Survey pp. 20, 34; Faessler p. 2. Text layer read: Survey
pp. 19–21, 32–34; Gundy-Burlet pp. 1–5, 8 (whole paper, §§I–VI, X);
Faessler pp. 1–2.

**Conventions (stated in the lecture and checked).** The lecture follows the
lesson exactly: N = NED (x north, y east, z down; gravity +g e3; altitude
h = −z), B = FRD with origin at the centre of mass, q = q_BN scalar last,
A(q) = A_BN passive (M&C product), ω = rate of B relative to N, in B (M&C's
ω^{GF}_G convention, §3.2, p. 71). M&C do not define NED or FRD; these are the
course's frame definitions (lesson m10 L1, "Frames"). M&C p. 55 support the
names: roll about the axis closest to the direction of motion (index 1), yaw
about the axis closest to local gravity (index 3), pitch about the remaining
axis (index 2). Faessler uses a z-up world frame (gravity −g z_W, Eq. 2) and
thrust along +z_B; the lecture shows only its gravity term, as the example of
a convention clash. Rotor numbering, positions (±a, ±a), a = l/√2 and spin
directions are the course's numbering as defined in the lesson's table; the
lesson attributes them to the PX4 airframe reference, which is not on the
allowed source hosts, so the lecture presents them as the course numbering and
does not name PX4.

**Examiner rule.** The lecture does not show or say which way F_B is rotated
into N (the lesson leaves the decision to the learner and the grader tests the
wrong direction; the screen shows "F_N = ?"), no row, column or entry of the
mixer B (derivation D1, drills m10.mixer), no roll/pitch torque formula, no
relation between tilt and horizontal acceleration (derivation D2, drill
m10.hover tilt part), no answer to the notebook's intermediate-axis prediction
(the tumble shown is a generic one near the minor axis, asserted far from the
separatrix), and no formula for the hover thrust beyond the lesson's own
"f_i = mg/4" in test 1. The only rotor torque shown is the sign check of
rotor 1 alone (L < 0, M > 0), which the lesson's Read section states. It names
D1, D2, "gnclab check m10.L1" and the drill instead. The scene code follows the
same rule: the leaning thrust of the slide example is a Rodrigues rotation of
the "up" vector about north, not an attitude matrix, and the only cross
products are rotor 1's sign check and the equal-thrust sum.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Later (after the 2005/2007 lossless-convexification papers), this kind of guidance flew on board a test rocket built by Masten Space Systems (Xombie, not named) in a 3-year, 7-flight test campaign (onboard real-time optimization; G-FOLD solves a tailored Problem 63). Screen: the point mass is captioned "Module 9: a point (sketch)"; the Masten fact has its own line, "later flown on: Masten test rocket · 7 flights". | Survey p. 34 | text + page image |
| 2 | Limit of 3-DoF powered-descent guidance: the trajectory cannot include attitude constraints other than those on the thrust vector, which serves as an attitude proxy; an extensive simulation campaign is required to validate that a fundamentally 6-DoF lander can execute it. | Survey p. 34 | text + page image |
| 3 | Recap of M09 L3: the thrust bound ρ1 ≤ ‖T‖ ≤ ρ2 is non-convex; with a slack (Survey σ, lesson Γ) ‖T‖ ≤ Γ, ρ1 ≤ Γ ≤ ρ2 is a lossless convexification; the optimal 3-DoF thrust has a max–min–max profile. | Survey p. 20, Eqs. (37)–(38), Fig. 4; pp. 33–34, Fig. 11 (b) | page images |
| 4 | Authors use different conventions; the reader consulting any source should understand the conventions it follows. | M&C §2.9.6, p. 55 | page image |
| 5 | World frame N = NED, z into the ground, gravity +g e3, altitude h = −z, 1 m up is z = −1. | lesson m10 L1, "Frames" (course definition) | lesson text |
| 6 | Body frame B = FRD at the centre of mass; roll about the forward axis, pitch about the right axis, yaw about the down axis, close to gravity. | lesson m10 L1, "Frames"; M&C §2.9.6, p. 55 | lesson text; page image |
| 7 | A 2018 quadrotor paper (University of Zurich and ETH Zurich) uses a world z axis pointing up, gravity along −z_W: its gravity term has a minus sign. | Faessler §II and §III, p. 2, Eq. (2), Fig. 2 | page image |
| 8 | Quick check: climbing 2 m takes z from 0 to −2 (h = −z). | lesson m10 L1, "Frames" | lesson text; arithmetic |
| 9 | State of 13 numbers: p_N, v_N (CoM, in N), q_BN scalar last, ω_B = rate of B relative to N, in B. | lesson m10 L1, "The state and the equations"; M&C §3.2, p. 71 (ω^{GF}_G), Eq. (3.18) | lesson text; page image |
| 10 | Newton's law F = M v̇ holds in an inertial frame; N is treated as inertial (Earth's rotation ignored), so the centripetal and Coriolis terms of a rotating frame are not in the model. | M&C §3.3.1, p. 79 (text before Eq. 3.58); §3.1.3, p. 70, Eq. (3.15) and the text after it; lesson m10 L1 | page images |
| 11 | Rotors push along −z_B: F_B = [0, 0, −T]ᵀ; it must be rotated into N; the direction is the learner's decision and the grader tests the wrong one. | lesson m10 L1, "The state and the equations" | lesson text |
| 13 | Rotation in the body frame: external torques are often more easily computed in B; Euler's rotational equation J ω̇ = τ − ω × Jω; quaternion kinematics q̇ = ½ [ω; 0] ⊗ q. J constant in B (lesson). | M&C §3.3.2, p. 84, Eqs. (3.79d), (3.80), (3.81); §3.2.1, p. 71, Eq. (3.18); lesson m10 L1 | page images |
| 13a | Plain words: translation in N, rotation in B, the quaternion links them (restatement of rows 10 and 13). | lesson m10 L1 | lesson text |
| 14 | The model leaves out air drag, motor dynamics, rotor gyroscopic torques and ground effect; two of them are real effects in a Zurich paper, which models rotor drag and the propellers' gyroscopic torques. | lesson m10 L1; Faessler §III, p. 2, Eqs. (2), (4) and text after them | lesson text; page image |
| 14a | Plain words: in this model the drone's only forces are thrust (along −z_B) and gravity, so a sideways push needs the thrust, and with it the body, to lean. | lesson m10 L1, "The state and the equations" (F_B = [0, 0, −T]ᵀ; no drag in the model) | lesson text |
| 14b | Coupling: translation and rotation are coupled; to move sideways the drone must tilt first (screen: computed slide). | lesson m10 L1, "Why one more simulator" | lesson text; computed |
| 15 | Quad X, course numbering: 1 front right, 2 rear left, 3 front left, 4 rear right; in body coordinates each rotor is at plus or minus the arm length over √2, forward and sideways (screen: (±a, ±a), a = l/√2). | lesson m10 L1, "Rotors and the mixer" (table) | lesson text |
| 16 | Rotors 1 and 2 counter-clockwise seen from above, 3 and 4 clockwise; thrust f_i ≥ 0 along −z_B. | lesson m10 L1, "Rotors and the mixer" | lesson text |
| 17 | Two torque parts per rotor: lever r_i × [0, 0, −f_i]ᵀ and reaction s_i c_τ f_i about +z_B; the motor drives the propeller against the air drag, and the motor pushes back on the body, so the body is turned the other way. | lesson m10 L1, "Rotors and the mixer" (as corrected by the coordinator) | lesson text |
| 18 | Rotor 1 counter-clockwise → body feels a clockwise torque seen from above → positive yaw torque with z down. | lesson m10 L1, "Rotors and the mixer" | lesson text; right-hand rule about +z_B (looking along +z_B, positive turns appear clockwise) |
| 19 | Rotor 1 alone: right front corner up → rolls left (L < 0), nose up (M > 0). | lesson m10 L1, "Rotors and the mixer" (sanity check) | lesson text; computed (np.cross sign, asserted) |
| 20 | [T, L, M, N] = B f, B ∈ R⁴ˣ⁴, linear; build it column by column; D1 asks for one row. | lesson m10 L1, "Rotors and the mixer" | lesson text |
| 21 | B is invertible; going backwards is the allocation of Lesson 2. | lesson m10 L1, "Rotors and the mixer" | lesson text |
| 22 | Quick check: equal thrusts give zero torque (levers of opposite rotors cancel; reactions of 1, 2 cancel 3, 4). | lesson m10 L1, "How to trust a simulator" (test 3: "Equal thrusts give zero torque") | lesson text; computed (asserted) |
| 23 | You cannot compare with flight data yet; exact answers in special cases. LADEE (narration: "a NASA moon mission, built to study lunar dust"; name on screen only; the paper, written before launch, says the mission will orbit the moon to measure the lunar dust environment) documented how it checked its spacecraft simulation (GSSE, developed to test the flight software): depending on the type of model, its requirements documented comparison with analysis, refinement studies, sensitivity analyses or outside recognized tools. | lesson m10 L1; Gundy-Burlet abstract and §I, p. 1; §II, pp. 2–3; §VI, p. 5 | text |
| 24 | Test 1: level, f_i = mg/4, every derivative zero, at any yaw (example 0.8 kg → 1.96 N computed). | lesson m10 L1, "How to trust a simulator" (1) | lesson text; computed |
| 25 | Test 2: rotors off, v̇ = g e3 at every attitude. | lesson m10 L1, (2) | lesson text |
| 25a | With rotors off the total energy ½ m‖v‖² + ½ ωᵀJω − m g z is constant. | lesson m10 L1, "How to trust a simulator" (3) | lesson text |
| 25b | Quick check: the minus sign because z points down; falling increases z, so −m g z (stored energy) drops. | lesson m10 L1, "Frames" (z down) and (3) | lesson text; arithmetic |
| 26 | Test 3: zero torque → angular momentum in the inertial frame constant (Euler's equation Ḣ_I = L_I) and rotational energy constant (Ė_k = ω·L = 0), even while the body tumbles. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eqs. (3.76)–(3.77); §3.3.3.1, p. 84 (H_I constant without external torques) | page images; computed tumble |
| 26a | Integration: one RK4 step with each rotor's thrust held constant over the step (zero-order hold), normalize q after the step; the lesson check makes sure that a 4 ms step is accurate enough. | lesson m10 L1, "Integration" | lesson text |
| 27 | Test 4: RK4 has fourth-order global error, so halving the step cuts the error about 2⁴ = 16 times (screen: computed ratios). | Vallado §8.5, p. 529 | page image; computed |
| 28 | Test 5: compare with an independent formulation (rotation matrix instead of the quaternion). Verification = how well the computational model reflects the governing equations; validation = how well it reflects reality; validation needs data from the real vehicle (screen: "needs data from the real vehicle"). | lesson m10 L1 (test 5; drone lab); Gundy-Burlet §III, p. 3 | lesson text; text |
| 29 | Recap (key, one block): frames first, up = −z, 13 numbers, tilt to move; lever + reaction torque, the mixer, exact answers verify. Cited on screen: lesson m10 L1; M&C §2.9.6, p. 55; Vallado §8.5, p. 529. | as rows 4, 5, 9, 14b, 17, 20, 23–28 | — |

## Computed on screen (no citation needed)

- Slide example: hover thrust T = m g, 1° roll (right side down), attitude held, RK4 with 1 ms steps:
  east 0.086 m, 0.342 m, 0.770 m after 1, 2, 3 s; 6.7 mm lower after 3 s → "about 77 cm sideways, 7 mm
  lower" (asserted). The tilt is drawn 12× larger (captioned).
- Hover example: m = 0.8 kg, g = 9.81 → f_i = 1.96 N ("about two newtons") (asserted).
- Rotor 1 alone: r_1 × [0, 0, −1]ᵀ has L < 0, M > 0, N = 0 (asserted); equal thrusts: lever torques sum to
  zero, yaw signs sum to zero (asserted).
- Tumble: J = diag(4, 7, 10) × 10⁻³ kg m², ω0 = (3, 0.5, 1.5) rad/s, no torque, RK4 4 ms, 4 s,
  q normalised each step: every ω component swings by more than 1 rad/s; |H_N| = |Jω| and E_rot change
  by less than 10⁻⁸ relative (asserted); H²/(2E) is 0.67 × 10⁻³ below J2, far from the
  intermediate-axis separatrix (asserted).
- RK4 convergence on the same tumble: error in ω after 2 s against a 0.5 ms reference, steps 16, 8, 4 ms;
  ratios printed on screen, each between 14.5 and 17.5 (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| `ρ1 ≤ ‖T‖ ≤ ρ2`; `‖T‖ ≤ Γ, ρ1 ≤ Γ ≤ ρ2` | Survey p. 20, Eqs. (37), (38) (σ → Γ, ρmin/ρmax → ρ1/ρ2 as in the lesson) |
| max · min · max (sketch) | Survey p. 34, Fig. 11 (b); p. 33 |
| `g = +g e3`, `h = −z`, "1 m up: z = −1 m" | lesson m10 L1 (course definition) |
| `v̇ = +g e3 + …` vs `v̇ = −g z_W + …` | lesson; Faessler p. 2, Eq. (2) |
| state table `p_N, v_N, q_BN, ω_B`, `3 + 3 + 4 + 3 = 13` | lesson; M&C p. 71 |
| `ṗ = v, v̇ = g e3 + F_N/m` | lesson (Newton in N); M&C p. 79 |
| `F_B = [0, 0, −T]ᵀ`, `F_N = ?` | lesson |
| `J ω̇ = τ − ω × Jω` | M&C p. 84, Eq. (3.81) (multiplied by J; M&C write L_B for τ) |
| `q̇ = ½ [ω; 0] ⊗ q` | M&C p. 71, Eq. (3.18); p. 84, Eq. (3.79d) |
| rotor table `1 front right (+a, +a)` …, `a = l/√2` | lesson table |
| `τ_i = r_i × [0, 0, −f_i]ᵀ + s_i c_τ f_i e3` | lesson ("lever" and "reaction" parts) |
| `z down: N > 0` for a clockwise body torque seen from above | lesson; right-hand rule |
| `L < 0` rolls left, `M > 0` nose up | lesson; computed |
| `[T; L; M; N] = B [f1; …; f4]`, `B = ?` | lesson |
| `τ = 0` for equal thrusts | lesson; computed |
| `f_i = mg/4` (inline, no \tfrac), `m = 0.8 kg: f_i ≈ 1.96 N` | lesson; computed |
| `v̇ = g e3` (rotors off, any attitude) | lesson |
| `E = ½ m‖v‖² + ½ ωᵀJω − m g z` | lesson (test 3) |
| `|H_N|`, `E_rot` flat; ω_B curves | computed; M&C pp. 79, 83 |
| `÷ 16.x` ratios for 16, 8, 4 ms | computed; Vallado p. 529 |
| "verification: code ↔ equations", "validation: model ↔ reality" | Gundy-Burlet §III, p. 3 |

## Lesson vs. book

No disagreement with the books found.

Citation slip in a lesson (report, not fixed here): lessons/m09/L3_convex_descent.md
cites "Malyuta Survey, p. 33 and Fig. 11" for the max–min–max profile. The
sentence is on p. 33, but Fig. 11 is printed on p. 34 (page image read). The
lecture cites "pp. 33–34, Fig. 11".

## Changes after the independent claim check

Verifier report: `L1_sixdof_model.verification.md` (51 blocks: 27 confirmed, 2 wrong, 3 unsupported,
19 OK-uncited). Changes made:

- #1 (WRONG, screen): the Masten fact was the caption of the generic point-mass sketch. The sketch is now
  captioned "Module 9: a point (sketch)". The fact has its own line, centred at the bottom of the slide:
  "later flown on: Masten test rocket · 7 flights". It fades out when block 2 starts.
- #26 (WRONG): "Like a reaction wheel, this is an internal torque" and the screen label "internal torque,
  as for a reaction wheel" are removed. M&C p. 99 defines internal torques as momentum exchange with no
  change of the net system momentum, while the model counts this term in τ. New narration: "The motor
  drives the propeller against the air drag, and the motor pushes back on the body. So the body is turned
  the other way." M&C §3.3.5 is removed from this block's citation and from the recap citation (#50).
  The coordinator corrected the lesson .md/.ipynb the same way; those files were not touched here.
- #19 (UNSUPPORTED): "They are real" became "Two of them are real effects in a Zurich paper", because
  the paper models rotor drag and propeller gyroscopic torques, not motor dynamics or ground effect.
- #35 (UNSUPPORTED): "studied" and "in a similar way" are removed. The paper was written before launch.
  New wording: "A NASA moon mission, built to study lunar dust, documented how it checked its spacecraft
  simulation." The first sentence is now "You cannot compare with flight data yet", which also removes
  a hiccup flagged in the take check.
- #47 (UNSUPPORTED, screen): "needs real flight data" became "needs data from the real vehicle".
- Optional #22 taken: "In this model, its only forces are the thrust and gravity."
- Layout (frame review):
  - "z = −2 m" is placed next to the climbed drone.
  - The ω arc radius is now 2.3, clear of the rotor discs.
  - The arm line runs from the hub edge to the disc edge, so it no longer crosses the "1".
  - The free-fall drone was moved down so it no longer covers its title. It now turns from +30° to −30°
    instead of to vertical, so no rotor disc lies on the gravity arrow.
  - Each "÷16.0" is centred over the gap above both bars.
  - The recap mixer thumbnail is smaller, so it no longer touches its caption or the thumbnail above.
  - mg/4 is written inline (no \tfrac).
  - The 1 s drone of the slide picture is dropped (0, 2, 3 s), so the drones no longer overlap.
  - Course map: the stray mark between boxes 02 and 03 was a frame of the Circumscribe rectangle on
    box 02 at the start of its animation. Module highlights now use Indicate.
- Lesson vs. book (from the verifier): the lesson's "internal torque, as for a reaction wheel: M&C §3.3.5"
  disagreed with M&C p. 99. The coordinator has fixed the lesson.

Final render (after these changes): 8.8 min, 0 VISUAL, 6 silences, all of them the planned question
pauses (2.7–3.8 s), 0 style warnings. Audio audit of the clips and of the mp4: 0 clipping, 0 clicks,
0 overlaps. Items left, all recogniser ambiguities confirmed by a separate transcription:
- "Masten" is transcribed "Mastin" (same sound; the verifier agrees).
- "plus g" is transcribed "plus three" with beam 5, but "plus g" with beam 1.
- "a" is transcribed "the" in the goals block; the block transcribes correctly as a whole.
- "kilogram", "newtons" and "millisecond" are written as kg, N and ms.
- The take check reports a 70 ms "hiccup" in the block "You cannot compare with flight data yet…",
  between "physics" and "gives". All words are transcribed intact; the verifier did not hear it in r2.
