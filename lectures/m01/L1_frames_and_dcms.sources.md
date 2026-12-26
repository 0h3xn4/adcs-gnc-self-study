# m01.L1 Frames and direction cosine matrices: claims table (v7)

Lecture: `L1_frames_and_dcms.py`, script: `L1_frames_and_dcms.script.md` (99 passages, 48 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
Pages are printed page numbers. M&C writes `D` for a direction cosine matrix in §2.4 and `A` from §2.8 on.
The lecture uses `A` everywhere, with N for the reference frame and B for the body frame.

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | A star tracker is basically a digital camera. It reports star directions. | M&C §4.2.1, p. 125 |
| open.2 | Star directions measured on board are compared with known directions from a star catalog. | M&C Ch. 5, p. 184 |
| open.3 | The attitude is the orientation of the body axes relative to the axes of the catalog. | M&C Ch. 5, p. 184 |
| open.4 | Attitude determination is basically the search for the matrix that takes vectors from a frame fixed in space to a frame fixed in the body. | M&C §2.8, p. 40 |
| open.5 | Hubble points at one spot for hours (p. 3) and holds a target to 7/1000 arcsec, a human hair seen at about 1.5 km (p. 6). | M&C Ch. 1, pp. 1, 3 and 6 |
| frames.2 | An orthonormal set of basis vectors defines a reference frame. | M&C §2.4, p. 24 |
| frames.3 | The cross product obeys the right-hand rule. The course uses right-handed frames. | M&C §2.5, pp. 30–31 |
| frames.4 | A frame has an origin and an orientation. The orientation matters more for attitude. | M&C §2.6, p. 31 |
| frames.5 | The body frame is fixed in the spacecraft, often tied to a stiff navigation base that carries the critical sensors and instruments. | M&C §2.6.1, p. 31 |
| frames.6 | The ICRF axes are fixed relative to several hundred distant radio sources outside our galaxy. | M&C §2.6.2, p. 32 |
| arrow.1 | A vector exists independently of any frame. | M&C §2.4, p. 25 |
| arrow.3 | The components in a frame are the dot products with its axes. | M&C §2.4, p. 25, Eq. (2.41) |
| arrow.4 | Dot product with a unit axis = length times cosine = length of the shadow. | M&C §2.4, pp. 25–26 |
| arrow.5 | Passive view: the vector is fixed, the frame turns. | M&C §2.4, p. 26 |
| arrow.8 | Lengths are the same in both frames. | M&C §2.4, pp. 27–28, Eq. (2.50) |
| arrow.9 | Passive (alias) and active (alibi) view. Opposite sense of rotation, unexpected minus signs, real errors. | M&C §2.4, p. 26 |
| build.3 | New component = sum of (new axis · old axis) times old component. | M&C §2.4, p. 24, Eq. (2.38b) |
| build.6 | The three dot products are one matrix product, with the body axes as rows. | M&C §2.4, pp. 24–25, Eqs. (2.42)–(2.43) |
| build.7 | r_B = A_BN r_N (the book: A_GF x_F = x_G). | M&C §2.8, p. 40, Eq. (2.99) |
| build.8 | Direction cosine matrix: every entry is the cosine of the angle between two axes. | M&C §2.4, pp. 25–26, Eq. (2.43) |
| read.2 | Rows of A_BN = body axes in N. | M&C §2.4, pp. 26–27, Eq. (2.45) |
| read.4 | Columns of A_BN = reference axes in B. | M&C §2.4, pp. 26–27, Eq. (2.45) |
| legal.2 | Rows are unit vectors and perpendicular. | M&C §2.4, p. 27 |
| legal.3 | A Aᵀ = I. | M&C §2.4, p. 27, Eq. (2.48) |
| legal.4 | The transpose is the inverse and reverses the direction, A_NB = A_BNᵀ. | M&C §2.4, pp. 26–27, Eqs. (2.44) and (2.48) |
| legal.5 | Six conditions on nine numbers leave three degrees of freedom. | M&C §2.9.1, p. 42 |
| legal.8 | The determinant of an orthogonal matrix is ±1. With −1, a right-handed frame becomes left-handed. | M&C §2.5, p. 31, and §2.4, p. 28 |
| turn.2 | Positive turn about axis 3: counterclockwise when axis 3 points at the viewer. | M&C §2.9.1, p. 42 |
| turn.3 | Row one of R3 from direction cosines. | M&C §2.4, p. 25, Eq. (2.43b) |
| turn.4 | Rows two and three of R3 from direction cosines. | M&C §2.4, p. 25, Eq. (2.43b) |
| turn.5 | Form of R1 and R2. | M&C §2.9.6, p. 55, Eq. (2.164) |
| turn.6 | Place of the minus sign in R1, R2, R3 (the circle rule is an own observation, checked numerically). | M&C §2.9.6, p. 55, Eq. (2.164) |
| turn.8 | The sign error on WMAP: velocity aberration correction for the star tracker measurements, easily corrected. | M&C §2.4, p. 26, with footnote 1 |
| chain.2 | x_H = A_HG (A_GF x_F), so A_HF = A_HG A_GF. | M&C §2.4, p. 27, Eqs. (2.46)–(2.47) |
| chain.3 | The first turn stands on the right. | M&C §2.4, p. 27, Eq. (2.47) |
| chain.9 | The same rule with a fourth frame. | M&C §2.4, p. 27, Eq. (2.47) |
| euler.3 | Euler's theorem: any rotation is a rotation about a fixed axis. Euler (1707–1783) laid the foundations. | M&C §2.8, p. 40, with footnote 6; Ch. 1, p. 2 |
| euler.4 | A e = e, so e is an eigenvector with eigenvalue one. | M&C §2.8, pp. 40–41, Eqs. (2.99)–(2.100) |
| euler.6 | Split into a part along e and a part perpendicular to e. | M&C §2.9.1, pp. 41–42, Eqs. (2.105)–(2.106) |
| euler.7 | The turned vector: parallel part + cos · perpendicular part − sin · (e × x). | M&C §2.9.1, p. 42, Eq. (2.107) |
| euler.8 | The minus sign follows from the passive view. | M&C §2.9.1, p. 42 |
| euler.9 | Axis and angle form of the matrix (shown). | M&C §2.9.1, p. 42, Eq. (2.108) |
| back.2 | The trace depends on the angle only. The formula is NOT shown (derivation D1). | M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113) |
| back.3 | The angle follows from an inverse cosine of a function of the trace. The formula is NOT shown (D1). | M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113) |
| back.8 | Differences of opposite entries hold the sine and the axis. | M&C §2.9.1, p. 43, Eq. (2.114) |
| back.10 | At 180° the axis comes from another part of the matrix. The part is NOT shown (lesson and drill). | M&C §2.9.1, p. 43, Eqs. (2.114)–(2.115) |
| recap.2 | Recap of chapters 3 to 5. | M&C §2.4, pp. 24–27; §2.8, p. 40 |
| recap.3 | Recap of chapters 6 to 8. | M&C §2.4, p. 27, Eq. (2.47); §2.8, p. 40 |

## Computed numbers

- Example arrow r_N = (0.60, 0.80, 0.90). It is not a unit vector on purpose. Turn of 30° about axis 3:
  r_B = (0.92, 0.39, 0.90). Products 0.52 + 0.40 = 0.92. Length squared 1.81 in both frames.
- Matrix rows (0.87, 0.50, 0), (−0.50, 0.87, 0), (0, 0, 1). Row checks 0.75 + 0.25 = 1 and −0.43 + 0.43 = 0.
- Catalog star (0.36, 0.48, 0.80), a unit vector. The tracker numbers in the opening come from the same
  30° turn (asserted in the lecture file).
- Book experiment: R3(90°) R1(90°) puts the spine down with the cover to the reader. R1(90°) R3(90°) puts the book
  upright with the spine to the reader. Single turn of the first case: axis (1, −1, 1)/√3, angle 120°.
- Small angle: 1 − cos(1e−8) = 5e−17, so the inverse cosine returns exactly 0. The comparison plot uses 40
  random axes with a fixed seed.
- Hair picture: 0.007 arcsec at 1.5 km is 51 micrometres.

The lecture file asserts these numbers when it is loaded. An independent script checks them again, see
`L1_frames_and_dcms.verification.md`.
