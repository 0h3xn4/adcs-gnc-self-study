# M10 project — SIL and flight-code verification campaign

**Time:** 6–10 h · **Prerequisite:** all four Module 10 lessons pass their
graders · **Result:** a verification package for your quadrotor GNC: a
requirements table, a traced test suite, a Monte Carlo campaign with
confidence bounds, C flight code tested back-to-back, and a short
ECSS-style test report

## Scenario

Your team wants to fly the hover controller on the real drone (lab
`labs/m10_autonomous_hover.md`). The safety reviewer asks three questions:

1. "Which requirements does the GNC meet, and how do you know?"
2. "Is the C code on the flight controller the same as the design you
   simulated?"
3. "How sure are you, given that the real drone is not the nominal one?"

You answer with evidence, not with one nice plot.

## Tasks

1. **Requirements.** Write 6–10 requirements for take-off, hover, landing
   and the flight code. Each has an id, one measurable limit, its
   conditions, and a verification method (test, analysis, review of
   design, inspection). Include at least: hover hold, step response, tilt
   limit during manoeuvres, attitude-estimate error, no rotor saturation
   in hover, C/Python equivalence, no dynamic allocation, no NaN output.
2. **Scenarios.** Extend your SIL (in `projects/m10/`, your own files) with
   a take-off from the ground ($z = 0$), a hover, and a landing with a
   touchdown-speed limit. Use your own vertical reference (Module 9 if you
   like). Keep the Lesson 2 loop architecture.
3. **Traceability.** Write the tests as pytest functions, each tagged
   with the requirement ids it verifies. Build the matrix with your
   `trace_matrix` and show zero gaps and zero orphans.
4. **C in the loop.** Run your SIL a second time with the rate PID and the
   complementary filter replaced by your `gnc.c` (through `ctypes`).
   Compare the two runs (same seed): give the maximum difference of every
   logged state and explain its size.
5. **Monte Carlo.** At least 300 dispersed runs (mass, inertia, motor
   constants per motor, gyro and accelerometer bias, noise seeds). Choose
   and justify the dispersion ranges (datasheets, your Module 5 lab).
   For each requirement: pass count, Clopper–Pearson 95 % interval, and
   the worst run. Analyse every failure: which parameters, which
   mechanism. If a change to the design fixes it, rerun the **whole**
   campaign.
6. **Sensitivity.** One plot of the hover error against the parameter
   that matters most. Say which one it is and why (physics, not only
   statistics).
7. **Test report** (`projects/m10/test_report.md`, at most 4 pages): use
   the structure of Lesson 4 (ECSS-E-ST-10-02C Annex C: introduction,
   applicable and reference documents, definitions, test results,
   anomalies, conclusions).
   State versions (commit hash), seeds and tool versions. State clearly
   what the SIL does **not** verify.

## Acceptance criteria

- [ ] Every requirement has an id, a limit, conditions and a method.
- [ ] The traceability matrix has no gaps and no orphans.
- [ ] C-in-the-loop and Python SIL agree; the difference is quantified and explained.
- [ ] Campaign: ≥ 300 runs, reproducible from (seed, run index); every
      failure analysed in the report.
- [ ] Each requirement checked by the Monte Carlo campaign has a pass
      count and a 95 % Clopper–Pearson interval; the claim in the conclusion follows from
      the interval, not from the pass fraction alone.
- [ ] The report separates verification (in the model) from validation
      (against the real drone) and lists the model's known limits (no drag,
      no motor lag, no ground effect, ...).

## Review

When all boxes are ticked, review the project yourself, offline: for each
acceptance criterion, write down the evidence (file and line, test output,
plot) in a short `projects/m10/REVIEW.md`, and mark each one met, partly
met or not met. The project does not gate the next module; the module
exam does (`gnclab exam m10`). Optional: with Claude Code, run
`/examine m10 project` for an outside review that points to weaknesses
but does not fix them.
