# M06 · L3 — Static attitude determination

**Read:** ~10 min · **Work:** 2 h · **Grader:** `gnclab check m06.L3`

**After this lesson you can:**

1. Implement TRIAD and say when it is good enough.
2. Solve Wahba's problem with Davenport's q-method.
3. Predict attitude accuracy from the measurement geometry.

---

## Read

### The problem

You measure directions in the body: the Sun, the magnetic field, gravity,
stars. For each one you also know the direction in the reference frame
from a model or a catalogue. So you have pairs

$$ \mathbf b_i \approx A\,\mathbf r_i, \qquad i = 1, \dots, n $$

(unit vectors, $\mathbf b_i$ in B, $\mathbf r_i$ in N). Find $A = A_{BN}$.
One pair is not enough: it leaves the rotation about $\mathbf b_1$ free.
Two non-parallel pairs fix all three degrees of freedom. This is
**static** attitude determination: no dynamics, no memory, one snapshot.
It initialises filters and serves as a fallback.

### TRIAD

TRIAD builds an orthonormal triad from each pair of vectors:

$$ \mathbf t_1 = \frac{\mathbf v_1}{\|\mathbf v_1\|}, \qquad \mathbf t_2 = \frac{\mathbf v_1 \times \mathbf v_2}{\|\mathbf v_1 \times \mathbf v_2\|}, \qquad \mathbf t_3 = \mathbf t_1 \times \mathbf t_2 $$

once with the body vectors and once with the reference vectors. Stack each
triad as the columns of a matrix, $M_b$ and $M_r$. The attitude must map
each reference triad vector onto its body partner. Find $A$ from $M_b$
and $M_r$ yourself.

TRIAD trusts the first vector **completely**: $A\mathbf r_1$ is exactly
parallel to $\mathbf b_1$. The second vector only fixes the rotation about
the first. So put the more accurate sensor first. TRIAD is simple and
robust, but it is not optimal, and it cannot use a third vector.

### Wahba's problem

Grace Wahba (1965) posed the optimal version: find the rotation that
minimises

$$ L(A) = \tfrac12 \sum_i w_i\, \|\mathbf b_i - A\,\mathbf r_i\|^2 , \qquad A^TA = I,\ \det A = 1 . $$

Choose the weights $w_i = 1/\sigma_i^2$ from the sensor noise. For unit
vectors, expand the square. Minimising $L$ is the same as maximising the
**gain** $\operatorname{tr}(A B^T)$ with the attitude profile matrix

$$ B = \sum_i w_i\, \mathbf b_i \mathbf r_i^T . $$

### Davenport's q-method

Substitute $A(q)$ (quadratic in $q$) into the gain. The result is a
quadratic form:

$$ \operatorname{tr}\!\big(A(q) B^T\big) = q^T K q, \qquad K = \begin{bmatrix} B + B^T - \operatorname{tr}(B)\, I_3 & \mathbf z \\ \mathbf z^T & \operatorname{tr}(B) \end{bmatrix} $$

for the scalar-last quaternion. The vector $\mathbf z$ comes from the
antisymmetric part $B - B^T$. Its exact components and **sign depend on
the convention**. Find them yourself: build $K$, evaluate $q^TKq$ and
$\operatorname{tr}(A(q)B^T)$ for random $q$, and compare. The grader does
the same test.

Now maximise $q^TKq$ subject to $q^Tq = 1$. With a Lagrange multiplier
you get an eigenvalue problem. The optimal quaternion is the eigenvector
of $K$ for its **largest** eigenvalue. This works for any attitude and
any number of vectors. QUEST (Shuster) solves the same problem faster on
old flight computers, through the characteristic polynomial. On a modern
processor `numpy.linalg.eigh` of a 4×4 matrix is fine.

### How good is the answer?

For unit vectors with isotropic noise $\sigma_i$ (the QUEST measurement
model), the covariance of the optimal attitude error
$\delta\boldsymbol\theta$ (body axes) is

$$ P_{\theta\theta} = \Big[\sum_i \sigma_i^{-2}\,\big(I - \mathbf b_i\mathbf b_i^T\big)\Big]^{-1} . $$

Each term is a projection onto the plane perpendicular to $\mathbf b_i$: a
vector carries no information about a rotation about itself. Two vectors
far apart give a small, nearly round covariance. Two vectors close
together give a large error about their common direction. Geometry matters
as much as sensor quality.

### A trap when you compare with scipy

`scipy.spatial.transform.Rotation.align_vectors(a, b, weights)` solves
Wahba's problem too. It returns the **active** rotation $R$ with
$\mathbf a_i \approx R\,\mathbf b_i$. With $\mathbf a$ = body vectors and
$\mathbf b$ = reference vectors, `R.as_matrix()` is your $A_{BN}$ itself.
But `R.as_quat()` is not your $q$: scipy's quaternion describes the active
rotation, so it is the **conjugate** of the M&C quaternion of $A_{BN}$.
Compare matrices, not quaternions, unless you convert.

---

## See it

How does the angle between two measured directions change the attitude
accuracy? Move the sliders (this uses scipy, not your code):

```python
%matplotlib inline
from gnclab.viz_m06 import wahba_geometry
wahba_geometry()
```

---

## Do it

Implement the **Lesson 3** functions: `triad`, `davenport_K`, `q_method`,
`attitude_covariance`.

```python
from gnclab import check
check("m06.L3")
```

---

## Derive it (paper first)

**D5.** Two perpendicular unit vectors with noise `s1` and `s2`. Give the
variance of the attitude error about the axis perpendicular to both.

```python
from gnclab import derive
derive("m06.D5", "...")   # symbols: s1, s2
```

---

## Drill it

`gnclab drill m06.L3` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Which vector do you put first in TRIAD, and why?
2. Why is the q-method answer the eigenvector of the **largest**
   eigenvalue, and what does the smallest one give?
3. A sun sensor and a magnetometer are 10 deg apart. Which attitude axis is
   poorly known?

## Go deeper (optional)

* M&C, the chapter on static attitude determination methods (TRIAD, q-method,
  QUEST, SVD and FOAM, covariance).
* M. D. Shuster and S. D. Oh, "Three-Axis Attitude Determination from
  Vector Observations", *J. Guidance and Control*, 1981 — TRIAD and QUEST.
* G. Wahba, "A Least Squares Estimate of Satellite Attitude", *SIAM
  Review*, 1965 — the one-page problem statement.
