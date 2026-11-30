# M01 · L1 — Frames and direction cosine matrices

**Read:** ~10 min · **Work:** 60–90 min · **Grader:** `gnclab check m01.L1`

**After this lesson you can:**

1. State what `A_BN` does to vector components (passive convention).
2. Write `R1`, `R2`, `R3` from memory and compose rotations in the right order.
3. Get the principal axis and angle from a DCM, also near 0 and 180 deg.

---

## Read

### One vector, many sets of components

A GNC system uses many reference frames: an inertial frame **N**, the body
frame **B**, sensor frames, a local-vertical frame for orbits. A physical
vector (the Sun direction, a velocity) exists once. Each frame gives it a
different set of three components.

The **attitude matrix** (or *direction cosine matrix*, DCM) `A_BN` converts
components:

$$ \mathbf r_B = A_{BN}\, \mathbf r_N $$

Read the subscripts right to left: "from N to B". This is the **passive**
convention of Markley & Crassidis (M&C). The vector does not move. Only its
description changes.

Each element is a direction cosine: $A_{ij} = \mathbf b_i \cdot \mathbf n_j$.
So **row i of `A_BN` is the body axis b_i, written in N components.** Column
j is the reference axis n_j, written in B components.

### Properties

Both frames are orthonormal and right-handed. So

$$ A^T A = I, \qquad \det A = +1 . $$

Nine numbers, six constraints, three degrees of freedom. The inverse is the
transpose: $A_{NB} = A_{BN}^T$. Rotations chain like this:

$$ A_{CN} = A_{CB}\, A_{BN} \qquad \text{(inner subscripts cancel)} $$

The newest rotation stands on the **left**.

### Active versus passive

An *active* rotation matrix turns a vector inside one frame. It is the
**transpose** of the passive matrix for the same angle. `scipy`, most
graphics code and many robotics libraries are active. M&C, this course and
much spacecraft code are passive. Mixing the two is a classic bug: the
result looks plausible but has the wrong sign. Always write the convention
down, and test it with a 90 deg case you can draw by hand.

### Elementary rotations

Rotate frame N by angle *a* about its third axis to get B. Then
$\mathbf b_1 = \cos a\,\mathbf n_1 + \sin a\,\mathbf n_2$ and
$\mathbf b_2 = -\sin a\,\mathbf n_1 + \cos a\,\mathbf n_2$. These are the rows:

$$ R_3(a) = \begin{bmatrix} \cos a & \sin a & 0\\ -\sin a & \cos a & 0 \\ 0 & 0 & 1\end{bmatrix} $$

Do the same projection yourself for $R_1(a)$ and $R_2(a)$. Watch $R_2$: its
$+\sin a$ sits **below** the diagonal. Rule: $+\sin$ is at the cyclic
position (1,2), (2,3) or (3,1).

### Euler's rotation theorem

Any rotation equals **one** rotation by an angle $\varphi$ about a fixed unit
axis $\mathbf e$ (the *principal axis*). The axis has the same components in
both frames, so $A\mathbf e = \mathbf e$: it is the eigenvector for
eigenvalue 1. With the cross-product matrix $[\mathbf e\times]$
(`skew(e)`, where $[\mathbf e\times]\mathbf w = \mathbf e\times\mathbf w$):

$$ A(\mathbf e,\varphi) = \cos\varphi\, I \;-\; \sin\varphi\,[\mathbf e\times] \;+\; (1-\cos\varphi)\,\mathbf e\mathbf e^T $$

The minus sign belongs to the passive convention.

**Inverse problem.** The trace gives the angle (derivation D1 below). The
antisymmetric part $A - A^T = -2\sin\varphi\,[\mathbf e\times]$ gives the
axis. Two traps make this numerically hard:

* **Near 0 deg**, $\cos\varphi$ is flat. `arccos` of the trace loses about
  half of the significant digits. Prefer `atan2(sin, cos)`.
* **Near 180 deg**, $\sin\varphi \to 0$. The antisymmetric part vanishes, and
  dividing by it amplifies round-off. Use the symmetric part
  $\tfrac12(A + A^T) - \cos\varphi\, I = (1-\cos\varphi)\,\mathbf e\mathbf e^T$
  instead. It is largest exactly where the other one fails.

The grader tests both traps. *Tip:* Lesson 3 gives a cleaner route through
quaternions. You can come back and rewrite `dcm_to_axis_angle` then.

---

## See it

Move the axis and the angle. Check that `A @ e` equals `e`. Check how the
trace changes with the angle only. Go to 360 deg.

```python
%matplotlib inline
from gnclab.viz import axis_angle_explorer
axis_angle_explorer()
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

1. Why is row *i* of `A_BN` equal to $\mathbf b_i$ in N components?
2. You have `A_BN` and `A_CN`. Give `A_CB`.
3. Why is `arccos((trace - 1)/2)` a poor choice for tiny angles?

## Go deeper (optional)

* M&C, Chapter 2: vectors, frames, attitude matrix, rotation axis and angle.
* M. D. Shuster, "A Survey of Attitude Representations", *J. Astronautical
  Sciences* 41(4), 1993 — the classic reference on all of Module 1.
