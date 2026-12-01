# Verification: m01.L1 "Frames and direction cosine matrices"

Verifier: independent agent. All cited pages opened as page IMAGES (M&C pp. 4, 25-29, 31, 32, 40-44, 52 (text), 54, 55).
Computed results re-run in scratchpad (numpy copy of `A_ax`, `R1`, `R3`, `trap_data`).
Count: 45 `say` blocks (35 cited, 10 uncited), matches the claims table.

| say # | first words | verdict | evidence (page, eq.) | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson one. Here is a bold claim" | CONFIRMED | §2.8 p.40, first sentence ("basically the study of methods for estimating the proper orthogonal matrix that transforms vectors from a reference frame fixed in space to a frame fixed in the spacecraft body") | none ("bold claim" is editorial tone only) |
| 2 | "In the next eleven minutes" | OK-uncited | questions / transition | none |
| 3 | "Here is a reference frame, N" | CONFIRMED | §2.4 p.25 (x as abstract vector "independent of any particular reference frame") | none |
| 4 | "To put numbers on it, project it" | CONFIRMED | §2.4 p.25 Eq. (2.41): x_F = [e_i . x] | none |
| 5 | "Now bring in a second frame" | CONFIRMED | §2.4 p.25 Eq. (2.41) (x_F' with e'_i); live r_B = A r computed | none |
| 6 | "The attitude matrix, A B N, converts" | CONFIRMED | §2.8 p.40 Eq. (2.99) A_GF x_F = x_G; on-screen r_B = A_BN r_N matches | none |
| 7 | "The book calls this the passive interpretation" | CONFIRMED | §2.4 p.26 ("passive ... also known as the alias sense"; fixed abstract vector, change of reference frame) | none |
| 8 | "Why the name, direction cosine matrix?" | CONFIRMED | §2.4 p.25 Eq. (2.43b) element (i,j) = e'_i . e_j; p.26 first sentence (cosines of angles between basis vectors). On-screen A_ij = b_i . n_j = cos theta_ij matches | none |
| 9 | "Now the most useful reading trick. Row one" | CONFIRMED | §2.4 p.25 Eq. (2.43b) rows; p.26 Eqs. (2.44), (2.45a,b); p.27 text "columns and rows of a DCM are just the representations ... of the basis vectors in the other reference frame" | none |
| 10 | "And the columns? Column j" | CONFIRMED | §2.4 p.26 Eq. (2.45b) D_F'F = [e_1F' ... e_nF'] | none |
| 11 | "Go from N to B, and then back" | CONFIRMED | §2.4 p.27 Eq. (2.48) and text ("transpose of an orthogonal matrix is equal to its inverse"); p.26 Eq. (2.44). On-screen A_NB A_BN = I, A^T A = I, A^-1 = A^T match | none |
| 12 | "A useful consequence: lengths and angles" | CONFIRMED | §2.4 p.28 Eq. (2.50) and text below | none |
| 13 | "Now the determinant." | FIX | §2.4 p.28 (det = ±1, SO(n)); §2.8 p.40 (attitude matrices in SO(3)); §2.5 p.31 (improper: right-handed into left-handed, "inside out"). The book does NOT say det = -1 "would flip an axis". | Change "Minus one would flip an axis and turn the frame inside out" to "Minus one, like the axis flip shown here, would turn the frame inside out" (the flip becomes a description of the animation, not a general claim). |
| 14 | "Count the freedom. Nine numbers." | FIX (on-screen only) | §2.9.1 p.42, text below Eq. (2.110): six scalar constraints because A A^T is symmetric; three independent parameters. Narration confirmed. | The graphic colours the 6 off-diagonal cells red ("six constraints") and the 3 diagonal cells green ("three independent parameters"). This suggests the diagonal elements are the free parameters, which the book does not say and is not true. Show the counts only (e.g. fade all nine cells uniformly to 3/9, or no cell mapping). |
| 15 | "Suppose you go from frame F to frame G" | CONFIRMED | §2.4 p.27 Eq. (2.47) D_HF = D_HG D_GF; on-screen A_HF = A_HG A_GF matches | none |
| 16 | "So the newest rotation always stands on the left" | CONFIRMED | §2.9.6 p.54 Eq. (2.161) A_ijk = A(e_k,psi)A(e_j,theta)A(e_i,phi); p.55 text (variables assigned by order of rotations) and Eq. (2.164) A_321 = A(e1,psi)A(e2,theta)A(e3,phi), matches screen | optional: add "p. 52, Eq. (2.152)", where the book states the order explicitly ("a rotation first from I to ... H, ... and finally to frame F") |
| 17 | "Does the order really matter? Let's compute it." | OK-uncited | computed: RL = R3(90°)R1(90°), RR = R1(90°)R3(90°) | none |
| 18 | "Two different attitudes. Compare the red axis" | OK-uncited | computed: R3R1 = [[0,0,1],[-1,0,0],[0,-1,0]] (row 1 = n3), R1R3 = [[0,1,0],[0,0,1],[1,0,0]] (row 1 = n2); matrices on screen match | none |
| 19 | "There is a second way to read a rotation matrix" | CONFIRMED | §2.4 p.26 (active / alibi: fixed frame, rotated vector) | none |
| 20 | "Same size of rotation, opposite sense." | CONFIRMED | §2.4 p.26 (same magnitude, opposite sense; x'_1, x'_2 same in Fig. 2.2b,c, p.27); §2.9.1 p.43 Eq. (2.111b) A^T(e,ϑ) = A(e,-ϑ) matches screen | none |
| 21 | "Here is the trap. Overlooking this sign" | FIX (citation label only) | §2.4 p.26 text + footnote 1 (wrong sign, velocity aberration correction, star tracker, WMAP, "fortunately was easily corrected"); full name on p.4 | Chapter 1 has no numbered sections: change "§1, p. 4" to "Ch. 1, p. 4". Content confirmed. |
| 22 | "This course follows the book" | CONFIRMED | §2.4 p.26 ("this book will rarely, if ever, employ the active interpretation"); 90° test = instruction | none |
| 23 | "Let's build the simplest attitude matrix by hand" | CONFIRMED | §2.9.1 p.42 below Eq. (2.107): positive sense about e3 = e1 x e2, outward normal of the figure plane | none |
| 24 | "Project b one onto the grey axes" | CONFIRMED | §2.4 p.25 Eq. (2.43b) row i = projections of e'_i; geometry drawn on screen | none |
| 25 | "Now b two. It leans back over n one" | CONFIRMED | §2.4 p.25 Eq. (2.43b); R3(a) on screen = third factor of Eq. (2.164), p.55 | none |
| 26 | "This is exactly the book's matrix for a rotation about e three" | CONFIRMED | §2.9.6 p.55 Eq. (2.164) A(e3,phi); §2.6.3 p.32 Eq. (2.67) r_E = A_EI r_I with [[cos, sin, 0],[-sin, cos, 0],[0,0,1]] in theta_GMST, GCI to ECEF. On-screen A_EI = R3(theta_GMST) matches | none |
| 27 | "Here are all three, as the book writes them." | CONFIRMED | §2.9.6 p.55 Eq. (2.164): A(e1,·), A(e2,·), A(e3,·) match R1, R2, R3 on screen; +s at (2,3), (3,1), (1,2) checked in code (`plus`) | none |
| 28 | "Take any attitude, however twisted" | CONFIRMED | §2.8 p.40 (any rotation is about a fixed axis; same representation in F and G), Eq. (2.100) A e = e; p.41 (eigenvalue λ = 1) | none |
| 29 | "Watch it happen." | OK-uncited | describes animation (trails of rows of A(e, sϑ)) | none |
| 30 | "Why must such an axis exist?" | CONFIRMED | §2.8 p.41 Eq. (2.104) = screen formula exactly; §2.9.1 pp.43-44 (SO(2n+1) has eigenvalue +1; "holds in any space of odd dimensionality") | none |
| 31 | "Where does the formula for A come from? Split" | CONFIRMED | §2.9.1 p.42 Eqs. (2.105)-(2.107) | note: the animation turns x by +ϑ (code uses A(e,-ϑ)x), i.e. the alibi picture; the book does the same in Fig. 2.6 (p.41, "more illustrative of an active (alibi) rotation"). Optional caption "drawn as alibi, like M&C Fig. 2.6" to avoid confusion with chapter "Passive versus active". |
| 32 | "Write that out for every vector" | CONFIRMED | §2.9.1 p.42 Eq. (2.108) matches screen; §2.5 p.29 Eq. (2.55) [x×] matches screen | none |
| 33 | "Look at that minus sign." | CONFIRMED | §2.9.1 p.42 text below (2.107) (sign chosen to agree with Fig. 2.2b, positive sense); p.43 Eq. (2.111b); p.43 text above (2.111) (period 2π) | none |
| 34 | "Now go backwards: from a matrix to its axis" | CONFIRMED | §2.9.1 p.43 Eq. (2.112) (trace depends on ϑ only). Computed: tr = 0.6527 = 1 + 2cos100°, axis-independent | none |
| 35 | "The book gives the closed form, and the angle as an inverse cosine of the trace" | FIX | §2.9.1 p.43 Eq. (2.113): ϑ = cos⁻¹((trA − 1)/2), i.e. arccos of a function of the trace, not of the trace | Change "the angle as an inverse cosine of the trace" to "the angle as an inverse cosine of a simple function of the trace" (accurate, and still does not reveal derivation D1) |
| 36 | "Then the axis. Subtract A transpose from A." | CONFIRMED | §2.9.1 p.43 Eq. (2.114) matches screen; "only the sine term survives" is algebra on Eq. (2.108) with [e×] skew (§2.5 p.29) | optional: add "§2.5, p. 29" to cite for skew symmetry |
| 37 | "Two special cases. At zero degrees" | FIX | §2.9.1 p.43: cosϑ = 1 gives I3, axis undefined; cosϑ = -1: "normalizing any nonzero column of A + I3 = 2ee^T" (2.115); sign irrelevant (2.111c) | Narration omits the normalization step: change "the book takes the axis from any nonzero column of A plus I" to "the book normalizes any nonzero column of A plus I". On-screen text "any nonzero column; sign free" → "normalize any nonzero column; sign free". |
| 38 | "The trouble starts close to zero and one eighty" | OK-uncited | computed; code matches narration (40 axes, seed 1; red = arccos((trA−1)/2); green = atan2(‖vee(A−Aᵀ)‖/2, (trA−1)/2)) | none |
| 39 | "Look at the red curve." | OK-uncited | recomputed: arccos median rel. error at 1e-5 rad = 10^-7.38 ≈ 4e-8 ("about half of sixteen digits" OK); arccos returns exactly 0 for ϑ ≤ 1e-8 (also at 1.05e-8); green max 10^-15.6 | none |
| 40 | "Why? Near zero, the cosine is flat." | OK-uncited | computed: np.cos(1e-8) == 1.0 is True | none |
| 41 | "Now the other end. Take the symmetric part" | FIX (citation) | §2.9.1 p.42 Eq. (2.108), p.43 Eq. (2.115); formula on screen ½(A+Aᵀ) − cosϑ I3 = (1−cosϑ)eeᵀ checked algebraically, reduces to A+I = 2eeᵀ at π. Skew symmetry of [e×] is on §2.5 p.29, not in the cited pages | Add "§2.5, p. 29" to cite (the claims table #34 already lists it) |
| 42 | "Here is the axis error close to one eighty" | OK-uncited | code: red = Eq. (2.114); green = largest-diagonal column of ½(A+Aᵀ) − cI | none |
| 43 | "The red error grows as one over the distance" | FIX | computed: red slope −1.00 per decade (1/distance OK; 10^-7.43 ≈ 4e-8 at 1e-9); green 10^-15.95 everywhere. But the last sentence "Each method is strong exactly where the other one is weak" is a generalisation: the near-zero behaviour of the two axis methods is not computed on screen and not in M&C. (My scratch check, for matrices built with Eq. 2.108: near 0 the antisymmetric axis error ≈ 1e-17, the symmetric one ≈ 1e-2 at 1e-7 rad, so it is true, but not shown.) | Either remove the last sentence (replace with "Near one eighty, use the symmetric part.") or add the near-zero axis curves to `trap_data()` and the plot so the statement is computed on screen. |
| 44 | "Three things to remember." | CONFIRMED | §2.4 pp.26-27 (rows; Eq. 2.47 order); §2.8 p.40 (one axis); §2.9.1 p.43 (special cases) + computed trap chapter | none |
| 45 | "Now open the lesson notebook." | OK-uncited | instruction | none |

## Counts (each block once, total 45)

- CONFIRMED: 29 (# 1, 3-12, 15, 16, 19, 20, 22-28, 30-34, 36, 44)
- FIX: 7 (# 13, 14, 21, 35, 37, 41, 43). #21 and #41 are citation-only; #14 is the on-screen graphic only.
- REMOVE: 0
- OK-uncited: 9 (# 2, 17, 18, 29, 38, 39, 40, 42, 45)

## Optional (not required)

- #16: add §2.9.6 p.52 Eq. (2.152) to cite.
- #31: caption that the split animation is drawn in the alibi sense (as M&C Fig. 2.6).
- #36: add §2.5 p.29 for skew symmetry.
- Claims table row 18 "§1, p. 4" → "Ch. 1, p. 4" (same as #21).
