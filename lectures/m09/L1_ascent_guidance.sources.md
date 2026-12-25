# m09.L1 Ascent guidance: claims table (v7)

Lecture: `L1_ascent_guidance.py`, script: `L1_ascent_guidance.script.md` (89 passages, 26 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**NASA TN D-6846** = F. V. Bennett, "Apollo Experience Report: Mission Planning for Lunar Module Descent and Ascent", 1972, NTRS 19720018205.
**Mahajan & Condon 2025** = B. Mahajan, G. L. Condon, "Enhancements to Space Shuttle Powered Explicit Guidance for Planetary Ascent and Descent", AAS 25-844, NTRS 20250011251.
**Hanson et al. 1995** = J. M. Hanson, M. W. Shrader, C. A. Cruzen, "Ascent Guidance Comparisons", J. Astronautical Sciences 43(3), NTRS 19970022700. Pages of the journal.
**Han et al. 2024** = S. Han, B.-U. Jo, K. Ho, "Terminal Soft Landing Guidance Law Using Analytic Gravity Turn Trajectory", arXiv:2409.01465v1.
**Chapman 1958** = D. R. Chapman, NACA TN 4276, NTRS 19930085059.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.2 | Table V: insertion after 7 min 15 s, 60,300 ft (postflight), 5537 ft/s down range, 32 ft/s up. The lecture gives 18 km and 1.69 km/s. | NASA TN D-6846, p. 25 |
| world.5 | γ is the flight-path angle, x the downrange, z the height. The pitch angle from the horizontal is from the lesson. | Han et al. 2024, §II.A, p. 4 |
| world.8 | v̇ = g + (T/m) û and ṁ = −T/c, with the exhaust speed c. | Mahajan & Condon 2025, Eqs. (2)–(3), p. 3 |
| turn.3 | Simple profiles fly zero angle of attack through the high dynamic pressure region (p. 309). Q-α is the product of the dynamic pressure and the angle (p. 313). | Hanson et al. 1995, pp. 309 and 313 |
| turn.5 | With the thrust along the velocity, gravity alters the flight-path angle: the gravity turn. | Han et al. 2024, §II.A, p. 4 |
| turn.6 | Eq. (1a), written for a descent with −T. For an ascent, the thrust has the other sign. | Han et al. 2024, Eq. (1a), p. 4 |
| turn.7 | Eq. (1b). | Han et al. 2024, Eq. (1b), p. 4 |
| turn.11 | A design procedure with vertical lift-off and a pitch-over. That the cosine is zero at 90 degrees follows from Eq. (1b) of Han et al. | Hanson et al. 1995, p. 314 |
| turn.14 | The vertical equation has g − u²/r, which is zero on a circle. The term of the turn rate is not shown (D1). | Chapman 1958, Eq. (6), p. 11 |
| best.2 | The cost is −m(t_f), the thrust is at its maximum during the whole burn. With a constant flow of mass, this is the shortest time. | Mahajan & Condon 2025, Eq. (4), pp. 4–5 |
| best.5 | Plan of Apollo 11: propellant required 4934 lb = 2238 kg. | NASA TN D-6846, p. 14 |
| best.9 | The Hamiltonian has one costate for each state. "Price" is a picture of the author. | Mahajan & Condon 2025, Eqs. (5)–(6), p. 4 |
| best.10 | Constant gravity: the costate of the position is constant. | Mahajan & Condon 2025, p. 5 |
| best.11 | Free downrange: its costate is zero (Mahajan & Condon). No throttling, because the down-range position is not a target requirement (NASA). | Mahajan & Condon 2025, p. 6; NASA TN D-6846, p. 13 |
| best.12 | Eq. (6), the thrust points along the costate of the velocity, with the opposite sign. | Mahajan & Condon 2025, Eq. (6), p. 4 |
| law.1 | "The tangent of the optimal in-plane thrust angle is a linear function of time" and "linear tangent steering is optimal for flight in a vacuum over a flat Earth". The form in costates is not shown (D2). | Mahajan & Condon 2025, p. 6; Hanson et al. 1995, p. 319 |
| law.7 | Eq. (21) is the bilinear tangent form. Only words are shown. | Mahajan & Condon 2025, Eq. (21), p. 6 |
| law.8 | IGM for the Saturn V, PEG for the Shuttle, both with the flat Earth and the linear tangent law. PEG is the foundation of the ascent guidance of SLS. | Mahajan & Condon 2025, pp. 1–2 |
| law.9 | Open loop table first, closed loop after the bulk of the atmosphere (Hanson et al.). The Shuttle started PEG at roughly 43 km. | Hanson et al. 1995, pp. 308 and 310; Mahajan & Condon 2025, p. 1 |
| aim.2 | A two-point boundary value problem with as many conditions as unknowns. The three of the lecture are from the lesson. | Mahajan & Condon 2025, p. 6 |
| aim.13 | Plan of Apollo 11: 7 min 18 s, 60,085 ft, 5535.6 ft/s. | NASA TN D-6846, p. 14 |
| round.2 | Eq. (6), g − u²/r. | Chapman 1958, Eq. (6), p. 11 |
| round.4 | Moon: μ = 4902.799 km³/s², radius 1738.0 km. | Vallado, Table D-3, p. 1041 |
| round.8 | The linear tangent form stays, the guidance runs again and again. The Shuttle used 1.94 s. | Mahajan & Condon 2025, p. 2 |
| round.10 | The open loop segment is a table of attitude commands. The closed loop responds to wind and other dispersions. | Hanson et al. 1995, p. 308 |
| round.12 | The trajectory with the least propellant takes off along the surface. The vertical rise ends 10 s after lift-off and is needed to clear the terrain. | NASA TN D-6846, pp. 13–14 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| world.3, aim.13 | way over the ground 320 km, once around the Moon 10,920 km | flight integrated |
| world.7 to world.9 | 15,600 N, 4900 kg, 311 s: 5.1 kg/s, 3.2 m/s² at the start, 5.5 m/s² after 400 s, gravity 1.62 m/s² | arithmetic |
| turn.9 | 85°: 0.27 °/s at 30 m/s, 0.008 °/s at 1000 m/s | Eq. (1b) |
| turn.12, turn.13 | start 30 m/s with 84°, 86°, 88°: 12°, 29°, 55° after 420 s | gravity turn integrated |
| best.4, best.5 | straight up 105.6 s, coast 114 s, level until 1700 m/s: 487.5 s of burning. Best 438.8 s, 249 kg less | integrated, and a direct search over 24 free angles that doesn't know the law |
| law.3 | tangent 0.82 at the start, 0.16 less in 100 s, 0.12 at the end: 39.3° and 6.7° | the same |
| law.5 | the angle falls by 5.9° in the first and by 8.6° in the fourth hundred seconds | arithmetic |
| aim.6 | 45°, c = 0.001 1/s, 534 s: 104 km too high, 339 m/s too fast, 534 m/s up | flight integrated |
| aim.13 | 20 km, 1700 m/s, 0 m/s after 7 min 18.8 s | flight integrated |
| round.4, round.5 | v²/r: 0.09, 0.37, 1.66 m/s² for 400, 800, 1700 m/s with r = 1738 km | arithmetic |
| round.6 | the same steering over a round Moon: 38.9 km, 197 m/s up | flight integrated |
| round.11 | one degree steeper at the start: 7.1 km too high | flight integrated |

## Pictures

All flights in turn.13, best.15, aim.6, aim.13, round.6 and round.11 are computed. The height is drawn larger than the distance (2.4 to 4 times), except for the gravity turns. The orbit in aim.4, the ways in best.8 and law.9, the noise in aim.12 and the hills in round.12 are sketches.

## Not shown on purpose

Not the turn rate over a round planet (D1), only that it has one more piece and is zero on a circle, as the lesson says. Not the solution of the costates and not the tangent in costate symbols (D2). No history of the Newton rounds, no result for a constant or a straight pitch angle (notebook), and no gravity loss (drill). The target of the notebook is another one (18 km, 1680 m/s). The picture file has no solver for the steering law.
