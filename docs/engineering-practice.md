# Engineering practice track (specification)

**Status:** agreed with the learner; not built yet. Every statement in the
built material will follow [sources-policy.md](sources-policy.md), using the
official, openly available documents listed below.

## Form

- An "Engineering practice" part in every module, tied to that module's
  code. About +1–2 h per module (about +3–4 weeks in total).
- Hands-on and graded, like the rest of the course: short read, graded
  exercises, interview questions, code-review drills on deliberately flawed
  GNC code.
- From the module where CI is introduced on, every module project must pass
  the learner's own CI (lint, types, tests, coverage).

## Decisions

| Area | Decision |
| --- | --- |
| Languages | C first (C99/C11 for flight code); C++ at the end (C++ Core Guidelines; public F´/PX4 practice) |
| Embedded build | CMake + arm-none-eabi-gcc, flashing with ST-LINK/OpenOCD |
| RTOS | FreeRTOS hands-on on the drone flight controller; Zephyr compared on paper |
| Framework deep dive | NASA core Flight System (cFS): own app on Linux (software bus, tables, commands, telemetry, unit tests) |
| Frameworks explained | JPL F´, PX4, ArduPilot, ROS 2 |
| Quality tools (graded) | static analysis (cppcheck, clang-tidy, warnings as errors, NASA/JPL rule checks); unit tests + coverage (pytest, Unity/CMocka); own GitHub Actions CI; profiling and numerical robustness |
| Python (graded) | code quality (ruff, mypy, docstrings, layout); numerical practice; packaging and environments; performance (profiling, numba/C extensions) |
| Process | ECSS first (E-ST-40 software, Q-ST-80 product assurance, V&V); NASA as comparison |
| Career | interview questions per module; CI-checked portfolio projects; code-review drills |

## Draft placement

| Module | Engineering practice |
| --- | --- |
| M01 | Python project layout, pytest, tolerances in tests, ruff + mypy |
| M02 | Floating-point pitfalls, vectorisation, reproducibility |
| M03 | Packaging, virtual environments, pinned dependencies, Git workflow |
| M04 | Profiling, numba / C extensions; first CI pipeline |
| M05 | Statistical testing of estimators, seeds, coverage gate in CI |
| M06 | Embedded C: CMake + GCC ARM, NASA/JPL coding rules, static analysis, Unity tests, FreeRTOS tasks |
| M07 | Real-time: scheduling, priorities, timing on target, float vs double |
| M08 | ECSS software process: requirements, traceability, reviews; code-review drills |
| M09 | NASA cFS: own app on Linux |
| M10 | C++ (Core Guidelines), F´/PX4 structure, Zephyr comparison, V&V to ECSS, SIL/HIL in CI |

## Sources (open, official)

NASA/JPL "Power of 10" rules (Holzmann) and the JPL Institutional Coding
Standard for C; NASA NPR 7150.2 (software engineering requirements); ECSS
E-ST-40 and Q-ST-80; documentation of cFS, FreeRTOS, Zephyr, CMake, GCC,
pytest, ruff, mypy, numpy, cppcheck, clang-tidy, Unity, CMocka and GitHub
Actions; C++ Core Guidelines. Paywalled standards (MISRA C/C++, AUTOSAR)
are named but not taught in detail.
