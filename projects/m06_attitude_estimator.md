# M06 project — MEKF attitude estimator, from simulation to logged drone data

**Time:** 8–12 h · **Prerequisite:** all five Module 6 lessons pass their
graders · **Result:** a portfolio piece that shows estimation skill on real
sensor data

## Scenario

Your team needs an attitude estimator for a small vehicle with a MEMS gyro,
an accelerometer and a magnetometer. The flight software lead asks two
questions: "Is the filter consistent?" and "Does it work on real data, not
only on your simulator?" You answer both with evidence: Monte Carlo
consistency plots in simulation, then an offline replay of a logged drone
flight (or a hand-held test) with innovation statistics.

Everything lives in `projects/m06/`. The filter core comes from your
`workspace/m06_nav.py` (import it; do not copy it).

## Tasks

1. **Sensor model from your own data.** Take the static IMU log from
   Module 4 (or record ≥ 1 h at rest now). Compute the Allan deviation of
   each gyro axis with your `allan_deviation`. Read $\sigma_v$ and
   $\sigma_u$ (state where you read them and why). Estimate the
   accelerometer and magnetometer white noise from the same log.
2. **Simulator.** Write `projects/m06/sim.py`: a truth attitude trajectory
   (hover with small oscillations, then a few aggressive turns), your
   gyro model with the Task 1 numbers, accelerometer with linear
   acceleration during the turns, magnetometer with a hard-iron offset you
   choose. Truth must not come from your filter code (use scipy for the
   attitude).
3. **Filter.** Write `projects/m06/mekf.py`: initialise with the q-method
   from the first accelerometer and magnetometer samples; propagate at the
   gyro rate; update with the accelerometer (gravity, $\mathbf r = [0,0,1]$
   in NED) and the magnetometer. Add a gate: skip or de-weight the
   accelerometer update when $\big|\|\mathbf f_B\| - g\big|$ is large.
   Document every tuning choice.
4. **Consistency in simulation.** ≥ 50 Monte Carlo runs. Plot: attitude and
   bias errors with ±3σ bounds (one run), average NEES with the 95% and
   99% $\chi^2$ bands, and average NIS of each sensor. For a unit-vector sensor with
   $R = \sigma^2 I_3$, the filter is the same as one that measures only the
   two components perpendicular to the predicted vector (M&C §6.2.3). This
   course concludes from that result (M&C do not state it) that for a
   normalised measured vector, as here, the NIS has **2** degrees of
   freedom, not 3. Repeat with the
   accelerometer gate off and explain what changes during the turns.
5. **Observability study.** Run without the magnetometer. Show which
   states lose observability (covariance growth) and explain why in three
   sentences.
6. **Offline replay of logged data.** Replay a real log (drone on the
   bench moved by hand, or a tethered hover) through the same
   `mekf.py`. No truth exists, so show: innovation time series, NIS
   against its $\chi^2$ band, the bias estimate, and the attitude compared
   with the flight controller's own estimate if one is logged. Discuss
   every place where NIS leaves the band.
7. **One-page write-up** (portfolio): problem, sensor model, filter design,
   verification (simulation), validation (real data), limits and next
   steps. One figure for simulation, one for real data.

## Acceptance criteria

- [ ] Task 1 table: $\sigma_v$, $\sigma_u$ per axis with units, the
      Allan plot with the fitted $-1/2$ and $+1/2$ lines.
- [ ] Simulation: average NEES inside the 99% band at ≥ 90% of the time
      after the first 10 s (gate on); attitude error RMS stated in deg.
- [ ] Final gyro bias error inside ±3σ for ≥ 95% of the components over
      the Monte Carlo runs.
- [ ] The no-magnetometer run shows the yaw variance growing and says why.
- [ ] Real data: NIS of each sensor plotted with its band; the fraction
      inside the band stated; every tuning change after looking at real
      data is listed with its reason.
- [ ] The replay runs from one command: `python projects/m06/replay.py <log>`.
- [ ] The write-up fits one page and has no unexplained symbols.

## Review

When all boxes are ticked, review the project yourself, offline: for each
acceptance criterion, write down the evidence (file and line, test output,
plot) in a short `projects/m06/REVIEW.md`, and mark each one met, partly
met or not met. The project does not gate the next module; the module
exam does (`gnclab exam m06`). Optional: with Claude Code, run
`/examine m06 project` for an outside review that points to weaknesses
but does not fix them. Then go to the drone lab
`labs/m06_mekf_on_drone.md`.
