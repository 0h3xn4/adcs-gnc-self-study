# M06 · L1 — Extended Kalman filter

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m06.L1`

**After this lesson you can:**

1. Derive measurement Jacobians and check them against finite differences.
2. Build an EKF for range/bearing tracking, with correct angle innovations.
3. Explain linearisation error and test consistency with NEES.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m06.L1")   # recall first: the answer and the reason come after
```

### From KF to EKF

Module 5 gave you the Kalman filter for **linear** models. Most navigation
models are nonlinear:

$$ \mathbf x_{k+1} = f(\mathbf x_k) + \mathbf w_k, \qquad \mathbf z_k = h(\mathbf x_k) + \mathbf v_k $$

with $\mathbf w_k \sim N(0, Q)$ and $\mathbf v_k \sim N(0, R)$. A Gaussian
that goes through a nonlinear function is no longer Gaussian. The
**extended** Kalman filter (EKF) makes one approximation: near the current
estimate, $f$ and $h$ are linear (M&C §12.3.7.2, p. 467). It uses the
Jacobians

$$ F = \frac{\partial f}{\partial \mathbf x}\Big|_{\hat{\mathbf x}^+}, \qquad H = \frac{\partial h}{\partial \mathbf x}\Big|_{\hat{\mathbf x}^-} $$

The **mean** goes through the nonlinear functions. The **covariance** and
the **gain** use the Jacobians (M&C Table 12.3; discrete form Eqs. 12.129–12.131):

| Step | Mean | Covariance |
| --- | --- | --- |
| Predict | $\hat{\mathbf x}^- = f(\hat{\mathbf x}^+)$ | $P^- = F P^+ F^T + Q$ |
| Update | $\boldsymbol\nu = \mathbf z - h(\hat{\mathbf x}^-)$, $\;\hat{\mathbf x}^+ = \hat{\mathbf x}^- + K\boldsymbol\nu$ | $S = HP^-H^T + R$, $\;K = P^-H^TS^{-1}$ |

For the covariance update use the **Joseph form**

$$ P^+ = (I - KH)\,P^-\,(I - KH)^T + K R K^T . $$

It is valid for any gain $K$, and for the optimal $K$ it equals the short
form $(I-KH)P^-$ (M&C Eqs. 12.124 and 12.127). M&C recommend the Joseph
form when numerical problems are a concern: round-off can make a
covariance non-positive definite (M&C §12.3.7.4, pp. 465 and 468). Look at
the structure: two symmetric positive semi-definite terms. The grader tests
a sensor that is much better than the prior.

### The example: range/bearing tracking

A target moves in a plane. State
$\mathbf x = [p_x, p_y, v_x, v_y]$ (m, m/s). A sensor at
$\mathbf s = [s_x, s_y]$ measures

$$ h(\mathbf x) = \begin{bmatrix} \sqrt{d_x^2 + d_y^2} \\ \operatorname{atan2}(d_y, d_x) \end{bmatrix}, \qquad d_x = p_x - s_x,\; d_y = p_y - s_y . $$

The bearing is measured counter-clockwise from the $+x$ axis.

The motion model is **nearly constant velocity** (CV). Per axis,
$\dot p = v$, $\dot v = w$, where $w$ is white acceleration noise with
power spectral density $q$ (m²/s³). The model is linear, so $F$ is exact.
The discrete process noise over one step $\Delta t$ is

$$ Q = \int_0^{\Delta t} \Phi(s)\, G\, q\, G^T\, \Phi(s)^T\, ds, \qquad G = \begin{bmatrix}0\\1\end{bmatrix} \text{ per axis.} $$

This is the general conversion from a spectral density to a discrete
covariance (M&C §6.2.4). Work out this integral yourself (D2). Noise
that enters the velocity also reaches the position during the step. So $Q$
is **not** zero in the position rows. Van Loan's method gives $\Phi$ and
$Q$ with one matrix exponential (M&C Eqs. 6.56–6.58). The grader uses it.

```python
from gnclab import try_it
try_it("m06.cv-noise")   # quick check: the answer and the reason come after
```

### Jacobians: derive, then test

An analytic Jacobian is fast and exact, but sign errors are easy. In this
course you test it against **central finite differences** (Vallado §10.4.1,
Eq. 10-17, p. 764):

$$ \frac{\partial h}{\partial x_j} \approx \frac{h(\mathbf x + \varepsilon\mathbf e_j) - h(\mathbf x - \varepsilon\mathbf e_j)}{2\varepsilon} $$

Vallado notes that the central form is more accurate than the one-sided
form, but needs more function evaluations. Try several step sizes
$\varepsilon$ and watch how the agreement changes.
Derive the bearing row yourself (D1). Check
what the range row and bearing row look like geometrically: one is along the
line of sight, one is across it.

```python
from gnclab import try_it
try_it("m06.rb-jacobian")   # quick check: the answer and the reason come after
```

### Angles need wrapping

The bearing jumps from $+\pi$ to $-\pi$ when the target crosses the $-x$
axis. A raw difference $z - h(\hat{\mathbf x})$ can then be almost $2\pi$
although the real error is tiny. The filter would make a huge, wrong
correction. Wrap every angle innovation into $[-\pi, \pi)$. The grader flies
a target across that line.

```python
from gnclab import try_it
try_it("m06.kf-update")   # quick check: the answer and the reason come after
```

### Linearisation error

The EKF assumes that the true state is close enough to the estimate for a
first-order Taylor series to hold (M&C p. 467). It does not have
guaranteed convergence (M&C p. 2). Take a range/bearing fix: range $r$
known well, bearing uncertain by $\sigma_\theta$. The true set of positions
is a curved arc (a "banana"). The linearised Gaussian is a straight ellipse
centred at the range $r$ on the line of sight. The true mean lies
**inside** the arc, closer to the sensor: the polar-to-Cartesian
conversion is biased (Wang & Bao 2020, §I–II). For large $\sigma_\theta$
the linearised Gaussian misses this bias and the spread along the line of
sight that the curvature causes. So the EKF is **overconfident** in that
direction: its $P$ is smaller than the real error. The drills of this
lesson let you compute the bias, and the spread across the line of sight.
Lesson 5 reduces these errors with the unscented transform.

```python
from gnclab import try_it
try_it("m06.linearization")   # quick check: the answer and the reason come after
```

### Consistency: NEES and NIS

In simulation you know the truth. The normalised estimation error squared

$$ \epsilon_k = \mathbf e_k^T P_k^{-1} \mathbf e_k, \qquad \mathbf e_k = \mathbf x_k - \hat{\mathbf x}_k , $$

is $\chi^2$ with $n$ degrees of freedom for a consistent filter, so its
mean is $n$ (Chen et al. 2018, §II; Chen et al. 2023, §III.A, Eqs. 9–11). Average
it over $M$ Monte Carlo runs: $M\bar\epsilon_k$ is then a sum of $nM$
squared unit normal variables, so it is $\chi^2$ with $nM$ degrees of
freedom. A filter is consistent if $\bar\epsilon_k$ stays inside the
two-sided bounds (for example 99%). Above the band: overconfident. Below:
too pessimistic (Chen et al. 2023, §III.B). More runs give a tighter band.
The graders of this module use this test at most time steps.

On real data you do not know the truth. Then use the innovations
$\boldsymbol\nu$ and their covariance $S$ from the table above. For a
consistent filter, the innovations are a zero-mean, white sequence with
covariance $S$ (Chen et al. 2018, §II.A, Eqs. 13–15). The normalised
innovation squared (NIS) $\boldsymbol\nu^T S^{-1}\boldsymbol\nu$ is then
$\chi^2$ with $m$ degrees of freedom, where $m$ is the dimension of
$\mathbf z$ (Chen et al. 2018, §II.B, Eq. 19). You can compute it from
real sensor logs.

---

## See it

Move the bearing noise slider. Watch the linearised ellipse (red) and the
Monte Carlo samples (grey) part ways:

```python
%matplotlib inline
from gnclab.viz_m06 import linearization_banana
linearization_banana()
```

---

## Do it

Implement the **Lesson 1** functions in `workspace/m06_nav.py`:
`rb_measure`, `rb_jacobian`, `cv_model`, `rb_innovation`, `ekf_predict`,
`ekf_update`, `run_rb_ekf`.

```python
from gnclab import check
check("m06.L1")
```

## See it — with your own code

A target passes the sensor. Look at the errors and the 3-sigma bounds.

```python
%matplotlib inline
import numpy as np
from gnclab.viz_m06 import plot_errors_with_bounds
from workspace import m06_nav as nav

rng = np.random.default_rng(0)
dt, q, n, sensor = 1.0, 0.05, 120, np.array([0.0, 0.0])
R = np.diag([5.0 ** 2, np.radians(0.5) ** 2])
F, Q = nav.cv_model(dt, q)
x = np.array([-600.0, 300.0, 10.0, -2.0])
truth, zs = [], []
for k in range(n):
    if k > 0:
        x = F @ x + np.linalg.cholesky(Q) @ rng.normal(size=4)
    z = nav.rb_measure(x, sensor) + np.sqrt(np.diag(R)) * rng.normal(size=2)
    z[1] = (z[1] + np.pi) % (2 * np.pi) - np.pi
    truth.append(x)
    zs.append(z)
truth, zs = np.array(truth), np.array(zs)
P0 = np.diag([50.0 ** 2] * 2 + [5.0 ** 2] * 2)
xs, Ps = nav.run_rb_ekf(truth[0] + np.sqrt(np.diag(P0)) * rng.normal(size=4), P0, zs, dt, q, R, sensor)
sig = np.sqrt(np.diagonal(Ps, axis1=1, axis2=2))
plot_errors_with_bounds(np.arange(n) * dt, truth - xs, sig, ["px (m)", "py (m)", "vx (m/s)", "vy (m/s)"])
```

Why do the bounds of $p_x$ and $p_y$ change shape while the target passes
the sensor? Write your answer down before you change anything.

---

## Derive it (paper first)

**D1.** Give $\partial(\text{bearing})/\partial p_x$ in terms of `dx`, `dy`.

**D2.** Give the exact discrete process noise variance of the position over
one step, for the CV model with white acceleration PSD `q`.

```python
from gnclab import derive
derive("m06.D1", "...")   # symbols: dx, dy
derive("m06.D2", "...")   # symbols: q, dt
```

---

## Drill it

`gnclab drill m06.L1` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m06.L1`.

1. In the EKF, which quantities go through $f$ and $h$, and which through
   $F$ and $H$?
2. Your EKF works in simulation but diverges when the target passes behind
   the sensor. What is your first suspect?
3. Why is an EKF with large bearing uncertainty overconfident, not just
   biased?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m06.L1`. It comes back at your next review.

## Go deeper (optional)

* M&C §12.3.7 (linear and extended Kalman filter, stability and tuning).
* J. L. Crassidis and J. L. Junkins, *Optimal Estimation of Dynamic
  Systems*, 2nd ed., CRC Press, 2012 (cited by M&C).
* Z. Chen, C. Heckman, S. Julier, N. Ahmed, "Weak in the NEES?:
  Auto-tuning Kalman Filters with Bayesian Optimization",
  arXiv:1807.08855 — NEES and NIS tests.
* Z. Chen, H. Biggie, N. Ahmed, S. Julier, C. Heckman, "Kalman Filter
  Auto-tuning through Enforcing Chi-Squared Normalized Error
  Distributions with Bayesian Optimization", arXiv:2306.07225 — why the
  NEES is chi-square, and the Monte Carlo band.
* S. Wang, Q. Bao, "Decorrelated Unbiased Converted Measurement for
  Bistatic Radar Tracking", arXiv:2004.00793 — the conversion bias.

Sources for this lesson: `sources/m06.md`.
