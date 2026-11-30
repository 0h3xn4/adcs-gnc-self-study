# M06 · L2 — Sensor models and Allan variance

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m06.L2`

**After this lesson you can:**

1. Simulate a gyro with bias, ARW and RRW, with the right $\sqrt{\Delta t}$ scaling.
2. Compute an overlapping Allan deviation and read $N$ and $K$ from it.
3. Model accelerometer, magnetometer and star tracker as attitude sensors.

---

## Read

### The gyro model

A filter is only as good as its sensor model. The standard rate-gyro model
(Farrenkopf; used in M&C) is, per axis,

$$ \tilde\omega = \omega + \beta + \eta_v, \qquad \dot\beta = \eta_u , $$

with zero-mean white noises $E[\eta_v(t)\eta_v(s)] = \sigma_v^2\,\delta(t-s)$
and $E[\eta_u(t)\eta_u(s)] = \sigma_u^2\,\delta(t-s)$.

* $\sigma_v$ is the **angle random walk** (ARW). Unit: rad/s$^{1/2}$, the
  same as rad/s/$\sqrt{\text{Hz}}$. Integrate the rate and the angle error
  grows like $\sigma_v\sqrt t$.
* $\sigma_u$ is the **rate random walk** (RRW). Unit: rad/s$^{3/2}$. It
  makes the bias $\beta$ wander.

Datasheets give ARW in deg/$\sqrt{\text{h}}$. Convert carefully:
$\sqrt{\text{h}} = 60\sqrt{\text{s}}$.

Real MEMS gyros also show **bias instability** (flicker noise). This model
does not contain it. A filter usually covers it with a slightly larger
$\sigma_u$.

### From continuous to discrete

$\eta_v$ has infinite variance: it is a density, not a number. A digital
gyro sample is (roughly) the average rate over one sample interval
$\Delta t$. So ask: what is the variance of the **average** of white noise
over $\Delta t$? And what is the variance of the **integral** of $\eta_u$
over $\Delta t$ (one bias step)? Answer both before you write
`simulate_gyro`. One scales with $1/\sqrt{\Delta t}$, the other with
$\sqrt{\Delta t}$. A wrong scaling makes your simulated sensor wrong by
orders of magnitude, and the error changes with the sample rate. The
grader runs your simulator at three rates.

### Allan variance

How do you measure $\sigma_v$ and $\sigma_u$? Record the gyro at rest for
hours. Then compute the **Allan variance**. Cut the record into clusters of
$m$ samples, length $\tau = m\Delta t$. Let $\bar y_k(\tau)$ be the mean
of the cluster that starts at sample $k$. Then

$$ \sigma^2(\tau) = \tfrac12\, E\!\left[\big(\bar y_{k+m}(\tau) - \bar y_k(\tau)\big)^2\right] . $$

The **overlapping** estimator uses every start index $k$, not only
multiples of $m$. With $N$ samples there are $N - 2m + 1$ differences.
This uses the data much better at large $\tau$. The Allan **deviation** is
$\sigma(\tau)$, in the unit of the rate.

On a log-log plot, each noise type has its own slope:

| Noise | Slope of $\sigma(\tau)$ | Coefficient |
| --- | --- | --- |
| White rate noise (ARW) | $-1/2$ | $N = \sigma_v$, read at $\tau = 1$ s |
| Bias instability | $0$ | flat minimum |
| Rate random walk (RRW) | $+1/2$ | $K = \sigma_u$, read at $\tau = ?$ (D4) |

Derive both laws yourself (D3, D4). They tell you where to read each
coefficient. The grader feeds your function white noise and a random walk
with known $N$ and $K$, and checks slopes and values. In Module 4 you
logged the drone IMU at rest. Now you can turn that log into numbers for
your filter.

### Vector sensors: accelerometer and magnetometer

An accelerometer measures **specific force**, not acceleration:

$$ \mathbf f_B = A_{BN}\,(\mathbf a_N - \mathbf g_N) . $$

For a drone, N is NED and B is FRD, so $\mathbf g_N = [0, 0, +g]$. At rest
($\mathbf a_N = 0$) a level drone reads $\mathbf f_B = [0, 0, -g]$: the
sensor "feels" the floor push up. So at rest $\mathbf f_B$ gives the
direction of gravity in B, which fixes roll and pitch but **not** yaw. When
the drone accelerates, the accelerometer is no longer a gravity sensor.
Filters check $\|\mathbf f\| \approx g$ and down-weight the measurement
when it is not.

A magnetometer measures the local field:
$\mathbf m_B = A_{BN}\mathbf m_N + \mathbf b_{hi} + \text{noise}$.
$\mathbf m_N$ comes from a model such as the World Magnetic Model (WMM).
At mid latitudes the field points steeply down, so the horizontal part
(the one that gives heading) is small. Hard-iron offsets $\mathbf b_{hi}$
come from magnetised parts and motor currents. Calibrate them first.

### Star tracker

A star tracker gives a full attitude quaternion. Model its error as a small
rotation in **body** (sensor) axes:

$$ q_{meas} = \delta q(\delta\boldsymbol\theta) \otimes q_{true}, \qquad \delta\boldsymbol\theta \sim N(0, \operatorname{diag}(\sigma_1^2, \sigma_2^2, \sigma_3^2)) . $$

The error about the boresight is several times larger than across it,
because a roll about the boresight moves the stars only a little on the
detector. The grader checks that your error covariance is diagonal in
**body** axes. Composing on the other side puts it in the reference frame.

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

1. You double the gyro sample rate. What happens to the per-sample noise,
   and to the angle error after one minute?
2. Why can a gyro + accelerometer filter not estimate yaw?
3. Why is the overlapping Allan estimator preferred to the non-overlapping one?

## Go deeper (optional)

* IEEE Std 952-1997, "IEEE Standard Specification Format Guide and Test
  Procedure for Single-Axis Interferometric Fiber Optic Gyros" — the
  Allan variance method and its noise terms.
* M&C, the chapter on sensors and actuators (gyro noise model, star
  trackers, magnetometers).
* Your drone IMU datasheet: find ARW and bias instability, and compare them
  with your Module 4 Allan plot.
