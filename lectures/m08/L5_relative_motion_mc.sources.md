# m08.L5 Relative motion and Monte Carlo: claims table (v7)

Lecture: `L5_relative_motion_mc.py`, script: `L5_relative_motion_mc.script.md` (87 passages, 34 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**NASA SP-4203** = B. C. Hacker, J. M. Grimwood, *On the Shoulders of Titans: A History of Project Gemini*, 1977, NTRS 19780012208.
**NASA TM-78668** = W. I. Hall, "An Introduction to Shuttle/LDEF Retrieval Operations: The R-bar Approach Option", 1978, NTRS 19780010162.
**NASA/TP-2010-216447** = J. M. Hanson, B. B. Beard, "Applying Monte Carlo Simulation to Launch Vehicle Design and Requirements Analysis", 2010, NTRS 20100038453.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Gemini IV, June 1965: station keeping with the spent upper stage of its launch vehicle. The distance is the estimate of the crew in the history. | NASA SP-4203, p. 246 |
| open.2 | McDivitt aimed at the stage and thrust towards it. It seemed to move away and downward. After several tries it was kilometres away. | NASA SP-4203, p. 246 |
| open.3 | The chase was given up with nearly half of the propellant gone. The engineer André Meyer said that nobody there understood the orbital mechanics involved. Rendezvous for Apollo is general knowledge of the history of the programme. | NASA SP-4203, p. 248 |
| ride.1 | Vallado: target and interceptor. The names chief and deputy are from the lesson. | Vallado §6.8, pp. 388–389 |
| ride.3 | R along the position vector, S towards the velocity in the local horizontal (along it for circular orbits), W normal to the plane. The lesson names them R, I, C. | Vallado §6.8, Fig. 6-25, p. 389 |
| ride.5 | Shuttle LVLH: +Z to the centre of the Earth, +X along the travel. The frame of Clohessy and Wiltshire has the axes switched and one reversed. | NASA TM-78668, p. 12; Vallado §6.8, footnote, p. 389 |
| ride.8 | v_I = v_Rot + ω × r_Rot, and h = r² ν̇ for the rate of the frame. | Vallado §3.4.2, Eq. (3-25), p. 167; §1.3.2, Eq. (1-18), p. 24 |
| ride.9 | Eq. (3-25), written for the relative vector ρ = r_d − r_c. | Vallado §3.4.2, Eq. (3-25), p. 167 |
| push.2 | The term 3ω²x, with ω = n in the lesson. | Vallado §6.8, Eq. (6-61), p. 393 |
| push.4 | The 2ω terms are the Coriolis terms. | Vallado §6.8, Eq. (6-61), p. 393 |
| push.5 | The motion across the plane is not coupled with the other two. Section only, because the page prints the solution (drill). | Vallado §6.8.1 |
| push.6 | The three equations without thrust. | Vallado §6.8, Eq. (6-61), p. 393 |
| push.10 | A higher orbit has a longer period, so the interceptor appears to move backward. The history describes the same paradox. | Vallado §6.8.2, p. 401; NASA SP-4203, p. 248 |
| push.12 | To catch up, the spacecraft has to reduce its speed, drops to a lower and shorter orbit, gets ahead and then rises. | NASA SP-4203, p. 248 |
| push.13 | Trends of the motion on lower and higher circles, and station keeping below. Section only, because the page prints the condition of D8. | NASA TM-78668, p. 41; Vallado §6.8.2 |
| dance.1 | The solution in closed form. Section only, because the pages print it (D7). | Vallado §6.8.1 |
| dance.2 | The term with the time is the drift, the others are periodic. Section only (D7). | Vallado §6.8.1 |
| dance.5 | One condition removes the drift. Section only, because the page prints it (D8). | Vallado §6.8.2 |
| dance.6 | The ellipse has the half axes C (radial) and 2C (in track). | Vallado §6.8.2, Eq. (6-64), p. 400 |
| dance.10 | Exhaust that hits the target during the braking, momentum transfer to LDEF, and an approach from below where the forces of the orbit do the braking. | NASA TM-78668, pp. 1, 3–4 |
| dance.11 | The forces drive the Orbiter away from the target or slow it down. Station keeping below the target is not natural and needs thrust. | NASA TM-78668, pp. 5 and 41 |
| dance.12 | Assumptions: within a few kilometres, circular orbit of the target, no other forces. | Vallado §6.8.2, p. 411 |
| aim.2 | The velocity that is needed for a rendezvous, Eq. (6-66). The lesson solves it with blocks of the matrix. | Vallado §6.8.2, pp. 408–410 |
| miss.1 | "The thrust profile is never ideal." The two kinds of errors are the model of the lesson. | Vallado §8.6.5, p. 591 |
| miss.5 | What a Monte Carlo simulation is, and that the name comes from the casino in Monaco. | NASA/TP-2010-216447, §1, p. 1 |
| miss.9 | About 33 minutes from the terminal phase initiation to the intercept, two small corrections 12 and 24 minutes after it. | NASA TM-78668, p. 10 |
| miss.10 | P = ΦPΦᵀ + Q, and the propagation of a covariance. Here only the block from velocity to position, and Q = 0. | Vallado §10.6, Eq. (10-29), p. 781; §10.8.4, p. 825 |
| miss.14 | The result depends on the models that are put in. No trajectory is free of errors. | NASA/TP-2010-216447, §2, p. 9; NASA TM-78668, p. 9 |
| runs.1 | The birthday example with 30 people. | NASA/TP-2010-216447, §1, pp. 1–2 |
| runs.3 | 71 percent, found by drawing random birthdays. | NASA/TP-2010-216447, §1, p. 2 |
| runs.5 | The uncertainty goes with one over the square root of N, so four times the runs halve it. | NASA/TP-2010-216447, §1, p. 2 |
| runs.8 | Eq. (26), the probability of no failure in N runs, (1 − p)^N. | NASA/TP-2010-216447, App. A.4.1, Eq. (26), p. 54 |
| runs.9 | Zero failures give an upper bound for a chosen risk. The rule itself is not said (drill). | NASA/TP-2010-216447, App. A.4.1, p. 54 |
| runs.10 | With the same seed, the whole sequence of random numbers is the same. | NASA/TP-2010-216447, §4.5, p. 29 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| ride.2 | 400 km high: 6778 km, one kilometre more is 6779 km | Earth radius 6378.137 km |
| ride.7, ride.10 | 1 km apart on one circle: difference of the velocities 1.13 m/s, ω × ρ the same | vectors |
| push.3 | 92.6 min for one round, 3n² · 1 km = 3.8 mm/s² | arithmetic |
| push.8, push.9 | 3 km behind, 1 m/s forward: 422 m gained after 10.6 min, 19.7 km behind after one round, 16.7 km lost | Hill's equations, step by step |
| push.12 | 0.18 m/s backward: at the chief after one round | the same |
| dance.3 | 250 m above and at rest: more than 10 km behind after 1.5 rounds | the same |
| dance.6 | loop of ±1 km and ±500 m, closed after one round | the same |
| aim.1, aim.6, aim.7 | 3 km to 200 m behind in 0.35 rounds (32.4 min): 1.37 m/s down and 0.35 m/s forward, 1.41 m/s each, sum 2.82 m/s, deepest point 740 m. With 2/3 of a round 0.86 m/s | linear system |
| aim.8, aim.9 | after one full round the block from velocity to position is singular | determinant, and flown pushes |
| miss.3 | 2 percent of 1.41 m/s = 2.8 cm/s. The tip of a second hand of 30 cm moves with 3.1 cm/s | arithmetic |
| miss.6, miss.11 | 2000 flights (seed 7) with 2 % and 0.5°: 36 m up and down, 70 m in track. Ellipse 36 m and 71 m | dice and covariance |
| miss.8 | 3 σ = 210 m. In 6 of the 2000 flights the error in track is more than 200 m | the same |
| runs.3 | 30 people: 70.6 percent exactly (the report says 71) | product |
| runs.4 | 10,000 rooms 70.4 percent. The first six hundreds: 70, 66, 72, 69, 71, 58 | dice, seed 2024 |
| runs.6 | σ in track from 100, 400 and 1600 flights, 40 times each: scatter 4.4, 2.2, 1.1 m | the same as miss.6, seeds 1000 to 1039 |
| runs.8 | 0.98^150 = 4.8 percent | arithmetic |

## Pictures

All paths and the cloud are computed. In the pictures of the drift, the axes have no numbers. The angle between the two satellites in ride.6 and ride.7, the bigger orbit in push.10 and the flights in miss.4 (errors enlarged) are not to scale. The picture file integrates Hill's equations step by step and holds the two burns and the covariance only as results.

## Not shown on purpose

Not the solution x(t) and no row of the matrix (D7), not the condition on the speed at the start (D8), and the start speed of the closed loop isn't shown. No drift for a given height, no solution across the plane, not the covariance of the burn errors, no standard error of a failure probability, and no number of runs for zero failures (drills). The notebook of the lesson uses another case (2 km to 100 m, 0.4 rounds, 2 % and 1°).
