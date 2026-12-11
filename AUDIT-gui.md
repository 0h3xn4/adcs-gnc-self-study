# Audit: GUI and UX (Phase 1, thread 2 of 5)

Target: `0h3xn4/adcs-gnc-self-study` at `main` = `0bac946` (version 0.10.0).
Date: 2026-12-11. Read-only audit: no code was changed.

This file contains no drill answers and no derivation targets. Where a
finding is about a spoiler, it names the place only.

## What the "GUI" is, and what I could run

gnclab has no web app and no desktop app. The user interface is:

1. The `gnclab` command line (`gnclab/cli.py`): `next`, `status`, `check`,
   `derive`, `drill`, `review`, `interview`, `exam-log`, `reset`, `lessons`.
2. The 42 lesson notebooks in JupyterLab (browser), with ipywidgets
   sliders from `gnclab/viz*.py` ("See it" cells) and the `check()` and
   `derive()` calls from `gnclab/__init__.py`.

What I ran, on Linux (Python 3.13.18, JupyterLab 4.6.7, ipywidgets 8.1.9),
on a scratch copy of the repository with `GNCLAB_ROOT` and
`GNCLAB_PROGRESS_DIR` set to scratch folders (`progress/` was never touched):

- Every CLI command, with valid input, invalid input, EOF and Ctrl-C.
- All 42 notebooks, executed top to bottom with nbclient against the
  unmodified (stub) workspace.
- Every interactive slider of every `viz*.py` explorer, at all corner
  combinations of its range (timing, exceptions, warnings).
- JupyterLab in headless Chromium (Playwright): "Run All Cells" on
  m01.L1, m01.L2, m02.L2, m03.L2, m07.L1 and m08.L5; slider operation with
  the keyboard only; screenshots.

What I could **not** run:

- Windows (native or WSL) and macOS. One Windows finding (GUI-7) is
  reproduced only by forcing a cp1252 output encoding on Linux.
- VS Code or classic Notebook front-ends.
- Real users. All "new user" judgements are mine.

Screenshots (project files): `audit/gui/m01-L1-axis-angle-explorer.png`,
`audit/gui/m08-L5-cw-explorer.png`.

## Summary

| ID | Severity | Title |
| --- | --- | --- |
| GUI-1 | high | Package docstring shows a correct derivation answer |
| GUI-2 | medium | `gnclab check` has no timeout: a hanging learner function freezes CLI and notebook with no message |
| GUI-3 | medium | Notebook cells that import `workspace` keep running old code after the learner edits it |
| GUI-4 | medium | A grader regression after a first pass is hidden: `next` moves on, `status` can show done |
| GUI-5 | medium | Slider labels lack units and frames (deg/rad, m, m/s, rad/s) |
| GUI-6 | medium | Lesson notebooks go stale after an update; `lessons --force` silently deletes learner notes |
| GUI-7 | medium | Native Windows console: `status` and `next` crash with UnicodeEncodeError |
| GUI-8 | low | Syntax error in the workspace prints the same traceback once per check and is recorded as 0/N |
| GUI-9 | low | Ctrl-C or EOF in `drill`, `review`, `interview`, `derive` prints a Python traceback; no quit command |
| GUI-10 | low | `skip` in a drill is scored as wrong and resets the review box, without saying so |
| GUI-11 | low | Unknown concept id in `gnclab drill` crashes with KeyError; concept ids cannot be listed |
| GUI-12 | low | `gnclab exam-log` records any module and any score (e.g. m99, 42/10, -3/10) |
| GUI-13 | low | Numeric options and `--module` are not validated (`-r -1`, `-n 0`, `-t -5`, `--module m99`) |
| GUI-14 | low | `interview`: fixed "/mock-interview m01" pointer, no visible timer, silent re-prompt |
| GUI-15 | low | `derive` parse errors show raw sympy messages; "2 phi" and "30 deg" are rejected without a hint |
| GUI-16 | low | Id typos dump all 42 lesson ids; no case folding; `check m01` not accepted |
| GUI-17 | low | `gnclab status` columns shift for long lesson titles |
| GUI-18 | low | Polhode explorer redraw takes about 1 s per slider step; drags lag |
| GUI-19 | low | `gnclab check` prints nothing for 3–4 s |
| GUI-20 | low | Drill prompts mix "row 3, column 1" and "element (1,3)" |
| GUI-21 | low | Frame explorer: overlapping axis labels; red/green as the only axis colour cue |

Things that work well (checked): unknown lesson/module/derivation ids give
a clean one-line error (except GUI-11); drill input is re-asked on bad
format and on wrong vector length; `reset` lists the files and needs
`--yes`; `derive` never echoes the target; all 42 notebooks run top to
bottom with only the expected "not implemented" errors in the
"See it — with your own code" cells; every explorer is stable at every
slider corner; sliders work with the keyboard (focus the handle, arrow
keys); state is saved atomically after each answer, so an interrupted
drill keeps the answers already given.

## Findings

### GUI-1 — Package docstring shows a correct derivation answer

- **Severity:** high. **Confirmed:** reproduced.
- **Where:** `gnclab/__init__.py:7`.
- **What:** The usage example in the package docstring passes an
  expression to `derive()` for one of the Module 1 derivations. That
  expression is accepted as correct by `gnclab.derive.is_correct`. The
  docstring is shown by `help(gnclab)`, by Jupyter's `gnclab?`, and by
  IDE hover. This breaks the program's own rule that derivation targets
  are never shown, in a file that is not marked as a spoiler. I checked
  all other `derive("mXX.DN", "<expr>")` examples in `lessons/`, `docs/`,
  `projects/`, `README.md` and `gnclab/*.py`: this is the only one that is
  correct.
- **Fix:** Replace the example with `derive("m01.D1", "...")` (prints the
  task only) or with a deliberately wrong expression. Add a tool test that
  every `derive(...)` example outside spoiler files is not accepted.

### GUI-2 — `gnclab check` has no timeout; a hang freezes CLI and notebook

- **Severity:** medium. **Confirmed:** reproduced (an endless loop added to
  a scratch copy of `workspace/m01_attitude.py`: `gnclab check m01.L1`
  printed nothing and was still running when killed after 25 s).
- **Where:** `gnclab/grading.py:30-35` (`subprocess.run(..., capture_output=True)`
  with no `timeout`); pytest itself runs without a per-test timeout.
- **What:** An iterative solver that does not converge (Kepler's equation,
  Lambert, a filter loop) is a normal beginner mistake. The CLI and the
  notebook `check()` cell then hang with no output, because all output is
  captured until the end. The learner cannot tell "slow" from "stuck".
- **Fix:** Pass a timeout to `subprocess.run` (for example 60 s, or a
  per-lesson value in the content file) and print "Grader stopped after
  N s: a function did not return (endless loop?)". Optionally add a
  per-test timeout in the pytest plugin so the report names the check
  that hung.

### GUI-3 — Notebook cells keep running old workspace code after an edit

- **Severity:** medium. **Confirmed:** reproduced with a Jupyter kernel
  (import `workspace.m01_attitude`, edit the file, re-run the same cell:
  the cell still sees the old module).
- **Where:** 30 lesson sources import the learner's module in the kernel,
  for example `lessons/m01/L2_euler_angles.md:137`,
  `lessons/m01/L4_kinematics.md:115`, `lessons/m07/L1_linear_systems.md:162`.
  No lesson mentions a kernel restart or `importlib.reload`.
- **What:** `check()` runs the grader in a new process, so it sees the new
  code. The "See it — with your own code" cells run in the kernel, so they
  keep the old code. The learner fixes a function, the grader turns green,
  but the plot under it still shows the old (wrong) behaviour, or the
  reverse. The learner can draw a wrong conclusion about what their code
  does.
- **Fix:** Put `%load_ext autoreload` and `%autoreload 2` in the first code
  cell that `gnclab lessons` generates (in `gnclab/notebooks.py`), or use
  `importlib.reload(att)` in each own-code cell. Mention it once in the
  README "Daily loop".

### GUI-4 — A grader regression after a first pass is hidden

- **Severity:** medium. **Confirmed:** reproduced (record 10/10, then 3/10
  for m01.L1: `gnclab next` says "Derive on paper … m01.D1" and does not
  mention the failing grader; `status` shows "grader 3/10").
- **Where:** `gnclab/state.py:110-115` (`grader_done` is set once with
  `setdefault` and never cleared); `gnclab/progress.py:17,24,40` use
  `grader_done`, not the latest result.
- **What:** Lessons invite refactoring (for example the m01.L3 notebook asks
  the learner to rewrite an m01.L1 function and re-run the m01.L1 check).
  If the refactor breaks the code, `next` moves on, and once derivations
  and drills are done the lesson shows ✅ beside "grader 3/10". The
  learner keeps broken code that later lessons and projects build on.
- **Fix:** Base "done" on the latest grader result, or keep `grader_done`
  but have `next` and `status` flag "regressed: last check 3/10" in front of
  the other steps. Ask before changing the meaning of `grader_done` in
  `state.json` (file format).

### GUI-5 — Slider labels lack units and frames

- **Severity:** medium. **Confirmed:** reproduced (screenshots) and code reading.
- **Where:** labels come from the Python argument names:
  `gnclab/viz.py:60-62` (azimuth, elevation, angle: deg, not shown),
  `gnclab/viz.py:85-87` (yaw, pitch, roll: deg, not shown; sequence 3-2-1 not
  shown), `gnclab/viz_m02.py:64` (boom: unit not shown),
  `gnclab/viz_m02.py:101` (I2: unit not shown), `gnclab/viz_m07.py:44`
  (wn: rad/s not shown), `gnclab/viz_m08.py:116-119` (x0, y0, xdot0, ydot0:
  m and m/s and the radial/in-track meaning not shown; only the plot axes
  say it), `gnclab/viz_m09.py:89` (t_f: s not shown). Other sliders use a
  code-style suffix (`fpa_deg`, `altitude_km`, `sigma_range_m`), so the
  style is also inconsistent.
- **What:** The course teaches people who will carry conventions into real
  designs. A slider labelled "angle" with value 60.00 does not say deg or
  rad; "x0" does not say radial. The readout text sometimes repeats the
  unit, sometimes not.
- **Fix:** Give every slider a `description` with unit and, where relevant,
  frame, for example "azimuth of e in N (deg)", "x0 radial (m)",
  "ẋ0 radial (m/s)", "ωn (rad/s)", and set `style={"description_width": "initial"}`
  so long labels are not cut. Add a tool test that every slider
  description contains a unit in parentheses or "(–)".

### GUI-6 — Notebooks go stale after an update; `--force` deletes notes

- **Severity:** medium. **Confirmed:** reproduced (appended text to
  `lessons/m01/L3_quaternions.md`, ran `gnclab lessons`: "Nothing to build",
  notebook unchanged; added a learner cell to the notebook, ran
  `gnclab lessons --force --module m01`: the cell was gone, no warning).
- **Where:** `gnclab/notebooks.py:47-51`; `gnclab/cli.py:48-50` help text.
- **What:** When lesson sources change (a fix after this audit, or a
  colleague pulls a new version), the learner keeps reading the old
  notebook and gets no notice. The only way to update is `--force`, which
  overwrites every notebook in scope, including the learner's own cells
  and notes (the lessons ask the learner to write code in the notebook,
  e.g. m01.L2 "show gimbal lock with your own code").
- **Fix:** Store a hash of the source `.md` in the notebook metadata.
  `gnclab lessons` (and `gnclab next`) then lists notebooks whose source
  changed. `--force` first copies the old notebook to `X.ipynb.bak` (or
  refuses when the notebook has cells that the source does not have) and
  prints what it replaced.

### GUI-7 — Native Windows console: `status` and `next` crash

- **Severity:** medium (only if colleagues use native Windows; the README
  says Windows works through WSL). **Confirmed:** reproduced on Linux with
  `PYTHONIOENCODING=cp1252`: `gnclab status` ends in
  `UnicodeEncodeError: 'charmap' codec can't encode character '⬜'`.
  Not run on Windows itself.
- **Where:** output with ⬜ 🟨 ✅ █ ░ ✓ ✗ … in `gnclab/progress.py:72,89`,
  `gnclab/grading.py:48`, `gnclab/drills.py:41-44`, `gnclab/interview.py:34`.
  Also, by code reading: `read_text()`/`write_text()` without `encoding=` in
  `gnclab/notebooks.py:49` (lesson Markdown contains non-ASCII such as ·, —,
  θ) and `gnclab/progress.py:116`.
- **What:** A colleague on native Windows (or with output piped to a file
  on Windows) cannot see progress at all.
- **Fix:** Pass `encoding="utf-8"` to every file read and write, and call
  `sys.stdout.reconfigure(errors="replace")` (or `encoding="utf-8"`) at the
  start of `cli.main`. State in the README which Windows setups are
  supported.

### GUI-8 — Syntax error: same traceback once per check, recorded as 0/N

- **Severity:** low. **Confirmed:** reproduced (one syntax error in the
  scratch workspace gives 10 identical 4-line SyntaxError blocks for
  m01.L1, and `log.jsonl` records a 0/10 grader run).
- **Where:** `gnclab/grading.py:46-54`, `gnclab/pytest_plugin.py:30-46`.
- **Fix:** Import the workspace module once before running pytest; on
  failure print one clear message ("workspace/m01_attitude.py line 166:
  SyntaxError") and do not record a grader result. The same applies to a
  module-level `sys.exit` (reproduced: shown as "SystemExit: 3" ten times).

### GUI-9 — Ctrl-C or EOF prints a Python traceback; no quit command

- **Severity:** low. **Confirmed:** reproduced for `drill`, `interview` and
  interactive `derive` (SIGINT and closed stdin).
- **Where:** `gnclab/drills.py:23`, `gnclab/interview.py:34,41`,
  `gnclab/cli.py:78`.
- **What:** The only way to stop a 15-concept review early is Ctrl-C,
  which shows a traceback that looks like a crash. Answers already given
  are saved, but the learner is not told that.
- **Fix:** Catch `KeyboardInterrupt` and `EOFError` in `cli.main`, print
  "Stopped. N answers saved.", exit 130. Accept `q`/`quit` at the drill
  prompt.

### GUI-10 — `skip` is scored as wrong without saying so

- **Severity:** low. **Confirmed:** reproduced; code reading
  `gnclab/drills.py:24-26,36` and `gnclab/state.py:85`.
- **What:** `skip` (offered in the error hint) records a wrong answer and
  moves the concept back to box 1. That may be the intended rule, but the
  prompt does not say it, so a learner who skips because of an
  interruption loses review progress without knowing.
- **Fix:** Say it in the hint ("'skip' counts as wrong"), or add a separate
  "pass, do not score" option. Ask the owner which rule is intended.

### GUI-11 — Unknown concept id crashes; concept ids cannot be listed

- **Severity:** low. **Confirmed:** reproduced (`gnclab drill m01.nonsense`
  → `KeyError: 'm01.nonsense'` traceback).
- **Where:** `gnclab/content/__init__.py:47-51` (raises `KeyError`, unlike
  `module()`, `lesson()`, `derivation()` which raise a clean `SystemExit`);
  `gnclab/cli.py:27` help text mentions concept ids, but no command lists them.
- **Fix:** Raise `SystemExit` with the known ids of that module; let
  `gnclab drill m01 --list` print the concept ids and titles.

### GUI-12 — `exam-log` records any module and any score

- **Severity:** low. **Confirmed:** reproduced (`exam-log m99 42` and
  `exam-log m01 -3` both print "Recorded." and are stored in `state.json`).
- **Where:** `gnclab/cli.py:39-43,89-92`, `gnclab/state.py:139-146`.
- **What:** The examiner skills write through this command. A typo in the
  module id or score corrupts the exam history, and an unknown module
  never shows in `status`.
- **Fix:** Check the module id with `content.module()` and `0 <= score <= 10`.

### GUI-13 — Numeric options and `--module` are not validated

- **Severity:** low. **Confirmed:** reproduced.
- **Where:** `gnclab/cli.py:28,32,36-37,50`.
- **What:** `drill -r -1` and `-r 0` print "Score: 0/0"; `interview -n 0`
  asks nothing; `interview -t -5` says "over time" at 0 s;
  `lessons --module m99` says "Nothing to build (use --force …)", which
  sends the learner to the destructive option for a typo.
- **Fix:** Use an argparse type for positive integers; check `--module`
  against `content.MODULES`.

### GUI-14 — `interview`: fixed pointer, no visible timer, silent re-prompt

- **Severity:** low. **Confirmed:** reproduced and code reading.
- **Where:** `gnclab/interview.py:45` always prints `/mock-interview m01`;
  `gnclab/interview.py:34-36` shows the limit only before and after;
  `gnclab/interview.py:40-43` re-asks on "3" or "x" with no message.
- **Fix:** Use the modules that were drilled in the pointer; print the
  time left or a "time is up" line when the limit passes (a background
  timer or a simple elapsed check on Enter is enough); say "type 0, 1 or 2".

### GUI-15 — `derive` and drill input: raw parser messages

- **Severity:** low. **Confirmed:** reproduced (`derive m01.D1 "2 phi"` →
  "Sympify of expression 'could not parse '2 phi'' failed, because of
  exception being raised: SyntaxError …"; drill answer `30 deg` → "give 1
  number; you gave 2").
- **Where:** `gnclab/derive.py:61-62`, `gnclab/answers.py:21-26,39`.
- **Fix:** Map parse errors to one line: "Could not read '2 phi'. Write
  products with *, e.g. 2*phi." For drills, accept `30 deg` / `30deg` or
  say "write 30*deg".

### GUI-16 — Id typos: long dump, no case folding, `check m01` refused

- **Severity:** low. **Confirmed:** reproduced (`check M01.L1`, `check m1.L1`,
  `check m01` each print all 42 lesson ids).
- **Where:** `gnclab/content/__init__.py:39-44`.
- **Fix:** Lower-case and zero-pad the id; suggest the closest match
  (`difflib.get_close_matches`); for a module id, list only its lessons.

### GUI-17 — `status` columns shift for long titles

- **Severity:** low. **Confirmed:** reproduced (m02.L1, m04.L2 rows).
- **Where:** `gnclab/progress.py:94` (title padded to 42, not truncated).
- **Fix:** Truncate with "…" or compute the width from the longest title.

### GUI-18 — Polhode explorer lags while dragging

- **Severity:** low. **Confirmed:** measured, 1.08 s per redraw at the
  slowest corner; other explorers ≤ 0.33 s.
- **Where:** `gnclab/viz_m02.py:101-103`; no explorer sets
  `continuous_update=False`.
- **Fix:** Set `continuous_update=False` on sliders of explorers slower
  than about 0.2 s (polhode, consistency, Wahba, elements), or use
  `interact_manual` there.

### GUI-19 — `check` is silent for 3–4 s

- **Severity:** low. **Confirmed:** measured (3.3–3.9 s before the first line).
- **Where:** `gnclab/grading.py:30`.
- **Fix:** Print "Running the m01.L1 grader…" before the subprocess starts.

### GUI-20 — Drill prompts mix two index styles

- **Severity:** low. **Confirmed:** reproduced (m01.L1 drill: "row 3,
  column 1" and "element (1,3)" in the same session). The workspace is
  0-based Python, so "(1,3)" is ambiguous for a learner who just coded it.
- **Where:** prompt texts in `gnclab/content/m01.py` (spoiler file; not
  quoted further).
- **Fix:** Use one wording everywhere, "row i, column j (1-based)".

### GUI-21 — Frame explorer: label overlap and colour-only cue

- **Severity:** low. **Confirmed:** screenshot
  `audit/gui/m01-L1-axis-angle-explorer.png` (labels b2/n3 and b3/n2
  overlap at the default setting).
- **Where:** `gnclab/viz.py:26-29`.
- **What:** Axes are red/green/blue; labels exist, so colour is not the
  only cue, but when labels overlap a colour-vision-deficient learner
  loses the cue. Detail for the human-factors thread.
- **Fix:** Offset labels from the reference-axis labels; use line style
  (solid/dashed) for N vs B in addition to colour.

## Outside my area (for the other threads)

- **Security / build:** `gnclab/derive.py:21` and `gnclab/answers.py:23`
  call `sympy.sympify` on typed text, which evaluates Python. Local and
  self-inflicted only, so low, but `parse_expr` with a restricted
  transformation set would be safer.
- **Build / docs:** lesson notebooks are committed and the learner edits
  them; a `git pull` of lesson fixes will then conflict. Related to GUI-6.
- **Human factors:** GUI-4 (progress shows done while the grader fails)
  and GUI-3 (stale results in the notebook) are "is the state visible"
  problems; GUI-5 is a unit/frame-convention problem.
- **Code quality:** `content.concept()` is the only lookup that raises
  `KeyError` instead of a clean error (GUI-11).
- **Not reproduced:** in one headless batch run, two notebooks
  (m01.L1, m03.L2) took about 300 s each; run alone, every cell finished
  in under 3 s. I could not reproduce it and do not report it as a finding.
