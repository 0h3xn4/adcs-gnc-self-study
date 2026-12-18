# M07 · L2 — PID and loop shaping

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m07.L2`

**After this lesson you can:**

1. Implement a discrete PID with derivative filter and anti-windup.
2. Compute gain margin, phase margin, crossover frequencies and the sensitivity peak.
3. Discretise a controller with ZOH and Tustin and state what each preserves.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m07.L2")   # recall first: the answer and the reason come after
```

### The loop and its transfer functions

Take a plant $G(s)$ and a controller $C(s)$ in a unity-feedback loop. The
**loop transfer function** is $L = CG$. Three closed-loop functions
follow:

$$ S = \frac{1}{1+L}, \qquad T = \frac{L}{1+L}, \qquad S + T = 1 . $$

$T$ maps the reference to the output. $S$ maps an output disturbance
(measurement noise added at the output) to the measured output, and the
reference to the error (FBS §12.1, Table 12.1 and Eq. 12.2). Where $|L| \gg 1$, $S$ is small:
good tracking and disturbance rejection. Where $|L| \ll 1$, $T$ is small:
sensor noise does not reach the output. *Loop shaping* means: choose $C$
so that $|L|$ is large at low frequency, small at high frequency, and
crosses 1 with enough phase margin (FBS §12.3, Fig. 12.8).

### PID

$$ u = k_p e + k_i\!\int e\,dt + k_d\,\dot e, \qquad e = r - y . $$

Three practical changes turn this textbook law into flight code (FBS
§11.4–11.5).

1. **Derivative filter.** A pure derivative has infinite gain at high
   frequency. It amplifies sensor noise. Use
   $k_d s/(\tau_d s + 1)$ instead. Its high-frequency gain is
   $k_d/\tau_d$. FBS suggests $\tau_d = (k_d/k_p)/N$ with $N$ = 5–20.
2. **Derivative on the measurement.** If the derivative acts on $e$, a
   setpoint step makes a huge spike (the *derivative kick*). Use $-y$
   instead of $e$ in the D term (setpoint weight $\gamma = 0$ in FBS
   §11.5). The response to load disturbances and noise does not change;
   only the response to the reference changes.
3. **Anti-windup.** When the actuator saturates, the integrator still
   integrates the error. The integral grows ("winds up"). When the error
   changes sign, the controller stays saturated for a long time and the
   output overshoots. Two common fixes:
   * *Back-calculation:* feed the saturation excess back into the
     integrator: $\dot I = k_i e + k_{aw}(u_{sat} - v)$, with $v$ the
     unsaturated output (FBS §11.4, Fig. 11.11; FBS suggests $k_{aw}$ as a
     multiple of $k_i$).
   * *Conditional integration:* stop integrating under a condition. FBS
     (Exercise 11.11) stops it while the error is large. The workspace uses
     another condition ("clamping"): stop while the output is saturated
     and the error pushes it further into saturation.

```python
from gnclab import try_it
try_it("m07.pid")   # quick check: the answer and the reason come after
```

### From continuous to discrete

Flight software runs at a fixed sample time $T$. You must turn $C(s)$ into
a difference equation. Common substitutions for $s$:

| Method | Substitution | Property |
| --- | --- | --- |
| Forward Euler | $s \to (z-1)/T$ | Simple. A stable $s$-pole can map outside the unit circle. |
| Backward Euler | $s \to (1-z^{-1})/T$ | Always maps stable to stable. |
| Tustin (bilinear) | $s \to \frac{2}{T}\frac{z-1}{z+1}$ | Maps the whole left half-plane onto the unit disc. Warps frequency. |
| ZOH | exact for piecewise-constant input | Maps each pole exactly: $z = e^{sT}$. |

Sources: the three substitutions are the cases $\alpha = 0$ (forward
Euler), $\alpha = 1$ (backward Euler; Chen's Table I calls it the "Euler
method") and $\alpha = 1/2$ (Tustin) of the generalised bilinear transform
$s = \frac{1}{T}\frac{z-1}{\alpha z + 1 - \alpha}$
(Chen et al., arXiv:2601.09549, §II-A, Eq. 7; Table I in §II-C). The left
half-plane maps into a disc of centre $1 - 1/(2\alpha)$ and radius
$1/(2\alpha)$; stable only for $\alpha \ge 1/2$ (§II-B, Eqs. 14–15).
ZOH: FBS §6.3, "Sampling", Eq. 6.28, p. 6-27. The eigenvalues of
$e^{AT}$ are $e^{\lambda T}$, because $e^{At}\mathbf v = e^{\lambda t}\mathbf v$
for an eigenvector $\mathbf v$ (FBS §6.2, p. 6-13).

The workspace PID uses forward Euler for the integral and backward Euler for
the derivative filter, as in FBS §11.5. Work out the difference equation of the filter
yourself. The grader compares your output with the discrete transfer
function built by python-control.

**ZOH for state space.** If $u$ is constant over a step,
$\mathbf x_{k+1} = A_d\mathbf x_k + B_d\mathbf u_k$ with

$$ A_d = e^{AT}, \qquad B_d = \int_0^T e^{A\sigma}d\sigma\; B $$

(FBS §6.3, Eq. 6.28; M&C §12.1.3). FBS gives
$B_d = A^{-1}(e^{AT} - I)B$ only "if $A$ is invertible". Do not compute it
that way: $A$ may be singular (an integrator). One matrix exponential of a block matrix gives both. Find
which block matrix.

**Tustin frequency warping.** Tustin maps the continuous frequency
$\omega_c$ to the discrete frequency $\omega_d$ with
$\omega_c = \frac{2}{T}\tan\frac{\omega_d T}{2}$. Near the Nyquist
frequency the difference is large. If one frequency matters (a notch, a
crossover), *pre-warp* it (Chen et al., arXiv:2601.09549, §II-C, Eqs. 16
and 19, give the pre-warp factor $\tan(\omega T/2)/(\omega T/2)$).

**Sampling costs phase.** The zero-order hold adds phase lag. The lag
falls as the sample rate rises, and it reduces the phase margin (NASA
report "Real time flight simulation methodology", 1976, NTRS 19760023114,
§1.0).
A pure delay $\tau$ adds a phase of $-\omega\tau$ and does not change the
gain (FBS §9.6, p. 9-35). Model the computation delay and the hold, and
check the margin of the discrete loop.

```python
from gnclab import try_it
try_it("m07.discretization")   # quick check: the answer and the reason come after
```

### Margins

Draw $L(j\omega)$ for $\omega > 0$. The closed loop is in danger when
$L(j\omega)$ comes close to $-1$.

Definitions as in FBS §10.3:

* **Phase crossover** $\omega_{pc}$: where $\angle L = -180°$. The
  **gain margin** is $GM = 1/|L(j\omega_{pc})|$, the factor the gain can
  grow before instability. In dB: $20\log_{10} GM$. The grader wants the
  factor.
* **Gain crossover** $\omega_{gc}$: where $|L| = 1$. The **phase margin**
  is $PM = 180° + \angle L(j\omega_{gc})$.
* **Delay margin:** the smallest delay that makes the loop unstable. With
  one gain crossover, a delay $\tau$ lowers the phase at $\omega_{gc}$ by
  $\omega_{gc}\tau$, so the delay margin is $PM_{rad}/\omega_{gc}$. FBS
  notes that this link to the phase margin holds for loops whose gain
  decays quickly (p. 10-17).
* **Sensitivity peak** $M_s = \max_\omega |S(j\omega)|$. Since
  $|1 + L| = |L - (-1)|$, the distance from the Nyquist curve to $-1$
  is $s_m = 1/M_s$ (the stability margin). One number covers gain and
  phase together. From FBS Eq. (10.7), $M_s = 2$ gives $GM \ge 2$ and
  $PM \ge 2\arcsin(1/4) \approx 29°$.

For an open loop with no right-half-plane poles in $L$ (poles at the
origin are allowed) and one crossing of each kind, positive margins mean a
stable closed loop (simplified Nyquist criterion, FBS Theorem 10.1). With
an unstable open loop, use the full Nyquist criterion (FBS Theorem 10.3).

FBS (p. 10-17) calls these values reasonable: $PM$ 30–60°, $GM$ 2–5,
$s_m$ 0.5–0.8 (that is, $M_s$ about 1.25–2). The gain crossover frequency
sets the bandwidth and the response time of the closed loop (FBS §12.3,
Fig. 12.8).

```python
from gnclab import try_it
try_it("m07.margins")   # quick check: the answer and the reason come after
```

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
Compute its phase margin for several $\zeta$ and plot one against the
other.

---

## Drill it

`gnclab drill m07.L2` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m07.L2`.

1. Why does the D term act on $y$ and not on $e$?
2. Your loop has $PM = 50°$ at 20 rad/s. How much extra delay does it
   tolerate? How would you find what a 100 Hz sample-and-hold costs in
   phase there?
3. GM and PM both look fine, but the step response rings. What do you
   check? (FBS Example 10.8 is such a case.)

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m07.L2`. It comes back at your next review.

## Go deeper (optional)

* Åström & Murray, "Feedback Systems": the chapters on PID control and on
  loop shaping (anti-windup and the derivative filter are treated there).
* Franklin, Powell & Emami-Naeini, "Feedback Control of Dynamic Systems":
  the chapters on frequency-response design and on digital control.
