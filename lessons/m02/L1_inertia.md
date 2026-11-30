# M02 · L1 — Inertia: composite bodies and principal axes

**Read:** ~10 min · **Work:** 60–90 min · **Grader:** `gnclab check m02.L1`

**After this lesson you can:**

1. Build the inertia of a spacecraft from parts with the parallel-axis theorem.
2. Transform an inertia matrix between frames: $I_B = A_{BN}\, I_N\, A_{BN}^T$.
3. Find principal moments and a right-handed principal frame, and test validity.

---

## Read

### Why inertia comes first

Module 1 was kinematics: how attitude follows from $\boldsymbol\omega$.
Module 2 is dynamics: how $\boldsymbol\omega$ follows from torque. The link
is the angular momentum about the centre of mass (CM),

$$ \mathbf H = I\,\boldsymbol\omega . $$

$I$ is a symmetric $3\times3$ matrix in kg m². Every attitude simulator,
controller gain and disturbance budget uses it. A wrong inertia gives a
wrong answer everywhere downstream, so we start here.

### Definition

For mass elements $dm$ at position $\boldsymbol\rho$ from a reference
point (usually the CM):

$$ I = \int \left(\|\boldsymbol\rho\|^2\, I_{3} - \boldsymbol\rho\boldsymbol\rho^T\right) dm $$

The diagonal elements are the **moments of inertia**, for example
$I_{11} = \int (\rho_2^2 + \rho_3^2)\,dm$. The off-diagonal elements are
**minus** the *products of inertia*: $I_{12} = -\int \rho_1\rho_2\,dm$.
Some CAD tools print the products without the minus sign. Always check
which convention a data sheet uses.

$I$ depends on two choices: the **reference point** and the **frame** of
its components. Write both down, every time.

### Parallel-axis theorem

Let $I_{cm}$ be the inertia about the CM. The inertia about another point
O, with the CM at position $\mathbf r$ from O (same axes), is

$$ I_O = I_{cm} + m\left(\|\mathbf r\|^2 I_3 - \mathbf r\mathbf r^T\right). $$

Prove it yourself: write $\boldsymbol\rho_O = \mathbf r + \boldsymbol\rho$
and use $\int \boldsymbol\rho\, dm = 0$. Note the matrix form. It also
shifts the products of inertia, not only the diagonal. The shift always
**adds** to the moments: the CM gives the smallest moments for each axis
direction.

### Composite bodies

A spacecraft is a bus, panels, tanks and instruments. To combine parts:

1. Total mass $m = \sum m_k$ and CM $\mathbf r_{cm} = \sum m_k \mathbf r_k / m$.
2. Shift each part's own $I_k$ to the **composite** CM with the
   parallel-axis theorem (offset $\mathbf r_k - \mathbf r_{cm}$), then add.

All $I_k$ must be in the **same** axes before you add them. A part that is
mounted at an angle needs a frame change first.

### Change of frame

The same body, the same point, but components in another frame. With
$\mathbf H_B = A_{BN}\mathbf H_N$ and $\boldsymbol\omega_B = A_{BN}\boldsymbol\omega_N$,
the relation $\mathbf H = I\boldsymbol\omega$ in both frames gives

$$ I_B = A_{BN}\, I_N\, A_{BN}^T . $$

The trace (sum of the moments) and the eigenvalues do not change. That is a
good test.

### Principal axes

$I$ is real and symmetric. So it has three real eigenvalues and an
orthonormal set of eigenvectors. In the eigenvector frame P, $I$ is
diagonal:

$$ A_{PB}\, I_B\, A_{PB}^T = \operatorname{diag}(I_1, I_2, I_3). $$

The $I_i$ are the **principal moments**. Row $i$ of $A_{PB}$ is principal
axis $i$ in B components. This course orders them **ascending**:
$I_1 \le I_2 \le I_3$ (minor, intermediate, major). Lesson 2 shows why this
order matters: it decides spin stability.

Two traps:

* An eigen-solver returns **columns**, and it does not care about
  handedness. You must make P a right-handed frame: $\det A_{PB} = +1$.
  Find a fix that keeps all three axes as eigenvectors.
* With two equal moments (an axisymmetric body) the axes in that plane are
  not unique. Any orthonormal pair is correct. CAD values with *almost*
  equal moments give axes that jump between design versions.

### Which matrices are possible?

Not every symmetric matrix is an inertia matrix. In principal axes,
$I_1 + I_2 - I_3 = 2\int \rho_3^2\,dm \ge 0$. So each principal moment is at
most the sum of the other two: the **triangle inequality**. Equality means
all mass lies in one plane (a flat plate). A thin rod has one moment equal
to zero. Find out yourself why the test must use the **principal**
moments, and not the diagonal of an arbitrary frame.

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

1. Why does the parallel-axis shift always increase the moments?
2. You add two inertia matrices from two CAD files. What must you check first?
3. Your eigen-solver gives $\det = -1$. What do you do, and why is the result still correct?

## Go deeper (optional)

* Markley & Crassidis, Chapter 3 (attitude dynamics: angular momentum and inertia).
* Schaub & Junkins, "Analytical Mechanics of Space Systems", chapter on rigid-body kinetics.
