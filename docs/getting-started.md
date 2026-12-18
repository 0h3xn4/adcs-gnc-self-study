# Getting started (for colleagues)

This page takes you from nothing to your first green check in about one
hour. The [README](../README.md) has the full details.

## 0. The quick way: the desktop app

The desktop app has everything inside: Python, JupyterLab, the C compiler
for Module 10, and the course. You need no terminal and no git.

1. Open the [latest release](https://github.com/0h3xn4/adcs-gnc-self-study/releases/latest)
   and download the file for your computer:
   - Windows: `gnclab_<version>_x64-setup.exe`. Run it. Windows SmartScreen
     says "Windows protected your PC" because the app is not signed: click
     **More info**, then **Run anyway**.
   - Linux: `..._amd64.AppImage` (make it executable, then run it) or
     `..._amd64.deb` (`sudo apt install ./gnclab_<version>_amd64.deb`).
2. Start gnclab. The first start takes up to a minute. The app makes your
   course folder `Documents/gnclab` and opens the home screen: the next
   steps, your progress, and buttons for checks, drills and reviews.
   Notebooks and your code open in the JupyterLab tab. The Lectures tab
   plays the video lectures, with subtitles and chapters; "Keep offline"
   saves a video on your computer.
3. **Updates:** when a new version is out, the home screen shows a
   download link. Install the new version over the old one. Your code,
   notebooks and progress in `Documents/gnclab` stay as they are; the
   course files there are updated.

The module exams run offline in the app: "Take the exam" on the home
screen (or `gnclab exam m01` in its terminal).

![The home screen of the desktop app](img/screenshots/desktop-home.png)

For the drone labs, or to follow the course with git, use the steps below
instead.

## 1. What you need

- **Linux or Windows.** macOS is not supported. On Windows, use
  PowerShell (the commands for it are below each step), or WSL: see
  [Windows: set up WSL first](../README.md#windows-set-up-wsl-first).
  For the drone labs, WSL is better (USB tools).
- **Python 3.11.5 or newer.** Run `python3 --version`. If it shows an
  older version, install a newer Python with your package manager. Then
  use that command, for example `python3.12`, instead of `python3` in
  step 3. Ubuntu 22.04 has Python
  3.10: use Ubuntu 24.04 or newer (on WSL: `wsl --install -d Ubuntu-24.04`).
  On Windows, install Python from [python.org](https://www.python.org/downloads/windows/)
  (or `winget install Python.Python.3.12`) and run `python --version` in a
  new PowerShell window.
- **git.** On Windows, install [Git for Windows](https://git-scm.com/download/win)
  (or `winget install Git.Git`). On Debian or Ubuntu, also install the
  Python `venv` module:
  `sudo apt install git python3-venv python3-pip build-essential`.
- **About 1 GB of disk** for the Python packages.
- **Optional:** a C compiler (`gcc`) for Module 10 on Linux
  (on Windows, pip installs one with gnclab), and
  [Claude Code](https://claude.com/claude-code) for the optional extras
  (oral exam, mock interview, derivation grading). The course and its exams
  work without it.

## 2. Get the course

```bash
git clone https://github.com/0h3xn4/adcs-gnc-self-study.git
cd adcs-gnc-self-study
git config --global user.name "Your Name"         # once per computer
git config --global user.email "you@example.com"  # once per computer
```

git needs your name and e-mail to save your work and to merge updates
(step 6). They stay in your local git settings.

Keep the clone on your computer. Do not push your work to a public fork:
your solutions and your `progress/` folder would be public.

## 3. Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e . -c constraints.txt
gnclab lessons
```

On Windows, in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e . -c constraints.txt
gnclab lessons
```

If PowerShell says that running scripts is disabled, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate
again.

`constraints.txt` installs the versions that CI tests. `gnclab lessons`
builds your lesson notebooks into `notebooks/`.

Each time that you open a new terminal, go to the course folder and run
`source .venv/bin/activate` (Windows: `.\.venv\Scripts\Activate.ps1`)
again. Without it, the shell does not find `gnclab` or `jupyter`.

## 4. Your first lesson

```bash
gnclab next
jupyter lab notebooks/m01/L1_frames_and_dcms.ipynb
```

Or run `gnclab app`. It opens a home screen in your browser with the
next steps, your progress, and buttons for checks, drills and reviews.
Notebooks and your workspace files open in JupyterLab from there.

1. `gnclab next` always tells you what to do now. Start each session with it.
2. Read the lesson in the notebook (about 10 minutes).
3. Write the functions in `workspace/m01_attitude.py`. The notebook uses
   your saved file at once; you do not have to restart the kernel.
4. Run `gnclab check m01.L1`. Each check turns green when your code is
   right.

On WSL, `jupyter lab` prints a `http://localhost:...` link. Open it in your
Windows browser.

## 5. How the course works

| Part | Command | What it does |
| --- | --- | --- |
| Checks | `gnclab check m01.L1` | Auto-grader for your code. It says *what* is wrong, never how to fix it. |
| Derivations | `gnclab derive m01.D1` | You derive on paper, then type the final result. sympy accepts any equivalent form. |
| Drills | `gnclab drill m01.L1` | Numeric problems with new numbers each time, for pen and calculator. `skip` passes a problem, `q` stops. |
| Review | `gnclab review` | Spaced repetition. Concepts come back after 1, 3, 7, 16, … days, missed ones sooner, mixed across lessons, with fresh numbers. Solved derivations come back too. A few minutes a day. |
| Before a lesson | `gnclab entry m01.L2`, `gnclab pretest m01.L2` | Entry test: one problem per concept; a full pass does the drill step. Or try one problem first (not scored). |
| In a lesson | `gnclab recall m01.L2`, `gnclab worked m01.L1` | Recall first: problems on what the lesson builds on. Worked example: all steps, then the last steps are yours (Module 1). |
| After a lesson | `gnclab selfcheck m01.L1`, `gnclab reflect m01.L1` | Type your answers to Check yourself, then compare with the key points. An optional note on what was hardest. |
| Interview | `gnclab interview m01` | Timed interview questions. You score yourself against the key points. |
| Progress | `gnclab status` | Progress per lesson and retention. |
| Goal | `gnclab goal 120` | An optional weekly goal in minutes, and the minutes practised this week. |
| Retention | `gnclab report retention` | Pass rate at the delayed test per lesson; the weakest lessons and items. |

A lesson is *practised* when all its checks pass and you finished its
derivations and drills. It is *learned* when you answer its concepts again
correctly on a review day, a day or more later. When all lessons of a module
are practised, `gnclab next` sends you to the module project, the interview
questions, and the module exam.

<!-- REVIEW (DID-18): text draft of 2026-12-18 (gnclab/why.py); check it against the cited papers. -->
**Why reviews come back later, and why they feel hard** (`gnclab why`)

- Spaced practice: you remember longer when you practise a topic again after a gap than when you practise it the same amount in one sitting (Cepeda et al., 2006).
- Testing: to recall an answer yourself and then check it helps memory more than to read the text again (Roediger and Karpicke, 2006; Dunlosky et al., 2013).
- Mixed review: problems from different lessons in one session make you choose the method yourself, as in an exam (Rohrer and Taylor, 2007).
- Hard is useful: gaps, recall and mixing feel slower, but they often give better results later. Bjork (1994) calls them desirable difficulties.

References: N. J. Cepeda, H. Pashler, E. Vul, J. T. Wixted, D. Rohrer: Distributed practice in verbal recall tasks. Psychological Bulletin 132(3), 2006, 354-380. H. L. Roediger, J. D. Karpicke: Test-enhanced learning. Psychological Science 17(3), 2006, 249-255. J. Dunlosky, K. A. Rawson, E. J. Marsh, M. J. Nathan, D. T. Willingham: Improving students' learning with effective learning techniques. Psychological Science in the Public Interest 14(1), 2013, 4-58. D. Rohrer, K. Taylor: The shuffling of mathematics problems improves learning. Instructional Science 35, 2007, 481-498. R. A. Bjork: Memory and metamemory considerations in the training of human beings. In J. Metcalfe, A. Shimamura (eds.): Metacognition, MIT Press, 1994, 185-205.

**The module exam** runs offline: `gnclab exam m01`. It asks 10 questions
(5 problems with fresh numbers, 2 derivations, 3 sets of true/false
statements), gives no feedback until the end, and then scores out of 10.
A score of 7 or more passes the module, and `gnclab next` then moves to
the next module. The report names your gaps and the lessons to re-read.
Type `?` for "I don't know"; `q` stops the exam without a record.

**Optional, with Claude Code:** `/examine m01` (an oral exam; a pass also
opens the next module), `/examine m01 project`, `/mock-interview m01` and
`/grade-derivation`. In this repository Claude is an **examiner only**. It
does not explain lessons or fix your code ([CLAUDE.md](../CLAUDE.md)). If
you are stuck, re-read the lesson section that the check names, and run
the check again.

Your progress is in `progress/`. It stays on your computer: git ignores it.
Copy the folder to keep a backup.

## 6. Update to a new course version

Save your work first, then pull and rebuild:

```bash
git add -A
git commit -m "my work"   # skip if nothing changed
git pull --no-rebase
pip install -e . -c constraints.txt
gnclab lessons
```

- `gnclab lessons` builds the notebooks of new lessons. It never changes a
  notebook that you already have. It lists the notebooks whose lesson text
  changed: see [Start](../README.md#start-under-1-hour-to-your-first-green-check).
- If git reports a conflict in `workspace/` or `projects/mXX/`, keep your
  version: `git checkout --ours <file>`, then `git add <file>` and
  `git commit`.
- [CHANGELOG.md](../CHANGELOG.md) lists the changes of each version.

If you cloned a fork, pull from the course repository instead: see
[Update to a new course version](../README.md#update-to-a-new-course-version).

## 7. The course on your phone: ADCS Academy (Android)

ADCS Academy is the course as an offline Android app (Android 7 or newer):
lessons, every lecture video, drills, derivations, code exercises and the
module exams (the same exam as `gnclab exam`). Everything is inside the
app, so the download is about 620 MB and it works without a network. The
hardware work stays on the computer.

1. On the phone, open the [latest course release](https://github.com/0h3xn4/adcs-gnc-self-study/releases/latest)
   and download `ADCS-Academy.apk` (also on the
   [app release](https://github.com/0h3xn4/gnclab-lectures/releases/tag/app),
   where each new build appears first).
2. Open the file. Android asks you to allow installs from that source
   (your browser or file manager). Allow it.

<p>
<img src="img/screenshots/phone-learn.png" alt="ADCS Academy: the Learn tab" width="150">
<img src="img/screenshots/phone-drill.png" alt="ADCS Academy: a numeric drill" width="150">
<img src="img/screenshots/phone-exam.png" alt="ADCS Academy: the module exam" width="150">
</p>

**To update the app, uninstall the old one first.** Each new version has a
different signature, so Android does not install it over the old one.
Uninstalling also deletes the progress in the app. Before you uninstall,
save it in the app (Progress tab, "Save progress to a file") and load the
file in the new app. Your course progress on the computer is not affected.

Until version 0.13.0 the app was called "gnclab" (`gnclab-lectures.apk`).

There is no iPhone version. The same videos are on the
[media release](https://github.com/0h3xn4/gnclab-lectures/releases/tag/media)
(`mNN-LN.mp4`, with subtitles in `mNN-LN.vtt`).

## When something does not work

| Symptom | Cause and fix |
| --- | --- |
| `gnclab: command not found` | The virtual environment is not active: `source .venv/bin/activate` (Windows: `.\.venv\Scripts\Activate.ps1`). |
| Windows: `running scripts is disabled on this system` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once. |
| `gnclab check m10...` says `no C compiler found` | Linux: `sudo apt install build-essential`. Windows: `python -m pip install ziglang`. |
| `pip` says `ResolutionImpossible` or `conflicting dependencies` (for example `numpy==...`) | Your Python is older than 3.11, and the tested versions do not exist for it. Run `python3 --version`, see step 1, and make the `.venv` again with the newer Python. |
| `git pull` says `Please tell me who you are` | Set your git name and e-mail (step 2). |
| `git pull` says `Your local changes ... would be overwritten` | Commit your work first (step 6). |
| `gnclab check m10...` says `math.h: No such file or directory` | The C library headers are missing: `sudo apt install build-essential`. |
| `jupyter lab` opens no browser (WSL, remote computer) | Copy the `http://localhost:...` link that it prints into your browser. |
