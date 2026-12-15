# M05 project — A consistent tracking filter, proven by Monte Carlo

**Time:** 5–8 h · **Prerequisite:** all four Module 5 lessons pass their
graders · **Result:** a portfolio piece that shows you can tune a filter
and **prove** that it is consistent

## Scenario

A range-safety team tracks a target with a ground sensor. The sensor
gives noisy 2-D positions at 1 Hz. The team asks three questions:

1. Can your filter's covariance be trusted? Show it, do not claim it.
2. What happens if the process noise is tuned wrong?
3. After the event, how much better does a smoother reconstruct the
   track, and how does a batch fit compare?

## Setup

- Truth: 2-D constant-velocity model, state `[x, y, vx, vy]`, continuous
  white-noise acceleration with PSD `q_true = 0.05` m²/s³ per axis, built
  with your `cv_model(dt, q, dim=2)`. `dt = 1` s, 120 steps.
- Initial truth drawn from `N(x0_hat, P0)` with `x0_hat = [0, 0, 10, 5]`
  (m, m/s) and `P0 = diag(100, 100, 4, 4)`.
- Measurements: `z = [x, y] + v`, `v ~ N(0, R)`, `R = diag(25, 25)` m².
- Use only your own `workspace/m05_estimation.py` for the filter,
  smoother, noise models and bounds. scipy and numpy for plots and
  bookkeeping only.

## Tasks

1. **Simulator.** `projects/m05/sim.py`: one function that returns truth
   and measurements for a given seed. Different seeds give independent
   runs (noise **and** initial state).
2. **Consistency, correct tuning.** 100 Monte Carlo runs with the filter's
   `q = q_true`. Plot the average NEES (4 dof) and the average NIS (2 dof)
   over time with your `chi2_bounds` (alpha = 0.05). Report the fraction
   of time steps inside the bounds.
3. **Wrong tuning.** Repeat with the filter's `q` set to `q_true / 100`
   and `100 q_true`. Plot the same figures. Explain each failure in two
   sentences: what NEES and NIS show, and what the position error does
   compared with the filter's 2-sigma.
4. **Filter versus smoother versus batch.**
   a. Run your `rts_smoother` on every run. Plot the RMS position error
      over the 100 runs versus time for filter and smoother.
   b. Batch least squares: for a truth with `q_true = 0` (straight-line
      motion), fit the initial state with your `wls` from all 120
      measurements (and the prior as a pseudo-measurement). Show that the
      filter run with `Q = 0` gives the same final estimate to 1e-8, and
      that the smoother gives the batch estimate at **every** step.
   c. With `q_true = 0.05` again, fit a straight line (batch, no process
      noise) to all data. Compare its RMS error with the smoother's.
      Explain the difference with one sentence about model error.
5. **Observability check.** Replace the position measurement by a velocity
   measurement (`H = [0 0 1 0; 0 0 0 1]`). Compute the rank of your
   observability matrix and show what happens to the position covariance
   and the position error over 120 steps.
6. **One-page write-up** (portfolio): problem, model, tuning, evidence of
   consistency, the mis-tuning lesson, filter vs smoother vs batch. Plain
   language, at most three figures.

## Acceptance criteria

- [ ] Correct tuning: at least 85 % of the time steps have average NEES
      and average NIS inside the 95 % bounds (100 runs). (The expected
      value is 95 % by construction of the bounds; one seed set can land
      lower by chance. Report the fraction for two independent seed
      sets.)
- [ ] `q_true / 100`: average NEES above the upper bound for most of the
      second half of the run, and the write-up names the mechanism
      (gain too small, overconfident covariance).
- [ ] `100 q_true`: average NEES below the lower bound, and the write-up
      says why that is a problem even though the errors are small.
- [ ] Smoother RMS position error ≤ filter RMS at every step (both
      averaged over the runs); equal at the last step.
- [ ] Batch equivalence shown numerically (task 4b) with the tolerances
      above.
- [ ] Velocity-only case: rank 2 reported, and the position standard
      deviation shown not to converge.
- [ ] All results reproducible from one script with fixed seeds.

## Review

When all boxes are ticked, review the project yourself, offline: for each
acceptance criterion, write down the evidence (file and line, test output,
plot) in a short `projects/m05/REVIEW.md`, and mark each one met, partly
met or not met. The project does not gate the next module; the module
exam does (`gnclab exam m05`). Optional: with Claude Code, run
`/examine m05 project` for an outside review that points to weaknesses
but does not fix them.
