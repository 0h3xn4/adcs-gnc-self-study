# M06 · L3 — Static attitude determination

**Read:** ~10 min · **Work:** 2 h · **Grader:** `gnclab check m06.L3`

**After this lesson you can:**

1. Implement TRIAD and say when it is good enough.
2. Solve Wahba's problem with Davenport's q-method.
3. Predict attitude accuracy from the measurement geometry.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m06.L3")   # recall first: the answer and the reason come after
```

### The problem

You measure directions in the body: the Sun, the magnetic field, gravity,
stars. For each one you also know the direction in the reference frame
from a model or a catalogue. So you have pairs

$$ \mathbf b_i \approx A\,\mathbf r_i, \qquad i = 1, \dots, n $$

(unit vectors, $\mathbf b_i$ in B, $\mathbf r_i$ in N). Find $A = A_{BN}$.
One pair is not enough: it leaves the rotation about $\mathbf b_1$ free.
Two non-parallel pairs fix all three degrees of freedom (M&C §5.1,
p. 184). This is **static** attitude determination: no dynamics, no
memory, one snapshot. It typically needs no a priori attitude estimate (M&C Ch. 5
introduction, p. 183), so it can start a filter.

### TRIAD

TRIAD (Black 1964, M&C §5.1) builds an orthonormal triad from each pair
of vectors:

$$ \mathbf t_1 = \frac{\mathbf v_1}{\|\mathbf v_1\|}, \qquad \mathbf t_2 = \frac{\mathbf v_1 \times \mathbf v_2}{\|\mathbf v_1 \times \mathbf v_2\|}, \qquad \mathbf t_3 = \mathbf t_1 \times \mathbf t_2 $$

once with the body vectors and once with the reference vectors. Stack each
triad as the columns of a matrix, $M_b$ and $M_r$. The attitude must map
each reference triad vector onto its body partner. Find $A$ from $M_b$
and $M_r$ yourself.

TRIAD trusts the first vector **completely**: $A\mathbf r_1$ is exactly
parallel to $\mathbf b_1$. The second vector only fixes the rotation about
the first. So put the more accurate sensor first (M&C p. 185). TRIAD is
simple, but it uses exactly two vectors and gives them no weights (M&C
§5.1–5.2).

### Wahba's problem

Grace Wahba (1965) posed the weighted version for any number of vectors
(M&C §5.2, Eq. 5.7): find the rotation that minimises

$$ L(A) = \tfrac12 \sum_i w_i\, \|\mathbf b_i - A\,\mathbf r_i\|^2 , \qquad A^TA = I,\ \det A = 1 . $$

Choose the weights $w_i = 1/\sigma_i^2$ from the sensor noise (M&C
Eq. 5.112). For unit vectors, expand the square. Minimising $L$ is the
same as maximising the **gain** $\operatorname{tr}(A B^T)$ with the
attitude profile matrix (M&C Eqs. 5.9–5.11)

$$ B = \sum_i w_i\, \mathbf b_i \mathbf r_i^T . $$

### Davenport's q-method

Substitute $A(q)$ (quadratic in $q$) into the gain. The result is a
quadratic form (M&C §5.3.1, Eqs. 5.16–5.17):

$$ \operatorname{tr}\!\big(A(q) B^T\big) = q^T K q, \qquad K = \begin{bmatrix} B + B^T - \operatorname{tr}(B)\, I_3 & \mathbf z \\ \mathbf z^T & \operatorname{tr}(B) \end{bmatrix} $$

for the scalar-last quaternion. The vector $\mathbf z$ comes from the
antisymmetric part $B - B^T$. Its exact components and **sign depend on
the convention**. Find them yourself: build $K$, evaluate $q^TKq$ and
$\operatorname{tr}(A(q)B^T)$ for random $q$, and compare. The grader does
the same test.

Now maximise $q^TKq$ subject to $q^Tq = 1$. With a Lagrange multiplier
you get an eigenvalue problem. The optimal quaternion is the eigenvector
of $K$ for its **largest** eigenvalue (M&C Eq. 5.23). The solution is not
unique only if the two largest eigenvalues are equal: then the data do not
fix the attitude (M&C p. 189). QUEST (Shuster) was devised because the
computers of the time could not run the q-method often enough for MAGSAT
(1979); it solves
the characteristic equation of $K$ by Newton–Raphson iteration (M&C
§5.3.2, pp. 189–191). M&C still call Davenport's method the best choice
when a robust eigenvalue solver is available (p. 189), so
`numpy.linalg.eigh` of a 4×4 matrix is fine.

```python
from gnclab import try_it
try_it("m06.wahba")   # quick check: the answer and the reason come after
```

### How good is the answer?

Take unit vectors whose noise lies in the plane perpendicular to the true
vector, with standard deviation $\sigma_i$ per axis (the QUEST measurement
model, M&C §5.5.2, Eq. 5.107, p. 205). With weights $1/\sigma_i^2$, the
covariance of the optimal attitude error $\delta\boldsymbol\theta$ (body
axes) is (M&C Eqs. 5.113–5.114, p. 206)

$$ P_{\theta\theta} = \Big[\sum_i \sigma_i^{-2}\,\big(I - \mathbf b_i\mathbf b_i^T\big)\Big]^{-1} . $$

Isotropic noise with covariance $\sigma_i^2 I_3$ gives the same result
(M&C p. 206).

Each term is the information of one vector: a projection onto the plane
perpendicular to $\mathbf b_i$ (M&C p. 207). A vector carries no
information about a rotation about itself. M&C use the predicted vectors
$\hat A\mathbf r_i$ in place of the true ones (p. 207). Two vectors far
apart give a small, nearly round covariance. Two vectors close together
give a large error about their common direction (see the two-vector case,
M&C §5.5.3). Geometry matters as much as sensor quality.

```python
from gnclab import try_it
try_it("m06.att-accuracy")   # quick check: the answer and the reason come after
```

### A trap when you compare with scipy

`scipy.spatial.transform.Rotation.align_vectors(a, b, weights)` solves
Wahba's problem too (its docstring, scipy 1.18). It minimises
$\tfrac12\sum_i w_i\|\mathbf a_i - C\mathbf b_i\|^2$, so it returns the
rotation with $\mathbf a_i \approx C\,\mathbf b_i$. Vector length acts as
an extra weight, so pass unit vectors. With $\mathbf a$ = body vectors and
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

Type your answers, then compare with the key points: `gnclab selfcheck m06.L3`.

1. Which vector do you put first in TRIAD, and why?
2. Why is the q-method answer the eigenvector of the **largest**
   eigenvalue, and what does the smallest one give?
3. A sun sensor and a magnetometer are 10 deg apart. Which attitude axis is
   poorly known?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m06.L3`. It comes back at your next review.

## Go deeper (optional)

* M&C Ch. 5 (TRIAD, q-method, QUEST, ESOQ, SVD and FOAM, covariance).
* M. D. Shuster and S. D. Oh, "Attitude determination from vector
  observations", *J. Guid. Contr.* 4(1), 70–77, 1981 (M&C Ch. 5 ref. 35).
* G. Wahba, "A least-squares estimate of satellite attitude", *SIAM Rev.*
  7(3), 409, 1965 (M&C Ch. 5 ref. 36) — the problem statement.

Sources for this lesson: `sources/m06.md`.
