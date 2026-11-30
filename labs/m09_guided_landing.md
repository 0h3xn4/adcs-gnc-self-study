# M09 lab — Altitude hold and guided landing on the drone

**Time:** 3–4 sessions of 2–3 h · **Prerequisite:** Module 7 attitude
hold passes on the ball-joint stand and in tethered hover; Module 9
Lesson 2 grader passes · **Hardware:** see `hardware/drone.md` (Module 9
row: VL53L1X time-of-flight sensor; the optical-flow sensor is optional
here)

## Goal

Close an altitude loop on a range sensor, then fly a **guided descent and
landing** whose vertical reference comes from your Lesson 2 time-to-go
polynomial law, running on the flight controller.

Only the vertical channel is guided in this lab. Your Module 7 attitude
controller holds the drone level. Horizontal drift is limited by the tether
(and by optical flow, if you have it working).

## Safety rules (read before every session)

- All `hardware/drone.md` rules apply. Kill switch tested at the start of
  every session. LiPo in its bag when charging.
- **Indoors, tethered,** over a soft surface, with a clear area of at least
  3 m × 3 m. Nobody inside the tether radius.
- Props **off** for every bench stage. Props on only for stages 3–5.
- A software **altitude ceiling** (for example 1.5 m): if exceeded, command
  a gentle descent. A **descent-rate limit**: if the vehicle sinks faster,
  increase thrust (clamp the commanded descent rate); never cut throttle
  when the descent is already too fast. Test both on the bench first.
- Sensor fault (no new range sample for 100 ms, or an out-of-range value):
  switch to a fixed, gentle descent throttle and land. Test it by covering
  the sensor on the bench.
- One change per flight. Log everything.

## Stages

### Stage 1 — Range sensor bring-up (bench, props off)

1. Mount the VL53L1X pointing down, away from props and legs. Read it over
   I2C at a fixed rate (check the datasheet for the rate and range of the
   mode you choose).
2. Correct for tilt with your Module 6 attitude estimate:
   $h = d\cos\phi\cos\theta$ (roll $\phi$, pitch $\theta$).
3. Fuse range and accelerometer in a 2-state vertical Kalman filter
   (altitude, vertical speed), accelerometer as input. Reuse Module 5.
4. Log 60 s at rest and 60 s of hand-held up/down motion.

**Accept:** range noise standard deviation measured and written down; the
filter's vertical speed has no visible lag against a numerical derivative
of the range at hand-motion speeds; tilt correction verified at 20 deg.

### Stage 2 — Software-in-the-loop (PC)

Write a 1-D vertical model: $\ddot h = \frac{T}{m} - g$ with a first-order
motor lag (time constant from your Module 7 logs), range noise from
Stage 1 and a thrust bias of ±5 %. Run your C (or Python port) guidance
and altitude code against it.

**Accept:** the guided descent from 1.2 m lands with touchdown speed
below 0.3 m/s in 100 of 100 runs with random bias and noise.

### Stage 3 — Altitude hold (tethered hover)

PID (or LQR) altitude loop on the filtered altitude, output a collective
thrust command around hover thrust. Hold 0.8 m for 30 s.

**Accept:** altitude error RMS below 5 cm and peak below 15 cm over 30 s;
no oscillation growing over time; step 0.8 → 1.0 m settles in under 3 s.

### Stage 4 — Guided descent (tethered)

From a hover at $h_0 \approx 1.2$ m, run your vertical ZEM/ZEV law at the
guidance rate (for example 50 Hz) with target $h_f = 0.05$ m,
$v_f = -0.1$ m/s and a chosen $t_f$ (start with 6 s). The guidance output is
the **thrust** acceleration (gravity is already inside ZEM/ZEV, as in
Lesson 2). Multiply it by the mass for the feed-forward thrust. Add $g$
only if you run the law with $g = 0$. Keep the altitude loop of Stage 3 as feedback
around the guided reference. Freeze the command when $t_{go} < 0.5$ s and
hand over to a constant slow descent until contact.

**Accept:** five descents in a row with altitude tracking error below
10 cm, no saturation of the thrust command, and the command history
matching your SIL run in shape.

### Stage 5 — Guided landing

Same as Stage 4, but land: detect touchdown (range below a threshold plus
vertical speed near zero, or a thrust/accelerometer signature) and ramp the
motors down.

**Accept:** five landings in a row with touchdown speed below 0.3 m/s (from
the filter log), no bounce, and motors off within 1 s after contact.

## Deliverables

- `labs/m09/` (your own folder): firmware commit hash, flight logs, and a
  short report with one plot per stage (altitude, reference, command).
- A comparison of SIL and flight: what did the model miss?

## Review

Run `/examine m09 project` after the project, and bring this lab report
along. The examiner asks about your test results and safety choices.
