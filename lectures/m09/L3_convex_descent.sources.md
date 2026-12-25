# m09.L3 Convex powered-descent guidance: claims table (v7)

Lecture: `L3_convex_descent.py`, script: `L3_convex_descent.script.md` (89 passages, 30 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Malyuta Tutorial** = D. Malyuta, T. P. Reynolds, M. Szmuk, T. Lew, R. Bonalli, M. Pavone, B. Açıkmeşe, "Convex Optimization for Trajectory Generation", arXiv:2106.09125v1, 2021.
**Malyuta Survey** = D. Malyuta, Y. Yu, P. Elango, B. Açıkmeşe, "Advances in Trajectory Optimization for Space Vehicle Control", arXiv:2108.02335v2, 2021.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Figure of the Masten Xombie near the end of a 750 m divert maneuver. | Malyuta Tutorial, Fig. 18, p. 44 |
| open.2 | A 3-year, 7-flight test campaign. The algorithm G-FOLD computes a landing in 100 ms. | Malyuta Survey §3.1, p. 34 |
| open.4 | Closed-form polynomial guidance cannot handle many operational constraints (p. 32). Problem (63) handles thrust bounds and glide slope. | Malyuta Survey §3.1, pp. 32–33 |
| engine.2 | Eq. (S1): the lower limit comes from combustion instability at small thrust, the upper one from the engine. The set is a ring (Fig. S1). | Malyuta Tutorial, p. 8 |
| engine.3 | Full 1905 kg, dry 1505 kg, thrust 4.971 to 13.258 kN, gravity of Mars 3.71 m/s². | Malyuta Tutorial, Eq. (108), p. 47 |
| engine.6 | Mass flow −α‖T‖ with α = 1/(I_sp g_e), I_sp = 225 s. | Malyuta Tutorial, Eqs. (95d) and (96), p. 45 |
| engine.7 | The glide slope as a cone. The source measures its angle from the vertical, the lesson and the lecture 30° above the horizontal. | Malyuta Tutorial, p. 10, Eq. (S9) |
| engine.9 | Problem (63): dynamics, mass flow, thrust limits, glide slope, end at rest on the target, least fuel. | Malyuta Survey §3.1, Eqs. (63a)–(63f), pp. 32–33 |
| valley.4 | Each local minimum of a convex function is a global minimum. | Malyuta Tutorial, p. 6 |
| valley.5 | A set is convex if it contains the whole line between any two of its points. | Malyuta Tutorial, p. 5, Eq. (2) |
| valley.7 | The ring of the allowed thrust is not convex. | Malyuta Tutorial, p. 8, Fig. S1 |
| valley.9 | The work of an interior point method is bounded, it grows polynomially with the size of the problem (pp. 3, 6). Safer than other methods on board (p. 5). | Malyuta Tutorial, pp. 3, 5–6 |
| trick.3 | Limits on the slack, thrust at most as large as the slack. The source calls the slack σ, the lesson Γ. | Malyuta Survey §2.3, p. 20, Eq. (38) |
| trick.4 | Eq. (97d): the mass flow follows the slack. | Malyuta Tutorial, Eq. (97), p. 45 |
| trick.5 | The lifted set has one more dimension and is convex. | Malyuta Tutorial, p. 8, Fig. S1 |
| trick.11 | Açıkmeşe and Ploen (2007), the best answer lies on the boundary of the lifted set (Fig. 4). | Malyuta Survey §2.3, pp. 20–21 |
| trick.12 | The conditions of the proof are checked for the Mars example, contact with the glide slope only for an instant is one of them. | Malyuta Tutorial, pp. 46–47 |
| mass.1 | "Next, we approximate the nonlinearity T_c/m". | Malyuta Tutorial, Eq. (97c), p. 45 |
| mass.3 | The source calls the scaled slack ξ, the lesson σ. | Malyuta Tutorial, Eq. (98), p. 45 |
| mass.6 | Eq. (99): z falls with −α times the scaled slack. | Malyuta Tutorial, Eqs. (98)–(99), p. 45 |
| mass.8 | The text after Eq. (99): the most mass at the end is the smallest integral of the scaled slack. | Malyuta Tutorial, p. 45 |
| mass.9 | The limits of the thrust get e functions of z. | Malyuta Tutorial, Eq. (100), p. 45 |
| mass.10 | Taylor polynomials, conservative together with bounds on z. Neither the polynomials nor the reference mass is shown (D5, D6). | Malyuta Tutorial, pp. 45–46 |
| steps.5 | With a held input, the discrete states match the continuous ones at the nodes. | Malyuta Tutorial, p. 30 |
| steps.6 | Rules only at the nodes can be cut between them (clipping), more nodes help. | Malyuta Tutorial, p. 52 |
| steps.7 | "To keep the optimization problem an SOCP". | Malyuta Tutorial, p. 45 |
| answer.3 | Max, min, max: the numerical result of Açıkmeşe & Ploen, proved for a point mass by Lawden and by Topcu et al. | Malyuta Survey §3.1, p. 33 |
| answer.11 | As answer.3. | Malyuta Survey §3.1, p. 33 |
| time.7 | The fuel has only one minimum over the flight time, so golden search works. | Malyuta Tutorial, p. 47 |
| time.10 | G-FOLD needs 100 ms on a 1.4 GHz Pentium M (Survey). The Falcon 9 uses convex optimization for its landings (Tutorial). | Malyuta Survey §3.1, p. 34; Malyuta Tutorial, p. 44 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| engine.4 | weight on Mars 7068 N full, 5584 N empty, both between the two limits | arithmetic |
| engine.6 | 2.25 kg/s at the smallest thrust, 6.0 kg/s at the largest | arithmetic |
| answer.3 | full thrust until 15.3 s, smallest from 16.7 to 38.9 s, full until 55.5 s | cone program, solved with 40 steps |
| answer.6 | the furthest point is 2160 m from the target | flown again with 800 points |
| answer.7 | on the cone at 12.5 to 13.9 s and from 48.6 s, 0.9 m inside it at 13.2 s | flown again with 800 points |
| answer.8 | largest difference of thrust and Γ less than 0.01 N | cone program |
| answer.10 | the law of the last lecture starts with 14.1 kN | least-energy plan with the same time |
| time.3, time.4 | no answer for 44 and 46 s, border at 47.8 s | bisection |
| time.5, time.9 | 48 s: 277 kg, 56 s: 243 kg, best 55.5 s with 243 kg after nine landings | 25 programs, golden-section search |
| time.6 | long flights cost 2.2 kg more for each second, the smallest thrust burns 2.25 kg/s | slope from 76 to 86 s |

## The proof and the cone

One condition of the proof is that the lander touches the cone only for an instant. Our example slides along it for the last seven seconds, so answer.7 says that the proof alone does not help and answer.8 compares the thrust with Γ in the numbers.

## Pictures

The way, the thrust and the fuel curve are the output of the solver, stored as numbers and checked again when the file is read (motion, mass, limits, cone at the nodes). The hills, the star, the fence and the curve of the push in steps.2 are sketches, and so are the two curves in mass.10, which do not show where they touch. The example lander starts with our own numbers.

## Not shown on purpose

The Taylor polynomials (D5), the reference mass (D6), the two matrices of a step, a value of σ from a mass, a mass or a place after a step, a height on the glide slope (drills). No fuel number for the law of the last lecture (project). time.4 leaves the reasons for "infeasible" to the learner.
