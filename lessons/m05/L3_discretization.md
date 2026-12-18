# M05 · L3 — From continuous to discrete models

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m05.L3`

**After this lesson you can:**

1. Discretise $F$ and $B$ with the matrix exponential (zero-order hold).
2. Compute $Q_d$ from continuous white noise with Van Loan's method.
3. Model sensor errors as white noise, random walk and Gauss–Markov processes.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m05.L3")   # recall first: the answer and the reason come after
```

### Why this lesson

Physics is continuous: $\dot{\mathbf x} = A\mathbf x + B\mathbf u + G\mathbf w$.
A flight computer runs a discrete filter at a fixed step $\Delta t$
(M&C §12.1.3). You need $F$, the input matrix and $Q$ of Lesson 2 from
the continuous model. Errors here are silent: a filter with a badly
scaled $Q$ still runs. NFBP (§2.2.3, p. 17) warns that a discrete noise
covariance chosen without regard to the dynamics or the step must be
retuned whenever the step changes.

### The state transition matrix

Without input and noise, $\mathbf x(t+\Delta t) = \Phi\,\mathbf x(t)$ with

$$ \Phi = e^{A\Delta t} = I + A\Delta t + \tfrac12A^2\Delta t^2 + \dots $$

(M&C Eqs. 12.47a, 12.50). For the double integrator ($\dot p = v$,
$\dot v = 0$) $A^2 = 0$, so the series stops after two terms. In general,
use `scipy.linalg.expm`. $I + A\Delta t$ is only a first-order
approximation (M&C Eq. 6.59a; NFBP §2.2.2, Table 1). In this course, $F$ of the discrete
filter is $\Phi$.

### Zero-order hold

If $\mathbf u$ is constant over the step (a "zero-order hold", as from a
digital-to-analog converter; M&C §12.1.3, Fig. 12.2), the solution of
the ODE gives

$$ \mathbf x_{k+1} = \Phi\mathbf x_k + \Gamma\mathbf u_k, \qquad \Gamma = \int_0^{\Delta t} e^{As}\,ds\;B $$

(M&C Eqs. 12.44–12.49; the series form is Eq. 12.51).

Do not compute $\Gamma = A^{-1}(\Phi - I)B$: $A$ is often singular (every
integrator). A cleaner way: find a block matrix $M$ of size
$(n+m)\times(n+m)$ whose exponential $e^{M\Delta t}$ contains $\Phi$ and
$\Gamma$ as blocks. Hint: the augmented state $[\mathbf x;\mathbf u]$ with
$\dot{\mathbf u} = 0$ obeys a linear ODE.

```python
from gnclab import try_it
try_it("m05.zoh")   # quick check: the answer and the reason come after
```

### Continuous white noise

Continuous white noise $\mathbf w(t)$ has

$$ E[\mathbf w(t)] = 0,\qquad E[\mathbf w(t)\mathbf w(s)^T] = Q_c\,\delta(t-s) $$

(NFBP Eq. 1.5; M&C Eq. 4.32 for the gyro). $Q_c$ is a **power spectral
density** (PSD), not a covariance (NFBP p. 2). Its units are (units of
$\mathbf w$)$^2\cdot$s. Example: white acceleration noise in m/s² has
$Q_c$ in m²/s⁴·s = m²/s³ (NFBP p. 18 gives $\sqrt{q}$ in m/s$^{3/2}$).

The noise part of the solution is
$\int_0^{\Delta t}\Phi(\Delta t - s)G\mathbf w(s)\,ds$. Its covariance is

$$ Q_d = \int_0^{\Delta t} e^{As}\,G Q_c G^T\,e^{A^Ts}\,ds $$

(NFBP Eqs. 1.42, 2.44, written with $s = t_i - \tau$). For small
$\Delta t$, $Q_d \approx GQ_cG^T\Delta t$ (M&C Eq. 6.59b). This
first-order form misses the correlations that build up during the step.
For the double integrator it gives zero position variance, while the
exact $Q_d$ does not (NFBP §5.2.2).

### Van Loan's method

Van Loan (1978) found that one matrix exponential gives both $\Phi$ and
$Q_d$ (M&C §6.2.2, which cites his paper). Build

$$ M = \begin{bmatrix} -A & GQ_cG^T\\ 0 & A^T\end{bmatrix}\Delta t, \qquad e^{M} = \begin{bmatrix} E_{11} & E_{12}\\ 0 & E_{22}\end{bmatrix}. $$

One of the blocks is $\Phi^T$. Another is $\Phi^{-1}Q_d$. Find out which,
and combine them into $Q_d$. A good way: compute $e^M$ by hand for the
double integrator, where $M$ is nilpotent and the series is finite, and
compare with D5. Symmetrise the result to remove round-off. The method
assumes $A$, $G$ and $Q_c$ are constant over the step (M&C p. 251).

```python
from gnclab import try_it
try_it("m05.process-noise")   # quick check: the answer and the reason come after
```

### The constant-velocity model

A target that moves with nearly constant velocity: $\dot p = v$,
$\dot v = w$, with $w$ white acceleration noise of PSD $q$. NFBP calls
this "state noise compensation" and reports it useful in ground and
onboard orbit determination (§2.2.3.1); as a bias model it is the
"random run" (§5.2.2). Derive its $Q_d$ (D5 asks for one element). Do not
confuse it with a model that holds one random acceleration constant over
each step: NFBP Eq. 2.46 shows that this gives $\Gamma W\Gamma^T$, a
different $Q_d$ (with $\Delta t^4/4$ in the corner, from $\Gamma$ of
M&C Eq. 12.47b), and that it must be retuned when the step changes.
This course uses the continuous one.

In 2-D or 3-D, the axes are independent. Order the state as
$[p_1..p_d,\;v_1..v_d]$. `np.kron` builds such block matrices.

### Sensor error models

This lesson uses three building blocks for inertial sensor errors (the
gyro model of M&C §4.7.1 uses the first two):

* **White noise.** A gyro with angle random walk $N$ (PSD of the rate
  noise $N^2$) gives samples that are the rate averaged over $\Delta t$.
  Their variance is $N^2/\Delta t$ (M&C Eq. 4.50; Hu et al. 2026,
  Eq. 12), so the standard deviation is $N/\sqrt{\Delta t}$. Datasheets
  can give $N$ in deg/√h (Hu et al. 2026, §4). Divide by 60 for deg/√s.
* **Random walk.** $\dot b = w$, PSD $K^2$. The bias drifts:
  $\operatorname{var}(b(t) - b(0)) = K^2t$. Discrete:
  $b_{k+1} = b_k + w_k$ with $\operatorname{var}(w_k) = K^2\Delta t$
  (M&C Eqs. 4.39–4.40; NFBP Eqs. 5.13–5.15).
* **First-order Gauss–Markov.** $\dot x = -x/\tau + w$. Its correlation
  fades over the time constant $\tau$, and its variance stays bounded
  (NFBP §5.2.4). Find its stationary variance from
  $\dot P = -2P/\tau + q_c = 0$ (the scalar form of M&C Eq. 12.120).
  Derive the exact discrete form yourself (D6): it must also hold for
  $\Delta t > \tau$. NFBP recommends it as a bias model in sequential
  navigation filters, because its variance stays finite.

Each one is an instance of $\dot{\mathbf x} = A\mathbf x + G\mathbf w$, so
Van Loan covers them all. In Module 6 (L2 and the attitude-estimator
project) you build a gyro model from these blocks and check it with the
Allan deviation.

```python
from gnclab import try_it
try_it("m05.gauss-markov", "m05.sensor-noise")   # quick check: the answer and the reason come after
```

---

## See it

$Q_d$ of the constant-velocity model versus $\Delta t$: exact, the
piecewise-constant model, and the correlation between position and
velocity noise.

```python
%matplotlib inline
from gnclab.viz_m05 import discretization_demo
discretization_demo()
```

---

## Do it

Implement the **Lesson 3** functions: `discretize_zoh`, `van_loan`,
`cv_model`, `gauss_markov`.

```python
from gnclab import check
check("m05.L3")
```

## See it — with your own code

Check the stationary variance of your Gauss–Markov model by simulation,
for a step longer than $\tau$:

```python
import numpy as np
from workspace import m05_estimation as est

tau, sigma, dt = 2.0, 0.5, 3.0
phi, qd = est.gauss_markov(tau, sigma, dt)
rng = np.random.default_rng(0)
x = np.zeros(20000)
for k in range(1, x.size):
    x[k] = phi * x[k - 1] + np.sqrt(qd) * rng.standard_normal()
print("simulated std:", x[100:].std(), " expected:", sigma)
```

---

## Derive it (paper first)

**D5.** Double integrator, white acceleration with PSD `q`. Give element
(1,1) of $Q_d$.

**D6.** $\dot x = -x/\tau + w$, $w$ white with PSD `qc`. Give the exact
$q_d$ for step `dt`.

```python
from gnclab import derive
derive("m05.D5", "...")   # symbols: q, dt
derive("m05.D6", "...")   # symbols: qc, tau, dt
```

---

## Drill it

`gnclab drill m05.L3` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m05.L3`.

1. What are the units of $Q_c$ for white acceleration noise, and why is it
   not a covariance?
2. Why is $GQ_cG^T\Delta t$ a poor $Q_d$ for the double integrator?
3. Your filter runs at 100 Hz and you move it to 400 Hz. What happens to
   $Q_d$, and what happens to the discrete gyro noise variance?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m05.L3`. It comes back at your next review.

## Go deeper (optional)

* C. F. Van Loan, "Computing Integrals Involving the Matrix Exponential",
  *IEEE Transactions on Automatic Control* AC-23(3), 396–404, 1978 (as
  cited in M&C, Ch. 6, ref. 40).
* M&C §4.7.1 (gyro measurement model) and §12.1.3 (discrete-time systems).
* NFBP (NASA/TP-2018-219822) §2.2 (covariance propagation, process
  noise) and Ch. 5 (bias models: random walk, random run, Gauss–Markov).
