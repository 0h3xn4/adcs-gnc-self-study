# M06 · L2 — Sensor models and Allan variance

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m06.L2`

**After this lesson you can:**

1. Simulate a gyro with bias, ARW and RRW, with the right $\sqrt{\Delta t}$ scaling.
2. Compute an overlapping Allan deviation and read $N$ and $K$ from it.
3. Model accelerometer, magnetometer and star tracker as attitude sensors.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m06.L2")   # recall first: the answer and the reason come after
```

### The gyro model

A filter is only as good as its sensor model. The widely used rate-gyro
model (M&C §4.7.1, Eqs. 4.31–4.32, after Farrenkopf 1978) is, per axis,

$$ \tilde\omega = \omega + \beta + \eta_v, \qquad \dot\beta = \eta_u , $$

with zero-mean white noises $E[\eta_v(t)\eta_v(s)] = \sigma_v^2\,\delta(t-s)$
and $E[\eta_u(t)\eta_u(s)] = \sigma_u^2\,\delta(t-s)$.

* $\sigma_v$ is the **angle random walk** (ARW). Unit: rad/s$^{1/2}$
  (M&C Example 6.2, p. 261), the same as rad/s/$\sqrt{\text{Hz}}$.
  Integrate the rate and the angle error grows like $\sigma_v\sqrt t$
  (Wheeler et al. 2022, Eq. 7).
* $\sigma_u$ is the **rate random walk** (RRW). Unit: rad/s$^{3/2}$. It
  makes the bias $\beta$ wander.

Gyro specifications quote ARW in units such as deg/$\sqrt{\text{h}}$ or
(deg/h)/$\sqrt{\text{Hz}}$ (Wheeler et al. use the second). Convert
carefully: $\sqrt{\text{h}} = 60\sqrt{\text{s}}$.

Many noise processes also show a flat part in the Allan plot (see below):
flicker noise, with slope 0 (Malkin 2016, §2, Eq. 7, Fig. 4; Malkin's
review covers astrometry and geodesy, not gyros). This model does not
contain it. In practice,
filters are tuned: M&C describe adjusting the process noise until the
performance is acceptable (§12.3.7.4, p. 469).

### From continuous to discrete

$\eta_v$ has infinite variance: it is a density, not a number. A digital
gyro sample is (roughly) the average rate over one sample interval
$\Delta t$ (M&C Eq. 4.35). So ask: what is the variance of the
**average** of white noise over $\Delta t$? And what is the variance of
the **integral** of $\eta_u$ over $\Delta t$ (one bias step)? Answer both
before you write `simulate_gyro`. One **standard deviation** scales with
$1/\sqrt{\Delta t}$, the other with $\sqrt{\Delta t}$. A wrong scaling makes your simulated sensor
wrong by a factor that changes with the sample rate. The grader runs your
simulator at three rates.

After you have answered, read M&C §4.7.1 (pp. 144–147). It derives the
discrete model in full. Its version uses the mean of the two bias values in
each sample and adds a small rate-random-walk term to the white-noise
variance. The workspace uses the simpler form in the `simulate_gyro`
docstring.

```python
from gnclab import try_it
try_it("m06.gyro-noise")   # quick check: the answer and the reason come after
```

### Allan variance

How do you measure $\sigma_v$ and $\sigma_u$? Record the gyro at rest for
hours (Wheeler et al. 2022, §II). Then compute the **Allan variance**
(Malkin 2016, Eq. 6). Cut the record into clusters of $m$ samples, length
$\tau = m\Delta t$. Let $\bar y_k(\tau)$ be the mean of the cluster that
starts at sample $k$. Then

$$ \sigma^2(\tau) = \tfrac12\, E\!\left[\big(\bar y_{k+m}(\tau) - \bar y_k(\tau)\big)^2\right] . $$

The **overlapping** estimator uses every start index $k$, not only
multiples of $m$ (Wheeler et al. average over every start time, Eq. 4).
With $N$ samples there are $N - 2m + 1$ differences instead of about
$N/m - 1$. The Allan **deviation** is $\sigma(\tau)$, in the unit of the
rate.

On a log-log plot, each noise type has its own slope (Wheeler et al.
2022, §II; Malkin 2016, §2):

| Noise | Slope of $\sigma(\tau)$ | Coefficient |
| --- | --- | --- |
| White rate noise (ARW) | $-1/2$ | $N = \sigma_v$, read at $\tau = 1$ s |
| Flicker noise | $0$ | flat minimum |
| Rate random walk (RRW) | $+1/2$ | $K = \sigma_u$, read at $\tau = ?$ (D4) |

Wheeler et al. model the drift as a first-order Markov process with time
constant $T_c$ (p. 3, Eq. 3). Its $+1/2$ slope holds for $\tau$ well below
$T_c$; the pure random walk of this lesson is the limit of a very long
$T_c$.

Derive both laws yourself (D3, D4). They tell you where to read each
coefficient. The grader feeds your function white noise and a random walk
with known $N$ and $K$, and checks slopes and values. In Module 4 you
logged the drone IMU at rest. Now you can turn that log into numbers for
your filter.

```python
from gnclab import try_it
try_it("m06.allan")   # quick check: the answer and the reason come after
```

### Vector sensors: accelerometer and magnetometer

An accelerometer measures **specific force**, not acceleration (Solà
2017, Eq. 231, with $R_t^T = A_{BN}$):

$$ \mathbf f_B = A_{BN}\,(\mathbf a_N - \mathbf g_N) . $$

For a drone, N is NED and B is FRD, so $\mathbf g_N = [0, 0, +g]$. At rest
($\mathbf a_N = 0$) a level drone reads $\mathbf f_B = [0, 0, -g]$: the
sensor "feels" the floor push up. So at rest $\mathbf f_B$ gives the
direction of gravity in B. Each unit vector carries only two
independent pieces of attitude information (M&C §5.1, p. 184), so one
vector leaves the rotation about itself free: gravity fixes roll and pitch but **not** yaw.
When the drone accelerates, the accelerometer is no longer a pure gravity
sensor. Low-cost attitude filters treat the linear acceleration as part of
the accelerometer noise (De Silva & Mann 2016, §2.1). In this course you
check $\|\mathbf f\| \approx g$ and down-weight the measurement when it is
not.

A magnetometer measures the sum of the ambient field and local fields of
the vehicle (M&C §4.5, p. 136):
$\mathbf m_B = A_{BN}\mathbf m_N + \mathbf b_{hi} + \text{noise}$.
$\mathbf m_N$ comes from a field model (M&C use the IGRF, §11.1). The
local fields come from ferromagnetic materials and from current loops,
such as electric motors (M&C §4.5, p. 136). This course models only their
constant part, an offset $\mathbf b_{hi}$ that we call "hard iron".
Calibrate it first (M&C §6.4 estimates such a bias vector).

```python
from gnclab import try_it
try_it("m06.gravity-ref")   # quick check: the answer and the reason come after
```

### Star tracker

Many modern star trackers give a full attitude quaternion (M&C p. 242). Model its error as a small
rotation in **body** (sensor) axes:

$$ q_{meas} = \delta q(\delta\boldsymbol\theta) \otimes q_{true}, \qquad \delta\boldsymbol\theta \sim N(0, \operatorname{diag}(\sigma_1^2, \sigma_2^2, \sigma_3^2)) . $$

This is the error definition M&C use for quaternion-out star trackers
(Eq. 6.21). The error about the boresight is much larger than across it:
a rotation about the boresight needs a lever arm between the stars, so the
roll accuracy is worse by the RMS star distance from the boresight in
radians (M&C §4.2.1 and §4.2.3, p. 128). The grader checks that your error
covariance is diagonal in **body** axes. Composing on the other side puts
it in the reference frame (M&C p. 239).

---

## Do it

Implement the **Lesson 2** functions: `simulate_gyro`, `allan_deviation`,
`accel_specific_force`, `gravity_direction`, `mag_model`, `star_tracker`.

```python
from gnclab import check
check("m06.L2")
```

## See it — with your own code

Simulate one hour of a gyro at rest and look at its Allan deviation.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m06_nav as nav

dt, T = 0.02, 3600.0
n = int(T / dt)
sv = np.radians(0.3) / 60          # 0.3 deg/sqrt(h) in rad/sqrt(s)
su = 2e-5                          # rad/s^1.5
meas, bias = nav.simulate_gyro(np.zeros((n, 3)), dt, sv, su, np.zeros(3), np.random.default_rng(1))
m = np.unique(np.logspace(0, np.log10(n // 3), 40).astype(int))
taus, adev = nav.allan_deviation(meas[:, 0], dt, m)
plt.loglog(taus, adev, "o-", ms=3, label="your Allan deviation")
plt.loglog(taus, sv / np.sqrt(taus), "--", label="slope -1/2 through N at 1 s")
plt.axvline(1.0, color="0.7")
plt.xlabel("tau (s)")
plt.ylabel("sigma (rad/s)")
plt.legend()
plt.show()
```

Where does the curve leave the $-1/2$ line, and why? Add the $+1/2$ line
yourself once you have done D4.

---

## Derive it (paper first)

**D3.** White rate noise with density $N$: give $\sigma^2(\tau)$.

**D4.** Rate random walk with density $K$: give $\sigma^2(\tau)$.

```python
from gnclab import derive
derive("m06.D3", "...")   # symbols: N, tau
derive("m06.D4", "...")   # symbols: K, tau
```

---

## Drill it

`gnclab drill m06.L2` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m06.L2`.

1. You double the gyro sample rate. What happens to the per-sample noise,
   and to the angle error after one minute?
2. Why can a gyro + accelerometer filter not estimate yaw?
3. Why is the overlapping Allan estimator preferred to the non-overlapping one?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m06.L2`. It comes back at your next review.

## Go deeper (optional)

* M&C Ch. 4 (gyro noise model §4.7.1, star trackers §4.2, magnetometers
  §4.5).
* J. M. Wheeler, J. N. Chamoun, V. Dangui, M. J. F. Digonnet, "Analytic
  Method for Estimating Aircraft Fix Displacement from Gyroscope's
  Allan-Deviation Parameters", arXiv:2202.09360 — Allan plot of white
  noise and a first-order Markov drift.
* Z. Malkin, "Application of the Allan Variance to Time Series Analysis in
  Astrometry and Geodesy: A Review", arXiv:1607.04712 — definition and
  noise slopes.
* Your drone IMU datasheet: find the ARW and the flicker (flat) level, and compare them
  with your Module 4 Allan plot.

Sources for this lesson: `sources/m06.md`.
