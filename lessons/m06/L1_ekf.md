# M06 · L1 — Extended Kalman filter

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m06.L1`

**After this lesson you can:**

1. Derive measurement Jacobians and check them against finite differences.
2. Build an EKF for range/bearing tracking, with correct angle innovations.
3. Explain linearisation error and test consistency with NEES.

---

## Read

### From KF to EKF

Module 5 gave you the Kalman filter for **linear** models. Most navigation
models are nonlinear:

$$ \mathbf x_{k+1} = f(\mathbf x_k) + \mathbf w_k, \qquad \mathbf z_k = h(\mathbf x_k) + \mathbf v_k $$

with $\mathbf w_k \sim N(0, Q)$ and $\mathbf v_k \sim N(0, R)$. A Gaussian
that goes through a nonlinear function is no longer Gaussian. The
**extended** Kalman filter (EKF) makes one approximation: near the current
estimate, $f$ and $h$ are linear. It uses the Jacobians

$$ F = \frac{\partial f}{\partial \mathbf x}\Big|_{\hat{\mathbf x}^+}, \qquad H = \frac{\partial h}{\partial \mathbf x}\Big|_{\hat{\mathbf x}^-} $$

The **mean** goes through the nonlinear functions. Only the **covariance**
uses the Jacobians:

| Step | Mean | Covariance |
| --- | --- | --- |
| Predict | $\hat{\mathbf x}^- = f(\hat{\mathbf x}^+)$ | $P^- = F P^+ F^T + Q$ |
| Update | $\boldsymbol\nu = \mathbf z - h(\hat{\mathbf x}^-)$, $\;\hat{\mathbf x}^+ = \hat{\mathbf x}^- + K\boldsymbol\nu$ | $S = HP^-H^T + R$, $\;K = P^-H^TS^{-1}$ |

For the covariance update use the **Joseph form**

$$ P^+ = (I - KH)\,P^-\,(I - KH)^T + K R K^T . $$

It is a sum of two positive semi-definite terms, so round-off cannot make
$P^+$ indefinite. The short form $(I-KH)P^-$ is algebraically the same for
the optimal $K$, but it subtracts two large numbers when the sensor is much
better than the prior. The grader tests that case.

### The example: range/bearing tracking

A target moves in a plane. State
$\mathbf x = [p_x, p_y, v_x, v_y]$ (m, m/s). A sensor at
$\mathbf s = [s_x, s_y]$ measures

$$ h(\mathbf x) = \begin{bmatrix} \sqrt{d_x^2 + d_y^2} \\ \operatorname{atan2}(d_y, d_x) \end{bmatrix}, \qquad d_x = p_x - s_x,\; d_y = p_y - s_y . $$

The bearing is measured counter-clockwise from the $+x$ axis. Radar, sonar
and many lander and rendezvous sensors give this kind of data.

The motion model is **nearly constant velocity** (CV). Per axis,
$\dot p = v$, $\dot v = w$, where $w$ is white acceleration noise with
power spectral density $q$ (m²/s³). The model is linear, so $F$ is exact.
The discrete process noise over one step $\Delta t$ is

$$ Q = \int_0^{\Delta t} \Phi(s)\, G\, q\, G^T\, \Phi(s)^T\, ds, \qquad G = \begin{bmatrix}0\\1\end{bmatrix} \text{ per axis.} $$

Work out this integral yourself (D2). Noise that enters the velocity also
reaches the position during the step. So $Q$ is **not** zero in the
position rows. Van Loan's method gives $\Phi$ and $Q$ with one matrix
exponential. The grader uses it.

### Jacobians: derive, then test

An analytic Jacobian is fast and exact, but sign errors are easy. Always
test it against **central finite differences**:

$$ \frac{\partial h}{\partial x_j} \approx \frac{h(\mathbf x + \varepsilon\mathbf e_j) - h(\mathbf x - \varepsilon\mathbf e_j)}{2\varepsilon} $$

The truncation error is $O(\varepsilon^2)$ and the round-off error is
$O(\epsilon_{mach}/\varepsilon)$. A step near $10^{-6}$ times the size of
$x_j$ is a good compromise. Derive the bearing row yourself (D1). Check
what the range row and bearing row look like geometrically: one is along the
line of sight, one is across it.

### Angles need wrapping

The bearing jumps from $+\pi$ to $-\pi$ when the target crosses the $-x$
axis. A raw difference $z - h(\hat{\mathbf x})$ can then be almost $2\pi$
although the real error is tiny. The filter would make a huge, wrong
correction. Wrap every angle innovation into $[-\pi, \pi)$. The grader flies
a target across that line.

### Linearisation error

The EKF is exact only if $h$ is linear over the spread of the estimate.
Take a range/bearing fix: range $r$ known well, bearing uncertain by
$\sigma_\theta$. The true set of positions is a curved arc (a "banana").
The linearised Gaussian is a straight ellipse centred at the range $r$
on the line of sight. The true mean lies **inside** the arc, closer to the
sensor. For large $\sigma_\theta$ the linearised Gaussian misses this bias
and the spread along the line of sight that the curvature causes. So the
EKF is **overconfident** in that direction: its $P$ is smaller than the
real error. The usual signs: the filter rejects good data, then diverges. Lesson 5 fixes this with the
unscented transform.

### Consistency: NEES

In simulation you know the truth. The normalised estimation error squared

$$ \epsilon_k = \mathbf e_k^T P_k^{-1} \mathbf e_k, \qquad \mathbf e_k = \mathbf x_k - \hat{\mathbf x}_k , $$

is $\chi^2$ with $n$ degrees of freedom for a consistent filter, so its
mean is $n$. Average it over $M$ Monte Carlo runs: $M\bar\epsilon_k$ is
$\chi^2$ with $nM$ degrees of freedom. A filter is consistent if
$\bar\epsilon_k$ stays inside the two-sided bounds (for example 99%) at
most time steps. Above the band: overconfident. Below: too pessimistic.
The graders of this module use exactly this test.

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

1. In the EKF, which quantities go through $f$ and $h$, and which through
   $F$ and $H$?
2. Your EKF works in simulation but diverges when the target passes behind
   the sensor. What is your first suspect?
3. Why is an EKF with large bearing uncertainty overconfident, not just
   biased?

## Go deeper (optional)

* Simon, "Optimal State Estimation", the chapter on nonlinear Kalman
  filtering (EKF, iterated EKF, second-order filters).
* Bar-Shalom, Li & Kirubarajan, "Estimation with Applications to Tracking
  and Navigation" — NEES, NIS and the range/bearing (polar to Cartesian)
  conversion problem.
* Crassidis & Junkins, "Optimal Estimation of Dynamic Systems", the
  extended Kalman filter sections.
