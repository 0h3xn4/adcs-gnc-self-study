# M02 · L1 — Inertia: composite bodies and principal axes

**Read:** ~10 min · **Work:** 60–90 min · **Grader:** `gnclab check m02.L1`

**After this lesson you can:**

1. Build the inertia of a spacecraft from parts with the parallel-axis theorem.
2. Transform an inertia matrix between frames: $I_B = A_{BN}\, I_N\, A_{BN}^T$.
3. Find principal moments and a right-handed principal frame, and test validity.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m02.L1")   # recall first: the answer and the reason come after
```

### Why inertia comes first

Module 1 was kinematics: how attitude follows from $\boldsymbol\omega$.
Module 2 is dynamics: how $\boldsymbol\omega$ follows from torque. The link
is the angular momentum about the centre of mass (CM),

$$ \mathbf H = I\,\boldsymbol\omega . $$

$I$ is a symmetric $3\times3$ matrix in kg m² (M&C §3.3.2, Eq. 3.66).
Euler's equations, the kinetic energy and the gravity-gradient torque all
contain it (M&C Eqs. 3.75, 3.81, 3.155). A wrong inertia gives a wrong
result in each of them, so we start here.

### Definition

For mass elements $dm$ at position $\boldsymbol\rho$ from a reference
point, usually the CM (M&C Eq. 3.64 gives the same definition as a sum
over point masses):

$$ I = \int \left(\|\boldsymbol\rho\|^2\, I_{3} - \boldsymbol\rho\boldsymbol\rho^T\right) dm $$

The diagonal elements are the **moments of inertia**, for example
$I_{11} = \int (\rho_2^2 + \rho_3^2)\,dm$. The off-diagonal elements carry
a minus sign: $I_{12} = -\int \rho_1\rho_2\,dm$ (M&C Eq. 3.69). Authors
differ on what they call the *products of inertia*: some use the
off-diagonal elements, others their negatives (M&C p. 82). So always check
which sign convention a data source uses.

$I$ depends on two choices: the **reference point** and the **frame** of
its components. Write both down, every time.

### Parallel-axis theorem

Let $I_{cm}$ be the inertia about the CM. The inertia about another point
O, with the CM at position $\mathbf r$ from O (same axes), is

$$ I_O = I_{cm} + m\left(\|\mathbf r\|^2 I_3 - \mathbf r\mathbf r^T\right) $$

(M&C Eq. 3.67).

Prove it yourself: write $\boldsymbol\rho_O = \mathbf r + \boldsymbol\rho$
and use $\int \boldsymbol\rho\, dm = 0$. Note the matrix form. It also
shifts the products of inertia, not only the diagonal. The diagonal of the
shift term is $m(\|\mathbf r\|^2 - r_k^2) \ge 0$, so the shift never
**reduces** a moment: for each axis direction, the axis through the CM
gives the smallest moment.

### Composite bodies

A spacecraft is a bus, panels, tanks and instruments. To combine parts:

1. Total mass $m = \sum m_k$ and CM $\mathbf r_{cm} = \sum m_k \mathbf r_k / m$.
2. Shift each part's own $I_k$ to the **composite** CM with the
   parallel-axis theorem (offset $\mathbf r_k - \mathbf r_{cm}$), then add
   (M&C Eqs. 3.54 and 3.68; M&C p. 81 notes that this is how inertias are
   computed in practice).

All $I_k$ must be in the **same** axes before you add them. A part that is
mounted at an angle needs a frame change first.

```python
from gnclab import try_it
try_it("m02.parallel-axis")   # quick check: the answer and the reason come after
```

### Change of frame

The same body, the same point, but components in another frame. With
$\mathbf H_B = A_{BN}\mathbf H_N$ and $\boldsymbol\omega_B = A_{BN}\boldsymbol\omega_N$,
the relation $\mathbf H = I\boldsymbol\omega$ in both frames gives

$$ I_B = A_{BN}\, I_N\, A_{BN}^T $$

(M&C Eq. 3.66 and p. 80, footnote 5: the inertia is a second-rank tensor
and transforms by Eq. 2.52). The trace (sum of the moments) does not change
(cyclic trace identity, M&C Eq. 2.11c), and the eigenvalues do not change
either: if $I_N\mathbf e = J\mathbf e$, then $I_B (A_{BN}\mathbf e) = J\,(A_{BN}\mathbf e)$.
The eigenvalues are the principal moments (M&C Eq. 3.70). That is a good test.

```python
from gnclab import try_it
try_it("m02.inertia-rotation")   # quick check: the answer and the reason come after
```

### Principal axes

$I$ is real and symmetric. So it has three real eigenvalues and three
orthogonal eigenvectors (M&C Eq. 3.70). In the eigenvector frame P, $I$ is
diagonal (M&C Eq. 3.71, where $A_{BP} = A_{PB}^T$ has the axes as columns):

$$ A_{PB}\, I_B\, A_{PB}^T = \operatorname{diag}(I_1, I_2, I_3). $$

The $I_i$ are the **principal moments**. Row $i$ of $A_{PB}$ is principal
axis $i$ in B components. This course orders them **ascending**:
$I_1 \le I_2 \le I_3$ (minor, intermediate, major). Lesson 2 shows why this
order matters: it decides spin stability.

Two traps:

* An eigenvector is fixed only up to a scale factor, so also up to its
  sign (M&C p. 40). `np.linalg.eigh` returns the eigenvectors as
  **columns**, and their frame can be left-handed (try it). You must make P
  a right-handed frame: $\det A_{PB} = +1$ (a proper orthogonal matrix,
  M&C §2.4, p. 28). Find a fix that keeps all three axes as eigenvectors.
* With two equal moments (an axisymmetric body) the axes in that plane are
  not unique. Any orthonormal pair is correct (M&C p. 87). With *almost*
  equal moments the axes are sensitive: the bound on how far an
  eigenvector can turn after a small change of $I$ is inversely
  proportional to the gap between the eigenvalues (Davis–Kahan theorem;
  Yu, Wang & Samworth 2014, Theorem 2).

### Which matrices are possible?

Not every symmetric matrix is an inertia matrix. In principal axes,
$I_1 + I_2 - I_3 = 2\int \rho_3^2\,dm \ge 0$ (from M&C Eq. 3.72). So each
principal moment is at most the sum of the other two: the **triangle
inequality** (M&C Eq. 3.73). Equality means all mass lies in one plane (a
flat plate). The principal moments are positive unless all mass lies on
one straight line: the idealised thin rod has one moment equal to zero
(M&C p. 82). Find out yourself why the test must use the **principal**
moments, and not the diagonal of an arbitrary frame.

```python
from gnclab import try_it
try_it("m02.principal-axes")   # quick check: the answer and the reason come after
```

---

## See it

Move the sliders. A box carries a solar panel on a boom. Watch the CM, the
principal moments and the principal axes. When do two moments cross? What
happens to the axes there?

```python
%matplotlib inline
from gnclab.viz_m02 import inertia_explorer
inertia_explorer()
```

---

## Do it

Open `workspace/m02_dynamics.py`. Implement the **Lesson 1** functions:
`inertia_box`, `parallel_axis`, `composite_inertia`, `rotate_inertia`,
`principal_axes`, `is_valid_inertia`. Use only numpy (`np.linalg.eigh` is
allowed). Then grade:

```python
from gnclab import check
check("m02.L1")
```

The grader builds each body as a cloud of point masses and sums the
definition directly. It never uses the parallel-axis theorem.

---

## Derive it (paper first)

**D1.** A homogeneous solid cylinder (mass $m$, radius $r$, length $L$).
Give its moment of inertia about a transverse axis through the centre of
one end face. Start from the CM values, then shift.

```python
from gnclab import derive
derive("m02.D1", "...")   # your expression in m, r, L
```

**D2.** $I$ has the 1-2 block $\begin{bmatrix}a & c\\ c & b\end{bmatrix}$.
Give the larger principal moment of this block.

```python
derive("m02.D2", "...")   # your expression in a, b, c
```

---

## Drill it

In a terminal: `gnclab drill m02.L1` (about 10 min, pen and calculator).

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m02.L1`.

1. Why does the parallel-axis shift always increase the moments?
2. You add two inertia matrices from two CAD files. What must you check first?
3. Your eigen-solver gives $\det = -1$. What do you do, and why is the result still correct?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m02.L1`. It comes back at your next review.

## Go deeper (optional)

* Markley & Crassidis, §3.3.1–3.3.2 (angular momentum, inertia, parallel-axis theorem).
* Schaub & Junkins, "Analytical Mechanics of Space Systems", chapter on rigid-body kinetics.

Full references for the citations in this lesson: `sources/m02.md`.
