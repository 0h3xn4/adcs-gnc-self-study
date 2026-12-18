# M05 · L4 — Tuning, consistency and smoothing

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m05.L4`

**After this lesson you can:**

1. Test filter consistency with NEES and NIS and chi-square bounds.
2. Identify divergence from a wrong $Q$ and from unobservable states.
3. Smooth a trajectory with the RTS smoother.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m05.L4")   # recall first: the answer and the reason come after
```

### A filter must know how wrong it is

A filter gives two things: $\hat{\mathbf x}$ and $P$. Other functions
use $P$. For example, measurement editing compares each innovation with
its covariance to reject outliers (NFBP §9.1, p. 93). A filter is
**consistent** if its errors are zero-mean and their actual covariance
matches $P$, and its innovations are white with covariance $S$ (Chen et
al. 2018, Eqs. 11–15). You cannot see that from one run. You test it
statistically.

### NEES

The normalised estimation error squared at step $k$ is

$$ \epsilon_k = \mathbf e_k^TP_k^{-1}\mathbf e_k, \qquad \mathbf e_k = \mathbf x_k - \hat{\mathbf x}_k . $$

If $\mathbf e_k\sim N(0,P_k)$, then $\epsilon_k$ is chi-square with $n$
degrees of freedom: whiten $\mathbf e_k$ with a square root of $P_k$
and you get a sum of $n$ squared standard normals. Its mean is $n$
(Chen et al. 2023, Eqs. 7–11). Compute it with a linear solve, not with
`inv(P)`.

NEES needs the **truth**. So you use it in simulation: run $M$ Monte
Carlo runs with independent noise and initial errors, and average
(Chen et al. 2018, Eq. 20):

$$ \bar\epsilon_k = \frac1M\sum_{i=1}^M\epsilon_k^{(i)}, \qquad M\bar\epsilon_k \sim \chi^2_{Mn}. $$

(The sum $M\bar\epsilon_k$ is a sum of $Mn$ independent squared standard
normals, by the whitening argument above.) Choose a two-sided interval
with probability $1-\alpha$ for the chi-square variable, then divide by
$M$. With $n = 2$, $M = 100$ and $\alpha = 0.05$ the interval is about
$[1.63,\;2.41]$ (computed with `scipy.stats.chi2`). About 95 % of the
time steps should fall inside (Chen et al. 2018, §II.B).

* Average NEES **above** the interval: the filter is **overconfident**
  ("optimistic"). $P$ is too small compared with the true errors (Chen
  et al. 2018, §II.B). One cause: uncertainty that the filter ignores,
  e.g. a $Q$ that is too small or an unmodelled parameter (NFBP §2.3.2,
  "filter smugness").
* **Below**: the filter is too pessimistic ("underconfident"). $P$ is
  too large compared with the true errors (Chen et al. 2018). The filter
  then does not blend model and measurements in the right proportion.

### NIS

The normalised innovation squared
$\nu_k^TS_k^{-1}\nu_k$ is chi-square with $m$ degrees of freedom for a
consistent filter (Chen et al. 2023, §III.A; NFBP §9.1, Eq. 9.2). It
needs **no truth**. You can compute it on real flight data. On one long
run, average it over time instead of over runs (Chen et al. 2018,
footnote 1). Also check that innovations are white: for a consistent
filter they are uncorrelated between steps (Chen et al. 2018, Eq. 15), so
their sample autocorrelation at lags $\ne 0$ should be small.

```python
from gnclab import try_it
try_it("m05.nees")   # quick check: the answer and the reason come after
```

### Divergence

Process noise gives the filter a fading memory and compensates for
model errors (M&C p. 463). If $Q$ is too small, $P$ shrinks too fast.
As the covariance decreases, the filter puts more weight on its previous
estimate and less on new measurements (M&C p. 454). It then follows its
own wrong model. The errors grow, but $P$ says everything is fine
(overly optimistic covariance, NFBP §2.3.2). Filters can be prone to
such **divergence** (M&C p. 450).

A second cause: a state that the measurements cannot see.

### Observability

For a time-invariant model, the state is observable if and only if
(NFBP §1.1.3, Eq. 1.25; Åström & Murray Theorem 8.1 for continuous time)

$$ \mathcal O = \begin{bmatrix} H\\ HF\\ HF^2\\ \vdots\\ HF^{n-1}\end{bmatrix} $$

has rank $n$. Each block row tells you what $\mathbf z_{k+j}$ says about
$\mathbf x_k$ (without noise). The null space of $\mathcal O$ contains the
directions you can never learn (Åström & Murray, proof of Theorem 8.1).
NFBP Ch. 5 shows the effect on $P$: an unobservable random constant
keeps its initial variance, and an unobservable random walk grows
without bound (§5.1.1, §5.2.1).

Examples: absolute position from velocity measurements only (check it
with the rank test); attitude from one vector measurement, such as
gravity from an accelerometer: the rotation about that vector is not
observable (M&C §5.6.1, Eq. 5.140). Numerical rank needs care: scale the
states, and use the singular values of $\mathcal O$ (what
`np.linalg.matrix_rank` does), not its determinant.

```python
from gnclab import try_it
try_it("m05.observability")   # quick check: the answer and the reason come after
```

### Steady state

For a time-invariant model, $P_k^-$ usually converges quickly to a
solution of the discrete algebraic Riccati equation (DARE), and $K$
becomes constant (M&C §12.3.7.1). NFBP §1.1.3
(p. 4) states the condition as detectability, and warns that the
steady-state gain belongs to linear time-invariant problems. D7 asks for
the scalar case.

```python
from gnclab import try_it
try_it("m05.steady-state")   # quick check: the answer and the reason come after
```

### Smoothing

The filter estimate at step $k$ uses $\mathbf z_1..\mathbf z_k$. After a
flight, you have all data. The **Rauch–Tung–Striebel (RTS) smoother**
runs the filter forward, stores the posteriors, then runs backward from
$k = N-1$ to $0$:

(M&C §12.3.7.3, Eqs. 12.138–12.139, there with $\mathcal K_k$ for $C_k$
and the covariance line written as $P^+_k - C_k(P^-_{k+1} - P^s_{k+1})C_k^T$):

$$ C_k = P^+_kF^T\big(P^-_{k+1}\big)^{-1}, \qquad \hat{\mathbf x}^s_k = \hat{\mathbf x}^+_k + C_k\big(\hat{\mathbf x}^s_{k+1} - \hat{\mathbf x}^-_{k+1}\big), $$

$$ P^s_k = P^+_k + C_k\big(P^s_{k+1} - P^-_{k+1}\big)C_k^T , $$

with $\hat{\mathbf x}^-_{k+1} = F\hat{\mathbf x}^+_k$,
$P^-_{k+1} = FP^+_kF^T + Q$, and the start
$\hat{\mathbf x}^s_N = \hat{\mathbf x}^+_N$, $P^s_N = P^+_N$.

Rauch, Tung and Striebel derived it as the maximum-likelihood estimate
of the states over a fixed interval (NFBP Ch. 10, p. 95). For Gaussian
noise, maximum likelihood is weighted least squares (M&C §12.3.4), so
the smoother gives the solution of one big least-squares problem over
the whole trajectory: prior, process noise and measurements together.
The grader builds exactly that problem and compares. Its covariance is
no larger than the filter's, and equal at the last step (M&C p. 468,
Eqs. 12.138b–12.139). Uses: trajectory reconstruction
on the ground and help with filter tuning (NFBP Ch. 10), and sensor
calibration (M&C §6.2.2, a gyro calibration smoother). The smoother is
not causal, so it does not run in a real-time loop (M&C p. 468). NFBP
notes that the RTS form can have numerical problems and prefers the
Fraser–Potter form; this course uses RTS for its simple structure.

```python
from gnclab import try_it
try_it("m05.smoother")   # quick check: the answer and the reason come after
```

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

Type your answers, then compare with the key points: `gnclab selfcheck m05.L4`.

1. NEES or NIS: which one can you use on flight data, and why?
2. Your average NEES is 10 for a 2-state filter. What is wrong, and what do
   you change first?
3. Give a GNC example of an unobservable state, and say what the filter's
   covariance does in that direction.

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m05.L4`. It comes back at your next review.

## Go deeper (optional)

* Z. Chen, C. Heckman, S. Julier, N. Ahmed, "Weak in the NEES?:
  Auto-tuning Kalman Filters with Bayesian Optimization",
  arXiv:1807.08855, 2018, §II (consistency, NEES/NIS tests).
* Z. Chen et al., "Kalman Filter Auto-tuning through Enforcing
  Chi-Squared Normalized Error Distributions with Bayesian
  Optimization", arXiv:2306.07225, 2023, §III.
* NFBP (NASA/TP-2018-219822) Ch. 10 (smoothing) and §9.1 (editing).
* H. E. Rauch, F. Tung, C. T. Striebel, "Maximum Likelihood Estimates of
  Linear Dynamic Systems", *AIAA Journal* 3(8), 1445–1450, 1965 (as cited
  in M&C Ch. 12, ref. 23).
