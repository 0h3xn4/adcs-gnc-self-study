# m01.L2 Euler angles and gimbal lock: claims table (v7)

Lecture: `L2_euler_angles.py`, script: `L2_euler_angles.script.md` (69 passages, 29 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**NASA TN D-8227** = M. D. Holley and others, *Apollo Experience Report: Guidance and Control Systems, Primary
Guidance, Navigation, and Control System Development*, May 1976 (public).
Pages are printed page numbers. M&C writes `D` for a direction cosine matrix in §2.4 and `A` from §2.8 on.
The lecture uses `A` everywhere, with N for the reference frame and B for the body frame.

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Apollo's inertial platform hung in three gimbals. | NASA TN D-8227, p. 5 |
| open.2 | Three gimbals can lock, a four-gimbal platform cannot. Three were chosen for complexity, weight and cost. The danger was handled with procedures and a warning. | NASA TN D-8227, p. 5 |
| open.6 | Recap of L1: simple rotations, first turn on the right. | M&C §2.4, pp. 26–27; §2.9.6, p. 55 |
| three.2 | Yaw, pitch and roll: index 3, 2, 1. The words come from ships, then aircraft and spacecraft. | M&C §2.9.6, p. 55 |
| three.3 | Roll axis near the direction of motion, yaw axis near the direction of gravity, pitch axis = the remaining one. | M&C §2.9.6, p. 55 |
| three.4 | Euler angles: three successive turns, each from the frame just reached. | M&C §2.9.6, p. 52, Eq. (2.152) |
| three.5 | The 3-2-1 sequence. | M&C §2.9.6, p. 55 |
| three.7 | A_BN = R1(roll) R2(pitch) R3(yaw). The multiplied-out matrix is NOT shown (derivation D2). | M&C §2.9.6, p. 55, Eq. (2.164) |
| names.3 | Twelve sequences. The second axis differs from the first, the third from the second. | M&C §2.9.6, p. 54 |
| names.4 | Six symmetric and six asymmetric sets. 3-1-3 is often used for spinning spacecraft, and it turns orbit coordinates into inertial ones. | M&C §2.9.6, pp. 54–55; Vallado §2.6, p. 119 |
| names.5 | The book names angles by their place in the sequence, so its φ is our yaw ψ. Many authors use φ roll, θ pitch, ψ yaw. | M&C §2.9.6, p. 55 |
| backwards.2 | First row and third column of the product are short. The entries are NOT named (D2, drills). | M&C §2.9.6, p. 55, Eq. (2.164) |
| backwards.3 | Pitch from one entry with an inverse sine, yaw and roll from two entries each with atan2. The entries are NOT named. | M&C §2.9.6, p. 57, Eqs. (2.171)–(2.172) |
| backwards.7 | atan2(y, x) gives the angle of the point (x, y). | M&C §2.9.6, p. 56 |
| backwards.10 | Pitch as principal value lies between −90° and +90°. | M&C §2.9.6, p. 57 |
| rates.1 | Spacecraft gyros are almost always fixed to the body and give the rate in body components. | M&C §4.7, p. 140; §3.2.6, p. 77 |
| rates.4 | The body rate is the sum of three rates, each along its own axis. | M&C §3.2.5, p. 74, Eq. (3.34) |
| rates.5 | Each rate goes through the turns that come after it. | M&C §3.2.5, pp. 74–75, Eqs. (3.34) and (3.43) |
| rates.8 | ω = M · angle speeds, so the angle speeds need the inverse of M. The inverse is NOT shown (derivation D3). | M&C §3.2.5, p. 74, Eqs. (3.35) and (3.38) |
| lock.4 | At ±90° pitch the first and third axes are collinear, and only a sum or difference of yaw and roll is determined. Which one is NOT said (notebook question). | M&C §2.9.6, pp. 57–58, Eq. (2.173) |
| lock.6 | |det M| = |cos θ| for 3-2-1 (θ0 = −90° in the book). | M&C §3.2.5, p. 74, Eqs. (3.36)–(3.37) |
| lock.9 | Near 90° the yaw speed grows without limit for a constant body rate. | M&C §3.2.5, p. 75 |
| lock.12 | With body-fixed gyros only the description breaks down. On a gimbaled platform the angles are real, and infinite speeds are impossible. | M&C §3.2.5, p. 75; NASA TN D-8227, p. 5 |
| escape.2 | All twelve sequences lock. The angles for symmetric sequences are NOT named (drill). | M&C §2.9.6, pp. 56–57 |
| escape.3 | No three-component description of all attitudes without singular points. | M&C §2.9.2, p. 45 |
| escape.4 | The quaternion is the parameterization of choice for estimation and control, because it avoids singularities. | M&C §7.6, p. 313 |
| escape.5 | 3-2-1 is often used for Earth-pointing spacecraft (p. 55). Small angles give useful approximations (p. 56). | M&C §2.9.6, p. 55; p. 56 |
| recap.2 | Recap of chapters 1 to 3. | M&C §2.9.6, pp. 55–57 |
| recap.3 | Recap of chapters 4 and 5. | M&C §2.9.6, pp. 57–58; §3.2.5, pp. 74–75 |

## Computed numbers

- Worked example: yaw 40° gives (0.97, 0.23, 0.90), pitch 30° gives (0.39, 0.23, 1.27), roll 20° gives
  (0.39, 0.65, 1.11).
- The same three angles with roll first put the nose elsewhere.
- atan2: yaw 150° has sine 0.50 and cosine −0.87, the divided form returns −30°. For −0.50 and −0.87 it returns
  +30°, atan2 returns −150°.
- Pure yaw speed of 1 °/s at 30° pitch and 20° roll: gyros show (−0.50, 0.30, 0.81) °/s, length 1.
- Rate plot: constant body rate (0.3, 0.4, 0.5) °/s, roll 20°. Yaw speed 1.2 °/s at 60°, 3.5 °/s at 80°,
  about 35 °/s at 89°.
- Fly-by scene: constant turn of the true attitude, angles read back from the matrix at every frame.
- Globe picture: longitude speed = ground speed / (radius of the circle of latitude). It is an analogy and
  marked as one in the narration.

The lecture file asserts these numbers when it is loaded. An independent script checks them again, see
`L2_euler_angles.verification.md`.
