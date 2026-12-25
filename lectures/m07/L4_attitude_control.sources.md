# m07.L4 Attitude control: claims table (v7)

Lecture: `L4_attitude_control.py`, script: `L4_attitude_control.script.md` (107 passages, 31 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
*
*
S
u
 
&
 
Z
h
a
n
g
*
*
 
=
 
H
.
 
S
u
,
 
D
.
 
Z
h
a
n
g
,
 
"
A
t
t
i
t
u
d
e
 
C
o
n
t
r
o
l
 
o
f
 
R
i
g
i
d
 
B
o
d
i
e
s
:
 
A
 
S
u
r
v
e
y
 
o
f
 
R
e
p
r
e
s
e
n
t
a
t
i
o
n
s
,
 
T
o
p
o
l
o
g
i
c
a
l
 
O
b
s
t
r
u
c
t
i
o
n
s
,
 
a
n
d
 
S
t
a
b
i
l
i
z
a
t
i
o
n
 
T
e
c
h
n
i
q
u
e
s
"
,
 
a
r
X
i
v
:
2
2
0
6
.
1
5
0
7
7
.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.5 | Regulation: bring the attitude to a fixed location and the angular velocity to zero. The Hubble Space Telescope is an inertially pointing spacecraft. | M&C §7.2, p. 289; §7.3, p. 294 |
| error.3 | δq = q ⊗ q_c⁻¹. The lecture writes q_ref for q_c. | M&C §7.2, p. 289, Eq. (7.2) |
| error.4 | q(e, φ) = [e sin(φ/2); cos(φ/2)], here for the error rotation (as in Problem 7.1, p. 337). | M&C §2.9.3, p. 45, Eq. (2.124) |
| error.6 | As error.4: sin 45° = 0.71, sin 90° = 1. | M&C §2.9.3, p. 45, Eq. (2.124) |
| error.7 | As error.4: cos 0 = 1, cos 90° = 0. | M&C §2.9.3, p. 45, Eq. (2.124) |
| spring.6 | L = −k_p δq_{1:3} − k_d ω. The lecture writes τ for L. | M&C §7.2, p. 290, Eq. (7.7) |
| spring.7 | k_p and k_d are positive gains. | M&C §7.2, p. 290, Eq. (7.7) |
| half.2 | δq ≈ [δϑ/2; 1] for small errors. | M&C §6.2.1.1, p. 241, Eq. (6.16) |
| half.4 | The design of a single axis as a second order system. Only the section is named, because its pages print the relations of derivation D6. | M&C §12.2.1.1 |
| energy.5 | The candidate Lyapunov function (kinetic part and error part) is zero only at the equilibrium. | M&C §7.2, p. 290, Eq. (7.9) |
| energy.6 | The derivative of V is never positive, and only the k_d part is left. | M&C §7.2, p. 290, Eq. (7.11) |
| energy.7 | LaSalle: the system cannot remain where ω = 0 and δq_{1:3} ≠ 0. | M&C §7.2, pp. 290–291 |
| energy.9 | J = diag(10000, 9000, 12000) kg m², initial quaternion with q4 = 0.1531 (162°), 0.53, 0.53, 0.053 deg/s. The three minutes are computed. | M&C §7.2, Example 7.1, p. 292 |
| swing.6 | q and −q give the same attitude matrix, 720° is the identity again. | M&C §2.9.3, p. 47 |
| swing.7 | A stable equilibrium at +I_q and an unstable one at −I_q (written there for the kinematics). | M&C §7.6, p. 313 |
| swing.9 | The law doesn't guarantee the shortest path, although it reorients from every attitude. | M&C §7.2, p. 291 |
| short.2 | L = −k_p sign(δq4) δq_{1:3} − k_d ω. | M&C §7.2, p. 291, Eq. (7.12) |
| short.6 | The signum function is not robust when noise is present: noise-induced chattering (Fig. 7.14a). | M&C §7.6, pp. 313–314 |
| short.8 | For an arbitrarily small noise signal, starting close to 180°, the law keeps the state near the discontinuity for all time (result of Ref. [29] there). | M&C §7.6, p. 314 |
| short.12 | No continuous feedback law makes an equilibrium on SO(3) globally asymptotically stable. | Su & Zhang (arXiv:2206.15077) §I, p. 2 |
| memory.4 | h ∈ {−1, 1}, the law uses h in place of sign(δq4). | M&C §7.6, p. 315, Eq. (7.66) |
| memory.5 | h stays while h δq4 ≥ −δ and is set to sign(δq4) at the edge of the band. | M&C §7.6, p. 315, Eq. (7.66) |
| memory.7 | Start at 180° with a 1σ measurement error of about 6.5° per axis, "not realistic for any spacecraft attitude sensor". The chattering causes a lag. The curves are our own run. | M&C §7.6, Example 7.7, pp. 315–316 |
| memory.9 | δ trades robustness to noise against hysteresis-induced inefficiency. δ ≥ 1 gives the full unwinding effect. | M&C §7.6, p. 315 |
| gyro.2 | J dω/dt = −[ω×]Jω + L. | M&C §7.2, p. 289, Eq. (7.1) |
| gyro.4 | In the derivative of V, the gyroscopic term drops out, because ωᵀ[ω×] = 0. | M&C §7.2, p. 290, Eqs. (7.10)–(7.11) |
| gyro.8 | Both problems add [ω×]Jω to the law. There, both gains are multiplied by J. | M&C Problems 7.1–7.2, pp. 337–338 |
| gyro.10 | Most controllers are model based: they require knowledge of the inertia matrix. | M&C §7.3, p. 294 |
| limits.2 | Difficulties of large slews: nonlinear equations, control rate and saturation constraints and limits. | M&C §7.1, p. 287 |
| limits.8 | The proof substitutes the full law (7.7) into Euler's equation. There is no limit in it. | M&C §7.2, pp. 290–291 |
| limits.9 | Open-loop schemes with a maneuver determined before. The other two options and the advice to simulate come from the lesson. | M&C §7.1, pp. 287–288 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| error.5, half.3 | sin 5° = 0.087, 10° = 0.175 rad | closed form |
| energy.8, limits.1 | J = diag(10, 12, 8) kg m², 150° about (1, −2, 0.5): below 1° after 20 s, first torque 1.93 N m (39 times 0.05 N m) | simulation. The gains are not shown |
| energy.9 | Example 7.1 with the values of the book: below 1° after 188 s. The curve of δq₁ dips to −0.14, as in Fig. 7.1 | simulation |
| swing.8, short.3 | one axis from 300°: back to 0° without the sign, on to 360° with it | simulation |
| short.7, memory.6 | δq4 from 179° to 181° in 20 s, 10 Hz, noise 0.01: 94 flips of the sign, none with the band 0.05 | seed 7 |
| memory.7 | Example 7.7 with 10 measurements per second: the sign flips 25 times, 90° is passed after 8.0 s, and after 5.2 s with the memory (δ = 0.4). The book shows about 5 s of chattering | seed 2 |
| memory.10 | 2 asin(0.05) = 5.7°, so 185.7° and 174.3° | closed form |
| gyro.7 | rate about (1, 1, 1): 0.0005 N m at 1 deg/s and 0.05 N m at 10 deg/s | closed form |
| gyro.9 | J = diag(10, 12, 3), gains times J as in Problem 7.2: 6.7° off the axis of the turn, and less than 0.01° with the extra term | simulation |
| limits.3 | (3, 1) cut at 1.25 per axis: from 18.4° to 38.7° | closed form |
| limits.6 | same as energy.8 with at most 0.05 N m: at the target after 36 s, 59° too far, below 1° after 106 s | simulation |

## Pictures

Sketches without data: door, bowl with the marble, lake, bicycle, drone, thermostat curve. The swing: the ropes are drawn as two lines with a twist that grows evenly from the bar to the seat. In p_short_10 to p_short_12 the arrows show the push for one axis, first with a constant size, then as a sine.

## The circle argument (short.10, short.11)

One axis, push as a function of the attitude. Close to the target the push has opposite signs on the two sides. Along the other side of the circle it must change its sign. If it is continuous, it is zero somewhere (intermediate value theorem). For all axes the lecture cites the general result (short.12).

## Not shown on purpose

The natural frequency, the damping ratio and the gains of the loop for small errors (D6 and drills). The derivative of the energy function (exercise of the lesson). The torque for a given quaternion, the update of h for given numbers, the gyroscopic term and the limited torque as vectors (drills). The gains of our simulations. Whether cutting per axis changes the path of the turn (question of the lesson): the lecture only shows the direction of one torque.
