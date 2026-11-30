# M06 · L5 — Unscented Kalman filter

**Read:** ~10 min · **Work:** 2 h · **Grader:** `gnclab check m06.L5`

**After this lesson you can:**

1. Build scaled sigma points and their weights.
2. Know when the unscented transform is exact.
3. Run a UKF on the L1 example and compare it with the EKF.

---

## Read

### Approximate the distribution, not the function

The EKF replaces $h$ by a straight line. Julier and Uhlmann turned the idea
around: keep $h$ exact, and approximate the **distribution** of
$\mathbf x$ by a few deterministic points, the **sigma points**. Push every
point through $h$, then compute the mean and covariance of the results.
This is the **unscented transform** (UT). No Jacobians are needed, and the
mean is correct to second order.

### Scaled sigma points

For $\mathbf x \sim N(\bar{\mathbf x}, P)$ with $n$ states, choose
$\alpha$, $\beta$, $\kappa$ and set

$$ \lambda = \alpha^2(n + \kappa) - n, \qquad L L^T = (n + \lambda)\,P \quad (\text{lower Cholesky factor}) . $$

The $2n+1$ points are

$$ \mathcal X_0 = \bar{\mathbf x}, \qquad \mathcal X_i = \bar{\mathbf x} + L_{:,i}, \qquad \mathcal X_{n+i} = \bar{\mathbf x} - L_{:,i}, \qquad i = 1..n , $$

with mean weights and covariance weights

$$ W^m_0 = \frac{\lambda}{n+\lambda}, \qquad W^c_0 = \frac{\lambda}{n+\lambda} + 1 - \alpha^2 + \beta, \qquad W^m_i = W^c_i = \frac{1}{2(n+\lambda)} . $$

* $\alpha$ sets the spread. Small $\alpha$ keeps the points close to the
  mean (then $W_0$ becomes large and negative; that is normal).
* $\beta$ adds prior knowledge about the fourth moment. $\beta = 2$ is
  the usual choice for Gaussians. Find out why in D8.
* $\kappa$ is a secondary scaling, often $0$ or $3 - n$.

Any square root of $P$ gives valid points. This course fixes the lower
Cholesky factor and the order above, so the grader can compare your points
one by one.

### The transform

Push the points through: $\mathcal Y_j = h(\mathcal X_j)$. Then the
predicted mean is a $W^m$-weighted sum of the $\mathcal Y_j$. The
covariance $P_{yy}$ and the cross-covariance $P_{xy}$ are $W^c$-weighted
sums of outer products of deviations. Write the three formulas yourself.
Watch which deviations enter $P_{xy}$, and its shape ($n \times m$).

Test your UT on cases with an exact answer:

* **Linear** $\mathbf y = M\mathbf x + \mathbf c$: mean, $P_{yy}$ and
  $P_{xy}$ are exact for every $\alpha$, $\beta$, $\kappa$.
* **Quadratic** $y = \mathbf x^T M\mathbf x$: the exact mean is
  $\bar{\mathbf x}^TM\bar{\mathbf x} + \operatorname{tr}(MP)$. The UT
  gets it exactly. The EKF (which uses $h(\bar{\mathbf x})$) misses
  $\operatorname{tr}(MP)$.
* The **variance** of a quadratic is exact only for some parameter
  choices. For a scalar $x$ and $y = x^2$, D8 tells you which.

### The UKF update

With additive measurement noise $R$:

$$ S = P_{zz} + R, \qquad K = P_{xz}\,S^{-1}, \qquad \hat{\mathbf x}^+ = \hat{\mathbf x}^- + K(\mathbf z - \hat{\mathbf z}), \qquad P^+ = P^- - K S K^T . $$

Here $\hat{\mathbf z}$, $P_{zz}$, $P_{xz}$ come from the UT of $h$ at
$(\hat{\mathbf x}^-, P^-)$. For a linear $h$ this is exactly the Kalman
filter; the grader checks that first. For the time update with a
nonlinear $f$ you push the points through $f$ and add $Q$. Our CV model
is linear, so the KF prediction is already exact.

Angles need care again. The weighted mean of bearings near $\pm\pi$ is
wrong if you average the raw numbers. In this lesson the grader keeps the
target away from that line. In a real tracker, average angles relative to
a reference angle, and wrap each residual.

### Cost and limits

The UKF needs $2n+1$ evaluations of $h$ and one Cholesky factor per step.
That is similar to an EKF with numerical Jacobians. It does not need
derivatives, so it is easy to use with complex models. It still assumes a
Gaussian posterior: for strongly multimodal problems (for example an
ambiguous initial position), particle filters or Gaussian mixtures are
the next step. For attitude, the unscented filter needs the same
multiplicative error idea as the MEKF (see Go deeper).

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

1. Why is the UT mean of $\mathbf x^TM\mathbf x$ exact, and the EKF
   prediction not?
2. What happens to the weights for very small $\alpha$? Is that a problem?
3. Give one situation where you would still choose the EKF.

## Go deeper (optional)

* S. J. Julier and J. K. Uhlmann, "Unscented Filtering and Nonlinear
  Estimation", *Proceedings of the IEEE*, 2004.
* E. A. Wan and R. van der Merwe, "The Unscented Kalman Filter for
  Nonlinear Estimation", IEEE AS-SPCC Symposium, 2000 — the scaled sigma
  points used here.
* J. L. Crassidis and F. L. Markley, "Unscented Filtering for Spacecraft
  Attitude Estimation", *J. Guidance, Control, and Dynamics*, 2003.
* Simon, "Optimal State Estimation", the chapter on the unscented Kalman
  filter.
