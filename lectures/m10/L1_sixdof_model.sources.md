# m10.L1 The 6-DOF quadrotor model: claims table (v7)

Lecture: `L1_sixdof_model.py`, script: `L1_sixdof_model.script.md` (114 passages, 22 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**RIA Novosti 2013** = "Proton-M Rocket Downed by Reversed Sensors – Roscosmos", RIA Novosti, 18 July 2013, copy at globalsecurity.org.
**FlightGlobal 2013** = "Proton crash due to incorrectly installed angular rate sensors", flightglobal.com, July 2013.
**Leake et al. 2024** = C. Leake, H. Grip, V. Steyert, T. D. Hasseler, M. Cacan, A. Jain, "HeliCAT-DARTS: A High Fidelity, Closed-Loop Rotorcraft Simulator for Planetary Exploration", Aerospace 11, 727, 2024.
**Grip et al. 2018** = H. F. Grip et al., "Guidance and Control for a Mars Helicopter", AIAA 2018-1849.
**Faessler et al. 2018** = M. Faessler, A. Franchi, D. Scaramuzza, "Differential Flatness of Quadrotor Dynamics Subject to Rotor Drag", arXiv:1712.02402v3.
**PX4 airframe 4001_quad_x** = PX4-Autopilot, ROMFS/px4fmu_common/init.d/airframes/4001_quad_x (main branch, December 2026).
**Gundy-Burlet 2013** = K. Gundy-Burlet, "Validation and Verification of LADEE Models and Software", AIAA 2013, NTRS 20130011682.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Proton-M, 2 July 2013, three Glonass satellites. It tipped, rolled and crashed right after it left the pad. The sources differ on the number of seconds, so the lecture gives none. | RIA Novosti, 18 July 2013; FlightGlobal, July 2013 |
| open.2 | Three of the six yaw rate sensors were installed upside down and "bore the trace of being forced into place" (Roscosmos, A. Lopatin). | RIA Novosti, 18 July 2013 |
| axes.5 | "Note that the North–East–Down coordinate system defines positive height above ground level as a negative position." | Leake et al. 2024, p. 14, Fig. 9 |
| axes.8 | Roll is about the axis closest to the direction of motion, yaw about the one closest to gravity, pitch about the third. North, east, down and forward, right, down are the definitions of the lesson. | M&C §2.9.6, p. 55 |
| axes.10 | World frame with z up, gravity −g z_W. | Faessler et al. 2018, §II and Eq. (2), p. 2 |
| axes.11 | The reader of any source should be careful to understand its conventions. | M&C §2.9.6, p. 55 |
| state.5 | The attitude rate of A_GF is ω^{GF}_G: B relative to N, in B. | M&C §3.2, p. 71 |
| push.6 | F = M v̇ in an inertial frame. | M&C §3.3.1, p. 79 |
| push.7 | Centripetal and Coriolis terms of a rotating frame. The size at 10 m/s is our own number. | M&C §3.1.3, Eq. (3.15), p. 70 |
| turn.2 | The inertia is expressed in the body frame, "because it is constant in that frame" (p. 81). | M&C §3.3.2, pp. 80–81 |
| turn.3 | Euler's equation. M&C write L for the torque. | M&C §3.3.2, Eqs. (3.79d)–(3.81), p. 84 |
| turn.5 | Quaternion kinematics. | M&C §3.2.1, Eq. (3.18), p. 71 |
| slide.2 | "The horizontal translation of the helicopter is controlled indirectly via roll and pitch." | Grip et al. 2018, §II.A, p. 4 |
| slide.8 | The model has rotor drag (D, A, B) and gyroscopic torques of the propellers. | Faessler et al. 2018, Eqs. (2) and (4), p. 2 |
| rotors.2 | CA_ROTOR0 (+1, +1), CA_ROTOR1 (−1, −1), CA_ROTOR2 (+1, −1), CA_ROTOR3 (−1, +1), x forward, y right. | PX4 airframe 4001_quad_x |
| rotors.3 | Rotors 2 and 3 (PX4 counts from 0) have KM = −0.05, so they are the other pair. Counter-clockwise for 1 and 2 as in the lesson. | PX4 airframe 4001_quad_x |
| step.4 | RK4 with the weights 1, 2, 2, 1 over 6. | Vallado §8.5, Eq. (8-6), p. 529 |
| trust.2 | "It is not practically possible to fully replicate the Mars environment on Earth." | Grip et al. 2018, §I.A, p. 2 |
| trust.7 | Without torque, the angular momentum in the inertial frame (Eq. 3.58) and the rotational energy (Eqs. 3.76, 3.77) are constant. | M&C §3.3.1–3.3.2, pp. 79–84 |
| trust.12 | Fourth-order global error. | Vallado §8.5, p. 529 |
| trust.14 | Linearised models of the simulator were compared with CAMRAD II. | Leake et al. 2024, p. 11 |
| trust.16 | Verification: how well the computational model reflects the governing equations. Validation: how well it reflects reality. | Gundy-Burlet 2013, §III, p. 3 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| push.7 | Coriolis acceleration at 10 m/s: 0.0015 m/s², gravity is 6700 times larger | 2 · 7.292e-5 · 10 |
| slide.4, slide.5 | thrust equal to the weight, 1° of lean: 9 cm, 77 cm and 2.1 m after 1, 3 and 5 s, 7 mm lower after 3 s | constant acceleration |
| rotors.10 | with the values of the course drone, the lever turns 6.5 times more than the drag of the propeller | 0.11/√2 : 0.012 |
| trust.4, trust.5 | 0.8 kg: 1.96 N for each propeller. Fall in 2 s: 19.6 m | arithmetic |
| trust.8 | the largest change of a rate is 5.2 rad/s, momentum and energy keep more than 8 digits | tumble with RK4, 4 ms |
| trust.13 | errors after 2 s with 16, 8 and 4 ms: ratios of 16 for RK4, of 2 for the simple method | against a step of 0.5 ms |

## Pictures

The slide, the tumble and the errors are computed. The leaning drones are drawn with larger angles than in the text, except in slide.4 and slide.5. The tumble has our own inertia and rates, it isn't the one of the notebook. The curves in step.2 to step.5 are sketches.

## Not shown on purpose

Which way the thrust is turned from the body into the world (the learner decides it), the rows and the numbers of the mixer (D1, drills), only the signs for rotor 1 alone, as in the lesson. No relation between the lean and the acceleration (D2, drill). No answer to the check-yourself question about a simulator that falls up.
