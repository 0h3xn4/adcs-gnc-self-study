# m02.L4 Numerics and the gravity-gradient torque: claims table (v7)

Lecture: `L4_numerics.py`, script: `L4_numerics.script.md` (86 passages, 43 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = *Fundamentals of Astrodynamics and Applications*, 4th edition, 2013.
**Fehlberg 1969** = E. Fehlberg, NASA TR R-315 (NTRS 19690021375).
**Doehring et al. 2024** = D. Doehring et al., *Fourth-Order Paired-Explicit Runge-Kutta Methods*, arXiv:2408.05470.
**eoPortal** = Transit, https://eoportal.org/satellite-missions/transit.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Landsat 4 and 6 were propagated with fixed steps of one and of three minutes. | Vallado §8.5.1, p. 536 |
| open.2 | The error was about 47 m with one minute and more than 900 m with three minutes. | Vallado §8.5.1, p. 536 |
| open.5 | Transit-5A-3 (June 1963) was the first satellite with a working gravity-gradient stabilization. See the note below the table. | eoPortal, Transit (TRAAC, Transit-5A-3) |
| state.3 | The rate changes the attitude, the attitude can change the torque, the torque changes the rate. | M&C §3.3.2, p. 84, Eqs. (3.79d) and (3.81); §3.3.6.1, p. 104, Eq. (3.155) |
| state.4 | The rate equation and the attitude equation together describe the motion of a rigid body completely. | M&C §3.3.2, p. 84 |
| state.5 | The two equations, for the quaternion and for the rate. | M&C §3.3.2, p. 84, Eqs. (3.79d) and (3.81) |
| state.8 | Repeats state.4. | M&C §3.3.2, p. 84 |
| stages.1 | The Runge-Kutta method of order four: one slope at the start, two in the middle, one at the end, and their weighted average. | Vallado §8.5, p. 529, Eq. (8-6) |
| stages.2 | Each stage has its own trial state. | Vallado §8.5, p. 529, Eq. (8-6) |
| stages.4 | Each stage has its own time and state, so the torque belongs to that time and state. | Vallado §8.5, p. 529, Eq. (8-6) |
| stages.5 | The gravity torque depends on the direction to the Earth and so on the position in the orbit. | M&C §3.3.6.1, p. 104, Eq. (3.155) |
| stages.7 | Repeats stages.4. | Vallado §8.5, p. 529, Eq. (8-6) |
| step.2 | The step depends on the component that changes most quickly. | Vallado §8.5.1, p. 536 |
| step.3 | The same rule for a spacecraft. | Vallado §8.5.1, p. 536 |
| step.4 | Order four: half the step gives about 1/16 of the error. | Vallado §8.5, p. 529 |
| step.5 | Question about the same rule. The exact factor is NOT shown (drill). | Vallado §8.5, p. 529 |
| step.8 | Repeats step.2 and step.4. | Vallado §8.5, p. 529; §8.5.1, p. 536 |
| stable.6 | A one-step method multiplies the solution of a linear test equation by a factor. It is stable while the size of this factor is not above one. The polynomial and the border are NOT shown (derivation D8). | Doehring et al. 2024, §2.2, p. 4, Eq. (2.7) |
| stable.9 | Repeats stable.6. | Doehring et al. 2024, §2.2, p. 4, Eq. (2.7) |
| double.2 | Step doubling (Richardson's method): repeat the computation with a different step and compare. | Fehlberg 1969, p. 16 |
| double.6 | Embedded methods compute two results of different order in every step and adapt the step (Runge-Kutta-Fehlberg). | Vallado §8.5, pp. 530–531 |
| double.7 | Choice of a fixed step. | Vallado §8.5.1, p. 536 |
| double.8 | Repeats double.2. The factor between difference and error is NOT shown (exercise). | Fehlberg 1969, p. 16 |
| health.1 | Without a torque, H in the inertial frame and the rotational energy are constant. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.77) |
| health.2 | H in the inertial frame from H in the body with the attitude matrix. | M&C §3.3.2, p. 83, Eq. (3.79b) |
| health.4 | Question about step.4. | Vallado §8.5, p. 529 |
| health.10 | Repeats health.1 and step.4. | M&C §3.3.1, p. 79, Eq. (3.58); Vallado §8.5, p. 529 |
| gravity.2 | Gravity gets weaker with distance, so the near side is pulled more strongly. | M&C §3.3.6.1, pp. 103–104, Eq. (3.153) |
| gravity.6 | The torque turns the axis of the smallest moment towards the Earth. | M&C §3.3.6.1, pp. 103–105 |
| gravity.7 | The torque 3 μ/R³ n × (I n). The component form is NOT shown (derivation D7). | M&C §3.3.6.1, p. 104, Eq. (3.155) |
| gravity.8 | μ, the distance R from the center of the Earth, and the unit vector to nadir in body axes. | M&C §3.3.6.1, p. 104, Eq. (3.155); Vallado §1.3.5, p. 31 |
| gravity.10 | Repeats gravity.2 and gravity.7. | M&C §3.3.6.1, pp. 103–104, Eq. (3.155) |
| rest.2 | The radius of the Earth and μ. | Vallado §1.3.5, p. 31 |
| rest.5 | The swing about the axis perpendicular to the orbit plane, and its frequency. | M&C §3.3.8, p. 115, Eqs. (3.183) and (3.184) |
| rest.7 | The torque is zero for every principal axis along the line to the Earth. Gravity turns the axis with the smallest moment there. | M&C §3.3.6.1, p. 105 |
| rest.8 | Booms with a tip mass. The boom must be unfolded at the right moment, or the satellite can end upside down. | M&C §3.3.6.1, p. 105; Ch. 1, p. 8 |
| rest.9 | Question about the direction of the torque. | M&C §3.3.6.1, p. 104 |
| rest.10 | The torque is perpendicular to the line to the Earth. For the turn about this line something else is needed, for example a wheel. | M&C §3.3.6.1, pp. 104–105 |
| rest.12 | Repeats rest.7 and rest.10. | M&C §3.3.6.1, pp. 104–105 |
| recap.1 | Repeats open.1 and open.2. | Vallado §8.5.1, p. 536 |
| recap.2 | Repeats state.4 and stages.4. | M&C §3.3.2, p. 84; Vallado §8.5, p. 529 |
| recap.3 | Repeats step.4 and health.1. | Vallado §8.5, p. 529; M&C §3.3.1, p. 79, Eq. (3.58) |
| recap.4 | Repeats gravity.2 and rest.7. | M&C §3.3.6.1, pp. 103–105 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| state.6–7 | moments 10, 15, 20, q = (0, 0, 0, 1), ω = (0.4, 0.05, −0.3) rad/s: change (0.2, 0.025, −0.15, 0, 0.0075, −0.08, −0.005) | Eqs. (3.79d), (3.81) |
| stages.1–7 | the picture is one step of 1.5 for dy/dt = 1.2 − 0.8 y | Eq. (8-6) |
| stages.5 | speed at 500 km: 7.6 km/s (spoken: about seven and a half) | √(μ/R) |
| step.6 | 2⁴ = 16, 4⁴ = 256, 8⁴ = 4096 | arithmetic |
| stable.2, stable.4 | circle with 1 rad/s: radius 0.69 after 60 steps of 1 s, 0.99 after 120 steps of 0.5 s | Runge-Kutta |
| stable.6 | steps of 3 s: radius 3.4 after 3 steps, 60 after 10 steps | Runge-Kutta |
| health.3–5 | largest drift in 120 s: 4.8, 0.30, 0.019 parts in a million with steps of 0.4, 0.2, 0.1 s. Ratios 15.9 and 16.0 | Runge-Kutta, q normalized after every step |
| health.7 | the same with a constant torque of 0.5 × 10⁻⁶ N m about axis 3: 6.1, 4.4, 4.3 | the same |
| gravity.3 | 2 μ/R³ × 5 kg × 5 m = 61 × 10⁻⁶ N, the weight of 6 mg | first-order difference of the pull |
| rest.2–3 | R = 6878 km, 3 μ/R³ = 3.7 × 10⁻⁶ 1/s², n = (−0.34, 0, 0.94), torque (0, −118, 0) × 10⁻⁶ N m | Eq. (3.155) |
| rest.5 | period of a small swing 69 min | Eqs. (3.183), (3.184), circular orbit |
| rest.11 | largest possible torque of this body 2.2 × 10⁻⁴ N m | Eq. (3.155), largest value over all directions |

## A deviation from the book

M&C p. 8 say that gravity-gradient stabilization was first demonstrated on the TRAAC spacecraft, launched in 1962. Two other sources disagree. According to [eoPortal](https://eoportal.org/satellite-missions/transit), TRAAC was launched on 15 November 1961, its boom deployed only in part, and Transit-5A-3 (June 1963) was the first satellite with this stabilization. [Gunter's Space Page](https://space.skyrocket.de/doc_sdat/transit-5a.htm) also gives Transit-5A-3. The lecture follows these two.

## Notation

The book writes J for the inertia, L for the torque and r for the distance. The course writes I, **τ** and R. The unit vector **n** points from the spacecraft to the center of the Earth. The sign of **n** does not matter in Eq. (3.155), because it appears twice.
