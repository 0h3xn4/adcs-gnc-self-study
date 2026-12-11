# Audit 5 of 5: human factors

- **Target:** `0h3xn4/adcs-gnc-self-study`, `main` at `0bac946` (gnclab 0.10.0).
- **Date:** 2026-12-11. **Phase 1 (audit only).** This audit changes no code.
- **Users:** engineers and students new to ADCS/GNC, mostly alone, soon also
  colleagues. What they learn goes into real spacecraft work.

Findings are ranked by the **consequence of the human error that they
enable**, not by how the screen looks. Each finding names the user task, the
likely human error, the consequence, the place in the code, how it was
confirmed, and a proposed fix.

This file names no drill answer, derivation target or grader internals.

## 1. Scope and method

### What "the tool" is

This repository has no separate browser app or desktop app. The learner
uses four interfaces:

1. The `gnclab` command line (`next`, `check`, `drill`, `review`, `derive`,
   `interview`, `status`, `exam-log`, `reset`, `lessons`).
2. Lesson notebooks in JupyterLab (in the browser), with interactive
   ipywidgets explorers from `gnclab/viz*.py`.
3. The Claude examiner skills (`/examine`, `/mock-interview`,
   `/grade-derivation`).
4. Text documents: README, project briefs, drone labs, glossary.

The README supports Linux and macOS, and Windows only through WSL
(`README.md:117`). The request names Windows as a target, so I checked
Windows behaviour too (HF-9). The lecture phone app is in another
repository and is out of scope.

The request says "[Module X] is unfinished". The placeholder was not
filled in, so I audited all ten modules as finished work.

### How I worked

- Installed with `pip install -e .` in a fresh venv (Python 3.13).
- Ran every command as a new user with a scratch progress folder
  (`GNCLAB_PROGRESS_DIR`). Nothing touched `progress/`.
- Fault injection only in a scratch copy of the repository outside the
  repo: a syntax error, an import error, a loop that never ends, and one
  deliberately wrong-convention function. No solution was written.
- Exercised every drill generator (218 generators, 100–200 random cases
  each) through the tool's own answer checker with simulated wrong answers.
- Called every interactive explorer headless and timed one redraw.
- Simulated a learner who ran a notebook and then pulled a course update.
- Read the lesson sources, workspace stubs, project briefs, labs and the
  examiner skills for conventions, units and handover.

### End-to-end tasks studied

| Task | What the user does |
| --- | --- |
| T1 Set up | Install, build notebooks, run `gnclab next` |
| T2 Learn and implement | Read a lesson, run "See it" cells, write workspace code, run `gnclab check` |
| T3 Drill and review | `gnclab drill`, `gnclab review`, over days and weeks |
| T4 Derive | Paper derivation, then `gnclab derive` |
| T5 Module gate | Project brief, `/examine`, then move to the next module |
| T6 Interpret progress | Read `gnclab status`, `gnclab next`, `PROGRESS.md` |
| T7 Update and hand over | Pull a new course version; show work to a colleague; a colleague starts the course |
| T8 Hardware lab | Follow a drone lab with its safety rules |

## 2. Summary

| ID | Severity | Task | In one line |
| --- | --- | --- | --- |
| HF-1 | high | T3 | Drill checker accepts zero or double the true value for small answers |
| HF-2 | high | T7 | Lesson corrections do not reach a learner who has run the notebooks |
| HF-3 | high | T5 | A failed exam (for example 1.5/10) opens the next module |
| HF-4 | medium | T2, T6 | A lesson stays "done" after its code breaks or the grader changes |
| HF-5 | medium | T3, T6 | "Retention" can show 100 % on day one |
| HF-6 | medium | T3 | Shown "expected" value is too coarse; required precision is never stated |
| HF-7 | medium | T2 | Notebooks keep running the old version of the learner's code |
| HF-8 | medium | T2 | `gnclab check` hangs silently on a loop that never ends |
| HF-9 | medium | T1, T2 | Windows: Unicode output crashes the CLI and loses the grader result |
| HF-10 | medium | T4 | The package docstring contains an accepted derivation answer |
| HF-11 | low | T2 | Bode plot: gain margin as a factor on dB axes; crossovers coded by red/green only |
| HF-12 | low | T2, T8 | `phi` means two different angles; course and textbook swap Euler names |
| HF-13 | low | T3, T5 | Interrupts and typos give tracebacks; exam log takes any value |
| HF-14 | low | T7 | Results carry no software version; no `--version` |
| HF-15 | low | T1, T7 | Onboarding documents are stale or assume tools a colleague does not have |
| HF-16 | low | T2 | Figures: text in images, sliders without units, one slow explorer, no countdown |

Count: 0 critical, 3 high, 7 medium, 6 low.

## 3. Findings

### HF-1 (high) Drill checker accepts zero or double the true value for small answers

- **Task:** T3, drills and review.
- **Likely human error:** the learner uses a wrong relation (a missing
  square root, a factor of 2, a wrong power of dt) or a wrong order of
  magnitude.
- **Consequence:** the tool prints "✓ correct" and moves the concept up a
  Leitner box. The learner stores the wrong relation as confirmed fact.
  The affected topics are Monte Carlo statistics, float32 time resolution,
  process noise and gyroscopic precession: exactly the numbers that go
  into V&V claims and design margins.
- **Where:** `gnclab/answers.py:43-61` (`np.allclose` with `atol=2e-3`),
  default in `gnclab/model.py:18`. The absolute tolerance is larger than the
  true answer for some generators.
- **How confirmed:** reproduced. For each generator I generated 200
  problems with nonzero truth and fed 0 and 2× the truth to
  `answers.matches`:

  | Concept | Answer 0 passes | Answer 2× passes |
  | --- | --- | --- |
  | `m10.numerics` (generator 0) | 89/200 | 89/200 |
  | `m08.monte-carlo` (generator 1) | 65/200 | 65/200 |
  | `m05.process-noise` | 18/200 | 18/200 |
  | `m02.gyro-stiffness` | 5/200 | 5/200 |

  Also loose: `m05.wls` generator 2 (about 17 % accepted) and
  `m07.margins` generator 1 (about 10 %).
- **Proposed fix:** make the default tolerance relative only (`atol=0`),
  and set an explicit `atol` only where the truth can be zero. Add a tool
  test that loops over every generator and every seed and asserts that 0,
  0.5×, 2× and 10× the truth fail whenever the truth is nonzero.

### HF-2 (high) Lesson corrections do not reach a learner who has run the notebooks

- **Task:** T7, update the course (for example to get the M08 L1 and L3
  fixes in 0.10.0).
- **Likely human error:** the learner runs `git pull`. Git refuses because
  their notebook has local changes (outputs, notes). The learner stashes
  and drops, or keeps "mine" in the conflict, or stops updating.
- **Consequence:** an equation or sign that was corrected upstream stays
  wrong in the learner's copy. The learner never learns that it changed.
  This is the exact failure the program must prevent ("a wrong equation
  would be learned as fact").
- **Where:** lesson notebooks are tracked in git (42 `.ipynb` files) and
  the learner works in them; `gnclab/notebooks.py:44-46` skips existing
  notebooks unless `--force`, and `--force` overwrites the learner's notes
  with no backup. Workspace stubs (`workspace/*.py`) have the same problem
  for convention notes in their docstrings.
- **How confirmed:** reproduced. Clone at 0.9.1, add one output cell to
  `lessons/m08/L1_impulsive_manoeuvres.ipynb` (as Jupyter does when a cell
  runs), merge 0.10.0: "Your local changes … would be overwritten by merge
  … Aborting".
- **Proposed fix (needs a decision, it changes file layout):** keep the
  `.md` source as the only tracked lesson file and build notebooks into an
  untracked work folder. Store a hash of the source in each built
  notebook. `gnclab next` and `gnclab lessons` then say "Lesson m08.L1
  changed since you opened it. See CHANGELOG", and rebuild with a backup of
  the old notebook. Mark lesson corrections in CHANGELOG under a separate
  heading such as "Corrections to lesson content".

### HF-3 (high) A failed exam opens the next module

- **Task:** T5, module gate.
- **Likely human error:** the learner (or a colleague reading the record)
  takes "next module" as proof that the module is mastered.
- **Consequence:** the learner moves on with named gaps. The examiner skill
  sets the pass mark at 7.0 (`.claude/skills/examine/SKILL.md`), but the
  tool ignores the score and the kind. Any exam record, even a project
  review or a derivation grade, opens the next module.
- **Where:** `gnclab/progress.py:56-64` (`if not exams:`).
- **How confirmed:** reproduced. All M01 lessons marked done through the
  state API, then `gnclab exam-log m01 1.5 --kind oral`. `gnclab next` then
  sends the learner to `m02.L1`. `gnclab status` shows "Last exam: oral
  1.5/10" with no pass or fail mark.
- **Proposed fix (changes public behaviour, needs a decision):** gate on an
  oral exam with score ≥ the pass mark, and keep the pass mark in one place
  that the skill also reads. Below the mark, `next` says "Exam 1.5/10 is
  below 7.0. Re-read the sections in the exam notes, then run /examine
  again." `status` shows PASS or FAIL next to each exam.

### HF-4 (medium) A lesson stays "done" after its code breaks or its grader changes

- **Task:** T2 and T6. Later modules import earlier code (for example
  `m06_nav` imports `m01_attitude`).
- **Likely human error:** the learner edits an M01 function while working
  on M06 and breaks it. Or a new course version adds stricter checks.
  The learner trusts the green mark.
- **Consequence:** `gnclab status` shows "✅ … grader 7/10" (the two parts
  contradict each other), and `gnclab next` skips the lesson. A colleague
  who reads `PROGRESS.md` believes the lesson is verified.
- **Where:** `gnclab/state.py:115` (`setdefault("grader_done")` is never
  cleared); `gnclab/progress.py:23-25` uses it for "done".
- **How confirmed:** reproduced through the state API: record 10/10, then
  7/10. Status line: `✅ m01.L1 … grader 7/10`. `next` points at m01.L2.
- **Proposed fix:** "done" means the latest run passed. Store the gnclab
  version and a hash of the grader and the workspace file with each run.
  `status` marks a result "stale" when either changed. Let
  `gnclab check m01` run all lessons of a module as a regression check, and
  have `next` suggest it when an earlier workspace file changed.

### HF-5 (medium) "Retention" can show 100 % on day one

- **Task:** T3 and T6.
- **Likely human error:** the learner drills the same lesson three times in
  one session (`gnclab drill m01 -r 3`, or repeats with `--seed`, which
  gives the same numbers), then reads the retention bar.
- **Consequence:** the learner and any reader of `PROGRESS.md` believe
  long-term retention is proven. Reviews move a week away, so the spacing
  that the program relies on does not happen.
- **Where:** `gnclab/state.py:74-91` promotes on every correct answer,
  due or not. The label at `gnclab/progress.py:101` says "box 3 or higher
  (reviewed over ≥ 1 week)", but box 3 can be reached the same day, and
  even with daily reviews after 4 days.
- **How confirmed:** reproduced. Three correct answers per M01 concept on
  the same day: "Retention: ██████████ 10/10", and `gnclab review` says
  "Nothing is due".
- **Proposed fix:** promote at most one box per day, and only when the
  concept is due. Record extra drills but do not promote. Make the label
  true (for example "box 4 or higher: recalled correctly after a gap of at
  least 7 days").

### HF-6 (medium) Shown "expected" value is too coarse; required precision is never stated

- **Task:** T3.
- **Likely human error:** the learner rounds to the shown precision, or
  copies the shown value to check their understanding.
- **Consequence:** correct work is marked wrong and the concept goes back
  to box 1. The learner sees that their answer equals the printed
  "expected" value and stops trusting the checker, or "learns" a wrong
  magnitude when the value prints as `0.0000`.
- **Where:** `gnclab/drills.py:44` prints `answers.fmt` with four fixed
  decimals (`gnclab/answers.py:64`). The prompts do not state the needed
  precision.
- **How confirmed:** reproduced. In 12 generators the printed expected
  value itself fails the checker (for example `m03.julian-date` both
  generators, `m06.wahba` generator 1 in 90/100 cases, `m02.step-size`
  generator 1 in 98/100). For one `m02.step-size` case the true value is
  2e-05 s and the printout is `0.0000 s`.
- **Proposed fix:** print the expected value with enough significant
  figures for its tolerance (for example `{:.6g}`) and the accepted range.
  State the precision in each prompt ("to ±1 s", "4 significant figures").
  Add a tool test: the printed expected value must always pass.

### HF-7 (medium) Notebooks keep running the old version of the learner's code

- **Task:** T2. The learner edits `workspace/mXX_*.py` in the editor and
  re-runs a notebook cell that does `from workspace import … as att`.
- **Likely human error:** the learner does not restart the kernel.
- **Consequence:** the cell still runs the old code. `gnclab check` (a
  fresh process) gives a different result. The learner "fixes" code that
  was already right, or believes a broken change works. Typical example:
  the gimbal-lock cell in M01 L2.
- **Where:** 20 lesson sources import the workspace (for example
  `lessons/m01/L2_euler_angles.md:137`). No lesson or the notebook builder
  (`gnclab/notebooks.py:20-35`) enables autoreload. No lesson tells the
  learner to restart.
- **How confirmed:** reproduced in a scratch copy: import, change the file,
  import again: the old function still runs.
- **Proposed fix:** the notebook builder adds a first cell with
  `%load_ext autoreload` and `%autoreload 2`. Add one sentence to the
  lesson template: "If a cell shows old behaviour, restart the kernel."

### HF-8 (medium) `gnclab check` hangs silently on a loop that never ends

- **Task:** T2. Iterative solvers (Kepler's equation, Lambert, UKF loops)
  that do not converge are a common beginner bug.
- **Likely human error:** the learner waits, then kills the terminal or the
  notebook kernel, and does not know which function is at fault.
- **Consequence:** lost time and no pointer to the cause. In a notebook
  the kernel stays busy. No result is recorded.
- **Where:** `gnclab/grading.py:30-35`: `subprocess.run` with
  `capture_output=True` and no timeout. Nothing is printed before the run
  ends.
- **How confirmed:** reproduced with a scratch workspace function that
  loops forever: no output at all after 45 s (stopped by `timeout`).
- **Proposed fix:** print "Running the m03.L3 checks…" at once. Add a
  per-check time limit (for example 60 s), and report the check that timed
  out: "did not finish in 60 s; look for a loop that does not converge".

### HF-9 (medium) Windows: Unicode output crashes the CLI and loses the grader result

- **Task:** T1 and T2 for colleagues on Windows (a stated target platform).
- **Likely human error:** none needed. The colleague runs the documented
  commands in a console that is not UTF-8 (redirected output, some IDE
  consoles, legacy code page).
- **Consequence:** `gnclab check` prints the header, then crashes with a
  traceback at the first ✓ or ✗, **before** the result is recorded.
  `gnclab status` crashes at ✅. `status --write` and `gnclab lessons`
  use the locale encoding for files. The README says Windows works only
  through WSL, which conflicts with the stated target.
- **Where:** `gnclab/grading.py:47-49` and `gnclab/progress.py:89` (non-ASCII
  output), `gnclab/progress.py:116` and `gnclab/notebooks.py:49`
  (`write_text`/`read_text` without `encoding`), `README.md:117`.
- **How confirmed:** simulated on Linux with `PYTHONIOENCODING=cp1252`:
  `UnicodeEncodeError` in `check` and `status`. Decoding the lesson
  sources as cp1252: 2 files fail
  (`lessons/m02/L4_numerics.md`, `lessons/m05/L3_discretization.md`) and
  40 decode to garbled text. Not run on a real Windows machine.
- **Proposed fix:** at CLI start, `sys.stdout.reconfigure(encoding="utf-8",
  errors="replace")`; pass `encoding="utf-8"` to every file read and write;
  record the result before printing. Decide the platform statement (WSL
  only, or native Windows with a Windows CI job).

### HF-10 (medium) The package docstring contains an accepted derivation answer

- **Task:** T4.
- **Likely human error:** the learner types `help(gnclab)`, hovers over the
  import in an IDE, or opens `gnclab/__init__.py`, and sees the example.
- **Consequence:** the example is an accepted final answer of one
  derivation (checked with the tool's own checker). The learner gets the
  green mark without the derivation, and the examiner later sees a "done"
  derivation that the learner cannot do.
- **Where:** `gnclab/__init__.py:7`.
- **How confirmed:** reproduced with `gnclab.derive.is_correct` (returns
  True). The value is not quoted here.
- **Proposed fix:** use the placeholder `"..."` in the docstring example,
  as the lessons do. Add a tool test that no docstring or README example
  passes `is_correct` for any derivation.

### HF-11 (low) Bode plot: gain margin as a factor on dB axes; crossovers coded by red/green only

- **Task:** T2, reading a loop design in M07 L2.
- **Likely human error:** the learner reads "GM = 2" on a plot whose axis
  is in dB as "2 dB". Or a reader with red-green colour-vision deficiency
  cannot tell the gain-crossover line from the phase-crossover line.
- **Consequence:** a wrong margin in a design discussion. Industry
  requirements usually state GM in dB (for example "≥ 6 dB"). The
  lesson defines GM as a factor (`lessons/m07/L2_pid_loop_shaping.md:121`),
  but the plot does not say which.
- **Where:** `gnclab/viz_m07.py:64` (title), `gnclab/viz_m07.py:70-72`
  (two dashed lines, green and red, no legend). Same pattern:
  `gnclab/viz_m02.py:98` (meaning carried by blue and red only).
- **How confirmed:** code reading, plus `control.margin` checked to return
  a factor (0.8 for a test loop, which is −1.9 dB).
- **Proposed fix:** title "GM = 2.0 (6.0 dB)"; legend entries "gain
  crossover" and "phase crossover" with different line styles; legend or
  line style for the polhode colours.

### HF-12 (low) `phi` means two different angles; course and textbook swap Euler names

- **Task:** T2 and T8 (for example the tilt correction in the M09 lab).
- **Likely human error:** the learner mixes up the principal rotation angle
  and the roll angle (both are `phi` in code and in `derive`), or forgets
  to rename yaw and roll when reading M&C §2.9.6.
- **Consequence:** a swapped angle in a formula, which gives a plausible
  but wrong number.
- **Where:** `workspace/m01_attitude.py:19-20` and the lessons
  (`lessons/m01/L1_frames_and_dcms.md`, "Notation"); `labs/m09_guided_landing.md:47`
  asks the learner to rename. The lessons do warn, so the burden is
  memory, not missing information.
- **How confirmed:** code and text reading.
- **Proposed fix:** one-page `docs/conventions.md`: course vs M&C vs
  Vallado vs scipy vs Basilisk vs Hamilton/robotics (quaternion order and
  product, active/passive, Euler names, frames NED/FRD/RIC/ECI, units,
  time scales). Link it from every workspace header. Renaming the
  identifier would change the workspace API, so that needs a decision.

### HF-13 (low) Interrupts and typos give tracebacks; the exam log takes any value

- **Task:** T3 and T5.
- **Likely human error:** Ctrl-C or Ctrl-D in a drill, review or interview;
  `gnclab drill m01.l1` (lower-case l); `/examine` logs `m1` instead of
  `m01`, or a score outside 0–10.
- **Consequence:** a Python traceback that looks like a crash (answers
  given so far are saved, but the user does not know). A mistyped module
  never counts, so `next` keeps asking for the exam. `review -n 15` says
  "15 concept(s) due" when 60 are due.
- **Where:** `gnclab/drills.py:23` and `gnclab/interview.py:34,41`
  (no `KeyboardInterrupt`/`EOFError` handling); `gnclab/content/__init__.py:51`
  (`KeyError` where `lesson()` gives a clear message); `gnclab/cli.py:40-41`
  (no validation); `gnclab/drills.py:81`.
- **How confirmed:** reproduced: EOF traceback in drill and interview;
  `KeyError: 'm01.l1'`; `exam-log m1 85` and `exam-log m01 -3` both
  "Recorded."
- **Proposed fix:** catch the interrupt and print "Stopped. 3 answers
  saved."; accept ids without regard to case; validate module and score
  range in `exam-log`; print "15 of 60 due".

### HF-14 (low) Results carry no software version; no `--version`

- **Task:** T7. A colleague reviews or takes over a learner's work, or the
  learner compares results before and after an update.
- **Likely human error:** the reader assumes a result came from the current
  graders and conventions.
- **Consequence:** results cannot be traced to the software that produced
  them. Log times are local without a time zone.
- **Where:** `gnclab/cli.py:10` (no `--version`); `gnclab/state.py:62-66`
  (events carry no version); only the M10 project asks for commit hashes
  (`projects/m10_sil_verification_campaign.md:54`).
- **How confirmed:** ran `gnclab --version` (usage error); read
  `state.json` and `log.jsonl`.
- **Proposed fix:** add `--version`; stamp each event with the gnclab
  version and an ISO time with offset; give every project brief the same
  report header (commit, gnclab version, seeds, frames, units, time
  scale).

### HF-15 (low) Onboarding documents are stale or assume tools a colleague does not have

- **Task:** T1 and T7 for a new colleague.
- **Likely human error:** the colleague follows the documents literally.
- **Consequence:** confusion and lost time, and a wrong picture of the
  program before the first lesson.
  - `README.md:110` says `progress/` and `PROGRESS.md` hold the original
    author's progress. Both are empty now.
  - `docs/glossary.md` describes the retired course: it links to
    `docs/weeks/` and `schedule.md` (neither exists) and says the
    curriculum builds its own ESC, while `hardware/drone.md` and the M02
    brief use a stock 4-in-1 ESC.
  - `projects/m01_attitude_toolkit.md:15-18` makes the Basilisk
    cross-check mandatory and assumes "you already have Basilisk in your
    mission studio". Neither the README nor `pyproject.toml` says how to
    install it.
- **How confirmed:** file reading and `ls`.
- **Proposed fix:** update the README paragraph; rewrite or archive the
  glossary; add a short "Install Basilisk" section (or make the M01
  cross-check optional with scipy as the second reference).

### HF-16 (low) Figures: text in images, sliders without units, one slow explorer, no countdown

- **Task:** T2 and T3, long sessions on a laptop screen.
- **Likely human error:** misreading small numbers, or a unit, in a
  figure.
- **Consequence:** small. Matrix values in the explorers are drawn into
  the PNG (`gnclab/viz.py:53-56`), so the learner cannot zoom them with
  the browser, copy them, or read them with a screen reader. Slider names
  without units: `azimuth`, `angle`, `yaw/pitch/roll` (degrees) next to a
  workspace in radians (`gnclab/viz.py:59-62,84-87`); `x0`, `xdot0`
  (`gnclab/viz_m08.py:115-119`); `t_f` (`gnclab/viz_m09.py:89`). Other
  sliders have units (`i_deg`, `altitude_km`), so the pattern is
  inconsistent. `polhode_explorer` takes 0.85 s per redraw with continuous
  update, so dragging lags (`gnclab/viz_m02.py:101`). The interview timer
  is not visible while the user answers (`gnclab/interview.py:34`).
- **How confirmed:** headless run of every explorer with timing; code
  reading.
- **Proposed fix:** print matrices as cell output text; add units to every
  slider description; `continuous_update=False` on slow explorers; show
  the time limit and the elapsed time.

## 4. What works well (keep it)

- The graders name convention errors. A deliberately active `R3` gave
  "It equals the transpose: you built the ACTIVE matrix."
- Every workspace header states frames, units, quaternion order and
  product, and the error-quaternion definition, and the definitions agree
  across M06, M07 and M10.
- Drill prompts state their units. Where the drills use km and the code
  uses m, the header says so.
- Syntax and import errors in the workspace are shown clearly per check.
- `gnclab reset` needs `--yes`; the state file is written atomically.
- The drone labs put safety rules first: props off for bench work, kill
  switch test every session, tether, failsafes tested with props off, one
  change per flight.

## 5. Outside my area (for the other threads)

- HF-1 is also a correctness issue for thread 1 (simulation correctness).
- HF-8 (no grader timeout) and HF-13 (error handling) also concern
  thread 3 (code quality and tests): no tool test checks drill
  tolerances, the printed expected value, or the exam gate.
- HF-9 (encoding, Windows platform statement) and HF-15 (stale documents)
  also concern thread 4 (build and documentation).
- The request's "[Module X] is unfinished" placeholder was not filled in.
  Someone should ask Burki which module it means.

## 6. Plan for a usability test with real users

A review cannot replace watching people. This plan checks the findings
above and finds the ones I could not see.

**Participants (5–6):** two engineers new to ADCS/GNC, two students, and
one or two colleagues on Windows. If possible, include one person with a
colour-vision deficiency. Nobody who built the tool.

**Setup:** each participant's own laptop (single screen, 13–15 inch).
Fresh clone. One session at 150 % browser zoom, one keyboard only. A
moderator who does not help, and screen and audio recording.
60–90 min per session. Run one pilot session with Burki first.

**Tasks (think aloud):**

1. Install from the README and get to the first `gnclab check` (T1).
   Measure time to first result and every point where they get stuck.
2. Open M01 L2. Run the cells, change a prepared workspace function in the
   editor, re-run the cell, then run `gnclab check` (T2, HF-7). Note if
   they notice the disagreement and what they conclude.
3. Run `gnclab check` on a prepared workspace file that contains a loop
   that never ends (T2, HF-8). Note how long they wait and what they do.
4. A 15-minute drill session (T3). Log every answer where the tool's verdict
   and the participant's belief differ (HF-1, HF-6). Interrupt them once
   with Ctrl-C and ask them to continue (HF-13).
5. Show a prepared `PROGRESS.md` and a prepared state with a stale ✅ and
   a failed exam. Ask: "Which lessons are verified? How good is retention?
   What do you do next?" Compare with the truth (HF-3, HF-4, HF-5).
6. Read the M07 Bode plot and state the gain margin in dB (HF-11).
7. Pull a newer course version after they ran a notebook (HF-2). Note what
   they do with the conflict and whether they see the changed lesson.
8. Pairs: participant B reviews participant A's short M01 result. Ask B
   which software version, conventions and seeds produced it, and whether
   B can reproduce one number (HF-12, HF-14).

**Measures:** task success, time, errors by type (unit, frame, sign,
convention, wrong belief about state), recovery without help, NASA-TLX
workload after tasks 2 and 4, and SUS at the end.

**Analysis:** rank observed problems by the consequence of the error, as
in this audit. Feed confirmed and new problems back into AUDIT.md.
