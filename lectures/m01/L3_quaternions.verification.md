# m01.L3 Quaternions: verification (v7)

Date: 2026-12-25. Lecture: `L3_quaternions.py` with `L3_quaternions.script.md`.

| check | how | result |
|---|---|---|
| sources | Every cited M&C page was opened as a page image (pp. 290, 291 and 313 also as text) and compared with the narration and the formulas on screen. | 36 of 36 cited passages confirmed |
| numbers | `verification/m01/lectures_v7_check.py` in the private `gnclab-sources` repository. It is written from the book's equations and imports nothing from the lecture or from gnclab. | all checks passed |
| signs | Product order against the matrix product, for the book example and random turns. The control law was simulated for one axis with both signs of the error quaternion. | one mistake found and corrected: the draft of long.4 said that the controller moves to the point with δq4 = −1. It moves away from it, to δq4 = +1. |
| spoilers | Script and stills were searched for the answers of the lesson's derivations, exercise and graded functions. See the rows marked NOT in the claims table. | none shown |

Limit of this check: the writer of the lecture also did this check. It was not done by a second person.
