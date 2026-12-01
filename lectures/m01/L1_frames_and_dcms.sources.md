# m01.L1 — Frames and direction cosine matrices: claims table (v3)

Lecture source: `lectures/m01/L1_frames_and_dcms.py` (v3: six ideas, 35 `say` blocks, 25 cited).
Key: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. Pages are printed page numbers.
"Page image" means that I read the equation from a rendered image of the page,
not from the text layer.

M&C writes a generic DCM as `D_{F'F}` in §2.4 and uses `A` for attitude
matrices from §2.8 (p. 40) on. The lecture uses `A` throughout, with the
course frames N (reference) and B (body).

**Status column:** *unchanged* = unchanged from the verified version
(same claim and source as the v2 row the verifier confirmed; v2 row number
given); *reworded* = same source, new wording or a new combination of
claims; *new* = not in v2. Together, *reworded* and *new* are the
"new/reworded" rows: 1, 6, 11, 13, 14, 18, 19, 21, 22, 23, 24, 25. The v3
author re-read every cited page of these rows as a page image (M&C pp. 27,
31, 40, 42, 43, 55; pp. 25–28 for the recap). The independent verifier
must still re-check them.

**v3 layout pass (no claim change):** chapter 2 now labels the 30° arc on
screen and places cos 30°, cos 60°, cos 90° above their own columns;
chapter 5 moves the b₁/b₂ labels off n₁/n₂, moves "sin a" off the b₁
arrow, and keeps the three elementary matrices inside the frame. Matrix
brackets have more room, so highlight boxes no longer touch them. Also:
the chapter 4 subheading is shown on the F–G–H screen, the flipped b₃
label appears only after the flip, and the chapter 6 trace screen and
plot legend keep a margin to the frame edge.

| # | claim (paraphrase) | source + location | how checked | status |
|---|---|---|---|---|
| 1 | Attitude determination is basically about estimating one matrix, which takes vectors from a frame fixed in space to a frame fixed in the spacecraft. | M&C §2.8, p. 40 | text + page image | reworded (v2 #1) |
| 2 | A vector exists on its own, independent of any frame. Its components depend on the frame. | M&C §2.4, p. 25 | text + page image | unchanged (v2 #2) |
| 3 | The components in N are the projections ("shadows") of the vector on the N axes, i.e. the dot products with the basis vectors. The values 0.2, 0.9, 0.8 are the example's own numbers. | M&C §2.4, p. 25, Eq. (2.41) | page image | unchanged (v2 #3) |
| 4 | Passive view: a fixed vector, described in a new frame. | M&C §2.4, p. 26 | text | unchanged (v2 #6) |
| 5 | `r_B = A_BN r_N`; read the subscripts from N to B. | M&C §2.8, p. 40, Eq. (2.99) | page image | unchanged (v2 #5) |
| 6 | Worked product A·r_N (computed), then takeaway 1: one arrow, many sets of numbers; A_BN turns N numbers into B numbers. | M&C §2.8, p. 40, Eq. (2.99) | page image; numbers computed | new (takeaway restates #5) |
| 7 | Entry (1,1) is the dot product b1·n1. Both are unit vectors, so it is the cosine of the angle between them, hence "direction cosine matrix". | M&C §2.4, pp. 25–26, Eq. (2.43b) and text on p. 26 | page image | unchanged (v2 #7) |
| 8 | Row 1 of A_BN is b1 written in N components. The check cos 30°, cos 60°, cos 90° is computed for the example. | M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45); p. 27 text | page image | unchanged (v2 #8) |
| 9 | Columns are the reference axes in B components. Takeaway 2: rows = body axes in N, columns = reference axes in B. | M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45); p. 27 text | page image | unchanged (v2 #9), takeaway added |
| 10 | N→B→N must give the identity, so `AᵀA = I`; the inverse is the transpose. | M&C §2.4, pp. 26–27, Eqs. (2.44), (2.48) | page image | unchanged (v2 #10) |
| 11 | In plain words: the rows are unit vectors and mutually perpendicular. The worked check (row1·row1 = 1, row1·row2 = 0) is computed. | M&C §2.4, p. 27 (text below Eq. 2.48: the columns of an orthogonal matrix are orthonormal, "as do its rows"; they are the basis vectors of the other frame) | text + page image | new |
| 12 | The determinant of an orthogonal matrix is ±1; attitude matrices are proper (+1). | M&C §2.4, p. 28; §2.8, p. 40 | text + page image | unchanged (v2 #12, first part) |
| 13 | det −1 (shown as the flip of b3): the frame turns inside out, right-handed into left-handed; attitude matrices are proper, so never do that. Takeaway 3: AᵀA = I and det A = +1. | M&C §2.5, p. 31; §2.8, p. 40; §2.4, pp. 27–28 | text | reworded (v2 #12 second part, with the verifier's fix) |
| 14 | `A_HF = A_HG A_GF`, the inner G's cancel; in plain words the newest rotation stands on the left. Takeaway 4: chains read right to left. | M&C §2.4, p. 27, Eq. (2.47) | page image | reworded (v2 #14; "newest on the left" is now given as a reading of Eq. 2.47 only) |
| 15 | Rotation of N about its third axis in the positive sense (e3 = e1 × e2, out of the screen). | M&C §2.9.1, p. 42 (text below Eq. 2.107, about Fig. 2.2b) | page image | unchanged (v2 #20) |
| 16 | Row 1 = shadows of b1 on the N axes: cos a, sin a, 0. | M&C §2.4, pp. 25–26, Eq. (2.43b) | page image; drawn on screen | unchanged (v2 #21) |
| 17 | Row 2 = (−sin a, cos a, 0); row 3 = (0, 0, 1). | M&C §2.4, pp. 25–26, Eq. (2.43b) | page image; drawn on screen | unchanged (v2 #22) |
| 18 | The book writes all three elementary rotations; for axes 1 and 3 the +sin entry is above the diagonal ((2,3) and (1,2)). | M&C §2.9.6, p. 55, Eq. (2.164) | page image | reworded (v2 #24) |
| 19 | For axis 2 the +sin entry is below the diagonal, at (3,1); the positions follow the cycle (1,2), (2,3), (3,1). Takeaway 5: build rotations from shadows, row i = b_i projected onto the N axes. | M&C §2.9.6, p. 55, Eq. (2.164); §2.4, pp. 25–26, Eq. (2.43b) | page image (cycle = observation of the printed matrices) | reworded (v2 #24) |
| 20 | Euler's theorem: any rotation is a rotation about one fixed axis e with the same components in both frames, `A e = e`: an eigenvector with eigenvalue 1. | M&C §2.8, pp. 40–41, Eq. (2.100) | page image | unchanged (v2 #25) |
| 21 | The book writes the single turn as a formula in axis and angle (Eq. 2.108 on screen). In plain words: along the axis nothing changes, around the axis everything turns by ϑ. | M&C §2.9.1, p. 42, Eqs. (2.105)–(2.108) | page image | reworded (v2 #27 + #28) |
| 22 | The trace depends only on the angle (shown by computation: tr A stays constant while the axis swings at a fixed 120°). The angle is an inverse cosine of a simple function of the trace. The function is not shown because it is the target of derivation D1. | M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113) | page image | reworded (v2 #30/#31, verifier wording) |
| 23 | atan2 fix: the cosine comes from the trace and the sine from the antisymmetric part A − Aᵀ (its off-diagonal differences are 2 sin ϑ · e). The green curve is computed. | M&C §2.9.1, p. 43, Eqs. (2.112), (2.114) | page image | new |
| 24 | Takeaway 6: every attitude is one turn about one axis (Euler's theorem). "Use atan2 for small angles" is the conclusion of the on-screen computation. | M&C §2.8, p. 40 | text | new (restates #20) |
| 25 | Recap of takeaways 1–6. | M&C §2.4, pp. 25–28; §2.8, p. 40 | as rows 5, 8, 10–13, 14, 16, 20 | reworded |

## Uncited `say` blocks (questions, descriptions, computed results)

Intro hook (part of #1's block is cited); "Now a second frame arrives …
predict" (question); "Your turn … columns?" (question); the drone order
question, "Let's watch …" and "Different …" (computed demo); "Put in
thirty degrees …" (computed); "Back to the drone … one single turn?"
(question); "Let's compute it for our drone …" (computed); the
small-angle question and "Zero. Exactly zero …" (computed); "Now the whole
picture …" (computed); the notebook pointer.

## Computed on screen (no citation; code in the lecture file)

- Example attitude `A_BN = R3(30°)` with rows (0.87, 0.50, 0), (−0.50, 0.87, 0), (0, 0, 1).
- `r_N = (0.20, 0.90, 0.80)`, `r_B = A r_N = (0.62, 0.68, 0.80)` (asserted in code), with the live r_B column while B turns.
- Row 1 = (cos 30°, cos 60°, cos 90°); row1·row1 = 1, row1·row2 = 0.
- Order demo: `R3(90°)R1(90°) = [[0,0,1],[−1,0,0],[0,−1,0]]` versus `R1(90°)R3(90°) = [[0,1,0],[0,0,1],[1,0,0]]`; the red axis ends along n3 and along n2 respectively.
- `R3(30°)` equals the chapter 1 matrix.
- Euler axis and angle of `R3(90°)R1(90°)`: e = (1, −1, 1)/√3, ϑ = 120° (computed with Eq. 2.114 and atan2; the code asserts that `A(e, ϑ)` reproduces the matrix). Single-turn sweep lands on the two-turn attitude.
- tr A stays at 0.00 while the axis swings (angle fixed at 120°).
- `cos(1e-8) == 1.0` in IEEE double; `arccos` then returns exactly 0.
- Plot (`trap_data()`): 40 random axes (seed 1), angles 10⁻⁹…10⁻¹ rad, median relative error of `arccos((tr A − 1)/2)` (red) versus `atan2(‖vee(A − Aᵀ)‖/2, (tr A − 1)/2)` (green). The code uses the trace relation internally; the screen does not show it.

## Dropped from v2 (rows removed)

v2 #11 (dot products preserved), #13 (9 − 6 = 3), #15 (Euler-angle order
A_321), #16–#19 (alias/alibi detail, WMAP), #23 (GMST, §2.6.3), #26
(characteristic equation), #29 (sign of the sine term, periodicity), #32–#34
(axis formula, 180° case, symmetric part), and the near-180° axis trap.

## Left out (no source)

- The lesson's claim that scipy, graphics code and robotics libraries are active is not in M&C. Not used.
- The lesson's "arccos loses about half the digits" is not in M&C. Shown only as a computation.
