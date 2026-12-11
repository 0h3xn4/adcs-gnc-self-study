# Audit 4: build, installers, dependencies, security, performance, documentation

- Target: `0h3xn4/adcs-gnc-self-study`, `main` at `0bac946` (version 0.10.0).
- Date: 2026-12-11. Phase 1 (audit only). No code was changed.
- Context from the brief: about to be shared with colleagues; stated
  platforms are browser and desktop (Windows and Linux).
- Confirmation levels: **reproduced** (I ran it and saw the failure),
  **simulated** (I reproduced the mechanism on Linux, not on the target
  platform), **code reading** (not run).

## What I ran

| Check | Result |
| --- | --- |
| Clean `pip install -e .`, Python 3.13 | OK, 22 s, venv 724 MB |
| Clean install with Python 3.10 (lowest allowed) | OK |
| Unit tests, Python 3.13 and 3.10 | 340 passed, 65 skipped (16 lecture tests and 49 e2e tests skipped by design) |
| End-to-end tests (`GNCLAB_E2E=1`) with today's dependency versions | **Hangs** at the first lesson notebook (BLD-08) |
| Same, with `ipykernel` 6.31 instead of 7.4 | CLI and drill tests pass; hangs at the 5th notebook (BLD-08) |
| Non-editable install (`pip install .`) | Broken (BLD-04) |
| `pip-audit` on the 130 packages resolved today | No known vulnerabilities |
| `pip-audit` on the minimum versions that `pyproject.toml` allows | 19 advisory IDs (BLD-05) |
| `npm audit` on `lectures/build/package-lock.json` | 1 moderate (BLD-15) |
| Secret scan of the full git history (tokens, keys) | Nothing found |
| Author e-mail addresses in history | Personal address on 27 commits (BLD-01) |
| Relative links in all Markdown files (outside `archive/`) | 1 broken (BLD-19) |
| CLI start-up time | about 1.2 s per command (BLD-16) |

Not run: Windows, macOS, the lecture build (`.[lectures]`, manim, LaTeX), and a
complete e2e pass (it hangs here, BLD-08; CI passes it on GitHub runners).

## Findings, ranked

| ID | Severity | Title |
| --- | --- | --- |
| BLD-01 | High | Owner's personal e-mail address is published on every merge |
| BLD-02 | High | Windows: text files use the locale encoding, so two commands crash or garble text |
| BLD-03 | High | Stated platforms (desktop app, Windows) are not what the repo supports or tests |
| BLD-04 | Medium | A non-editable install silently grades nothing ("0/0 checks passed") |
| BLD-05 | Medium | Minimum versions allow JupyterLab, pytest and Markdown with known vulnerabilities |
| BLD-06 | Medium | No pinned or tested dependency set for learners; CI tests one Python on one OS |
| BLD-07 | Medium | The running version cannot be seen and no version is tagged |
| BLD-08 | Medium | End-to-end notebook test hangs on some machines; CI jobs have no time limit |
| BLD-09 | Medium | `main` has no branch protection; work-in-progress commits reached `main` before |
| BLD-10 | Medium | A damaged `progress/state.json` stops every command with a traceback |
| BLD-11 | Medium | Lecture verification records cannot be re-run by a reviewer |
| BLD-12 | Medium | Documentation is written for the owner, not for colleagues |
| BLD-13 | Medium | Lecture code is never tested in CI |
| BLD-14 | Low | Typed answers are evaluated as Python code |
| BLD-15 | Low | Lecture slide renderer: vulnerable KaTeX, undeclared Playwright |
| BLD-16 | Low | Every CLI command loads scipy and sympy first (about 1.2 s) |
| BLD-17 | Low | `gnclab reset --yes` deletes files it did not create and can stop half-way |
| BLD-18 | Low | Progress, including exam notes, is committed to a public repository by design |
| BLD-19 | Low | Small documentation defects |

---

### BLD-01 (High): owner's personal e-mail address is published on every merge

- **Where:** git history of `main` (public repository). 27 commits, among
  them every squash merge, the newest `0bac946` (today). Rule against it:
  `CLAUDE.md:50`, `HANDOFF.md:31`. Open item: `HANDOFF.md:41`.
- **What:** squash merges made through GitHub use the account's primary
  e-mail address as author. That address is a personal mailbox, not a
  GitHub no-reply address. The repository is public, so the address is
  visible to anyone, and each new merge adds one more commit with it.
  (The address is deliberately not written in this report.)
- **Confirmed:** reproduced (`git log --format=%ae`, repository visibility
  `public` from the REST API).
- **Proposed fix:** owner only, in GitHub settings, Emails: turn on "Keep
  my email addresses private" and "Block command line pushes that expose
  my email". New merges then use the no-reply address. Removing the
  existing 27 occurrences needs a history rewrite and a force push:
  **needs your decision** (it breaks every clone and open branch).

### BLD-02 (High): Windows: text files use the locale encoding

- **Where:** `gnclab/progress.py:116`, `gnclab/notebooks.py:49`,
  `gnclab/state.py:50,59,66`, `gnclab/grading.py:39`,
  `gnclab/pytest_plugin.py:51`; also `tests/test_e2e.py` (`read_text()`).
- **What:** these calls read and write text without `encoding=`. On
  Windows with Python 3.10 to 3.14 the default is the ANSI code page
  (cp1252), not UTF-8.
  - `gnclab status --write` writes "✅", "🟨", "⬜" to `PROGRESS.md` and
    stops with `UnicodeEncodeError`.
  - `gnclab lessons --force` cannot decode 2 of the 42 lesson sources
    (`UnicodeDecodeError`) and builds the other 40 with garbled symbols
    (Greek letters, ≈, ×, → become mojibake in the notebook the learner
    reads). A lesson with garbled maths is a correctness risk.
- **Confirmed:** simulated. `python -X warn_default_encoding` lists each
  call; I checked every lesson file against cp1252 and encoded the status
  marks with cp1252. Not run on Windows (no Windows machine here).
- **Proposed fix:** pass `encoding="utf-8"` to every text read and write
  in `gnclab/` and `tests/`. Add a Windows job to CI (see BLD-06). A test
  can run the suite with `-X warn_default_encoding -W error::EncodingWarning`
  to catch new cases on Linux.

### BLD-03 (High): stated platforms do not match what the repo supports

- **Where:** `README.md:40` (`source .venv/bin/activate`), `README.md:117`
  ("Linux or macOS … Windows works through WSL"),
  `.github/workflows/tool-tests.yml:22,33` (`ubuntu-latest` only),
  `graders/m10/_support.py:316-375` (builds `libgnc.so` with `gcc -fPIC`
  and loads it with `ctypes`).
- **What:** the audit brief says the program runs in the browser and as a
  desktop app on Windows and Linux. The repository has no desktop app and
  no installer. It is a command-line tool plus Jupyter notebooks (the
  "browser" part is JupyterLab). The README supports Linux and macOS and
  sends Windows users to WSL. CI never runs on Windows or macOS, so the
  Module 10 C build, the notebook widgets and the CLI are untested there.
  Colleagues on native Windows will hit BLD-02 first and the C grader next.
  (The separate phone app in `gnclab-lectures` is outside this target.)
- **Confirmed:** code reading and CI configuration.
- **Proposed fix:** **needs your decision.** Either (a) state "Linux,
  macOS, or Windows through WSL" as the supported platforms in the brief
  and README, or (b) support native Windows: fix BLD-02, make the C build
  produce a `.dll` with MinGW or MSVC, add `windows-latest` to CI, and
  write Windows install steps.

### BLD-04 (Medium): a non-editable install silently grades nothing

- **Where:** `gnclab/paths.py:18`, `pyproject.toml:31`,
  `gnclab/grading.py:36-58`.
- **What:** `repo_root()` is "the folder that contains the `gnclab`
  package". After `pip install .` or `pipx install` that folder is
  `site-packages`, so there are no graders and no lessons there. Result:
  `gnclab check m01.L1` prints "m01.L1: 0/0 checks passed" with no reason,
  and records 0/0 in the progress state. `gnclab lessons --force` prints
  "Nothing to build". The wheel also ships the `workspace` stub package
  into `site-packages`, where it can shadow the learner's own
  `workspace/` when Python runs outside the repository.
- **Confirmed:** reproduced in a fresh virtual environment.
- **Proposed fix:** in `repo_root()`, check that `graders/` and `lessons/`
  exist and stop with "run `pip install -e .` inside the course folder, or
  set GNCLAB_ROOT". In `grading.check`, treat an empty result list as an
  error with a message, and do not record it. Remove `workspace*` from
  `[tool.setuptools.packages.find]` (the graders put the repo root on
  `PYTHONPATH` already). Confirm with a test that installs non-editable.

### BLD-05 (Medium): minimum versions allow known-vulnerable packages

- **Where:** `pyproject.toml:14` (`pytest>=8`), `:17` (`jupyterlab>=4`),
  `:25` (`markdown>=3.5`, lectures extra).
- **What:** a fresh install today resolves to safe versions. But an
  existing environment that already holds an old version satisfies the
  floor, and pip does not upgrade it. At the floors, `pip-audit` reports:
  - JupyterLab 4.0.0: 17 advisory IDs (about 14 distinct issues), fixed
    up to 4.6.4. Several need only that the user opens a crafted notebook
    or Markdown file, or clicks a link in it (for example CVE-2024-22420,
    CVE-2024-43805, CVE-2025-59842, CVE-2026-40171; CVE-2024-22421 can
    leak the server token). Colleagues will exchange
    notebooks, so this matters once the course is shared.
  - pytest 8.0.0: CVE-2025-71176 (fixed in 9.0.3).
  - Markdown 3.5: CVE-2025-69534 (fixed in 3.8.1).
- **Confirmed:** reproduced (`pip-audit --no-deps --disable-pip` on a
  requirements file with the floor versions).
- **Proposed fix:** raise the floors to `jupyterlab>=4.6.4`,
  `pytest>=9.0.3`, `markdown>=3.8.1`. Add a `pip-audit` step to CI or
  enable Dependabot alerts.

### BLD-06 (Medium): no pinned, tested dependency set; narrow CI matrix

- **Where:** `pyproject.toml:9-21` (lower bounds only),
  `.github/workflows/tool-tests.yml:27,38` (Python 3.12 only).
- **What:** each install resolves to whatever is newest that day (today:
  numpy 2.5, scipy 1.18, ipykernel 7.4). Two colleagues who install a week
  apart can get different numerical libraries, and a breaking release can
  stop the graders or change results with no change in this repository.
  BLD-08 shows how a newer ipykernel changes test behaviour here.
  The lecture pipeline already has `lectures/pipeline/constraints-lectures.txt`;
  the learner install has nothing similar. `requires-python >=3.10` is
  claimed, but CI tests only 3.12. (I ran the unit tests on 3.10 and 3.13:
  they pass.)
- **Confirmed:** code reading; installs on 3.10, 3.12 and 3.13 reproduced.
- **Proposed fix:** commit a `constraints.txt` (tested versions), make the
  README install `pip install -e . -c constraints.txt`, and let CI test
  both the constraints and the newest versions. Add a matrix:
  Python 3.10 and newest; `ubuntu-latest`, plus `windows-latest` and
  `macos-latest` if BLD-03 option (b) is chosen.

### BLD-07 (Medium): the running version cannot be seen and no version is tagged

- **Where:** `gnclab/cli.py:10` (no `--version`), `CHANGELOG.md`
  (0.2.0 to 0.10.0), `CLAUDE.md:97-125` (release steps).
- **What:** `gnclab` has no `--version` option, and the version appears in
  no output, so a colleague cannot say which course version gave a
  result. The repository has 0 tags and 0 GitHub releases, although the
  changelog lists eleven versions. The release steps in `CLAUDE.md` tell
  Claude to create the tag through the REST API, but sessions get HTTP 403
  there, so the step never happens.
- **Confirmed:** reproduced (`gh api .../tags` and `.../releases` return
  empty lists; `gnclab --version` is an error).
- **Proposed fix:** add `gnclab --version` (read
  `importlib.metadata.version("gnclab")`) and print the version in
  `gnclab status` and in `PROGRESS.md`. Owner creates the missing tags by
  hand on the release merge commits: v0.2.0 `47e84e4`, v0.3.0 `07d69ab`,
  v0.4.0 `f41b2cb`, v0.5.0 `2bc9bcc`, v0.6.0 `e3eb75d`, v0.7.0 `ae0ce61`,
  v0.7.1 `1222bb7`, v0.8.0 `0b7d0c8`, v0.9.0 `ee1d22e`, v0.9.1 `5b82b40`,
  v0.10.0 `0bac946`. Change the release section of `CLAUDE.md` to say
  "the owner creates the tag", so the documented process matches what
  happens.

### BLD-08 (Medium): end-to-end notebook test hangs on some machines; CI jobs have no time limit

- **Where:** `tests/test_e2e.py:85` (`NotebookClient(..., timeout=600)`),
  `.github/workflows/tool-tests.yml` (no `timeout-minutes`).
- **What:** in this cloud container the e2e run stops on a notebook cell
  that opens an ipywidgets explorer ("See it" cells). Both the test process
  and the kernel sit idle, each waiting for the other (stack dumps of both
  taken with py-spy).
  - ipykernel 7.4.0 (what pip installs today): hangs at the first
    notebook, `lessons/m01/L1_frames_and_dcms.ipynb` cell 1, in 4 of 4
    pytest runs (Python 3.12 and 3.13).
  - ipykernel 6.31.0: passes the first four notebooks, then hangs at
    `lessons/m02/L2_euler_equations.ipynb` cell 1 (`polhode_explorer()`).
  - Run alone outside pytest, the same cells usually finish in about 2 s.

  The GitHub runner installs the same versions and passes today (e2e takes
  6 to 16 minutes), so the hang is intermittent and depends on the machine.
  Each hung cell waits up to 600 s, and without `timeout-minutes` a hung CI
  job runs until GitHub's 6-hour limit. A colleague who runs the documented
  e2e command can meet the same hang and has no way to tell it from a slow
  test.
- **Confirmed:** reproduced here (5 runs); not reproduced on the GitHub
  runner. Root cause not found.
- **Proposed fix:** add `timeout-minutes: 30` to both CI jobs; lower the
  per-cell timeout to about 120 s so a hang fails fast with the notebook
  name; in the e2e test, stub the widget explorers (or set an environment
  flag that makes them draw once without `interact`) so the test checks
  lesson code, not widget messaging. Pin `ipykernel` in the constraints
  file of BLD-06.

### BLD-09 (Medium): `main` has no branch protection

- **Where:** repository settings (`branches/main/protection` returns
  "Branch not protected"); `lectures/pipeline/safemerge.sh:2`.
- **What:** the only gate on `main` is the `safemerge.sh` script, which a
  session must choose to run. A direct push or a merge in the GitHub web
  page skips the checks. This has happened: `main` history contains
  commits marked "WIP … not yet audited; do not merge" (for example
  `c40814f`, `163d871`, `972b34e`, `a13d113`, `afdeb02`), which reached
  `main` through fast-forward pushes. Colleagues will pull `main`.
- **Confirmed:** reproduced (REST API; `git log`).
- **Proposed fix:** owner turns on branch protection (or a ruleset) for
  `main`: pull request required, checks `unit` and `e2e` required, no
  force push. Keep `safemerge.sh` as an extra check.

### BLD-10 (Medium): a damaged `progress/state.json` stops every command

- **Where:** `gnclab/state.py:47-53`; `README.md:100` ("commit it").
- **What:** `load()` calls `json.loads` with no error handling. If
  `state.json` is damaged, every command (`next`, `status`, `drill`,
  `check`) stops with a `JSONDecodeError` traceback. The README tells the
  learner to commit `progress/`. A learner who works on two computers
  gets a git merge conflict in `state.json`, and the conflict markers
  make it invalid JSON. Two terminals that run drills at the same time
  also overwrite each other's updates (load, change, save, no lock).
- **Confirmed:** reproduced (state file with merge-conflict markers);
  lost-update race by code reading.
- **Proposed fix:** catch the decode error and print which file is bad and
  how to recover it (for example `git checkout --theirs`), keep the last
  good copy as `state.json.bak`. Optionally rebuild state from
  `log.jsonl`. Document the two-computer case in the README.

### BLD-11 (Medium): lecture verification records cannot be re-run by a reviewer

- **Where:** every `lectures/mNN/*.verification.md`, line 5 or 6, for
  example `lectures/m01/L1_frames_and_dcms.verification.md:5`.
- **What:** each record says that numbers were "recomputed with
  /home/user/.venv-gnclab/bin/python (scratchpad …/chk.py …)". The
  scratchpad scripts are not in the repository and are gone with the
  container. A colleague who must review a lecture can read the claim but
  cannot repeat the check. The brief says a wrong number will be carried
  into real designs, so the evidence behind each number should be
  re-runnable.
- **Confirmed:** code reading (the cited scripts are not in git).
- **Proposed fix:** from now on, commit the verification scripts next to
  the record (for example `lectures/mNN/verify/LN_chk.py`), without book
  text, and make the record cite the repo path. For past lectures, note in
  each record that the script is lost. Check first that no script reveals
  drill answers (CLAUDE.md rule 2).

### BLD-12 (Medium): documentation is written for the owner, not for colleagues

- **Where:** `projects/m01_attitude_toolkit.md:17-18` ("you already have
  Basilisk in your mission studio"); `HANDOFF.md` (stale session handoff
  from 2026-12-08 in the repository root, says 34 lectures are not
  started); `CLAUDE.md:3` ("The owner is learning GNC"); `README.md:38-44`.
- **What:** a colleague who follows the README meets these problems:
  - The Module 1 project needs Basilisk but gives no install steps or
    version. The cross-check results depend on the Basilisk version and
    its quaternion convention.
  - `HANDOFF.md` sits next to the README and describes an old state of
    the lecture work. A new reader can take it as current.
  - The start section says `gnclab lessons` "builds the lesson notebooks",
    but they are committed, so a new user sees "Nothing to build".
  - The README does not say how to update a fork when a new course version
    comes out, or how to keep one's own `workspace/` code when pulling.
- **Confirmed:** code reading; "Nothing to build" reproduced.
- **Proposed fix:** add a short "For colleagues" section: supported
  platforms (BLD-03), install with constraints (BLD-06), how to update,
  where Basilisk comes from (version, `pip install` name). Move
  `HANDOFF.md` to `lectures/pipeline/` or delete it. Change the start text
  to "builds missing notebooks (they are already included)".

### BLD-13 (Medium): lecture code is never tested in CI

- **Where:** `tests/test_lectures.py:6` (`pytest.importorskip("manim")`),
  `.github/workflows/tool-tests.yml:29,40` (`pip install -e .`, no
  `[lectures]`).
- **What:** the 16 lecture tests always skip in CI, so
  `gnclab/lecture_anim.py` (1,015 lines), `gnclab/audio_audit.py` and the
  narration rules (respellings, symbol speech) have no automatic check on
  any pull request. A regression in the spoken form of a symbol would ship.
- **Confirmed:** reproduced (the test file reports "could not import
  'manim'").
- **Proposed fix:** move the pure text functions (`phonon_text`,
  `speakable`, respellings, the audit normaliser) into a module that does
  not import manim, and test them in the `unit` job. Or add a third CI job
  that installs `.[lectures]` with `constraints-lectures.txt` and system
  packages (cairo, pango).

### BLD-14 (Low): typed answers are evaluated as Python code

- **Where:** `gnclab/derive.py:21`, `gnclab/answers.py:23`;
  `.claude/skills/grade-derivation/SKILL.md:30`.
- **What:** `sympy.sympify` evaluates its input with Python `eval`.
  `gnclab derive m01.D1 "__import__('os').system('echo CODE_RAN') or phi"`
  runs the shell command. A learner can only run their own code this way,
  so the risk is small. It grows when text from a file reaches the command:
  the grade-derivation skill has Claude copy a final expression from a
  submitted photo or LaTeX file into `gnclab derive <id> "<expr>"`, and a
  shared notebook can contain such a call. A very large expression (for
  example a power tower) also hangs the command.
- **Confirmed:** reproduced.
- **Proposed fix:** parse with `sympy.parsing.sympy_parser.parse_expr`
  using an explicit `global_dict` without builtins, after a character
  whitelist (letters, digits, `+-*/^().,` and spaces) and a length limit.

### BLD-15 (Low): lecture slide renderer: vulnerable KaTeX, undeclared Playwright

- **Where:** `lectures/build/package.json:6`, `lectures/build/render.mjs:8`.
- **What:** `npm audit` reports KaTeX 0.16.11 as affected by
  GHSA-cg87-wmx4-v546 and GHSA-238p-pmpm-9mq7 (moderate; fixed in a later
  0.16.x). The slides are written by the maintainers, so the impact is
  low. `render.mjs` loads `playwright`, but `package.json` does not list
  it, so `npm ci` gives an incomplete set-up.
- **Confirmed:** reproduced (`npm audit --package-lock-only`); code reading.
- **Proposed fix:** update KaTeX to the newest 0.16.x and re-render one
  slide to compare; add `playwright` with a pinned version.

### BLD-16 (Low): every CLI command loads scipy and sympy first

- **Where:** `gnclab/__init__.py:10-11`.
- **What:** `import gnclab` imports `grading`, then `content`, which loads
  `scipy.stats` and `sympy`. Even `gnclab --help` takes about 1.2 s
  (import time of `gnclab`: 1.03 s). `gnclab check` takes about 3.2 s.
  Acceptable for a learner, but it adds up in the drill loop and in tests.
- **Confirmed:** reproduced (`python -X importtime`, wall-clock timing).
- **Proposed fix:** load `check` and `derive` lazily in `gnclab/__init__.py`
  through a module-level `__getattr__`.

### BLD-17 (Low): `gnclab reset --yes` deletes files it did not create

- **Where:** `gnclab/cli.py:95-101`.
- **What:** reset deletes every entry in the progress folder except
  `.gitkeep`. It deletes notes or other files that the learner put there,
  and it stops with `IsADirectoryError` at the first subfolder, after it
  has already deleted some files. If `GNCLAB_PROGRESS_DIR` points to a
  wrong folder, the list it shows before confirmation is the only
  protection.
- **Confirmed:** reproduced in a scratch folder (state file deleted, then
  crash on a subfolder).
- **Proposed fix:** delete only the files that gnclab writes
  (`state.json`, `log.jsonl`, `*.tmp`) and leave all others.

### BLD-18 (Low): progress and exam notes are committed to a public repository

- **Where:** `README.md:100`; `gnclab/cli.py:39-43` (`exam-log --notes`);
  `gnclab/state.py:62-67`.
- **What:** the README says to commit `progress/`. The log keeps exam
  scores and free-text examiner notes on weak areas. In this public
  repository that is visible to anyone, including future colleagues or
  employers.
- **Confirmed:** code reading.
- **Proposed fix:** **needs your decision:** keep it public, keep
  `progress/` in a private fork, or add `progress/` to `.gitignore` in the
  shared copy and say so in the README.

### BLD-19 (Low): small documentation defects

- `docs/glossary.md:6` links to `schedule.md`, which does not exist.
- `.github/workflows/tool-tests.yml:12` says "Runs on main are never
  cancelled". GitHub cancels a *pending* run on `main` when a newer one
  queues; this happened to the push run of `5b82b40` (0.9.1). Only a
  running job is safe.
- `CHANGELOG.md` has no compare links, because no tags exist (see BLD-07).
- Actions are pinned to major tags (`actions/checkout@v5`), not commit
  SHAs. Low risk with `contents: read`, but SHA pins are the usual hardening.

## Outside my area (for the other audit threads)

- **Simulation (thread 1):** there is no Basilisk interface code in the
  tool. Basilisk appears only in project briefs as the learner's own
  cross-check (`projects/m01_attitude_toolkit.md`,
  `projects/m02_tumbling_simulator.md`).
- **GUI/UX (thread 2):** `gnclab check` reports "0/0 checks passed" with
  no reason when the grader cannot run (BLD-04 is one cause).
  `gnclab/viz.py:76` lets scipy's "Gimbal lock detected" warning reach the
  notebook as a raw `UserWarning`.
- **Human factors (thread 5):** no version anywhere in the output (BLD-07)
  means results and screenshots cannot be traced to a course version.
  `gnclab reset` shows a list of files but not the folder path it deletes
  from.
- **Code quality (thread 3):** `tests/test_tool.py` has no test for the
  error paths of `state.load()` and `reset` (BLD-10, BLD-17).
