# Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.6.0] - 2026-12-09

### Changed

- Hardware track: the drone is now a 1S whoop kit (Flywoo GOKU F405 HD
  AIO flight controller, Meteor75 Pro frame) at about 375 EUR instead of
  1,000-1,300 EUR. `hardware/drone.md` and `hardware/sourcing-germany.md`
  list parts, German shops, prices and the checks to do before ordering.
- Labs M03, M06, M07 and M09 follow the new kit: DFU flashing, a
  QMC5883L magnetometer on the I2C pads, a multimeter check at first
  power-up, and the Matek 3901-L0X range sensor over UART.
- Lesson M10 L1 states that the simulator's default vehicle is a 5-inch
  quadrotor and that the labs use the values of your own whoop.

## [0.5.0] - 2026-12-09

### Added

- Video lectures for Module 5: L1 (least squares), L2 (the Kalman filter),
  L3 (discretization and sensor error models) and L4 (filter consistency),
  each with a sources file and a verification record.
- `lectures/pipeline/`: tools for parallel lecture sessions: a container
  setup script with pinned constraints and a SHA-256-checked voice model,
  a conductor guide, a respelling test, a clip listen-check, and the ship
  and merge gates (`shipcheck.sh`, `safemerge.sh`).

### Changed

- CI: the workflow token has read-only repository access.

### Fixed

- Narration respelling so the voice says "Gauss" (it said "Goss").
- M05 L3 lesson: the Allan deviation is built in Module 6, not in this
  lesson.

## [0.4.0] - 2026-12-09

### Added

- Video lectures for M04 L2 (secular J2 effects and Sun-synchronous
  orbits), L3 (atmospheric drag and orbit lifetime) and L4 (TLEs, SGP4 and
  ground tracks), each with a sources file and a verification record.
- `lectures/pipeline/renderslot.sh`: runs at most two heavy render jobs at
  a time.

### Fixed

- The lecture take check compared spelled acronyms ("TLE", "QR") with a
  matrix-symbol reading ("matrix T, L E"), so every sentence with an
  acronym got false warnings and a worse take could be kept.
- Narration respelling so the voice says "osculating" (it said
  "oscillating").
- M04 L4 lesson: Vallado p. 170 is in section 3.4.4, not 3.4.3.

## [0.3.0] - 2026-12-09

### Added

- Video lectures for Module 3 (L1 the two-body problem, L2 classical
  orbital elements, L3 Kepler's equation and propagation, L4 frames and
  time) and M04 L1 (Cowell's method and the J2 acceleration), each with a
  sources file and a verification record.

### Fixed

- Narration respellings so the voice says precession, nutation, sidereal,
  apoapsis, oblate and perifocal correctly (it said "procession",
  "mutation", "side real", "apopesis", "ablate", "parafocal"). The M02 L3
  video is re-rendered with them.
- M04 L1 lesson: J2 is about 400 times J3 (Vallado's constants table), not
  "almost 1000 times"; the along-track error cite now points to pp. 520
  and 747. The same ratio is fixed in interview item m04.i01.

## [0.2.0] - 2026-12-08

### Added

- Video lectures for M01 L4 (attitude kinematics) and Module 2 L2–L4
  (Euler's equations, the axisymmetric body, numerical integration), each
  with a sources file and a verification record.
- Lecture pipeline tools in `lectures/pipeline/` (fast visual check, prompt
  filler, page-number fixer for the private book index) and container
  set-up and shipping notes in `HANDOFF.md`.
- Narration respelling for "coning".

### Fixed

- M01 L4 lesson cites the correct book section.
- M02 L3 lesson lists the three rotations without implying an order.

## [0.1.0]

- Untagged baseline at the commit "chore: autonomous workflow rules and
  narrow Claude permissions".
