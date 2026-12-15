# M07 lab — Attitude hold on the test stand

**Time:** 3–5 sessions of 2–3 h · **Prerequisite:** the Module 7 project
(design verified in simulation), your Module 6 estimator running on the
flight controller · **Hardware:** see `hardware/drone.md`

## Goal

Run your own rate and attitude loops on the flight controller. First on a
1-DOF hinge stand (roll only), then on a 3-DOF ball-joint stand (full
attitude, no translation). Compare the measured step responses with your
simulation model and update the model where it is wrong.

## Safety rules (read before every session)

1. **Props off** for all bench work: firmware, logging, motor direction,
   mixer sign checks (PX4 gives the same warning for its actuator tests:
   PX4 Guide, "Actuator Configuration and Testing"). Props go on only when the drone is fixed to a stand.
2. **Kill switch first.** At the start of every session, arm with props
   off and test that the RC kill switch stops all motors at once. No kill
   switch, no test.
3. **First power-up.** Before the first battery, measure with the
   multimeter that there is no short between the battery pads. Do the
   first powered tests with props off. Start with a low throttle cap in
   firmware (for example 30 % of full thrust).
4. **Clear zone.** Nobody within prop reach; eye protection; the stand is
   screwed or clamped to a heavy base.
5. **Failsafe.** On RC link loss, on an estimator fault, or on a tilt
   beyond a limit (for example 45° on the hinge stand; on the 3-DOF stand,
   5° less than the stand's mechanical limit), the firmware cuts the
   motors. Use tilt, not total attitude error: a large yaw command must not
   trip it. Test each failsafe with props off.
6. **LiPo care.** Charge in the safety bag, never unattended, never use
   damaged cells. Log the battery voltage, and check in your data whether
   the thrust per command changes as the voltage falls.

## Stage 0 — bench, props off

- Check the motor numbering, spin directions and the mixer signs against
  `mixer_matrix` (motor 1 front-right counter-clockwise, and so on). A
  small roll command must speed up the motors on the side that should go
  up. Write down how you checked each sign.
- Before the first props-on run, check that each motor has the prop type
  (CW or CCW) that matches its spin direction. Props-off checks cannot
  find a swapped prop.
- Log gyro, attitude estimate, rate commands, motor commands and loop
  timing at the full rate. Confirm the loop rate and its jitter.

## Stage 1 — 1-DOF hinge stand (roll)

1. **Identify the plant.** With only a low-gain P rate loop closed (no I
   term), apply
   small torque steps and doublets through the mixer. Fit $J_x$ and the
   motor time constant from the logged rate response. Compare with your
   project values.
2. **Rate loop.** Start with low gains (half of your design). Raise them
   in small steps (the PX4 tuning guide also starts from low gains and
   raises them slowly). At each step record short rate doublets (for example
   +100/−100 deg/s, at most 0.15 s each), after you have checked the stand
   travel and the failsafe limit, and compare rise time and overshoot with the simulation of
   the same loop.
3. **Attitude hold.** Close the outer loop. Record attitude steps (±10°,
   ±20°). For a disturbance, use a stick from outside the prop zone, or
   push with the motors disarmed. Check the integrator: clamp a known
   offset mass to one arm **before** arming and confirm zero steady-state
   error.
4. **Margin check (optional).** Inject a small sine or chirp on the rate
   command and estimate the loop gain at a few frequencies near the
   crossover. Compare with your Bode plot.

## Stage 2 — 3-DOF ball-joint stand

1. Repeat the rate and attitude steps on roll, pitch and yaw. If the pivot
   is not at the centre of mass, gravity makes a torque that depends on
   the tilt. Measure it and add it to your simulation model.
2. Test a combined large tilt (as far as the stand allows) and a yaw step
   at the same time. Confirm in the logs that the allocator gives up yaw
   first and that no motor command leaves its limits.
3. Test the hysteresis or sign logic: command an attitude 170–190° away
   in yaw (only if the stand allows full yaw rotation), and confirm that
   the drone takes the short way and does not chatter.

## Data analysis

For each step: plot log and simulation together, and compute rise time,
overshoot and settling time with your `step_metrics` for both. Explain
every difference larger than 20 % (inertia, motor lag, delay, pivot
offset, battery voltage). Update the simulation parameters and show the
improved match.

## Acceptance criteria

- [ ] Kill switch and failsafes tested and logged at every session.
- [ ] Mixer signs verified with props off, method documented.
- [ ] Hinge stand: rate and attitude step responses within 20 % of the
      simulation in rise time and overshoot, after the model update.
- [ ] Zero steady-state attitude error with an offset weight.
- [ ] Ball-joint stand: stable attitude hold on all axes, yaw-priority
      behaviour shown in the logs.
- [ ] A short report: model parameters before and after, plots of log vs
      simulation, and the list of open issues before tethered hover.

## Review

Add the lab report to your project review (`projects/m07/REVIEW.md`), with
your test results and your model updates. Optional: with Claude Code, run
`/examine m07 project` and bring the lab report; it asks about both.
