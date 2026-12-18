# M05 · L1 — Random vectors and least squares

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m05.L1`

**After this lesson you can:**

1. Propagate a mean and a covariance through a linear map and draw correlated
   Gaussian samples with a Cholesky factor.
2. Solve weighted least squares with QR and compute its covariance $(H^TWH)^{-1}$.
3. Explain why the normal equations lose accuracy.

---

## Read

### Why estimation

Measurements are never perfect: each one is the true value plus an
error that you never know exactly (M&C §12.3.1, p. 451). An estimator
combines measurements with a model and gives the best guess **and** how
good the guess is, as an error covariance (M&C p. 450). This module
builds the linear tools. Module 6 extends them to nonlinear
models and attitude (EKF, MEKF).

### Mean and covariance

A random vector $\mathbf x\in\mathbb R^n$ has the mean
$\mathbf m = E[\mathbf x]$ and the covariance

$$ P = E\big[(\mathbf x-\mathbf m)(\mathbf x-\mathbf m)^T\big]. $$

$P$ is symmetric and positive semi-definite. The diagonal holds the
variances $\sigma_i^2$. An off-diagonal term is $P_{ij} =
\rho_{ij}\sigma_i\sigma_j$, with the correlation coefficient
$-1\le\rho_{ij}\le 1$ (NFBP App. A, p. 105; §2.1.1).

In this course the estimation error is $\mathbf e = \mathbf x_{true} -
\hat{\mathbf x}$, and "the covariance of the estimate" means $E[\mathbf
e\mathbf e^T]$.

From $N$ samples $\mathbf x_1,\dots,\mathbf x_N$ you estimate

$$ \bar{\mathbf x} = \frac1N\sum_i \mathbf x_i, \qquad \hat P = \frac{1}{N-1}\sum_i (\mathbf x_i-\bar{\mathbf x})(\mathbf x_i-\bar{\mathbf x})^T . $$

The factor $N-1$ makes $\hat P$ unbiased: the sample mean uses up one
degree of freedom. With $1/N$ the estimate is biased and too small on
average, by the factor $(N-1)/N$ (Reichel 2025, §3, scalar case; the
matrix case follows element by element).

### Linear maps

Let $\mathbf y = A\mathbf x + \mathbf b$ with a constant matrix $A$
($p\times n$) and a constant vector $\mathbf b$. Insert this into the
definitions above. Two rules follow, and you will use them in every
lesson of this module:

$$ \mathbf m_y = A\mathbf m + \mathbf b, \qquad P_y = A\,P\,A^T . $$

These rules use only the linearity of the expectation, so they hold for
any distribution (M&C uses the covariance rule in Example 12.4, p. 460,
and Eq. 12.131). A Gaussian keeps its form under such a map (NFBP builds
Gaussian samples this way, App. A, Eq. A.6), and mean and covariance
describe a Gaussian fully (NFBP App. A, p. 105).

```python
from gnclab import try_it
try_it("m05.covariance")   # quick check: the answer and the reason come after
```

### Sampling a Gaussian

Monte Carlo tests need samples of $N(\mathbf m, P)$. A generator gives
you independent standard normals $\mathbf z\sim N(0, I)$. Factor $P$ with
the **Cholesky decomposition** $P = LL^T$, where $L$ is lower triangular
(NFBP App. A, Eq. A.4; M&C §12.3.6, p. 462). Then use the linear-map rule to find which
affine function of $\mathbf z$ has mean $\mathbf m$ and covariance $P$.
Watch the shapes: numpy stores samples as rows.

Cholesky needs $P$ to be positive definite. A covariance that is only
semi-definite (a perfectly known direction) needs an eigen-decomposition
instead (NFBP App. A, Eqs. A.7–A.8; M&C Example 12.4) or a $UDU^T$ factor
(NFBP §7.2).

```python
from gnclab import try_it
try_it("m05.cholesky")   # quick check: the answer and the reason come after
```

### Least squares

The measurement model is linear:

$$ \mathbf y = H\mathbf x + \mathbf v, \qquad E[\mathbf v] = 0,\; E[\mathbf v\mathbf v^T] = R , $$

with $H$ of size $m\times n$, $m\ge n$, and full column rank (M&C
§12.3.2). **Weighted least squares** (WLS) minimises

$$ J(\mathbf x) = (\mathbf y - H\mathbf x)^T\,W\,(\mathbf y - H\mathbf x). $$

Set the gradient to zero (M&C §12.3.2 does this for
$W = R^{-1}$). You get the **normal equations**

$$ H^TWH\,\hat{\mathbf x} = H^TW\mathbf y . $$

For any weight $W$, $\hat{\mathbf x}$ is unbiased, because
$E[\mathbf v] = 0$ (M&C Eq. 12.83 shows this for $W = R^{-1}$; the same
step works for any $W$). The usual choice is $W = R^{-1}$: accurate
measurements get large weights. With that choice, the covariance of
$\hat{\mathbf x}$ is

$$ P = E[\mathbf e\mathbf e^T] = (H^TR^{-1}H)^{-1} $$

(M&C Eq. 12.102). For Gaussian noise this covariance equals the
Cramér–Rao lower bound, so no unbiased estimator does better: the
estimator is efficient (M&C §12.3.4, Eqs. 12.98–12.102).

$H^TR^{-1}H$ is the **Fisher information matrix** (M&C Eq. 12.100).
Information from new, independent measurements adds (M&C Eq. 12.86).
This fact is the bridge to the Kalman filter in Lesson 2.

**Whitening.** Factor $W = L_wL_w^T$. Then
$J = \|L_w^T(\mathbf y - H\mathbf x)\|^2$: a weighted problem is an
ordinary least-squares problem in the scaled quantities $L_w^TH$ and
$L_w^T\mathbf y$. With $W = R^{-1}$, the scaled noise has covariance $I$.
NFBP App. A (p. 106) uses a Cholesky factor of $R$ in the same way, to
turn correlated measurements into uncorrelated ones.

```python
from gnclab import try_it
try_it("m05.wls")   # quick check: the answer and the reason come after
```

### Normal equations versus QR

The normal equations are short to write but numerically poor. The
2-norm condition number obeys

$$ \operatorname{cond}(H^TH) = \operatorname{cond}(H)^2 . $$

So in IEEE double precision the normal equations are numerically
singular once $\operatorname{cond}(H)\ge 10^7$. The preferred direct
methods are QR and the SVD (Ipsen 2025, §1, arXiv:2507.18466).

The **QR decomposition** avoids the square. Write the (whitened) $H$ as
$H = Q_1R_1$, with $Q_1$ ($m\times n$) having orthonormal columns and
$R_1$ ($n\times n$) upper triangular. `np.linalg.qr` gives exactly this
"thin" form. Two tasks for you:

* Put $H = Q_1R_1$ into the normal equations and simplify. You get a
  triangular system that never forms $H^TH$.
* Find $P$ from $R_1$ alone, again without forming $H^TH$.

The grader fits a degree-10 polynomial with $\operatorname{cond}(H)\approx
2\times10^7$ and exact data. It tests that you keep the digits.

Poor **scaling** of the states (one in metres, another in kilometres
per second) widens the range of the numbers. NFBP §7.1 (p. 64) lists
scaling the variables as one precaution; M&C §12.3.6 (p. 462) notes that
the batch matrix becomes ill-conditioned when observability is low.
Scale the states first; then choose the solver.

```python
from gnclab import try_it
try_it("m05.conditioning")   # quick check: the answer and the reason come after
```

---

## See it

Correlated samples from a Cholesky factor. Move $\rho$ to $\pm0.99$ and
watch the ellipse collapse onto a line. What fraction of samples should
lie inside the 2-sigma ellipse in 2-D? (It is not 95 %.) Predict it
first, then tick the box under the sliders to count the samples.

```python
%matplotlib inline
from gnclab.viz_m05 import sampling_explorer
sampling_explorer()
```

Normal equations versus an orthogonal solver for polynomial fits:

```python
from gnclab.viz_m05 import conditioning_demo
conditioning_demo()
```

---

## Do it

Implement the **Lesson 1** functions in `workspace/m05_estimation.py`:
`sample_mean_cov`, `transform_gaussian`, `gaussian_samples`, `wls`.

```python
from gnclab import check
check("m05.L1")
```

Tip: write `wls` with the normal equations first and run the grader.
Read which check fails. Then rewrite it with QR.

---

## Derive it (paper first)

**D1.** $x_1, x_2$ have standard deviations $s_1, s_2$ and correlation
coefficient $\rho$. Give $\operatorname{var}(a x_1 + b x_2)$.

**D2.** Two independent measurements $y_1, y_2$ of the same scalar, with
variances $r_1, r_2$. Give the WLS estimate.

```python
from gnclab import derive
derive("m05.D1", "...")   # symbols: a, b, s1, s2, rho
derive("m05.D2", "...")   # symbols: y1, y2, r1, r2
```

---

## Drill it

`gnclab drill m05.L1` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m05.L1`.

1. Why does the sample covariance divide by $N-1$?
2. You fuse a GNSS position ($\sigma$ = 5 m) with a radar position
   ($\sigma$ = 1 m). Which one dominates, and what is the fused $\sigma$?
3. A colleague solves an orbit-fit problem with `inv(H.T @ H)`. What can
   go wrong, and how do you show it?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m05.L1`. It comes back at your next review.

## Go deeper (optional)

* M&C §12.3.1–12.3.4 (batch and sequential least squares, maximum
  likelihood, Cramér–Rao bound).
* NFBP = J. R. Carpenter, C. N. D'Souza (eds.), "Navigation Filter Best
  Practices", NASA/TP-2018-219822, App. A (random variables, sampling).
* I. C. F. Ipsen, "Solution of Least Squares Problems with Randomized
  Preconditioned Normal Equations", arXiv:2507.18466, §1 (normal
  equations versus QR).
