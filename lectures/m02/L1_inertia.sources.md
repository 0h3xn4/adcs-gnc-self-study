# m02.L1 — Inertia: composite bodies and principal axes: claims table

Lecture source: `lectures/m02/L1_inertia.py` (five ideas, each with a prediction
pause and/or a quick check; recap as a picture montage; layout, helpers and
colours from the approved M01 lectures L1–L3).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. **Vallado** = *Fundamentals of
Astrodynamics and Applications*, 4th ed., 2013. Pages are printed page numbers.
"Page image" means that I read the passage or equation from a rendered image of
the page, not from the text layer. Page images read in this session: M&C pp. 20,
28, 40, 67, 71, 78, 80, 81, 82, 83, 84, 87, 88, 104; Vallado p. 529. Text layer
read: M&C pp. 67, 78–84, 87–88, 104.

**Notation (stated here, checked on the pages).** M&C write J for the moment of
inertia tensor and reserve I for the identity (p. 82, footnote 6); the course
and the lecture write I for the inertia and I₃ for the identity, as the lesson
does. M&C write rⁱᶜ for the position of mass point i from the centre of mass;
the lesson and the lecture write ρ. M&C's principal-axis matrix A_BP has the
axes as columns (Eq. 3.71); the course uses A_PB = A_BPᵀ with the axes as rows,
so Eq. (3.71) reads A_PB I_B A_PBᵀ = diag(I₁, I₂, I₃) (lesson text). The
ascending order I₁ ≤ I₂ ≤ I₃ is the course convention (M&C label J₁ < J₂ < J₃
for the triaxial discussion, p. 87). The frame change I_B = A_BN I_N A_BNᵀ is the
passive form of Eq. (3.66) with Eq. (2.52) (M&C p. 81 write A_BI J_I A_BIᵀ = J_B).

**Examiner rule.** The lecture does not show or speak: the closed-form
eigenvalues of a 2×2 block (derivation D2); any cylinder moment or the end-face
shift (derivation D1); the m₁m₂/(m₁+m₂) d² shortcut of the composite drill; a
box-inertia formula (graded `inertia_box`; part inertias are given as numbers);
the fix that makes the eigenvector frame right-handed (lesson exercise; the
lecture only shows that `eigh` returns det = −1 for its example and says
"finding a fix … is your exercise"); the proof of the parallel-axis theorem
(lesson exercise; only the result); why the validity test needs the principal
moments (lesson exercise; named only). The worked numbers (dumbbell, bus +
panel, diag(10, 20, 30) turned 30°, moments 2, 3, 6) are fixed examples. The
frame-change example uses a turn about axis 1; the drill uses axis 3.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Explorer 1, the first Earth satellite successfully launched by the US, was pencil-shaped and intended to spin about its longitudinal axis; it entered a flat spin, a rotation about an axis perpendicular to the preferred axis. | M&C §3.3.3.2, p. 88 | text + page image |
| 2 | The flat spin was attributed to energy dissipation in the flexible (wire turnstile) antennas; which axis the body ends up on depends on its moments of inertia (energy falls to H²/J_max: spin about the major axis; a minor-axis spin goes flat). | M&C §3.3.3.2, p. 88 | text + page image |
| 3 | Recap of M01 L4: kinematics covers motion without forces or torques; q̇ = ½ [ω;0] ⊗ q (M&C: ½ ω ⊗ q with ω as a pure quaternion); RK4 needs four evaluations (slopes) per step. | M&C Ch. 3, p. 67; §3.2.1, p. 71, Eq. (3.18); Vallado §8.5, p. 529, Eq. (8-6) | page images |
| 4 | Translational momentum p = m v; in rotation H plays the role of p, ω that of v, and H is not a scalar multiple of ω in general; H = I ω about the CM (body frame). | M&C Ch. 3, p. 67; §3.3.2, p. 81, Eq. (3.66) (and p. 80, Eq. 3.63) | page images |
| 5 | Definition: I = Σ mᵢ (‖ρᵢ‖² I₃ − ρᵢ ρᵢᵀ), ρ from the centre of mass. | M&C §3.3.2, p. 80, Eq. (3.64) | page image |
| 6 | Diagonal elements: mass times squared distance from that axis, I₁₁ = Σ m (ρ₂² + ρ₃²); off-diagonal: I₁₂ = −Σ m ρ₁ρ₂. | M&C §3.3.2, p. 81, Eq. (3.69a, d) | page image |
| 7 | Some authors call the off-diagonal elements the products of inertia, others their negatives; notation varies; the inertia is defined about a point in the frame in which the ρ are represented. | M&C §3.3.2, p. 82 and footnote 6; p. 80 (text after Eq. 3.64) | page images |
| 8 | Key: H = I ω; in general H and ω point in different directions. | M&C Ch. 3, p. 67; §3.3.2, p. 81, Eq. (3.66) | page images; numeric |
| 8b | Each part's inertia about its own CM is the starting point ("Suppose you know …"); M&C: these subassembly MOIs "can be directly measured or computed". | M&C §3.3.2, p. 81, Eq. (3.68) and text after it | page image |
| 9 | Parallel-axis theorem: I_O = I_cm + m(‖r‖² I₃ − r rᵀ), r = offset of the part's CM. | M&C §3.3.2, p. 81, Eq. (3.67) | page image |
| 10 | Each diagonal term of the shift is m(‖r‖² − r_k²) = m × squared distance from that axis ≥ 0, so a shift never reduces a moment. | follows from M&C §3.3.2, p. 81, Eq. (3.67) (diagonal of the shift term); lesson L1 "Parallel-axis theorem" | page image; numeric (asserted) |
| 11 | Composite, in three steps (spoken and on screen): total mass and CM (Eq. 3.54); shift each part to the composite CM and add (Eq. 3.68); M&C: this is the method used to compute MOIs in practice. | M&C §3.3.1, p. 78, Eq. (3.54); §3.3.2, p. 81, Eq. (3.68) and text after it | page images |
| 12 | Quick check: parts must be in the same frame (axes) before they are added; a part mounted at an angle needs a frame change first. | M&C §3.3.2, p. 81, Eq. (3.68) (all terms in one frame); lesson L1 "Composite bodies" | page image |
| 13 | Key: shift every part to the overall CM in a common frame, then add; a shift never reduces a moment. | M&C §3.3.2, p. 81, Eqs. (3.67), (3.68) | page image |
| 14 | H and ω both transform with A_BN; with H = I ω this gives I_B = A_BN I_N A_BNᵀ; the inertia is a second-rank tensor and transforms by Eq. (2.52). | M&C §3.3.2, pp. 80–81, Eq. (3.66) and footnote 5; §2.4, p. 28, Eq. (2.52) | page images; numeric (asserted) |
| 15 | The trace does not change under the frame change (cyclic invariance of the trace); the eigenvalues (principal moments) do not change either. | M&C §2.1, p. 20, Eq. (2.11c); §3.3.2, p. 82, Eq. (3.70) (with the lesson's one-line argument) | page images; numeric (asserted) |
| 16 | Key: the inertia turns with A_BN on both sides; trace and eigenvalues stay the same. | M&C §3.3.2, p. 81, Eq. (3.66); §2.1, p. 20, Eq. (2.11c) | page images |
| 17 | H and ω are parallel if and only if the body rotates about a principal axis. | M&C §3.3.2, p. 83 (text after Eq. 3.74) | page image; numeric (asserted) |
| 18 | A real symmetric I has three orthogonal eigenvectors (principal axes) and three real eigenvalues (principal moments); in the principal frame I is diagonal. | M&C §3.3.2, p. 82, Eqs. (3.70), (3.71) | page image |
| 19 | An eigenvector is determined only up to a scale factor (so also its sign); a proper orthogonal (rotation) matrix has determinant +1. `np.linalg.eigh` returns the eigenvectors as columns; for the lecture's example their frame has det = −1 (computed). | M&C §2.8, p. 40 (text after Eq. 2.101); §2.4, p. 28 (proper orthogonal matrices, det = +1); numpy run in the scene code | page images; numeric (asserted) |
| 20 | Any axis of rotational symmetry is a principal axis; with two equal moments, the axes in that plane can be any perpendicular pair (forming a right-handed triad with the symmetry axis). | M&C §3.3.2, p. 82; §3.3.3.1, p. 87 | page images |
| 21 | Key: each principal axis is an eigenvector of I; only about such an axis do H and ω line up. | M&C §3.3.2, pp. 82–83, Eq. (3.70) | page images |
| 22 | In principal axes I₁ + I₂ − I₃ = 2∫ρ₃² dm ≥ 0 (from Eqs. 3.72a–c); so each principal moment is at most the sum of the other two: the triangle inequality. | M&C §3.3.2, p. 82, Eqs. (3.72), (3.73) | page image; numeric (random bodies asserted) |
| 23 | Equality only if all the mass is in one plane (flat plate); the principal moments are all positive unless all the mass lies on one straight line. | M&C §3.3.2, p. 82, Eq. (3.73) and text before it | page image; numeric (planar body asserted) |
| 24 | Quick check: moments 2, 3, 6 violate the triangle inequality (6 > 2 + 3). Why the test needs principal moments: named as a lesson exercise only. | M&C §3.3.2, p. 82, Eq. (3.73) | page image |
| 25 | Key: each principal moment is at most the sum of the other two. | M&C §3.3.2, p. 82, Eq. (3.73) | page image |
| 26 | Recap (key, two blocks): the first four takeaways, then the triangle inequality. | M&C §3.3.2, pp. 81–83, Eqs. (3.66)–(3.68), (3.70); §2.1, p. 20; then M&C §3.3.2, p. 82, Eq. (3.73) | as rows 8, 13, 16, 21, 25 |

## Computed on screen (no citation needed)

- Dumbbell: 2 kg at ±ρ, ρ = (1, 0.5, 0) m; distances 0.5 m from b₁, 1 m from b₂;
  I = [[1, −2, 0], [−2, 4, 0], [0, 0, 5]] kg m²; ω = b₁ gives H = (1, −2, 0);
  ω = b₂ gives H = (−2, 4, 0); neither parallel to ω (asserted).
- Bus 100 kg, I = diag(40, 30, 35) kg m² about its own CM; panel 20 kg,
  I = diag(1.6, 0.2, 1.8) kg m² about its own CM, CM at (0, 2.4, 0.6) m from the bus
  CM (bus axes). Panel about the bus CM: I₁₁ from 1.6 to 124.0 (asserted). Composite
  CM (0, 0.4, 0.1) m; composite I = [[143.6, 0, 0], [0, 36.2, −24.0], [0, −24.0, 132.8]]
  kg m² (asserted, and checked independently against a point cloud summed with the
  definition, without the parallel-axis theorem).
- Frame change: I_N = diag(10, 20, 30), A_BN = R₁(30°): I_B = [[10, 0, 0],
  [0, 22.50, 4.33], [0, 4.33, 27.50]]; trace 60 in both; eigenvalues 10, 20, 30;
  H_B = A H_N checked for a sample ω (asserted). The drawn b₂, b₃ are rows 2, 3 of R₁(30°).
- Principal axes of the spacecraft: 30.6, 138.4, 143.6 kg m² (b₁ is the major axis);
  minor axis 13.2° from b₂ in the b₂–b₃ plane, intermediate at 103.2°; `eigh`
  columns have det = −1; A_PB I A_PBᵀ = diag (asserted). Dial: H = I ω for ω in the
  b₂–b₃ plane, drawn as a direction; parallel at 13.2° and 103.2° (asserted).
  About the minor axis H = 30.6 ω (asserted). Quick check (since 2026-12-15,
  SRC-V01-06): the question shows only ω along the minor axis (13.2° from b₂,
  no H); H appears with the answer, along ω.
- Triangle check: 143.6 ≤ 30.6 + 138.4 = 169.0; 6 > 2 + 3 (asserted); 200 random
  point-mass bodies satisfy the inequality, and a planar body gives equality (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| recap: ω(t) → q(t), "kinematics: no torques" | M&C p. 67 |
| recap: q̇ = ½ [ω; 0] ⊗ q, "newest turn on the left" | M&C p. 71, Eqs. (3.17), (3.18) (ω ⊗ q with ω a pure quaternion; δq on the left in Eq. 3.17) |
| recap: "RK4: four slopes per step" | Vallado p. 529, Eq. (8-6) and text |
| p = m v, "same direction" | M&C p. 67 |
| H = I ω, "about the center of mass" | M&C p. 81, Eq. (3.66) (J → I) |
| I = Σ mᵢ(‖ρᵢ‖² I₃ − ρᵢρᵢᵀ) | M&C p. 80, Eq. (3.64) (J → I, rⁱᶜ → ρᵢ) |
| I₁₁ = Σ mᵢ(ρᵢ₂² + ρᵢ₃²), I₁₂ = −Σ mᵢ ρᵢ₁ρᵢ₂ | M&C p. 81, Eqs. (3.69a), (3.69d) |
| "products of inertia: I_kℓ or −I_kℓ?", "note point and frame" | M&C p. 82 and footnote 6; p. 80 |
| numeric I of the dumbbell, H columns | computed (asserted) |
| I_O = I_cm + m(‖r‖² I₃ − r rᵀ) | M&C p. 81, Eq. (3.67) (p → O, c → cm) |
| m(‖r‖² − r_k²) ≥ 0 | diagonal of the Eq. (3.67) shift term |
| r_cm = Σ m_k r_k / Σ m_k | M&C p. 78, Eq. (3.54) |
| I = Σ_k [I_k + m_k(‖d_k‖² I₃ − d_k d_kᵀ)] (d_k = offset of part k from the composite CM) | M&C p. 81, Eq. (3.68) |
| H_B = A_BN H_N, ω_B = A_BN ω_N; I_B = A_BN I_N A_BNᵀ | M&C p. 81, Eq. (3.66); p. 28, Eq. (2.52) |
| 10 + 20 + 30 = 60 = 10 + 22.5 + 27.5; eigenvalues 10, 20, 30 | computed; M&C p. 20, Eq. (2.11c) |
| A_PB I_B A_PBᵀ = diag(I₁, I₂, I₃), "rows of A_PB = the axes, in B" | M&C p. 82, Eq. (3.71) with A_PB = A_BPᵀ (lesson) |
| "eigenvectors: principal axes", "eigenvalues: principal moments" | M&C p. 82, Eq. (3.70) and text |
| "np.linalg.eigh: axes as columns, det = −1", "need det A_PB = +1" | computed; numpy documentation behaviour checked by the asserted run; M&C p. 28 |
| "symmetry axis: a principal axis", "two equal moments: any perpendicular pair works" | M&C p. 82; p. 87 |
| course order I₁ ≤ I₂ ≤ I₃ | course convention (lesson L1) |
| I₁ + I₂ − I₃ = 2∫ρ₃² dm ≥ 0 "(principal axes)", I_k ≤ I_ℓ + I_m, "triangle inequality" | M&C p. 82, Eqs. (3.72a–c), (3.73) (lesson's integral form) |
| "equal: all mass in one plane", "zero only if all mass on a line" | M&C p. 82 |
| 143.6 ≤ 30.6 + 138.4, 6 > 2 + 3 | computed (asserted) |

## Lesson text versus book

Checked `lessons/m02/L1_inertia.md` against the pages above. The formulas agree
(with J → I, A_BP → A_PBᵀ): Eqs. (3.64), (3.66), (3.67), (3.68), (3.69), (3.70),
(3.71), (3.72), (3.73), (2.52), (2.11c); the sign-convention remark (p. 82,
footnote 6); the eigenvector scale (p. 40); equal moments (p. 87); "the method
used to compute MOIs in practice" (p. 81). Remarks, no disagreement:

- The lesson cites the proper-orthogonal definition as "M&C §2.5, p. 28". On
  p. 28 that paragraph comes before the §2.5 heading, so it belongs to §2.4.
  The lecture cites §2.4, p. 28.
- The lesson writes the definition as an integral over dm; M&C Eq. (3.64) is the
  sum over point masses. The lecture uses the sum (its example is two point
  masses) and the lesson's integral form for the triangle relation.
- M&C state the triangle inequality as Eq. (3.73) and the relation
  I₁ + I₂ − I₃ = 2∫ρ₃² dm follows from Eqs. (3.72a–c); the lesson says "from
  M&C Eq. 3.72". Same.

## Left out (no source read, or a spoiler)

- Kinetic energy (Eq. 3.75), Euler's equation (3.81) and the gravity-gradient torque
  (3.155) were read (pp. 83, 84, 104) but are not shown: lessons 2 and 4.
- Davis–Kahan sensitivity of nearly equal moments (Yu, Wang & Samworth 2014): not
  re-read in this session, so not in the lecture.
- Box, cylinder and other closed-form part inertias: graded function / derivation D1.
- 2×2 eigenvalue formula: derivation D2.
- The handedness fix, the parallel-axis proof, and "why principal moments": lesson
  exercises, named only.

## Narration changes for the voice (Phonon, Preston)

- "axes" (plural) avoided in narration where possible ("frame" instead of
  "axes"; "principal axis" singular); the screen keeps "axes".
- "NumPy's eigen solver" for `np.linalg.eigh` (not spoken as a code name).
- Numbers spoken as words; units mostly not spoken.

Changes after the first render (Whisper or the signal checks):

- "A CAD file gives …" was read as a matrix symbol ("matrix A, C A D"): then "Your
  design model gives …". After verification (#16, no source for what a design
  model outputs) it is now "Suppose you know each part's inertia about that part's
  own center of mass." with a citation of Eq. (3.68); the screen label is "given:
  each part / about its own CM" (no "CAD").
- Verification #20: "in two steps" → "in three steps", to match the three numbered
  steps on screen; step 3 appears with "Then add them all up."
- "Which axis wins" (heard "winds") → "Which axis it ends up on".
- "The quaternion rate is one half, times omega, times q" ("one half" dropped) →
  "The quaternion rate is omega times q, divided by two".
- "The off-diagonal elements carry a minus sign" (dropped in the plain tone) →
  "Off the diagonal, the elements carry a minus sign".
- "its transpose" (heard "it's") → "the transpose".
- Hiccups: "No. H is minus two, four, zero. It tilts …" → "No. Now H is minus two,
  four, and zero. It leans …"; recap intro "Here is a quick look back …"; recap key
  "Finally, each principal moment …" still had a hiccup near its end, so the
  recap is now two key blocks; the last one says "And no principal moment is
  larger than the other two added together."
