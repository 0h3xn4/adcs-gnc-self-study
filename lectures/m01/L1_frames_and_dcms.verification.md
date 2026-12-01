# Verification v3 lecture: m01.L1 "Frames and direction cosine matrices"

Verifier: independent agent. Cited pages opened as page IMAGES: M&C pp. 25, 26, 27, 28, 31, 40, 41, 42, 43, 55.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad chk_l1v2.py, numpy copy of A_ax, R1, R3, trap_data).
Count: 35 `say` blocks, 25 cited, 10 uncited (matches the claims table header).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson one. Markley and Crassidis put it plainly" | CONFIRMED | §2.8 p.40, first sentence: AD "is basically the study of methods for estimating the proper orthogonal matrix that transforms vectors from a reference frame fixed in space to a frame fixed in the spacecraft body" | none |
| 2 | "Picture this. The yellow arrow points" | CONFIRMED | §2.4 p.25: x as abstract vector "independent of any particular reference frame"; representations x_F, x_F' | none |
| 3 | "Take the grey frame, N. Drop the arrow's shadow" | CONFIRMED | §2.4 p.25 Eq. (2.41) x_F = [e_i·x]; 0.2/0.9/0.8 are example numbers | none |
| 4 | "Now a second frame arrives" | OK-uncited | question + description of animation | none |
| 5 | "Here it turns. Watch the arrow" | CONFIRMED | §2.4 p.26: passive = fixed abstract vector, change of reference frame. Animation R3(30°) about n3 | none |
| 6 | "The matrix that converts the numbers" | CONFIRMED | §2.8 p.40 Eq. (2.99) A_GF x_F = x_G; screen r_B = A_BN r_N, "from N to B" matches | none |
| 7 | "Let's check it with real numbers" | CONFIRMED | Eq. (2.99) p.40; recomputed A·r_N = (0.6232, 0.6794, 0.80) → 0.62, 0.68, 0.80 OK; takeaway = restatement of (2.99) + p.25 | none |
| 8 | "Next situation. Someone hands you this matrix" | CONFIRMED | §2.4 p.25 Eq. (2.43b) element (i,j) = e'_i·e_j; p.26 first sentence ("cosines of the angles between the basis vectors"). Screen 0.87 = cos 30° OK | none |
| 9 | "Now read the whole first row" | CONFIRMED | p.26 Eqs. (2.44), (2.45a,b) "and vice versa"; p.27 "columns and rows of a DCM are just the representations in one reference frame of the basis vectors in the other". cos30=0.866, cos60=0.5, cos90=0 OK | none |
| 10 | "Your turn. If the rows are the body axes" | OK-uncited | question | none |
| 11 | "The columns are the reference axes" | CONFIRMED | p.26 Eq. (2.45b) D_F'F = [e_1F' … e_nF'] (F=N, F'=B: columns = n_i in B); p.27 text | none |
| 12 | "A practical worry. A number got corrupted" | CONFIRMED | p.27 Eq. (2.48) I = D_FG D_GF = D_GF^T D_GF; text "transpose of an orthogonal matrix is equal to its inverse"; p.26 Eq. (2.44). Screen A_NB A_BN = I, AᵀA = I, A⁻¹ = Aᵀ match | none |
| 13 | "In plain words: the rows are unit vectors" | FIX (on-screen arithmetic) | p.27 text below (2.48): columns orthonormal "as do its rows"; rows = basis vectors of other frame. Recomputed: exact row1·row1 = 1, row1·row2 = 0; but the on-screen line `0.87^2 + 0.50^2 + 0^2 = 1` is false as written (= 1.0069), and the narration "0.75 + 0.25" are cos²30°, cos²60°, not 0.87². Row1·row2 line (0.87)(−0.50)+(0.50)(0.87)=0 is exact | Change w1 to `\cos^2 30^\circ + \cos^2 60^\circ + 0^2 = 0.75 + 0.25 = 1` (matches narration), or keep 0.87² and write `\approx 1` |
| 14 | "Test two is the determinant" | CONFIRMED | §2.4 p.28: det of orthogonal matrix = ±1, proper = +1, SO(n); §2.8 p.40 attitude matrices are proper orthogonal (SO(3)). Flip computed: rows still orthonormal, det = −1 | none |
| 15 | "No. The determinant is now minus one" | CONFIRMED | §2.5 p.31: improper (det −1) "would change a right-handed reference frame into a left-handed one; they would turn the reference frame inside out"; §2.8 p.40 (attitude = proper); takeaway = p.27 (2.48) + p.28. Screen "det = −1", "left-handed: not an attitude" OK (previous FIX applied) | none |
| 16 | "Your drone turns ninety degrees about its axis one" | OK-uncited | question; code RL = R3(90°)R1(90°) (axis 1 then new axis 3, per Eq. 2.47), RR = R1(90°)R3(90°) | none |
| 17 | "Let's watch, one turn at a time" | OK-uncited | computed: RL = [[0,0,1],[−1,0,0],[0,−1,0]] (row 1 = n3), RR = [[0,1,0],[0,0,1],[1,0,0]] (row 1 = n2); screen matrices match | none |
| 18 | "So how do you write a chain?" | CONFIRMED | §2.4 p.27 Eq. (2.46)–(2.47) D_HF = D_HG D_GF (F→G first, then G→H; the later transform G→H stands on the left). Screen A_HF = A_HG A_GF matches. "newest on the left" is a direct reading of (2.46)–(2.47) | none (optional: cite "Eqs. (2.46)–(2.47)", (2.46) shows the order explicitly) |
| 19 | "Good news: you never need to memorize" | CONFIRMED | §2.9.1 p.42 below Eq. (2.107): positive sense about e3 = e1×e2, outward normal of the figure plane (Fig. 2.2b, p.27: counter-clockwise as drawn). "never need to memorize" is editorial | none |
| 20 | "Row one is b one, written in N" | CONFIRMED | Eq. (2.43b) p.25 (row i = e'_i projections); geometry: b1 = (cos a, sin a, 0) | none |
| 21 | "Now b two. It leans back over n one" | CONFIRMED | Eq. (2.43b); b2 = (−sin a, cos a, 0); assembled R3(a) on screen = A(e3,φ) factor of Eq. (2.164), p.55 | none |
| 22 | "Put in thirty degrees" | OK-uncited | computed: R3(30°) = [[0.87,0.50,0],[−0.50,0.87,0],[0,0,1]] = chapter 1 matrix | none |
| 23 | "The book writes all three elementary rotations" | CONFIRMED | §2.9.6 p.55 Eq. (2.164): A(e1,ψ) = [[1,0,0],[0,c,s],[0,−s,c]], A(e3,φ) = [[c,s,0],[−s,c,0],[0,0,1]]: +s at (2,3), (1,2), above diagonal. Screen R1, R3 match | none |
| 24 | "Below the diagonal, in row three. That is the classic trap." | FIX | p.55 Eq. (2.164): A(e2,θ) = [[c,0,−s],[0,1,0],[s,0,c]]: +s at (3,1) OK; cycle (1,2),(2,3),(3,1) is a correct observation of the printed matrices; row i = b_i in N from (2.43b). BUT "That is the classic trap" is a claim about practice (common error) with no source; not in claims table row 19 | Delete "That is the classic trap." (or replace with a neutral description such as "Note the difference from axes one and three.") |
| 25 | "Back to the drone from idea four" | OK-uncited | question | none |
| 26 | "Euler's theorem says yes, always" | CONFIRMED | §2.8 p.40: "any rotation is a rotation about a fixed axis"; e has same representation in F and G; Eq. (2.100) A e = e; p.41: eigenvalue λ = 1, e the eigenvector. Screen matches | none |
| 27 | "Let's compute it for our drone" | OK-uncited | computed: v = (A23−A32, A31−A13, A12−A21) = (1,−1,1), tr = 0, ϑ = 120.000°, e = (1,−1,1)/√3; A(e,ϑ) reproduces RL; A e = e | none |
| 28 | "The book writes this single turn as a formula" | CONFIRMED | §2.9.1 p.42 Eq. (2.108) = screen formula exactly (cos ϑ I3 − sin ϑ [e×] + (1−cos ϑ) e eᵀ); p.42 text: "The rotation leaves x_∥ alone, but rotates x_⊥", Eqs. (2.105)–(2.107) | none |
| 29 | "Now go backwards. Given A, how do you get the angle?" | CONFIRMED | §2.9.1 p.43 Eq. (2.112) (trace depends on ϑ only) and Eq. (2.113) (ϑ = cos⁻¹ of a function of tr). Computed: tr stays 0.00 (|tr| < 1e-15) while the axis swings. D1 check: screen shows ϑ = cos⁻¹(f(tr A)) and "derive f yourself"; f and 1 + 2cos ϑ are not shown or spoken → D1 answer NOT revealed | none |
| 30 | "Here is a trap. Take a tiny angle" | OK-uncited | question; screen hides the argument "cos⁻¹(…)" | none |
| 31 | "Zero. Exactly zero." | OK-uncited | computed: np.cos(1e-8) == 1.0 True; arccos returns exactly 0 for all 40 axes at 1e-8 | none |
| 32 | "Now the whole picture, for forty random axes" | FIX (wording of computed result) | Inputs sourced: cosine from trace Eq. (2.112), sine from A − Aᵀ (off-diagonal differences = 2 sin ϑ e, Eq. (2.114), p.43). atan2 itself is not in M&C; shown as computation (OK). Recomputed medians: red 5.6e-15 (1e-1), 7.8e-12 (1e-3), 4.1e-8 (1e-5), 4.4e-5 (1e-6), 1.2e-2 (1e-7), 1.0 (≤1e-8: answer exactly 0). Green ≤ 2.8e-16 everywhere ("machine precision" OK). "until the answer is pure noise" misdescribes the computed result: the error is the same for all axes (spread ≈ 0) and ends at an answer of exactly zero (100 % error), not noise | Change "until the answer is pure noise" to "until, below about ten to the minus eight, the answer is exactly zero" (or "…the answer is completely wrong") |
| 33 | "Takeaway six: every attitude is one turn" | CONFIRMED | §2.8 p.40 ("any rotation is a rotation about a fixed axis"); atan2 advice = conclusion of computation in #31–#32 | none |
| 34 | "Let's recap." | CONFIRMED | items 1–5: §2.4 pp.25–28 (2.41, 2.43b, 2.45, 2.47, 2.48, det p.28), §2.8 p.40 (proper, 2.99); item 6: p.40 + computed. Screen items match narration | none |
| 35 | "Now open the lesson notebook" | OK-uncited | instruction; gnclab/viz.py defines axis_angle_explorer() | none |

## Counts (35 blocks)

- CONFIRMED: 22 (# 1, 2, 3, 5, 6, 7, 8, 9, 11, 12, 14, 15, 18, 19, 20, 21, 23, 26, 28, 29, 33, 34)
- FIX: 3 (# 13 on-screen arithmetic, # 24 unsourced "classic trap", # 32 "pure noise" wording)
- REMOVE: 0
- OK-uncited: 10 (# 4, 10, 16, 17, 22, 25, 27, 30, 31, 35)

## D1 (trace formula)

Not revealed. The lecture says the trace depends only on the angle (Eq. 2.112, which D1 asks the learner to show) and that ϑ is cos⁻¹ of "a simple function" of the trace; f is never shown. The code uses (tr A − 1)/2 internally only. Residual hint (acceptable): live "tr A = 0.00" at 120°.

## Claims-table housekeeping (not a lecture change)

- "Uncited say blocks" paragraph lists "Now the whole picture …" as uncited, but in the lecture it is cited (row 23). Remove it from that list.
- Row 19 should not cover "classic trap" (see #24).
- Optional: row 14 cite Eqs. (2.46)–(2.47).
