# Verification v6 lecture (report v3): m01.L1 "Frames and direction cosine matrices"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m01/L1_frames_and_dcms.py (62 `say` blocks, 37 cited, 25 uncited).
Cited pages opened as page IMAGES: M&C pp. 25, 26, 27, 28, 31, 40, 41, 42, 43, 55 (p. 55 is in §2.9.6, p. 31 top is §2.5).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad chk_l1v3.py, chk_negzero.py; numpy copy of A_ax, R1, R3, trap_data, and of the `_bracketed` number format).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson one. Markley and Crassidis put it plainly" | CONFIRMED | §2.8 p.40 first sentence: AD "is basically the study of methods for estimating the proper orthogonal matrix that transforms vectors from a reference frame fixed in space to a frame fixed in the spacecraft body" | none |
| 2 | "Picture this. The yellow arrow points" | CONFIRMED | §2.4 p.25: x as abstract vector "independent of any particular reference frame", with representations x_F, x_F' | none |
| 3 | "Take the grey frame, N. Drop the arrow's shadow" | CONFIRMED | p.25 Eq. (2.41) x_F = [e_i·x] (image). 0.6/0.8/0.9 = example numbers; on-screen r_N = [0.60, 0.80, 0.90] | none |
| 4 | "Now a second frame arrives" | OK-uncited | description of animation (R3(30°) about n3, drawn vertical) | none |
| 5 | "Here it turns. Watch the arrow" | CONFIRMED | p.26: passive = representations of a fixed abstract vector after a change of reference frame | none |
| 6 | "The matrix that converts the numbers" | CONFIRMED | p.40 Eq. (2.99) A_GF x_F = x_G (image); screen r_B = A_BN r_N, "read right to left, from N to B" | none |
| 7 | "Let's check it with real numbers" | CONFIRMED | Eq. (2.99). Recomputed row products 0.9196, 0.3928, 0.9000 -> 0.92, 0.39, 0.90; screen matrix [0.87 0.50 0.00; -0.50 0.87 0.00; 0.00 0.00 1.00] and vectors render correctly (no "-0.00") | none |
| 8 | "Quick check. The body turns on, to sixty degrees" | OK-uncited | question | none |
| 9 | "Only r in B changes. r in N stays" | CONFIRMED | p.26 passive interpretation. Live r_B at 60° recomputed (0.99, -0.12, 0.90); r_N unchanged | none |
| 10 | "One arrow has many sets of numbers" (key) | CONFIRMED | p.40 Eq. (2.99); p.25 representations | none |
| 11 | "Someone hands you this matrix" | OK-uncited | question | none |
| 12 | "Start with one entry. Row one, column one" | CONFIRMED | p.25 Eq. (2.43b) element (i,j) = e'_i·e_j (image); p.26 first sentence: DCM elements "are the cosines of the angles between the basis vectors". Screen "= cos 30°" next to 0.87, arc 30° | none |
| 13 | "Now read the whole first row" | CONFIRMED | p.26 Eqs. (2.44), (2.45a) "and vice versa" -> rows of D_F'F = e'_i in F; p.27 text "columns and rows of a DCM are just the representations ... of the basis vectors in the other" | none |
| 14 | "Check it on the picture. b one is thirty degrees" | OK-uncited | computed from the picture: cos30 = 0.866 -> 0.87, cos60 = 0.5, cos90 = 0 | none |
| 15 | "Here is a question for you. The rows are the body axes" | OK-uncited | question | none |
| 16 | "The columns are the reference axes" | CONFIRMED | p.26 Eq. (2.45b) D_F'F = [e_1F' ... e_nF'] (F = N, F' = B: column i = n_i in B) | none |
| 17 | "Quick check. Where in the matrix do you read b two?" | OK-uncited | question | none |
| 18 | "Row two. It reads minus zero point five" | CONFIRMED | (2.43b)/(2.45); R3(30°) row 2 = (-0.5, 0.866, 0), screen -0.50, 0.87, 0.00 | none |
| 19 | "The rows of A B N are the body axes in N" (key) | CONFIRMED | p.26 (2.44)-(2.45), p.27 text | none |
| 20 | "A practical worry. A number got corrupted" | OK-uncited | motivation + question | none |
| 21 | "Test one is a round trip" | CONFIRMED | p.27: F -> G -> F is D_FF = I; Eq. (2.48) I = D_FG D_GF = D_GF^T D_GF; "transpose of an orthogonal matrix is equal to its inverse"; p.26 (2.44). Screen A_NB A_BN = I, A^T A = I, A^-1 = A^T match | none |
| 22 | "In plain words, the rows are unit vectors" | CONFIRMED | p.27 below (2.48): columns orthonormal "as do its rows"; rows = basis vectors of the other frame | none |
| 23 | "Check our matrix. Row one dotted with itself" | OK-uncited | computed: cos²30 + cos²60 + 0² = 0.75 + 0.25 = 1 (screen now uses cos², earlier FIX applied); (0.87)(-0.50)+(0.50)(0.87) = 0 exact; narration ±0.43 = ±0.4330 | none |
| 24 | "Test two is the determinant" | CONFIRMED | p.28: det of orthogonal matrix = ±1; proper = +1, SO(n); p.40: attitude matrices are proper orthogonal, SO(3) | none |
| 25 | "Quick check. I flip the blue axis upside down" | OK-uncited | question | none |
| 26 | "No. The rows still pass test one" | CONFIRMED | flip recomputed: F F^T = I, det F = -1. §2.5 p.31: improper matrices "would change a right-handed reference frame into a left-handed one; they would turn the reference frame inside out"; p.28, p.40. Screen "det = -1", "left-handed: not an attitude" | none |
| 27 | "A real attitude matrix has its transpose as its inverse" (key) | CONFIRMED | p.27 (2.48) + text; p.28 det; p.40 | none |
| 28 | "Your drone turns ninety degrees about its axis one" | OK-uncited | scenario; code RL = R3(90°)R1(90°) (axis 1 then new axis 3, order per Eq. 2.47) | none |
| 29 | "Do they end up facing the same way?" | OK-uncited | question | none |
| 30 | "Let's watch, one turn at a time" | OK-uncited | description of computed animation | none |
| 31 | "They end up different. Look at the red axis" | FIX (on-screen number format) | computed: RL = [[0,0,1],[-1,0,0],[0,-1,0]] (row 1 = n3), RR = [[0,1,0],[0,0,1],[1,0,0]] (row 1 = n2): narration correct. BUT `matrix_tex(np.round(R1(PI/2) @ R3(PI/2)), decimals=0)` renders RR as [[0,1,0],[**-0**,0,1],[1,**-0**,0]]: RR[1,0] = RR[2,1] = -6.1e-17 round to -0.0, and `_bracketed` formats it as "-0" | Line 662: `mr = matrix_tex(np.round(R1(PI / 2) @ R3(PI / 2)) + 0.0, decimals=0, ...)`; same `+ 0.0` on `ml` (line 661) for safety |
| 32 | "How do you write a chain of turns?" | CONFIRMED | p.27 Eqs. (2.46)-(2.47) D_HF = D_HG D_GF (image); screen A_HF = A_HG A_GF. "inner G's ... cancel" = mnemonic for the subscript pattern | none (optional: cite Eqs. (2.46)-(2.47)) |
| 33 | "In plain words, the newest rotation stands on the left" | CONFIRMED | direct reading of (2.46)-(2.47): G -> H, the later step, is the left factor | none |
| 34 | "Quick check. A fourth frame, K, comes after H" | OK-uncited | question | none |
| 35 | "It goes on the far left. A K F equals" | CONFIRMED | (2.47) applied twice: A_KF = A_KH A_HF = A_KH A_HG A_GF; screen matches | none |
| 36 | "Chains read right to left" (key) | CONFIRMED | (2.46)-(2.47) | none |
| 37 | "You never need to memorize a rotation matrix" | CONFIRMED | p.42 below (2.107): positive sense about e3 = e1×e2, "the outward normal from the plane of the figure" (Fig. 2.2b p.27: frame turned counter-clockwise). Animation: b1 counter-clockwise by a, n3 out of screen; consistent with (2.164) A(e3,φ). "never need to memorize" is editorial (justified by #45, Eq. 2.43b) | none |
| 38 | "Row one is b one, written in N" | CONFIRMED | (2.43b) p.25; geometry b1 = (cos a, sin a, 0) | none |
| 39 | "Now b two. It leans back over n one" | CONFIRMED | (2.43b); b2 = (-sin a, cos a, 0); assembled R3(a) = A(e3,φ) in (2.164) p.55 | none |
| 40 | "The book writes all three elementary rotations" | CONFIRMED | §2.9.6 p.55 Eq. (2.164) (image): A(e1,ψ) = [[1,0,0],[0,c,s],[0,-s,c]], A(e2,θ) = [[c,0,-s],[0,1,0],[s,0,c]], A(e3,φ) = [[c,s,0],[-s,c,0],[0,0,1]]; screen R1, R2, R3 match (numerically checked with A_ax). +s at (2,3) and (1,2), above diagonal | none |
| 41 | "Before I fill in axis two, here is a question" | OK-uncited | question | none |
| 42 | "It sits below the diagonal, in row three" | CONFIRMED | (2.164): +s at (3,1); cycle (1,2),(2,3),(3,1) = observation of printed matrices. Earlier "classic trap" FIX applied | none |
| 43 | "Quick check. Turn N by ninety degrees about axis three" | OK-uncited | question | none |
| 44 | "Row one is zero, one, zero" | CONFIRMED | (2.43b); R3(90°) row 1 = (0, 1, 0) computed; screen [0 1 0] (no negative zero) | none |
| 45 | "Build any rotation from shadows" (key) | CONFIRMED | (2.43b) p.25 | none |
| 46 | "Back to the drone from idea four" | OK-uncited | description | none |
| 47 | "Can one single turn about one axis do it?" | OK-uncited | question | none |
| 48 | "Euler's theorem says yes, always" | CONFIRMED | p.40: "any rotation is a rotation about a fixed axis"; e "has the same representation in frame G as in frame F"; Eq. (2.100) A e = e; p.41: eigenvalue λ = 1, e the eigenvector | none |
| 49 | "Let's compute it for our drone" | OK-uncited | computed: v = (1,-1,1), tr = 1.2e-16, ϑ = 120.000°, e = (1,-1,1)/√3; A(e,ϑ) = RL and A e = e verified | none |
| 50 | "The book writes this single turn as a formula" | CONFIRMED | p.42 Eq. (2.108) (image) = screen exactly: cos ϑ I3 - sin ϑ [e×] + (1 - cos ϑ) e e^T | none |
| 51 | "In plain words, along the axis nothing changes" | CONFIRMED | p.42: "The rotation leaves x_∥ alone, but rotates x_⊥", Eqs. (2.105)-(2.107) | none |
| 52 | "Now go backwards. Given the matrix" | CONFIRMED | p.43 Eq. (2.112) (trace depends on ϑ only). Sweep recomputed: max abs(tr) = 6e-16 -> "0.00" (fmt2 clears -0) | none |
| 53 | "The angle is an inverse cosine of a simple function" | CONFIRMED | p.43 Eq. (2.113). Screen ϑ = cos⁻¹(f(tr A)), "derive f yourself: derivation D1". D1 target (1 + 2cos φ, gnclab/content/m01.py) not shown or spoken | none |
| 54 | "Here is a trap. Take a tiny angle" | OK-uncited | computed: np.cos(1e-8) == 1.0 True; arccos gives exactly 0 for 40/40 axes; screen hides the arccos argument | none |
| 55 | "Now the whole picture, for forty random axes" | OK-uncited | computed (red curve): median rel. error 5.6e-15 (1e-1), 7.8e-12 (1e-3), 4.1e-8 (1e-5), 4.4e-5 (1e-6), 1.2e-2 (1e-7), 1.0 at <= 1e-7.8; exactly 0 for 40/40 axes at <= 1e-8. "Below about 1e-8 ... exactly zero" correct (earlier FIX applied) | none |
| 56 | "The fix is the two argument arc tangent" | CONFIRMED | inputs: cos from trace (2.112), sin from A - A^T (off-diagonal differences = 2 sin ϑ e, (2.114)), p.43 images. atan2 for the Euler angle is not in M&C §2.9.1; the recommendation rests on the on-screen computation: green max error 4.2e-16 at all angles ("machine precision" OK) | none |
| 57 | "Quick check. Your software must read back" | OK-uncited | question | none |
| 58 | "The arc tangent. At ten to the minus seven" | OK-uncited | computed: red median 1.157e-2 (10^-1.94) -> "about one percent", screen "≈ 1%"; green 1.3e-16 | none |
| 59 | "Every attitude is one turn about one axis" (key) | CONFIRMED | p.40 Euler's theorem; p.41 §2.9.1 first sentence; arc tangent = conclusion of computation with (2.112), (2.114) | none |
| 60 | "Here are the six ideas again" | OK-uncited | transition | none |
| 61 | "One arrow has many sets of numbers, and A B N translates them" (recap) | CONFIRMED | items repeat #10, #19, #27, #36, #45, #59; pages 25-28, 40, 43 as above. Thumbnails r_B = A_BN r_N, row i = b_i in N, A^TA = I, det A = +1, A_HF = A_HG A_GF, cos a, sin a, 0, A e = e all correct | none |
| 62 | "Next, open the lesson notebook" | OK-uncited | instruction; gnclab/viz.py axis_angle_explorer() and `gnclab check m01.L1` exist | none |

## Counts (62 blocks)

- CONFIRMED: 37 (all cited blocks: 1, 2, 3, 5, 6, 7, 9, 10, 12, 13, 16, 18, 19, 21, 22, 24, 26, 27, 32, 33, 35, 36, 37, 38, 39, 40, 42, 44, 45, 48, 50, 51, 52, 53, 56, 59, 61)
- FIX: 1 (#31, "-0" entries in the right-hand order-demo matrix)
- REMOVE: 0
- OK-uncited: 24 (4, 8, 11, 14, 15, 17, 20, 23, 25, 28, 29, 30, 34, 41, 43, 46, 47, 49, 54, 55, 57, 58, 60, 62)

## D1 (trace formula)

Not revealed. The lecture states only what D1 asks the learner to show (trace depends only on the angle, Eq. 2.112) and that ϑ = cos⁻¹ of "a simple function" f of the trace. f = (tr - 1)/2 and tr = 1 + 2cos ϑ appear only inside trap_data() code, never on screen or in narration. Residual hint (acceptable): live "tr A = 0.00" at a fixed 120°.

## Earlier FIXes (report v2)

All three applied: cos² form of row1·row1 (#23), "classic trap" removed (#42), "pure noise" replaced by "exactly zero" (#55).

## Claims table

Consistent with the lecture (37 rows = 37 cited blocks; uncited list matches). Optional: rows 19-22 could cite Eqs. (2.46)-(2.47).

## Intro (added after this report) — verification of rows I1–I3

| Row | Claim | Checked against | Verdict |
|---|---|---|---|
| I1 | Attitude determination and control: find the orientation, then control it to point where desired | M&C Ch. 1, p. 1, first sentence | CONFIRMED |
| I2 | Hubble (inertially pointing) holds its main mirror on a fixed spot in the sky for several hours to collect faint light | M&C Ch. 1, p. 3 | CONFIRMED |
| I3 | Hubble deviates no more than 7/1000 arcsec, about a human hair seen from about 1.5 km | M&C Ch. 1, p. 6 | CONFIRMED |

Course statements in the intro (quaternions next, attitude filter in Module 6) match gnclab/content and docs/roadmap.md.
