# M06 · L5 — Unscented Kalman filter

**Read:** ~10 min · **Work:** 2 h · **Grader:** `gnclab check m06.L5`

**After this lesson you can:**

1. Build scaled sigma points and their weights.
2. State when the unscented transform is exact.
3. Run a UKF on the L1 example and compare it with the EKF.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m06.L5")   # recall first: the answer and the reason come after
```

### Approximate the distribution, not the function

The EKF replaces $h$ by a straight line. Julier and Uhlmann turned the idea
around: it should be easier to approximate a Gaussian distribution than an
arbitrary nonlinear function (Markley et al. 2005, §VI). Keep $h$ exact,
and approximate the **distribution** of $\mathbf x$ by a few deterministic
points, the **sigma points**. Push every point through $h$, then compute
the mean and covariance of the results. This is the **unscented
transform** (UT). No Jacobians are needed, and the result has second-order
accuracy (Vedvik & Karlgaard 2024, §1).

### Scaled sigma points

For $\mathbf x \sim N(\bar{\mathbf x}, P)$ with $n$ states, choose
$\alpha$, $\beta$, $\kappa$ and set (the scaled form of Wan & van der Merwe
2000, as given by Vedvik & Karlgaard 2024, Eqs. 4 and 7)

$$ \lambda = \alpha^2(n + \kappa) - n, \qquad L L^T = (n + \lambda)\,P \quad (\text{lower Cholesky factor}) . $$

The $2n+1$ points are

$$ \mathcal X_0 = \bar{\mathbf x}, \qquad \mathcal X_i = \bar{\mathbf x} + L_{:,i}, \qquad \mathcal X_{n+i} = \bar{\mathbf x} - L_{:,i}, \qquad i = 1..n , $$

with mean weights and covariance weights

$$ W^m_0 = \frac{\lambda}{n+\lambda}, \qquad W^c_0 = \frac{\lambda}{n+\lambda} + 1 - \alpha^2 + \beta, \qquad W^m_i = W^c_i = \frac{1}{2(n+\lambda)} . $$

* $\alpha$ sets the spread. Small $\alpha$ keeps the points close to the
  mean, and then $W_0$ becomes large and negative (Vedvik & Karlgaard,
  Table 1: $\alpha = 10^{-3}$ gives $W^m_0 = 1 - 10^6$).
* $\beta$ enters only the centre covariance weight. $\beta = 2$ is the
  suggested value for a Gaussian $\mathbf x$ (Luo et al. 2010, §3.1).
  Find out why in D8.
* $\kappa$ is a secondary scaling; $\kappa = 0$ is a common setting
  (Vedvik & Karlgaard, Table 1). Negative $\lambda$ can make the covariance
  estimate non-positive definite (Vedvik & Karlgaard, §2.1).

Any matrix square root of $P$ gives valid points; the Cholesky factor is
the usual choice (Vedvik & Karlgaard, §2.1). This course fixes the lower
Cholesky factor and the order above, so the grader can compare your points
one by one.

```python
from gnclab import try_it
try_it("m06.ut-weights")   # quick check: the answer and the reason come after
```

### The transform

Push the points through: $\mathcal Y_j = h(\mathcal X_j)$. Then the
predicted mean is a $W^m$-weighted sum of the $\mathcal Y_j$. The
covariance $P_{yy}$ and the cross-covariance $P_{xy}$ are $W^c$-weighted
sums of outer products of deviations (Vedvik & Karlgaard, §2.1). Write
the three formulas yourself.
Watch which deviations enter $P_{xy}$, and its shape ($n \times m$).

Test your UT on cases with an exact answer:

* **Linear** $\mathbf y = M\mathbf x + \mathbf c$: the weighted points
  reproduce $\bar{\mathbf x}$ and $P$ exactly for any parameters (Luo et al.
  2010, §3.1, Eq. 5), so mean, $P_{yy}$ and $P_{xy}$ are exact.
* **Quadratic** $y = \mathbf x^T M\mathbf x$: the exact mean is
  $\bar{\mathbf x}^TM\bar{\mathbf x} + \operatorname{tr}(MP)$. The UT
  mean matches the Taylor series of the true mean up to the second-order
  term (Ebeigbe et al. 2021, §II), so it gets this exactly. The EKF (which
  uses $h(\bar{\mathbf x})$) misses $\operatorname{tr}(MP)$.
* The **variance** of a quadratic is exact only for some parameter
  choices. For a scalar $x$ and $y = x^2$, D8 tells you which.

```python
from gnclab import try_it
try_it("m06.ut-moments")   # quick check: the answer and the reason come after
```

### The UKF update

With additive measurement noise $R$ (Vedvik & Karlgaard, Eqs. 9–10 with
one iteration; Luo et al., Eqs. 15–16, where
$K P_{xz}^T = K S K^T$):

$$ S = P_{zz} + R, \qquad K = P_{xz}\,S^{-1}, \qquad \hat{\mathbf x}^+ = \hat{\mathbf x}^- + K(\mathbf z - \hat{\mathbf z}), \qquad P^+ = P^- - K S K^T . $$

Here $\hat{\mathbf z}$, $P_{zz}$, $P_{xz}$ come from the UT of $h$ at
$(\hat{\mathbf x}^-, P^-)$. For a linear $h$ this is exactly the Kalman
filter; the grader checks that first. For the time update with a
nonlinear $f$ you push the points through $f$ and add $Q$ (Luo et al.,
Eq. 14a). Our CV model is linear, so the KF prediction is already exact.

Angles need care again. The weighted mean of bearings near $\pm\pi$ is
wrong if you average the raw numbers. In this lesson the grader keeps the
target away from that line. In a real tracker, average angles relative to
a reference angle, and wrap each residual.

### Cost and limits

Each measurement update needs $2n+1$ evaluations of $h$ and one Cholesky factor;
a nonlinear time update needs a second set of sigma points (Vedvik & Karlgaard
2024, §2.1, Eq. 4 and p. 6).
It needs no Jacobians and can be applied to non-differentiable functions
(Markley et al. 2005, §I). It still rests on the Gaussian assumption: when
the posterior is multi-peaked, heavy-tailed or skewed, particle filters
are the next step (Markley et al. 2005, §I); Gaussian sum filters are
another (Luo et al. 2010, §1). For attitude, a plain UKF on the
quaternion does not keep the unit norm; the USQUE filter uses an
unconstrained three-component attitude error and a reset, as in the MEKF
(Markley et al. 2005, §VI). It converged from large initial errors where
an EKF did not (same section; M&C p. 263).

---

## Do it

Implement the **Lesson 5** functions: `sigma_points`,
`unscented_transform`, `ukf_update`.

```python
from gnclab import check
check("m06.L5")
```

## See it — with your own code

Same close-range tracking problem, EKF and UKF, 40 Monte Carlo runs. Your
L1 and L5 functions do the work.

```python
%matplotlib inline
import numpy as np
from gnclab.viz_m06 import plot_nees
from workspace import m06_nav as nav

rng = np.random.default_rng(5)
dt, q, n, M, s = 1.0, 0.05, 40, 40, np.zeros(2)
F, Q = nav.cv_model(dt, q)
R = np.diag([2.0 ** 2, np.radians(3.0) ** 2])
P0 = np.diag([30.0 ** 2, 30.0 ** 2, 4.0, 4.0])
h = lambda x: nav.rb_measure(x, s)
nees = {"EKF": np.zeros((M, n)), "UKF": np.zeros((M, n))}
for i in range(M):
    xt = np.array([150.0, 20.0, -2.0, 1.0])
    x0 = xt + np.sqrt(np.diag(P0)) * rng.normal(size=4)
    est = {"EKF": (x0.copy(), P0.copy()), "UKF": (x0.copy(), P0.copy())}
    for k in range(n):
        if k > 0:
            xt = F @ xt + np.linalg.cholesky(Q) @ rng.normal(size=4)
            est = {f: nav.ekf_predict(*est[f], lambda x: F @ x, F, Q) for f in est}
        z = h(xt) + np.sqrt(np.diag(R)) * rng.normal(size=2)
        x, P = est["EKF"]
        est["EKF"] = nav.ekf_update(x, P, nav.rb_innovation(z, x, s), nav.rb_jacobian(x, s), R)
        est["UKF"] = nav.ukf_update(*est["UKF"], z, h, R, 1.0, 2.0, 0.0)
        for f in est:
            e = xt - est[f][0]
            nees[f][i, k] = e @ np.linalg.solve(est[f][1], e)
for f in nees:
    plot_nees(np.arange(n) * dt, nees[f], 4, title=f)
```

Which filter is overconfident at the start, and why only at the start?

---

## Derive it (paper first)

**D8.** $x \sim N(0, s^2)$, $y = x^2$, $n = 1$. Give the UT variance of
$y$ as a function of `s`, `alpha`, `beta`, `kappa`. Compare it with the
exact value $2s^4$.

```python
from gnclab import derive
derive("m06.D8", "...")   # symbols: s, alpha, beta, kappa
```

---

## Drill it

`gnclab drill m06.L5` in a terminal. Then the module is ready for
`gnclab next`, which leads you to the project, the drone lab and the exam.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m06.L5`.

1. Why is the UT mean of $\mathbf x^TM\mathbf x$ exact, and the EKF
   prediction not?
2. What happens to the weights for very small $\alpha$? Is that a problem?
3. Give one situation where you would still choose the EKF.

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m06.L5`. It comes back at your next review.

## Go deeper (optional)

* S. Vedvik and C. D. Karlgaard, "Iterated Sigma-Point Kalman Filtering
  for Trajectory Reconstruction", NASA/TM-20240001235, 2024 (open on
  NTRS) — the scaled sigma points and weights used here.
* S. J. Julier and J. K. Uhlmann, "Unscented Filtering and Nonlinear
  Estimation", *Proc. IEEE* 92(3), 401–422, 2004, and E. A. Wan and
  R. van der Merwe, "The Unscented Kalman Filter for Nonlinear
  Estimation", IEEE AS-SPCC Symposium, 2000 (both cited by Vedvik &
  Karlgaard).
* J. L. Crassidis and F. L. Markley, "Unscented filtering for spacecraft
  attitude estimation", *J. Guid. Contr. Dynam.* 26(4), 536–542, 2003
  (M&C Ch. 6 ref. 11); summarised in Markley, Crassidis & Cheng,
  "Nonlinear Attitude Filtering Methods", AIAA GNC 2005 (NTRS
  20050212421), §VI.
* X. Luo, I. M. Moroz, I. Hoteit, "Scaled unscented transform Gaussian
  sum filter: theory and application", arXiv:1005.2665 (2010).
* D. Ebeigbe et al., "A Generalized Unscented Transformation for
  Probability Distributions", arXiv:2104.01958 — what the UT mean gets
  right and wrong.

Sources for this lesson: `sources/m06.md`.
