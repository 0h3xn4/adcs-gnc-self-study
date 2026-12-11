# Handoff: gnclab video lectures (session of 2026-12-01 to 2026-12-08)

Branch: `claude/ecstatic-feynman-wgfp20`. `main` is fast-forwarded from this
branch when a lecture is finished.

## 1. Goal

gnclab is a self-study course in ADCS / GNC (10 modules, 42 lessons in
`lessons/mNN/`). This session makes one video lecture per lesson.

Requirements from the learner:

- 1080p, 8–12 min, English, intuitive, sourced from the textbooks.
- Intro of about 1 min with a recap of the previous lecture (course order).
- Quick checks for the viewer. No overlaps on screen. Natural voice.
- Voice: Phonon 31M ("Preston"). Subscripted symbols are spoken as
  "matrix A, B N" (the learner chose this form in a listening test).
- Standing instruction: "finish up everything" without waiting for
  feedback. The learner reviews all videos at the end.
- After the lectures: the engineering-practice track
  (`docs/engineering-practice.md`, agreed but not built) and a phone app on
  GitHub Pages (planned folder `/home/user/gnclab-lectures`, no commits yet).

## 2. Hard rules (keep them)

- `CLAUDE.md`: Claude is an examiner, never a tutor. Do not write, fix or
  explain code in `workspace/` or `projects/m*/`. Do not reveal drill
  answers or derivation targets (`gnclab/content/`, `graders/`, `tests/`
  are spoiler files). Lectures only *name* drills ("derivation D3",
  "gnclab check m02.L1").
- Privacy: never put the learner's e-mail address in any file or commit.
  Commits are authored as `Claude <noreply@anthropic.com>`.
- Books (Markley & Crassidis 2014 = "M&C", Vallado 4th ed. = "Vallado") are
  for private verification only. The repo `gnclab-sources` stays PRIVATE.
  Lectures cite and paraphrase; short quoted phrases at most.
- Hardware and material must be obtainable in Germany; no marketplaces
  (Amazon, eBay, AliExpress).
- Tests and agents must never write to `progress/`. Use
  `GNCLAB_PROGRESS_DIR=<scratch>/prog_agents`.
- Open issue for the learner: ask GitHub Support to purge PR refs #1–#42 and
  enable e-mail privacy (only the account owner can do this).

## 3. Status of the lectures

| Lecture | State |
|---|---|
| M01 L1 Frames and DCMs | Done, approved by the learner |
| M01 L2 Euler angles | Done, approved |
| M01 L3 Quaternions | Done, approved |
| M02 L1 Inertia | Done, verified, merged (9.0 min) |
| M01 L4 Kinematics | Verified (`lectures/m01/L4_kinematics.verification.md`). Writer was applying the fixes when the usage limit stopped it. **Draft on main.** |
| M02 L2 Euler's equations | Writer finished a render; was reviewing frames. Not verified yet. **Draft on main.** |
| M02 L3 Axisymmetric motion | Writer in progress. Not verified. |
| M02 L4 … M10 L4 | Not started (34 lectures). |

"Draft on main" means: commit 582eb62 fast-forwarded main with draft files
of these lectures. The final versions replace them.

Remaining order: m02 L4_numerics; m03 L1–L4; m04 L1–L4; m05 L1–L4;
m06 L1–L5; m07 L1–L5; m08 L1–L5; m09 L1–L3; m10 L1–L4.

## 4. How a lecture is made (pipeline)

All pipeline texts are in `lectures/pipeline/` (copied from the scratchpad):

- `LECTURE_BRIEF.md`: the full writer brief. The UPDATES sections at the
  end override earlier parts; "BATCH UPDATES 2" is the newest.
- `WRITER_PROMPT.md`, `VERIFIER_PROMPT.md`: templates. Fill `{MOD} {MM}
  {LES} {STEM} {TITLE} {PREV}`. Paths in them point to the old scratchpad;
  change them to the new one.
- `BATCH_STATUS.md`: tracking file of the batch.
- `source-tools/`: `srcgrep`, `pageimg`, `index.py` (see section 6).

Steps per lecture:

1. **Writer agent** writes `lectures/mNN/LN_<stem>.py` and `.sources.md`,
   renders to `<scratch>/lectures_v4/mNN/LN.mp4`, runs the audio and visual
   audits, and reviews frames until clean.
2. **Verifier agent** (independent) writes `.verification.md`: every claim
   against the source page images, every number recomputed, spoiler check,
   fresh frame review.
3. The writer applies the findings, renders again, runs the audits.
4. I check the render JSON (`visual_findings`, `style_warnings`,
   `take_warnings` all empty) and some frames.
5. Commit, fast-forward main (`git push origin HEAD:main`), copy the video
   to `media/MNN_LN_<Title>.mp4` (git-ignored).

Two writers run in parallel (4-CPU machine). When the 5-hour usage limit
stops agents, resume them after the reset; in a new session, start fresh
agents with the prompts and tell them to continue from the files on disk.

## 5. Important decisions and lessons learned

- Voice: Phonon 31M (gradium, Apache-2.0), voice Preston, via the `ptts`
  CLI. One call per say block; seeds 1..6; Whisper and signal checks pick
  the take. About 170 words per minute, so at most ~1,700 words.
- Phonon drops a final "-ed" ("planned" → "plan"): reword around it.
- Symbol speech: `PHONON_SYMBOL = "matrix {main}, {subs}"` in
  `gnclab/lecture_anim.py`. "matrix" is skipped after "matrix"/"matrices"
  or "times"; capitalized at a sentence start.
- Acronyms must be written unspaced in narration ("EKF", "RK4"). Spaced
  capitals ("E K F") are read as a matrix symbol.
- Respellings live in `PHONON_RESPELL` (cosine, coning). Never put
  respellings in narration text; they show in the subtitles.
- Renders use one work folder per lecture
  (`lectures/build/media_<m>_<L>`); parallel renders are safe now.
- Recurring verifier findings: spoken step counts that do not match the
  screen; uncited claims about practice; labels touching objects; captions
  vanishing before their block ends; thumbnails that do not match captions;
  wrong section numbers (also found in lesson text: M02 L1 and M01 L4
  were corrected).

## 6. Files that matter most

- `gnclab/lecture_anim.py`: lecture framework (Manim scenes, say blocks,
  Phonon voice, symbol speech, visual audit, `render()`).
- `gnclab/audio_audit.py`: faster-whisper audit (per clip and full video).
- `lectures/README.md`: how to install Phonon and render
  (env vars `GNCLAB_PTTS`, `GNCLAB_PHONON_MODELS`, `GNCLAB_PHONON_VOICE`).
- `lectures/m01/L1–L3_*.py` with `.sources.md` and `.verification.md`:
  the approved reference lectures.
- `tests/test_lectures.py`, `tests/test_viz_no_spoilers.py`.
- `docs/sources-policy.md`, `docs/module-template.md`, `CLAUDE.md`.
- Source lookup (needs the private books): clone `gnclab-sources`, run
  `pdftotext -layout` on each PDF into `<S>/mc/full.txt` and
  `<S>/vallado/full.txt`, run `index.py`, then use `srcgrep mc|vallado
  "regex"` and `pageimg mc <printed page>`. `pageimg` reads the PDFs from
  `/home/user/gnclab-sources/`. The repo copy of `index.py` writes the
  `printed` list that both tools need.
- Open sources were downloaded to `<scratch>/sources/open/` (NASA NTRS,
  arXiv, CelesTrak, ECSS, fbswiki, Caltech). They are not in the repo; a
  new session downloads them again from the citations in the
  `.sources.md` files.

## 7. What is left to do

1. Resume M01 L4: apply the findings in
   `lectures/m01/L4_kinematics.verification.md`, re-render, audit, merge.
2. Finish M02 L2 and M02 L3 writers, verify, fix, merge.
3. The 34 remaining lectures, two at a time, through the full pipeline.
4. Engineering-practice track (`docs/engineering-practice.md`); it may
   need extra network hosts.
5. Phone app on GitHub Pages (`gnclab-lectures`).
6. Send all videos to the learner for review.

## 8. Setting up a fresh container (done 2026-12-08, about 15 min)

1. `apt-get install -y texlive-latex-base texlive-latex-extra texlive-fonts-recommended texlive-science dvisvgm libcairo2-dev libpango1.0-dev pkg-config poppler-utils`
2. `python3 -m venv /home/user/.venv-gnclab`, then `pip install -e ".[lectures]"` and
   `pip install --only-binary=:all: "av>=15,<19"` (PyAV 19 breaks faster-whisper 1.2.1).
3. Phonon: `python3 -m venv lectures/build/venv-phonon`, `pip install ptts`, then curl the
   files of gradium/phonon-31m-en and `voices.jsonl` + `voices/*` of gradium/phonon-voices
   (see lectures/README.md).
4. Books: `pdftotext -layout` both PDFs from `gnclab-sources` into `<SC>/src/{mc,vallado}/full.txt`,
   copy `lectures/pipeline/source-tools/*` to `<SC>/src/`, run `index.py`, then `fixprinted.py`
   (index.py alone mistakes chapter numbers in running heads for page numbers).
5. Pipeline texts: copy `lectures/pipeline/*.md` to the scratchpad and replace the old scratchpad
   path. `mkprompt.py writer|verifier MM L` fills a prompt; append `CONTINUE_NOTE.md` for a lecture
   with files on disk. `vcollect.py` (fast visual check) goes to `<SC>/audio_audit/`.
6. Not reachable from the container: celestrak.org, ecss.nl.

## 9. Shipping (from 2026-12-08, see CLAUDE.md "Autonomous workflow" and "Releases")

`main` is no longer fast-forwarded from this branch. Finished lectures ship in batches: a branch
from `main` (worktree), PR through `gh api`, squash merge when CI passes, then a release
(`vX.Y.Z`, feat = minor while 0.x). Branches are auto-deleted after a merge, so never open a PR
from the long-lived work branch.
