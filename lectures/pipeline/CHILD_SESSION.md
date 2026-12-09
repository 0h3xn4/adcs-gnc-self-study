# Conductor guide for a parallel lecture session

You run the lecture pipeline for one module in your own cloud container.
The coordinator session (the one that started you) does the final check and
all shipping. Read `CLAUDE.md` first: its hard rules apply to you and to
every agent you start (examiner, never tutor; no spoilers; books private;
never write to `progress/`; never put the learner's e-mail anywhere).

## 1. Setup (once, about 20 min)

1. The repository must be at `/home/user/adcs-gnc-self-study` (all prompts
   use this path). If your checkout is elsewhere, make a symlink.
2. Attach the private book repo: call `add_repo` with owner `0h3xn4`, repo
   `gnclab-sources`, access read. Clone it to `/home/user/gnclab-sources`.
   The books are for source checks only. Never copy, commit or quote them
   beyond short phrases.
3. Run `lectures/pipeline/setup_container.sh <your scratchpad>`. It installs the
   pinned toolchain, the Phonon voice (sha256-checked), Whisper and the book
   search tools, and writes the pipeline texts into the scratchpad.
4. `export GNCLAB_SC=<your scratchpad>` in every shell that runs
   `mkprompt.py`. Use `GNCLAB_PROGRESS_DIR=$GNCLAB_SC/prog_agents` always.

## 2. Pipeline per lecture (the quality bar is not negotiable)

Run at most 2 lectures at the same time (this machine has 2 render slots).

1. Writer: `python3 lectures/pipeline/mkprompt.py writer MM L > $GNCLAB_SC/p_w_mMMLL.md`.
   Start a general-purpose agent in the background with the prompt
   "Read the file <that path> and follow its instructions exactly. That file
   is your complete task brief." `mkprompt.py` appends `ENV_NOTE.md`; add an
   EXTRA line only for facts specific to this lecture.
2. Verifier (a NEW agent, never the writer): `mkprompt.py verifier MM L`,
   plus the EXTRA line "Take warnings on spelled acronyms are fixed; do
   not report them. Wrap any render or vcollect run in $GNCLAB_SC/renderslot.sh."
3. Send every WRONG, UNSUPPORTED, layout and audio finding to the writer with
   SendMessage, as a numbered list with the exact required change. The
   writer fixes, does the fast check, one final render, the audio audit and
   a listen-check of the changed blocks.
4. Your own check of the final render (do all of it, every lecture):
   - `<SC>/lectures_v4/mMM/LL.json`: visual_findings 0, style_warnings 0;
     read every take warning and long silence and decide whether it is real.
   - Frames: extract 8 frames spread over the video (ffmpeg), tile them
     into one contact sheet, Read it. Look for overlaps, clipped or tiny
     text, labels touching shapes, visuals that do not match the narration.
   - Listen-check: `python $GNCLAB_SC/resp/clipchk.py mMM/LL@<block start>`
     for every block with a new technical term and every flagged block.
     The take checker accepts one-letter slips ("mutation" for
     "nutation"), so read HEARD yourself.
   - Anything wrong goes back to the writer. Repeat until clean.
5. Respellings: if a word is heard wrong, test candidates with
   `python $GNCLAB_SC/resp/respell_test.py "Sentence with {w}.|Another {w} sentence." Word Cand1 Cand2`
   (Phonon, 3 seeds x 2 sentences, transcribed with Whisper). Add an entry to
   `PHONON_RESPELL` in `gnclab/lecture_anim.py` only if it is clean in 6 of 6 and does not change
   other words; record it in your status file. Never respell "fie" for Phi
   (heard "five"); "fee" is a valid pronunciation.
6. Lesson errors that a verifier finds (wrong page, wrong section, a claim the
   source does not support): fix the lesson `.md` and `.ipynb` the same way,
   keep the notebook valid JSON, and record it in your status file.

## 3. Git

- Work and push only on the branch you were started on (see your session's
  branch rules). Commit after each finished lecture and whenever files change:
  `lectures/mMM/LL_*.py`, `.sources.md`, `.verification.md`, lesson fixes,
  respellings, and your status file `lectures/pipeline/status/mMM.md`.
- Status file format: one line per lecture (`mMM/LL_stem: DONE (date): N.N min,
  verified (counts), what was fixed, checks done`), then notes (respellings,
  lesson fixes, open issues). Do not edit `BATCH_STATUS.md`.
- Videos: when a lecture is DONE, copy its final `LL.mp4`, `.json`, `.vtt`
  and `.jpg` to `transfer/mMM/` in the repo and commit them with
  `git add -f transfer/mMM` (the coordinator copies them out and never ships
  `transfer/`). Commit them in a separate commit "chore: transfer mMM LL renders".
- Never open a PR, never merge, never touch `main`, never tag or release,
  never force-push, never use `--no-verify`. Commit messages: conventional
  (`feat(lectures): ...`), no model identifiers.
- Run the tests before each push that changes `gnclab/` or `lessons/`:
  `GNCLAB_PROGRESS_DIR=$GNCLAB_SC/prog python -m pytest tests -q`.

## 4. Reporting

- Send the coordinator a short message (send_message) when the setup is done, when
  each lecture is DONE (length, verifier counts, fixes, your check results),
  and when you are blocked. Keep each message under 150 words.
- If a container restart kills your agents, resume them with SendMessage
  (they continue from their transcript), and restart killed renders.
- When all lectures of your module are DONE and pushed, send a final report
  and stop.
