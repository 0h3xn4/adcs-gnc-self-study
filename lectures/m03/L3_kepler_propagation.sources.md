# m03.L3 Kepler's equation and propagation: claims table (v7)

Lecture: `L3_kepler_propagation.py`, script: `L3_kepler_propagation.script.md` (98 passages, 66 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Molniya 1-93: 1794 km and 38 567 km above the ground, 2.006 rounds per day, highest point over Russia. | Vallado §9.9.2, p. 714; Table 9-4, p. 726 |
| open.5 | Kepler found the ellipse from the observations of Mars, and then had to relate the place to the time. | Vallado §2.1, pp. 41–42 |
| uneven.1 | Kepler's second law: equal areas in equal times. Fig. 2-1 shows the same picture for another orbit. | Vallado §2.2, p. 43, Eq. (2-2) |
| uneven.5 | h = r² dν/dt. | Vallado §1.3.3, p. 24, Eq. (1-18) |
| uneven.6 | Kepler started from the area, which is proportional to the time. | Vallado §2.2, p. 43 |
| uneven.7 | Repeats uneven.1. | Vallado §2.2, p. 43, Eq. (2-2) |
| clock.1 | M corresponds to a uniform motion on a circle. | Vallado §2.2, pp. 45–46, Eqs. (2-5) and (2-6) |
| clock.2 | The mean anomaly. | Vallado §2.2, pp. 45–46, Eqs. (2-4) and (2-6) |
| clock.3 | The mean motion n = √(μ/a³). It is a function of a only. | Vallado §2.2, p. 45, Eq. (2-5) |
| clock.4 | M = n (t − T), T is the time at periapsis (the lesson writes t_p). | Vallado §2.2, p. 46, Eq. (2-6) |
| clock.6 | The mean anomaly is not a physical element of the motion. It is related to time. | Vallado §2.2, p. 46 |
| clock.7 | All anomalies are 0 at periapsis and 180 degrees at apoapsis. | Vallado §2.2, p. 46 |
| clock.8 | Repeats clock.3 and clock.4. | Vallado §2.2, pp. 45–46, Eqs. (2-5) and (2-6) |
| circle.1 | The auxiliary circle. | Vallado §2.2, p. 44, Fig. 2-2 |
| circle.2 | The ellipse is the circle scaled by b/a at a right angle to the major axis. | Vallado §2.2, p. 44, Fig. 2-2; §1.2.1, Eq. (1-5) |
| circle.3 | The satellite is projected on the circle at a right angle to the major axis. | Vallado §2.2, p. 44, Fig. 2-2 |
| circle.4 | The eccentric anomaly. | Vallado §2.2, p. 44, Fig. 2-2 |
| circle.6 | Position from E. Eq. (2-8) solved for r cos ν and r sin ν, with b = a √(1 − e²). | Vallado §2.2, pp. 47–48, Eqs. (2-8) and (2-11) |
| circle.7 | r = a (1 − e cos E). | Vallado §2.2, p. 48, Eq. (2-11) |
| circle.8 | A half-angle formula connects E and ν (NOT shown, derivation D5). ν, E and M are always in the same half. | Vallado §2.2, pp. 47–48 |
| circle.9 | Repeats circle.4 and circle.6. | Vallado §2.2, p. 44, Fig. 2-2; pp. 47–48 |
| area.1 | The time is proportional to the swept area. | Vallado §2.2, p. 43, Eq. (2-2) |
| area.2 | The area of the ellipse is the area of the circle, scaled by b/a. | Vallado §2.2, pp. 44–45 |
| area.3 | The sector POB′ of the circle. | Vallado §2.2, pp. 44–45 |
| area.4 | The triangle between the center, the Earth and the partner. The book subtracts the same triangle in two parts. | Vallado §2.2, pp. 44–45, Eq. (2-3) |
| area.5 | A₁ = (ab/2)(E − e sin E). On the circle: a² instead of ab. | Vallado §2.2, p. 45 |
| area.6 | Kepler's equation. | Vallado §2.2, p. 45, Eqs. (2-2) and (2-4) |
| area.9 | For a circular orbit the anomalies are equal. | Vallado §2.3.1, p. 81 |
| area.11 | A common error is to interchange degrees and radians. | Vallado §2.2.5, p. 66 |
| area.12 | Repeats area.6. | Vallado §2.2, pp. 45–46, Eqs. (2-4) and (2-6) |
| newton.1 | E to M needs no iteration. | Vallado §2.2.5, p. 63 |
| newton.2 | M to E is a transcendental operation. Hundreds of published techniques. There is no exact algebraic solution. | Vallado §2.2.5, p. 63; §2.3, p. 79 |
| newton.5 | Newton's method: a linear function through the last estimate gives the next one. | Vallado §2.2.5, pp. 64–65, Eq. (2-51) |
| newton.6 | The derivative of the function. The book uses the opposite sign. | Vallado §2.2.5, p. 65 |
| newton.8 | About 10⁻⁸ after three or four steps for most applications. | Vallado §2.2.5, p. 63 |
| newton.10 | Repeats newton.1 and newton.5. | Vallado §2.2.5, pp. 63–65 |
| fail.1 | The start E = M has difficulty for small M and an eccentricity near 1. | Vallado §2.2.5, p. 74, Fig. 2-10 |
| fail.3 | The method assumes a linear function near the solution. | Vallado §2.2.5, p. 65 |
| fail.4 | The first estimate must be close enough to the solution. | Vallado §2.2.5, p. 65 |
| fail.6 | A better first estimate is needed. A choice is NOT shown (task of the lesson). | Vallado §2.2.5, p. 65 |
| fail.7 | M must be inside one revolution. Full revolutions are added afterwards. | Vallado §2.2.5, p. 65; §2.2, p. 46, Eq. (2-7) |
| fail.8 | Stop when the change is smaller than a tolerance. The limit for the number of steps is a rule of the lesson. | Vallado §2.2.5, p. 65 |
| fail.9 | Repeats fail.1, fail.4 and fail.7. | Vallado §2.2.5, p. 65; p. 74, Fig. 2-10 |
| hyper.1 | The hyperbola has a positive energy and a negative a. | Vallado §2.2.3, p. 53 |
| hyper.2 | The hyperbolic anomaly is defined with an equilateral hyperbola, because a circle does not work. | Vallado §2.2.3, p. 54 |
| hyper.3 | H is a measure of area, not an angle. | Vallado §2.2.3, p. 54, Fig. 2-4 |
| hyper.4 | Kepler's equation and the radius for the hyperbola. | Vallado §2.2.3, p. 57, Eqs. (2-38) and (2-39); p. 55, Eq. (2-33) |
| hyper.5 | M = n (t − T) for the hyperbola. | Vallado §2.2.3, p. 57, Eq. (2-39) |
| hyper.8 | The hyperbolic case needs its own first estimate. | Vallado §2.2.5, p. 71 and p. 74 |
| hyper.9 | Repeats hyper.2 to hyper.4. | Vallado §2.2.3, pp. 54–57 |
| move.1 | Kepler's problem: the future place from the last known position and velocity. It is the basis of virtually all planning and operational simulations. | Vallado §2.3, p. 79 |
| move.2 | The solution with orbital elements. Special cases need other angles. | Vallado §2.3.1, pp. 80–81, Algorithm 7 |
| move.4 | The later vectors are linear combinations of the initial ones. | Vallado §2.3.1, pp. 82–83, Eq. (2-58) |
| move.5 | The f and g functions (the lesson calls them Lagrange coefficients). | Vallado §2.3.1, p. 83, Eq. (2-58) |
| move.8 | f, g and ġ with the change of the true anomaly. | Vallado §2.3.1, p. 84, Eq. (2-64) |
| move.9 | The same with the change of the eccentric anomaly: no p and no ν. f is NOT shown (derivation D7). | Vallado §2.3.1, p. 85, Eq. (2-65) |
| move.10 | f ġ − ḟ g = 1. | Vallado §2.3.1, pp. 83–84, Eq. (2-63) |
| move.11 | Repeats move.5 and move.10. | Vallado §2.3.1, pp. 83–84, Eqs. (2-58) and (2-63) |
| tool.1 | First step: a, e and the anomaly. The book goes through all elements, the lesson does not. | Vallado §2.3.1, p. 81, Algorithm 7; p. 85, Eq. (2-65) |
| tool.2 | M = M₀ + n Δt. | Vallado §2.3.1, p. 81 |
| tool.3 | Kepler's equation, then the f and g functions with E. | Vallado §2.3.1, p. 81 and p. 85, Eq. (2-65) |
| tool.8 | Repeats tool.1 to tool.3. | Vallado §2.3.1, pp. 81–85 |
| recap.2 | Repeats uneven.6, clock.2 and circle.4. | Vallado §2.2, pp. 43–46 |
| recap.3 | Repeats area.6. | Vallado §2.2, pp. 45–46, Eqs. (2-4) and (2-6) |
| recap.4 | Repeats newton.1, newton.5 and fail.1. | Vallado §2.2.5, pp. 63–65 |
| recap.5 | Repeats move.5. | Vallado §2.3.1, pp. 83–84 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| open, uneven, clock | Molniya: a = 26 559 km, e = 0.692, period 11.965 h, mean motion 30.09° per hour. The clock on screen uses one quarter of the period (2.99 h) for "three hours" | from the two altitudes |
| open.4, newton.9 | M = 90°: E = 123.19°, ν = 154.03°, 30 246 km above the ground | Kepler's equation |
| uneven.2 | ν after 1, 2 and 3 h: 113.9°, 140.2°, 154.1°. Differences 114°, 26°, 14° | the same |
| uneven.3 | share of the period between E = 90° and 270°: 1/2 + e/π = 0.720, or 8.62 h | the same |
| area.10 | E = 90°: e = 0.692 rad = 39.7°, M = 50.3°, time 1.67 h | the same |
| area.11 | the mistake: 90° − 0.69° = 89.31° | arithmetic |
| newton.7 | guesses for M = 90°: 90, 129.67, 123.33, 123.19 degrees | Newton's method |
| fail.2–5 | e = 0.99, M = 0.05 rad = 2.9°: slope 0.011 at the start. Guesses 255°, 10°, 116°, ... 37.0°. The ninth step is below 10⁻⁴ rad. For e = 0.999 some guesses run away by more than 1000 turns | the same |
| fail.7 | 48 h are 4.01 periods | arithmetic |
| hyper.7 | e = 2: M = 10 gives H = 2.53, M = 20 gives H = 3.14 | M = e sinh H − H |
| hyper.8 | sinh 20 = 2.4·10⁸. From H = 20 the steps are 1.00 each. The largest number in double precision is e^709.8 | the same |
| move.6, move.7 | start at the lowest point: after 60 s f = 0.9987, g = 59.97 s, after 600 s f = 0.877, after 3 h f = −4.04 | two-body motion |

## Not shown on purpose

The relation between tan(E/2) and ν (derivation D5), the Newton step for Kepler's equation in one line (D6), f with a, r₀ and the change of E (D7), a safe first estimate, the conservation law behind f ġ − ḟ g = 1, and the answers to the check-yourself questions.
