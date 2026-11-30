# M05 · L1 — Random vectors and least squares

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m05.L1`

**After this lesson you can:**

1. Propagate a mean and a covariance through a linear map.
2. Draw correlated Gaussian samples with a Cholesky factor.
3. Solve weighted least squares with QR and give its covariance $(H^TWH)^{-1}$.
4. Explain why the normal equations lose accuracy.

---

## Read

### Why estimation

Every GNC system works with uncertain numbers. A star tracker, a GNSS
receiver and a radar give noisy measurements. The estimator combines them
with a model and gives the best guess **and** how good the guess is. This
module builds the linear tools. Module 6 extends them to nonlinear
models and attitude (EKF, MEKF).

### Mean and covariance

A random vector $\mathbf x\in\mathbb R^n$ has the mean
$\mathbf m = E[\mathbf x]$ and the covariance

$$ P = E\big[(\mathbf x-\mathbf m)(\mathbf x-\mathbf m)^T\big]. $$

$P$ is symmetric and positive semi-definite. The diagonal holds the
variances $\sigma_i^2$. The off-diagonal terms give the correlation
coefficients $\rho_{ij} = P_{ij}/\sqrt{P_{ii}P_{jj}}$, with
$|\rho_{ij}|\le 1$.

In this course the estimation error is $\mathbf e = \mathbf x_{true} -
\hat{\mathbf x}$, and "the covariance of the estimate" means $E[\mathbf
e\mathbf e^T]$.

From $N$ samples $\mathbf x_1,\dots,\mathbf x_N$ you estimate

$$ \bar{\mathbf x} = \frac1N\sum_i \mathbf x_i, \qquad \hat P = \frac{1}{N-1}\sum_i (\mathbf x_i-\bar{\mathbf x})(\mathbf x_i-\bar{\mathbf x})^T . $$

The factor $N-1$ makes $\hat P$ unbiased: the sample mean uses up one
degree of freedom. With $1/N$ you get the maximum-likelihood estimate,
which is too small on average.

### Linear maps

Let $\mathbf y = A\mathbf x + \mathbf b$ with a constant matrix $A$
($p\times n$) and a constant vector $\mathbf b$. Insert this into the
definitions above. Two rules follow, and you will use them in every
lesson of this module:

$$ \mathbf m_y = A\mathbf m + \mathbf b, \qquad P_y = A\,P\,A^T . $$

These rules hold for any distribution. If $\mathbf x$ is Gaussian, then
$\mathbf y$ is Gaussian too, so mean and covariance describe it fully.

### Sampling a Gaussian

Monte Carlo tests need samples of $N(\mathbf m, P)$. A generator gives
you independent standard normals $\mathbf z\sim N(0, I)$. Factor $P$ with
the **Cholesky decomposition** $P = LL^T$, where $L$ is lower triangular
with a positive diagonal. Then use the linear-map rule to find which
affine function of $\mathbf z$ has mean $\mathbf m$ and covariance $P$.
Watch the shapes: numpy stores samples as rows.

Cholesky needs $P$ to be positive definite. A covariance that is only
semi-definite (a perfectly known direction) needs an eigen-decomposition
or an $LDL^T$ factor instead.

### Least squares

The measurement model is linear:

$$ \mathbf y = H\mathbf x + \mathbf v, \qquad E[\mathbf v] = 0,\; E[\mathbf v\mathbf v^T] = R , $$

with $H$ of size $m\times n$, $m\ge n$, and full column rank. **Weighted
least squares** (WLS) minimises

$$ J(\mathbf x) = (\mathbf y - H\mathbf x)^T\,W\,(\mathbf y - H\mathbf x). $$

Set the gradient to zero. You get the **normal equations**

$$ H^TWH\,\hat{\mathbf x} = H^TW\mathbf y . $$

The best choice is $W = R^{-1}$: accurate measurements get large weights.
With that choice, $\hat{\mathbf x}$ is the minimum-variance linear
unbiased estimate (the Gauss–Markov theorem), and

$$ P = E[\mathbf e\mathbf e^T] = (H^TR^{-1}H)^{-1}. $$

$H^TR^{-1}H$ is the **information matrix**. Information from independent
measurements adds. This fact is the bridge to the Kalman filter in
Lesson 2.

**Whitening.** Factor $W = L_wL_w^T$. Then
$J = \|L_w^T(\mathbf y - H\mathbf x)\|^2$: a weighted problem is an
ordinary least-squares problem in the scaled quantities $L_w^TH$ and
$L_w^T\mathbf y$. With $W = R^{-1}$, the scaled noise has covariance $I$.

### Normal equations versus QR

The normal equations are short to write but numerically poor. The
2-norm condition number obeys

$$ \operatorname{cond}(H^TH) = \operatorname{cond}(H)^2 . $$

A solver loses about $\log_{10}\operatorname{cond}$ decimal digits. With
$\operatorname{cond}(H) = 10^7$, an orthogonal method keeps about 9 of
the 16 digits. The normal equations keep about 2.

The **QR decomposition** avoids the square. Write the (whitened) $H$ as
$H = Q_1R_1$, with $Q_1$ ($m\times n$) having orthonormal columns and
$R_1$ ($n\times n$) upper triangular. `np.linalg.qr` gives exactly this
"thin" form. Two tasks for you:

* Put $H = Q_1R_1$ into the normal equations and simplify. You get a
  triangular system that never forms $H^TH$.
* Find $P$ from $R_1$ alone, again without forming $H^TH$.

The grader fits a degree-10 polynomial with $\operatorname{cond}(H)\approx
2\times10^7$ and exact data. It tests that you keep the digits.

Ill conditioning in practice often comes from **scaling**: one state in
metres, another in kilometres per second. Scale the states first; then
choose the solver.

---

## See it

Correlated samples from a Cholesky factor. Move $\rho$ to $\pm0.99$ and
watch the ellipse collapse onto a line. What fraction of samples should
lie inside the 2-sigma ellipse in 2-D? (It is not 95 %.)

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

1. Why does the sample covariance divide by $N-1$?
2. You fuse a GNSS position ($\sigma$ = 5 m) with a radar position
   ($\sigma$ = 1 m). Which one dominates, and what is the fused $\sigma$?
3. A colleague solves an orbit-fit problem with `inv(H.T @ H)`. What can
   go wrong, and how do you show it?

## Go deeper (optional)

* Crassidis & Junkins, "Optimal Estimation of Dynamic Systems",
  Chapters 1–2 (least squares, probability concepts).
* Simon, "Optimal State Estimation", Chapters 2–3.
* Golub & Van Loan, "Matrix Computations", the chapter on least squares
  (QR, conditioning).
