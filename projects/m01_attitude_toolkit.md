# M01 project — Attitude toolkit, cross-validated

**Time:** 4–6 h · **Prerequisite:** all four Module 1 lessons pass their
graders · **Result:** your first portfolio piece

## Scenario

A GNC lead asks: "Can we trust your attitude library?" A test suite you
wrote against your own understanding is not enough. You must show that the
library agrees with an **independent** tool that uses a **different**
convention, and you must document every convention difference you find.

## Tasks

1. **Cross-validate against Basilisk.** Write
   `projects/m01/test_basilisk_crosscheck.py` (your own pytest file). Use
   `Basilisk.utilities.RigidBodyKinematics`. Install Basilisk in your
   course environment with `pip install bsk` (**not** `basilisk`: that
   PyPI name is an unrelated package). Write the Basilisk version
   (`pip show bsk`) in your README. Basilisk home:
   <https://avslab.github.io/basilisk/>. Compare on ≥ 1000 random attitudes:
   - quaternion → DCM (`EP2C`) and DCM → quaternion (`C2EP`),
   - 3-2-1 Euler angles → DCM (`euler3212C`) and back (`C2Euler321`),
   - quaternion composition (`addEP`): find out which order it uses.

   Basilisk stores Euler parameters **scalar first** (module docstring:
   `help(Basilisk.utilities.RigidBodyKinematics)`). Write a small adapter.
   Do not change your library.
2. **Convention table.** In `projects/m01/README.md`, a table with one row
   per difference you found (storage order, product order, active/passive,
   angle ranges). For each: how you detected it, and the adapter.
3. **Gimbal lock note.** One plot and three sentences: your
   `euler321_rates` near 90 deg pitch, and why quaternions avoid it.
4. **Integrator study.** From the L4 "See it" cell: error versus `dt` for
   forward Euler and RK4 (log-log), the measured slopes, and the norm
   drift. State which integrator you would fly at 100 Hz, and why.
5. **One-page write-up** (portfolio): problem, approach, verification,
   results, what you would do next. Plain language, one figure.

## Acceptance criteria

- [ ] Cross-check tests pass: max element error ≤ 1e-12 for DCMs, quaternions
      equal up to sign to ≤ 1e-12.
- [ ] Every convention difference in the table has a test that would fail
      without the adapter.
- [ ] Slopes measured, within ±0.3 of the theoretical order.
- [ ] The write-up fits one page and has no unexplained symbols.

## Review

When all boxes are ticked, review the project yourself, offline: for each
acceptance criterion, write down the evidence (file and line, test output,
plot) in a short `projects/m01/REVIEW.md`, and mark each one met, partly
met or not met. The project does not gate the next module; the module
exam does (`gnclab exam m01`). Optional: with Claude Code, run
`/examine m01 project` for an outside review that points to weaknesses
but does not fix them.
