# M01 · L1 — Frames and direction cosine matrices

**Read:** ~10 min · **Work:** 60–90 min · **Grader:** `gnclab check m01.L1`

**After this lesson you can:**

1. State what `A_BN` does to vector components (passive convention).
2. Write `R1`, `R2`, `R3` from memory and compose rotations in the right order.
3. Compute the principal axis and angle of a DCM, also near 0 and 180 deg.

---

## Read

### One vector, many sets of components

A GNC system uses many reference frames: an inertial frame **N**, the body
frame **B**, an Earth-fixed frame, a local-vertical/local-horizontal frame
for orbits (M&C §2.6). A physical vector (the Sun direction, a velocity)
exists once. Each frame gives it a different set of three components
(M&C §2.4, p. 25).

The **attitude matrix** (or *direction cosine matrix*, DCM) `A_BN` converts
components:

$$ \mathbf r_B = A_{BN}\, \mathbf r_N $$

Read the subscripts right to left: "from N to B". This is the **passive**
convention of Markley & Crassidis (M&C §2.4, p. 26; Eq. 2.99). The vector
does not move. Only its description changes.

Each element is a direction cosine: $A_{ij} = \mathbf b_i \cdot \mathbf n_j$
(M&C Eq. 2.43). So **row i of `A_BN` is the body axis b_i, written in N
components.** Column j is the reference axis n_j, written in B components
(M&C Eq. 2.45 and p. 27).

### Properties

Both frames are orthonormal and right-handed. So

$$ A^T A = I, \qquad \det A = +1 $$

(M&C Eq. 2.48 and §2.4–2.5, pp. 27–31: orthogonal with determinant +1, the
group SO(3)). Nine numbers, six constraints, three degrees of freedom (M&C
p. 42). The inverse is the transpose: $A_{NB} = A_{BN}^T$ (M&C Eq. 2.44).
Rotations chain like this (M&C Eq. 2.47):

$$ A_{CN} = A_{CB}\, A_{BN} \qquad \text{(inner subscripts cancel)} $$

The newest rotation stands on the **left**.

### Active versus passive

An *active* rotation (M&C: the *alibi* sense) turns a vector inside one
frame. A passive rotation (the *alias* sense) keeps the vector and turns the
frame. For the same rotation, the magnitude is equal but the sense is
opposite (M&C §2.4, p. 26), so the active matrix is the **transpose** of the
passive one (M&C Eq. 2.111b). M&C and this course use the passive sense.
M&C warn that this sign difference gives unexpected minus signs, and that
overlooking it has caused real errors in flight software (M&C p. 26 and
footnote 1: a velocity-aberration sign error on WMAP). Libraries do not all
document their choice, so write your convention down and test it with a
90 deg case you can draw by hand.

### Elementary rotations

Rotate frame N by angle *a* about its third axis to get B. Then
$\mathbf b_1 = \cos a\,\mathbf n_1 + \sin a\,\mathbf n_2$ and
$\mathbf b_2 = -\sin a\,\mathbf n_1 + \cos a\,\mathbf n_2$. These are the rows:

$$ R_3(a) = \begin{bmatrix} \cos a & \sin a & 0\\ -\sin a & \cos a & 0 \\ 0 & 0 & 1\end{bmatrix} $$

(M&C writes it $A(\mathbf e_3, a)$, p. 55.) Do the same projection yourself
for $R_1(a)$ and $R_2(a)$. Watch $R_2$: its $+\sin a$ sits **below** the
diagonal. Rule: $+\sin$ is at the cyclic position (1,2), (2,3) or (3,1).
You can check all three against the 3-2-1 example in M&C §2.9.6.

**Worked example.** The cell below shows one problem solved step by step.
Then it gives new numbers and leaves the last steps to you, one more step
each round. Terminal: `gnclab worked m01.L1`.

```python
from gnclab import worked_example
worked_example("m01.L1")   # worked example: all steps first, then the last steps are yours
```

```python
from gnclab import try_it
try_it("m01.elementary", "m01.composition")   # quick check: the answer and the reason come after
```

### Euler's rotation theorem

Any rotation equals **one** rotation by an angle $\varphi$ about a fixed unit
axis $\mathbf e$ (the *principal axis*; M&C calls $\mathbf e$ and the angle the
Euler axis and Euler angle, §2.8–2.9.1). The axis has the same components in
both frames, so $A\mathbf e = \mathbf e$: it is the eigenvector for
eigenvalue 1 (M&C Eqs. 2.100 and 2.104).

*Notation.* M&C write this angle $\vartheta$. This course writes $\varphi$
(`phi` in code, in the drills and in `derive`). Do not mix it up with the
roll angle $\phi$ of Lesson 2, which is a different quantity.

With the cross-product matrix $[\mathbf e\times]$
(`skew(e)`, where $[\mathbf e\times]\mathbf w = \mathbf e\times\mathbf w$;
M&C Eqs. 2.54–2.55):

$$ A(\mathbf e,\varphi) = \cos\varphi\, I \;-\; \sin\varphi\,[\mathbf e\times] \;+\; (1-\cos\varphi)\,\mathbf e\mathbf e^T $$

(M&C Eq. 2.108). The minus sign belongs to the passive convention: M&C
choose the sign so that the frame, not the vector, turns (p. 42).

**Inverse problem.** The trace gives the angle (derivation D1 below; M&C
§2.9.1). The antisymmetric part
$A - A^T = -2\sin\varphi\,[\mathbf e\times]$ gives the axis (it follows from
Eq. 2.108; M&C Eq. 2.114 writes it element by element). Two cases need care:

* **Near 0 deg**, $\cos\varphi$ is flat. M&C §2.9.1 uses the inverse
  cosine. Run the cell in *See it* to see what `arccos` does to small angles
  in double precision, and compare it with `atan2(sin, cos)`.
* **Near 180 deg**, $\sin\varphi \to 0$. M&C's axis formula (2.114) holds only
  for $-1 < \cos\varphi < 1$; at exactly 180 deg it divides by zero, and
  M&C take the axis from $A + I = 2\,\mathbf e\mathbf e^T$ instead (Eq. 2.115).
  Close to 180 deg you divide by a small number. The symmetric part
  $\tfrac12(A + A^T) - \cos\varphi\, I = (1-\cos\varphi)\,\mathbf e\mathbf e^T$
  (from Eq. 2.108) generalises Eq. (2.115). It is largest at 180 deg.

The grader tests both cases. *Tip:* Lesson 3 gives another route through
quaternions. You can come back and rewrite `dcm_to_axis_angle` then.

```python
from gnclab import try_it
try_it("m01.axis-angle")   # quick check: the answer and the reason come after
```

---

## See it

Move the axis and the angle. Check that `A @ e` equals `e`. Check how the
trace changes with the angle only. Go to 360 deg.

```python
%matplotlib inline
from gnclab.viz import axis_angle_explorer
axis_angle_explorer()
```

Small angles in double precision. This cell recovers a known angle from its
cosine with `arccos`, and from its sine and cosine with `atan2`. Look at the
relative error column.

```python
import numpy as np
for ang in [1e-2, 1e-4, 1e-6, 1e-8]:
    via_acos = np.arccos(np.cos(ang))
    via_atan2 = np.arctan2(np.sin(ang), np.cos(ang))
    print(f"angle {ang:.0e}:  arccos rel. error {abs(via_acos - ang) / ang:.1e}   "
          f"atan2 rel. error {abs(via_atan2 - ang) / ang:.1e}")
print("smallest non-zero angle arccos can return:", np.arccos(1 - np.finfo(float).eps / 2))
```

---

## Do it

Open `workspace/m01_attitude.py`. Implement the **Lesson 1** functions:
`skew`, `R1`, `R2`, `R3`, `is_dcm`, `axis_angle_to_dcm`, `dcm_to_axis_angle`.
Use only numpy. Then grade:

```python
from gnclab import check
check("m01.L1")
```

The grader says *what* is wrong. It does not say how to fix it. Re-run it
as often as you want.

---

## Derive it (paper first)

**D1.** Take the trace of $A(\mathbf e,\varphi)$. Use $\operatorname{tr}[\mathbf e\times] = 0$
and $\operatorname{tr}(\mathbf e\mathbf e^T) = \mathbf e^T\mathbf e$. Type
only your final result:

```python
from gnclab import derive
derive("m01.D1", "...")   # your expression in phi, e.g. "2*cos(phi)"
```

---

## Drill it

In a terminal: `gnclab drill m01.L1` (about 10 min, pen and calculator, not
your code). The concepts then go into your review queue.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m01.L1`.

1. Why is row *i* of `A_BN` equal to $\mathbf b_i$ in N components?
2. You have `A_BN` and `A_CN`. Give `A_CB`.
3. Why is `arccos((trace - 1)/2)` a poor choice for tiny angles?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m01.L1`. It comes back at your next review.

## Go deeper (optional)

* M&C, Chapter 2: §2.4 (change of basis, DCMs), §2.8 (Euler's theorem),
  §2.9.1 (axis and angle).
* M. D. Shuster, "A Survey of Attitude Representations", *J. Astronautical
  Sciences* 41(4), 439–517, 1993 — cited by M&C (Ch. 2, ref. 17) for the
  alias/alibi terms. Sources for this lesson: `sources/m01.md`.
