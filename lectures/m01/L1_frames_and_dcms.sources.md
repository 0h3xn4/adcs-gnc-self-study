# m01.L1 — Frames and direction cosine matrices: claims table (v6)

Lecture source: `lectures/m01/L1_frames_and_dcms.py` (v6: six ideas, each
ending in a quick check; recap as a picture montage).
Key: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. Pages are printed page numbers.
"Page image" means that I read the equation from a rendered image of the page,
not from the text layer. In the v6 session I re-read every cited page as a
page image: M&C pp. 25, 26, 27, 28, 31, 40, 41, 42, 43, 55.

M&C writes a generic DCM as `D_{F'F}` in §2.4 and uses `A` for attitude
matrices from §2.8 (p. 40) on. The lecture uses `A` throughout, with the
course frames N (reference) and B (body).

## What changed in v6 (learner review 2)

- Narration: no colons or semicolons, no lone interjections ("Honestly,"
  removed), no reported questions, questions to the viewer in their own
  `tone="question"` blocks, takeaways as one `tone="key"` sentence,
  plain-words restatements as `tone="plain"`. Lone "A" (read as the article)
  is replaced by "the matrix" / "the transpose".
- Takeaway cards are replaced by quick checks (question, 2 s pause, answer
  shown on the picture, one key sentence). Removed for length: the
  separate chapter-1 prediction (the quick check replaces it), the
  chapter-3 swap-matrix check (the b3 flip is now the quick check), the
  "Put in thirty degrees" block, and the separate "What do you get?"
  pause in the small-angle trap.
- Example vector: **r_N = (0.60, 0.80, 0.90)** (was 0.20, 0.90, 0.80) in a
  new view (azimuth 25°, elevation 25°, longer axes), so that all three
  shadows are clearly visible. All dependent numbers recomputed:
  r_B = A r_N = (0.92, 0.39, 0.90); at 60°: (0.99, −0.12, 0.90).
- Every numeric vector and matrix is one LaTeX bmatrix (`col_vector`,
  `matrix_tex`); live values are rebuilt with `always_redraw`.
- No slide is removed inside the say block that talks about it.

**Status column.** *unchanged* = same claim, same wording and same source as
the verified version (v3 row given). *reworded* = same claim and source, new
wording (often only a colon replaced by a full stop, or a takeaway sentence
split off). *new* = claim not in the verified version. The verifier must
re-check every *reworded* and *new* row: 1–8, 10–37.

| # | claim (paraphrase) | source + location | how checked | status |
|---|---|---|---|---|
| 1 | Attitude determination is basically about estimating one matrix, which takes vectors from a frame fixed in space to a frame fixed in the spacecraft. | M&C §2.8, p. 40 | text + page image | reworded (v3 #1; colon → full stop; closing sentence dropped) |
| 2 | A vector exists on its own, independent of any frame; its components depend on the frame. | M&C §2.4, p. 25 | text + page image | reworded (v3 #2; "Honestly," removed) |
| 3 | The components in N are the projections ("shadows") of the vector on the N axes (dot products with the basis vectors). The values 0.6, 0.8, 0.9 are the example's own numbers. | M&C §2.4, p. 25, Eq. (2.41) | page image | reworded (v3 #3; new example numbers) |
| 4 | Passive view: a fixed vector, described in a new frame. | M&C §2.4, p. 26 | text + page image | reworded (v3 #4; colons → full stops) |
| 5 | `r_B = A_BN r_N`; read the subscripts from right to left, from N to B. | M&C §2.8, p. 40, Eq. (2.99) | page image | reworded (v3 #5; colon → full stop) |
| 6 | Worked product A·r_N = (0.92, 0.39, 0.90) (computed) equals the B numbers shown before. | M&C §2.8, p. 40, Eq. (2.99) | page image; numbers computed | reworded (v3 #6; new numbers, takeaway moved to #8) |
| 7 | Quick check: when the body turns on to 60°, only r_B changes; r_N stays (0.6, 0.8, 0.9) because the vector itself does not move (passive view). New r_B values computed. | M&C §2.4, p. 26 | text + page image; numbers computed | new |
| 8 | Key: one arrow has many sets of numbers; A_BN turns the N numbers into the B numbers. | M&C §2.8, p. 40, Eq. (2.99) | page image | reworded (v3 #6 takeaway) |
| 9 | Entry (1,1) is the dot product b1·n1. Both are unit vectors, so it is the cosine of the angle between them, hence "direction cosine matrix". | M&C §2.4, pp. 25–26, Eq. (2.43b) and text on p. 26 | page image | unchanged (v3 #7) |
| 10 | The first row holds the cosines of b1 with n1, n2, n3, so row 1 is b1 written in N components. (The cos 30°, cos 60°, cos 90° check is now its own uncited, computed block.) | M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45) | page image | reworded (v3 #8; "In other words:" → "So") |
| 11 | Columns are the reference axes in B components; column 1 is n1 as seen from the body. | M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45); p. 27 text | page image | reworded (v3 #9; takeaway moved to #13) |
| 12 | Quick check: row 2 tells where b2 points; it reads (−0.5, 0.87, 0) = b2 in N (numbers computed). | M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45) | page image; numbers computed | new |
| 13 | Key: rows of A_BN are the body axes in N, columns are the reference axes in B. | M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45); p. 27 text | page image | reworded (v3 #9 takeaway) |
| 14 | Round trip N→B→N gives the identity, so transpose times matrix is I and the inverse is the transpose. | M&C §2.4, pp. 26–27, Eqs. (2.44), (2.48) | page image | reworded (v3 #10; "Test one is a round trip"; no lone "A") |
| 15 | Plain words: the rows are unit vectors and mutually perpendicular; they are the body axes. (The numeric check is now its own uncited, computed block.) | M&C §2.4, p. 27 (text below Eq. 2.48) | text + page image | reworded (v3 #11) |
| 16 | The determinant of an orthogonal matrix is ±1; a real attitude has +1. | M&C §2.4, p. 28; §2.8, p. 40 | text + page image | reworded (v3 #12; flip demo moved to an uncited block) |
| 17 | Quick check (flip of b3): the rows still pass test one, but det is now −1; the frame has turned inside out, right-handed to left-handed; attitude matrices never do that. | M&C §2.4, p. 28; §2.5, p. 31; §2.8, p. 40 | text + page image | reworded (v3 #13 without the takeaway; the flip is now the chapter's quick check) |
| 18 | Key: a real attitude matrix has its transpose as its inverse and a determinant of +1. | M&C §2.4, pp. 27–28; §2.8, p. 40 | text + page image | reworded (v3 #13 takeaway) |
| 19 | `A_HF = A_HG A_GF`; the two G's in the middle sit next to each other and cancel (narration reworded 2026-12-02: "inner G's" sounded like "energies"). | M&C §2.4, p. 27, Eq. (2.47) | page image | reworded (v3 #14, first part) |
| 20 | Plain words: the newest rotation stands on the left (a reading of Eq. 2.47). | M&C §2.4, p. 27, Eq. (2.47) | page image | reworded (v3 #14, second part) |
| 21 | Quick check: with a fourth frame K after H, `A_KF = A_KH A_HG A_GF` (Eq. 2.47 applied twice), so A_KH goes on the far left. | M&C §2.4, p. 27, Eq. (2.47) | page image | new |
| 22 | Key: chains read right to left; the newest rotation stands on the left. | M&C §2.4, p. 27, Eq. (2.47) | page image | reworded (v3 #14 takeaway) |
| 23 | Rotation of N about its third axis in the positive sense (e3 = e1 × e2, out of the screen). | M&C §2.9.1, p. 42 (text below Eq. 2.107) | page image | reworded (v3 #15; "Good news:" removed) |
| 24 | Row 1 = shadows of b1 on the N axes: cos a, sin a, 0. | M&C §2.4, pp. 25–26, Eq. (2.43b) | page image; drawn on screen | reworded (v3 #16; colon → full stop) |
| 25 | Row 2 = (−sin a, cos a, 0); row 3 = (0, 0, 1). | M&C §2.4, pp. 25–26, Eq. (2.43b) | page image; drawn on screen | reworded (v3 #17; "And" removed) |
| 26 | The book writes all three elementary rotations; for axes 1 and 3 the +sin entry is above the diagonal ((2,3) and (1,2)). | M&C §2.9.6, p. 55, Eq. (2.164) | page image | reworded (v3 #18; the question is now its own block) |
| 27 | For axis 2 the +sin entry is below the diagonal, at (3,1); the positions follow the cycle (1,2), (2,3), (3,1). | M&C §2.9.6, p. 55, Eq. (2.164) | page image (cycle = observation of the printed matrices) | reworded (v3 #19 without the takeaway) |
| 28 | Quick check: R3(90°) has row 1 = (0, 1, 0): b1 lies along n2, its shadow on n1 is 0 and on n2 is 1 (computed, shown on the shadow picture). | M&C §2.4, pp. 25–26, Eq. (2.43b) | page image; numbers computed | new |
| 29 | Key: build any rotation from shadows, row i = b_i projected onto the N axes. | M&C §2.4, pp. 25–26, Eq. (2.43b) | page image | reworded (v3 #19 takeaway) |
| 30 | Euler's theorem: any rotation is about one fixed axis e with the same components in both frames, `A e = e`; e is an eigenvector with eigenvalue 1. | M&C §2.8, pp. 40–41, Eq. (2.100) | page image | reworded (v3 #20; "the matrix times e") |
| 31 | The book writes the single turn as a formula in axis and angle (Eq. 2.108 on screen). | M&C §2.9.1, p. 42, Eqs. (2.105)–(2.108) | page image | reworded (v3 #21, first part) |
| 32 | Plain words: along the axis nothing changes; around the axis everything turns by ϑ. | M&C §2.9.1, p. 42, Eqs. (2.105)–(2.108) | page image | reworded (v3 #21, second part) |
| 33 | The trace depends only on the angle (shown by computation: tr A stays 0.00 while the axis swings at a fixed 120°). | M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113) | page image | reworded (v3 #22, first part) |
| 34 | The angle is an inverse cosine of a simple function of the trace; the function is the target of derivation D1 and is not shown. | M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113) | page image | reworded (v3 #22, second part) |
| 35 | atan2 fix: cosine from the trace, sine from the antisymmetric part (the matrix minus its transpose; its off-diagonal differences are 2 sin ϑ · e). The green curve is computed. | M&C §2.9.1, p. 43, Eqs. (2.112), (2.114) | page image | reworded (v3 #23; the red-curve part is now its own uncited, computed block) |
| 36 | Key: every attitude is one turn about one axis (Euler's theorem); for small angles read the angle back with the arc tangent (conclusion of the on-screen computation, using Eqs. 2.112/2.114). | M&C §2.8, p. 40; §2.9.1, p. 43, Eqs. (2.112), (2.114) | text + page image | reworded (v3 #24; p. 43 added) |
| 37 | Recap montage of keys #8, #13, #18, #22, #29, #36. | M&C §2.4, pp. 25–28; §2.8, p. 40; §2.9.1, p. 43 | as those rows | reworded (v3 #25) |

## Intro (new, learner decision: context before chapter 1)

Added between the title card (row #1) and chapter 1, in the order the learner
set: big picture with one real mission → course map → prerequisites (first
lecture, so no recap) → learning goals (`tone="key"`) → agenda. Nothing else
in the lecture changed. I read M&C Ch. 1, pp. 1–6 in full (text layer; no
formulas involved).

| # | claim (paraphrase) | source + location | how checked | status |
|---|---|---|---|---|
| I1 | Attitude determination and control has two jobs: find out which way the spacecraft points, then turn it so that it points where you want. | M&C Ch. 1, p. 1 (first sentence of the chapter) | text | new (intro) |
| I2 | Hubble (an inertially pointing spacecraft) holds its main mirror on one fixed spot in the sky for several hours, to collect enough faint light for an image. | M&C Ch. 1, p. 3 (pointing modes paragraph) | text | new (intro) |
| I3 | Hubble locks onto a target without deviating more than 7/1000 of an arcsecond, about the width of a human hair seen from about 1.5 km. | M&C Ch. 1, p. 6 (attitude control history paragraph) | text | new (intro) |

Course statements in the intro (not technical claims; checked against the
course content):
- "Module one, lesson one, the first lecture of the course" and the course
  map: `course_map("m01.L1")`, built from `gnclab/content/`.
- "Euler angles and quaternions come next": m01.L2 "Euler angles and gimbal
  lock", m01.L3 "Quaternions" (`gnclab/content/m01.py`).
- "In Module six, you build an attitude filter": m06.L4 "Multiplicative EKF
  for attitude" (`gnclab/content/m06.py`); roadmap row 6 (MEKF).
- Prerequisites (vectors, dot products, matrix times vector): what the
  lecture itself uses; no claim about the course's entry requirements.
- Learning goals: the three objectives of m01.L1 in `gnclab/content/m01.py`
  (passive meaning of A_BN; R1, R2, R3 and composition order; axis and angle
  from a DCM), plus "read the body axes from the rows" (chapter 2). The
  "also near 0 and 180 deg" part of objective 3 is not promised, because the
  lecture shows only the small-angle case.
- Agenda: the six chapter headings of the lecture plus the recap.

Uncited intro blocks: course map, prerequisites, learning goals, agenda
(course statements, see above).

## Uncited `say` blocks (questions, descriptions, computed results)

"Now a second frame arrives …" (description); every `tone="question"` block
(prediction questions and quick-check questions); "Someone hands you this
matrix …"; "Check it on the picture …" (cos 30°, cos 60°,
cos 90°, computed); "A practical worry …" (motivation); "Check our matrix …"
(computed dot products); the drone order setup, "Let's watch …" and "They end up
different …" (computed demo); "Back to
the drone …" (description); "Let's compute it for our drone …" (computed);
the small-angle trap ("… You get zero. Exactly zero …") and "Now the whole picture …"
(computed); the quick-check answer on the plot (computed); "Here are the six
ideas again …"; the notebook pointer.

## Computed on screen (no citation; code in the lecture file)

- Example attitude `A_BN = R3(30°)` with rows (0.87, 0.50, 0), (−0.50, 0.87, 0), (0, 0, 1).
- `r_N = (0.60, 0.80, 0.90)`, `r_B = A r_N = (0.92, 0.39, 0.90)` (asserted in code), with the live r_B column while B turns; at 60°: `r_B = (0.99, −0.12, 0.90)` (asserted).
- Row 1 = (cos 30°, cos 60°, cos 90°); row1·row1 = 0.75 + 0.25 = 1, row1·row2 = 0.
- Order demo: `R3(90°)R1(90°) = [[0,0,1],[−1,0,0],[0,−1,0]]` versus `R1(90°)R3(90°) = [[0,1,0],[0,0,1],[1,0,0]]`; the red axis ends along n3 and along n2 respectively.
- `R3(90°)` row 1 = (0, 1, 0).
- Euler axis and angle of `R3(90°)R1(90°)`: e = (1, −1, 1)/√3, ϑ = 120° (asserted). Single-turn sweep lands on the two-turn attitude.
- tr A stays at 0.00 while the axis swings (angle fixed at 120°).
- `cos(1e-8) == 1.0` in IEEE double; `arccos` then returns exactly 0.
- Plot (`trap_data()`): 40 random axes (seed 1), angles 10⁻⁹…10⁻¹ rad, median relative error of `arccos((tr A − 1)/2)` (red) versus `atan2(‖vee(A − Aᵀ)‖/2, (tr A − 1)/2)` (green). At 10⁻⁷ rad the red error is 10^−1.94 ≈ 1 %, the green one is at machine precision.

## Left out (no source)

- The lesson's claim that scipy, graphics code and robotics libraries are active is not in M&C. Not used.
- The lesson's "arccos loses about half the digits" is not in M&C. Shown only as a computation.
- A quick check on the trace (e.g. "trace 3 → angle 0") was not used: it would give away derivation D1.

## v7 visuals (2026-12-06): on-screen formulas and where they were checked

The visuals were rebuilt from scratch on a fixed layout grid; the narration
is unchanged (see "Narration changes"). Every formula on screen, with the
page image it was checked against in this session:

| on screen | checked against |
|---|---|
| `r_N = [0.60, 0.80, 0.90]` (shadows on n1, n2, n3) | M&C p. 25, Eq. (2.41) (components = dot products with the basis vectors); numbers from the example vector |
| `r_B = A_BN r_N`, "from N to B" | M&C p. 40, Eq. (2.99) `A_GF x_F = x_G` |
| `A_BN · r_N = r_B` with numbers; live r_B while B turns | computed (numpy, asserted: 0.92, 0.39, 0.90; at 60°: 0.99, −0.12, 0.90) |
| `A_11 = b_1 · n_1 = cos 30°` | M&C p. 25, Eq. (2.43b) (element (i,j) = e'_i · e_j, F' = B, F = N); p. 26 first sentence |
| `row 1 = b_1 in N`, `column 1 = n_1 in B`, `row 2 = b_2 in N` | M&C p. 26, Eqs. (2.45a), (2.45b) |
| `(cos 30°, cos 60°, cos 90°)` | computed |
| `A_NB A_BN = I`, `A_BN^T A_BN = I`, `A_BN^{-1} = A_BN^T` | M&C p. 27, Eq. (2.48) and the text below it; p. 26, Eq. (2.44) |
| `b_1·b_1 = 0.75 + 0.25 = 1`, `b_1·b_2 = −0.43 + 0.43 = 0` | computed (numpy, asserted) |
| `det A = ±1` (every orthogonal matrix), `attitude: det A = +1` | M&C p. 28 (det of an orthogonal matrix, SO(n)); p. 40 (SO(3)) |
| `A^T A = I ✓`, `det = −1`, "left-handed" | computed for the flipped frame; M&C §2.5 p. 31 |
| `R3(90°)R1(90°)` ≠ `R1(90°)R3(90°)` (integer matrices) | computed |
| `A_HF = A_HG A_GF`; `A_KF = A_KH A_HG A_GF` | M&C p. 27, Eq. (2.47) |
| `R_3(a) = [[cos a, sin a, 0], [−sin a, cos a, 0], [0, 0, 1]]` | M&C p. 55, Eq. (2.164), factor `A(e_3, φ)` |
| `R_1`, `R_2`, `R_3` with c, s; `+s at (1,2), (2,3), (3,1)` | M&C p. 55, Eq. (2.164), the three factors |
| `R_3(90°): row 1 = [0 1 0]` | computed |
| `A e = e` | M&C p. 40, Eq. (2.100) |
| `e = (1/√3)(1, −1, 1)^T`, `ϑ = 120°` | computed (numpy, asserted) |
| `A(e,ϑ) = cos ϑ I_3 − sin ϑ [e×] + (1 − cos ϑ) e e^T` | M&C p. 42, Eq. (2.108) |
| `tr A = 0.00` while the axis moves | computed (Eq. 2.112, p. 43) |
| `ϑ = cos⁻¹(f(tr A))` (f not shown: derivation D1) | M&C p. 43, Eq. (2.113) |
| `ϑ = 10⁻⁸ rad → build A → cos⁻¹(…) → 0`; `cos(10⁻⁸) = 1 exactly, in double precision` | computed (asserted) |
| error plot, `≈ 1%` at 10⁻⁷ rad | computed (`trap_data()`, asserted 0.5 %–2 %) |

## Narration changes

The narration is frozen (lead's decision of 2026-12-06): every say text,
tone and cite tag is identical to v6, with these exceptions for the new voice
(Qwen3-TTS), where no take was clean:

- 2 · What the rows mean: "…from n two, so zero point five. …from n three, so
  zero." became "…from n two, so the cosine is zero point five. …from n three,
  so the cosine is zero." The voice ran "two, so" together (heard as "it's" in
  all 4 takes). Same meaning; now parallel to the first sentence.
- Intro goals: "Read the body axes from its rows." became "Read each body axis
  from its row." (also the on-screen goal 2). 5 · Build a rotation from
  shadows: "…projected onto the N axes." became "…projected onto each axis of
  N." The voice's "axes" was heard as "axis" in most takes; a listener cannot
  tell them apart either. Same meaning, singular is unambiguous.
- 1 · One arrow, two sets of numbers: "Watch the arrow." became "Keep your
  eye on the arrow." The short imperative was heard as the question "What's
  the arrow?" in the whole-clip check.
- 2026-12-13 (re-render check): "The two matrices are different too." became
  "So the two matrices differ." In all 20 takes the voice left a detached
  80 ms sound after the final "too" (signal check "hiccup"). Same meaning; the
  new sentence is clean on the first take.
