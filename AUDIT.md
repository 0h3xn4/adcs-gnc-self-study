# AUDIT: gnclab, combined findings (Phase 1)

> **SPOILER WARNING.** This file names graders, lesson algorithms and
> drill concepts. It quotes no drill answer and no derivation target. It is
> for the tool owner and the fix threads, not for a learner who has not
> finished the modules.

- **Target:** `0h3xn4/adcs-gnc-self-study`, `main` at `0bac946` (gnclab
  0.10.0). Date: 2026-12-11. All ten modules are counted as finished work.
- **Phase 1 only.** No code was changed. Phase 2 (fixes) starts only when
  Burki approves the findings.
- **Sources:** five read-only audits. Each one has the full evidence,
  reproduction steps and line references:
  - SIM: simulation correctness, [AUDIT-simulation.md](AUDIT-simulation.md)
    (branch `claude/project-thread-m6g0c1`)
  - GUI: GUI and UX, [AUDIT-gui.md](gui/AUDIT-gui.md)
    (branch `claude/project-thread-eplik6`)
  - CODE: code quality, architecture and tests, [AUDIT-code.md](AUDIT-code.md)
    (branch `claude/project-thread-id5ixu`)
  - BLD: build, dependencies, security, performance, docs,
    [AUDIT-build.md](AUDIT-build.md) (branch `claude/project-thread-5fdcw7`)
  - HF: human factors, [AUDIT-human-factors.md](AUDIT-human-factors.md)
    (branch `claude/project-thread-jxpcp2`), including the usability-test plan

  The links work in the shared project folder `audit/`, next to this
  file. On GitHub, each report is on its own branch.

## Scope note

- **There is no GUI app and no desktop app.** The program is the `gnclab`
  command line plus Jupyter lesson notebooks with ipywidgets explorers,
  run in JupyterLab in the browser. There is no installer. The README
  supports Linux and macOS, and Windows only through WSL. The lecture phone
  app is in another repository and was not audited.
- **There is no Basilisk interface in the code.** Basilisk appears only in
  the M01 and M02 project briefs, as the learner's own cross-check. The
  simulation audit ran Basilisk 2.12.2 (PyPI name `bsk`) against the course
  conventions: all five functions named in the M01 brief agree to 4e-15.
- **No wrong equation, sign, frame, unit or time scale was found** in drill
  answers, derivation targets, lesson equations or explorers (SIM). The
  correctness risks below are in checking, wording and test coverage.
- **Not run by any thread:** native Windows, macOS, real users, the
  lecture build. Graders m02, m05, m06, m07 and m09 were reviewed by code
  reading only, not run against a reference solution.

## Totals

85 source findings (SIM 8 + OUT-1, GUI 21, CODE 20, BLD 19, HF 16) were
merged into **58 findings**: **0 critical, 9 high, 22 medium, 27 low.**
Every source ID appears in the table below. CODE-11, HF-13 and HF-16
covered several separate problems, so their parts appear in more than one
row (noted in the Sources column).

Severity of a merged finding = the highest severity among its sources.
Within a severity, findings are ordered by the consequence of the error
they allow (a wrong fact learned first, then lost work, then friction).

Status values: `open`, `in progress`, `fixed (PR #n)`, `deferred`,
`won't fix`. All are `open` now. Findings that need Burki's decision are
listed in the next section.

## Needs Burki's decision

These fixes change public behaviour, a file format or layout, the
platform scope, or history. Phase 2 will not start them without a decision.

| Finding | Source | Decision needed |
| --- | --- | --- |
| AUD-02 | HF-2 | Stop tracking built notebooks in git (keep only the `.md` lesson sources, build notebooks into an untracked folder)? Changes the file layout. |
| AUD-04 | CODE-1 | Promote a concept in the review queue only when it is due (at most one box per day)? Changes review behaviour. |
| AUD-05 | HF-3 | Gate the next module on an oral exam score at or above the pass mark (7.0)? Changes `gnclab next`. |
| AUD-08 | BLD-03 | Platform scope: state "Linux, macOS, or Windows through WSL", or support native Windows (C build as `.dll`, Windows CI)? |
| AUD-09 | BLD-01 | Rewrite git history to remove the personal e-mail address from 27 commits? Needs a force push and breaks every clone. (Turning on GitHub e-mail privacy for new merges needs no decision, only your action.) |
| AUD-11 | GUI-4 | Change the meaning of `grader_done` in `state.json` to "latest run passed"? Changes the state file format. |
| AUD-33 | HF-12 | Rename `phi` (principal angle vs roll angle) in the workspace API? A conventions page alone needs no decision. |
| AUD-39 | GUI-10 | Is `skip` in a drill meant to count as wrong (box 1)? Or add a "pass, do not score" option? |
| AUD-50 | BLD-18 | Keep `progress/` (scores and examiner notes) public in this repository, move it to a private fork, or ignore it in the shared copy? |

## Ranked findings

| ID | Sev. | Title | Sources | Status |
| --- | --- | --- | --- | --- |
| AUD-01 | high | Drill checker accepts 0 or 2× the true value for small answers | HF-1 | open |
| AUD-02 | high | Lesson corrections do not reach a learner who has run the notebooks; `lessons --force` deletes notes | HF-2, GUI-6 | open |
| AUD-03 | high | 107 of 218 drill generators have no independent check of their answer | CODE-2 | open |
| AUD-04 | high | Review queue promotes on every correct answer; "retention" can show 100 % on day one | CODE-1, HF-5 | open |
| AUD-05 | high | A failed exam (for example 1.5/10) opens the next module | HF-3 | open |
| AUD-06 | high | Package docstring contains an accepted derivation answer | GUI-1, HF-10 | open |
| AUD-07 | high | Windows: Unicode output and locale-encoded files crash `check`, `status`, `status --write`, `lessons` | BLD-02, GUI-7, HF-9 | open |
| AUD-08 | high | Stated platforms (desktop app, Windows) are not what the repo supports or tests | BLD-03 | open |
| AUD-09 | high | Owner's personal e-mail address is published on every GitHub merge | BLD-01 | open |
| AUD-10 | medium | "LVLH" names two different frames in Module 3 and Module 8 | SIM-3 | open |
| AUD-11 | medium | A grader regression after a first pass is hidden; lesson stays "done" | GUI-4, HF-4 | open |
| AUD-12 | medium | Notebook cells keep running old workspace code after an edit | GUI-3, HF-7 | open |
| AUD-13 | medium | Printed "expected" value is too coarse and can itself fail; precision never stated | HF-6 | open |
| AUD-14 | medium | Slider labels lack units and frames; matrix values drawn into images | GUI-5, HF-16 (units, text in images) | open |
| AUD-15 | medium | Gauss refinement as taught oscillates for 3 of 5 grader cases | SIM-1 | open |
| AUD-16 | medium | Lesson says `acos` is enough for inclination; a grader needs more precision | SIM-2 | open |
| AUD-17 | medium | `gnclab check` has no timeout and prints nothing while it runs | CODE-5, GUI-2, HF-8, GUI-19 | open |
| AUD-18 | medium | A grader that cannot run reports "0/0 checks passed" with no reason; a non-editable install causes it | CODE-4, BLD-04 | open |
| AUD-19 | medium | A crash in the grader process (M10 C code) loses all results | CODE-6 | open |
| AUD-20 | medium | A damaged `state.json` (for example a merge conflict) stops every command; concurrent writes lose updates | BLD-10, CODE-11 (corrupt state), CODE-20 | open |
| AUD-21 | medium | Unknown, mistyped or renamed concept and lesson ids crash or dump all ids | CODE-7, GUI-11, GUI-16 | open |
| AUD-22 | medium | Running version cannot be seen; results carry no version; no tags exist | BLD-07, HF-14 | open |
| AUD-23 | medium | Lecture verification records cite scratch scripts that are not in the repo | BLD-11 | open |
| AUD-24 | medium | Onboarding documents are stale or written for the owner; no Basilisk install name (`bsk`, not `basilisk`) | BLD-12, HF-15, OUT-1 | open |
| AUD-25 | medium | Minimum dependency versions allow JupyterLab, pytest and Markdown with known vulnerabilities | BLD-05 | open |
| AUD-26 | medium | No pinned, tested dependency set; CI tests one Python on one OS | BLD-06 | open |
| AUD-27 | medium | Tool tests and CI depend on the learner's workspace staying unsolved | CODE-3 | open |
| AUD-28 | medium | End-to-end notebook test hangs or waits 600 s on widget cells; CI jobs have no time limit | BLD-08, CODE-19 | open |
| AUD-29 | medium | `main` has no branch protection; WIP commits reached `main` before | BLD-09 | open |
| AUD-30 | medium | Lecture code is never tested in CI | CODE-8, BLD-13 | open |
| AUD-31 | medium | Large untested areas in the core tool (45 % coverage) | CODE-9 | open |
| AUD-32 | low | Bode plot shows gain margin as a factor on dB axes; colour-only cues and overlapping labels in plots | HF-11, GUI-21 | open |
| AUD-33 | low | `phi` means two different angles; no single conventions page | HF-12 | open |
| AUD-34 | low | Numeric answer check has no angle wrap-around | SIM-6 | open |
| AUD-35 | low | Conic explorer draws orbits through the Earth without a warning | SIM-7 | open |
| AUD-36 | low | Discretization demo plots two noise models with one `q` in different units | SIM-8 | open |
| AUD-37 | low | Exact-mode derivations reject decimal coefficients with a misleading hint | SIM-5 | open |
| AUD-38 | low | Near-singular round-trip grader prints the wrong error | SIM-4 | open |
| AUD-39 | low | `skip` in a drill is scored as wrong without saying so | GUI-10 | open |
| AUD-40 | low | Skipped grader checks count as failures and show a raw tuple | CODE-10 | open |
| AUD-41 | low | A syntax error in the workspace prints the same traceback once per check, recorded as 0/N | GUI-8 | open |
| AUD-42 | low | Ctrl-C, EOF and bad expressions give Python tracebacks or raw parser messages | CODE-11 (EOF, parse errors), GUI-9, GUI-15, HF-13 (interrupts) | open |
| AUD-43 | low | CLI options and `exam-log` accept any value (score 42/10, module m99, `-r -5`) | CODE-12, GUI-12, GUI-13, HF-13 (exam log, counts) | open |
| AUD-44 | low | `interview`: fixed `/mock-interview m01` pointer, no visible timer, silent re-prompt | GUI-14, HF-16 (countdown) | open |
| AUD-45 | low | Polhode explorer lags about 1 s per slider step | GUI-18, HF-16 (slow explorer) | open |
| AUD-46 | low | `gnclab status` columns shift for long lesson titles | GUI-17 | open |
| AUD-47 | low | Drill prompts mix "row 3, column 1" and "element (1,3)" | GUI-20 | open |
| AUD-48 | low | Euler explorer shows scipy's raw "Gimbal lock detected" warning | BLD (outside-area note) | open |
| AUD-49 | low | Typed answers are evaluated as Python code (`sympify`) | BLD-14, CODE-13 | open |
| AUD-50 | low | Progress and examiner notes are committed to a public repository by design | BLD-18 | open |
| AUD-51 | low | `gnclab reset --yes` deletes files it did not create and can stop half-way | BLD-17 | open |
| AUD-52 | low | Dead code from retired pipelines, including a vulnerable KaTeX and an undeclared Playwright | CODE-14, BLD-15 | open |
| AUD-53 | low | Lecture scripts copy about 5,200 lines of helper code | CODE-15 | open |
| AUD-54 | low | Physical constants are copied in about 20 places | CODE-17 | open |
| AUD-55 | low | Grader helper code is copied into ten files | CODE-18 | open |
| AUD-56 | low | Test isolation from `progress/` depends on each test file (no `conftest.py`) | CODE-16 | open |
| AUD-57 | low | Every CLI command loads scipy and sympy first (about 1.2 s) | BLD-16 | open |
| AUD-58 | low | Small documentation defects (broken link, wrong CI comment, action pins) | BLD-19 | open |

## Details

Short form. "Confirmed" uses the strongest level among the sources:
reproduced, simulated, measured, or code reading. Full evidence is in the
source report.

### High

**AUD-01. Drill checker accepts 0 or 2× the true value for small answers** (HF-1)
- Where: `gnclab/answers.py:43-61` (`np.allclose`, `atol=2e-3`), default in
  `gnclab/model.py:18`.
- What: for generators with small true values, the absolute tolerance is
  larger than the answer. Answer 0 and answer 2× pass in up to 89 of 200
  cases (`m10.numerics`, `m08.monte-carlo`, `m05.process-noise`,
  `m02.gyro-stiffness`; also `m05.wls`, `m07.margins`). The learner gets
  "✓ correct" for a wrong relation and stores it as fact.
- Confirmed: reproduced. Fix: relative tolerance by default (`atol=0`),
  explicit `atol` only where the truth can be zero; a tool test that 0,
  0.5×, 2× and 10× fail for every generator and seed.

**AUD-02. Lesson corrections do not reach a learner who has run the notebooks** (HF-2, GUI-6)
- Where: 42 tracked `lessons/*/*.ipynb`; `gnclab/notebooks.py:47-51`.
- What: after a learner runs a notebook, `git pull` of a lesson fix aborts
  on local changes. `gnclab lessons` skips existing notebooks and says
  nothing; `--force` overwrites learner cells and notes with no backup.
  A corrected equation never reaches the learner.
- Confirmed: reproduced (pull of 0.10.0 over a run notebook aborts; `--force`
  deleted a learner cell). Fix (**decision**): track only the `.md` sources,
  build notebooks into an untracked folder with a source hash in the
  metadata, warn when a source changed, back up before rebuilding; list
  lesson corrections under their own CHANGELOG heading.

**AUD-03. Half of the drill generators have no independent check** (CODE-2)
- Where: `gnclab/content/m01.py`…`m10.py`; `tests/test_*.py`.
- What: 107 of 218 generators are only checked for "prompt not empty,
  answer finite" (m04 3/22, m06 3/24, m10 1/19 unchecked are the best;
  m07 24/30, m08 15/20 the worst). A wrong formula passes CI. A spot check
  of 40 found no wrong answer, so this is a test gap.
- Confirmed: measured. Fix: one independent check per generator; a meta-test
  that fails when a generator has no named test.

**AUD-04. Review queue promotes on every correct answer** (CODE-1, HF-5)
- Where: `gnclab/state.py:74-91`; label at `gnclab/progress.py:100-101`.
- What: six correct answers in one sitting give box 6 (next review in 80
  days). "Retention 10/10 (reviewed over ≥ 1 week)" can show on day one.
  Spaced repetition is defeated, and the status text is false.
- Confirmed: reproduced. Fix (**decision**): promote only when due, at most
  one box per day; make the label true; test that two same-day answers do
  not give box 2.

**AUD-05. A failed exam opens the next module** (HF-3)
- Where: `gnclab/progress.py:56-64` (`if not exams:`).
- What: any exam record of any kind and score (1.5/10 tested) moves
  `gnclab next` to the next module. The examiner skill's pass mark (7.0)
  is ignored. `status` shows no pass or fail.
- Confirmed: reproduced. Fix (**decision**): gate on an oral exam at or
  above one shared pass mark; `status` shows PASS/FAIL.

**AUD-06. Package docstring contains an accepted derivation answer** (GUI-1, HF-10)
- Where: `gnclab/__init__.py:7`.
- What: the usage example is a correct final answer for one M01
  derivation (checked with the tool's own checker). It is shown by
  `help(gnclab)`, `gnclab?` and IDE hover. This breaks the "targets are
  never shown" rule.
- Confirmed: reproduced. Fix: use `derive("m01.D1", "...")`; add a test that
  no example outside spoiler files passes `is_correct`.

**AUD-07. Windows: Unicode output and locale-encoded files crash commands** (BLD-02, GUI-7, HF-9)
- Where: output with ✓ ✗ ✅ 🟨 ⬜ █ in `gnclab/grading.py:47-49`,
  `gnclab/progress.py:72,89`, `gnclab/drills.py:41-44`,
  `gnclab/interview.py:34`; files without `encoding=` in
  `gnclab/progress.py:116`, `gnclab/notebooks.py:49`,
  `gnclab/state.py:50,59,66`, `gnclab/grading.py:39`,
  `gnclab/pytest_plugin.py:51`, `tests/test_e2e.py`.
- What: in a non-UTF-8 Windows console, `check` crashes at the first ✓
  **before** the result is recorded, and `status` crashes at ⬜.
  `status --write` cannot write `PROGRESS.md`. `lessons` fails on 2 of 42
  sources (`m02/L4_numerics.md`, `m05/L3_discretization.md`) and garbles
  the maths symbols in the other 40.
- Confirmed: simulated on Linux (`PYTHONIOENCODING=cp1252`, cp1252
  encode/decode, `-X warn_default_encoding`); not run on Windows. Fix:
  `encoding="utf-8"` on every file read and write;
  `sys.stdout.reconfigure(encoding="utf-8", errors="replace")` at CLI start;
  record before printing; Windows CI if AUD-08 chooses native Windows.

**AUD-08. Stated platforms are not what the repo supports or tests** (BLD-03)
- Where: `README.md:40,117`; `.github/workflows/tool-tests.yml:22,33`
  (Ubuntu only); `graders/m10/_support.py:316-375` (`gcc -fPIC`, `.so`,
  `ctypes`).
- What: the brief says browser and desktop app on Windows and Linux. The
  repo has no desktop app or installer and supports Windows only through
  WSL. CI never runs on Windows or macOS, so the C build and the CLI are
  untested there.
- Confirmed: code reading. Fix (**decision**): either state WSL as the
  Windows path, or support native Windows (AUD-07, `.dll` build, Windows
  CI, install steps).

**AUD-09. Owner's personal e-mail address is published on every merge** (BLD-01)
- Where: git history of the public `main`: 27 commits, every GitHub squash
  merge, newest `0bac946`. Rule against it: `CLAUDE.md:50`.
- What: GitHub uses the account's primary e-mail as author of squash
  merges. The address is not repeated here.
- Confirmed: reproduced. Fix: owner turns on "Keep my email addresses
  private" and "Block command line pushes that expose my email" in GitHub
  settings (stops new cases). Removing old cases needs a history rewrite
  and force push (**decision**).

### Medium

**AUD-10. "LVLH" names two different frames** (SIM-3)
- Where: `lessons/m03/L4_frames_and_time.md:145-149` (course LVLH, M&C);
  `workspace/m08_flightdyn.py:28` and `gnclab/content/m08.py:10` (call RIC
  "LVLH"). Fix: write "RIC (Hill, Vallado RSW)" there, plus "not the course
  LVLH of M03 L4". Confirmed: code reading. Note: `workspace/` text is tool
  work here (a docstring), not learner code.

**AUD-11. A grader regression after a first pass is hidden** (GUI-4, HF-4)
- Where: `gnclab/state.py:110-115` (`grader_done` set once, never cleared);
  `gnclab/progress.py:17-25,40`.
- What: after 10/10 then 3/10, `status` shows "✅ … grader 3/10" and `next`
  moves on. Later modules import earlier code, so a broken M01 function
  stays hidden. Confirmed: reproduced. Fix (**decision** on the
  `state.json` meaning): "done" = latest run passed, or flag "regressed";
  store version and hashes with each run; `gnclab check m01` re-runs a
  module.

**AUD-12. Notebook cells keep running old workspace code** (GUI-3, HF-7)
- Where: 20–30 lesson sources import `workspace` in the kernel (for example
  `lessons/m01/L2_euler_angles.md:137`); `gnclab/notebooks.py:20-35`.
- What: `check()` sees the new code, the "own code" plot shows the old.
  Confirmed: reproduced. Fix: the notebook builder adds `%load_ext
  autoreload` / `%autoreload 2`; one line in the README daily loop.

**AUD-13. Printed "expected" value is too coarse** (HF-6)
- Where: `gnclab/drills.py:44`, `gnclab/answers.py:64` (4 fixed decimals).
- What: in 12 generators the printed value itself fails the checker (for
  example `m03.julian-date`, `m06.wahba`, `m02.step-size`, where 2e-05 s
  prints as `0.0000 s`). Confirmed: reproduced. Fix: print with enough
  significant figures and the accepted range; state precision in prompts;
  test that the printed value passes.

**AUD-14. Slider labels lack units and frames; matrices drawn into images** (GUI-5, HF-16 part)
- Where: `gnclab/viz.py:53-62,85-87`, `gnclab/viz_m02.py:64,101`,
  `gnclab/viz_m07.py:44`, `gnclab/viz_m08.py:116-119`,
  `gnclab/viz_m09.py:89`.
- What: "angle", "x0", "wn", "t_f" with no unit or frame, next to a
  workspace in radians; other sliders use `_deg`/`_km` suffixes. Matrix
  values are rendered into the PNG (no zoom, copy or screen reader).
  Confirmed: reproduced (screenshots). Fix: descriptions with unit and
  frame; a test that every slider names a unit; print matrices as text.

**AUD-15. Gauss refinement as taught oscillates** (SIM-1)
- Where: `lessons/m08/L3_initial_od.md:114-118`; cases in
  `graders/m08/test_l3_iod.py:127-133,159-164`.
- What: the undamped refinement (as in Vallado) settles into a period-2
  oscillation for the MEO, GEO and eccentric cases; no iteration cap.
  Confirmed: reproduced. Fix: lesson text names the damped form (Curtis
  Alg. 5.6) and an iteration cap; optional tool test. No grader change.

**AUD-16. `acos` for inclination loses precision the grader needs** (SIM-2)
- Where: `lessons/m03/L2_orbital_elements.md:53`;
  `graders/m03/test_l2_elements.py:156-177`.
- What: near i = 0 and π, `acos` loses half the digits; the round-trip
  test fails. Confirmed: reproduced. Fix: the lesson recommends the `atan2`
  form for i too.

**AUD-17. `gnclab check` has no timeout and is silent while it runs** (CODE-5, GUI-2, HF-8, GUI-19)
- Where: `gnclab/grading.py:30-35` (`subprocess.run`, no `timeout`, output
  captured).
- What: a non-converging solver (a normal beginner bug) freezes the CLI and
  the notebook with no output. Even a normal run is silent for 3–4 s.
  Confirmed: reproduced. Fix: print "Running the m01.L1 grader…" at once;
  timeout (for example 60–300 s) with a message naming the check; do not
  record a timed-out run.

**AUD-18. A grader that cannot run reports "0/0 checks passed"** (CODE-4, BLD-04)
- Where: `gnclab/grading.py:22-58`, `gnclab/pytest_plugin.py:37-46` (no
  collection-report hook); `gnclab/paths.py:18`; `pyproject.toml:31`
  (ships `workspace` in the wheel).
- What: an import error in a grader, or a non-editable install
  (`pip install .`, where `repo_root()` becomes `site-packages`), gives
  "0/0 checks passed" with no reason and records 0/0. `lessons --force`
  then says "Nothing to build". Confirmed: reproduced (both). Fix: report
  collection errors as failed checks; on an empty result print pytest's
  stderr and do not record; `repo_root()` checks that `graders/` and
  `lessons/` exist and tells the user to install with `-e`; drop
  `workspace*` from the wheel.

**AUD-19. A crash in the grader process loses all results** (CODE-6)
- Where: `gnclab/grading.py:36-38`; `graders/m10/_support.py:356-380`.
- What: a segfault in the learner's C code kills pytest; `check` ends in a
  `RuntimeError` traceback. Confirmed: reproduced. Fix: run C calls in a
  child process; a clear message with the exit signal.

**AUD-20. A damaged `state.json` stops every command** (BLD-10, CODE-11 part, CODE-20)
- Where: `gnclab/state.py:46-60`; `README.md:100` ("commit it").
- What: a truncated file or git merge-conflict markers (two computers)
  make every command end in `JSONDecodeError`. A notebook and a terminal
  that write at the same time lose an update. Confirmed: reproduced
  (corrupt file); code reading (race). Fix: catch the error, name the file
  and the recovery, keep `state.json.bak`; optionally rebuild from
  `log.jsonl`; a lock around load-modify-save.

**AUD-21. Unknown, mistyped or renamed ids crash or dump all ids** (CODE-7, GUI-11, GUI-16)
- Where: `gnclab/content/__init__.py:39-51`; `gnclab/drills.py:55,64-82`.
- What: `drill m01.l1` or an unknown concept gives a `KeyError` traceback.
  A concept id in `state.json` that a later version renamed makes `review`
  crash, and `next` keeps sending the learner there: a dead end after an
  update. Lesson typos print all 42 ids. Confirmed: reproduced. Fix:
  friendly error with close matches; case folding; `review` skips unknown
  ids with a note; library code raises a normal exception, only the CLI
  exits.

**AUD-22. Running version cannot be seen; no tags** (BLD-07, HF-14)
- Where: `gnclab/cli.py:10`; `gnclab/state.py:62-66`; `CLAUDE.md:97-125`.
- What: no `--version`; events and `PROGRESS.md` carry no version and log
  times have no time zone; 0 tags and 0 releases although CHANGELOG lists
  eleven versions (sessions get HTTP 403 on the release API). Confirmed:
  reproduced. Fix: `--version`; stamp events with version and ISO time with
  offset; owner creates tags by hand on the release merge commits (list in
  BLD-07); update the release section of `CLAUDE.md`.

**AUD-23. Lecture verification records cannot be re-run** (BLD-11)
- Where: every `lectures/mNN/*.verification.md` (line 5 or 6).
- What: the records cite scratchpad scripts that are not in git. A
  reviewer cannot repeat the checks behind the lecture numbers. Confirmed:
  code reading. Fix: commit future verification scripts next to the record
  (no book text, no drill answers); mark past ones as lost.

**AUD-24. Onboarding documents are stale or written for the owner** (BLD-12, HF-15, OUT-1)
- Where: `projects/m01_attitude_toolkit.md:15-24` ("you already have
  Basilisk in your mission studio"), `projects/m02_tumbling_simulator.md:37-41`;
  `HANDOFF.md` (state of 2026-12-08); `README.md:38-44,110`;
  `docs/glossary.md` (retired course, missing `schedule.md` and
  `docs/weeks/`); `lectures/pipeline/*.md` session notes with scratch paths.
- What: a colleague cannot install Basilisk from the docs, and
  `pip install basilisk` installs an unrelated package (the real one is
  `bsk`). `HANDOFF.md` looks current but is not. The README start section
  promises a build that prints "Nothing to build". Confirmed: reproduced
  (`bsk` vs `basilisk`); file reading. Fix: "Install: `pip install bsk`
  (not `basilisk`)" in the M01/M02 briefs; a "For colleagues" README
  section (platforms, install, update); move `HANDOFF.md` to
  `lectures/pipeline/` or delete it; rewrite or archive the glossary.

**AUD-25. Minimum versions allow known-vulnerable packages** (BLD-05)
- Where: `pyproject.toml:14,17,25`.
- What: at the floors, JupyterLab has 17 advisory IDs (crafted notebook or
  Markdown XSS, token leak; fixed up to 4.6.4), pytest one (fixed 9.0.3),
  Markdown one (fixed 3.8.1). Existing environments are not upgraded.
  Today's fresh install has none. Confirmed: reproduced (`pip-audit`).
  Fix: `jupyterlab>=4.6.4`, `pytest>=9.0.3`, `markdown>=3.8.1`; `pip-audit`
  in CI or Dependabot alerts.

**AUD-26. No pinned, tested dependency set; narrow CI matrix** (BLD-06)
- Where: `pyproject.toml:9-21`; `.github/workflows/tool-tests.yml:27,38`.
- What: each install takes the newest versions of the day; CI tests only
  Python 3.12 on Ubuntu. (Unit tests pass on 3.10, 3.11 with lowest
  versions, and 3.13.) `nbclient`, used by the e2e test, is not declared.
  Confirmed: reproduced. Fix: a tested `constraints.txt` used by the README
  install; CI matrix (3.10 and newest; other OSes per AUD-08); declare
  `nbclient` for tests.

**AUD-27. Tool tests and CI depend on the workspace staying unsolved** (CODE-3)
- Where: `tests/test_m06.py:476-483`, `tests/test_m10.py:383-391`,
  `tests/test_e2e.py:39-63,93-106`.
- What: when a learner or colleague solves M06 or M10 and commits, the tool
  CI turns red. Confirmed: code reading. Fix: keep pristine stubs in the
  package and test those; run the e2e journey on a temporary copy.

**AUD-28. End-to-end notebook test hangs or waits 600 s** (BLD-08, CODE-19)
- Where: `tests/test_e2e.py:75-90` (`timeout=600` per cell);
  `.github/workflows/tool-tests.yml` (no `timeout-minutes`).
- What: widget "See it" cells sometimes never send their reply to nbclient
  (`m01/L1` cell 1, `m02/L2` cell 1 `polhode_explorer()`). One thread saw a
  600 s wait with no outputs stored (so an error there would be missed);
  another saw full hangs with ipykernel 7.4 and 6.31. GitHub CI passes in
  6–16 min. A hung CI job would run 6 hours. Confirmed: reproduced in
  containers; root cause not found. Fix: `timeout-minutes: 30`; per-cell
  timeout about 120 s; fail when a cell ends with no reply; stub the widget
  explorers in the e2e test; pin `ipykernel` (AUD-26).

**AUD-29. `main` has no branch protection** (BLD-09)
- Where: repository settings; `lectures/pipeline/safemerge.sh`.
- What: only a script the session must choose to run guards `main`; WIP
  "do not merge" commits reached `main` in the past. Confirmed: reproduced
  (REST API, `git log`). Fix: owner enables protection or a ruleset (PR
  required, checks `unit` and `e2e` required, no force push).

**AUD-30. Lecture code is never tested in CI** (CODE-8, BLD-13)
- Where: `tests/test_lectures.py:6`; workflow installs without `[lectures]`.
- What: 16 lecture tests always skip; `lecture_anim.py` (1,015 lines),
  `audio_audit.py`, `visual_audit.py` have 0 % CI coverage. A regression in
  spoken symbols would ship. Confirmed: measured. Fix: move pure text and
  signal functions out of the manim module and test them in `unit`, or add
  a lectures CI job.

**AUD-31. Large untested areas in the core tool** (CODE-9)
- Where: coverage `gnclab` 45 %: `grading.py` 31 %, `pytest_plugin.py` 0 %,
  `interview.py` 0 %, `progress.py` 37 %, `viz_m02`…`viz_m10` 0 % in the
  unit job. Only one explorer has a "does not give the answer away" test.
  Confirmed: measured. Fix: unit tests for the listed paths; spoiler tests
  for every explorer with a "See it" question.

### Low

| ID | Where | Confirmed | Fix (short) |
| --- | --- | --- | --- |
| AUD-32 | `gnclab/viz_m07.py:64,70-72`; `gnclab/viz_m02.py:98`; `gnclab/viz.py:26-29` | code reading; screenshot | Title "GM = 2.0 (6.0 dB)"; legend and line styles, not red/green only; offset overlapping axis labels. |
| AUD-33 | `workspace/m01_attitude.py:19-20`; `lessons/m01/L1_frames_and_dcms.md`; `labs/m09_guided_landing.md:47` | reading | `docs/conventions.md` (course vs M&C vs Vallado vs scipy vs Basilisk; quaternions, Euler names, frames, units, time). Renaming `phi`: **decision**. |
| AUD-34 | `gnclab/answers.py:43-62`; `gnclab/content/m04.py:373-381` | code reading | `period` argument for wrapped angles. |
| AUD-35 | `gnclab/viz_m03.py:34-86` | code reading | Warn "impacts Earth" when periapsis < R_E; stop the trace at the surface. |
| AUD-36 | `gnclab/viz_m05.py:99-122` | code reading | Label the second model's q meaning, or use its own panel. |
| AUD-37 | `gnclab/derive.py:35-36,68-71` | reproduced | Detect float coefficients; say "use exact fractions". |
| AUD-38 | `graders/m03/test_l2_elements.py:176-177` | reproduced | Print both errors and which one is over the limit. |
| AUD-39 | `gnclab/drills.py:24-26,36`; `gnclab/state.py:85` | reproduced | Say "'skip' counts as wrong", or add "pass, do not score": **decision**. |
| AUD-40 | `gnclab/pytest_plugin.py:37-46`; `graders/m09/test_l1_ascent.py:135` | reproduced | Record skips as a third state, outside the total. |
| AUD-41 | `gnclab/grading.py:46-54` | reproduced | Import the workspace once first; one message; do not record. |
| AUD-42 | `gnclab/drills.py:23`; `gnclab/interview.py:34,41`; `gnclab/cli.py:78`; `gnclab/derive.py:61-62`; `gnclab/answers.py:21-26,39` | reproduced | Catch interrupt/EOF ("Stopped. N answers saved."), `q` to quit; one-line parse messages; catch `AttributeError`, `KeyError`, `OverflowError` in `derive`. |
| AUD-43 | `gnclab/cli.py:28,32,36-43,50,89-92`; `gnclab/state.py:139-146`; `gnclab/drills.py:81` | reproduced | argparse ranges (score 0–10, counts ≥ 1); check module ids; "15 of 60 due". |
| AUD-44 | `gnclab/interview.py:34-45` | reproduced | Pointer to the drilled modules; show time left; "type 0, 1 or 2". |
| AUD-45 | `gnclab/viz_m02.py:101-103` | measured (≈1 s/redraw) | `continuous_update=False` on slow explorers. |
| AUD-46 | `gnclab/progress.py:94` | reproduced | Truncate or compute width. |
| AUD-47 | prompts in `gnclab/content/m01.py` | reproduced | One wording: "row i, column j (1-based)". |
| AUD-48 | `gnclab/viz.py:76` | reproduced (test warning) | Catch the warning and show a plain note at gimbal lock. |
| AUD-49 | `gnclab/derive.py:21`; `gnclab/answers.py:23`; `.claude/skills/grade-derivation/SKILL.md:30` | reproduced (shell command ran) | `parse_expr` with a fixed `global_dict`, character whitelist, length limit. |
| AUD-50 | `README.md:100`; `gnclab/cli.py:39-43`; `gnclab/state.py:62-67` | reading | **Decision**: public, private fork, or ignored in the shared copy. |
| AUD-51 | `gnclab/cli.py:95-101` | reproduced | Delete only `state.json`, `log.jsonl`, `*.tmp`; show the folder path. |
| AUD-52 | `gnclab/lectures.py`, `lectures/build/render.mjs`, `package*.json`, `QwenVoice` in `gnclab/lecture_anim.py:452-577`, `gnclab/tts_worker_qwen.py`; extras `piper-tts`, `markdown` | reading + `npm audit` | Delete or archive the dead pipeline (this also removes KaTeX 0.16.11 with two moderate advisories and the undeclared Playwright); if kept, update KaTeX and declare Playwright. |
| AUD-53 | `lectures/m*/L*.py` (`sent_times`, `swap`, `seq`, `arrow2`, `fitw`, `_layout_check`) | measured | Move helpers into `gnclab/lecture_anim.py`. |
| AUD-54 | `gnclab/content/m03.py:29-30`, `m04.py:23-27`, `viz_m03.py`, `viz_m04.py`, `viz_m08.py`, `graders/*/_support.py`, tests | reading | `gnclab/constants.py`; a test that all copies agree. |
| AUD-55 | `graders/m01…m10/_support.py` | measured | `graders/_common.py`. |
| AUD-56 | `tests/` (no `conftest.py`) | reading | One autouse fixture in `tests/conftest.py` plus a check that `progress/` did not change. |
| AUD-57 | `gnclab/__init__.py:10-11` | measured (1.03 s import) | Lazy `check`/`derive` via module `__getattr__`. |
| AUD-58 | `docs/glossary.md:6`; `.github/workflows/tool-tests.yml:12`; action pins | reproduced | Fix link (or AUD-24 rewrite); correct the "never cancelled" comment; pin actions to SHAs. |

## Proposed Phase 2 grouping (for approval)

Fix threads must not edit the same files. A first cut, highest severity
first, at most three at a time:

1. **Answer checking and drills** (`gnclab/answers.py`, `gnclab/drills.py`,
   `gnclab/model.py`, content prompts, tests): AUD-01, AUD-13, AUD-34,
   AUD-47, then AUD-03 (tests only, can run in parallel later).
2. **Package surface and encoding** (`gnclab/__init__.py`, `gnclab/cli.py`,
   `gnclab/paths.py`, file I/O sites, `pyproject.toml`): AUD-06, AUD-07,
   AUD-18 (paths part), AUD-22, AUD-25, AUD-57.
3. **Grading run** (`gnclab/grading.py`, `gnclab/pytest_plugin.py`):
   AUD-17, AUD-18 (grading part), AUD-19, AUD-40, AUD-41.
4. **State and progress** (`gnclab/state.py`, `gnclab/progress.py`):
   AUD-20, AUD-51, and after decisions AUD-04, AUD-05, AUD-11.
5. **Lesson text** (`lessons/`, `workspace/` docstrings): AUD-10, AUD-15,
   AUD-16.
6. **Explorers** (`gnclab/viz*.py`): AUD-14, AUD-32, AUD-35, AUD-36,
   AUD-45, AUD-48.
7. **CI and tests** (`.github/`, `tests/`): AUD-26, AUD-27, AUD-28,
   AUD-30, AUD-31, AUD-56.
8. **Docs** (`README.md`, `projects/`, `docs/`, `HANDOFF.md`): AUD-23,
   AUD-24, AUD-58, AUD-33 (conventions page).
9. **Owner actions** (GitHub settings, tags): AUD-09, AUD-29, tags of AUD-22.

AUD-08 and AUD-02 decisions affect groups 2, 5 and 7, so they are best
decided before those groups start.
