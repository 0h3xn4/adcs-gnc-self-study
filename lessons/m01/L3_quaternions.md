# M01 · L3 — Quaternions

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m01.L3`

**After this lesson you can:**

1. Build $q$ from axis and angle, and $A(q)$ from $q$.
2. Multiply quaternions in the M&C convention and explain how it differs from Hamilton's.
3. Compute an attitude error that is correct for $q$ and $-q$.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m01.L3")   # recall first: the answer and the reason come after
```

### Definition

Take the principal axis $\mathbf e$ and angle $\varphi$ from Lesson 1. The
attitude quaternion is

$$ q = \begin{bmatrix}\mathbf q_v\\ q_4\end{bmatrix} = \begin{bmatrix}\mathbf e\sin(\varphi/2)\\ \cos(\varphi/2)\end{bmatrix}, \qquad \|q\| = 1 $$

(M&C Eqs. 2.81 and 2.124; M&C write $\mathbf q_{1:3}$ for $\mathbf q_v$ and
$\vartheta$ for $\varphi$.) Four numbers, one constraint, three degrees of
freedom (M&C p. 46). We store the scalar **last** (M&C). Some authors label
the scalar $q_0$ and put it first (M&C p. 38); the Hamilton convention as
described by Solà puts it first too (Solà 2017, Table 2, p. 34). Always
check.

### Attitude matrix

Substitute the half-angle identities into the axis–angle formula of
Lesson 1. The result is quadratic in $q$ and has **no trigonometric
functions** (M&C §2.9.3):

$$ A(q) = \left(q_4^2 - \|\mathbf q_v\|^2\right) I \;-\; 2q_4\,[\mathbf q_v\times] \;+\; 2\,\mathbf q_v\mathbf q_v^T $$

Because $A$ is quadratic, $A(-q) = A(q)$. Every attitude has **two**
quaternions (a 2:1 mapping). A rotation by $\varphi$ and by
$\varphi + 360°$ give opposite quaternions (M&C p. 47). This matters for
control: if the error quaternion starts with $q_4 < 0$, a control law that
ignores the sign is not guaranteed to take the shortest path (M&C §7.2,
p. 291; "unwinding", §7.6, p. 313).

**Worked example.** The cell below shows one problem solved step by step.
Then it gives new numbers and leaves the last steps to you, one more step
each round. Terminal: `gnclab worked m01.L3`.

```python
from gnclab import worked_example
worked_example("m01.L3")   # worked example: all steps first, then the last steps are yours
```

```python
from gnclab import try_it
try_it("m01.quat-def")   # quick check: the answer and the reason come after
```

### From a DCM back to a quaternion

The trace gives $4q_4^2 - 1$. Each diagonal element gives one more
$q_i^2$. The off-diagonal sums and differences give the products $q_iq_j$.
So you can compute all four squares, then **divide by the largest one**.
Dividing by $q_4$ fails at 180 deg, where $q_4 = 0$, and loses accuracy
near it. M&C present this
method in §2.9.3 (Eq. 2.135, p. 48, after Markley 2008): use the candidate
with the largest $|q_i|$ to minimise numerical errors. The grader tests the
180 deg case.

### The product and its convention

Composition of rotations becomes a quaternion product. This course uses the
M&C product $\otimes$ (M&C credit the notation to Lefferts, Markley and
Shuster 1982, p. 37), defined so that

$$ A(q\otimes p) = A(q)\,A(p) $$

(M&C Eq. 2.133), so $q_{CN} = q_{CB}\otimes q_{BN}$, the same order as the
DCM chain.

The **Hamilton** product is

$$ q\otimes_H p = \begin{bmatrix} q_4\mathbf p_v + p_4\mathbf q_v + \mathbf q_v\times\mathbf p_v\\ q_4p_4 - \mathbf q_v\cdot\mathbf p_v\end{bmatrix} $$

(M&C write it $q \odot p$, Eq. 2.82b, and say that Hamilton's product
corresponds to it, p. 38). The two products differ in exactly one place
(M&C p. 37). **Find it yourself**: take two 90 deg rotations about
different axes, compute $A(q)A(p)$ with your `quat_to_dcm`, and see which
product reproduces it. (With M&C's $A(q)$, the Hamilton product composes in
reverse order: $A(q\otimes_H p) = A(p)A(q)$; M&C Eq. 2.83 and p. 47.)

M&C warn that you must understand the conventions of any quaternion
equation you take from a source (p. 38). Solà describes the two most common
conventions: Hamilton, used by robotics libraries such as Eigen, ROS and
Google Ceres, and JPL, mostly used in aerospace (Solà 2017, §3.1,
pp. 34–36; Table 2 lists the differences — read it after you have done the
exercise above). He also shows how easy it is to get confused when mixing them
(p. 38).

The inverse of a unit quaternion is its conjugate: flip the sign of
$\mathbf q_v$ (M&C Eqs. 2.91, 2.95 and p. 46).

```python
from gnclab import try_it
try_it("m01.quat-product")   # quick check: the answer and the reason come after
```

### Attitude error

The error between an attitude $q$ and a reference attitude $q_{ref}$ is

$$ \delta q = q\otimes q_{ref}^{-1}, \qquad A(\delta q) = A(q)\,A(q_{ref})^T $$

In control, $q$ is the (estimated) actual attitude and $q_{ref}$ is the
command (M&C Eq. 7.2). In estimation, M&C put the true attitude on the left
and the estimate on the right (Eqs. 2.179, 6.11). Keep these roles: if you
swap them, you get the inverse error (M&C p. 39). For small
errors, $\delta q \approx [\,\delta\boldsymbol\theta/2;\;1\,]$: twice the
vector part is the small rotation vector (M&C Eq. 2.184). M&C's attitude
controllers feed back $\delta\mathbf q_{1:3}$ (§7.2, Eq. 7.7), and the MEKF
(Module 6) writes the true attitude as $\delta q(\delta\boldsymbol\vartheta)\otimes\hat q$
(M&C Eq. 6.11).

The error **angle** follows from the definition of $q$:
$2\arccos|\delta q_4|$, or `2 * atan2(norm(dq_v), abs(dq4))`. The absolute
value handles the double cover. For tiny angles, look again at the small-angle
cell in Lesson 1 before you choose.

```python
from gnclab import try_it
try_it("m01.quat-error")   # quick check: the answer and the reason come after
```

---

## See it

Rotate from 0 to 720 deg about one axis. After 360 deg the frame is back,
but the quaternion has changed sign:

```python
%matplotlib inline
from gnclab.viz import double_cover
double_cover()
```

---

## Do it

Implement the **Lesson 3** functions: `quat_to_dcm`, `dcm_to_quat`,
`quat_mult`, `quat_inv`, `quat_error`, `error_angle`.

```python
from gnclab import check
check("m01.L3")
```

Optional: rewrite `dcm_to_axis_angle` through `dcm_to_quat`, and re-run
`check("m01.L1")`.

---

## Derive it (paper first)

**D4.** Expand $A(q)$. Give the element in row 1, column 2.

**D5.** An error rotation by a small angle `dth`. Give the second-order
Taylor polynomial of $\delta q_4$ (a polynomial, not the closed form).

```python
from gnclab import derive
derive("m01.D4", "...")   # symbols: q1, q2, q3, q4
derive("m01.D5", "...")   # symbol: dth
```

---

## Drill it

`gnclab drill m01.L3` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m01.L3`.

1. Why do flight codes prefer quaternions to Euler angles? Name one cost.
2. Your controller sometimes turns 350 deg instead of 10 deg. Why?
3. A colleague's code gives the inverse attitude of yours. What do you
   check first?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m01.L3`. It comes back at your next review.

## Go deeper (optional)

* M&C §2.7 (quaternion algebra), §2.9.3 (quaternion representation), §2.10
  (attitude errors).
* J. Solà, "Quaternion kinematics for the error-state Kalman filter",
  arXiv:1711.02508 (2017) — Section 3 compares the Hamilton and JPL
  conventions. Solà uses Hamilton: convert before you reuse his formulas.
* Sources for this lesson: `sources/m01.md`.
