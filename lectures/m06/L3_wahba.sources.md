# m06.L3 — Static attitude determination: claims table

Lecture source: `lectures/m06/L3_wahba.py` (five ideas, each with a prediction
pause or a quick check; recap as a picture montage; layout, helpers and colours
from the approved M01 lectures and M06 L2).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. Pages are printed page numbers. No
open source is used: every claim of this lesson is in M&C Ch. 1, 2, 4 and 5.

"Page image" means that I read the passage or equation from a rendered image of
the page, not from the text layer. Page images read in this session: M&C pp. 2,
46, 128, 143, 183, 184, 185, 186, 187, 188, 189, 191, 206, 207. Text layer read:
M&C pp. 2, 45–46, 183–191, 204–208.

**Notation (lesson versus M&C).** The lecture follows the lesson: weights w_i
(M&C write a_i), attitude error δθ and covariance P_θθ (M&C write δϑ, P_ϑϑ),
triad vectors t_1, t_2, t_3 built from v_1, v_2 (M&C Eq. 5.5 writes v_i for the
reference triad and w_i for the body triad, with r_× and b_× for the second
axis). Same conventions as M&C: A = A_BN maps reference to body components
(Eq. 5.1, p. 185), scalar-last quaternion, A(q) of Eq. (2.125). The weights
w_i = 1/σ_i² are Eq. (5.112) with c = 1 ("most recent work sets c = 1",
p. 207). The lesson and the book agree on every point used here; no
discrepancy found.

**Examiner rule.** The lecture does not show or say how A follows from the two
triads (lesson: "Find A from M_b and M_r yourself"); it shows only the property
A t_i^(r) = t_i^(b) (M&C Eq. 5.4) and calls the step "your first exercise". It
does not show the components or signs of z in K (lesson exercise, drill
g_K_parts): K is shown with the block structure the lesson prints, and z is
labelled "from B − Bᵀ, its exact signs: your exercise". It never relates the
minimum loss to λ_max (drill g_wahba_loss; M&C Eqs. 5.9, 5.24 are not shown);
the eigenvalue bars carry no numbers. It shows no per-axis error of two
perpendicular vectors and nothing about the axis normal to both (derivation D5,
drill g_two_vectors; M&C Eqs. 5.118–5.121 are not shown): the two-vector
picture shows only the shape of the error ellipse for turns about axes in the
plane of the vectors, without σ values, and the long-to-short ratio at 20°
apart for equal noise. "Check yourself" questions: the smallest eigenvalue is
not discussed, and the 10° Sun-magnetometer case is not shown (the lecture uses
two generic directions 20° apart; the general statement is the lesson's own
text). In the scene file the TRIAD answer comes from scipy's `align_vectors`
with an infinite primary weight, and K from its defining property
qᵀKq = tr(A(q)Bᵀ) by polarization, so the file contains neither recipe.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Intro: from two measured directions (Sun and Earth's magnetic field) a spacecraft can find its full attitude. | M&C §5.1, p. 184 (two vectors, typically Sun and magnetic field; two unit-vector measurements determine A) | page image |
| 2 | Davenport's method computed the attitude of an astronomy observatory satellite (HEAO-B, 1978); one year later MAGSAT needed more frequent attitude computations than the computers of the time could give; QUEST was devised for this (Shuster, Magsat launched late 1979). | M&C §5.3.2, p. 189; Ch. 1, p. 2 | page images |
| 3 | Recap of L2: gyro = true rate + bias + white noise, bias driven by white noise; one vector (gravity) leaves the rotation about itself (yaw) free; star tracker roll (about the boresight) is less accurate. | M&C §4.7.1, p. 143, Eq. (4.31); §5.1, p. 184; §4.2.3, p. 128 | page images |
| 4 | The Sun sensor gives b_1 in the body frame, the reference direction r_1 is known in the reference frame; the attitude matrix maps r_1 onto b_1. | M&C §5.1, pp. 184–185, Eq. (5.1); lesson ("from a model or a catalogue") | page images |
| 5 | One direction leaves the rotation about it free. | M&C §5.1, p. 184 (a unit vector has two pieces of attitude information; with parallel vectors the attitude is determined only up to a rotation about them) | page image |
| 6 | With a second direction only one rotation angle about the first fits; two directions fix the attitude. | M&C §5.1, p. 184 ("two unit vector measurements are required"; non-parallel) | page image; drawing computed (cone of the body-fixed field arrow) |
| 7 | A unit vector carries two independent pieces of attitude information (norm constraint); the attitude needs three; two vectors give four, one more than needed (TRIAD uses three of the four). | M&C §5.1, p. 184; Ch. 5, pp. 183–184 | page images |
| 8 | Static attitude determination: measurements at one time, no use of the motion (no "memory" of past measurements); static methods typically need no a priori attitude estimate (narration "usually", screen "usually no earlier estimate"). | M&C Ch. 5, p. 183 | page image |
| 9 | Quick check: parallel (or antiparallel) directions leave the rotation about them free; two non-parallel directions are needed. | M&C §5.1, p. 184 | page image |
| 10 | TRIAD was the first published method of its kind (Black, 1964); it uses exactly two vectors. | M&C Ch. 5, p. 183; §5.1, p. 184; Ch. 1, p. 2 | page images |
| 11 | TRIAD builds a triad: first axis = first vector, second along the cross product of the two (normalised), third = first × second (right-handed). | M&C §5.1, p. 185, Eq. (5.5) | page image |
| 12 | Build the triad once from the body and once from the reference vectors; the attitude turns each reference triad vector onto its body partner. | M&C §5.1, p. 185, Eqs. (5.3)–(5.4) | page image |
| 13 | TRIAD satisfies A r_1 = b_1 exactly; an error in the second vector only turns the triad about the first; TRIAD trusts the first vector completely (it assumes the first vector is much more accurate). | M&C §5.1, p. 185 (estimate satisfies A r1 = b1 exactly, A r2 = b2 only approximately; independent of the component of b2 along b1) | page image; animation computed |
| 14 | Put the more accurate sensor first. | M&C §5.1, p. 185 (b1 conventionally the much more accurately determined vector); lesson | page image; Monte Carlo (computed) |
| 15 | Quick check: TRIAD uses exactly two vectors and gives them no weights; it trusts the first completely; put the best sensor first. | M&C §5.1, pp. 184–185; §5.2, p. 186 (improve on TRIAD by weighting and more than two vectors, important for star trackers) | page images |
| 16 | Wahba posed the general weighted problem one year after TRIAD (1965): minimise L(A) = ½ Σ w_i ‖b_i − A r_i‖² over orthogonal A with determinant +1. | M&C Ch. 5, p. 183; §5.2, p. 186, Eq. (5.7) | page images |
| 17 | Weights w_i = 1/σ_i²; this choice also gives the best estimate. | M&C §5.5.2, pp. 206–207, Eq. (5.112) (c = 1) and the sentence after Eq. (5.114) | page images |
| 18 | For unit vectors, minimising L is the same as maximising tr(A Bᵀ); B = Σ w_i b_i r_iᵀ is the attitude profile matrix (3×3). | M&C §5.2, p. 186, Eqs. (5.8)–(5.11) | page image |
| 19 | Key: Wahba's problem asks for the rotation that best fits all the weighted vectors. | M&C §5.2, p. 186 | page image |
| 20 | Davenport substituted A(q) into the loss; A(q) is a homogeneous quadratic function of q, so the gain is the quadratic form qᵀKq. | M&C §2.9.3, p. 46; §5.3.1, p. 187, Eqs. (5.14)–(5.17) | page images; numeric (qᵀKq = tr(A(q)Bᵀ) asserted) |
| 21 | K is a symmetric 4×4 matrix built from B; z comes from the antisymmetric part of B (signs: lesson exercise). | M&C §5.3.1, pp. 187–188, Eqs. (5.17)–(5.18) | page images; numeric (upper block B + Bᵀ − tr(B) I₃ asserted) |
| 22 | The optimal quaternion is the eigenvector of K for its largest eigenvalue. | M&C §5.3.1, p. 188, Eq. (5.23) (also by a Lagrange multiplier) | page image |
| 23 | The solution is not unique only if the two largest eigenvalues are equal; then the data do not fix the attitude. | M&C §5.3.1, p. 189 | page image; numeric (parallel vectors: tie asserted) |
| 24 | On early computers the q method could not run often enough for MAGSAT; QUEST finds λ_max by Newton–Raphson iteration on the characteristic equation of K; Davenport's method remains the best choice when a robust eigenvalue solver is available. | M&C §5.3.2, pp. 189–191; §5.3.1, p. 189; Ch. 1, p. 2 | page images |
| 25 | Key: the best quaternion is the eigenvector of K with the largest eigenvalue. | M&C §5.3.1, p. 188, Eq. (5.23) | page image |
| 26 | One vector gives no information about a rotation about itself; its information σ⁻²(I − b bᵀ) lies in the plane perpendicular to it. | M&C §5.5.2, pp. 206–207, Eq. (5.114) and its interpretation on p. 207 | page images |
| 27 | Sum the information of all vectors, each weighted by 1/σ_i²; the inverse is the attitude error covariance (body frame); QUEST measurement model: small noise, symmetric about each vector. | M&C §5.5.2, pp. 205–206, Eqs. (5.107), (5.112)–(5.114); p. 207 | page images |
| 28 | Two vectors close together: the error about their common direction grows (20° apart, equal noise: 5.7 × the error across, computed). | M&C §5.5.3, pp. 207–208, Eq. (5.120) (the term divided by ‖b1 × b2‖²); lesson | page images; numeric |
| 29 | Quick check: a vector along b3 carries no information about a rotation about b3. | M&C §5.5.2, p. 207, Eq. (5.114) | page images |
| 30 | Key: directions close together give a large error about their common direction. | M&C §5.5.3, pp. 207–208, Eq. (5.120) | page images |
| 31 | Recap key: two non-parallel directions fix the attitude; TRIAD trusts its first vector; Wahba's problem weights every vector, and the weights to use are 1/σ² (Eq. 5.112, not Wahba's: her formulation has no link to the noise, p. 183); the best quaternion is the top eigenvector of K; close directions give a large error about their common direction. | M&C §5.1, pp. 184–185; §5.2, p. 186; §5.3.1, p. 188, Eq. (5.23); §5.5.2, p. 206, Eq. (5.112); §5.5.3, pp. 207–208, Eq. (5.120) | as rows 9, 15, 17, 25, 30 |

## Computed on screen (no citation needed)

- Chapter 1: the body-fixed field arrow sweeps a cone when the body spins about
  the Sun line (drawing computed with rotation matrices); count 2 + 2 = 4 > 3.
- Chapter 2: 20000 simulated snapshots (QUEST measurement model, Sun 0.1°,
  magnetometer 1° per axis, Sun and field 71° apart): RMS attitude error
  1.07° → 1.1° with the Sun first, 1.46° → 1.5° with the field first
  (asserted; the verifier's 10⁵-run values are 1.072° and 1.461°). The TRIAD
  answer is checked for A r1 = b1 and best fit of the second vector about b1.
- Chapter 3: planar sketch with three pairs, loss ½ Σ ‖b_i − R(φ) r_i‖² over
  the turn, minimum near 41° (asserted); 3 × noise → weight ratio 9 : 1.
- Chapter 4: 2-D sketch: xᵀK₂x on the unit circle peaks along the top
  eigenvector (asserted). One snapshot with Sun 0.1°, field 1°, star 0.2°:
  four distinct eigenvalues of K (no numbers shown), q̂ = (0.09, 0.18, 0.27,
  0.94) = q_true to two decimals, attitude error 0.1° (asserted; also equal to
  scipy's align_vectors). Two parallel vectors: the two largest eigenvalues tie
  (asserted).
- Chapter 5: equal noise, in-plane error ellipse: a circle at 90°; at 20°
  long/short = 5.7 (asserted). 20000 simulated snapshots solved with the q
  method: simulated ratio 5.61 → 5.6 (verifier, 4·10⁴ runs: 5.65); 86.5 %
  → 87 % inside the 2σ ellipse (asserted; 2-D theory 86.5 %). The scatter
  plot shows the first 700 snapshots.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L2 recap `ω̃ = ω + β + η_v` | M&C p. 143, Eq. (4.31a) (M&C write ω for the measured, ω^true for the true rate) |
| `b_1 = A r_1` | M&C p. 185, Eq. (5.1) |
| `t1 = v1/‖v1‖`, `t2 = v1×v2/‖v1×v2‖`, `t3 = t1×t2` | M&C p. 185, Eq. (5.5) (lesson notation) |
| `A t_i^(r) = t_i^(b)` | M&C p. 185, Eq. (5.4) |
| `A r_1 = b_1 exactly` | M&C p. 185 |
| `L(A) = ½ Σ w_i ‖b_i − A r_i‖²`, `AᵀA = I, det A = +1` | M&C p. 186, Eq. (5.7) (a_i → w_i) |
| `w_i = 1/σ_i²` | M&C p. 206, Eq. (5.112) with c = 1 (p. 207) |
| `min L ⟺ max tr(A Bᵀ)`, `B = Σ w_i b_i r_iᵀ` | M&C p. 186, Eqs. (5.9), (5.11) |
| `tr(A(q) Bᵀ) = qᵀ K q` | M&C p. 187, Eqs. (5.14)–(5.16) (L = λ0 − qᵀKq, with L = λ0 − tr(ABᵀ) from Eq. 5.9); numeric |
| `K = [[B + Bᵀ − tr(B) I₃, z], [zᵀ, tr(B)]]` | M&C p. 187, Eq. (5.17) |
| `q̂ = eigenvector of K for λ_max` | M&C p. 188, Eq. (5.23) |
| `P_θθ = [Σ σ_i⁻² (I − b_i b_iᵀ)]⁻¹` | M&C p. 206, Eqs. (5.113)–(5.114) (δϑ → δθ) |
| `I − b bᵀ` (information of one vector) | M&C p. 207 (each term of Eq. 5.114 is the information of one vector) |
| recap `q̂ ↔ λ_max` (q̂ belongs to the largest eigenvalue) | M&C p. 188, Eq. (5.23) |

## Narration changes for the voice (Phonon, Preston)

- "TRIAD", "QUEST", "MAGSAT" are written "Triad", "Quest", "Magsat" in the
  narration (the framework spells all-capital words letter by letter); the
  screen shows the capitals.
- "axes" is avoided in the narration ("in the body frame", "a new frame"):
  Whisper heard "axis" in a take of "in body axes".
- The snapshot count is not spoken ("many simulated snapshots"); the screen
  shows "20000". Whisper writes numbers as digits, so the take check cannot
  match "twenty thousand".
- "Numpy's eigh" became "Numpy's eigenvalue solver" (Whisper heard "eye").
- "Shuster's Quest" became "Quest" in the narration (Whisper writes
  "Schuster"); the screen keeps "QUEST (Shuster)".
- American spelling "minimizes", "maximizing" (Whisper output spelling).
- Sentences with a detached sound in every take were reworded: the
  magnetometer cone, the triad construction, the computer history and the
  noise assumption of the covariance ("in the body frame" is
  dropped there; the screen note keeps "body frame").
- The two recap key blocks are one block (two key blocks in a row left a
  1.4 s silence between them).
- "Wahba" stays: Whisper writes "Waba" (the name is not in the recogniser's
  names prompt). The listen-check result is in the final report.
- Verification v1 fixes: the recap says "Wahba's problem weights every
  vector. Use one over its noise variance." (the 1/σ² weights are M&C
  Eq. 5.112, not Wahba's); "it usually needs no earlier estimate" (M&C
  "typically"); the Monte Carlo runs use 20000 snapshots so the shown values
  (1.1°, 1.5°, 5.6) match the long-run values.
- Goals: "predict" became "estimate" on screen and in the narration (the
  framework's style check reads "predict" in a statement as a prompt).

## Left out

- The scipy convention trap of the lesson (align_vectors returns A_BN as a
  matrix, but its quaternion is the conjugate): a side topic; the lesson covers it.
- QUEST in detail (Eqs. 5.25–5.37), ESOQ, SVD, FOAM: not in the lesson's Read
  section beyond the history sentence.
- The predicted vectors Â r_i in place of the true ones (p. 207) and the B-matrix
  forms of the covariance (Eqs. 5.116–5.117): left out (one idea per chapter).
- TASTE / data-quality check (p. 189) and λ_max ≤ λ0: left out (drill g_wahba_loss).
- The two-vector covariance formulas (Eqs. 5.118–5.122): derivation D5.
