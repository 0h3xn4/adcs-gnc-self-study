# m02.L2 Euler's equations and spin stability: claims table (v7)

Lecture: `L2_euler_equations.py`, script: `L2_euler_equations.script.md` (105 passages, 67 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Mardešić et al. 2020** = P. Mardešić, L. Van Damme, G. J. Gutierrez Guillen, D. Sugny, *Geometric Origin of the Tennis Racket Effect*, Phys. Rev. Lett. 125, 064301 (2020), arXiv:2003.13539v2 with supplement. Pages are the PDF pages of the arXiv file.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | 1985: the cosmonaut Dzhanibekov and a spinning wing nut in zero gravity. | Mardešić et al. 2020, p. 1 |
| open.2 | After many turns it flips suddenly. | Mardešić et al. 2020, p. 1 |
| open.3 | A racket or book, thrown so that it turns about its intermediate axis, makes an extra half turn. | Mardešić et al. 2020, pp. 1 and 9 |
| torque.1 | Force changes momentum. Without a force it is constant. | M&C Ch. 3, p. 67 |
| torque.2 | The torque is the rate of change of H in an inertial frame. Without a torque from outside, H is constant. | M&C §3.3.1, pp. 78–79, Eqs. (3.53) and (3.58) |
| torque.4 | Internal forces cancel in pairs and give no net torque. | M&C §3.3.1, p. 78, Eq. (3.53) |
| torque.5 | dH/dt = τ about the center of mass holds even if the center of mass accelerates. | M&C §3.3.1, p. 79 |
| torque.6 | It holds only in a frame that does not rotate. | M&C §3.3.1, p. 79 |
| torque.8 | The inertia is constant in the body frame, so it is used there. | M&C §3.3.2, p. 80 |
| torque.9 | Repeats torque.6 and torque.8. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 80 |
| observers.2 | The rate of change of an arrow depends on the frame of the observer. | M&C §3.1.3, p. 70, Eq. (3.14) |
| observers.6 | Transport theorem: change seen in N = change seen in B + ω × arrow. | M&C §3.1.3, p. 70, Eq. (3.14) |
| observers.8 | It holds for any vector. | M&C §3.1.3, p. 70 |
| observers.9 | Repeats observers.6. | M&C §3.1.3, p. 70, Eq. (3.14) |
| euler.1 | τ = (dH/dt) in B + ω × H. | M&C §3.3.2, p. 84, Eq. (3.80) |
| euler.2 | H = I ω with a constant I in the body, so (dH/dt) in B = I dω/dt. | M&C §3.3.2, p. 81, Eq. (3.66); p. 84, Eq. (3.81) |
| euler.3 | Euler's equations: I dω/dt = −ω × I ω + τ. | M&C §3.3.2, p. 84, Eqs. (3.80) and (3.81) |
| euler.6 | H is constant in the inertial frame, but its body components change. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, pp. 83–84 |
| euler.11 | Question about a constant rate without torque. | M&C §3.3.3.1, p. 85 |
| euler.12 | H and ω are parallel only for a turn about a principal axis. Only there the free rate is constant. | M&C §3.3.2, p. 83; §3.3.3.1, p. 85 |
| euler.13 | Repeats euler.3 and euler.12. | M&C §3.3.2, p. 84, Eqs. (3.80) and (3.81) |
| code.2 | Euler's equations are easier in principal axes, but this frame is not needed with a computer. | M&C §3.3.2, p. 84 |
| code.3 | With a full matrix the three equations are coupled. | M&C §3.3.2, p. 84, Eq. (3.81) |
| code.6 | Without a torque from outside, the length of H and the rotational energy are constant. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.77) |
| code.9 | H in the inertial frame is constant as a vector. Why a wrong sign keeps the two numbers of code.6 is asked, NOT answered (question of the lesson). | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.79b) |
| wheels.2 | Torques between body and wheels are internal. H of body and wheels together is conserved. | M&C §3.3.1, p. 78, Eq. (3.53); §3.3.7, p. 111 |
| wheels.3 | H = I ω + h, with I of the whole spacecraft with wheels that do not spin, h relative to the body. | M&C Problem 3.8, p. 120 |
| wheels.5 | The same steps with H = I ω + h. | M&C Problem 3.8, p. 120 |
| wheels.6 | The part −dh/dt. | M&C Problem 3.8, p. 120 |
| wheels.7 | The part −ω × h. The component form is NOT shown (derivation D4). | M&C Problem 3.8, p. 120 |
| wheels.10 | The main text of the book puts the full spin-axis momentum of the wheel into the wheel part (h includes the part from the body rate). | M&C Problem 3.8, p. 120; §3.3.5.1, pp. 100–102, Eqs. (3.139) to (3.147) |
| wheels.11 | Hubble compares the momentum of body and wheels, from gyros and wheel speed sensors. | M&C §3.3.7, pp. 111–112, Eq. (3.173) |
| wheels.12 | The test is there to find gyro failures. It started a safe mode three times in late 2002 and early 2003. | M&C §3.3.7, p. 112 |
| wheels.13 | Repeats wheels.3, wheels.6 and wheels.7. | M&C Problem 3.8, p. 120 |
| sphere.2 | The length of H is constant, so H moves on a sphere in the body frame. | M&C §3.3.3.1, p. 85 |
| sphere.3 | 2T = Σ I_k ω_k² = Σ H_k²/I_k. | M&C §3.3.2, p. 83, Eq. (3.75); §3.3.3.1, p. 86, Eq. (3.85) |
| sphere.4 | Constant energy is an ellipsoid in the space of H, with semi-axes √(2 T I_k). | M&C §3.3.3.1, p. 86, Eq. (3.85) |
| sphere.5 | H moves along the curve where sphere and ellipsoid meet. | M&C §3.3.3.1, p. 87 |
| sphere.6 | The curves form loops around the axes of the smallest and of the largest moment. | M&C §3.3.3.1, pp. 86–87 and Fig. 3.2 |
| sphere.7 | Around the intermediate axis there are no loops, the curves look like hyperbolas (a saddle). | M&C §3.3.3.1, p. 87 |
| sphere.8 | The separatrices divide the two families. | M&C §3.3.3.1, p. 87, Eq. (3.89) |
| sphere.9 | The path of ω on its ellipsoid is the polhode. | M&C §3.3.3.3, p. 89 |
| sphere.10 | H²/(2T) lies between the smallest and the largest moment. What it is compared with is NOT said (question of the lesson). | M&C §3.3.3.1, p. 87, Eq. (3.86) |
| sphere.11 | Repeats sphere.5 to sphere.7. | M&C §3.3.3.1, pp. 85–87 |
| stable.2 | Stable and unstable equilibrium. | M&C §3.3.3.1, pp. 85–86 |
| stable.3 | Near the axes of the smallest and of the largest moment, H stays close to the axis. | M&C §3.3.3.1, pp. 86–87 |
| stable.4 | Near the intermediate axis, H moves away to the opposite side and comes back. | M&C §3.3.3.1, p. 87 |
| stable.6 | This is the flip of the wing nut. | Mardešić et al. 2020, p. 1 |
| stable.9 | The error grows exponentially near the intermediate axis. | M&C §3.3.3.1, p. 86 |
| stable.10 | The free motion of a body with three moments is periodic (Jacobi elliptic functions). | M&C §3.3.4.2, pp. 95–96, Eq. (3.126) |
| stable.11 | For a flat object the intermediate axis lies in its plane, across the longest side. | Mardešić et al. 2020, p. 9 |
| stable.12 | Linear form near an axis: second derivative of the error = constant × error. The constant and its sign are NOT shown (derivation D3). | M&C §3.3.3.1, p. 86 |
| stable.13 | Repeats stable.3 and stable.4. | M&C §3.3.3.1, pp. 85–87 |
| energy.1 | Explorer 1 was meant to spin about its minor axis. | M&C §3.3.3.2, p. 88 |
| energy.2 | Flexible parts and fuel slosh lose energy. | M&C §3.3.5, p. 99; §3.3.5.2, p. 102; §3.3.3.2, p. 88 |
| energy.4 | Internal forces do not change H. | M&C §3.3.1, p. 78, Eq. (3.53) |
| energy.5 | For a clean spin T = H²/(2 I): largest for the minor axis, smallest for the major axis. | M&C §3.3.3.1, pp. 86–87, Eqs. (3.85) and (3.86) |
| energy.6 | With energy loss a spin about the minor axis moves away from it. | M&C §3.3.3.2, p. 88 |
| energy.7 | It crosses the separatrix and ends in a spin about the major axis. | M&C §3.3.3.2, p. 88 |
| energy.8 | The flat spin of Explorer 1 is attributed to its flexible antennas. | M&C §3.3.3.2, p. 88 |
| energy.10 | Question about the shape of a spinner. | M&C §3.3.3.2, p. 88 |
| energy.11 | A spin about the major axis is stable with energy loss. Dampers are put on board on purpose. | M&C §3.3.3.2, p. 88 |
| energy.12 | The body can end up with either sign of the spin about the major axis. Which one depends on the moment when it crosses the separatrix. | M&C §3.3.3.2, p. 88 |
| energy.13 | Repeats energy.6, energy.7 and energy.11. | M&C §3.3.3.2, p. 88 |
| recap.2 | Repeats torque.2, observers.6 and euler.3. | M&C §3.3.1, p. 79, Eq. (3.58); §3.1.3, p. 70, Eq. (3.14); §3.3.2, p. 84, Eq. (3.81) |
| recap.3 | Repeats wheels.3, wheels.6, wheels.7, code.3 and code.9. | M&C Problem 3.8, p. 120 |
| recap.4 | Repeats sphere.5 to sphere.7 and energy.13. | M&C §3.3.3.1, pp. 85–87; §3.3.3.2, p. 88 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| torque.3 | 0.1 N m × 10 s = 1 N m s | arithmetic |
| torque.8 | the spacecraft of lesson 1 turned about axis 1: its matrix in N, live | R I Rᵀ |
| observers.4–5 | 0.5 rad/s × 1 m = 0.5 m/s | arithmetic |
| euler.7–10 | moments 1, 2, 3 and ω = (0.3, 0, 0.4) rad/s: H = (0.3, 0, 1.2), ω × H = (0, −0.24, 0), dω/dt = (0, 0.12, 0) rad/s², 6.9°/s after 1 s | Eq. (3.81) |
| code.4 | I23 = 0.6: dω3/dt = −0.051 when solved, −0.024 when divided by the diagonal | linear equations |
| code.6–10 | start (0.3, 0.2, 0.4) rad/s, 20 s: ‖H‖ = 1.30 and T = 0.325 for both signs. H in N: (0.3, 0.4, 1.2), and (1.06, −0.51, 0.55) with the wrong sign | Runge-Kutta, step 0.02 s |
| wheels.4 | −0.6 / 3 = −0.2 rad/s = 11.5°/s | arithmetic |
| wheels.9 | −(0.1, 0, 0) × (0, 0, 0.6) = (0, 0.06, 0) N m | arithmetic |
| wheels.11–12 | the curves are a sketch, not flight data (marked on screen) | none |
| sphere.5, sphere.9 | example curve: moments 1, 2, 3, ‖H‖ = 1, 2T = 0.72 | Eqs. (3.85), (3.86) |
| stable.7, stable.10 | moments 1, 2, 3, 1 rad/s, 0.01 rad/s on the two other axes: flips at 10.9, 30.5 and 50.0 s about axis 2. About axes 1 and 3 the axis stays within 2.3° and 0.5° of H | Runge-Kutta |
| stable.9 | first flip with an error of 1 %, 0.1 % and 0.01 %: 10.9, 14.9 and 18.9 s | the same |
| energy.5 | H = 1: 0.50, 0.25, 0.17 | T = H²/(2 I) |
| energy.6–7 | the path is an illustration: dH/dt = H × ω + 0.08 H × (H × ω), which keeps ‖H‖ and lowers T | numerical experiment |
| energy.9 | I × 3: ω / 3, T / 3 | arithmetic |

## Notation

The book writes J for the inertia, L for the torque and E_k for the kinetic energy. The course writes I, **τ** and T. With wheels, the course and this lecture follow Problem 3.8 of the book (p. 120), not its main text (Eqs. 3.139 to 3.147): the two split H in different ways.
