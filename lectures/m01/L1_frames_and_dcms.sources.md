# m01.L1 — Frames and direction cosine matrices: claims table

Lecture source: `lectures/m01/L1_frames_and_dcms.py` (45 `say` blocks, 35 cited).
Key: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. Pages are printed page numbers.
"Page image" means the equation was read from a rendered image of the page,
not from the text layer.

M&C writes a generic DCM as `D_{F'F}` in §2.4 and switches to `A` for
attitude matrices in §2.8 (p. 40). The lecture uses `A` throughout, with
the course frames N (reference) and B (body).

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Attitude determination is basically the study of how to estimate the proper orthogonal matrix that takes vectors from a frame fixed in space to a frame fixed in the spacecraft body. | M&C §2.8, p. 40 | text + page image |
| 2 | A vector is an abstract object that exists independent of any reference frame; it has a representation in each frame. | M&C §2.4, p. 25 | text + page image |
| 3 | The components of x in a frame are the dot products of that frame's basis vectors with x. | M&C §2.4, p. 25, Eq. (2.41) | page image |
| 4 | The same vector has a different column of components in a second frame. | M&C §2.4, p. 25, Eq. (2.41) | page image |
| 5 | The attitude matrix maps the representation in F to the representation in G: `A_GF x_F = x_G` (lecture: `r_B = A_BN r_N`). | M&C §2.8, p. 40, Eq. (2.99) | page image |
| 6 | This change of frame with a fixed vector is the passive interpretation, also called the alias sense. | M&C §2.4, p. 26 | text + page image |
| 7 | Element (i, j) of the DCM is the dot product of a basis vector of one frame with one of the other; the elements are cosines of angles between basis vectors, hence "direction cosine matrix". | M&C §2.4, pp. 25–26, Eq. (2.43b) and text on p. 26 | page image |
| 8 | Rows of `A_BN` are the B basis vectors written in N components (columns of `D_{FF'}` are F' basis vectors in F; `D_{F'F} = D_{FF'}^T`). | M&C §2.4, p. 26, Eqs. (2.44), (2.45a); p. 27 text ("columns and rows of a DCM are … the basis vectors in the other frame") | page image |
| 9 | Columns of `A_BN` are the N basis vectors written in B components. | M&C §2.4, p. 26, Eq. (2.45); p. 27 text | page image |
| 10 | Going F→G→F gives the identity, so `D^T D = I` (orthogonal); the inverse is the transpose. | M&C §2.4, pp. 26–27, Eqs. (2.44), (2.48) and text | page image |
| 11 | Frame transformations preserve dot products, hence lengths and angles. | M&C §2.4, p. 28, Eq. (2.50) | page image |
| 12 | det of an orthogonal matrix is ±1; proper (det +1) matrices form SO(n); attitude matrices are in SO(3); an improper matrix (det −1) turns a right-handed frame into a left-handed one ("inside out"); the axis flip is only the animation shown. | M&C §2.4, p. 28; §2.8, p. 40; §2.5, p. 31 | text + page image |
| 13 | Nine elements, three independent parameters: `A A^T = I` is six scalar constraints, not nine, because `A A^T` is symmetric. | M&C §2.9.1, p. 42 (text below Eq. 2.110) | page image |
| 14 | Successive transformations multiply: `D_HF = D_HG D_GF`. | M&C §2.4, p. 27, Eq. (2.47) | page image |
| 15 | Rotations in a sequence go first I→H, then G, finally F, `A_FI = A_FG A_GH A_HI`. Euler-angle sequence notation `A_ijk = A(e_k,ψ) A(e_j,θ) A(e_i,φ)`: the first rotation is the rightmost factor; example `A_321 = A(e1,ψ)A(e2,θ)A(e3,φ)`. | M&C §2.9.6, p. 52, Eq. (2.152); p. 54, Eq. (2.161); p. 55, Eq. (2.164) | page image |
| 16 | Active interpretation (alibi sense): a fixed frame and a rotated vector. | M&C §2.4, p. 26 | text + page image |
| 17 | Alias and alibi rotations have the same magnitude but opposite sense; `A^T(e,ϑ) = A(e,−ϑ)`. | M&C §2.4, p. 26 (text on Fig. 2.2b,c); §2.9.1, p. 43, Eq. (2.111b) | page image |
| 18 | Overlooking the opposite sense has led to actual errors in flight software; example: wrong sign in the velocity-aberration correction for star tracker measurements on WMAP, easily corrected. WMAP = Wilkinson Microwave Anisotropy Probe. | M&C §2.4, p. 26, footnote 1; Ch. 1, p. 4 (name) | text + page image |
| 19 | The book uses the passive interpretation ("rarely, if ever, employ the active interpretation"). The advice to test a library with a 90° case is an instruction, not a cited fact. | M&C §2.4, p. 26 | text |
| 20 | A rotation in the positive sense about `e3 = e1 × e2` (outward normal of the e1–e2 plane). | M&C §2.9.1, p. 42 (text below Eq. 2.107, referring to Fig. 2.2b) | page image |
| 21 | Row i of the DCM holds the projections of b_i on the reference axes (used to read row 1 = (cos a, sin a, 0) from the drawing). | M&C §2.4, p. 25, Eq. (2.43b) | page image; the projection itself is drawn on screen |
| 22 | Same for row 2 = (−sin a, cos a, 0) and row 3 = (0, 0, 1). | M&C §2.4, p. 25, Eq. (2.43b) | page image; drawn on screen |
| 23 | The resulting matrix equals the book's `A(e3, ·)`; the GCI→ECEF transformation is this matrix with the GMST angle. | M&C §2.9.6, p. 55, Eq. (2.164) (third factor); §2.6.3, p. 32, Eq. (2.67) | page image |
| 24 | `A(e1,·)`, `A(e2,·)`, `A(e3,·)` as printed (shown with c, s); the +sin entries sit at (2,3), (3,1), (1,2). The "cyclic" reading and the R2 trap are an observation of the displayed matrices. | M&C §2.9.6, p. 55, Eq. (2.164) | page image |
| 25 | Euler's theorem: any rotation is a rotation about a fixed axis; the axis has the same representation in both frames, `A e = e`; one eigenvalue equals 1. | M&C §2.8, pp. 40–41, Eq. (2.100) and text | page image |
| 26 | The characteristic equation of a proper orthogonal 3×3 matrix factors as `(λ−1)[λ² + λ(1 − tr A) + 1] = 0`; Euler's theorem holds in any space of odd dimension. | M&C §2.8, p. 41, Eq. (2.104); §2.9.1, pp. 43–44 | page image |
| 27 | Split x into parallel and perpendicular parts; the rotation leaves x∥ alone and turns x⊥ by ϑ. Drawn in the alibi sense, like M&C Fig. 2.6 (p. 41). | M&C §2.9.1, p. 42, Eqs. (2.105)–(2.107) | page image |
| 28 | `A(e,ϑ) = cos ϑ I3 − sin ϑ [e×] + (1 − cos ϑ) e e^T`, with `[e×]` the cross-product matrix. | M&C §2.9.1, p. 42, Eq. (2.108); §2.5, p. 29, Eq. (2.55) | page image |
| 29 | The sign of the sine term is chosen to match a positive rotation of the frame (passive); flipping the angle gives the transpose; A is periodic in ϑ with period 2π. | M&C §2.9.1, pp. 42–43, Eq. (2.107) text, Eq. (2.111b), text above (2.111) | page image |
| 30 | The trace depends only on the angle (closed form in Eq. 2.112, not shown on screen because it is the target of lesson derivation D1). | M&C §2.9.1, p. 43, Eq. (2.112) | page image; axis-independence also computed on screen |
| 31 | The angle is an inverse cosine of a simple function of the trace. | M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113) | page image |
| 32 | For −1 < cos ϑ < 1: `e = 1/(2 sin ϑ) [A23−A32, A31−A13, A12−A21]^T`. | M&C §2.9.1, p. 43, Eq. (2.114); skew symmetry of [e×]: §2.5, p. 29 | page image |
| 33 | cos ϑ = 1: A = I, axis undefined. cos ϑ = −1: the book normalizes any nonzero column of `A + I3 = 2 e e^T`; the sign of e does not matter (`A(e,π) = A(−e,π)`). | M&C §2.9.1, p. 43, Eqs. (2.111c), (2.115) | page image |
| 34 | The symmetric part of Eq. (2.108) is `cos ϑ I + (1 − cos ϑ) e e^T` because `[e×]` is skew-symmetric; at ϑ = 180° it reduces to the book's `A + I = 2 e e^T`. | M&C §2.9.1, pp. 42–43, Eqs. (2.108), (2.115); skew symmetry: §2.5, p. 29 | page image; the step "take the symmetric part" is algebra on screen |
| 35 | Recap of rows = body axes, chaining order, Euler axis/angle and the 0°/180° special cases. | M&C §2.4, pp. 26–27; §2.8, p. 40; §2.9.1, p. 43 | as rows 8, 14, 25, 33 |

## Uncited `say` blocks (not technical claims)

Intro questions; the camera-turn remark (inside #6); "Does the order
matter?" (two blocks, computed); "Watch it happen" (Euler sweep, describes
the animation); the four numerical-trap blocks and the axis-error blocks
(computed); the outro pointer to the notebook.

## Computed on screen (no citation, code in the lecture file)

- The live components `r_B = A r_N` while B turns, and the numeric `A_BN`
  (axis (0.6, −0.5, 0.6), 60°), built with M&C Eq. (2.108).
- Order demo: `R3(90°)R1(90°) = [[0,0,1],[−1,0,0],[0,−1,0]]` versus
  `R1(90°)R3(90°) = [[0,1,0],[0,0,1],[1,0,0]]`.
- Trace stays at 0.653 while the axis moves (angle fixed at 100°).
- Numerical trap (`trap_data()`): 40 random unit axes (seed 1), angles
  10⁻⁹ … 10⁻¹ rad, median relative error of `arccos((tr A − 1)/2)` versus
  `atan2(‖vee(A − Aᵀ)‖/2, (tr A − 1)/2)`. Result: arccos error ≈ 4·10⁻⁸
  at 10⁻⁵ rad ("about half of the sixteen digits gone"); arccos returns
  exactly 0 for angles ≤ 10⁻⁸ rad; atan2 stays at ≈ 10⁻¹⁶.
- `cos(1e-8) == 1.0` in IEEE double.
- Axis error near 180° (distance 10⁻⁹ … 10⁻¹ rad): Eq. (2.114) error grows
  like 1/distance (≈ 4·10⁻⁸ at 10⁻⁹ rad); largest column of the symmetric
  part stays at ≈ 10⁻¹⁶.
- "One minus cosine is close to two there" (arithmetic). "Near one eighty, use the symmetric part" is the conclusion of this computation.
- Nine-cell graphic: shows only the counts 9 − 6 = 3, with no mapping of cells to constraints.

## Left out (no source found)

- Lesson claim that scipy, most graphics code and many robotics libraries
  use the active convention: not in M&C; not used.
- Lesson claim that `arccos` "loses about half of the significant digits"
  near 0: M&C does not discuss it; shown only as a computed result.
- The general-angle symmetric-part method near 180° is not in M&C (only the
  exact 180° case, Eq. 2.115); presented as algebra on Eq. (2.108) plus a
  computation.
