# M06 drone lab — Your MEKF on the flight controller

**Time:** 8–12 h over 1–2 weeks · **Prerequisite:** the M06 project meets its
acceptance criteria (your `projects/m06/REVIEW.md`); the IMU bring-up of Modules 3–4 works (fixed-rate
reading and USB logging) · **Hardware:** flight controller, debug probe,
USB cable. **Props off** for the whole lab.

## Goal

Port your Python MEKF to C, run it on the flight controller at the IMU
rate, and stream the estimate. Prove that the C filter and the Python
filter give the same answer on the same data (**back-to-back test**), and
measure the timing budget of every step.

## Safety and setup

- Follow `hardware/drone.md`. **No propellers** at any time in this lab.
  The motors stay disarmed; the ESCs may stay unpowered.
- Battery only when needed; USB power is enough for the flight controller.
- Check the kill switch at the start of every session, as always, even
  though nothing should spin.

## Magnetometer

The bill of materials (`hardware/drone.md`) lists the magnetometer as a
small I2C breakout (QMC5883L) on the flight controller's SDA/SCL pads.
Options:
1. That magnetometer on I2C. Mount it as far from the battery lead and
   the motors as the small frame allows, for example on top of the
   canopy: currents and motors make local fields that the magnetometer
   also measures (M&C §4.5). Calibrate it on the drone, with the
   battery fitted.
2. No magnetometer: run the 6-state MEKF with gyro and accelerometer only.
   Yaw is then unobservable, because gravity alone leaves the rotation
   about the vertical free (M&C §5.1). Use your project Task 5 result for
   the bias states. Show the yaw variance growth on board.

Write down which option you use. The acceptance criteria hold for both;
for option 2, compare yaw only over short windows.

## Stages

### Stage 1 — Design for the target (desk)

- Choose the numeric type (single or double precision). Check in the
  reference manual of your MCU which precision its FPU supports in
  hardware. Write down which quantities need care in single precision
  (quaternion normalisation, covariance symmetry, small time steps in
  $Q_d$).
- Fix the sizes: 6×6 covariance, 3×6 $H$, 3×3 innovation covariance. No
  dynamic memory. Write the few matrix routines you need (multiply,
  transpose, 3×3 solve or inverse via Cholesky). No general-purpose
  library is required.
- Decide the schedule: propagation at the gyro rate (e.g. 500 Hz–1 kHz),
  accelerometer and magnetometer updates at a lower rate (e.g. 50–100 Hz).

### Stage 2 — Port and unit-test on the PC

- Write the C filter in its own files (`mekf.c`, `mekf.h`) so it compiles
  both for the PC and for the flight controller.
- On the PC, call the C functions from Python (ctypes or a small
  command-line program that reads a CSV log and writes a CSV of
  estimates). Compare one propagation and one update with your Python
  functions on random inputs.

### Stage 3 — Back-to-back test on logged data

- Record a log on the flight controller: raw gyro, accelerometer,
  magnetometer samples with time stamps, while you move the drone by hand
  (all three axes, some fast turns), 2–5 min.
- Run the log through (a) your Python MEKF and (b) the C MEKF compiled for
  the PC, with identical initialisation and tuning. Then (c) run the C
  MEKF on the board in replay mode (feed it the logged samples over USB,
  or store the log in flash) and stream the estimate back.
- Compare (a), (b) and (c) sample by sample.

### Stage 4 — Live on the board

- Run the filter live from the IMU interrupt or the main loop at the
  gyro rate. Stream $\hat q$, $\hat\beta$, $\operatorname{diag}(P)$ and
  the innovations at a lower rate (e.g. 50 Hz) over USB.
- Log raw sensor data at the same time, so you can replay the live run
  through Python afterwards and repeat the Stage 3 comparison.

### Stage 5 — Timing budget

- Measure the execution time of propagation, accelerometer update,
  magnetometer update and reset with the core's cycle counter (see your
  MCU reference manual) or a GPIO pin and an oscilloscope/logic analyser.
- Report worst case and mean over ≥ 10 000 calls, as a fraction of the
  gyro period.

## Acceptance criteria

- [ ] PC back-to-back, (a) versus (b): attitude difference ≤ 5e-4 rad
      at every sample; bias difference ≤ 1e-5 rad/s (single precision in
      C against double in Python).
- [ ] Board replay, (b) versus (c): attitude difference ≤ 1e-4 rad over the
      whole log (same C code, different compiler and FPU); any larger
      difference is investigated and explained.
- [ ] Live run: the filter runs at the planned gyro rate with no missed
      samples (count them) for ≥ 10 min.
- [ ] Timing: worst-case filter time per gyro period ≤ 30% of the period;
      a table of mean and worst case per step.
- [ ] NIS of the accelerometer and magnetometer updates on the live run,
      replayed in Python, inside the $\chi^2$ band (normalised measured
      vectors with $R = \sigma^2 I_3$: 2 DOF per unit-vector sensor, see
      the project, Task 4) at a fraction you state
      and explain.
- [ ] $\|\hat q\| - 1$ and the smallest eigenvalue of $P$ are monitored on
      board; a plot over the live run shows them healthy.

## Review

Add the plots, the timing table and the C source to your project review
(`projects/m06/REVIEW.md`); optional: bring them to `/examine m06 project`
in Claude Code as a second session. Module 7 uses
this estimator in the attitude loop on the hinge stand, so it must be
trustworthy before any propeller goes on.
