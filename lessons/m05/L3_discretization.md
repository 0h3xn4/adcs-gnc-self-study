# M05 · L3 — From continuous to discrete models

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m05.L3`

**After this lesson you can:**

1. Discretise $F$ and $B$ with the matrix exponential (zero-order hold).
2. Compute $Q_d$ from continuous white noise with Van Loan's method.
3. Model sensor errors as white noise, random walk and Gauss–Markov processes.

---

## Read

### Why this lesson

Physics is continuous: $\dot{\mathbf x} = A\mathbf x + B\mathbf u + G\mathbf w$.
A flight computer runs a discrete filter at a fixed step $\Delta t$. You
need $F$, the input matrix and $Q$ of Lesson 2 from the continuous model.
Errors here are common and silent: a $Q$ that is wrong by a factor of
$\Delta t$ still gives a filter that runs. It is just badly tuned.

### The state transition matrix

Without input and noise, $\mathbf x(t+\Delta t) = \Phi\,\mathbf x(t)$ with

$$ \Phi = e^{A\Delta t} = I + A\Delta t + \tfrac12A^2\Delta t^2 + \dots $$

For the double integrator ($\dot p = v$, $\dot v = 0$) the series stops
after two terms. In general, use `scipy.linalg.expm`. $I + A\Delta t$ is
only a first-order approximation. In this course, $F$ of the discrete
filter is $\Phi$.

### Zero-order hold

If $\mathbf u$ is constant over the step (a "zero-order hold", as from a
DAC or a thruster command), the solution of the ODE gives

$$ \mathbf x_{k+1} = \Phi\mathbf x_k + \Gamma\mathbf u_k, \qquad \Gamma = \int_0^{\Delta t} e^{As}\,ds\;B . $$

Do not compute $\Gamma = A^{-1}(\Phi - I)B$: $A$ is often singular (every
integrator). A cleaner way: find a block matrix $M$ of size
$(n+m)\times(n+m)$ whose exponential $e^{M\Delta t}$ contains $\Phi$ and
$\Gamma$ as blocks. Hint: the augmented state $[\mathbf x;\mathbf u]$ with
$\dot{\mathbf u} = 0$ obeys a linear ODE.

### Continuous white noise

Continuous white noise $\mathbf w(t)$ has

$$ E[\mathbf w(t)] = 0,\qquad E[\mathbf w(t)\mathbf w(s)^T] = Q_c\,\delta(t-s). $$

$Q_c$ is a **power spectral density** (PSD), not a covariance. Its units
are (units of $\mathbf w$)$^2\cdot$s. Example: white acceleration noise
in m/s² has $Q_c$ in m²/s⁴·s = m²/s³.

The noise part of the solution is
$\int_0^{\Delta t}\Phi(\Delta t - s)G\mathbf w(s)\,ds$. Its covariance is

$$ Q_d = \int_0^{\Delta t} e^{As}\,G Q_c G^T\,e^{A^Ts}\,ds . $$

For small $\Delta t$, $Q_d \approx GQ_cG^T\Delta t$. This first-order
form misses the correlations that build up during the step. It is wrong
in exactly the places that matter, e.g. it gives zero position variance
for the double integrator.

### Van Loan's method

Van Loan (1978) found that one matrix exponential gives both $\Phi$ and
$Q_d$. Build

$$ M = \begin{bmatrix} -A & GQ_cG^T\\ 0 & A^T\end{bmatrix}\Delta t, \qquad e^{M} = \begin{bmatrix} E_{11} & E_{12}\\ 0 & E_{22}\end{bmatrix}. $$

One of the blocks is $\Phi^T$. Another is $\Phi^{-1}Q_d$. Find out which,
and combine them into $Q_d$. A good way: compute $e^M$ by hand for the
double integrator, where $M$ is nilpotent and the series is finite, and
compare with D5. Symmetrise the result to remove round-off.

### The constant-velocity model

A target that moves with nearly constant velocity: $\dot p = v$,
$\dot v = w$, with $w$ white acceleration noise of PSD $q$. This
"continuous white-noise acceleration" model is the workhorse of tracking.
Derive its $Q_d$ (D5 asks for one element). Do not confuse it with the
"piecewise-constant acceleration" model, which assumes one random
acceleration held constant over each step. That model gives a different
$Q_d$ (with $\Delta t^4/4$ in the corner). Both appear in textbooks.
This course uses the continuous one.

In 2-D or 3-D, the axes are independent. Order the state as
$[p_1..p_d,\;v_1..v_d]$. `np.kron` builds such block matrices.

### Sensor error models

Three building blocks describe most inertial sensor errors:

* **White noise.** A gyro with angle random walk $N$ (PSD of the rate
  noise $N^2$) gives samples that are the rate averaged over $\Delta t$.
  Their standard deviation is $N/\sqrt{\Delta t}$. Datasheets give $N$ in
  deg/√h. Divide by 60 for deg/√s.
* **Random walk.** $\dot b = w$, PSD $K^2$. The bias drifts:
  $\operatorname{var}(b(t) - b(0)) = K^2t$. Discrete:
  $b_{k+1} = b_k + w_k$ with $\operatorname{var}(w_k) = K^2\Delta t$.
* **First-order Gauss–Markov.** $\dot x = -x/\tau + w$. It is correlated
  over about $\tau$ and stays bounded. Find its stationary variance from
  $\dot P = -2P/\tau + q_c = 0$. Derive the exact discrete form yourself
  (D6): it must also hold for $\Delta t > \tau$. A common use is a bias
  that wanders but does not grow without limit.

Each one is an instance of $\dot{\mathbf x} = A\mathbf x + G\mathbf w$, so
Van Loan covers them all. The drone lab of this module builds a gyro
model from these blocks and checks it with the Allan deviation.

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

1. What are the units of $Q_c$ for white acceleration noise, and why is it
   not a covariance?
2. Why is $GQ_cG^T\Delta t$ a poor $Q_d$ for the double integrator?
3. Your filter runs at 100 Hz and you move it to 400 Hz. What happens to
   $Q_d$, and what happens to the discrete gyro noise variance?

## Go deeper (optional)

* C. F. Van Loan, "Computing Integrals Involving the Matrix Exponential",
  *IEEE Transactions on Automatic Control*, 1978.
* Simon, "Optimal State Estimation", Chapter 1 (linear systems,
  discretisation) and Chapter 4 (propagation of states and covariances).
* Crassidis & Junkins, "Optimal Estimation of Dynamic Systems", the
  sections on discrete process noise and gyro models.
