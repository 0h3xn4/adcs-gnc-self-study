# gnclab — learn GNC by doing, with instant feedback

An interactive self-study program for spacecraft and launcher/lander GNC
and flight dynamics. Short reads, then you **implement** the algorithms
yourself, and auto-graders tell you at once if you are right. A review
queue brings every concept back before you forget it. Claude acts only as
an **examiner**: oral exams, mock interviews, derivation grading.

- **Target:** flight-dynamics / GNC roles (including launcher and lander GNC) in 6–12 months.
- **Pace:** 5–10 h per week, in sessions of 30–90 minutes.
- **Tools:** Python and Jupyter; flight code in C (Module 10 and the drone labs).
- **Platforms:** Linux, macOS, and Windows (native or through WSL), and a
  desktop app with everything inside for all three
  ([getting-started, step 0](docs/getting-started.md#0-the-quick-way-the-desktop-app)).
  Details: [Platforms](#platforms).
- **New here?** [docs/getting-started.md](docs/getting-started.md) takes
  you from a clean computer to your first green check.
- **Content:** 10 modules, 42 lessons, about 400 auto-graded checks, 75
  sympy-checked derivations, 119 interview questions, 10 portfolio projects
  and 7 drone labs. Plan and rationale: [docs/roadmap.md](docs/roadmap.md).
- **Printable textbook:** each [release](https://github.com/0h3xn4/adcs-gnc-self-study/releases/latest)
  has `ADCS-GNC-Textbook.pdf` (all lessons as chapters, figures, numbered
  exercises, chapter projects as homework) and a separate answer booklet
  `ADCS-GNC-Textbook-Answers.pdf` (numeric answers only). Build them
  yourself with `python -m gnclab.book` (needs pandoc and XeLaTeX).
- **Progress:** `gnclab status`, or `gnclab status --write` for a local
  `PROGRESS.md`. Your progress stays on your computer (git ignores it).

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

About 34 weeks at 5–10 h/week. Hardware plan: [hardware/drone.md](hardware/drone.md); every part with a German shop (no marketplaces) and the German flying rules: [hardware/sourcing-germany.md](hardware/sourcing-germany.md).
Read every lab's safety section before you power anything with props on.

## Start (under 1 hour to your first green check)

Platforms: Linux, macOS, and Windows (see [Platforms](#platforms); on
native Windows, use the PowerShell commands in
[getting-started, step 3](docs/getting-started.md#3-install)). You need Python ≥ 3.11 (3.11.5 or newer). Clone
the repository first and run these commands in its folder
([getting-started, steps 1 and 2](docs/getting-started.md#1-what-you-need)).

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e . -c constraints.txt   # the tested versions
gnclab lessons            # builds your lesson notebooks into notebooks/
gnclab next               # tells you what to do now
jupyter lab notebooks/m01/L1_frames_and_dcms.ipynb
```

The lesson sources are the `.md` files in `lessons/`. `gnclab lessons`
builds one notebook per lesson into `notebooks/`. The notebooks are yours:
git ignores them, so `git pull` never collides with a notebook that you
ran or edited. Run `gnclab lessons` again after each `git pull`:

- It builds notebooks for new lessons. It never changes a notebook that
  you already have.
- It lists the notebooks whose lesson text changed. `gnclab lessons --force
  --module mXX` rebuilds them. Each old notebook goes to
  `notebooks/backup/<date_time>/` first, so you can copy your own cells and
  notes across.

The first cell of each notebook turns on `%autoreload`. When you save a
change to your workspace file, the next cell that you run uses the new
code. You do not have to restart the kernel.

Read the short text, implement `skew` and `R3` in
`workspace/m01_attitude.py`, and run `gnclab check m01.L1`. Watch the first
checks turn green.

## Daily loop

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
/examine mXX         # Claude oral exam (in Claude Code), recorded
```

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

## Claude as examiner (Claude Code, in this repo)

| Skill | Use |
| --- | --- |
| `/examine m01` | 6-question oral exam on a module, aimed at your weak concepts. Scored, recorded. |
| `/examine m01 project` | Review of your module project against its acceptance criteria. |
| `/mock-interview m01` | 30-minute technical interview for a GNC role, with a hire signal. |
| `/grade-derivation m01.D3 <photo or .tex>` | Step-by-step grading; names the first wrong step only. |

[CLAUDE.md](CLAUDE.md) makes Claude refuse to tutor or solve exercises in
this repo. You wrote that rule on purpose: the skill must be yours.

## Repository map

```text
gnclab/          the tool (CLI, grading, drills, review queue, content)   ⚠ content = spoilers
lessons/m01/     lesson sources (.md), tracked in git
notebooks/m01/   YOUR lesson notebooks (.ipynb), built by `gnclab lessons`, ignored by git
workspace/       YOUR code — the graders test it
graders/         auto-graders (pytest)                                     ⚠ spoilers
projects/        module project briefs (your project files go in projects/mXX/)
labs/            drone hardware labs (safety rules first)
progress/        your progress state and event log (ignored by git; back it up yourself)
hardware/        drone track plan and bill of materials
docs/            roadmap, conventions, glossary, module template
archive/         the old 27-week course (retired, kept as raw material)
tests/           self-tests of the tool                                    ⚠ spoilers
```

## For colleagues: use this course yourself

### Platforms

| Platform | Status |
| --- | --- |
| Linux | Supported. CI tests every change on Ubuntu, and a fresh install from these instructions. |
| macOS | Supported. CI runs the tool tests and a fresh install on macOS. |
| Windows (native) | Supported. CI runs the tool tests, every grader and notebook, and a fresh install in PowerShell on a computer without gcc. Module 10 uses `zig cc`, which pip installs with gnclab. |
| Desktop app | Windows 10/11 (x64), macOS 11+ (Apple silicon and Intel), Linux (x64, AppImage or .deb). Not code-signed: the first start shows a warning ([getting-started, step 0](docs/getting-started.md#0-the-quick-way-the-desktop-app)). |
| Windows (WSL) | Supported. CI tests a fresh install in WSL 2 (Ubuntu 24.04 and 26.04). The drone labs work better here (USB tools). |

The fresh-install check (`.github/workflows/fresh-install.yml`) runs the
steps of [docs/getting-started.md](docs/getting-started.md) from a clean
clone on each platform.

gnclab is a command-line tool plus Jupyter notebooks. "In the browser"
means JupyterLab, which runs on your computer. The **desktop app**
(`desktop/`, installers on each [release](https://github.com/0h3xn4/adcs-gnc-self-study/releases/latest))
packs Python, JupyterLab, the zig C compiler and the course into one
installer for Windows, macOS and Linux; CI (`.github/workflows/desktop.yml`)
builds it and starts it on each system. Module 10 builds C code with a C
compiler (gcc, clang, or zig) and loads it from Python.

### Windows: set up WSL first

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

### Install

The [Start](#start-under-1-hour-to-your-first-green-check) steps install
everything for the lessons, graders and notebooks. Two parts are extra:

- **C compiler** (Module 10): `gcc` with the C library headers on Linux and
  WSL (`sudo apt install build-essential` on Debian or Ubuntu; the package
  `gcc` alone misses `math.h` on Ubuntu 26.04 in WSL); on macOS, the Xcode
  command line tools (`xcode-select --install`). On native Windows,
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

`progress/` holds your scores and the examiner's notes. It stays on your
computer and git does not upload it. Copy the folder to keep a backup, or
set `GNCLAB_PROGRESS_DIR` to a folder that you back up. Do not commit it
to a public fork: everyone could read it.

### Update to a new course version

Commit your work first (`git add -A && git commit -m "my work"`). git needs
your name and e-mail for that and for the merge: set them once with
`git config --global user.name ...` and `user.email ...`.

```bash
git remote add upstream https://github.com/0h3xn4/adcs-gnc-self-study.git   # once
git pull --no-rebase upstream main
pip install -e . -c constraints.txt
```

Then run `gnclab lessons`. It builds the notebooks of new lessons and
lists the notebooks whose lesson text changed (see
[Start](#start-under-1-hour-to-your-first-green-check)).

Your own code is in `workspace/` and `projects/mXX/`. If git reports a
conflict in one of these files, keep your version:
`git checkout --ours <file>`, then `git add <file>`. The changes of each
version are in [CHANGELOG.md](CHANGELOG.md). Lesson text corrections have
their own heading there.

#### Once: update from gnclab 0.10 or older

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

#### Once: `PROGRESS.md` is no longer in git

git now ignores `PROGRESS.md` and `progress/`: your progress stays on your
computer. `progress/` is not affected by a pull. If `git pull` stops with
"Your local changes to the following files would be overwritten" for
`PROGRESS.md`, run `git checkout -- PROGRESS.md` and pull again. If you
committed it, the merge reports a conflict "deleted in upstream":
`git rm --cached PROGRESS.md` ends it. Then run `gnclab status --write` to
make the file again from `progress/`.

### Conventions

The course uses the conventions of Markley & Crassidis. Other books and
libraries use other ones. [docs/conventions.md](docs/conventions.md) lists
them and says where each one is taught.

## Reference books

- **M&C** — Markley & Crassidis, *Fundamentals of Spacecraft Attitude
  Determination and Control*, Springer 2014. Main textbook for Modules 1–7.
- Further references are listed per lesson under "Go deeper".

## License

See [LICENSE](LICENSE).
