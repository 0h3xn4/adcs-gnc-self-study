# M07 · L2 — PID and loop shaping

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m07.L2`

**After this lesson you can:**

1. Implement a discrete PID with derivative filter and anti-windup.
2. Compute gain margin, phase margin, crossover frequencies and the sensitivity peak.
3. Discretise a controller with ZOH and Tustin and know what each preserves.

---

## Read

### The loop and its transfer functions

Take a plant $G(s)$ and a controller $C(s)$ in a unity-feedback loop. The
**loop transfer function** is $L = CG$. Three closed-loop functions
follow:

$$ S = \frac{1}{1+L}, \qquad T = \frac{L}{1+L}, \qquad S + T = 1 . $$

$T$ maps the reference to the output. $S$ maps an output disturbance to the
output, and the reference to the error. Where $|L| \gg 1$, $S$ is small:
good tracking and disturbance rejection. Where $|L| \ll 1$, $T$ is small:
sensor noise does not reach the output. *Loop shaping* means: choose $C$
so that $|L|$ is large at low frequency, small at high frequency, and
crosses 1 with enough phase margin.

### PID

$$ u = k_p e + k_i\!\int e\,dt + k_d\,\dot e, \qquad e = r - y . $$

Three practical changes turn this textbook law into flight code.

1. **Derivative filter.** A pure derivative has infinite gain at high
   frequency. It amplifies sensor noise. Use
   $k_d s/(\tau_d s + 1)$ instead. Its high-frequency gain is
   $k_d/\tau_d$.
2. **Derivative on the measurement.** If the derivative acts on $e$, a
   setpoint step makes a huge spike (the *derivative kick*). Use $-y$
   instead of $e$ in the D term. For constant setpoints the loop is the
   same.
3. **Anti-windup.** When the actuator saturates, the integrator still
   integrates the error. The integral grows ("winds up"). When the error
   changes sign, the controller stays saturated for a long time and the
   output overshoots. Two common fixes:
   * *Back-calculation:* feed the saturation excess back into the
     integrator: $\dot I = k_i e + k_{aw}(u_{sat} - v)$, with $v$ the
     unsaturated output.
   * *Clamping (conditional integration):* stop integrating while the
     output is saturated and the error pushes it further into saturation.

### From continuous to discrete

Flight software runs at a fixed sample time $T$. You must turn $C(s)$ into
a difference equation. Common substitutions for $s$:

| Method | Substitution | Property |
| --- | --- | --- |
| Forward Euler | $s \to (z-1)/T$ | Simple. A stable $s$-pole can map outside the unit circle. |
| Backward Euler | $s \to (1-z^{-1})/T$ | Always maps stable to stable. |
| Tustin (bilinear) | $s \to \frac{2}{T}\frac{z-1}{z+1}$ | Maps the whole left half-plane onto the unit disc. Warps frequency. |
| ZOH | exact for piecewise-constant input | Maps each pole exactly: $z = e^{sT}$. |

The workspace PID uses forward Euler for the integral and backward Euler for
the derivative filter. Work out the difference equation of the filter
yourself. The grader compares your output with the discrete transfer
function built by python-control.

**ZOH for state space.** If $u$ is constant over a step,
$\mathbf x_{k+1} = A_d\mathbf x_k + B_d\mathbf u_k$ with

$$ A_d = e^{AT}, \qquad B_d = \int_0^T e^{A\sigma}d\sigma\; B . $$

Do not compute the integral by inverting $A$: $A$ may be singular (an
integrator). One matrix exponential of a block matrix gives both. Find
which block matrix.

**Tustin frequency warping.** Tustin maps the continuous frequency
$\omega_c$ to the discrete frequency $\omega_d$ with
$\omega_c = \frac{2}{T}\tan\frac{\omega_d T}{2}$. Near the Nyquist
frequency the difference is large. If one frequency matters (a notch, a
crossover), *pre-warp* it.

**Sampling costs phase.** A sample-and-hold acts like a delay of about
$T/2$. A delay $\tau$ adds a phase of $-\omega\tau$. At the crossover this
directly eats phase margin.

### Margins

Draw $L(j\omega)$ for $\omega > 0$. The closed loop is in danger when
$L(j\omega)$ comes close to $-1$.

* **Phase crossover** $\omega_{pc}$: where $\angle L = -180°$. The
  **gain margin** is $GM = 1/|L(j\omega_{pc})|$, the factor the gain can
  grow before instability. In dB: $20\log_{10} GM$. The grader wants the
  factor.
* **Gain crossover** $\omega_{gc}$: where $|L| = 1$. The **phase margin**
  is $PM = 180° + \angle L(j\omega_{gc})$.
* **Delay margin:** $PM_{rad}/\omega_{gc}$. A pure delay of that size
  makes the loop unstable.
* **Sensitivity peak** $M_s = \max_\omega |S(j\omega)|$. Since
  $|1 + L| = |L - (-1)|$, the distance from the Nyquist curve to $-1$
  is at least $1/M_s$. One number covers gain and phase together. A
  common goal is $M_s < 2$. It guarantees $GM \ge 2$ and $PM \ge 2\arcsin(1/4) \approx 29°$.

For an open loop with no right-half-plane poles in $L$ (poles at the
origin are allowed) and one crossing of each kind, positive margins mean a
stable closed loop. With an unstable open loop, use the full
Nyquist criterion.

Typical goals: $PM$ 45–60°, $GM$ > 2 (6 dB). The crossover frequency is
roughly the closed-loop bandwidth.

---

## See it

Margins on the Bode plot, and the $1/M_s$ circle on the Nyquist plot.
Change the gain 4 to 2 and to 6 and watch all four numbers.

```python
%matplotlib inline
from gnclab.viz_m07 import loop_plots, windup_demo
loop_plots([4.0], [1.0, 3.0, 2.0, 0.0], title="4/(s(s+1)(s+2))")
```

A saturated PI loop: the plant output cannot exceed 2. Without anti-windup
the integrator charges up while the setpoint 3 is out of reach:

```python
windup_demo()
```

---

## Do it

Implement the **Lesson 2** items: the class `PID`, `loop_margins`,
`sensitivity_peak`, `discretize`.

```python
from gnclab import check
check("m07.L2")
```

## See it — with your own code

Close your PID around a discrete plant with a saturating actuator. Compare
back-calculation and clamping with no anti-windup (`k_aw=0.0` keeps
back-calculation formally on but does nothing).

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m07_control as ctl

dt = 0.01
Ad, Bd, Cd, Dd = ctl.discretize(np.array([[-0.5]]), np.array([[1.0]]), np.eye(1), np.zeros((1, 1)), dt)
for label, kaw in [("none", 0.0), ("back-calculation", 5.0), ("clamping", None)]:
    pid = ctl.PID(2.0, 3.0, 0.0, 0.05, dt, u_min=-1, u_max=1, k_aw=kaw)
    x, ys = np.zeros(1), []
    for k in range(4000):
        r = 3.0 if k < 1500 else 1.0
        u = pid.update(r, x[0])
        x = Ad @ x + Bd[:, 0] * u
        ys.append(x[0])
    plt.plot(np.arange(4000) * dt, ys, label=label)
plt.legend(); plt.xlabel("t (s)"); plt.ylabel("y"); plt.show()
```

---

## Derive it (paper first)

**D3.** $L(s) = \omega_n^2/(s(s + 2\zeta\omega_n))$. Give the gain
crossover frequency.

**D4.** Map the pole $s = -a$ with Tustin, sample time $T$. Give $z$.

```python
from gnclab import derive
derive("m07.D3", "...")   # symbols: wn, zeta
derive("m07.D4", "...")   # symbols: a, T
```

After D3: the closed loop of this $L$ is the standard second-order system.
Compute its phase margin and compare it with the rule of thumb
$\zeta \approx PM/100$.

---

## Drill it

`gnclab drill m07.L2` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Why does the D term act on $y$ and not on $e$?
2. Your loop has $PM = 50°$ at 20 rad/s. How much extra delay does it
   tolerate? What does a 100 Hz sample-and-hold cost in phase there?
3. GM and PM both look fine, but the step response rings. What do you
   check?

## Go deeper (optional)

* Åström & Murray, "Feedback Systems": the chapters on PID control and on
  loop shaping (anti-windup and the derivative filter are treated there).
* Franklin, Powell & Emami-Naeini, "Feedback Control of Dynamic Systems":
  the chapters on frequency-response design and on digital control.
