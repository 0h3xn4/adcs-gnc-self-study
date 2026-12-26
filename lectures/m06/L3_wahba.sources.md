# m06.L3 Static attitude determination: claims table (v7)

Lecture: `L3_wahba.py`, script: `L3_wahba.script.md` (108 passages, 63 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**SciPy documentation** = documentation of `scipy.spatial.transform.Rotation.align_vectors`, read from the installed version.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.3 | Typical arrows are the directions to the Sun or a star and the direction of the magnetic field of the Earth. | M&C Ch. 5, p. 184 |
| open.5 | Black 1964: first published method for two measurements. One year later Wahba formulated a criterion for two or more vectors. | M&C Ch. 5, p. 183; M&C Ch. 1, p. 2 |
| pairs.1 | Unit vectors in the spacecraft body frame. The length has no information about the attitude. The three numbers on screen are an invented example of length 1. | M&C §5.1, p. 184 |
| pairs.2 | The components of the same vectors are also known in a reference frame. | M&C §5.1, p. 184 |
| pairs.3 | A r_i = b_i: A rotates vectors from the reference frame to the body frame. | M&C §5.1, p. 185, Eq. (5.1) |
| pairs.6 | With one direction, the attitude is only known up to a rotation about it. | M&C §5.1, p. 184 |
| pairs.7 | Because of the length, a unit vector has two independent numbers. An attitude needs three. | M&C §5.1, p. 184 |
| pairs.8 | Two vectors overdetermine the attitude. Both equations can only hold if the angles between the vectors agree. | M&C §5.1, p. 184 |
| pairs.9 | Parallel or antiparallel vectors do not fix the attitude. | M&C §5.1, p. 184 |
| pairs.10 | Static methods use measurements of one time. Filters accumulate a memory of past measurements. Static methods typically need no a priori estimate. | M&C Ch. 5, p. 183 |
| pairs.11 | Repeats pairs.6 and pairs.9. | M&C §5.1, p. 184 |
| triad.1 | Harold Black, 1964. Shuster later gave the method the name TRIAD. It can be read as the word "triad". | M&C Ch. 1, p. 2; M&C §5.1, p. 184 |
| triad.3 | First vector of the triad: v₁ = r₁, w₁ = b₁. | M&C §5.1, p. 185, Eq. (5.5) |
| triad.4 | Second vector: cross product, divided by its length. | M&C §5.1, p. 185, Eq. (5.5) |
| triad.5 | Third vector: cross product of the first two. | M&C §5.1, p. 185, Eq. (5.5) |
| triad.8 | The same recipe with r₁, r₂ and with b₁, b₂. | M&C §5.1, p. 185, Eqs. (5.4)–(5.5) |
| triad.9 | A v_i = w_i for i = 1, 2, 3. | M&C §5.1, p. 185, Eq. (5.4) |
| triad.11 | Repeats triad.8 and triad.9. | M&C §5.1, p. 185, Eqs. (5.4)–(5.5) |
| first.2 | A r₁ = b₁ exactly, A r₂ = b₂ only approximately. | M&C §5.1, p. 185 |
| first.3 | TRIAD assumes that the first vector is much more accurate. | M&C §5.1, p. 185 |
| first.5 | b₁ is by convention the much more accurate vector. | M&C §5.1, p. 185 |
| first.8 | The rotation about the first vector comes from the second one. | M&C §5.1, p. 184 |
| first.9 | Exactly two vectors, widely used on the ground and onboard. TRIAD has no weights. | M&C §5.1, p. 184; M&C §5.2, p. 186 |
| first.10 | More than two measurements are especially important for star trackers that track many stars. | M&C §5.2, p. 186 |
| first.11 | Repeats first.2 and first.9. | M&C §5.1, p. 185 |
| best.5 | Wahba's problem: the matrix that minimizes the loss function. | M&C §5.2, p. 186 |
| best.6 | L(A) = ½ Σ a_i |b_i − A r_i|², A orthogonal with determinant +1. The lesson writes w_i for a_i. The factor ½ does not change the answer and is only on the screen. | M&C §5.2, p. 186, Eq. (5.7) |
| best.8 | a_i = c/σ_i², most recent work sets c = 1. | M&C §5.5.2, pp. 206–207, Eq. (5.112) |
| best.10 | Any number of vectors, with non-negative weights. | M&C §5.2, p. 186 |
| best.12 | Repeats best.6. | M&C §5.2, p. 186, Eq. (5.7) |
| wish.2 | |b − A r|² = 2 − 2 b·(A r) for unit vectors. | M&C §5.2, p. 186, Eq. (5.8) |
| wish.3 | Same equation. | M&C §5.2, p. 186, Eq. (5.8) |
| wish.4 | B = Σ a_i b_i r_iᵀ, the attitude profile matrix. | M&C §5.2, p. 186, Eqs. (5.9) and (5.11) |
| wish.7 | The best A is the rotation closest to B in the Frobenius norm (orthogonal Procrustes problem). For three perpendicular vectors with weight one and without errors B = A (computed). | M&C §5.2, pp. 186–187, Eqs. (5.12)–(5.13) |
| wish.9 | L(A) = λ₀ − tr(A Bᵀ), so the loss is smallest when the trace is largest. | M&C §5.2, p. 186, Eqs. (5.9) and (5.11) |
| wish.10 | Repeats wish.9. | M&C §5.2, p. 186, Eqs. (5.9) and (5.11) |
| peak.3 | Davenport put the quaternion form of A into the loss function. | M&C §5.3.1, p. 187 |
| peak.4 | A(q) is a homogeneous quadratic function of q. The gain is qᵀKq. | M&C §2.9.3, p. 46; M&C §5.3.1, p. 187, Eqs. (5.16)–(5.17) |
| peak.5 | Block form of K. z comes from the antisymmetric part of B. Signs: exercise of the lesson. | M&C §5.3.1, pp. 187–188, Eqs. (5.17)–(5.18) |
| peak.10 | The best quaternion is the normalized eigenvector of the largest eigenvalue. | M&C §5.3.1, p. 188, Eqs. (5.19)–(5.23) |
| peak.11 | The q method needs no first guess. | M&C §5.3.1, pp. 187–189 |
| peak.12 | Not unique if the two largest eigenvalues are equal: the data are not sufficient. | M&C §5.3.1, p. 189 |
| peak.13 | Repeats peak.10. | M&C §5.3.1, p. 188, Eq. (5.23) |
| quest.1 | q method for HEAO-B in 1978. MAGSAT, one year later, needed more frequent attitudes. HEAO: High Energy Astronomy Observatory. | M&C Ch. 1, p. 2; M&C §5.3.2, p. 189 |
| quest.2 | Not possible with the computers of the time. Shuster developed QUEST for this need. | M&C Ch. 1, p. 2; M&C §5.3.2, p. 189 |
| quest.3 | Only the largest eigenvalue, with Newton-Raphson steps from a starting value that is known to be close. One step is generally sufficient. | M&C §5.3.2, pp. 190–191 |
| quest.4 | Most widely used algorithm for Wahba's problem. | M&C Ch. 1, p. 2; M&C §5.3.2, p. 189 |
| quest.6 | Davenport's method remains the best if a robust eigenvalue solver is available. | M&C §5.3.1, p. 189 |
| quest.9 | Repeats quest.6. | M&C §5.3.1, p. 189 |
| good.2 | Each term of Eq. (5.114) is the information of one vector: σ⁻²(I − b bᵀ), which is zero for a turn about b. | M&C §5.5.2, pp. 206–207, Eq. (5.114) |
| good.3 | Same term. | M&C §5.5.2, pp. 206–207, Eq. (5.114) |
| good.4 | P = F⁻¹ with F = Σ σ_i⁻²(I − b_i b_iᵀ). | M&C §5.5.2, pp. 206–207, Eqs. (5.113)–(5.114) |
| good.5 | Only the directions and the σ enter. | M&C §5.5.2, p. 207, Eq. (5.114) |
| good.8 | The covariance of two vectors has |b₁ × b₂|² in the denominator. | M&C §5.5.3, pp. 207–208, Eq. (5.120) |
| good.10 | Same formula, for directions that are close together. | M&C §5.5.3, pp. 207–208, Eq. (5.120) |
| good.12 | Repeats good.2, good.4 and good.8. | M&C §5.5.2, p. 207, Eq. (5.114); M&C §5.5.3, pp. 207–208, Eq. (5.120) |
| trap.3 | `align_vectors(a, b)` returns the rotation with a ≈ C b. Its quaternion describes the active rotation, so it is the conjugate of the quaternion of the course. | SciPy documentation, Rotation.align_vectors; lesson |
| trap.5 | With a = body vectors and b = reference vectors, the matrix is A. | SciPy documentation, Rotation.align_vectors; lesson |
| trap.6 | Static methods need measurements of the same time. The example with the field is a consequence. | M&C Ch. 5, p. 183 |
| recap.1 | Repeats pairs.6 and pairs.9. | M&C §5.1, p. 184 |
| recap.2 | Repeats triad.11 and first.5. | M&C §5.1, p. 185 |
| recap.3 | Repeats best.6, wish.4 and peak.10. | M&C §5.2, p. 186, Eqs. (5.7) and (5.11); M&C §5.3.1, p. 188, Eq. (5.23) |
| recap.4 | Repeats good.4. | M&C §5.5.2, p. 207, Eq. (5.114) |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| pairs.8 | angles 70° and 79° | drawing |
| triad.6, triad.7 | v₁ = (1, 0, 0), v₂ = (0.6, 0.8, 0): t₂ = (0, 0, 1), t₃ = (0, −1, 0) | arithmetic |
| first.6 to first.8 | Sun 0.1°, field 1°, 70° apart, 20,000 snapshots: RMS error 1.1° with the Sun first and 1.5° with the field first | simulation, fixed seed |
| best.2 to best.5 | 30°, 34°, 29°: sum of the squared gaps 257 for 40°, 14 for 31°, which is the smallest | arithmetic |
| best.8, best.9 | lake with a third of the accuracy: weight 1/9, best direction 29.7° | weighted mean |
| best.11 | ten stars at random in 10° × 10° with 5″ per axis: median error above 50″ with two stars (TRIAD), 16″ with ten | simulation, fixed seed |
| wish.1 | 360 × 180 × 360 = 23 million | arithmetic |
| peak.6 to peak.9 | matrix (2, 1; 1, 2): 2 in the direction (1, 0), largest value 3 at 45°, eigenvalue 3 | arithmetic |
| good.9 | two arrows with the same error: largest error 1.0, 4.1 and 16.2 times the error of one arrow at 90°, 20° and 5° | Eq. (5.114) |
| trap.6 | 10 min at 7.6 km/s: 4,500 km | circular orbit 520 km above the ground |

## Pictures

Sketches without data: the landmarks and the map, the satellites, the crooked frame in wish.7, the weights in best.10, the bars of the eigenvalues in peak.10 and peak.12, the curve in quest.3, the pencil and the brooms, the star photos. In first.2 and first.3 the errors are drawn much larger than in reality.

## Not shown on purpose

How A follows from the two corners (first exercise of the lesson). The components and signs of z. The relation between the smallest loss and the largest eigenvalue. The meaning of the smallest eigenvalue. The error about the axis that is perpendicular to two arrows, and a covariance of two perpendicular arrows (D5).
