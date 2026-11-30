# M05 · L4 — Tuning, consistency and smoothing

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m05.L4`

**After this lesson you can:**

1. Test filter consistency with NEES and NIS and chi-square bounds.
2. Recognise divergence from a wrong $Q$ and from unobservable states.
3. Smooth a trajectory with the RTS smoother.

---

## Read

### A filter must know how wrong it is

A filter gives two things: $\hat{\mathbf x}$ and $P$. Downstream users
trust $P$: a guidance law decides whether to abort, a fault detector
decides whether a measurement is an outlier. A filter is **consistent**
if its errors are zero-mean and their actual covariance matches $P$. You
cannot see that from one run. You test it statistically.

### NEES

The normalised estimation error squared at step $k$ is

$$ \epsilon_k = \mathbf e_k^TP_k^{-1}\mathbf e_k, \qquad \mathbf e_k = \mathbf x_k - \hat{\mathbf x}_k . $$

If $\mathbf e_k\sim N(0,P_k)$, then $\epsilon_k$ is chi-square with $n$
degrees of freedom: whiten $\mathbf e_k$ with the Cholesky factor of
$P_k$ and you get a sum of $n$ squared standard normals. Its mean is $n$.
Compute it with a linear solve, not with `inv(P)`.

NEES needs the **truth**. So you use it in simulation: run $M$ Monte
Carlo runs with independent noise and initial errors, and average:

$$ \bar\epsilon_k = \frac1M\sum_{i=1}^M\epsilon_k^{(i)}, \qquad M\bar\epsilon_k \sim \chi^2_{Mn}. $$

Choose a two-sided interval with probability $1-\alpha$ for the
chi-square variable, then divide by $M$. With $n = 2$, $M = 100$ and
$\alpha = 0.05$ the interval is about $[1.63,\;2.41]$. About 95 % of the
time steps should fall inside.

* Average NEES **above** the interval: the filter is **overconfident**.
  $P$ is too small. Typical cause: $Q$ too small, or a model error.
* **Below**: the filter is too pessimistic. $Q$ or $R$ too large. It
  works, but it wastes information and its outputs mislead users.

### NIS

The normalised innovation squared
$\nu_k^TS_k^{-1}\nu_k$ is chi-square with $m$ degrees of freedom for a
consistent filter. It needs **no truth**. You can compute it on real
flight data. On one long run, average it over time instead of over runs.
Also check that innovations are white: their sample autocorrelation at
lags $\ne 0$ should be small.

### Divergence

If $Q$ is too small, $P$ shrinks too fast. The gain $K$ goes to zero.
The filter stops listening to measurements and follows its own wrong
model. The errors grow, but $P$ says everything is fine. This is
**divergence**. NEES shows it immediately. NIS shows it a little later.

A second cause: a state that the measurements cannot see.

### Observability

For a time-invariant model, the state is observable if and only if

$$ \mathcal O = \begin{bmatrix} H\\ HF\\ HF^2\\ \vdots\\ HF^{n-1}\end{bmatrix} $$

has rank $n$. Each block row tells you what $\mathbf z_{k+j}$ says about
$\mathbf x_k$ (without noise). The null space of $\mathcal O$ contains the
directions you can never learn. In those directions $P$ keeps its initial
value or grows with $Q$, and the estimate is only a guess.

Examples: absolute position from velocity measurements only; the
heading of a drone that has only a gyro and an accelerometer (gravity
says nothing about a rotation about the vertical). Numerical
rank needs care: scale the states, and use the singular values of
$\mathcal O$ (what `np.linalg.matrix_rank` does), not its determinant.

### Steady state

For a time-invariant model that is observable, and with every mode
driven by process noise (formally: detectable and stabilisable),
$P_k^-$ converges to the solution of the discrete algebraic
Riccati equation (DARE), and $K$ becomes constant. Many flight
filters use this constant gain. D7 asks for the scalar case.

### Smoothing

The filter estimate at step $k$ uses $\mathbf z_1..\mathbf z_k$. After a
flight, you have all data. The **Rauch–Tung–Striebel (RTS) smoother**
runs the filter forward, stores the posteriors, then runs backward from
$k = N-1$ to $0$:

$$ C_k = P^+_kF^T\big(P^-_{k+1}\big)^{-1}, \qquad \hat{\mathbf x}^s_k = \hat{\mathbf x}^+_k + C_k\big(\hat{\mathbf x}^s_{k+1} - \hat{\mathbf x}^-_{k+1}\big), $$

$$ P^s_k = P^+_k + C_k\big(P^s_{k+1} - P^-_{k+1}\big)C_k^T , $$

with $\hat{\mathbf x}^-_{k+1} = F\hat{\mathbf x}^+_k$,
$P^-_{k+1} = FP^+_kF^T + Q$, and the start
$\hat{\mathbf x}^s_N = \hat{\mathbf x}^+_N$, $P^s_N = P^+_N$.

The smoother gives the solution of one big least-squares problem over
the whole trajectory: prior, process noise and measurements together.
The grader builds exactly that problem and compares. Uses: post-flight
reconstruction, orbit determination, sensor calibration. The smoother
is not causal, so it does not run in a real-time loop.

---

## See it

100 Monte Carlo runs of a constant-velocity tracker. Move the slider: the
filter's $q$ divided by the true $q$. Watch the average NEES and NIS
leave the 95 % band.

```python
%matplotlib inline
from gnclab.viz_m05 import consistency_demo
consistency_demo()
```

Filter versus RTS smoother, position error and $\pm2\sigma$:

```python
from gnclab.viz_m05 import smoother_demo
smoother_demo()
```

---

## Do it

Implement the **Lesson 4** functions: `nees`, `chi2_bounds`,
`observability_matrix`, `rts_smoother`.

```python
from gnclab import check
check("m05.L4")
```

## See it — with your own code

Your filter, your smoother, your bounds: 100 runs, average NEES.

```python
import numpy as np
import matplotlib.pyplot as plt
from workspace import m05_estimation as est

rng = np.random.default_rng(7)
F, Q = est.cv_model(1.0, 0.1)
H, R = np.array([[1.0, 0.0]]), np.array([[1.0]])
P0 = np.diag([10.0, 1.0])
runs, N = 100, 50
nf, ns = np.zeros((runs, N + 1)), np.zeros((runs, N + 1))
for i in range(runs):
    x = est.gaussian_samples(np.zeros(2), P0, 1, rng)[0]
    X, Z = [x], []
    for k in range(N):
        x = F @ x + est.gaussian_samples(np.zeros(2), Q, 1, rng)[0]
        X.append(x)
        Z.append(H @ x + rng.standard_normal(1))
    X = np.array(X)
    xs, Ps, _, _ = est.kalman_filter(np.zeros(2), P0, F, Q, H, R, np.array(Z))
    xsm, Psm = est.rts_smoother(xs, Ps, F, Q)
    nf[i] = est.nees(X - xs, Ps)
    ns[i] = est.nees(X - xsm, Psm)
lo, hi = est.chi2_bounds(2, runs)
plt.plot(nf.mean(0), label="filter")
plt.plot(ns.mean(0), label="smoother")
plt.axhspan(lo, hi, alpha=0.2, color="tab:green", label="95 % bounds")
plt.legend(); plt.xlabel("k"); plt.ylabel("average NEES"); plt.show()
```

---

## Derive it (paper first)

**D7.** Random walk $x_{k+1} = x_k + w_k$ ($\operatorname{var} = q$),
$z_k = x_k + v_k$ ($\operatorname{var} = r$). Give the steady-state prior
variance.

```python
from gnclab import derive
derive("m05.D7", "...")   # symbols: q, r
```

---

## Drill it

`gnclab drill m05.L4` in a terminal. Then the module is ready for
`gnclab next`, which leads you to the project, the drone lab and the exam.

---

## Check yourself (answer aloud, no notes)

1. NEES or NIS: which one can you use on flight data, and why?
2. Your average NEES is 10 for a 2-state filter. What is wrong, and what do
   you change first?
3. Give a GNC example of an unobservable state, and say what the filter's
   covariance does in that direction.

## Go deeper (optional)

* Bar-Shalom, Li & Kirubarajan, "Estimation with Applications to Tracking
  and Navigation", the chapter on filter consistency (NEES, NIS tests).
* Simon, "Optimal State Estimation", Chapter 9 (optimal smoothing).
* H. E. Rauch, F. Tung, C. T. Striebel, "Maximum Likelihood Estimates of
  Linear Dynamic Systems", *AIAA Journal*, 1965.
