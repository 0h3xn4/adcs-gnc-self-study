# M07 project — Cascaded attitude controller for the drone, verified in simulation

**Time:** 8–12 h · **Prerequisite:** all five Module 7 lessons pass their
graders · **Result:** a requirements-driven controller design with a
verification report, ready for the test stand (`labs/m07_attitude_test_stand.md`)

## Scenario

Your quadrotor needs an attitude controller before it may leave the test
stand. A GNC lead asks: "Show me the requirements, show me the design, and
show me evidence that the design meets each requirement, including when
motors saturate." The answer is a small design package, not a tuned
script.

## Vehicle model (use your own numbers if you have them)

Take the values from your own drone (`hardware/drone.md`). If you have not
measured them yet, use these placeholders and say so in the report:

| Parameter | Value |
| --- | --- |
| Mass | 0.6 kg |
| Inertia | diag(3.0e-3, 3.0e-3, 5.5e-3) kg m² |
| Arm length | 0.125 m |
| Yaw coefficient k_yaw | 0.016 m |
| Motor thrust range | 0.3–6.0 N per motor |
| Motor time constant | 0.02–0.04 s |
| Controller rate | 500 Hz rate loop, 250 Hz attitude loop (or your own choice) |
| Gyro noise | from your Module 4 Allan variance, else 0.005 rad/s (1σ) per sample |

## Tasks

1. **Requirements.** In `projects/m07/README.md`, write 6–10 numbered,
   testable requirements. Each has a value and a verification method
   (analysis, simulation, test). Cover at least: rate-loop and
   attitude-loop crossover, gain and phase margins at the plant input,
   sensitivity peak, attitude step response (rise time, overshoot,
   settling time), disturbance rejection (for example a constant 0.02 N m
   torque from a centre-of-gravity offset), behaviour under motor
   saturation, and robustness to the motor time constant over its range.
2. **Design.** Roll, pitch and yaw: PI (or PID) rate loops and P attitude
   loops, tuned with your `tune_cascade`. Explain the bandwidth ratio and
   the PI zero location. Add a rate-command limit and anti-windup. Use the
   quaternion error with `sign(dq4)` for the attitude loop. Since
   `dq = q ⊗ q_ref^-1` is "current minus reference" and `dq_v ≈ dθ/2`
   (M&C §6.2.1 and §7.2), the
   outer law is `omega_cmd = −2 k_att sign(dq4) dq_v`: without the factor 2
   the outer crossover halves, and with the wrong sign the loop diverges.
3. **Linear verification.** For each axis: Bode plots with margins (your
   `loop_margins`, cross-checked with `control.margin`), $M_s$, step
   responses with `step_metrics`. Include the sample-and-hold and
   computation delay (at least one sample) in the loop and report how much
   phase margin it costs.
4. **Discrete implementation.** Implement the rate PI with your `PID`
   class at the controller rate. Show that the discrete loop matches the
   continuous design (step responses overlaid).
5. **Nonlinear verification.** Simulate the full rigid body (your
   `simulate_attitude`) with mixer, `allocate`, motor lag and limits, gyro
   noise and the controller at its real rate. Run at least: small steps
   (10°) on each axis; a large tilt recovery (60° roll and 30° pitch at
   once); a yaw step during full roll authority use (show the yaw
   priority); a constant disturbance torque; a sweep of the motor time
   constant. Report each requirement as pass/fail with the number.
6. **Allocation trade study.** Compare your fixed-thrust allocator with a
   thrust-shifting one (it moves the collective thrust to make room for
   roll/pitch, as PX4's "Airmode" does) at low throttle: which keeps roll
   authority? What is the cost? One plot, one paragraph.
7. **One-page summary** (portfolio): requirements table with pass/fail,
   the key plots, open risks, and what the test stand must confirm.

## Acceptance criteria

- [ ] Every requirement has a number, a method, and a pass/fail result.
- [ ] Margins are computed at the plant input with the sample delay
      included; your numbers agree with `control.margin` to 1e-3.
- [ ] Rate-loop crossover at least 3× the attitude-loop crossover; phase
      margin ≥ 45° and gain margin ≥ 6 dB on every loop (or a documented
      reason why not).
- [ ] Nonlinear runs show no unwinding, no integrator windup, and motor
      thrusts always inside their limits.
- [ ] The disturbance case reaches zero steady-state attitude error.
- [ ] The report states which parameters are placeholders and which are
      measured.

## Review

When all boxes are ticked, review the project yourself, offline: for each
acceptance criterion, write down the evidence (file and line, test output,
plot) in a short `projects/m07/REVIEW.md`, and mark each one met, partly
met or not met. The project does not gate the next module; the module
exam does (`gnclab exam m07`). Optional: with Claude Code, run
`/examine m07 project` for an outside review that points to weaknesses
but does not fix them.
