# M05 · L2 — Recursive least squares and the Kalman filter

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m05.L2`

**After this lesson you can:**

1. Write the predict and update equations from memory.
2. Use the Joseph form and explain when the short form is wrong.
3. Show that a filter without process noise equals batch least squares.

---

## Read

### From batch to recursive

Lesson 1 solved for $\mathbf x$ with all measurements at once. On a
flight computer, measurements arrive one after another. You do not want
to solve a growing problem at each step.

Information adds. Suppose you have an estimate $\hat{\mathbf x}^-$ with
covariance $P^-$, and one new measurement
$\mathbf z = H\mathbf x + \mathbf v$, $\mathbf v\sim N(0,R)$. Treat the old
estimate as one more measurement of $\mathbf x$ ("prior as
pseudo-measurement") and solve WLS with both. The information form of
the result is

$$ (P^+)^{-1} = (P^-)^{-1} + H^TR^{-1}H, \qquad (P^+)^{-1}\hat{\mathbf x}^+ = (P^-)^{-1}\hat{\mathbf x}^- + H^TR^{-1}\mathbf z . $$

This is **recursive least squares**. It inverts $n\times n$ matrices. The
Kalman form below inverts only the $m\times m$ matrix $S$, which is
cheaper when there are fewer measurements than states.

### The linear Kalman filter

The discrete model is

$$ \mathbf x_{k+1} = F\mathbf x_k + \mathbf w_k, \quad \mathbf w_k\sim N(0,Q); \qquad \mathbf z_k = H\mathbf x_k + \mathbf v_k,\quad \mathbf v_k\sim N(0,R), $$

with white $\mathbf w_k$, $\mathbf v_k$, uncorrelated with each other and
with the initial state. Superscript $-$ means "before the measurement"
(prior), $+$ means "after" (posterior).

**Predict.** Apply the linear-map rule of Lesson 1 to $F\mathbf x + \mathbf
w$:

$$ \hat{\mathbf x}^-_{k+1} = F\hat{\mathbf x}^+_k, \qquad P^-_{k+1} = FP^+_kF^T + Q . $$

**Update.** Form the innovation and its covariance:

$$ \boldsymbol\nu = \mathbf z - H\hat{\mathbf x}^-, \qquad S = HP^-H^T + R . $$

Then correct the state with a gain $K$ ($n\times m$):

$$ \hat{\mathbf x}^+ = \hat{\mathbf x}^- + K\boldsymbol\nu . $$

The **Kalman gain** is the $K$ that minimises $\operatorname{trace}(P^+)$,
the mean squared error. You derive it:

1. Write $\mathbf e^+ = \mathbf x - \hat{\mathbf x}^+$ in terms of
   $\mathbf e^-$ and $\mathbf v$.
2. Take the covariance (Lesson 1 rules; $\mathbf e^-$ and $\mathbf v$
   are uncorrelated). This gives $P^+$ **for any gain**.
3. Minimise its trace over $K$. Useful identities, for symmetric $B$:
   $\partial\,\mathrm{tr}(KBK^T)/\partial K = 2KB$ and
   $\partial\,\mathrm{tr}(KC)/\partial K = C^T$.

Do the scalar case first (D3, D4), then the matrix case.

### The Joseph form, and why

Step 2 gives the **Joseph form** of the covariance update. If you insert
the optimal gain and simplify, you get the familiar short form
$P^+ = (I-KH)P^-$. Both are equal **only for the optimal gain**. Three
reasons to prefer Joseph in flight code:

* It is correct for **any** gain: a gain from a lookup table, a gain
  limited for robustness, or a gain with round-off error.
* It is a sum of terms $ABA^T$ with positive semi-definite $B$, so the
  result stays symmetric and positive semi-definite. The short form is a
  difference of two large numbers and can lose definiteness when $R$ is
  small compared with $HP^-H^T$.
* An error $\delta K$ in the gain changes Joseph's result only at second
  order in $\delta K$. It changes the short form at first order.

The cost is a few more matrix products. Square-root and UD filters go
further; see "Go deeper".

### Kalman filter = recursive least squares

Set $Q = 0$. Then every state is a known function of the initial state:
$\mathbf x_k = F^k\mathbf x_0$. All measurements are measurements of
$\mathbf x_0$: $\mathbf z_k = HF^k\mathbf x_0 + \mathbf v_k$. Batch WLS on
$\mathbf x_0$, with the prior $(\hat{\mathbf x}_0, P_0)$ as a
pseudo-measurement, gives an estimate and a covariance. Map them to step
$k$ with $F^k$. The Kalman filter gives **exactly** the same numbers at
every step, up to round-off. The grader checks this to $10^{-8}$.

With $Q > 0$ the filter still solves a least-squares problem, but over
the whole state history. Lesson 4 returns to this (smoothing).

### The innovation

For a correct filter, $\boldsymbol\nu_k\sim N(0, S_k)$, and innovations at
different steps are uncorrelated. The filter "knows" how big its
surprises should be. Lesson 4 turns this into a test you can run on real
data.

### Indexing convention for this course

`kalman_filter(x0, P0, F, Q, H, R, zs)` starts at step 0 with
$(\hat{\mathbf x}_0, P_0)$ and no measurement. For $k = 1..N$ it
predicts, then updates with `zs[k-1]`. It returns the posteriors with
index 0 = the initial values. Write this down before you code. Off-by-one
errors in time tags are among the most common filter bugs in real
projects.

---

## See it

A random constant ($F = 1$, $Q = 0$, $H = 1$): the filter estimate and
the batch WLS estimate from the same data.

```python
%matplotlib inline
from gnclab.viz_m05 import kf_batch_demo
kf_batch_demo()
```

---

## Do it

Implement the **Lesson 2** functions: `kf_predict`, `joseph_covariance`,
`kf_update`, `kalman_filter`.

```python
from gnclab import check
check("m05.L2")
```

## See it — with your own code

Track a 1-D constant-velocity target with your filter. Plot the error
and the $\pm2\sigma$ band. Then set the filter's $Q$ to zero while the
truth still has process noise, and run again.

```python
import numpy as np
import matplotlib.pyplot as plt
from workspace import m05_estimation as est

rng = np.random.default_rng(1)
dt, q, r = 1.0, 0.05, 4.0
F = np.array([[1.0, dt], [0.0, 1.0]])
Q = q * np.array([[dt**3 / 3, dt**2 / 2], [dt**2 / 2, dt]])
H = np.array([[1.0, 0.0]])
R = np.array([[r]])

x = np.array([0.0, 1.0])
truth, zs = [], []
for k in range(80):
    x = F @ x + np.linalg.cholesky(Q) @ rng.standard_normal(2)
    truth.append(x)
    zs.append(H @ x + np.sqrt(r) * rng.standard_normal(1))
truth, zs = np.array(truth), np.array(zs)

fig, ax = plt.subplots(1, 2, figsize=(11, 3.5))
for a, Qf, name in [(ax[0], Q, "filter Q = true Q"), (ax[1], 0 * Q, "filter Q = 0")]:
    xs, Ps, nus, Ss = est.kalman_filter(np.zeros(2), np.diag([100.0, 10.0]), F, Qf, H, R, zs)
    err = truth[:, 0] - xs[1:, 0]
    sig = np.sqrt(Ps[1:, 0, 0])
    a.plot(err, label="position error")
    a.fill_between(range(80), -2 * sig, 2 * sig, alpha=0.3, label="±2 sigma")
    a.set(title=name, xlabel="k", ylim=(-15, 15))
    a.legend()
plt.show()
```

What happens to the gain when $Q = 0$? Why is that a problem for a real
target?

---

## Derive it (paper first)

**D3.** Scalar state, prior variance `p`, $z = hx + v$, $\operatorname{var}(v) = r$.
Give the optimal gain $K$.

**D4.** Same problem with an arbitrary gain `k`. Give the true posterior
error variance.

```python
from gnclab import derive
derive("m05.D3", "...")   # symbols: p, r, h
derive("m05.D4", "...")   # symbols: p, r, h, k
```

---

## Drill it

`gnclab drill m05.L2` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Name three reasons to use the Joseph form.
2. What does a Kalman filter with $Q = 0$ compute, and why does it stop
   tracking a manoeuvring target?
3. The filter runs at 10 Hz but a sensor delivers at 1 Hz. What do you do
   in the steps without a measurement?

## Go deeper (optional)

* Simon, "Optimal State Estimation", Chapter 5 (the discrete-time Kalman
  filter) and Chapter 6 (sequential, information and square-root forms).
* Crassidis & Junkins, "Optimal Estimation of Dynamic Systems",
  Chapter 3 (sequential state estimation).
* R. E. Kalman, "A New Approach to Linear Filtering and Prediction
  Problems", *Journal of Basic Engineering*, 1960.
