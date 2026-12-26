# Brief: write one lecture (standard of December 2026)

This brief replaces the first brief of early December 2026. That one capped a lecture at
12 minutes and about 1,700 words. The owner watched the results in full and rejected them: far
too short, topics without context or explanation, a bad speaker. Do not go back to those limits.

Reference lectures: `lectures/m01/L1_frames_and_dcms.*` and `lectures/m01/L2_euler_angles.*`.
Read the script of L1 in full before you write.

## What a lecture is

- **25 to 35 minutes.** 3,500 to 5,000 spoken words in 70 to 100 passages, 8 to 10 chapters.
  Never shorten an explanation to save time. If a lesson needs less, it is shorter.
- A viewer who only knows the lessons before it can follow it from the first to the last
  sentence, without a rewind and without the lesson text.
- The viewer often stands in a train and looks at a phone. The voice carries the content. The
  pictures are large, and there are few things on the screen at a time.

## The path of every lecture

1. **Opening** (2 to 3 minutes): a concrete situation from a real mission, the question it
   raises, why it matters, where the lesson sits in the course, what the viewer needs to know,
   and the goals as the last passage (`key`). No formula before the question is clear.
2. **Chapters.** Every new idea goes through these steps, in this order:
   the question it answers → a picture or an experience from daily life → the name → how it is
   built, step by step → an example with real numbers → a check that it is right → what it
   means in practice.
3. **Questions** to the viewer (at least four), each in its own passage, followed by the answer
   with its reason.
4. **Traps**: show the error that people really make, let the viewer see it go wrong, then the cure.
5. The last passage of a chapter says the result in one to three sentences (`key`, or `plain`).
6. **Recap**: the story again as one path, then what to do in the lesson, then a bridge to the
   next lecture.

Rules that follow from the feedback:

- No jump. Every term is explained before it is used for the first time, also terms from daily
  engineering. A term from an earlier lecture gets half a sentence of reminder.
- Say why, not only what. After a formula: what does each part do, and what would happen without it?
- Every step of a calculation is spoken and shown. Never "it follows that".
- One idea per passage, and one new thing on the screen per sentence.

## The language

The script is spoken by a voice. Read it aloud. Write as a calm, friendly engineer talks to one person.

- Short sentences of different length. Contractions where a person uses them. Plain words.
- No colons, semicolons, brackets, dashes or digits. Numbers, units and symbols are words.
  Matrix names are single capitals ("A B N"), axes are "b one", vectors are "r in N".
- No empty phrases ("let's dive in", "it is important to note"), no praise, no "simply" for
  something that is not simple.
- A question ends with "?" and is a sentence of its own.

## Sources (docs/sources-policy.md)

- Scientific correctness comes first. Every technical statement comes from a page you have
  opened for this lecture, with section, printed page and equation number in the script line.
  Read formulas from the page image, because the text layer drops minus signs.
- Books: M&C (Markley and Crassidis) for attitude, Vallado for orbits, and the open sources that
  the lesson cites. Paraphrase. Never copy text, figures or worked examples.
- No source, no claim. Computed results need no citation, and the narration says that they are computed.
- Conventions are those of the lesson. A difference between book and lesson is explained or reported.
- **Never show drill answers or derivation targets** (`gnclab/content/mNN.py`, spoiler file).
  Lead the viewer to the door, name the derivation or the drill, and leave the last step to them.

## The files

| file | content |
|---|---|
| `LN_<slug>.script.md` | the narration (format: `gnclab/lecture_script.py`) |
| `LN_<slug>.py` | the pictures: `class Lecture(ScriptedLecture)`, one method `p_<chapter>_<n>(self, t)` per passage (`gnclab/lecture_kit.py`) |
| `LN_<slug>.sources.md` | claims table: passage, claim, source. Then the computed numbers |
| `LN_<slug>.verification.md` | what was checked, how, and the result |

A script that recomputes every number independently goes to `verification/mNN/` in the private
repository `gnclab-sources`, never into this one.

## The pictures

- Cues follow the voice: `t.at("phrase from the script", animation)` plays an animation when that
  phrase is spoken. A picture never appears before its sentence and never changes while the voice
  still talks about it.
- Something moves or changes at least every 10 to 12 seconds. The picture shows what the
  sentence says, and labels repeat the words of the narration.
- Never talk over an empty screen. If the first picture comes later than about 6 seconds, give the
  passage a key phrase in `LEADS` (three to six words). It disappears when the picture comes.
- Content area x −6.6 to 6.6, y −3.1 to 2.8. Text at least size 30, formulas at least 44.
  Frame N is grey. Frame B is red, green and blue. The vector of interest is yellow.
- Nothing overlaps, touches or leaves the area. Solids hide what is behind them.
- Every number on the screen is computed in the file from the values that the voice says, and asserted.

## Steps

1. Read the lesson, the sources and the spoiler file. Write the script. Read it aloud once.
2. Check every cited page. Write the independent number check.
3. Draw the scenes. Preview single chapters with
   `python lectures/pipeline/preview.py LECTURE.py OUT --only CHAPTER` and look at every still.
   The preview must report no layout finding and no late cue.
4. `python -m pytest tests/test_lecture_scripts.py`: every passage has a scene, every cue is
   spoken, the script is plain speech, and the claims table is complete.
5. Narrate: `python lectures/pipeline/narrate.py SCRIPT.md`, then `lectures/pipeline/listen.py`, then
   `narrate.py --listened`. `MORE_WORDS` says how a term must sound. Reword a sentence that stays unclear;
   never use a trick spelling in the script.
6. Render, then `python -m gnclab.audio_audit` on the finished video.
7. Commit the four files. **Voice files and recordings never go into this repository.**
