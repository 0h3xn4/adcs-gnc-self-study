# gnclab — learn GNC by doing, with instant feedback

An interactive self-study program for spacecraft and launcher/lander GNC
and flight dynamics. Short reads, then you **implement** the algorithms
yourself, and auto-graders tell you at once if you are right. A review
queue brings every concept back before you forget it. Claude acts only as
an **examiner**: oral exams, mock interviews, derivation grading.

- **Target:** flight-dynamics / GNC roles (including launcher and lander GNC) in 6–12 months.
- **Pace:** 5–10 h per week, in sessions of 30–90 minutes.
- **Tools:** Python and Jupyter now; C/C++ on a quadcopter from Module 6.
- **Roadmap:** 10 modules → [docs/roadmap.md](docs/roadmap.md). Module 1 is ready.
- **Progress:** [PROGRESS.md](PROGRESS.md) (generated).

## Start (under 1 hour to your first green check)

Linux, Python ≥ 3.10:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
gnclab lessons            # builds the lesson notebooks from lessons/**/*.md
gnclab next               # tells you what to do now
jupyter lab lessons/m01/L1_frames_and_dcms.ipynb
```

Read the short text, implement `skew` and `R3` in
`workspace/m01_attitude.py`, and run `gnclab check m01.L1`. Watch the first
checks turn green.

## Daily loop

```text
gnclab next          # what to do now (always start here)
gnclab review        # due concepts, fresh numbers  (~5–10 min)
  ↓
lesson notebook      # 10-min read → implement → gnclab check mXX.LN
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
| `gnclab next` | The next 1–3 concrete steps. |
| `gnclab status [--write]` | Progress per lesson and retention; `--write` updates `PROGRESS.md`. |
| `gnclab check m01.L1` | Auto-grader for a lesson. Says *what* is wrong, never how to fix it. |
| `gnclab derive [m01.D1] ["expr"]` | Checks the final result of a paper derivation with sympy. Any equivalent form passes. |
| `gnclab drill m01.L1` / `m01` | Numeric drills with new random numbers. Results feed the review queue. |
| `gnclab review` | Spaced repetition (Leitner boxes: 1, 3, 7, 16, 35, 80 days). |
| `gnclab interview m01 -n 3 -t 120` | Timed interview questions with key points for self-scoring. |
| `gnclab lessons [--force]` | Builds notebooks from the Markdown lesson sources. |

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
lessons/m01/     lesson sources (.md) and notebooks (.ipynb)
workspace/       YOUR code — the graders test it
graders/         auto-graders (pytest)                                     ⚠ spoilers
projects/        module project briefs (your project files go in projects/mXX/)
progress/        your progress state and event log (commit it)
hardware/        drone track plan and bill of materials
docs/            roadmap, glossary, module template
archive/         the old 27-week course (retired, kept as raw material)
tests/           self-tests of the tool                                    ⚠ spoilers
```

## Reference books

- **M&C** — Markley & Crassidis, *Fundamentals of Spacecraft Attitude
  Determination and Control*, Springer 2014. Main textbook for Modules 1–7.
- Further references are listed per lesson under "Go deeper".

## License

See [LICENSE](LICENSE).
