# M10 lab — HIL, then autonomous take-off, hover and landing

**Time:** 4–6 sessions of 2–3 h · **Prerequisite:** Module 10 project
done (SIL campaign passes); Module 7 attitude hold passes on the
ball-joint stand and in tethered hover; Module 9 lab altitude hold passes
· **Hardware:** see `hardware/drone.md` (Module 10 row: all parts,
including the time-of-flight and optical-flow sensors) · **Result:**
the drone takes off, hovers and lands by itself with **your** estimator
and **your** controller, and you can show how well your simulator
predicted it

## Goal

Move the flight code of Lesson 3 and your cascade of Lesson 2 onto the
flight controller. First test it in **hardware in the loop** (HIL)
against your Python 6-DOF simulator. Then fly it, tethered, and compare
the flight logs with the simulation of the same manoeuvre.

## Safety rules (read before every session)

- All `hardware/drone.md` rules apply. Test the kill switch at the start
  of every session. Charge the LiPo in its bag, never unattended.
- **Props off** for stages 1–2. Stage 3: props on only with the frame
  clamped to the thrust stand and nobody in the prop plane. Props on in
  flight only for stages 4–6.
- Flights **indoors, tethered**, over a soft surface, in a clear area of at
  least 3 m × 3 m. Nobody inside the tether radius. The safety pilot holds
  the transmitter with the kill switch and a mode switch back to the
  Module 7 manual attitude mode.
- The autonomous mode can only be **armed** on the ground, level, with a
  healthy estimator. It **disarms** only when control is lost or the pilot
  demands it: kill switch, or tilt above 35 deg. For the other faults a
  disarm would mean a free fall, so it switches to a fixed, gentle descent
  throttle with attitude hold and lands: altitude above a software ceiling
  (for example 1.5 m), loss of the range sensor for more than 100 ms (as in
  the Module 9 lab), or loss of the RC link. Test every one of these on the
  bench (props off) before the first flight, and log the result.
- One change per flight. Log everything. Before a session, write down
  what you expect to see.
- Check the current EU/EASA and German rules if you ever leave the
  tethered indoor setting (`hardware/drone.md`).

## Stages

### Stage 1 — Flight code on the target (bench, props off)

1. Compile your `gnc.c` for the flight controller (`arm-none-eabi-gcc`,
   the same warnings as the grader). Run it in the control loop at the
   rate you used in SIL. Measure the execution time of one loop with a
   hardware timer (worst case over 60 s).
2. Processor in the loop: send recorded IMU samples from a Module 6 log
   over USB into `gnc_cf_step` and `gnc_rate_pid_step` on the target, and
   send the outputs back. Compare with your Python functions on the PC.

**Accept:** worst-case loop time below 50 % of the period; target and PC
outputs agree within a tolerance you justify (single-precision FPU?);
no NaN for the edge inputs of the L3 grader.

### Stage 2 — HIL with the Python simulator (bench, props off)

1. Run your Lesson 1 plant in Python in real time (or slower, with a
   step-locked protocol). Each step, the PC sends simulated gyro,
   accelerometer, range and flow data to the flight controller over serial.
   The flight controller runs **its** full GNC (estimator, cascade, mixer)
   and returns four motor commands. The motors stay off.
2. Define a small binary packet with a sequence number and a checksum.
   Log the round-trip latency and every lost packet.
3. Run the hover and step scenarios of your project in HIL with the same
   seeds as in SIL.

**Accept:** HIL and SIL results agree within the tolerance you predicted;
latency measured and added to the SIL model; zero unexplained packet
losses; the safety disarm conditions trigger in HIL (inject a sensor
loss and a 40 deg tilt).

### Stage 3 — Motor and thrust check (props off for the command check, then props on with the frame clamped to a thrust stand)

Map motor command to thrust per motor (a kitchen scale under the arm
with the prop mounted, frame fixed, people clear). Fit the thrust
curve and update `f_max`, the thrust constant and the hover throttle in
the model.

**Accept:** measured hover throttle within 10 % of the model prediction,
or the model updated and the SIL campaign rerun.

### Stage 4 — Take-off and hover (tethered)

Autonomous take-off to 0.8 m along a smooth vertical reference, 30 s
hover, manual landing by the safety pilot.

**Accept:** over 30 s: horizontal position error (flow + range, or an
external reference if you have one) RMS below 0.15 m, altitude RMS below
5 cm, no growing oscillation; five flights in a row.

### Stage 5 — Autonomous landing (tethered)

Add the landing: descent along your reference, touchdown detection,
motor ramp-down (Module 9 lab).

**Accept:** five full take-off/hover/landing cycles in a row; touchdown
speed below 0.3 m/s; motors off within 1 s after contact; no intervention
by the safety pilot.

### Stage 6 — Sim versus flight

Replay each flight in your simulator: same reference, same gains, the
measured mass and thrust curve. Overlay the logs.

**Accept:** a table of the main differences (hover throttle, attitude
noise, altitude overshoot, settling time) with a physical explanation for
each, backed by a measurement. Start from the effects that the Lesson 1
model leaves out (drag, motor dynamics, rotor gyroscopic effects, ground
effect).

## Deliverables

- `labs/m10/` (your own folder): firmware commit hash, HIL and flight logs,
  and a report of at most 4 pages: one plot per stage, the safety test
  results, and the sim-versus-flight table.
- An updated test report from the project, with HIL and flight added as
  verification levels.

## Review

Add this lab report to your project review (`projects/m10/REVIEW.md`):
the HIL set-up, your safety tests and the sim-versus-flight differences.
Optional: with Claude Code, run `/examine m10 project` and bring the lab
report; it asks about these points.
