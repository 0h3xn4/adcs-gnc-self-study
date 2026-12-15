# M04 drone lab — Long static IMU logs and the Allan deviation

**Time:** 5–8 h (most of it the logger running unattended) · **Stage:**
bench, **props off** (stage 1 in `hardware/drone.md`) · **Hardware:**
flight controller with your Module 3 firmware, USB cable, a laptop or a
small single-board computer that can log for 3 h · **Result:** 1–3 h
static gyro logs with proven timing, your own overlapping Allan deviation
function (validated on synthetic noise), and the angle random walk, bias
instability and rate random walk of your gyro

## Why this lab

A gyro does not measure the rate. It measures the rate plus a bias that
wanders, plus noise. Your Module 6 attitude filter needs numbers for
both, per axis. The Allan deviation separates the noise terms by their
correlation time: white noise dominates at short averaging times, bias
wander at long ones. Datasheets give typical values. This lab measures
**your** sensor, on **your** board. The Module 5 lab then turns the
numbers into a validated noise model.

## Safety

- **Props off** for the whole lab. This lab never needs them.
- Power the board from USB only. Do not connect a LiPo; the ESCs stay
  unpowered. If your board only boots with battery power, remove the
  props, connect the battery in the LiPo bag area, and never leave it
  unattended. A 3 h log with a battery connected is not allowed: in that
  case, find a USB-only power path first.
- The logger runs unattended for hours. Put the board on a non-flammable
  surface, away from liquids, with no loose wires that can short.

## Rules

- Firmware and logger come from your Module 3 lab. Changes are yours.
- The analysis is yours: write the Allan deviation yourself with numpy.
  You may use a library (for example `allantools`) **only** as an
  independent cross-check after your own function works, never as the
  function itself.
- Write down the units of every number (rad vs deg, s vs h, √s vs √h).

## Background: what to read off the plot

The **Allan variance** of a rate signal at averaging time $\tau$ is half
the mean squared difference of consecutive $\tau$-averages (Malkin 2016,
arXiv:1607.04712, Eq. 6; Greenhall 1987, NTRS 19870008536, Eq. 4):

$$ \sigma^2(\tau) = \tfrac12\left\langle(\bar\omega_{k+1} - \bar\omega_k)^2\right\rangle . $$

Compute it from the integrated angle $\theta_k = \Delta t\sum_{j\le k}\omega_j$
with **overlapping** clusters (every start index, not only every
$m$-th), as in the averaging over all start times of Wheeler et al. 2022
(arXiv:2202.09360, Eq. 4). On a log-log plot of the Allan deviation
$\sigma(\tau)$, each noise term has its own slope. The table follows
Wheeler et al. 2022 (§II: $N\tau^{-1/2}$, $K\sqrt{\tau/3}$, $N$ read at
1 s) and Hu et al. 2026 (arXiv:2608.21433, Eq. 16: flat level
$\approx 0.664B$); the standard reference is IEEE Std 952-1997 (not
open):

| Term | $\sigma(\tau)$ | Slope | Parameter |
| --- | --- | --- | --- |
| Angle random walk (white rate noise) | $N/\sqrt\tau$ | $-1/2$ | $N$: line value at $\tau = 1$ s |
| Bias instability (flicker) | flat minimum | $0$ | $B = \sigma_{min}/0.664$ |
| Rate random walk | $K\sqrt{\tau/3}$ | $+1/2$ | $K$: line value at $\tau = 3$ s |

Units: $N$ in rad/√s (= (rad/s)/√Hz), $B$ in rad/s, $K$ in rad/s^(3/2).
Datasheet units: $N$ in deg/√h, $B$ in deg/h, $K$ in (deg/h)/√h.

## Tasks

1. **Validate your Allan deviation function first.** Write
   `adev(omega, dt, taus)` (overlapping). Test it on synthetic data:
   - white noise with standard deviation $\sigma_w$ per sample at
     $\Delta t$: the curve must follow $N/\sqrt\tau$ with
     $N = \sigma_w\sqrt{\Delta t}$;
   - a random walk with increments of variance $K^2\Delta t$: the curve
     must follow $K\sqrt{\tau/3}$.
   Use the same length and rate as your real logs. Commit these tests as
   pytest files.
2. **Prepare the setup.** Firmware from Module 3 at a fixed output rate
   (1 kHz, or a lower rate with an on-chip decimation filter; write down
   the choice). Board on a heavy, still surface, away from fans, doors
   and foot traffic. Note the room temperature. Log the IMU temperature
   too, if your sensor has one.
3. **Warm-up.** Power on and wait at least 15 minutes before you start
   the log. Check in your temperature log that the sensor has settled.
4. **Record.** At least one log of 1 h; 3 h is better, because the $+1/2$
   slope appears only at long $\tau$. Raw packets to disk, converted to SI
   in a separate step (Module 3 logger).
5. **Data quality.** Before any Allan analysis: lost sequence numbers,
   sample-interval statistics, and the temperature over the log. A
   single spike in the rate (a step in the integrated angle, for example
   from lost samples that you integrate wrongly) mimics white rate noise,
   and a linear drift (for example from a temperature ramp) adds a slope
   of +1 (Greenhall 1987, §II.B). Do not
   interpolate over gaps silently: report them.
6. **Allan deviation of your gyro.** Per axis, for log-spaced $\tau$ from
   one sample period to one tenth of the log length. Plot all three axes
   in one log-log figure, with error bars of relative size about
   $1/\sqrt{2(n-1)}$ for $n$ independent clusters (Greenhall 1987, the
   "naive" error estimate, Eq. 5; he warns not to take it seriously for
   $n < 4$).
7. **Extract the parameters.** Fit a line of slope exactly $-1/2$ in the
   $\tau$ range where the curve has that slope, and read $N$ at 1 s.
   Find the minimum for $B$. Fit slope $+1/2$ at long $\tau$ for $K$, if
   the log is long enough; if not, say so and give an upper bound. Give
   all values per axis in SI and datasheet units, next to the datasheet
   values.
8. **Accelerometer (optional).** Repeat tasks 6–7 for the accelerometer
   (velocity random walk in (m/s)/√h and bias instability in m/s²).

## Acceptance criteria

- [ ] `adev` passes your synthetic tests: fitted slope $-1/2 \pm 0.05$
      for white noise and $+1/2 \pm 0.05$ for a random walk, and the
      recovered $N$ and $K$ within 5 % of the simulated values.
- [ ] At least one static log ≥ 1 h after ≥ 15 min warm-up, with lost
      samples ≤ 0.1 % and every gap listed with its time.
- [ ] Allan deviation figure for all three gyro axes with error bars and
      the fitted $-1/2$ (and, if visible, $+1/2$) lines drawn in.
- [ ] Table with $N$, $B$, $K$ per axis in SI and datasheet units, with
      the datasheet values and one sentence on each difference larger than
      a factor 2.
- [ ] The write-up names the $\tau$ range of each fit and explains the
      shape at very short $\tau$ (your on-chip low-pass filter) and any
      bump that a temperature trend explains.
- [ ] Code, figures and a short README under `projects/m04/allan/`
      (raw logs may stay outside git if they are large; say where they
      are).

## Review

Add the lab to your project review (`projects/m04/REVIEW.md`): be ready to
explain how overlapping clusters differ from non-overlapping ones, why you
read $N$ at $\tau$ = 1 s and $K$ at $\tau$ = 3 s, what a temperature ramp
does to the curve, and how the numbers will enter your filter. Optional:
with Claude Code, run `/examine m04 project` and mention that the lab is
done; it asks about these points and does not fit the curves for you.

## Go deeper (optional)

* IEEE Std 952-1997, the annex on Allan variance analysis (the standard
  reference for the slope table; not openly available).
* Open: Wheeler et al., arXiv:2202.09360; Greenhall, "Frequency Stability
  Review", TDA Progress Report 42-88 (NTRS 19870008536); Malkin,
  arXiv:1607.04712. Full list: `sources/m04.md`.
