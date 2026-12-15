# M02 project — Tumbling-spacecraft simulator, validated

**Time:** 5–7 h · **Prerequisite:** all four Module 2 lessons pass their
graders · **Result:** your second portfolio piece

## Scenario

A launch vehicle upper stage has released a small spacecraft. The
separation left it tumbling. Operations ask: "How does it move in the next
hours, and can we trust your simulator?" You build a torque-free
rigid-body simulator and prove that it is right **before** anyone uses it:
against a closed-form solution, against conservation laws, and against
a known instability.

## Tasks

1. **Simulator.** In `projects/m02/sim.py`, a small command-line or
   function interface around your `workspace/m02_dynamics.py`: inputs
   $I$ (full 3×3), $q_0$, $\boldsymbol\omega_0$, duration, step; outputs
   the time history of $q$, $\boldsymbol\omega$, $\mathbf H_N$ and $T$, saved
   to a file (`.npz` or `.csv`). No copy of your library code: import it.
2. **Analytic validation.** In `projects/m02/test_validation.py` (your own
   pytest file): for one oblate and one prolate axisymmetric body, compare
   the simulated $q(t)$ and $\boldsymbol\omega(t)$ with your closed form
   (`axisym_attitude`, `axisym_omega`) over at least 1000 s. Also check the
   precession rate and the nutation angle measured from the simulation.
3. **Conservation study.** Error and drift ($\delta H$, $\delta T$) versus
   step size for an asymmetric tumbling body, on a log-log plot. Measure the
   slopes. Use `richardson_error` and `step_for_tolerance` to choose the
   step for an attitude error below 1e-6 rad after one hour. Then show
   that the chosen step meets it.
4. **Intermediate-axis demo.** Spin about the major, intermediate and minor
   axes with a 1e-4 rad/s perturbation. One figure with the body rates.
   Measure the growth rate of the perturbation for the intermediate axis
   and compare it with $\sqrt{-k}$ from `spin_k`. Show that $\mathbf H_N$ stays
   fixed during the flips.
5. **Optional: Basilisk cross-check.** Run the same asymmetric case with
   the spacecraft dynamics of Basilisk, an open-source astrodynamics
   simulation framework (Gupta 2026, arXiv:2605.12443), torque-free and
   without gravity. Install it with `pip install bsk` (**not** `basilisk`:
   that PyPI name is an unrelated package). Compare attitude and rates after 600 s. Find out from
   the Basilisk documentation which attitude parameters and conventions it
   uses. Write the adapter, and document every convention difference in a
   table, as in the Module 1 project.
6. **One-page write-up** (portfolio): problem, model, verification
   evidence (analytic, conservation, convergence, stability), what the
   simulator does **not** model (orbit, gravity gradient, flexibility,
   fuel slosh) and how you would add the gravity-gradient torque.

## Acceptance criteria

- [ ] Analytic comparison: attitude error ≤ 1e-8 rad and rate error ≤ 1e-10 rad/s
      over 1000 s, for both bodies, with the step you state.
- [ ] Measured precession rate and nutation angle agree with the closed form to 1e-6 (relative).
- [ ] Error slope within ±0.3 of 4; drift slopes ($\delta H$, $\delta T$) at least 3.7
      (they can be steeper, see L4), fitted where the values are well above
      round-off; drift plot has labelled axes and units.
- [ ] The chosen step meets 1e-6 rad after one hour, and the Richardson
      estimate is within a factor 2 of the true error.
- [ ] Intermediate-axis growth rate within 5 % of $\sqrt{-k}$; $\|\mathbf H_N(t) - \mathbf H_N(0)\| / \|\mathbf H_N(0)\| \le$ 1e-8.
- [ ] The write-up fits one page and has no unexplained symbols.

## Drone prep (no flying)

No drone lab in this module. Use the spare evenings for two things:

1. **Order the parts** in the bill of materials of `hardware/drone.md`
   (everything except the Module 9 sensors). Check current listings.
2. **Assemble the frame**: arms, motors, 4-in-1 ESC and flight controller
   mounting. Keep the **props off**: never connect a battery while props
   are mounted. Do not fly. Module 3 starts the bring-up (reading the IMU
   at a fixed rate).

## Review

When all boxes are ticked, review the project yourself, offline: for each
acceptance criterion, write down the evidence (file and line, test output,
plot) in a short `projects/m02/REVIEW.md`, and mark each one met, partly
met or not met. The project does not gate the next module; the module
exam does (`gnclab exam m02`). Optional: with Claude Code, run
`/examine m02 project` for an outside review that points to weaknesses
but does not fix them.
