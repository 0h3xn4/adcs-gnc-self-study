# M07 · L3 — State feedback

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m07.L3`

**After this lesson you can:**

1. Test controllability and place poles with Ackermann's formula.
2. Design an LQR from the Riccati equation and add integral action.
3. Build an observer-based output feedback and use the separation principle.

---

## Read

### State feedback

PID uses one measured output. If you know the whole state $\mathbf x$, you
can feed all of it back:

$$ \mathbf u = -K\mathbf x \quad\Longrightarrow\quad \dot{\mathbf x} = (A - BK)\,\mathbf x . $$

The closed-loop poles are the eigenvalues of $A - BK$. Note the sign
convention: $u = -Kx$. Many libraries use it. Some papers use $u = +Kx$.

### Controllability

Can $K$ move every eigenvalue? Only if the input reaches every mode. The
test uses the **controllability matrix**

$$ W_c = \begin{bmatrix} B & AB & A^2B & \cdots & A^{n-1}B \end{bmatrix} . $$

$(A, B)$ is controllable if and only if $\mathrm{rank}\,W_c = n$. Then the
poles of $A - BK$ can be placed anywhere (complex poles in conjugate
pairs). If a mode is uncontrollable, its eigenvalue stays in $A - BK$ for
every $K$. If that mode is unstable, no state feedback helps.

In practice, rank is not a yes/no question. A nearly singular $W_c$ means
"controllable on paper, but only with huge gains."

### Pole placement (one input)

For one input, $K$ is unique. **Ackermann's formula** gives it:

$$ K = \begin{bmatrix} 0 & \cdots & 0 & 1 \end{bmatrix} W_c^{-1}\, \alpha_c(A), $$

where $\alpha_c(s) = s^n + a_{n-1}s^{n-1} + \dots + a_0$ is the desired
characteristic polynomial and $\alpha_c(A)$ the same polynomial evaluated
with the matrix $A$ (Horner's scheme, with $I$ for the constant). It is
fine for small $n$ and for learning. Production code uses numerically
better methods (for example `scipy.signal.place_poles`).

Pole placement answers "where", not "how much effort". Fast poles need
large gains, which saturate actuators and amplify noise.

### LQR

The **linear-quadratic regulator** chooses $K$ by an optimisation instead:

$$ \min_{\mathbf u}\ J = \int_0^\infty \left(\mathbf x^T Q\,\mathbf x + \mathbf u^T R\,\mathbf u\right)dt, \qquad Q \succeq 0,\ R \succ 0 . $$

$Q$ penalises state errors. $R$ penalises control effort. The optimal law
is $\mathbf u = -K\mathbf x$ with

$$ K = R^{-1}B^TP, \qquad A^TP + PA - PBR^{-1}B^TP + Q = 0 . $$

The second equation is the **continuous algebraic Riccati equation**
(CARE). It has several solutions; you need the one that makes
$A - BK$ stable. `scipy.linalg.solve_continuous_are` returns it. Derive
the scalar case on paper (D5). You will see that the closed-loop pole does
not depend on the sign of $a$: LQR stabilises an unstable plant without
any special effort.

**The cost of any stabilising gain.** For a fixed stable $A_{cl} = A - BK$
the cost from $\mathbf x_0$ is $\mathbf x_0^T P_K\mathbf x_0$, where $P_K$
solves a **Lyapunov equation**:

$$ A_{cl}^T P_K + P_K A_{cl} + Q + K^TRK = 0 . $$

Verify this yourself: differentiate $\mathbf x^TP_K\mathbf x$ along the
closed-loop motion. With this you can compare any two controllers on the
same cost.

**Choosing Q and R.** A good start is *Bryson's rule*:
$Q_{ii} = 1/x_{i,max}^2$, $R_{jj} = 1/u_{j,max}^2$, where the maxima are
the values you can accept. Then iterate with simulations.

**Robustness.** For one input with full state feedback (and diagonal
weights), LQR guarantees a gain margin from $1/2$ to $\infty$ and at least
$60°$ phase margin at the plant input. Pole placement guarantees nothing.

### Integral action

State feedback alone leaves a steady-state error for constant
disturbances. Add an integrator state per output:

$$ \dot{\mathbf z} = \mathbf y - \mathbf r = C\mathbf x - \mathbf r . $$

Design LQR on the augmented state $[\mathbf x;\ \mathbf z]$. Write the
augmented $A_a$ and $B_a$ yourself. The control is
$\mathbf u = -K_x\mathbf x - K_i\mathbf z$. At any stable steady state
$\dot{\mathbf z} = 0$, so $\mathbf y = \mathbf r$ exactly, whatever the
constant disturbance.

### Observers and the separation principle

Usually you measure $\mathbf y = C\mathbf x$, not $\mathbf x$. An
**observer** estimates the state:

$$ \dot{\hat{\mathbf x}} = A\hat{\mathbf x} + B\mathbf u + L(\mathbf y - C\hat{\mathbf x}) . $$

The error $\mathbf e = \mathbf x - \hat{\mathbf x}$ obeys
$\dot{\mathbf e} = (A - LC)\,\mathbf e$. Choosing $L$ is pole placement
for the pair $(A^T, C^T)$: the eigenvalues of $A - LC$ equal those of
$A^T - C^TL^T$. This is **duality**. It works if $(A, C)$ is observable.

Now feed back the estimate: $\mathbf u = -K\hat{\mathbf x}$. In the
coordinates $[\mathbf x;\ \mathbf e]$ the closed loop is block-triangular.
So its $2n$ eigenvalues are those of $A - BK$ together with those of
$A - LC$: the **separation principle**. You design $K$ and $L$
independently. A common choice: observer poles 2–5 times faster than the
controller poles.

The Kalman filter of Modules 5–6 is exactly such an observer with an
optimal, time-varying $L$. LQR + Kalman filter = LQG. Warning: separation
guarantees stability for the nominal model, not robustness. LQG has no
guaranteed margins. Check them at the plant input.

---

## See it

LQR trade-off on a double integrator ($\ddot x = u$). Each curve uses a
different control weight $R$. Small $R$: fast but large $u$.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
import control

A = np.array([[0.0, 1.0], [0.0, 0.0]]); B = np.array([[0.0], [1.0]])
t = np.linspace(0, 10, 1000)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
for R in [0.01, 0.1, 1.0, 10.0]:
    K, _, _ = control.lqr(A, B, np.diag([1.0, 0.0]), [[R]])
    sys = control.ss(A - B @ K, np.zeros((2, 1)), np.vstack([np.eye(2)[0], -K]), np.zeros((2, 1)))
    resp = control.initial_response(sys, t, X0=[1.0, 0.0])
    ax[0].plot(t, resp.outputs[0], label=f"R = {R}")
    ax[1].plot(t, resp.outputs[1])
ax[0].set(title="x(t) from x = 1", xlabel="t (s)"); ax[0].legend()
ax[1].set(title="u(t) = -K x", xlabel="t (s)")
plt.show()
```

---

## Do it

Implement the **Lesson 3** functions: `ctrb`, `place_siso`, `lqr`,
`lqr_cost`, `lqi`, `observer_gain`, `observer_closed_loop`.

```python
from gnclab import check
check("m07.L3")
```

## See it — with your own code

Balance the cart-pole of Lesson 1 with your LQR, measuring only the cart
position. Use your observer. Start with an estimate error.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import expm
from workspace import m07_control as ctl

A, B = ctl.cartpole_linear(1.0, 0.2, 0.5)
C = np.array([[1.0, 0.0, 0.0, 0.0]])          # measure the cart position only
K, P = ctl.lqr(A, B, np.diag([10.0, 10.0, 1.0, 1.0]), np.eye(1))
L = ctl.observer_gain(A, C, 3 * np.linalg.eigvals(A - B @ K))
Acl = ctl.observer_closed_loop(A, B, C, K, L)
z0 = np.r_[0.0, 0.1, 0.0, 0.0, np.zeros(4)]
t = np.linspace(0, 6, 600)
Z = np.array([expm(Acl * tk) @ z0 for tk in t])
plt.plot(t, Z[:, 1], label="theta"); plt.plot(t, Z[:, 5], "--", label="theta_hat")
plt.plot(t, Z[:, 0], label="p"); plt.legend(); plt.xlabel("t (s)"); plt.show()
```

Now change $C$ to "rod angle only". What does `observer_gain` do, and why?
Answer on paper before you run it.

---

## Derive it (paper first)

**D5.** Scalar LQR: $\dot x = ax + bu$ ($b>0$), cost
$\int(qx^2 + ru^2)\,dt$. Give $K$.

```python
from gnclab import derive
derive("m07.D5", "...")   # symbols: a, b, q, r
```

---

## Drill it

`gnclab drill m07.L3` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Pole placement and LQR both give a $K$. Name two reasons to prefer LQR.
2. Why does integral action remove the steady-state error for any
   constant disturbance?
3. The separation principle holds. Why can the loop still be fragile?

## Go deeper (optional)

* Åström & Murray, "Feedback Systems": the chapters on state feedback and
  on output feedback.
* Franklin, Powell & Emami-Naeini, "Feedback Control of Dynamic Systems":
  the chapter on state-space design (Ackermann, LQR, estimators).
* J. C. Doyle, "Guaranteed margins for LQG regulators", *IEEE Transactions
  on Automatic Control*, 1978 — a one-page paper with a famous abstract.
