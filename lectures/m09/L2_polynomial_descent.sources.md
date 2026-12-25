# m09.L2 Landing with polynomials: claims table (v7)

Lecture: `L2_polynomial_descent.py`, script: `L2_polynomial_descent.script.md` (97 passages, 25 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**Malyuta Survey** = D. Malyuta, Y. Yu, P. Elango, B. Açıkmeşe, "Advances in Trajectory Optimization for Space Vehicle Control", arXiv:2108.02335v2, 2021.
**Everett & Iyer 2020** = J. M. Everett, A. R. Iyer, "Path-Adaptive Guidance Algorithm Trades for a Two-Stage Lunar Descent Vehicle", NTRS 20230009339.
**Kraft et al. 1970** = C. C. Kraft et al., "Development of Guidance-Monitoring Techniques and Guidance-Monitoring Experience During the Apollo 11 Lunar Descent", NASA TM X-58038, NTRS 19700023940.
**NASA TN D-6846** = F. V. Bennett, "Apollo Experience Report: Mission Planning for Lunar Module Descent and Ascent", 1972, NTRS 19720018205.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Table I (premission): high gate 7515 ft (2.3 km), −145 ft/s (44 m/s). p. 10: 4.5 nautical miles (8.3 km) from the landing site. | NASA TN D-6846, pp. 9–10 |
| open.2 | The computer updates its navigated position every 2 s (p. 4) and calculates the commanded acceleration from the current and the desired state (p. 6). | NASA TN D-6846, pp. 4, 6 |
| model.1 | Powered descent guidance is the last few kilometres of altitude. | Malyuta Survey §3.1, p. 30 |
| model.2 | Uniform gravity vector in Eq. (59b). 1.62 m/s² is the value of the lesson. | Malyuta Survey §3.1, Eq. (59b), p. 31 |
| model.5 | r̈ = g + a, a is the acceleration of the engine. | Malyuta Survey §3.1, Eq. (59b), p. 31 |
| miss.5 | Zero-effort-miss and zero-effort-velocity. | Malyuta Survey §3.1, Eq. (61a), pp. 31–32 |
| miss.6 | Eq. (61a). | Malyuta Survey §3.1, Eq. (61a), p. 31 |
| miss.7 | Eq. (61b). | Malyuta Survey §3.1, Eq. (61b), p. 32 |
| push.3 | The cost is the integral of aᵀa. The time is fixed here, as in the lesson and in Everett & Iyer (p. 2). In Problem (59), the time is free, too. | Malyuta Survey §3.1, Eq. (59a), p. 31 |
| push.11 | The law gives an affine acceleration profile. The argument with the swap of three pushes is our own, see below. | Malyuta Survey §3.1, p. 32 |
| law.5 | The form of Eq. (60). The two numbers are not shown (D3). | Malyuta Survey §3.1, p. 31 |
| law.9 | "E-Guidance (Cherry, 1964)". | Malyuta Survey §3.1, p. 31 |
| law.11 | The solution of the minimum control problem, not of the minimum-fuel problem. Near-optimal in fuel, attractive for its simplicity. | Everett & Iyer 2020, p. 3 |
| fly.7 | Explicit guidance considers the target each time the command is generated. | Malyuta Survey §3.1, p. 31 |
| fly.10 | The command gets infinite when the time to go reaches zero (written about the quadratic law). | NASA TN D-6846, p. 6 |
| fly.11 | Vertical descent when 10 s are left, normally 3 ft/s (0.9 m/s), a nulling routine of the velocity error. | Kraft et al. 1970, pp. 2–3 |
| apollo.4 | The linear profile leaves the final pointing direction free. The engineers saw this as a setback because of visibility requirements. | Everett & Iyer 2020, p. 3 |
| apollo.5 | The attitudes of the approach phase let the crew see the landing area through the forward window. | NASA TN D-6846, p. 10 |
| apollo.6 | One more degree of freedom, fixed by the acceleration at the end. The attitude follows from the direction of the engine. | Malyuta Survey §3.1, p. 32 |
| apollo.8 | "Defined by an acceleration command which is a quadratic function of time". The command is not shown (D4). | NASA TN D-6846, p. 6 |
| apollo.9 | Final thrust acceleration −κg with κ of at least 1 gives an upright attitude. Slightly less payload than the linear law. | Everett & Iyer 2020, p. 3 |
| apollo.10 | Braking (efficiency), approach (visibility), landing. Switch at 60 s to go. The same quadratic law with other targets. | Kraft et al. 1970, pp. 2–3 |
| apollo.11 | Manual control at about 410 ft (125 m) because of rough terrain. Touchdown 40 to 50 s before propellant depletion (p. 24). | NASA TN D-6846, pp. 24–25 |
| time.6 | Eq. (6-42), the accumulated velocity change is the integral of the thrust acceleration. | Vallado Eq. (6-42), p. 373 |
| time.12 | A quartic equation solved once and then stepped down, or a loadable parameter from simulations before the flight. | Everett & Iyer 2020, p. 4 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| miss.2, miss.3, miss.6 | start (2000, 1500) m, (−60, −40) m/s, 60 s: ZEM = (1600, 3816) m, ZEV = (60, 137.2) m/s | arithmetic |
| miss.4 | without the engine, the ground comes after 24.9 s | quadratic equation |
| push.5, push.7 | pushes (1, 5, 3) and (2, 3, 4): sums 9 and 9, squares 35 and 29, place 7 and 7 | arithmetic |
| push.13 | the pushes with the smallest sum of squares lie on a straight line, and the lander arrives with 0 m/s | least squares with 2000 short pushes |
| fly.4 | calculated again every 0.1 s, the push is the same as in the plan | flight simulated |
| fly.6 | 5 m/s after 20 s, plan played back: 200 m, 5 m/s | flight simulated |
| fly.7 | the same with the law: 0 m, 0 m/s | flight simulated |
| apollo.2 | the last push leans by 25.6° | least squares |
| apollo.9 | with a last push of 1.2 g straight up: 152.6 m/s, without 149.8 m/s | quadratic profile, solved numerically |
| time.3 | 30 s: 12.9 m/s², 8 times 1.62 | the same solver |
| time.7, time.8, time.10 | 30 s: 166, 60 s: 150, 90 s: 197 m/s. Lowest at 42.5 to 43 s: 130.4 m/s with 5.9 m/s². Limit of 5 m/s² from 47 s: 132.9 m/s | the same solver |

## The straight line

The swap in push.8 (one away from two neighbours each, two from the middle, or the other way round) changes neither the sum of the pushes nor the sum weighted with the time that is left, so neither the speed nor the place at the end. The sum of the squares changes by −2·(second difference)·d + 6d² for a swap of size d, so it can always be made smaller unless the second difference is zero. With all second differences zero, the pushes lie on a straight line. This agrees with Malyuta Survey §3.1, p. 32.

## Pictures

The ways in push.2, push.13, fly.2 to fly.7 and apollo.9 are computed. The curves of the push have no numbers on purpose. The braking and approach phases in apollo.10 and the way in apollo.11 are sketches. The example lander and its limit of 5 m/s² are our own.

## Not shown on purpose

The two numbers of the law (D3) and the command of Apollo's law (D4), only their form as in the lesson. No numbers of the push at the start or at the end, no exercise with a hover time, no closed form for a line that changes its sign (drills). The notebook's case is another one, and its experiment with an engine error is only announced. The picture file solves the plan as a least-squares problem.
