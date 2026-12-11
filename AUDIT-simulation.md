# Audit: simulation correctness (Phase 1, thread 1 of 5)

> **SPOILER WARNING.** This file names grader tests and lesson algorithm
> details. It is for the tool owner and for fix threads. A learner who has
> not finished Modules 3, 5 and 8 should not read it.

- Repository: `0h3xn4/adcs-gnc-self-study`, `main` at `0bac946`
  ("chore(release): 0.10.0 (#70)"). All 10 modules count as finished.
- Scope: simulation correctness. Equations, signs, frames, units, time
  scales, numerical behaviour, edge cases, unhandled errors, and the
  interfaces to Basilisk.
- Mode: read only. No code changed. Scratch reference implementations were
  written **outside** the repository (`/tmp`) and were not committed.
- Date: 2026-12-11.

## Summary

| Severity | Count | IDs |
|----------|-------|-----|
| critical | 0 | |
| high     | 0 | |
| medium   | 3 | SIM-1, SIM-2, SIM-3 |
| low      | 5 | SIM-4 to SIM-8 |

Outside this area: 1 finding (OUT-1, for the build/security/docs thread).

The physics is in good shape. I found no wrong equation, sign, frame, unit
or time scale in the drill answers, derivation targets, lesson equations or
"See it" simulations. The three medium findings are places where a learner
who follows the lesson text exactly gets code that a grader rejects, or
where two modules use one frame name for two different frames.

## What was checked, and how

| Area | Method | Result |
|------|--------|--------|
| Tool tests | `GNCLAB_PROGRESS_DIR=<scratch> python -m pytest tests -q` | 340 passed, 65 skipped (64 e2e tests need `GNCLAB_E2E=1`; `test_lectures` needs manim). 1 warning (gimbal lock, expected in a viz demo). |
| Drill generators (`gnclab/content/m01`–`m10`) | Recomputed every generator's answer by hand or independent script | All correct |
| Derivation targets (`gnclab/content/*`, `gnclab/derive.py`) | Checked each target; mutation tests on the numeric checker (×0.5, ×1.001, sign flips, typical wrong forms) | All targets correct; all mutations rejected |
| Lesson display equations (`lessons/*/*.md`, every `$$` block) | Read against M&C, Vallado, Curtis, NFBP conventions | All correct |
| "See it" simulations (`gnclab/viz*.py`) | Code reading, plus runs with `MPLBACKEND=Agg` | Correct; two presentation issues (SIM-7, SIM-8) |
| Basilisk interface claims (`projects/m01_attitude_toolkit.md`) | Ran Basilisk 2.12.2 (PyPI `bsk`) `RigidBodyKinematics` on 2000 random cases | `EP2C`, `C2EP`, `euler3212C`, `C2Euler321`, `addEP` all agree with the course convention to ≤ 4e-15. The brief's 1e-12 acceptance limit is feasible. |
| Graders m01, m03, m04, m08, m10 | Ran each grader against an independent scratch reference (via `GNCLAB_WS_MXX`), then against deliberately wrong variants | m01 32/32, m03 39/39, m04 40/40, m08 49/49, m10 44/44 (Python and C) pass with a correct reference. 10 wrong m04 variants and 3 wrong m10 C variants each fail. Two lesson/grader mismatches found (SIM-1, SIM-2). |
| Graders m02, m05, m06, m07, m09 | Code reading of the support files only | No finding. **Not validated against a reference implementation.** |

Not run: the e2e suite, Windows, macOS, and Basilisk spacecraft dynamics
(the optional m02 cross-check).

## Findings

### SIM-1 (medium): Gauss refinement as taught does not converge for 3 of 5 grader cases

- **Where:** `lessons/m08/L3_initial_od.md:114-118` (step 7 "Refine"),
  graders `graders/m08/test_l3_iod.py:127-133` (cases) and
  `graders/m08/test_l3_iod.py:159-164` (`test_gauss_angles`, limit 10 m).
- **Problem:** Step 7 says: use exact f and g from the current
  (r2, v2) and repeat steps 3 and 6 until the ranges stop changing. There is
  no damping and no iteration limit. With this plain fixed-point iteration,
  the MEO case (index 0), the GEO case (1) and the eccentric case (3) settle
  into a period-2 oscillation. The position error stays at 1.4e7 m,
  2.2e7 m and 3.8e6 m. The two LEO cases converge. A learner who follows
  the lesson exactly fails three grader cases and gets no pointer to the
  cause. An endless "until the ranges stop changing" loop can also hang.
  Vallado (p. 441-442) gives the same undamped loop, so the lesson is
  faithful to its source, but the grader cases expose the weakness.
- **How confirmed:** Reproduced. Scratch implementation of the lesson
  steps: cases 0, 1, 3 oscillate; the same code with the f and g
  values averaged between iterations (Curtis, Algorithm 5.6) converges in all
  five cases (error ≤ 2.4e-6 m). Each case has exactly one positive root of
  the 8th-degree polynomial, as the test comment says, so root choice is not
  the cause.
- **Proposed fix:** Add to step 7 that the plain iteration can oscillate for
  longer arcs, that Curtis Algorithm 5.6 damps it (average the old and new
  f, g), and that the loop needs an iteration cap. Optionally add a tool
  test that runs an undamped reference on the grader cases, so a future
  edit cannot silently make the lesson and graders disagree again. No
  grader change is needed.

### SIM-2 (medium): Lesson says `acos` is enough for inclination, but a grader needs more precision

- **Where:** `lessons/m03/L2_orbital_elements.md:53`;
  `graders/m03/test_l2_elements.py:156-177`
  (`test_round_trip_near_singular`, limit 1e-9 relative on r and v).
- **Problem:** The lesson says "`acos` returns [0, π]. That is enough for
  i." The near-singular round-trip test uses inclinations within about
  1e-9 to 1e-4 rad of 0 and π. Near these values `acos(h_z/h)` loses about
  half of the double-precision digits (error ~ √eps), and the round trip
  misses the 1e-9 limit. A learner who follows the lesson fails a grader
  and cannot see why. Real tools hit the same issue for near-equatorial and
  near-retrograde orbits.
- **How confirmed:** Reproduced. Scratch rv2coe with `acos` for i:
  velocity round-trip error up to 1.5e-8 (fail). Same code with
  `atan2(|h_xy|, h_z)`: all 39 m03 grader tests pass.
- **Proposed fix:** Change the sentence to say that `acos` gives the right
  range, but loses precision near i = 0 and i = π, and that the `atan2` form
  (already mentioned at line 57 for the other angles) keeps full precision.
  Alternative: relax the test for the near-singular inclinations. The lesson
  fix is better, because the precision loss is real.

### SIM-3 (medium): "LVLH" names two different frames in Module 3 and Module 8

- **Where:** `lessons/m03/L4_frames_and_time.md:145-149` (course LVLH:
  z to Earth centre, y = −h direction, M&C Eq. 2.78);
  `workspace/m08_flightdyn.py:28` ("RIC / LVLH relative frame: x = R,
  radial ...") and `gnclab/content/m08.py:10` ("RIC (LVLH/Hill) frame:
  x radial out, z along ... angular momentum").
- **Problem:** Module 3 defines LVLH as the M&C frame and says "Always write
  down which LVLH you mean." The Module 8 workspace docstring and content
  header then call the RIC frame "LVLH". The axes differ (RIC x = radial
  out; M&C LVLH z = radial in, y = −h). The Module 8 lesson itself warns
  about this well (`lessons/m08/L5_relative_motion_mc.md:20-32`), but the
  docstring the learner reads while coding does not. A learner who uses the
  m03 LVLH DCM with m08 CW states gets wrong signs. The learner then applies
  this to real rendezvous or proximity work, where a frame mix-up is a
  safety issue.
- **How confirmed:** Code reading only.
- **Proposed fix:** In both places write "RIC (Hill, Vallado RSW)" and add
  one line: "Not the course LVLH of Module 3, Lesson 4." No behaviour
  change.

### SIM-4 (low): Near-singular round-trip test reports the wrong error

- **Where:** `graders/m03/test_l2_elements.py:176-177`.
- **Problem:** The test fails if the position **or** velocity error is over
  1e-9, but the message prints only the position error. Example output:
  "round trip off by 8.1e-12 (position, relative)", which is far below the
  limit, so the learner sees a passing number in a failure message.
- **How confirmed:** Reproduced (with the `acos` variant of SIM-2).
- **Proposed fix:** Print both relative errors, and say which one is over
  the limit.

### SIM-5 (low): Exact-mode derivations reject decimal coefficients with a misleading hint

- **Where:** `gnclab/derive.py:35-36` (exact branch) and `:68-71` (hint).
  Exact items: `gnclab/content/m01.py:347`, `m02.py:488`, `m08.py:405`,
  `m08.py:410`.
- **Problem:** In exact mode, a series coefficient typed as a float (for
  example `0.041666666666666664*z` for `z/24`) gives a nonzero
  `sp.expand(given - target)`, so the answer is wrong. The hint then says
  "give the truncated polynomial, not the closed form", which is not the
  learner's error.
- **How confirmed:** Reproduced.
- **Proposed fix:** Before the comparison, detect `sp.Float` atoms in the
  given expression and print "use exact fractions such as z/24, not
  decimals". Keep the exact comparison. This changes only the message, not
  what counts as correct.

### SIM-6 (low): Numeric answer check has no angle wrap-around

- **Where:** `gnclab/answers.py:43-62` (`matches`); example
  `gnclab/content/m04.py:373-381` (`g_longitude`, answer in −180..180,
  atol 0.01 deg).
- **Problem:** If the true longitude is −179.995 deg, the answer 180.00
  (which the prompt range allows) is rejected. The same applies to any
  0..360 angle near 0/360. The chance per drill is small (about 1 in
  18 000 for `g_longitude`), but a correct learner is told "wrong".
- **How confirmed:** Code reading only.
- **Proposed fix:** Add an optional `period` argument to `matches` (and to
  `Problem`), compare `(given - expected + period/2) % period - period/2`,
  and set `period=360` on angle drills that wrap.

### SIM-7 (low): Conic explorer draws orbits through the Earth without a warning

- **Where:** `gnclab/viz_m03.py:34-86` (`conic_explorer`).
- **Problem:** At r0 = 7000 km and 0 deg flight-path angle, speed ratios
  below about 0.976 give a periapsis inside the Earth. The plot draws the
  full ellipse through the Earth disc and labels it "ellipse". Nothing tells
  the learner that the vehicle would hit the ground.
- **How confirmed:** Code reading only (periapsis radius computed for the
  slider range).
- **Proposed fix:** If the periapsis radius is less than R_E, add
  "impacts Earth" to the title and stop the trace at the surface.

### SIM-8 (low): Discretization demo plots two noise models with one `q` in different units

- **Where:** `gnclab/viz_m05.py:99-122` (`discretization_demo`, line 113).
- **Problem:** The "exact" curve uses q as a PSD (m²/s³). The
  piecewise-constant curve `q * dt**4 / 4` uses q as an acceleration
  variance (m²/s⁴). The plot shows both on one axis with "q = 1" and no
  note. The lesson text (`lessons/m05/L3_discretization.md:94-99`) explains
  the difference well, but the plot invites a direct comparison of the two
  curves.
- **How confirmed:** Code reading only.
- **Proposed fix:** Label the dashed curve "piecewise-constant model,
  σ_a² = 1 m²/s⁴ (different q meaning)", or move it to its own panel.

## Outside this area

### OUT-1 (low, for build/security/docs): No Basilisk install name; the obvious name installs an unrelated package

- **Where:** `projects/m01_attitude_toolkit.md:15-24` ("you already have
  Basilisk in your mission studio"), `projects/m02_tumbling_simulator.md:37-41`,
  `README.md:61`.
- **Problem:** The repository is about to be shared with colleagues who may
  not have Basilisk. No file says how to install it. The PyPI package
  `basilisk` (0.1) is unrelated to the AVS Basilisk framework; it pulls in
  `elasticsearch` and `redis`. The real framework is the PyPI package `bsk`
  (2.12.2 tested here). A colleague who types `pip install basilisk` gets
  the wrong package, and the m01 cross-check fails with an import error.
- **How confirmed:** Reproduced (`pip download basilisk` resolved
  `basilisk-0.1` with elasticsearch/redis dependencies; `pip install bsk`
  gave a working `Basilisk.utilities.RigidBodyKinematics`).
- **Proposed fix:** In the m01 and m02 briefs, add
  "Install: `pip install bsk` (not `basilisk`)", with a link to the
  Basilisk install page.
