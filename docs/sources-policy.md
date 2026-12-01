# Sources policy

**Rule:** every technical statement in this course — in lessons, lectures,
drills, interview answers, labs and projects — is based on a published
source that was actually read, and cites it. Nothing is stated from
memory.

## What counts as a technical statement

A definition, formula, sign convention, numerical value, property,
algorithm step, rule of thumb, historical fact or claim about practice
("flight software usually …").

Not covered (no citation needed): questions to the learner, instructions
("open the notebook"), descriptions of what a figure shows, and results
that the course **computes in front of you** (a plot or number produced
by code in the lesson). Computed results show their code.

## Sources

| Key | Source | Access |
| --- | --- | --- |
| **M&C** | F. L. Markley, J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer, 2014 (corrected publication 2019) | the course owner's copy (private) |
| **Vallado** | D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013 | the course owner's copy (private) |
| Open sources | NASA Technical Reports (ntrs.nasa.gov), arXiv, Åström & Murray *Feedback Systems* (free edition), CelesTrak/Vallado SGP4 report, ECSS standards, peer-reviewed papers with open copies | public |

Citations name the source and the exact location: section, page and,
for formulas, the equation number — for example `M&C §2.9.3, p. 45,
Eq. (2.125)`.

## How content is checked

1. **Author** reads the source passage first (text, and the page image
   for every formula), then writes, and records each statement with its
   citation in a claims table (`*.sources.md`).
2. **Verifier** — a separate agent — opens every cited location again and
   marks each claim *confirmed*, *corrected* or *removed*. A claim without
   a confirmed source does not stay in the course.
3. **Formulas** are also checked numerically where possible (as the
   graders are).

## Copyright

The books are used only to verify statements. Lessons and lectures are
original explanations; they do not reproduce the books' text, figures or
examples. Short quotations are limited to what is needed to identify a
definition. The books themselves are not part of this repository.

## Conventions

The course uses the conventions of M&C (passive attitude matrix,
scalar-last quaternion, product with A(q ⊗ p) = A(q) A(p)). Where another
source uses a different convention, the citation says so and the
statement is converted.
