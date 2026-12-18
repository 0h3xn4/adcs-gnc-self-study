# M06 · L4 — Multiplicative EKF for attitude

**Read:** ~10 min · **Work:** 3–4 h · **Grader:** `gnclab check m06.L4`

**After this lesson you can:**

1. Explain why attitude needs a multiplicative error and a reset.
2. Propagate the 6-state MEKF with gyro data and update it with vector measurements.
3. Verify that the filter is consistent and estimates the gyro bias.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m06.L4")   # recall first: the answer and the reason come after
```

### Why not a plain EKF on q?

The obvious state is $[q;\ \beta]$: seven numbers. But $q$ must keep
$\|q\| = 1$. An additive update $q + K\nu$ breaks the norm. Worse, an
estimator that keeps the unit norm has a $4\times4$ quaternion covariance
that becomes ill-conditioned as the errors get small (not exactly
singular; M&C §6.1.2, Eq. 6.8 and footnote 2). The **multiplicative EKF**
(MEKF) avoids both problems. It was first used in SPARS in 1969 and is
described in detail by Lefferts, Markley & Shuster (1982) (M&C §6.1.3,
p. 239; Markley et al. 2005, §III.C, p. 7). It splits the attitude in two parts
(M&C Eqs. 6.11 and 6.16):

$$ q_{true} = \delta q(\delta\boldsymbol\theta) \otimes \hat q, \qquad \delta q \approx \begin{bmatrix}\delta\boldsymbol\theta/2\\ 1\end{bmatrix}. $$

The **estimate** $\hat q$ is a full unit quaternion: global and
non-singular. The **error** $\delta\boldsymbol\theta$ is a small rotation
vector in body axes (because $\delta q$ is on the left, M&C p. 239):
three numbers, no constraint. This is the error
convention of Module 1, $\delta q = q_{true}\otimes\hat q^{-1}$. The filter
estimates the **error state**

$$ \Delta\mathbf x = \begin{bmatrix}\delta\boldsymbol\theta\\ \Delta\boldsymbol\beta\end{bmatrix} \in \mathbb R^6, \qquad \Delta\boldsymbol\beta = \boldsymbol\beta_{true} - \hat{\boldsymbol\beta} , $$

with a $6\times6$ covariance $P$ (M&C §6.2.4, the 6-state filter).

### Propagation

The gyro model from Lesson 2 gives the estimated rate
$\hat{\boldsymbol\omega} = \tilde{\boldsymbol\omega} - \hat{\boldsymbol\beta}$
(M&C Table 6.3). Propagate the estimate with it:

* $\hat q$: the exact constant-rate step of Module 1 (`quat_step_exact`;
  M&C Eqs. 6.60–6.61).
* $\hat{\boldsymbol\beta}$: constant.

The error obeys, to first order (M&C Eq. 6.35 with the gyro model; F and G
in Eq. 6.82),

$$ \delta\dot{\boldsymbol\theta} = -[\hat{\boldsymbol\omega}\times]\,\delta\boldsymbol\theta - \Delta\boldsymbol\beta - \boldsymbol\eta_v, \qquad \Delta\dot{\boldsymbol\beta} = \boldsymbol\eta_u . $$

Read off $F$ and $G$ from these equations. Then
$P^- = \Phi P^+ \Phi^T + Q_d$ (M&C Eq. 12.131). M&C give $\Phi$ in closed
form, and note that the first-order $\Phi \approx I + F\Delta t$ is often
adequate when $\|\hat{\boldsymbol\omega}\|\Delta t$ is small (M&C §6.2.2
and §6.2.4). Derive $Q_d$ for one axis (D6), as you did for the CV model in
Lesson 1. Two physical checks: a positive bias error makes the attitude
error drift **negative**, so after one step $P_{\theta\beta} < 0$; and the
$[\hat{\boldsymbol\omega}\times]$ term turns the attitude covariance with
the body.

```python
from gnclab import try_it
try_it("m06.mekf-prop")   # quick check: the answer and the reason come after
```

### Update with a vector measurement

A unit-vector sensor (sun sensor, magnetometer, accelerometer at rest)
gives

$$ \mathbf b = A(q_{true})\,\mathbf r + \mathbf v, \qquad R = \sigma^2 I_3 . $$

Predict $\hat{\mathbf b} = A(\hat q)\,\mathbf r$. Write $A(q_{true})$
with $\delta\boldsymbol\theta$ and keep first-order terms. You get
$\mathbf b \approx \hat{\mathbf b} + H_\theta\,\delta\boldsymbol\theta$.
Find $H_\theta$ yourself (D7, and the grader compares your $H$ with finite
differences). The bias does not enter, so $H = [H_\theta\ \ 0_{3\times3}]$.

$R = \sigma^2 I_3$ looks wrong because a unit vector has only two
degrees of freedom. The physically correct (QUEST) model is singular, and
$HP^-H^T + R$ then cannot be inverted. Shuster showed that the filter with
$\sigma^2 I_3$ is the same filter as one that measures only the two
components perpendicular to $\hat{\mathbf b}$ (M&C §6.2.3). So the update uses two components of information per vector.

The prior of the error state is always $\Delta\hat{\mathbf x}^- = 0$. So
the update is (M&C Eq. 6.24)

$$ \Delta\hat{\mathbf x}^+ = K\,\big(\mathbf b - \hat{\mathbf b}\big), \qquad K = P^-H^T\big(HP^-H^T + R\big)^{-1}, $$

and $P^+$ in Joseph form (M&C uses the short form; both are valid,
Lesson 1).

### The reset

Now move the information from $\Delta\hat{\mathbf x}^+$ into the full
state, and set the error state back to zero (M&C §6.2.1.2, Eqs.
6.23–6.28):

$$ \hat q^+ = \delta q(\delta\hat{\boldsymbol\theta}^+) \otimes \hat q^-, \qquad \hat{\boldsymbol\beta}^+ = \hat{\boldsymbol\beta}^- + \Delta\hat{\boldsymbol\beta}^+, \qquad \Delta\hat{\mathbf x} \leftarrow 0 . $$

Build $\delta q = [\delta\boldsymbol\theta/2;\ 1]$ and normalise (M&C
Eqs. 6.27–6.28). Note the **side** of the product. It follows from the
error definition above. The other side corresponds to an error defined in
the reference frame (M&C p. 239). M&C argue that the reset does not change
$P$, because the update has zero mean (p. 243; they note that not everyone
agrees).

With several vectors at the same time, you can process them one after
the other, because their noises are independent ($R$ is block diagonal).
Murrell's version does this and delays the reset until all vectors are
processed; then it equals the batch update (M&C §6.2.5). In this course
`mekf_update` resets after each vector, which M&C also allow (Eq. 6.24).
Then the next vector uses a Jacobian at the corrected attitude, so the
result is not exactly the batch update.

```python
from gnclab import try_it
try_it("m06.mekf-update")   # quick check: the answer and the reason come after
```

### Is it working?

In simulation with truth, compute the error state
$[\delta\boldsymbol\theta;\ \Delta\boldsymbol\beta]$ from
$q_{true}\otimes\hat q^{-1}$ and run the NEES test of Lesson 1 over Monte
Carlo runs ($n = 6$). The grader does this with your functions: 15 runs of
200 s with two vector sensors and a biased gyro. It also checks the bias
estimate, and convergence from large initial errors. Each component of the
initial attitude error is drawn with a standard deviation of 30 deg, and
each component of the bias error with 1 deg/s.

Initialise with Lesson 3: q-method for $\hat q$, `attitude_covariance` for
the attitude block of $P_0$.

```python
from gnclab import try_it
try_it("m06.consistency")   # quick check: the answer and the reason come after
```

### On the drone

The drone has a gyro, an accelerometer and (often) a magnetometer. Use
the accelerometer as a vector sensor with $\mathbf r = [0, 0, 1]$ (down in
NED) and $\mathbf b = -\mathbf f_B/\|\mathbf f_B\|$. Use the magnetometer
with $\mathbf r = \mathbf m_N/\|\mathbf m_N\|$. Inflate $\sigma$ (or skip
the update) when $\|\mathbf f_B\|$ differs from $g$ or $\|\mathbf m_B\|$
from the expected field strength. The project and the drone lab build on
this.

---

## Do it

Implement the **Lesson 4** functions: `vector_meas_jacobian`,
`mekf_propagate`, `mekf_update`. You may import your Module 1 functions.

```python
from gnclab import check
check("m06.L4")
```

## See it — with your own code

One run with truth: errors and 3-sigma bounds. The truth uses scipy, so
only the filter is yours.

```python
%matplotlib inline
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from gnclab.viz_m06 import plot_errors_with_bounds
from workspace import m06_nav as nav

rng = np.random.default_rng(3)
dt, n, sv, su, sig = 0.1, 3000, 1e-3, 3e-5, 0.01
r_ref = np.array([[1.0, 0.0, 0.0], [0.0, 0.6, 0.8]])
R_true = Rot.random(random_state=rng)               # active; A_BN = R_true.as_matrix().T
beta = np.radians([0.3, -0.2, 0.25])
q, b, P = (R_true * Rot.from_rotvec(np.radians([5, -3, 4]))).as_quat(), np.zeros(3), \
    np.diag([np.radians(5) ** 2] * 3 + [np.radians(0.5) ** 2] * 3)
err, sigs = [], []
for k in range(n):
    if k % 10 == 0:
        for r in r_ref:
            meas = R_true.inv().apply(r) + sig * rng.normal(size=3)
            q, b, P = nav.mekf_update(q, b, P, meas / np.linalg.norm(meas), r, sig)
    C = R_true.as_matrix().T @ Rot.from_quat(q).as_matrix()   # A(q_true) A(q_est)^T
    err.append(np.r_[Rot.from_matrix(C.T).as_rotvec(), beta - b])
    sigs.append(np.sqrt(np.diag(P)))
    w = np.array([0.05 * np.sin(0.02 * k), 0.03, -0.04 * np.cos(0.01 * k)])
    w_meas = w + beta + sv / np.sqrt(dt) * rng.normal(size=3)
    R_true = R_true * Rot.from_rotvec(w * dt)
    beta = beta + su * np.sqrt(dt) * rng.normal(size=3)
    q, b, P = nav.mekf_propagate(q, b, P, w_meas, dt, sv, su)
plot_errors_with_bounds(np.arange(n) * dt, np.array(err), np.array(sigs), scale=180 / np.pi,
                        labels=["dth1", "dth2", "dth3", "dbeta1", "dbeta2", "dbeta3"],
                        unit="(deg, deg/s)")
```

Remove the second vector sensor (`r_ref[:1]`). Which error grows, and
why? Predict it first.

---

## Derive it (paper first)

**D6.** One axis. Give the exact discrete process noise variance of
$\delta\theta$ over `dt`, from `sv` and `su`.

**D7.** Give the element (row 1, column 2) of
$\partial\mathbf b/\partial\delta\boldsymbol\theta$ at
$\delta\boldsymbol\theta = 0$, with $[b_1, b_2, b_3] = A(\hat q)\,\mathbf r$.

```python
from gnclab import derive
derive("m06.D6", "...")   # symbols: sv, su, dt
derive("m06.D7", "...")   # symbols: b1, b2, b3
```

---

## Drill it

`gnclab drill m06.L4` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m06.L4`.

1. Why three attitude error states and not four?
2. What goes wrong if you apply the reset on the other side of $\hat q$?
3. Your NEES is far above the band from the start. Name three possible causes.

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m06.L4`. It comes back at your next review.

## Go deeper (optional)

* M&C Ch. 6 (MEKF, reset, covariance propagation in closed form).
* E. J. Lefferts, F. L. Markley and M. D. Shuster, "Kalman filtering for
  spacecraft attitude estimation", *J. Guid. Contr. Dynam.* 5(5),
  417–429, 1982 (M&C Ch. 6 ref. 21).
* F. L. Markley, "Attitude error representations for Kalman filtering",
  *J. Guid. Contr. Dynam.* 26(2), 311–317, 2003 (M&C Ch. 6 ref. 23); an
  earlier version is open on NASA NTRS (20020060647).
* F. L. Markley, J. L. Crassidis, Y. Cheng, "Nonlinear Attitude Filtering
  Methods", AIAA GNC Conference 2005 (NASA NTRS 20050212421) — a survey.
* J. Solà, "Quaternion kinematics for the error-state Kalman filter",
  arXiv:1711.02508 — an error-state filter in the Hamilton convention.

Sources for this lesson: `sources/m06.md`.
