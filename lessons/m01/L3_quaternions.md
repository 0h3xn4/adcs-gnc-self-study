# M01 · L3 — Quaternions

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m01.L3`

**After this lesson you can:**

1. Build $q$ from axis and angle, and $A(q)$ from $q$.
2. Use the M&C product convention and know how it differs from Hamilton.
3. Compute an attitude error that is correct for $q$ and $-q$.

---

## Read

### Definition

Take the principal axis $\mathbf e$ and angle $\varphi$ from Lesson 1. The
attitude quaternion is

$$ q = \begin{bmatrix}\mathbf q_v\\ q_4\end{bmatrix} = \begin{bmatrix}\mathbf e\sin(\varphi/2)\\ \cos(\varphi/2)\end{bmatrix}, \qquad \|q\| = 1 . $$

Four numbers, one constraint, three degrees of freedom. We store the scalar
**last** (M&C). Many libraries store it first. Always check.

### Attitude matrix

Substitute the half-angle identities into the axis–angle formula of
Lesson 1. The result is quadratic in $q$ and has **no trigonometric
functions**:

$$ A(q) = \left(q_4^2 - \|\mathbf q_v\|^2\right) I \;-\; 2q_4\,[\mathbf q_v\times] \;+\; 2\,\mathbf q_v\mathbf q_v^T $$

Because $A$ is quadratic, $A(-q) = A(q)$. Every attitude has **two**
quaternions (the *double cover*). A rotation by $\varphi$ and by
$\varphi + 360°$ give opposite quaternions. This matters for control: an
error quaternion with $q_4 < 0$ describes the long way round.

### From a DCM back to a quaternion

The trace gives $4q_4^2 - 1$. Each diagonal element gives one more
$q_i^2$. The off-diagonal sums and differences give the products $q_iq_j$.
So you can compute all four squares, then **divide by the largest one**.
Dividing by $q_4$ only fails at 180 deg, where $q_4 = 0$. This idea is
*Shepperd's method*. The grader tests the 180 deg case.

### The product and its convention

Composition of rotations becomes a quaternion product. This course uses the
M&C (Shuster) convention, defined by one requirement:

$$ A(q\otimes p) = A(q)\,A(p) $$

so $q_{CN} = q_{CB}\otimes q_{BN}$, the same order as the DCM chain.

The **Hamilton** product is

$$ q\otimes_H p = \begin{bmatrix} q_4\mathbf p_v + p_4\mathbf q_v + \mathbf q_v\times\mathbf p_v\\ q_4p_4 - \mathbf q_v\cdot\mathbf p_v\end{bmatrix} $$

The two conventions differ in exactly one place. **Find it yourself**:
take two 90 deg rotations about different axes, compute $A(q)A(p)$ with
your `quat_to_dcm`, and see which product reproduces it. (Hamilton with
passive matrices composes in reverse order: $A(q\otimes_H p) = A(p)A(q)$.)

This is the most common source of attitude bugs between teams. ROS,
Eigen and most graphics code use Hamilton. M&C, many NASA/JPL flight codes
and Basilisk-style passive DCMs fit the Shuster product. Neither is wrong.
Mixing them is.

The inverse of a unit quaternion is its conjugate: flip the sign of
$\mathbf q_v$.

### Attitude error

The error between an estimate (or actual) $q$ and a reference $q_{ref}$ is

$$ \delta q = q\otimes q_{ref}^{-1}, \qquad A(\delta q) = A(q)\,A(q_{ref})^T . $$

For small errors, $\delta q \approx [\,\delta\boldsymbol\theta/2;\;1\,]$:
twice the vector part is the small rotation vector. Attitude controllers
and the MEKF (Module 6) use exactly this.

The error **angle** is $2\arccos|\delta q_4|$ in theory. In code, use
`2 * atan2(norm(dq_v), abs(dq4))`. The absolute value handles the double
cover. `atan2` keeps full precision for tiny angles.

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

1. Why do flight codes prefer quaternions to Euler angles? Name one cost.
2. Your controller sometimes turns 350 deg instead of 10 deg. Why?
3. A colleague's code gives the inverse attitude of yours. What do you
   check first?

## Go deeper (optional)

* M&C, Chapter 2 (quaternions, attitude error).
* J. Solà, "Quaternion kinematics for the error-state Kalman filter",
  arXiv:1711.02508 — Section 3 compares Hamilton and JPL conventions in
  detail.
