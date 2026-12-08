# Brief: write one animated, source-grounded lecture

Repo: `/home/user/adcs-gnc-self-study` (course "gnclab"). Other agents may
work in the same repo: touch ONLY your own files (listed below). Do not run
git commands that change state (commit, checkout, stash, reset).

## The learner

Learns GNC/flight dynamics, 5–10 h/week, watches these lectures on a
phone while **standing on a commute**: audio carries the content, visuals
must be big, clear and readable on a small screen. The learner is a **very
visual learner**: every concept must be shown graphically (geometry,
motion, transformation, plots), not only as text or formulas. The learner
found a previous version monotone: the narration must be engaging.

## IMPERATIVE: sources rule (read docs/sources-policy.md)

Every technical statement (definition, formula, sign, value, property,
algorithm step, rule of thumb, historical fact, claim about practice) must
come from a passage you have **actually read in this session**, and carry
a citation with section, printed page, and equation number for formulas.
Nothing from memory. If you cannot find a source for something, leave it
out. Results computed on screen by your own code are allowed and need no
citation (say so in the narration: "let's compute it").

Tools (bash):
- `S=/tmp/claude-0/-home-user/9c902494-84d9-5fef-b4a0-764eb27df789/scratchpad/sources`
- `$S/srcgrep mc|vallado "regex" [context]` → hits with printed page and section.
- Full page text: `$S/mc/pages/NNNN.txt` (NNNN = PDF page; `srcgrep` prints both).
  M&C table of contents: PDF pages 0009–0016. Vallado: 0011–0026.
- **Formulas:** the text layer garbles math (e.g. "D" for "="). For EVERY
  formula you use, render the page: `$S/pageimg mc <printed_page>` prints a
  PNG path; open it with the Read tool and read the equation from the image.
- Open sources (allowed hosts): ntrs.nasa.gov, arxiv.org, export.arxiv.org,
  fbswiki.org, www.cds.caltech.edu, celestrak.org, ecss.nl. Download with
  curl into `$S/open/` and cite with exact location.
- Keys: `M&C` (Markley & Crassidis 2014), `Vallado` (4th ed., 2013).

Copyright: explain in your own words; do not copy the books' text, figures
or worked examples. Short quoted phrases only to pin a definition.

Course conventions = M&C: passive attitude matrix A_BN with r_B = A r_N,
quaternion scalar-last, A(q ⊗ p) = A(q)A(p), q̇ = ½ [ω;0] ⊗ q. Check that
the course lesson text you build on (`lessons/mNN/LN_*.md`) uses the same
symbols; if the lesson and the book disagree on anything, report it.

## Framework

Read `gnclab/lecture_anim.py` (docstring) first. A lecture is
`lectures/mNN/LN_<slug>.py` with `class Lecture(LectureScene)` (or
`Lecture3DScene` for 3-D), `lecture_id`, `title`, and `construct()`:

```python
from manim import *
from gnclab.lecture_anim import LectureScene

class Lecture(LectureScene):
    lecture_id = "m01.L1"
    title = "Frames and direction cosine matrices"

    def construct(self):
        card = self.title_card("Module 1 · about 10 minutes")
        with self.say("Opening sentence.") as t:
            self.play(FadeIn(card), run_time=min(2, t.remaining))
        ...
        with self.say("Fact sentence(s).", cite="M&C §2.9.1, p. 41, Eq. (2.109)") as t:
            self.play(Write(eq), run_time=t.remaining)
```

- `say(text, cite=...)`: narration drives timing; `t.remaining` is the
  time left in the clip; leftover time is waited automatically. One `say`
  = 1–3 sentences. Use several animations inside one `say` by splitting
  `t.remaining`.
- `self.heading(text)` returns a heading mobject and marks a chapter.
- Pronunciation: `LEXICON` in lecture_anim.py. If a technical word or name
  is likely mispronounced, report it (do NOT edit lecture_anim.py).
  Write numbers and symbols as words in narration ("one half", "q four",
  "omega"); no symbols, no LaTeX in narration.
- Fonts: MathTex ≥ 44, Text ≥ 30 (phone screen). Max ~3 visual elements
  at once. Keep everything inside the 16:9 frame with margins.
- Colours: background is dark navy; use WHITE, BLUE (#58c4dd), YELLOW,
  RED, GREEN consistently (e.g. frame N grey, frame B blue/red/green).

## Style

- 10–12 minutes, 25–35 `say` blocks, 5–8 chapters via `heading`.
- Visual first: introduce each idea with a picture or motion, then the
  formula, then why it matters. Use ThreeDScene for 3-D frames where it
  helps (camera moves slowly).
- Engaging narration: questions to the viewer, a concrete motivation
  (spacecraft/drone/lander example — sourced if it is a factual claim),
  contrast ("here is the trap"), short and varied sentences, signposting
  ("three things to remember"). No filler, no exaggeration.
- Depth: deeper than the 10-minute read of the lesson, but stay on the
  lesson's topic; end with a recap and a pointer to the lesson notebook.

## Teaching rules (learner feedback on the first sample: "not intuitive enough; one would have to rewatch to grasp a small part")

- **Fewer ideas, explained fully.** At most 5–6 key ideas per lecture
  (about one per 2 minutes). Drop side topics instead of squeezing them in.
  Target 25–35 `say` blocks for 10–12 minutes, not 45.
- **Intuition → picture → name → formula → meaning**, in that order, for
  every key idea. Start each idea with a concrete question or situation the
  viewer can picture ("Your drone's camera sees the runway at …").
- **Say it twice:** after the formula, restate the idea in plain words and
  point at the picture again ("so, the first row is just b one, written in
  N").
- **Worked example with real numbers** for each key idea, animated step by
  step (computed on screen = no citation needed).
- **One prediction pause per key idea:** "Before I show it: what do you
  think happens to …? … Here it is." (leave ~1.5 s of silence after the
  question: an explicit `self.wait(1.5)` is OK there).
- **Takeaway card** at the end of each chapter: one short sentence on
  screen, read aloud.
- **Slow animations:** at least 1.5 s per transformation; never more than
  one thing moving at a time unless the motion is the point; keep the
  viewer's eye on one spot.
- **Recap** at the end: the 3–5 takeaways again, then the pointer to the
  notebook.
- Narration: conversational, second person, short sentences, varied
  rhythm; no stacked clauses; never read a formula symbol by symbol unless
  it is being built on screen.

## Intro (learner decision: about 1 minute, every lecture, in this order)

1. **Big picture / why (15–20 s):** why this topic matters in real GNC
   work, with ONE real-mission example from a source you have read (cite
   it). Show a picture, not a wall of text.
2. **Where we are (10–15 s):** `course_map(lecture_id)` from
   gnclab.lecture_anim (module strip + lessons, current one highlighted).
   Say in one or two sentences what came before and which later topic
   this lesson prepares (e.g. "frames now, quaternions next, the
   attitude filter in Module 6"; the later modules exist in the course).
3. **Recap (from lesson 2 on, 15 s):** the 2–3 key pictures of the
   previous lecture, each with one sentence. Lesson 1 of Module 1 has no
   recap (first lecture of the course): instead, one sentence on what the
   learner needs (vectors, matrix multiplication).
4. **Learning goals (10 s):** 3–5 concrete goals on screen ("After this
   lecture you can …"), read with tone="key".
5. **Agenda (5–10 s):** `agenda(chapter_titles)` — the route; then start
   chapter 1.

The intro has no chapter number; it starts after the title card.

## Narration script rules (learner feedback round 2 — the voice is a speech model, write for it)

- **No colons or semicolons in narration.** They make the voice chain
  clauses into one run-on sentence. Use full stops. (The renderer prints a
  "style" warning for every colon/semicolon; fix all of them.)
- **Questions to the viewer are separate sentences ending with "?"**, and
  use `tone="question"`. Never "Your turn." as a statement; write e.g.
  "Here is a question for you. If the rows are the body axes, what do the
  columns hold?"
- **No reported questions** ("…and asks where does …"). Make it two
  sentences: "Someone hands you this matrix. Where does the body's x axis
  point?"
- **No lone interjections** ("Honestly, …", "Well, …", "So, …" at the
  start); the voice renders them lifeless.
- **Symbols:** write matrix names as separate capital letters ("A B N"),
  vectors as "r in N", numbers as words. The framework spells "A B N".
- **Tones at inflection points** (as a human speaker changes tone):
  `tone="key"` for takeaways and conclusions, `tone="plain"` for the
  plain-words restatement, `tone="question"` for questions to the viewer.
  A tone applies to a whole `say` block, so put those sentences in their
  own block.
- **Slides never change while their narration is still running.** Remove
  or replace content only in a later `say` block (or after the block
  ends) — never inside the block that talks about it. Hold a finished
  slide at least 0.5 s after its last sentence.

## Wording for natural speech (learner decision: fix prosody by wording, no splicing)

- Keep questions short (≤ 10 words) and put the key word early.
- No noun stacks before the verb ("the body x axis point" sounds rushed);
  write "the body's first axis", "b one" (M&C notation) or "the x axis of
  the body" instead.
- Avoid letter-word compounds in questions ("x-axis" merges into one blur);
  prefer the course symbols ("b one", "n three").
- One idea per sentence; never more than one subordinate clause.

## Takeaways (learner feedback: "dull and useless")

Replace per-chapter takeaway cards with a **quick check**: one short
question about the idea just explained (`tone="question"`), a 2 s pause
(prediction), then the answer shown visually on the picture (not a text
card), then ONE sentence with `tone="key"` that states the rule. The final
recap stays, but as a fast visual montage of the key pictures, each with
one `tone="key"` sentence.

## Visual quality rules (learner feedback: overlapping glyphs)

- Vectors and matrices with numbers: use `col_vector(values)` /
  `matrix_tex(rows)` from gnclab.lecture_anim (one LaTeX bmatrix: brackets
  always fit; fixed-width numbers). For live values, rebuild them with
  `always_redraw(lambda: col_vector(...))`.
- Projections ("shadows") must be clearly visible: choose example vectors
  whose projections lie well away from the axes and from each other.
- No overlaps: brackets, labels and numbers must never touch. Live numbers
  (DecimalNumber, DecimalMatrix) use FIXED width: same number of decimals,
  always reserve the minus sign (e.g. format with a leading space or
  `include_sign=True`), and rebuild/re-position brackets when the content
  changes, or size the brackets for the widest value.
- Labels on moving vectors: offset them away from the arrow tip; check
  they never cross another label.
- Check frames DENSELY where anything moves or updates: every 1 s in those
  passages (ffmpeg `fps=1` over the time range), not only every 20 s.
- Minimum sizes for the phone: MathTex ≥ 44, Text ≥ 30, line width ≥ 4.
- Output resolution is 1080p (the renderer's default); look at frames at
  full 1920×1080 resolution when checking fine details.
- The renderer reports silences > 1.2 s: only intended prediction pauses
  may remain.

## Deliverables (your files only)

1. `lectures/mNN/LN_<slug>.py` — the lecture.
2. `lectures/mNN/LN_<slug>.sources.md` — claims table: `| # | claim (paraphrase) | source + location | how checked (text / page image / numeric) |`, one row per cited `say`, in order. Plus a "Computed on screen" list.
3. Render it: `export PATH=/home/user/.venv-gnclab/bin:$PATH; cd /home/user/adcs-gnc-self-study; python -m gnclab.lecture_anim lectures/mNN/LN_<slug>.py --out /tmp/claude-0/-home-user/9c902494-84d9-5fef-b4a0-764eb27df789/scratchpad/lectures_v3` (1080p by default; a 12-min lecture takes roughly 15–30 min to render)
4. Visual check: extract a frame every ~20 s (ffmpeg), tile them into
   contact sheets, LOOK at them with the Read tool, fix overlaps, clipped
   or tiny text, and empty frames. Repeat until clean.
5. Delete `lectures/build/media` leftovers only if render() did not.

## Final report (≤ 300 words)

Duration, number of say blocks and citations, sources used, any lesson
vs. book discrepancy, words that need a LEXICON entry, anything you could
not source and therefore left out.

- IMPORTANT: whenever you run gnclab, a grader through gnclab, or a notebook, set GNCLAB_PROGRESS_DIR=/tmp/claude-0/-home-user/9c902494-84d9-5fef-b4a0-764eb27df789/scratchpad/prog_agents — never write to the repo's progress/ folder (it holds the learner's real progress).

## Audio rules (from the audio audit, 2026-12-01)
- Do not start a clip with a one- or two-word sentence such as "Quick check." At
  question speed the first consonant gets lost ("Wig check"). Write "Time for a quick check."
- After rendering, run the per-clip audit and the full audit (see lectures/README.md).
  Every reported item must be fixed or be a listed recogniser ambiguity.

## UPDATES 2026-12-07 (override anything above that conflicts)

Reference lecture: `lectures/m01/L1_frames_and_dcms.py` is the approved model (learner
approved it). Read it fully. Reuse its layout grid, helpers and patterns (S/say wrapper,
swap, seq, key_after, sent_times, band_title, center_of, col/matrix helpers, numpy
asserts); copying helper code from it into your lecture is fine. Design new visuals for
the new content, in the same visual language and colours.

Voice: Phonon 31M, voice "Preston" (learner's choice). Each `say` block is generated in
ONE call, so write each block as natural, flowing speech. Speed is about 170 words per
minute: **8–12 minutes means at most about 1,700 words of narration** (L1 had 1,818 words
= 11.1 min). Title card: "Module 1 · about N minutes" with the real rendered length.
- The renderer prints `AUDIO … no clean take` for a block where Whisper or the signal
  checks failed in all takes. Reword that block (same meaning) and re-render it. Phonon
  is fast (seconds per block); the first render synthesizes everything in minutes.
- Words the voice gets wrong are respelled in `PHONON_RESPELL` (gnclab/lecture_anim.py).
  Do NOT edit that file: report any word that needs a new respelling, and reword
  around it meanwhile. Known: avoid plural "axes" where "axis" would confuse (sounds the
  same); "cosine" and "r in N" are already handled.
- Questions: short, key word early, tone="question". A thinking pause after a quick-check
  question is an explicit `self.wait(…)` (2.5–3 s), as in L1.

Layout grid (scene units, frame 14.22 × 8): heading band y ∈ [3.0, 3.75]; content area
x ∈ [-6.6, 6.6], y ∈ [-3.1, 2.8]; bottom band y < -3.25 is reserved for the citation.
Objects that overlap on purpose get `mob.audit_ok = True`.

Correctness: every formula on screen is a claim. Check each against the page IMAGE
(`$SRC/pageimg mc <printed page>`, then Read the PNG). Compute every number on screen
with numpy from the same values the narration uses, and assert them in the scene code.
Add a table "on-screen formulas and where they were checked" to the sources file.

Examiner rule (CLAUDE.md of the repo): the course has drills and derivations for each
lesson in `gnclab/content/m01.py` (SPOILER file: read it, never quote it). The lecture must
NOT reveal drill answers or derivation targets (L1 showed ϑ = cos⁻¹(f(tr A)) and said
"derive f yourself: derivation D1"). Point to them instead.

Intro: lesson 2 of the module, so the intro includes the recap of L1 (2–3 key pictures:
r_B = A_BN r_N, rows = body axes in N, chains read right to left), one sentence each.

Process until clean:
1. Fast visual check without video: `python $SC/audio_audit/vcollect.py <lecture.py> <out.json> <mediadir>`
   (SC = the scratchpad) must print `0 visual findings`.
2. Full render to `$SC/lectures_v4`. Summary: 0 VISUAL lines, AUDIO lines fixed, only the
   intended think pauses as long silences.
3. Frame review: a frame at the END of every say block (times from `narration` in the output
   JSON) and 1 frame/s wherever something moves; tile into contact sheets (ffmpeg tile; use
   `ffmpeg -nostdin` inside shell loops) and Read them; full 1920×1080 frames for fine detail.
   Look for overlaps, clipping, tiny text, wrong or inconsistent formulas/numbers, labels on
   the wrong object, visuals that do not match the narration at that moment.
4. Audio audit: `python -m gnclab.audio_audit <mp4> --clips <json> --model-dir lectures/build/whisper`.
   Every item fixed or explained (recogniser ambiguity) in your report.
Use GNCLAB_PROGRESS_DIR=$SC/prog_agents and HF_HUB_DISABLE_XET=1. No git commands that change state.

## UPDATES 2026-12-07, evening (after L2; override anything above that conflicts)

Reference lectures: L1 AND `lectures/m01/L2_euler_angles.py` (approved, merged). Read L2's
sources file sections "Narration changes" and "Changes after the independent claim check":
they list the mistakes to avoid (claims stronger than the source; key sentences that
contradict the screen; labels that equate unlike things, e.g. a rate with a unit vector;
captions that name a real object over a generic sketch).

Voice lessons from L2:
- Symbols with subscripts are now spoken "matrix A, B N" automatically (learner's choice).
  Write "A B N" in the narration as before; do NOT add the word "matrix" yourself, except
  where the sentence needs it anyway (the code drops a doubled "matrix").
- Phonon often drops a final "-ed" ("planned" -> "plan", "gimbaled" -> "gimbal"). If the
  check flags it, reword without the -ed form (e.g. "Their plan was…", "gimbal platform").
- Whisper may hear "r in B" as "R and B": the audit tolerates this; ignore.

Intro of L3: recap of L2 in 2–3 pictures (3-2-1 = yaw, pitch, roll about the moving axes;
matrix A B N = R1 R2 R3; at 90° pitch yaw and roll share one axis; any 3 numbers have a
singular point somewhere), one sentence each, then why four numbers.

## BATCH UPDATES 2026-12-08 (all remaining lectures; override anything above that conflicts)

The learner approved M01 L1–L3 and asked for all remaining lectures without further
check-ins. Quality bar unchanged. Reference lectures: lectures/m01/L1–L3 (*.py, *.sources.md,
*.verification.md). Read L3's verification and "Changes after the independent claim check"
sections too: the same kinds of mistakes recur (claims stronger than the source, e.g.
"first paper" vs "first known paper"; statements true only in a range; a general claim
from one section; a spoken statement that does not match the numbers on screen).

- Intro: recap of the PREVIOUS lecture in course order (for a module's first lesson, the
  last lesson of the previous module), read from its lesson Markdown and, if present, its
  lecture file. 2–3 pictures, one sentence each.
- Title card: "Module N · about M minutes" (real length); course map highlights the module.
- Sources: M&C for attitude topics, Vallado for orbits, and the open sources in the list
  above for everything else (estimation, control, guidance, numerics). Use the source the
  lesson Markdown cites. Download open sources with curl into $S/open/<short-name>/ and
  cite them with section/page/equation exactly; render PDF pages to PNG (pdftoppm) and READ
  the images for formulas. If no allowed source supports a lesson topic, leave it out and
  say so in the sources file.
- Words the voice still gets wrong: report them; never edit gnclab/lecture_anim.py.
  Known: "quaternions" was once read "korternians"; final "-ed" is sometimes dropped.
- All-capital words are spelled letter by letter: write acronyms that are words as words
  (e.g. "Quest"), and real initialisms (EKF, UKF, LQR, PID) as capitals.
- Output directory: $SC/lectures_v4 (SC = the scratchpad). Never write outside your own
  deliverables, the scratchpad, and $S/open/.

## BATCH UPDATES 2 (2026-12-08, after M02 L1 and M01 L4)
- Acronyms: write them UNSPACED in narration ("EKF", "UKF", "MEKF", "RK4", "DCM"). The framework spells them as letters. NEVER write spaced capitals ("E K F", "R K 4"): two or more spaced single capitals are an attitude-matrix symbol and are spoken "matrix E, K F". Check any acronym once in the clip audit; if a take is unclear, say the long form ("Kalman filter", "Runge Kutta").
- Respellings live in PHONON_RESPELL in gnclab/lecture_anim.py (cosine, coning, ...). Do not put respellings like "cone-ing" in narration text: they show in the subtitles. Ask for a framework respelling in your report instead, and use a plain word until then.
- Renders use a per-lecture work folder (lectures/build/media_<m>_<L>); parallel renders of different lectures are safe.
- From the M02 L1 verification: spoken step counts must match the screen; no uncited claims about engineering practice; labels must not touch each other or objects; captions stay until their block ends; thumbnails match their captions.
