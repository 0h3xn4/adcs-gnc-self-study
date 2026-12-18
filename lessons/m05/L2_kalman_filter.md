# M05 · L2 — Recursive least squares and the Kalman filter

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m05.L2`

**After this lesson you can:**

1. Write the predict and update equations from memory.
2. Update the covariance with the Joseph form and explain when the short form is wrong.
3. Verify that a filter without process noise equals batch least squares.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m05.L2")   # recall first: the answer and the reason come after
```

### From batch to recursive

Lesson 1 solved for $\mathbf x$ with all measurements at once. On a
flight computer, measurements arrive one after another. You do not want
to solve a growing problem at each step. A recursive filter needs no
iteration over all the data, so it suits real-time use (Vallado §10.6.5,
p. 799).

Information adds. Suppose you have an estimate $\hat{\mathbf x}^-$ with
covariance $P^-$, and one new measurement
$\mathbf z = H\mathbf x + \mathbf v$, $\mathbf v\sim N(0,R)$. Treat the old
estimate as one more measurement of $\mathbf x$ ("prior as
pseudo-measurement") and solve WLS with both. The information form of
the result is

$$ (P^+)^{-1} = (P^-)^{-1} + H^TR^{-1}H, \qquad (P^+)^{-1}\hat{\mathbf x}^+ = (P^-)^{-1}\hat{\mathbf x}^- + H^TR^{-1}\mathbf z . $$

This is **recursive least squares** (M&C §12.3.3, Eqs. 12.84–12.86). It
inverts $n\times n$ matrices. The matrix inversion lemma turns it into
the covariance form (M&C Eqs. 12.87–12.90), which inverts only the
$m\times m$ matrix $S$ below, which is cheaper when there are fewer
measurements than states.

### The linear Kalman filter

The discrete model is

$$ \mathbf x_{k+1} = F\mathbf x_k + \mathbf w_k, \quad \mathbf w_k\sim N(0,Q); \qquad \mathbf z_k = H\mathbf x_k + \mathbf v_k,\quad \mathbf v_k\sim N(0,R), $$

with white $\mathbf w_k$, $\mathbf v_k$ (model: M&C Eq. 12.128, Table 12.2),
uncorrelated with each other and with the initial state (NFBP §1.1,
Eqs. 1.6, 1.9, 1.13–1.16).
Superscript $-$ means "before the measurement"
(prior), $+$ means "after" (posterior).

**Predict.** Apply the linear-map rule of Lesson 1 to $F\mathbf x + \mathbf
w$:

$$ \hat{\mathbf x}^-_{k+1} = F\hat{\mathbf x}^+_k, \qquad P^-_{k+1} = FP^+_kF^T + Q $$

(M&C Eqs. 12.129, 12.131).

**Update.** Form the innovation and its covariance:

$$ \boldsymbol\nu = \mathbf z - H\hat{\mathbf x}^-, \qquad S = HP^-H^T + R . $$

Then correct the state with a gain $K$ ($n\times m$):

$$ \hat{\mathbf x}^+ = \hat{\mathbf x}^- + K\boldsymbol\nu . $$

The **Kalman gain** is the $K$ that minimises $\operatorname{trace}(P^+)$,
the mean squared error (M&C §12.3.7.1). You derive it:

1. Write $\mathbf e^+ = \mathbf x - \hat{\mathbf x}^+$ in terms of
   $\mathbf e^-$ and $\mathbf v$.
2. Take the covariance (Lesson 1 rules; $\mathbf e^-$ and $\mathbf v$
   are uncorrelated). This gives $P^+$ **for any gain**.
3. Minimise its trace over $K$. (Åström & Murray, *Feedback Systems*,
   prove the same gain by completing the square, Theorem 8.4, p. 8-18;
   proof p. 8-19.)

Do the scalar case first (D3, D4), then the matrix case.

```python
from gnclab import try_it
try_it("m05.kf-update", "m05.kf-predict")   # quick check: the answer and the reason come after
```

### The Joseph form, and why

Step 2 gives the **Joseph form** of the covariance update (M&C
§12.3.7.1). If you insert the optimal gain and simplify, you get the
familiar short form $P^+ = (I-KH)P^-$ (M&C §12.3.7.1). Both are equal
**only for the optimal gain** (NFBP §1.1.5, p. 6; §2.3.1). Three reasons
to prefer Joseph in flight code:

* It is correct for **any** gain (M&C §12.3.7.1; NFBP §1.1.5), for
  example a gain from a stored schedule or a suboptimal gain.
* It is a sum of symmetric positive semi-definite terms. M&C (p. 453)
  says it keeps the covariance positive definite. NFBP (§1.1.5, p. 6)
  adds that in floating point a non-positive-definite result is much
  less likely than with the short form, but not impossible. Round-off
  can make a covariance update non-positive definite, and the condition
  number measures the risk (M&C §12.3.7.4, p. 468). Square-root
  (factored) forms guarantee positive definiteness (M&C p. 469).
  Round-off can also cost a covariance its symmetry (NFBP §5.2.1,
  p. 42). Enforcing symmetry fixes that, but alone it does not always
  keep the eigenvalues positive (NFBP §2.2.3.6, p. 22).
* For a gain $K^\ast + \delta K$, the Joseph covariance is the optimal one
  plus a term quadratic in $\delta K$ (the completed square in Åström &
  Murray's proof of Theorem 8.4). The short form changes by
  $-\delta K\,HP^-$, which is first order.

The cost is a few more matrix products. Square-root and U-D filters go
further (M&C §12.3.7.4, p. 469; NFBP Ch. 7).

```python
from gnclab import try_it
try_it("m05.joseph")   # quick check: the answer and the reason come after
```

### Kalman filter = recursive least squares

The Kalman gain is the same as the gain of sequential least squares
(M&C §12.3.7.1), and sequential least squares is the batch
problem processed one measurement at a time (M&C §12.3.3). So:
set $Q = 0$. Then every state is a known function of the initial state:
$\mathbf x_k = F^k\mathbf x_0$. All measurements are measurements of
$\mathbf x_0$: $\mathbf z_k = HF^k\mathbf x_0 + \mathbf v_k$. Batch WLS on
$\mathbf x_0$, with the prior $(\hat{\mathbf x}_0, P_0)$ as a
pseudo-measurement, gives an estimate and a covariance. Map them to step
$k$ with $F^k$. The Kalman filter gives **exactly** the same numbers at
every step, up to round-off. The grader checks the estimate to a
relative $10^{-8}$ and the covariance to a relative $10^{-7}$.

With $Q > 0$, the estimate of the whole state history from all data is
a fixed-interval smoothing problem (M&C §12.3.7.3; NFBP Ch. 10). Lesson 4
returns to this.

```python
from gnclab import try_it
try_it("m05.kf-batch")   # quick check: the answer and the reason come after
```

### The innovation

For a correct filter, $\boldsymbol\nu_k\sim N(0, S_k)$, and innovations at
different steps are uncorrelated: they form a white sequence (Åström &
Murray §8.4, p. 8-18; Chen et al. 2018, Eqs. 13–15). The filter "knows"
how big its surprises should be. Lesson 4 turns this into a test you can run on real
data.

### Indexing convention for this course

`kalman_filter(x0, P0, F, Q, H, R, zs)` starts at step 0 with
$(\hat{\mathbf x}_0, P_0)$ and no measurement. For $k = 1..N$ it
predicts, then updates with `zs[k-1]`. It returns the posteriors with
index 0 = the initial values. Write this down before you code. Real
filters must match each measurement to the right time tag (NFBP §3.1
treats measurements that arrive late).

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
# Q = q * integral of Phi(s) G G^T Phi(s)^T over [0, dt] (NFBP Eq. 2.44),
# summed numerically here (midpoint rule); Lesson 3 gives the exact form.
G = np.array([0.0, 1.0])
ds = dt / 2000
Q = sum(q * ds * np.outer(Phi @ G, Phi @ G)
        for Phi in (np.array([[1.0, si], [0.0, 1.0]]) for si in (np.arange(2000) + 0.5) * ds))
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

Type your answers, then compare with the key points: `gnclab selfcheck m05.L2`.

1. Name three reasons to use the Joseph form.
2. What does a Kalman filter with $Q = 0$ compute, and why does it stop
   tracking a manoeuvring target?
3. The filter runs at 10 Hz but a sensor delivers at 1 Hz. What do you do
   in the steps without a measurement?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m05.L2`. It comes back at your next review.

## Go deeper (optional)

* M&C §12.3.3 and §12.3.7.1 (sequential least squares, linear Kalman
  filter, steady state).
* NFBP (NASA/TP-2018-219822) Ch. 1 (the Kalman filter and its
  assumptions), §2.3 (covariance update) and Ch. 7 (U-D factorisation).
* K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., §8.4 (Kalman
  filtering, with a short proof of the gain).
* R. E. Kalman, "A New Approach to Linear Filtering and Prediction
  Problems", *Transactions of the ASME – Journal of Basic Engineering*
  82, 35–45, 1960 (as cited in NFBP, ref. 36).
