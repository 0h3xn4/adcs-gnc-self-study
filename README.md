<img src="docs/img/adcs-academy-logo.svg" alt="ADCS Academy logo: a satellite inside a tilted attitude ring" width="112" align="right">

# gnclab: learn spacecraft GNC by doing

[![tool tests](https://github.com/0h3xn4/adcs-gnc-self-study/actions/workflows/tool-tests.yml/badge.svg?branch=main)](https://github.com/0h3xn4/adcs-gnc-self-study/actions/workflows/tool-tests.yml)
[![latest release](https://img.shields.io/github/v/release/0h3xn4/adcs-gnc-self-study?label=release)](https://github.com/0h3xn4/adcs-gnc-self-study/releases/latest)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

gnclab is a free, self-paced course in spacecraft attitude determination
and control (ADCS), guidance, navigation and control (GNC), and flight
dynamics, up to launcher ascent and powered-descent guidance.

You read a short lesson. Then you **implement the algorithm yourself**,
and an auto-grader tells you at once if it is right. A review queue brings
every concept back before you forget it. Each module ends with a portfolio
project and a module exam. The exam runs **fully offline**, on your
computer or your phone: fresh numbers, derivations checked by sympy and
true/false statements on the "why", scored at once, no network and no AI
needed.

**[Get started](docs/getting-started.md)** ·
**[Download the apps](https://github.com/0h3xn4/adcs-gnc-self-study/releases/latest)** ·
[Modules](#modules) · [How it works](#how-the-course-works) ·
[Screenshots](#screenshots) · [Platforms](#platforms) · [Changelog](CHANGELOG.md)

## Who it is for

- Engineers and students who want a **flight-dynamics or GNC role**
  (satellite ADCS, launcher or lander GNC) in 6 to 12 months.
- People who learn best by building things and getting fast feedback.
- **Pace:** 5 to 10 hours per week, in sessions of 30 to 90 minutes.
  The 10 modules take about 34 weeks.
- **Tools:** Python and Jupyter. Module 10 and the drone labs add flight
  code in C.

## What is inside

| Part | What it is |
| --- | --- |
| 10 modules, 42 lessons | 10-minute reads with "See it" figures, from attitude kinematics to 6-DOF V&V |
| About 400 auto-graded checks | Your own code in `workspace/`, tested by pytest graders that say *what* is wrong, never how to fix it |
| 75 derivations | Done on paper; sympy accepts any equivalent form of your final result |
| Numeric drills and review | New random numbers each time; Leitner spaced repetition for 123 concepts |
| 42 video lectures | One per lesson, with subtitles and chapters |
| 119 interview questions | Timed, with key points for self-scoring |
| 10 portfolio projects | One per module, with acceptance criteria; several cross-check your code against tools such as Basilisk, SGP4 or CVXPY |
| 7 drone labs | Optional hardware track: your own estimator and controller fly a small drone |

Every technical statement in the course cites a published source that was
actually read ([sources policy](docs/sources-policy.md)). The course uses
the conventions of Markley & Crassidis; [docs/conventions.md](docs/conventions.md)
compares them with other books and libraries.

## Choose how to learn

| Way | What you get | Get it |
| --- | --- | --- |
| **Desktop app** (Windows, Linux) | Everything in one installer: Python, JupyterLab, the C compiler, the course, a home screen and the lectures. No terminal, no git. | Installer from the [latest release](https://github.com/0h3xn4/adcs-gnc-self-study/releases/latest), then [getting started, step 0](docs/getting-started.md#0-the-quick-way-the-desktop-app) |
| **Computer with Python and git** | The full course from this repository, with `git pull` updates. Best for the drone labs. | [Getting started, steps 1 to 4](docs/getting-started.md#1-what-you-need), or the [short version](#start-under-1-hour-to-your-first-green-check) below |
| **ADCS Academy** (Android phone) | Offline app: lessons, every lecture, drills, derivations, code exercises and the module exams. Not the hardware work. | `ADCS-Academy.apk` from the [latest release](https://github.com/0h3xn4/adcs-gnc-self-study/releases/latest), then [getting started, step 7](docs/getting-started.md#7-the-course-on-your-phone-adcs-academy-android) |
| **Printable textbook** (PDF) | All lessons as a university-style book: chapters, figures, numbered exercises and a homework project per chapter, with a contents list and an index. It follows the course's learning steps on paper: an entry test per chapter, recall-first problems, a quick check after each text part, worked examples with fading steps, a mixed review of earlier chapters and a learning record. Print-ready as a bound DIN A4 book (print on demand: no bleed, fonts embedded, gutter margin, figures readable in black and white). The answers (with the reason and where to re-read) are in a separate booklet, so printed homework is not spoiled. | `ADCS-GNC-Textbook.pdf` and `ADCS-GNC-Textbook-Answers.pdf` from the [latest release](https://github.com/0h3xn4/adcs-gnc-self-study/releases/latest), or build them with `python -m gnclab.book` (needs pandoc, XeLaTeX and the TeX Gyre fonts; `--trim 17x24` for a 17 × 24 cm book) |
| **Lectures only** | The 42 video lectures as files, for any device (also iPhone). | [media release](https://github.com/0h3xn4/gnclab-lectures/releases/tag/media) |

The desktop app and the computer setup are the same course. Your code,
notebooks and progress stay on your computer. The phone app keeps its own
progress on the phone; it does not sync with the computer.


### Screenshots

The desktop app (`gnclab app` shows the same home screen in your browser):

| Home screen | Module exam |
| --- | --- |
| ![Home screen: next steps, progress per lesson, buttons for each step](docs/img/screenshots/desktop-home.png) | ![The offline module exam in the app's terminal panel](docs/img/screenshots/desktop-exam.png) |
| **Lesson notebook in JupyterLab** | **Lectures** |
| ![A lesson notebook in the JupyterLab tab](docs/img/screenshots/desktop-notebook.png) | ![The lecture player with chapters](docs/img/screenshots/desktop-lectures.png) |

ADCS Academy, the Android app:

<p>
<img src="docs/img/screenshots/phone-learn.png" alt="Learn tab: next step and the module list" width="150">
<img src="docs/img/screenshots/phone-lesson.png" alt="A lesson with its maths" width="150">
<img src="docs/img/screenshots/phone-player.png" alt="Lecture player with chapters" width="150">
<img src="docs/img/screenshots/phone-drill.png" alt="A numeric drill" width="150">
<img src="docs/img/screenshots/phone-exam.png" alt="The module exam, first question" width="150">
</p>

## Modules

| # | Module | Weeks | Lessons | Drone lab |
| --- | --- | --- | --- | --- |
| 1 | Attitude representations and kinematics | 3 | 4 | – |
| 2 | Rigid-body dynamics and numerics | 3 | 4 | order and assemble parts |
| 3 | Orbital mechanics I: the two-body problem | 3 | 4 | [IMU bring-up](labs/m03_imu_bringup.md) |
| 4 | Orbital mechanics II: perturbations and propagation | 3 | 4 | [IMU logging and Allan variance](labs/m04_imu_logging_allan.md) |
| 5 | Estimation I: least squares and the Kalman filter | 3 | 4 | [Gyro noise model](labs/m05_gyro_noise_model.md) |
| 6 | Estimation II: EKF, MEKF and UKF for navigation | 4 | 5 | [MEKF on the drone](labs/m06_mekf_on_drone.md) |
| 7 | Control | 4 | 5 | [Attitude test stand](labs/m07_attitude_test_stand.md) |
| 8 | Flight dynamics: manoeuvres, Lambert, orbit determination | 4 | 5 | – |
| 9 | Guidance: ascent and powered descent | 3 | 3 | [Guided landing](labs/m09_guided_landing.md) |
| 10 | 6-DOF integration, flight code in C, and V&V | 4 | 4 | [Autonomous hover](labs/m10_autonomous_hover.md) |

Main skills per module, the order and the reasons for it:
[docs/roadmap.md](docs/roadmap.md). Hardware plan:
[hardware/drone.md](hardware/drone.md). Every part with a German shop (no
marketplaces) and the German flying rules:
[hardware/sourcing-germany.md](hardware/sourcing-germany.md).
Read the safety section of each lab before you power anything with
propellers on.

## How the course works

```text
gnclab next          # what to do now (always start here)
gnclab review        # due concepts, fresh numbers  (~5–10 min)
  ↓
lesson notebook      # notebooks/mXX/: 10-min read → implement → gnclab check mXX.LN
gnclab derive mXX.DN # paper derivation, then type the final result
gnclab drill mXX.LN  # numeric drills, pen and calculator
  ↓ module done
project brief        # portfolio piece, cross-validated against Basilisk etc.
gnclab interview     # timed interview questions, self-scored
gnclab exam mXX      # module exam, offline (~40 min), recorded
```

A lesson is done when all its checks pass and you finished its
derivations and drills. When all lessons of a module are done,
`gnclab next` sends you to the project, the interview questions and the
module exam. A score of 7 out of 10 or more passes the module and opens
the next one.

`gnclab app` (and the desktop app) shows all of this on a home screen:
next steps, progress per lesson, buttons for each step, JupyterLab and the
lectures.

### The module exam

`gnclab exam m01` (or the Exams tab of the phone app, or "Take the exam"
on the home screen) asks 10 questions from all lessons of the module:

- 5 problems with fresh random numbers, aimed first at your 2 weakest
  concepts,
- 2 derivations: you type the final expression, sympy checks it,
- 3 statement sets: a situation and 4 statements to mark true or false
  (conventions, failure modes, design trades, transfer).

A problem or a derivation gives 2 points or 0; a statement set gives 2
points for 4 of 4 right, 1 for 3 of 4. There is no feedback during the
exam. The report at the end names your gaps and the lessons to re-read,
never the answers, so the next try stays useful. 7 out of 10 passes. The
computer and the phone run the same Python code, so the rules and the
scoring are the same.

### Optional: Claude Code extras

No step of the course needs Claude, and the exams need no network. If you have
[Claude Code](https://claude.com/claude-code), these skills add an
outside view in your course folder:

| Skill | Use |
| --- | --- |
| `/examine m01` | 6-question oral exam. A pass also opens the next module. |
| `/examine m01 project` | Review of your module project against its acceptance criteria. |
| `/mock-interview m01` | 30-minute technical interview for a GNC role, with a hire signal. |
| `/grade-derivation m01.D3 <photo or .tex>` | Step-by-step grading; names the first wrong step only. |

[CLAUDE.md](CLAUDE.md) makes Claude refuse to tutor or solve exercises in
this repository. That rule is on purpose: the skill must be yours. If you
are stuck, re-read the lesson section that the check names, and run the
check again.

### Progress and privacy

`gnclab status` shows your progress per lesson and your retention;
`gnclab status --write` writes it to a local `PROGRESS.md`. Your scores
and exam reports are in `progress/`. git ignores that folder, so
it stays on your computer. Copy it to keep a backup.

## Start (under 1 hour to your first green check)

The short version for a computer with Python 3.11.5 or newer and git.
[docs/getting-started.md](docs/getting-started.md) has every step, with
the commands for native Windows (PowerShell) and help when something does
not work.

```bash
git clone https://github.com/0h3xn4/adcs-gnc-self-study.git
cd adcs-gnc-self-study
python3 -m venv .venv && source .venv/bin/activate
pip install -e . -c constraints.txt   # the tested versions
gnclab lessons            # builds your lesson notebooks into notebooks/
gnclab next               # tells you what to do now
jupyter lab notebooks/m01/L1_frames_and_dcms.ipynb
```

Read the short text, implement `skew` and `R3` in
`workspace/m01_attitude.py`, and run `gnclab check m01.L1`. Watch the
first checks turn green.

About the notebooks:

- The lesson sources are the `.md` files in `lessons/`. `gnclab lessons`
  builds one notebook per lesson into `notebooks/`.
- The notebooks are yours: git ignores them, so `git pull` never collides
  with a notebook that you ran or edited.
- Run `gnclab lessons` again after each `git pull`. It builds notebooks
  for new lessons and never changes a notebook that you already have. It
  lists the notebooks whose lesson text changed; `gnclab lessons --force
  --module mXX` rebuilds them and first saves each old notebook to
  `notebooks/backup/<date_time>/`.
- The first cell of each notebook turns on `%autoreload`. When you save
  your workspace file, the next cell that you run uses the new code. You
  do not have to restart the kernel.

## Commands

| Command | What it does |
| --- | --- |
| `gnclab app` | Opens the home screen in your browser: next steps, progress per lesson, and buttons for check, drill, derive, review and interview. Notebooks and your code open in the JupyterLab tab; the Lectures tab plays the video lectures. |
| `gnclab next` | The next 1–3 concrete steps. |
| `gnclab status [--write]` | Progress per lesson and retention; `--write` updates `PROGRESS.md`. |
| `gnclab check m01.L1` | Auto-grader for a lesson. Says *what* is wrong, never how to fix it. |
| `gnclab derive [m01.D1] ["expr"]` | Checks the final result of a paper derivation with sympy. Any equivalent form passes. |
| `gnclab drill m01.L1` / `m01` | Numeric drills with new random numbers. Results feed the review queue. Type `skip` to pass a problem without a score, `q` to stop. |
| `gnclab review` | Spaced repetition (Leitner boxes: 1, 3, 7, 16, 35, 80 days). |
| `gnclab interview m01 -n 3 -t 120` | Timed interview questions with key points for self-scoring. |
| `gnclab lessons [--force] [--module m01]` | Builds notebooks into `notebooks/` from the Markdown lesson sources and lists the ones whose lesson text changed. `--force` rebuilds them; each old notebook is saved to `notebooks/backup/` first. |
| `gnclab reset --yes` | Deletes your progress (see [Start clean](#start-clean)). |

## Platforms

| Platform | Status |
| --- | --- |
| Linux | Supported. CI tests every change on Ubuntu, and a fresh install from the getting-started page. |
| Windows (native) | Supported. CI runs the tool tests, every grader and notebook, and a fresh install in PowerShell on a computer without gcc. Module 10 uses `zig cc`, which pip installs with gnclab. |
| Windows (WSL) | Supported. CI tests a fresh install in WSL 2 (Ubuntu 24.04 and 26.04). The drone labs work better here (USB tools). |
| Desktop app | Windows 10/11 (x64), Linux (x64, AppImage or .deb). Not code-signed: the first start shows a warning ([getting started, step 0](docs/getting-started.md#0-the-quick-way-the-desktop-app)). |
| macOS | Not supported: no installer, no tests in CI. Use Linux, Windows or the phone app. |
| ADCS Academy | Android 7 or newer, about 620 MB, works offline. Each new version needs an uninstall first: save your progress to a file in the app before (Progress tab). No iPhone version. |

The fresh-install check (`.github/workflows/fresh-install.yml`) runs the
steps of [docs/getting-started.md](docs/getting-started.md) from a clean
clone on each platform. The desktop app (`desktop/`) is built and started
on each system by `.github/workflows/desktop.yml`, and each
[release](https://github.com/0h3xn4/adcs-gnc-self-study/releases) carries
its installers. ADCS Academy is built in the
[gnclab-lectures](https://github.com/0h3xn4/gnclab-lectures) repository.

gnclab is a command-line tool plus Jupyter notebooks. "In the browser"
means JupyterLab, which runs on your computer. Module 10 builds C code
with a C compiler (gcc, clang or zig) and loads it from Python.

## Repository map

```text
gnclab/          the tool (CLI, grading, drills, review queue, content)   ⚠ content = spoilers
lessons/m01/     lesson sources (.md), tracked in git
notebooks/m01/   YOUR lesson notebooks (.ipynb), built by `gnclab lessons`, ignored by git
workspace/       YOUR code — the graders test it
graders/         auto-graders (pytest)                                     ⚠ spoilers
projects/        module project briefs (your project files go in projects/mXX/)
lectures/        video lecture scripts with their sources and verification records
labs/            drone hardware labs (safety rules first)
progress/        your progress state and event log (ignored by git; back it up yourself)
hardware/        drone track plan and bill of materials
desktop/         the desktop app (Tauri)
docs/            getting started, roadmap, conventions, glossary, sources policy, module template
archive/         the old 27-week course (retired, kept as raw material)
tests/           self-tests of the tool                                    ⚠ spoilers
```

If you are learning, do not open the folders marked ⚠: they hold the
answers and the checks.

## Setup details

### Windows: set up WSL first

Native Windows works too (see
[getting started, step 3](docs/getting-started.md#3-install)). Use WSL
for the drone labs.

1. Open PowerShell as administrator and run `wsl --install`. This installs
   WSL 2 with Ubuntu. Restart Windows when it asks you to.
2. Open "Ubuntu" from the Start menu. Make a Linux user name and password.
3. In Ubuntu, install the tools:

   ```bash
   sudo apt update
   sudo apt install -y git python3-venv python3-pip build-essential
   ```

4. Clone the repository into your Linux home folder (for example
   `~/adcs-gnc-self-study`), not into `/mnt/c/...`. Files under `/mnt/c`
   are slow from WSL and can get the wrong line endings.
5. Do the steps in [Start](#start-under-1-hour-to-your-first-green-check)
   in the Ubuntu terminal. `jupyter lab` prints a `http://localhost:...`
   link. Open it in your Windows browser.

The drone labs talk to the flight controller over USB (`dfu-util`, serial
port). WSL does not see USB devices by default. Attach them with
`usbipd-win` (see Microsoft's guide "Connect USB devices" for WSL).

### Optional extras

The [Start](#start-under-1-hour-to-your-first-green-check) steps install
everything for the lessons, graders and notebooks. Two parts are extra:

- **C compiler** (Module 10): `gcc` with the C library headers on Linux and
  WSL (`sudo apt install build-essential` on Debian or Ubuntu; the package
  `gcc` alone misses `math.h` on Ubuntu 26.04 in WSL). On native Windows,
  nothing: pip installs `zig cc` (package `ziglang`, about 100 MB) with
  gnclab. gnclab looks for `gcc`, `clang`, `cc`, then `zig cc`; set
  `GNCLAB_CC` to choose one, for example `GNCLAB_CC=clang`.
- **Basilisk** (Module 1 project; optional in Module 2): install it with
  `pip install bsk`, in the same virtual environment. bsk pins some
  packages, so pip changes a few versions (for example numpy, matplotlib,
  pillow, sgp4). That is expected: the tool tests pass with them
  (checked with bsk 2.12.2 on Python 3.13). The PyPI package
  named `basilisk` is a different, unrelated package. Do not install it.
  Basilisk home: <https://avslab.github.io/basilisk/>.

### Start clean

Fork or copy the repository. git ignores `progress/` and `PROGRESS.md`,
so a fresh clone holds no one's progress. If you copied a folder that
already has progress in it, start clean:

```bash
gnclab reset --yes
```

`reset` deletes only the files that gnclab writes (`state.json`, its
backups, `log.jsonl`) and `PROGRESS.md`. Other files in `progress/` stay.

You can set `GNCLAB_PROGRESS_DIR` to a folder that you back up. Do not
commit `progress/` to a public fork: everyone could read your scores and
the examiner's notes.

### Update to a new course version

The desktop app updates its course files itself (see
[getting started, step 0](docs/getting-started.md#0-the-quick-way-the-desktop-app)).
With git:

Commit your work first (`git add -A && git commit -m "my work"`). git needs
your name and e-mail for that and for the merge: set them once with
`git config --global user.name ...` and `user.email ...`.

```bash
git remote add upstream https://github.com/0h3xn4/adcs-gnc-self-study.git   # once, in a fork
git pull --no-rebase upstream main
pip install -e . -c constraints.txt
gnclab lessons
```

`gnclab lessons` builds the notebooks of new lessons and lists the
notebooks whose lesson text changed (see
[Start](#start-under-1-hour-to-your-first-green-check)).

Your own code is in `workspace/` and `projects/mXX/`. If git reports a
conflict in one of these files, keep your version:
`git checkout --ours <file>`, then `git add <file>`. The changes of each
version are in [CHANGELOG.md](CHANGELOG.md). Lesson text corrections have
their own heading there.

<details>
<summary>Once: update from gnclab 0.10 or older (notebooks moved)</summary>

Up to 0.10, git tracked the notebooks in `lessons/`. Now they are in
`notebooks/` and git ignores them. Your old notebooks are not lost:

- If `git pull` stops with "Your local changes to the following files
  would be overwritten" for `lessons/.../*.ipynb`, save them, pull, and
  put them back:

  ```bash
  tar cf ../my-notebooks.tar lessons/m*/*.ipynb
  git checkout -- lessons
  git pull --no-rebase upstream main
  tar xf ../my-notebooks.tar
  ```

- If you committed your notebooks, the merge reports a conflict
  "deleted in upstream" for each one. `git rm --cached <notebook>` keeps
  the file on disk and ends the conflict. Then `git commit`.

Then run `gnclab lessons`. It moves your old notebooks unchanged from
`lessons/` to `notebooks/`. Because they have no lesson version, it lists
them; `gnclab lessons --force` rebuilds them and saves the old ones first.

</details>

<details>
<summary>Once: <code>PROGRESS.md</code> is no longer in git</summary>

git now ignores `PROGRESS.md` and `progress/`: your progress stays on your
computer. `progress/` is not affected by a pull. If `git pull` stops with
"Your local changes to the following files would be overwritten" for
`PROGRESS.md`, run `git checkout -- PROGRESS.md` and pull again. If you
committed it, the merge reports a conflict "deleted in upstream":
`git rm --cached PROGRESS.md` ends it. Then run `gnclab status --write` to
make the file again from `progress/`.

</details>

## Reference books

- **M&C**: Markley & Crassidis, *Fundamentals of Spacecraft Attitude
  Determination and Control*, Springer 2014. Main textbook for Modules 1–7.
- **Vallado**: D. A. Vallado, *Fundamentals of Astrodynamics and
  Applications*, 4th ed., Microcosm Press, 2013.
- Further references are listed per lesson under "Go deeper", and in the
  [glossary](docs/glossary.md#reference-literature).

## Contributing

Found a mistake in a lesson, a lecture or a grader? Please
[open an issue](https://github.com/0h3xn4/adcs-gnc-self-study/issues/new)
and name the lesson or check.

To change the tool itself:

- Install with `pip install -e ".[test]" -c constraints.txt` and run the
  tool tests with `GNCLAB_PROGRESS_DIR=/tmp/prog python -m pytest tests -q`
  (the variable keeps the tests away from your own `progress/`).
- A new module follows [docs/module-template.md](docs/module-template.md).
  Never commit a reference solution.
- Use conventional commit messages (`feat:`, `fix:`, `docs:`, ...). A
  merged `chore(release): X.Y.Z` pull request makes the tag, the GitHub
  release and the desktop installers ([CHANGELOG.md](CHANGELOG.md)).

## License

[MIT](LICENSE).
