# m02.L1 Inertia, composite bodies and principal axes: claims table (v7)

Lecture: `L1_inertia.py`, script: `L1_inertia.script.md` (116 passages, 56 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Photograph of three men who hold a model of Explorer 1, the first satellite that the US successfully launched. It is long and thin. | M&C §3.3.3.2, p. 88 and Fig. 3.3 |
| open.2 | It was meant to spin about its long axis and went into a flat spin about an axis across it. | M&C §3.3.3.2, p. 88 |
| open.4 | Energy was lost in the four flexible wire antennas. The moments of inertia decide which axis the spin ends on (only named here). | M&C §3.3.3.2, p. 88 |
| open.5 | Kinematics describes the motion without its causes, dynamics adds torques. | M&C Ch. 3, p. 67 |
| chair.3 | Momentum along a line is p = m v, with one number for the mass. | M&C Ch. 3, p. 67 |
| chair.4 | Angular momentum of a point: the arrow to the point × its momentum. | M&C Ch. 3, p. 67; §3.3.1, p. 77, Eq. (3.51) |
| chair.5 | v = ω × ρ, so the distance enters H twice. | M&C §3.3.2, p. 80, Eqs. (3.62) and (3.63) |
| chair.6 | Moment of inertia: the sum of mass times squared distance from the axis. | M&C §3.3.2, p. 81, Eq. (3.69a) |
| matrix.4 | H of a point is perpendicular to its arrow and to its velocity. | M&C §3.3.1, p. 77, Eq. (3.51) |
| matrix.5 | In general H and ω are not parallel. | M&C Ch. 3, p. 67; §3.3.2, p. 83 |
| matrix.7 | H = I ω, I is a 3×3 matrix. | M&C §3.3.2, p. 81, Eq. (3.66) |
| matrix.10 | The diagonal holds the moments, the other places hold −Σ m ρ_k ρ_l. | M&C §3.3.2, p. 81, Eqs. (3.69a) to (3.69d) |
| matrix.12 | A principal moment is zero only if all mass lies on a mathematical straight line, which is impossible for a real body. | M&C §3.3.2, p. 81, Eq. (3.69); p. 82 |
| matrix.13 | Repeats matrix.5 and matrix.7. | M&C §3.3.2, p. 81, Eq. (3.66) |
| def.1 | I = Σ m_i (‖ρ_i‖² 1 − ρ_i ρ_iᵀ), with ρ from the center of mass. | M&C §3.3.2, p. 80, Eq. (3.64) |
| def.2 | What is left on the diagonal: I11 = Σ m (ρ2² + ρ3²). | M&C §3.3.2, pp. 80–81, Eqs. (3.64) and (3.69) |
| def.3 | I12 = −Σ m ρ1 ρ2. | M&C §3.3.2, p. 81, Eq. (3.69d) |
| def.6 | The inertia depends on the point. For the motion in orbit it is the center of mass. | M&C §3.3.2, pp. 80–81, Eqs. (3.64) and (3.67) |
| def.7 | The inertia is defined in the frame in which the arrows are represented. | M&C §3.3.2, p. 80 |
| def.8 | Some authors call the elements beside the diagonal the products of inertia, others their negatives. The book warns that the notation varies. | M&C §3.3.2, p. 82 and footnote 6 |
| def.12 | Repeats def.6 to def.8. | M&C §3.3.2, pp. 80–82 |
| shift.3 | H about another point = H about the center of mass + H of the center of mass, so the inertias add. | M&C §3.3.1, p. 79, Eq. (3.56); §3.3.2, p. 81, Eq. (3.67) |
| shift.4 | Parallel-axis theorem: I_O = I_cm + m (‖r‖² 1 − r rᵀ). | M&C §3.3.2, p. 81, Eq. (3.67) |
| shift.5 | The second part has the form of the definition for one point. The proof is NOT shown (exercise of the lesson). | M&C §3.3.2, p. 81, Eq. (3.67) |
| shift.9 | The diagonal of the shift is mass times squared distance, so it is never negative. | M&C §3.3.2, p. 81, Eq. (3.67) |
| shift.11 | The theorem holds from the center of mass, so a shift between two other points needs two steps. | M&C §3.3.2, p. 81, Eq. (3.67) |
| shift.12 | Repeats shift.4 and shift.11. | M&C §3.3.2, p. 81, Eq. (3.67) |
| build.1 | This is the method used in practice. Subassemblies: electronics boxes, reaction wheel assemblies, star trackers. | M&C §3.3.2, p. 81, Eq. (3.68) |
| build.4 | A composite body has one common center of mass. | M&C §3.3.1, p. 78, Eq. (3.54) |
| build.5 | r_cm = Σ m_k r_k / Σ m_k. | M&C §3.3.1, p. 78, Eq. (3.54) |
| build.13 | All terms of the sum belong to one frame. | M&C §3.3.2, p. 81, Eq. (3.68) |
| build.14 | Repeats the three steps. | M&C §3.3.1, p. 78, Eq. (3.54); §3.3.2, p. 81, Eq. (3.68) |
| frame.3 | ω goes into N, I_N acts there, H comes back to B. | M&C §3.3.2, p. 81, Eq. (3.66) |
| frame.4 | I_B = A_BN I_N A_BNᵀ. The inertia is a second-rank tensor. | M&C §3.3.2, p. 81, Eq. (3.66); p. 80, footnote 5 |
| frame.8 | The trace is the sum of the diagonal, and tr(AB) = tr(BA), so it is the same in every frame. | M&C §2.1, pp. 19–20, Eqs. (2.10) and (2.11c) |
| frame.10 | Repeats frame.4 and frame.8. | M&C §3.3.2, p. 81, Eq. (3.66) |
| axes.5 | I e = J e: principal axis e and principal moment J. | M&C §3.3.2, p. 82, Eq. (3.70) |
| axes.6 | Three of them, at right angles. | M&C §3.3.2, p. 82, Eq. (3.70) |
| axes.7 | Every inertia matrix has three orthogonal principal axes, and it is diagonal in their frame. | M&C §3.3.2, p. 82, Eqs. (3.70) and (3.71) |
| axes.8 | Principal axes are eigenvectors, principal moments are eigenvalues. The closed form for a 2×2 block is NOT shown (derivation D2). | M&C §3.3.2, p. 82, Eq. (3.70) |
| axes.9 | A torque-free spin about a principal axis is steady, otherwise there is a wobble. Spinning spacecraft are balanced with small weights, like a car wheel. | M&C §3.3.3.1, pp. 84–85 |
| axes.11 | Three orthogonal principal axes. H is parallel to ω only for a turn about one of them. | M&C §3.3.2, pp. 82–83 |
| traps.2 | A_BP has the principal axes as columns. The course uses its transpose, with the axes as rows. | M&C §3.3.2, p. 82, Eq. (3.71) |
| traps.3 | An eigenvector is fixed only up to a factor. A left-handed triad is not a rotation. | M&C §2.8, p. 40; §2.4, p. 28 |
| traps.4 | A proper rotation has determinant +1. The repair is NOT shown (exercise of the lesson). | M&C §2.4, p. 28 |
| traps.5 | An axis of rotational symmetry is a principal axis. With two equal moments, any perpendicular pair across it will do. | M&C §3.3.2, p. 82; §3.3.3.1, p. 87 |
| traps.9 | Repeats traps.2 to traps.4. | M&C §2.4, p. 28; §2.8, p. 40 |
| valid.3 | The three principal moments as sums of squares of two coordinates. | M&C §3.3.2, p. 82, Eqs. (3.72a) to (3.72c) |
| valid.4 | I1 + I2 = I3 + 2 Σ m ρ3². | M&C §3.3.2, p. 82, Eqs. (3.72a) to (3.72c) |
| valid.5 | Triangle inequality: no principal moment is larger than the sum of the other two. | M&C §3.3.2, p. 82, Eq. (3.73) |
| valid.8 | Equality only if all the mass lies in one plane. | M&C §3.3.2, p. 82, Eq. (3.73) |
| valid.10 | Repeats valid.5. Why the test needs the principal moments is asked, NOT answered (exercise of the lesson). | M&C §3.3.2, p. 82, Eq. (3.73) |
| recap.1 | Repeats open.2. | M&C §3.3.3.2, p. 88 |
| recap.2 | Repeats def.1 and matrix.7. | M&C §3.3.2, pp. 80–81, Eqs. (3.64) and (3.66) |
| recap.3 | Repeats build.14 and frame.4. | M&C §3.3.2, p. 81, Eqs. (3.66) to (3.68) |
| recap.4 | Repeats axes.7 and valid.5. | M&C §3.3.2, p. 82, Eqs. (3.70) to (3.73) |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| chair.7–9 | two weights of 2 kg at 0.8 m: 2.56 kg m². At 0.2 m: 0.16 kg m², one sixteenth | arithmetic |
| matrix.2–10 | dumbbell, 2 kg at ±(1, 0.5, 0) m: I = [[1, −2, 0], [−2, 4, 0], [0, 0, 5]] kg m². For ω = 1 rad/s about b1: speed 0.5 m/s, H = (1, −2, 0), 63.4° from ω | Eqs. (3.62)–(3.64) |
| matrix.12 | rod along b1: I = diag(0, 5, 5) kg m² | the same |
| def.10 | spacecraft of build.10 with the wrong sign beside the diagonal: same diagonal, same principal moments, principal axis off by 26.4° | eigenvalues |
| shift.6–8 | panel 20 kg at (0, 2.4, 0.6) m, own I11 = 1.6: 20 × 6.12 = 122.4, together 124.0 kg m² | Eq. (3.67) |
| build.5–10 | bus 100 kg, diag(40, 30, 35), panel diag(1.6, 0.2, 1.8): common center (0, 0.4, 0.1) m, I = [[143.6, 0, 0], [0, 36.2, −24.0], [0, −24.0, 132.8]] kg m², panel share of I11 60 % | Eqs. (3.54), (3.68) |
| build.11 | the same matrix from clouds of point masses, without a shift | Eq. (3.64) |
| frame.5–9 | diag(10, 20, 30) seen in a frame turned by 30° about axis 1: 22.50, 27.50 and 4.33, trace 60. The one-sided product has 15 and −10 beside the diagonal | Eq. (3.66) |
| axes.2–6 | ω along axis 2: H at −34°. ω at 45°: H at 84°. Parallel at 13.2° (30.6 kg m²) and 103.2° (138.4 kg m²). Axis 1: 143.6 kg m² | Eq. (3.70) |
| traps.3 | `numpy.linalg.eigh` gives a left-handed frame (determinant −1) for this spacecraft | computed |
| traps.6–8 | moments 100 and 101, element 0.5: axes turn by 22.5°, moments change by 0.21. Moments 36.2 and 132.8 with −24.0: axes turn by 0.24° | eigenvalues |
| valid.1, valid.6 | 2, 3, 6: 6 > 5 | arithmetic |
| valid.7 | 143.6 < 30.6 + 138.4 = 169.0 | the numbers above |

## Notation

The book writes J for the inertia and keeps I for the identity (p. 82, footnote 6). The course and this lecture write I for the inertia and **1** for the identity, as the lesson does. The book writes A_BP with the principal axes as columns (Eq. 3.71); the course uses the transpose, with the axes as rows. The order I1 ≤ I2 ≤ I3 is the convention of the course.
