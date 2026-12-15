# M08 project — LEO rendezvous plan and tracking-pass OD

**Time:** 8–12 h · **Prerequisite:** all five Module 8 lessons pass their
graders · **Result:** a portfolio piece that looks like a flight-dynamics
work package

## Scenario

A servicing spacecraft (the chaser) is in a 350 km circular orbit,
inclination 51.6 deg. The target is in a 420 km circular orbit in the
**same plane**, 40 deg ahead in argument of latitude. The chaser has a
mono-propellant system: Isp = 220 s, wet mass 800 kg. The mission lead
asks two questions:

1. "How much delta-v and propellant does the rendezvous need, and how much
   margin do we need for execution errors?"
2. "After the next tracking pass, how well will we know the chaser's
   orbit, and can we trust that number?"

Use SI units, the two-body model and the constants of Lesson 1. State
every frame and convention you use.

## Part A — Rendezvous plan

1. **Phasing.** Plan the far-range phase with your Lesson 1 functions:
   when (or with which intermediate orbit) does the chaser start a Hohmann
   transfer so that it arrives about 5 km behind the target on the target
   orbit (on V-bar)? Give the number of phasing orbits and the burns.
   Check the plan by propagating both spacecraft with your
   `kepler_propagate` and converting the chaser to RIC with `eci_to_ric`
   at arrival.
2. **Close range.** From 5 km behind to 200 m behind (V-bar hold), then to
   20 m behind: two CW two-impulse transfers (`cw_two_impulse`). Choose the
   times of flight; justify the choice (delta-v, safety, avoid singular
   times of flight). Show one plot of the approach in the RIC frame
   (in-track horizontal, radial vertical).
3. **Model check.** Propagate the close-range transfers with the nonlinear
   two-body model (two spacecraft in ECI) and compare with CW. Report the
   arrival error and explain its size.
4. **Delta-v budget table.** One line per burn, nominal delta-v, total,
   propellant mass with the rocket equation.
5. **Monte Carlo.** Execution errors on every burn: 3 % magnitude and
   1.5 deg pointing (1-sigma per axis). After each close-range transfer,
   a correction burn removes the position error at the next hold point
   (decide how; describe it). Run N samples (justify N with
   `samples_for_zero_failures` and the percentile you report). Report the
   mean and the 99th percentile of total delta-v, and the resulting margin.
   Compare the arrival dispersion of the first CW transfer with your
   `miss_covariance` result.

## Part B — Batch OD of a simulated tracking pass

1. **Simulate** 6 hours of tracking of the chaser (before the phasing
   burn) from three ground stations of your choice: range and range rate
   every 10 s above 10 deg elevation, spherical rotating Earth
   ($\omega_E$ = 7.292115e-5 rad/s, Vallado §3.2, p. 132), noise 5 m and 5 mm/s (1-sigma). Write
   down the station positions and the seed.
2. **IOD.** Get the first guess from your Lesson 3 functions (for example
   Gibbs or Herrick–Gibbs on positions you form from the first
   measurements, or Gauss on simulated angles). State what you did.
3. **Batch OD** with `batch_ls`. Report iterations, residual rms per
   iteration, and the 1-sigma position and velocity uncertainty in RIC
   (rotate $P_0$ with $C_{RIC,N}$).
4. **Covariance realism.** Repeat the OD for at least 50 noise draws.
   Plot the NEES values against the chi-square bounds (6 degrees of
   freedom). Then add an unmodelled effect to the **truth only** (for
   example a 10 m range bias at one station, or a small constant
   along-track acceleration of 1e-7 m/s^2) and repeat. Show how the
   residual rms and the NEES reveal it.
5. **Prediction.** Propagate $P_0$ with your STM to the time of the first
   phasing burn. How large is the in-track 1-sigma there? Does it matter
   for the 5 km arrival point of Part A?

## Acceptance criteria

- [ ] The phasing plan arrives within 100 m of the 5 km point (two-body
      propagation), and every burn appears in the delta-v table.
- [ ] The CW versus nonlinear comparison is reported with a one-sentence
      explanation.
- [ ] The Monte Carlo uses a fixed, recorded seed and a justified N; the
      linear and sampled 1-sigma arrival errors agree within 10 %.
- [ ] Batch OD converges from the IOD guess; final normalised rms is
      between 0.8 and 1.2 with the correct noise model.
- [ ] Mean NEES over the noise draws is within the 95 % chi-square
      interval for the number of draws (Chen et al., arXiv:1807.08855,
      §II); the biased case is clearly flagged.
- [ ] A two-page write-up: problem, conventions (frames, axes, units),
      method, verification, results, limitations (no J2, no drag, no
      navigation errors in the Monte Carlo), next steps.

## Review

When all boxes are ticked, review the project yourself, offline: for each
acceptance criterion, write down the evidence (file and line, test output,
plot) in a short `projects/m08/REVIEW.md`, and mark each one met, partly
met or not met. The project does not gate the next module; the module
exam does (`gnclab exam m08`). Optional: with Claude Code, run
`/examine m08 project` for an outside review that points to weaknesses
but does not fix them.
