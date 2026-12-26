# m01.L3 Quaternions: claims table (v7)

Lecture: `L3_quaternions.py`, script: `L3_quaternions.script.md` (88 passages, 36 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
Pages are printed page numbers. Convention of the book and of the course: scalar part last, passive matrix, product ⊗.

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Magsat (1979): star measurements with frequent attitude solutions, the setting for which a fast method was needed. | M&C Ch. 1, p. 2 |
| open.2 | Davenport's q method was not practical for most missions of the time. Shuster developed a faster method, suited to on-board computers, that is still the most widely used. | M&C Ch. 1, p. 2 |
| open.3 | QUEST = QUaternion ESTimator. | M&C Ch. 1, p. 2 |
| open.5 | One turn about one axis describes any attitude (Euler). No set of three numbers covers all attitudes without a singular point. | M&C §2.8, p. 40; §2.9.2, p. 45 |
| half.3 | q = (e sin(φ/2), cos(φ/2)). | M&C §2.9.3, p. 45, Eq. (2.124) |
| half.6 | Vector part first, scalar part last, called q4. | M&C §2.7, p. 37, Eq. (2.81) |
| half.8 | The half angles belong to the quadratic form of the matrix: two half angles make the whole angle. | M&C §2.9.3, p. 46 |
| read.2 | The identity quaternion is (0, 0, 0, 1). | M&C §2.7, p. 39, Eq. (2.90) |
| read.6 | The quaternion lies on a unit circle (for one axis) at half of the turn angle. | M&C §2.9.3, pp. 45–46 |
| read.7 | An attitude quaternion has unit norm. | M&C §2.9.3, p. 46 |
| read.8 | One condition for four numbers, six for the nine of a matrix. The norm is easy to restore. | M&C §2.9.3, p. 46; §2.9.1, p. 42 |
| matrix.2 | The matrix from axis and angle. | M&C §2.9.1, p. 42, Eq. (2.108) |
| matrix.4 | A(q) = (q4² − |q_v|²) I − 2 q4 [q_v×] + 2 q_v q_vᵀ. The multiplied-out matrix is NOT shown (derivation D4). | M&C §2.9.3, p. 45, Eq. (2.125) |
| matrix.5 | A(q) is a quadratic function of q, with no trigonometric functions. | M&C §2.9.3, p. 46 |
| double.2 | A turn by 360° changes the sign of q, not the attitude. | M&C §2.9.3, p. 47 |
| double.4 | Only 720° brings the quaternion back. | M&C §2.9.3, p. 47 |
| double.6 | q and −q give the same matrix. | M&C §2.9.3, p. 47 |
| double.8 | Keeping q4 ≥ 0 leaves three free numbers, with a jump at 180°. Better to accept both signs. | M&C §2.9.3, pp. 47–48 |
| back.2 | The squares of the four numbers follow from the diagonal, the signs from the entries beside it. The formulas are NOT shown (graded function). | M&C §2.9.3, p. 48, Eq. (2.135) |
| back.7 | Compute with the largest component (Shepperd). The four squares add up to one, so the largest is at least 1/4. | M&C §2.9.3, p. 48 |
| back.8 | The overall sign is free. | M&C §2.9.3, p. 48 |
| chain.2 | 16 multiplications for q ⊗ p, 27 for a matrix product. A(q ⊗ p) = A(q) A(p), so the order is the same as for matrices. | M&C §2.7, p. 37, Eq. (2.82a); §2.9.3, p. 47, Eq. (2.133) |
| chain.5 | Two product definitions are in use: Hamilton's (1844) and the one of the book. The place where they differ is NOT named (exercise). | M&C §2.7, pp. 37–38 |
| chain.6 | With the other product, the order of the factors is reversed. No numbers of the other result are shown. | M&C §2.7, p. 37, Eq. (2.83); §2.9.3, p. 47 |
| chain.7 | Many authors put the scalar part first and call it q0. | M&C §2.7, p. 38 |
| error.3 | The inverse of a unit quaternion is its conjugate: the vector part changes sign. | M&C §2.7, p. 39, Eqs. (2.91) and (2.95); §2.9.3, p. 46 |
| error.4 | δq = q ⊗ q_ref⁻¹. | M&C §7.2, p. 289, Eq. (7.2) |
| error.6 | For small angles, twice the vector part is the angle vector. The second-order form of the last number is NOT shown (derivation D5). | M&C §2.10, p. 59, Eq. (2.184) |
| error.7 | Control law: torque = −k_p δq_v − k_d ω. | M&C §7.2, p. 290, Eq. (7.7) |
| long.4 | This law settles at δq4 = +1 (the Lyapunov function (7.9) is zero only there). It does not guarantee the shortest path when δq4 starts negative. The 340° are checked with a simulation of one axis. | M&C §7.2, pp. 290–291 |
| long.5 | The name is unwinding. | M&C §7.6, p. 313 |
| long.6 | The factor sign(δq4) gives the shorter path. | M&C §7.2, p. 291, Eq. (7.12) |
| long.7 | q4 = cos(φ/2), and ±q are the same attitude, so take the absolute value before the inverse cosine. | M&C §2.9.3, pp. 45 and 47 |
| recap.2 | Repeats matrix.4, back.7 and double.6. | M&C §2.9.3, pp. 45–48 |
| recap.3 | Repeats chain.2, chain.5, error.4 and long.4. | M&C §2.9.3, p. 47; §7.2, pp. 289–291 |
| recap.4 | No singular point, one norm condition, and products that are cheap to compute. | M&C §2.7, p. 38; §2.9.3, p. 46 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| half.1–5, matrix.6–7 | e = (1, −1, 1)/√3, φ = 120°, q = (½, −½, ½, ½), A = [0 0 1; −1 0 0; 0 −1 0] | the two 90° turns of L1 |
| read.1–6 | q for 0°, 90°, 180° about axis 3: (0, 0, 0, 1), (0, 0, 0.71, 0.71), (0, 0, 1, 0) | Eq. (2.124) |
| read.9–10 | (0, 0.17, 0, 0.98): 20° about axis 2 | Eq. (2.124) |
| back.2, back.7 | squares 0.06, 0.14, 0.55, 0.25 for 120° about (2, 3, 6)/7 | Eq. (2.124) |
| back.6–7 | turn of 179.9°, matrix rounded to six digits: the shortcut gives a vector part of length 0.87 instead of 1.00 (13 % off), the largest component an error below 10⁻⁶ | numerical experiment |
| chain.3–4 | (0, 0, 0.71, 0.71) ⊗ (0.71, 0, 0, 0.71) = (½, −½, ½, ½) | Eq. (2.82a) |
| error.5–6 | 30° wanted, 50° reached: δq = (0, 0, 0.17, 0.98), 2 × 0.17 ≈ 0.35 rad = 20° | Eq. (7.2) |
| long.1–4 | from an error of 10° (20°) with the opposite sign, the law of Eq. (7.7) turns by 350° (340°); with the sign factor by 10° (20°) | simulation of one axis |
