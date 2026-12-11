# Audit: code quality, architecture and tests

Thread 3 of 5, Phase 1 (read-only). Target: `main` at `0bac946` (release
0.10.0). Date: 2026-12-11. No code was changed.

This file contains no drill answers or derivation targets. Where a test is
missing, the fix names the test to write, not the expected value.

## Scope note

- The product is a command-line tool (`gnclab`) plus Jupyter lesson
  notebooks with ipywidgets explorers, auto-graders (pytest), and a
  maintainer-only lecture video pipeline (Manim, TTS, Whisper). There is
  no GUI app and no desktop installer. Windows is supported through WSL
  only (README).
- There is no Basilisk interface in the code. Basilisk appears only as a
  README remark ("cross-validated against Basilisk etc.") and as the
  `GNCLAB_WS_MXX` hook that points graders at another implementation.
- `workspace/` and `projects/m*/` are the learner's code. They were not
  reviewed. Only their test coupling is reported (CODE-3).

## Test runs

| Run | Result |
| --- | --- |
| Unit suite, Python 3.13, latest deps, 5 runs (different `PYTHONHASHSEED`) | 340 passed, 65 skipped, every run |
| Unit suite, random order (`pytest-randomly`), 3 runs | 340 passed, every run |
| Unit suite, Python 3.11, **lowest** declared deps (numpy 1.26.0, scipy 1.11.1, sympy 1.12, control 0.10.0, cvxpy 1.4.0, matplotlib 3.8.0) | 340 passed |
| End-to-end (`GNCLAB_E2E=1`) | 64 passed in 14 min 29 s; one notebook took 603 s (CODE-19) |
| Python 3.10 (lowest in `requires-python`) | Not run: the interpreter download is blocked in this environment |

No flaky test was found. The 65 skips are the 64 e2e tests (by design)
plus all of `tests/test_lectures.py` (no `manim`, CI-equivalent; see
CODE-14).

Coverage of the unit job (`pytest-cov`): `gnclab` 45 % overall. Core
tool modules: `grading.py` 31 %, `pytest_plugin.py` 0 %, `interview.py`
0 %, `progress.py` 37 %, `drills.py` 59 %, `notebooks.py` 68 %,
`derive.py` 78 %, `state.py` 91 %, `answers.py` 91 %. Content modules
87–100 %. `viz_m02`…`viz_m10` 0 %. Lecture pipeline 0 %.

## Findings, by severity

Confirmation methods: **reproduced** (ran it and saw the failure),
**measured** (script or coverage output), **code reading only**.

### CODE-1 — high — Review queue promotes a concept on every correct answer, even when it is not due

- Where: `gnclab/state.py:74-91` (`record_concept`); claim text in
  `gnclab/progress.py:100-101`.
- What: each correct answer moves the concept one box up, with no check
  that the review was due. Six correct answers in one sitting
  (`gnclab drill m01 -r 6`, or repeated drills on one day) put a concept
  in box 6. The next review is then 80 days away. `gnclab status` counts
  it as "retained" and says "(reviewed over ≥ 1 week)". This is false.
  Box 3 can be reached on day 1 this way, and in 4 days by normal use.
- Consequence: spaced repetition, the core retention mechanism, is
  defeated by cramming. The learner sees strong retention that was never
  tested over time.
- Confirmed: reproduced (six calls on one day gave box 6, due in 80 days).
- Fix: promote only when `day >= due` (an early correct answer keeps the
  box; a wrong answer still drops to box 1). Change the status text to
  match the real rule. Add a test that fails before the fix: two correct
  answers on the same day must not give box 2. Ask the owner first: this
  changes review behaviour (public behaviour).

### CODE-2 — high — About half of the drill generators have no independent check of their answer

- Where: `gnclab/content/m01.py`…`m10.py` (generators); `tests/test_tool.py`,
  `tests/test_m02.py`…`test_m10.py`.
- What: 107 of 218 generators are not referenced by name or by concept
  id in any test. For these, the only test is
  `test_generators_produce_valid_problems`: the prompt is not empty and
  the answer is finite. A wrong formula, sign or unit in one of them
  passes CI. Per module, unchecked/total: m01 11/15, m02 11/20, m03 17/26,
  m04 3/22, m05 13/24, m06 3/24, m07 24/30, m08 15/20, m09 10/16,
  m10 1/19. The full list comes from the script in the "Method" section.
- Consequence: a wrong drill answer is shown as "expected …" and is
  learned as fact. That is the main risk the owner named.
- Confirmed: measured (script). Spot check: I recomputed 40 of the 107 by
  an independent method. All 40 were correct. So this is a test gap, not
  a known wrong answer.
- Fix: one independent check per unchecked generator (closed form from a
  different source, `scipy`/`control`/`sgp4`, or simulation), in the
  same style as the existing `test_*_drill_vs_*` tests. Add a meta-test
  that fails when a generator has no named test.

### CODE-3 — medium — Tool tests and CI depend on the learner's workspace staying unsolved

- Where: `tests/test_m06.py:476-483` (every stub function must raise
  `NotImplementedError`), `tests/test_m10.py:383-391` (every function
  body must contain `raise NotImplementedError`), `tests/test_e2e.py:39-54`
  (journey expects "not implemented yet" and exit 1),
  `tests/test_e2e.py:57-63` (every grader must fail),
  `tests/test_e2e.py:93-106` (notebooks must equal their Markdown source).
- What: CI runs these on the repository as committed. The learner
  commits `workspace/` and may edit notebooks. When the learner (or a
  colleague in a fork) solves M06 or M10, or passes a whole lesson, the
  tool CI turns red although the tool is fine. The workflow comment says
  CI "never runs them against your solutions", but these tests do.
- Confirmed: code reading only (the current workspace is still all stubs,
  so CI is green today).
- Fix: keep pristine stubs inside the package (for example
  `gnclab/stubs/`) and test those. Run the e2e journey on a temporary
  copy (`GNCLAB_ROOT=<tmp>`) that has the pristine stubs.

### CODE-4 — medium — A grader that cannot be collected reports "0/0 checks passed" with no reason

- Where: `gnclab/grading.py:22-39` (pytest output is captured and
  dropped), `gnclab/pytest_plugin.py:37-46` (no collection-report hook),
  `gnclab/grading.py:54` (0/0 is recorded).
- What: an import error in a grader (missing optional dependency such as
  a cvxpy solver, a Python-version problem, a grader bug) gives
  `m01.L1: 0/0 checks passed` and exit 1. No error text is shown. The
  0/0 result is saved, and `gnclab next` then shows "grader at 0/0".
- Confirmed: reproduced (added a failing import to a grader in a scratch
  copy).
- Fix: add `pytest_collectreport` to the plugin and report collection
  errors as failed checks with their message. In `run()`, if the result
  list is empty, print pytest's stderr tail and do not record.

### CODE-5 — medium — `gnclab check` has no timeout

- Where: `gnclab/grading.py:30-35`.
- What: an endless loop in the learner's code makes `gnclab check` (and
  `check()` in a notebook) hang until the user kills it. No message says
  why.
- Confirmed: reproduced (an endless loop in a scratch copy of the stub;
  killed after 25 s).
- Fix: `timeout=` on `subprocess.run` (for example 300 s, configurable),
  catch `TimeoutExpired`, print which lesson timed out, do not record.
  Optionally a per-test timeout in the plugin.

### CODE-6 — medium — A crash inside the grader process loses all results (M10 C code)

- Where: `gnclab/grading.py:36-38`; `graders/m10/_support.py:356-380`
  (the learner's C library is loaded with `ctypes` into the pytest
  process).
- What: a segmentation fault in `workspace/m10_c/gnc.c` (common while
  learning C) kills pytest. No results file is written. `gnclab check`
  then ends with a `RuntimeError` traceback, and the results of the
  other checks are lost.
- Confirmed: reproduced (a test that dereferences a null pointer through
  `ctypes`, run with the plugin: no results file).
- Fix: run each C call in a child process (or run the M10 L3 grader
  per test in a subprocess). In `grading.py`, catch the missing-results
  case and print a short message with the exit signal.

### CODE-7 — medium — Unknown or renamed concept ids crash `drill` and `review`

- Where: `gnclab/content/__init__.py:47-51` (`concept()` raises
  `KeyError`; the other look-ups raise `SystemExit`),
  `gnclab/drills.py:55`, `gnclab/drills.py:64-82`.
- What: (a) `gnclab drill m01.foo` or `gnclab drill m01.l1` (lower-case
  L) ends with a `KeyError` traceback. (b) If `progress/state.json`
  holds a concept id that is no longer in the content (renamed in a
  later version), `gnclab review` crashes. `gnclab next` keeps sending
  the learner to `gnclab review`, so the learner is stuck until they edit
  the JSON by hand. This will happen to colleagues who update the course.
- Confirmed: reproduced (both cases).
- Fix: `concept()` raises the same friendly error as the others. Review
  skips unknown ids with a one-line note (or a `gnclab doctor` command
  removes them). Accept `m01.l1` case-insensitively. Library functions
  should raise a normal exception, and only the CLI should turn it into
  an exit message (`check("m01.l1")` in a notebook now raises
  `SystemExit`).

### CODE-8 — medium — Lecture pipeline is never tested in CI

- Where: `tests/test_lectures.py:6` (`importorskip("manim")`);
  `.github/workflows/tool-tests.yml` (installs only `pip install -e .`).
- What: all 16 lecture tests skip in CI. `gnclab/lecture_anim.py`
  (1,015 lines), `audio_audit.py`, `visual_audit.py` have 0 % CI
  coverage. These modules turn narration text into speech (symbol
  speech, respellings). A regression would change what the published
  lectures say.
- Confirmed: measured (skip reason in the local run; CI config read).
- Fix: move the pure text and signal functions (`speakable`,
  `phonon_text`, `tighten_tail`, the audit checks) into a module that
  does not import `manim`, and test them in the unit job. Or add a CI
  job with the `lectures` extra.

### CODE-9 — medium — Large untested areas in the core tool

- Where: see coverage table above.
- What: `grading.run/check` and `pytest_plugin` are tested only
  indirectly by e2e. No unit test covers: skipped or errored grader
  tests, `progress.next_steps` beyond a fresh state, `lesson_done`,
  `status_text`/`write_progress_md`, `interview._pick` weighting,
  `drill` target routing, `notebooks.build` (force, module filter),
  `state.load` on bad files. Explorer panels (`viz_m02`…`viz_m10`) are
  only smoke-run by the e2e notebook test. Only one explorer (M01 Euler)
  has a "does not give the answer away" test.
- Confirmed: measured (coverage) and code reading.
- Fix: unit tests for each item above. Extend `test_viz_no_spoilers.py`
  to every explorer that has a "See it" question.

### CODE-10 — low — Skipped grader checks count as failures and show a raw tuple

- Where: `gnclab/pytest_plugin.py:37-46`; a skip exists in
  `graders/m09/test_l1_ascent.py:135`.
- What: a skipped test is stored as `ok: false` with the message
  `('/path/test_x.py', 4, 'Skipped: …')`. If the M09 reference solution
  does not converge (for example with another SciPy version), the lesson
  can never reach "all checks pass".
- Confirmed: reproduced (dummy test through the plugin).
- Fix: record skips as a third state, exclude them from the total, and
  print the reason text only.

### CODE-11 — low — CLI crashes with a traceback on common bad input

- Where: `gnclab/state.py:46-53` (corrupt `state.json`),
  `gnclab/drills.py:23` and `gnclab/interview.py:34,41` (end of input),
  `gnclab/derive.py:61` (exception list too narrow).
- What, all reproduced:
  - a truncated `state.json` → `JSONDecodeError` on every command;
  - Ctrl-D at a drill or interview prompt → `EOFError` traceback;
  - `gnclab derive m01.D1 "phi.x"` → `AttributeError`;
    `"1/0"` or `"zoo"` → `KeyError: 'ComplexInfinity'`;
    `"phi**1000000"` → `OverflowError`.
- Fix: catch these at the CLI boundary with a one-line message. For a
  corrupt state file, name the file and point to `progress/log.jsonl`.
  Treat Ctrl-D as "stop the session" and keep the answers already given.

### CODE-12 — low — CLI arguments are not validated

- Where: `gnclab/cli.py:28,36,39-41,89-91`.
- What, all reproduced: `exam-log m01 42` is stored and shown as
  "42.0/10"; `exam-log m77 -3` is stored for a module that does not
  exist; `drill -r -5` prints "Score: 0/0"; `interview -n -1` gives a
  `ValueError` traceback. `exam-log` is written by the Claude examiner
  skills, so a slip there corrupts the exam history silently.
- Fix: range checks (score 0–10, rounds ≥ 1, n ≥ 1) and module-id
  checks in argparse.

### CODE-13 — low — Learner text goes to `sympy.sympify`, which uses `eval`

- Where: `gnclab/derive.py:21`, `gnclab/answers.py:23`.
- What: `gnclab derive m01.D1 "__import__('os').getcwd()"` runs the
  call; the checker only rejects the result afterwards. This is a local,
  single-user tool, so the risk is low. It matters if answers are ever
  read from files or from other people.
- Confirmed: reproduced.
- Fix: use `parse_expr` with a fixed `global_dict`, no auto-symbol, and
  reject `__`, `.` attribute access and `lambda` before parsing.
  (Also for the security thread.)

### CODE-14 — low — Dead code from retired pipelines

- Where: `gnclab/lectures.py` (358 lines, the old Markdown + Piper +
  Playwright pipeline; no `lectures/mNN/L*.md` lecture sources exist),
  `lectures/build/render.mjs`, `package.json`, `package-lock.json` (used
  only by it), `QwenVoice` in `gnclab/lecture_anim.py:452-577` and
  `gnclab/tts_worker_qwen.py` (backend "dropped", per
  `lectures/README.md`). `piper-tts` and `markdown` in the `lectures`
  extra are used only by the dead `lectures.py`.
- Confirmed: code reading plus `grep` for every caller.
- Fix: delete, or move to `archive/`. Remove the two extras.

### CODE-15 — low — Lecture scripts copy framework code

- Where: `lectures/m*/L*.py` (42 files, 62,461 lines).
- What: at least 5,223 lines are exact copies of the same helper
  functions (`sent_times` ×41, `swap` ×41, `seq` ×41, `arrow2` ×42,
  `fitw` ×30, `_layout_check` + `walk` ×42). `_layout_check` has already
  drifted into two variants (34 files and 8 files). A fix to the layout
  audit must be made 42 times.
- Confirmed: measured (AST hash script).
- Fix: move these helpers into `gnclab/lecture_anim.py` (the base
  class). Do it before more lectures are added; re-render is not needed
  if the behaviour stays the same.

### CODE-16 — low — Test isolation from `progress/` depends on each test file

- Where: per-file `autouse` fixtures in 9 test files; no
  `tests/conftest.py`; CI does not set `GNCLAB_PROGRESS_DIR`.
- What: a new test file without the fixture writes to the real
  `progress/`. CLAUDE.md requires that tests never touch it.
- Confirmed: code reading only.
- Fix: one `tests/conftest.py` with the autouse fixture, plus a session
  check that fails if `progress/` changed.

### CODE-17 — low — Physical constants are copied in about 20 places

- Where: for example `gnclab/content/m03.py:29-30` (`MU`, `RE` in km),
  `gnclab/content/m04.py:23-27`, `gnclab/viz_m03.py:14-15`,
  `gnclab/viz_m04.py:13-16`, `gnclab/viz_m08.py:14-15`,
  `graders/m0{2,3,4,8}/_support.py`, `tests/test_m02.py:21`,
  `tests/test_m08.py:22`.
- What: the same constants appear with different names (`RE`, `R_E`)
  and units (km in `content/m03.py`, m elsewhere). Today the values
  agree. Only the M04 atmosphere table copy is tested for equality.
- Confirmed: code reading (`grep`).
- Fix: one `gnclab/constants.py` for content and viz. Keep the grader
  copies independent on purpose, but add one test that all copies are
  equal.

### CODE-18 — low — Grader helper code is copied into ten files

- Where: `graders/m01/_support.py:17-47` and the same class in
  `graders/m02`…`m10/_support.py` (9 identical, `m07` differs).
- Fix: `graders/_common.py` with `_Workspace`, `arr`, `fmt`.
- Confirmed: measured (hash of the class body).

### CODE-19 — low — One e2e notebook test waits 600 s and records no output

- Where: `tests/test_e2e.py:75-90`; cell 1 of
  `lessons/m02/L2_euler_equations.ipynb` (`polhode_explorer()`).
- What: in the e2e run this test took 602.7 s of the 869 s total. With
  a 120 s cell timeout the same cell took exactly 120 s and stored no
  outputs, and no error was raised. In a raw kernel the same code takes
  0.8 s. So the test harness waits for output that never comes, and an
  error in this cell would not be seen. Root cause not found (probably
  the nbclient and ipywidgets output handling).
- Confirmed: reproduced twice (e2e run; cell-by-cell run).
- Fix: find the cause; fail the test when a code cell ends with no
  reply; lower the per-cell timeout to about 120 s.

### CODE-20 — low — Concurrent writes to `state.json` can lose updates

- Where: `gnclab/state.py:46-60` (load, change, save).
- What: a notebook kernel (`check()`, `derive()`) and a terminal
  (`gnclab drill`) that write at the same time: the last save wins and
  the other update is lost. The event log keeps both.
- Confirmed: code reading only.
- Fix: a lock file around load-modify-save.

## Outside my area (for the other threads)

- **Simulation correctness:** there is no Basilisk interface to audit
  (see Scope note). The 40-generator spot check under CODE-2 found no
  wrong answer.
- **GUI/UX:** a syntax error in the workspace prints the same 4-line
  error under each of the 10 checks (`gnclab check m01.L1`). Drill
  problems that state the unit only in the prompt print "expected …"
  without a unit (for example the M04 drag drill).
- **Build/deps:** `nbclient` (used by the e2e test) is not a declared
  dependency; it arrives through `jupyterlab`. CI tests only Python 3.12,
  but `requires-python` is `>=3.10` (3.11 with the lowest declared
  versions passes; 3.10 is untested). There is no test that
  `pyproject.toml` and `gnclab/__init__.py` versions match. `pytest`
  is a runtime dependency on purpose (graders).
- **Docs:** `HANDOFF.md` describes the state of 2026-12-08 (it says 34
  lectures are not started). `lectures/pipeline/ENV_NOTE.md`,
  `CHILD_SESSION.md`, `CONTINUE_NOTE.md` and `BATCH_STATUS.md` are
  session notes with hard-coded scratch paths
  (`/tmp/claude-0/s/…/scratchpad`).
- **Security:** CODE-13 (`sympify` uses `eval`).
- **Human factors:** CODE-1 (the retention bar overstates retention),
  CODE-7 (dead end after a content update), CODE-12 (exam score not
  range-checked).

## Method

- Unit runs: `GNCLAB_PROGRESS_DIR=<scratch> python -m pytest tests -q`,
  5× with `PYTHONHASHSEED=1..5`, 3× with `pytest-randomly`, 1× with
  `--cov=gnclab --cov=workspace`.
- Lowest dependencies: `uv pip install --resolution lowest-direct -e .`
  in a Python 3.11 venv.
- E2E: `GNCLAB_E2E=1 MPLBACKEND=Agg python -m pytest tests/test_e2e.py`.
- Reproductions used a `git archive` copy of the repository in `/tmp`
  with `GNCLAB_ROOT` and `GNCLAB_PROGRESS_DIR` set to scratch folders.
  The real `progress/` was not touched.
- Generator check script: for each concept generator, search the test
  file of its module for the generator name or the quoted concept id.
