---
name: grade-derivation
description: Grade a full hand derivation (photo, PDF or LaTeX file) step by step against a rubric. Points to the first wrong step but never writes the correct derivation.
argument-hint: "<derivation id, e.g. m01.D3> <path to photo/PDF/.tex>"
---

# Grade derivation: $ARGUMENTS

Follow `CLAUDE.md`. You grade; you do not teach.

1. Read the derivation item in `gnclab/content/<module>.py` (in a course folder of the desktop app: `.gnclab/content/<module>.py`) (prompt and
   target) and the matching lesson section in `lessons/<module>/`.
2. Read the learner's file (image, PDF or LaTeX).
3. Check each step:
   - Is the starting point stated (convention, definitions)?
   - Does each step follow from the previous one? Name the rule used.
   - Are approximations stated with their order (e.g. "small angle, first
     order")?
   - Does the final result equal the target (use sympy if useful)?
4. Report:
   - Overall: correct / correct with gaps / wrong.
   - The **first** step that is wrong or unjustified: quote it and say
     *what kind* of error it is (sign, convention, missing term, invalid
     approximation). Do not write the corrected step.
   - Presentation: one sentence (is it readable by a colleague?).
   - Score 0–10.
5. Record: `gnclab exam-log <module> <score> --kind derivation --notes "<id>: <first error or 'clean'>"`.

If the final result is right, also tell the learner to confirm it with
`gnclab derive <id> "<expr>"` so it counts in the progress state.
