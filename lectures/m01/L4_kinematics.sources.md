# m01.L4 Attitude kinematics and integration: claims table (v7)

Lecture: `L4_kinematics.py`, script: `L4_kinematics.script.md` (80 passages, 32 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**Solà 2017** = J. Solà, *Quaternion kinematics for the error-state Kalman filter*, arXiv:1711.02508v1 (public). It uses Hamilton's product; the claims taken from it do not depend on the product.
**Blaha & Gilmore 1973** = R. J. Blaha, J. P. Gilmore, *Strapdown System Performance Optimization Test Evaluations (SPOT)*, Vol. I, Draper Laboratory R-743, NASA CR-135484, 1973, https://ntrs.nasa.gov/citations/19730022877 (public).
Pages are printed page numbers. ω is the rate of B relative to N, in body components.

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.2 | Gyros measure the angular rate, not the attitude. | M&C §4.7, p. 140 |
| open.4 | Between measurements the filter propagates the attitude quaternion with the gyro rates. | M&C §6.2.2, p. 251 |
| rate.2 | The angular velocity is a vector along the rotation axis, its magnitude is the rate of the turn. | M&C §3.1.1, pp. 68–69, Eq. (3.4) |
| rate.3 | ω is the rate of the body relative to the reference frame, given in body components. | M&C §3.1.1, pp. 68–69; §3.2, p. 71 |
| rate.6 | Rate gyros give the rate, rate-integrating gyros give accumulated angles. | M&C §4.7, p. 140 |
| rate.7 | Kinematics describes the motion without its causes, dynamics adds torques and inertia. | M&C Ch. 3, p. 67 |
| small.2 | In a short time Δt the attitude changes by a turn about the axis of ω with the angle |ω|Δt. | M&C §3.1.1, p. 68, Eq. (3.2) |
| small.4 | A(t + Δt) = A_tiny A(t), with the newest turn on the left. | M&C §3.1.1, p. 68, Eqs. (3.1)–(3.2) |
| small.5 | A_tiny ≈ I − [ω×]Δt. | M&C §2.10, p. 59, Eq. (2.180); §3.1.1, p. 68, Eq. (3.2) |
| small.6 | dA/dt = −[ω×] A. | M&C §3.1.1, p. 68, Eqs. (3.1)–(3.3) |
| small.8 | The derivation holds for any motion, because only the limit of a short time is used. | M&C §3.1.1, p. 69 |
| quat.2 | q_tiny ≈ (½ ω Δt, 1). | M&C §2.10, p. 59, Eq. (2.184); §3.2.1, p. 71, Eq. (3.17) |
| quat.4 | q(t + Δt) ≈ q_tiny ⊗ q(t). | M&C §3.2.1, p. 71, Eq. (3.17) |
| quat.5 | dq/dt = ½ [ω; 0] ⊗ q. | M&C §3.2.1, p. 71, Eq. (3.18) |
| quat.7 | The quaternion equation has no singular point. The angle rates of L2 have one. | M&C §3.2.1, p. 71, Eq. (3.18); §3.2.5, p. 75 |
| quat.8 | The same equation as a 4×3 matrix of q times ω. The matrix and the rate of q4 are NOT shown (exercise, derivation D6). | M&C §3.2.1, p. 71, Eq. (3.20) |
| circle.2 | For a turn about a fixed axis, q moves on a circle at half of the angle, and dq/dt is tangent to it. | M&C §2.9.3, p. 45, Eq. (2.124); §3.2.1, p. 71, Eq. (3.18) |
| circle.4 | q · dq/dt = 0, so the norm stays constant. | M&C §3.2.1, p. 71, Eq. (3.19) |
| exact.2 | For a constant rate: the step is the quaternion with the axis ω/|ω| and the angle |ω|Δt. | M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61) |
| exact.5 | The exact step is a unit quaternion, so the product keeps the norm. | Solà 2017, §4.6.2, p. 52 |
| exact.7 | No turn is the identity quaternion. | M&C §2.7, p. 39, Eq. (2.90) |
| exact.8 | The filter of the book propagates with this step, with the rate taken as constant over it. | M&C §6.2.2, p. 251, Eq. (6.60) |
| vary.2 | The Euler method: one rate, at the start of the step. | Vallado §8.5, p. 528, Eq. (8-5) |
| vary.4 | The Runge-Kutta method, by Runge and Kutta, around 1900. | Vallado §8.5, pp. 528–529, Eq. (8-6) |
| vary.5 | Four evaluations, the two in the middle count double. | Vallado §8.5, p. 529, Eq. (8-6) |
| vary.7 | Fourth order: the global error goes with the fourth power of the step, so half the step gives about 1/16. The measured slopes of the notebook are NOT shown. | Vallado §8.5, p. 529 |
| norm.4 | Normalize the quaternion after the step (Solà). The filter of the book normalizes after the measurement update (Table 6.1). | Solà 2017, §4.6.2, p. 52; M&C §6.2.2, Table 6.1, p. 250 |
| coning.3 | Rotations do not commute. | M&C §2.1, p. 18; §2.7, p. 38 |
| coning.4 | Two oscillations with a phase shift of a quarter period move the third axis on a cone. | Blaha & Gilmore 1973, §4.3.5.c, p. 4-20 |
| coning.7 | Tests of the Draper Laboratory for NASA: strapdown gyros on a test table that oscillates about two axes, quaternion updates 100 times per second, a coning correction, and what the remaining error depends on. | Blaha & Gilmore 1973, §3.2.3, p. 3-11; §5.2.2.a, pp. 5-15 and 5-21 |
| recap.2 | Repeats small.4, quat.5 and circle.4. | M&C §3.1.1, p. 68; §3.2.1, p. 71 |
| recap.3 | Repeats exact.2 and vary.5. | M&C §6.2.2, p. 251; Vallado §8.5, p. 529 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| rate.4–5 | ω = (0.3, 0, 0.4) rad/s, length 0.5 rad/s ≈ 29°/s, axis (0.6, 0, 0.8) | arithmetic |
| small.2, exact.3 | 0.1 s: 0.05 rad ≈ 3°, step quaternion (0.0150, 0, 0.0200, 0.9997) | Eqs. (6.60)–(6.61) |
| quat.3 | short form and exact step agree to the fifth digit in the vector part | the same |
| exact.4 | 60 s: 30 rad = 4.8 turns | arithmetic |
| vary.3–6 | dx/dt = x, one step of 1 s: Euler 2, Runge-Kutta 1 + 1.71 = 2.71, true 2.72. Speeds 1, 1.5, 1.75, 2.75 | Vallado Eqs. (8-5) and (8-6) |
| norm.2–3 | Runge-Kutta without normalizing, ω = (0.3 cos 2t, 0.3 sin 2t, 0.1) rad/s, steps of 0.5 s, 60 s: norm 1.0007, vectors stretched by 1.0013 | numerical experiment |
| coning.1–2 | the arm turns by −90°, 90°, 90° about axes that are always at right angles to the arm. The thumb has turned by 90° | rotation matrices |
| coning.5–6 | ω = 0.5 (cos 2t, sin 2t, 0) rad/s, four cycles: 44°, axis close to b3 | numerical experiment |
