# Roadmap

Target: flight-dynamics / GNC roles, including launcher and lander GNC.
Pace: 5–10 h per week. Total: about 9 months of modules plus slack, inside
the 6–12 month window.

Each module has the same parts: 3–5 lessons (10-minute read, graded code,
sympy-checked derivations, drills), one portfolio project, timed interview
questions, and an offline module exam (`gnclab exam`). All 10 modules
exist. Optional: after each module exam, ask Claude Code to adjust the
next module to your weak points (tool work, see `CLAUDE.md`).

| # | Module | Weeks | Main skills | Drone track | Reference check |
| --- | --- | --- | --- | --- | --- |
| 1 | Attitude representations and kinematics | 3 | DCM, Euler, quaternions, propagation | – | scipy, Basilisk |
| 2 | Rigid-body dynamics and numerics | 3 | Euler's equations, torque-free motion, stability, integrators, energy checks | Order parts (see `hardware/drone.md`) | Basilisk spacecraft sim |
| 3 | Orbital mechanics I | 3 | Two-body problem, elements, Kepler's equation, frames and time | Bring-up: read the IMU at fixed rate | Basilisk / Orekit |
| 4 | Orbital mechanics II | 3 | Perturbations (J2, drag), propagation, ground tracks | Log IMU data, Allan variance | Basilisk, GMAT |
| 5 | Estimation I | 3 | Least squares, Kalman filter, observability, consistency tests (NEES/NIS) | Gyro bias and noise model from your logs | filterpy (reference only) |
| 6 | Estimation II | 4 | EKF, MEKF, UKF, sensor models | **Your MEKF runs on the drone** (gyro + accel + mag) | Logged data, offline replay |
| 7 | Control | 4 | Linearisation, PID, loop shaping, state space, LQR, cascaded attitude/rate loops | **Attitude hold on a test stand** | python-control |
| 8 | Flight dynamics | 4 | Orbit determination, Lambert, manoeuvre planning, Δv budgets, Monte Carlo | – | Orekit / GMAT |
| 9 | Guidance | 3 | Ascent (gravity turn, linear tangent steering), powered descent (polynomial and convex guidance) | **Guided altitude hold and landing** | CVXPY |
| 10 | 6-DOF integration and V&V | 4 | 6-DOF sim, SIL/HIL, requirements, test campaigns, Monte Carlo dispersions | **Autonomous take-off, hover, land with your own estimator and controller** | Your sim vs flight logs |

**Total:** 34 weeks of modules. At 7 h/week that is about 8 months, plus
slack for the drone and interviews.

## Why this order

- Attitude first: estimation, control and guidance all use it.
- Orbital mechanics before estimation: orbit determination is the classic
  estimation problem, and Module 8 needs both.
- The drone enters at Module 6, when there is something worth running on
  it. Before that it only needs small bring-up tasks that fit in spare time.
- Guidance comes late because it combines dynamics, estimation and control.

## Changes from the old 27-week course

The old course (`archive/course-v1/`) targeted a reaction-wheel ADCS job at
20 h/week. Kept: the build-it-yourself principle, cross-validation against
independent tools, the portfolio goal, the M&C textbook. Changed:
- 5–10 h/week instead of 20; short units with a first win in under an hour.
- Active learning with instant grading instead of reading plus solo tasks.
- Launcher/lander GNC added; reaction wheel and magnetorquer topics shortened.
- A quadcopter replaces the reaction-wheel testbed as the hardware platform.
- Embedded C moves into the drone track instead of standalone weeks.
