# M05 drone lab — A gyro error model from your own logs

**Time:** 4–6 h · **Stage:** bench, **props off** (stage 1 in
`hardware/drone.md`) · **Hardware:** flight controller with your Module 3
firmware, USB cable · **Data:** the long static IMU logs and the Allan
deviation code from the Module 4 lab · **Result:** a validated gyro noise
model and the discrete process noise for your Module 6 attitude filter

## Why this lab

In Module 6 your MEKF runs on the drone. It needs two numbers per gyro
axis that you cannot guess: the white rate noise and the bias drift.
Wrong values give a filter that is overconfident (it diverges) or too
pessimistic (it trusts the accelerometer during manoeuvres). This lab
gets the numbers from **your** sensor, builds a model from the Lesson 3
blocks, and checks the model the honest way: simulate it and compare its
Allan deviation with the measured one.

## Safety

- **Props off** for the whole lab. Power from USB only; the ESCs stay
  unpowered.
- If you need a new long log (task 1), put the board on a still surface
  away from fans and foot traffic, and leave nothing that can heat or
  short it. No battery is needed.

## Rules

- The analysis is yours: Allan deviation, parameter fit, simulation. Use
  your own Module 4 Allan deviation function and your own
  `workspace/m05_estimation.py` (`gauss_markov`, `van_loan`,
  `gaussian_samples`). numpy, scipy and matplotlib for everything else.
- Write down the units of every number. Most mistakes in this lab are
  unit mistakes (deg vs rad, per hour vs per second, √h vs √s).

## Model

Per gyro axis, in body components:

$$ \omega_{meas} = \omega + b + \eta_v, \qquad \dot b = \eta_u , $$

with $\eta_v$ white rate noise of PSD $N^2$ (angle random walk, ARW) and
$\eta_u$ white noise of PSD $K^2$ (rate random walk, RRW: the bias random
walk). Optional third term: a first-order Gauss–Markov bias for the flat
"bias instability" part of the curve. A constant turn-on bias does not
show in the Allan deviation; ignore it here.

Allan deviation of each term (IEEE Std 952-1997):

| Term | Allan deviation $\sigma(\tau)$ | Slope (log-log) | Read the parameter |
| --- | --- | --- | --- |
| White rate noise (ARW) | $N/\sqrt\tau$ | $-1/2$ | $N = \sigma(1\text{ s})$ on the fitted line |
| Bias instability | $\approx 0.664\,B$ | $0$ | $B = \sigma_{min}/0.664$ |
| Rate random walk | $K\sqrt{\tau/3}$ | $+1/2$ | $K = \sigma(3\text{ s})$ on the fitted line |

## Tasks

1. **Data check.** Take your longest static log from the Module 4 lab.
   You need at least 1 h at a fixed rate; 3 h is better, because the
   $+1/2$ slope only shows at long $\tau$. If your log is shorter, record a
   new one with the Module 3 firmware. Note the temperature at start and
   end if your IMU reports it.
2. **Measured Allan deviation.** Per gyro axis, overlapping Allan
   deviation in rad/s for log-spaced $\tau$ from one sample period to
   one tenth of the log length. Plot it with error bars: the relative
   uncertainty is about $1/\sqrt{2(n-1)}$ for $n$ independent clusters of
   length $\tau$.
3. **Fit the parameters.** Fit lines of slope $-1/2$ and $+1/2$ only in
   the $\tau$ ranges where the curve really has that slope. Give $N$, $K$
   and $B$ per axis in SI units (rad/√s, rad/s^(3/2), rad/s) **and** in
   datasheet units (deg/√h, (deg/h)/√h, deg/h). Compare with the
   datasheet.
4. **Short-$\tau$ check.** At very short $\tau$ the measured curve can
   leave the $-1/2$ line. Explain why with your IMU's digital low-pass
   filter setting from the Module 3 lab. Fit $N$ above that region.
5. **Simulate the model.** Generate gyro errors with the same sample rate
   and length as the log: white noise with standard deviation
   $N/\sqrt{\Delta t}$ per sample, plus a bias random walk with increments
   of variance $K^2\Delta t$ (plus your Gauss–Markov term with
   `gauss_markov`, if you use one). Make 20 independent realisations.
6. **Compare.** Compute the Allan deviation of each realisation with the
   **same** code as in task 2. Plot the measured curve over the median
   and the 5–95 % envelope of the simulated curves, one figure per axis.
7. **Filter noise for Module 6.** For the one-axis model with state
   $[\theta, b]$, $\dot\theta = \omega_{meas} - b - \eta_v$,
   $\dot b = \eta_u$: compute $Q_d$ with your `van_loan` at your filter
   rate. Derive $Q_d$ by hand as well and compare. Write the final
   numbers into a small config file for Module 6.

## Acceptance criteria

- [ ] Units table with $N$, $K$, $B$ per axis in SI and datasheet units,
      next to the datasheet values.
- [ ] For each axis, the measured Allan deviation lies inside the
      simulated 5–95 % envelope for every $\tau$ between 10 sample
      periods and one tenth of the log length, **or** the write-up names
      the cause of each excursion (for example a temperature trend).
- [ ] Task 4 answered: the $\tau$ range where the low-pass filter changes
      the curve, with the reason.
- [ ] `van_loan` and your hand-derived $Q_d$ agree to a relative error
      ≤ 1e-12.
- [ ] Analysis notebook, figures and the Module 6 config file committed
      under `projects/m05/gyro_model/` with a short README.

## Review

Run `/examine m05 project` and mention that the lab is done. The examiner
asks how you read $N$ and $K$ from the plot, why the curve bends at short
$\tau$, and how $N$ turns into the discrete noise of your filter. It does
not fit the curves for you.
