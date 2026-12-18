# M07 · L1 — Linear systems

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m07.L1`

**After this lesson you can:**

1. Linearise a nonlinear model about an equilibrium, analytically and by finite differences.
2. Decide stability from eigenvalues, in continuous and discrete time.
3. Compute a transfer function from state space and read step-response metrics.

---

## Read

### Why linear models

Every vehicle in this course is nonlinear: a pendulum, a rigid body, a
quadrotor. The design tools of this module are for linear models. The
bridge is the **linearisation about an equilibrium**. The linear model
approximates the nonlinear one near the equilibrium (Åström & Murray,
*Feedback Systems*, 2nd ed., §6.4 — "FBS" below). Far from it, the model
can be wrong. You must always know which case you are in.

### Equilibrium and Jacobians

A model in state-space form is

$$ \dot{\mathbf x} = \mathbf f(\mathbf x, \mathbf u) . $$

An **equilibrium** $(\mathbf x^*, \mathbf u^*)$ satisfies
$\mathbf f(\mathbf x^*, \mathbf u^*) = 0$. Write
$\mathbf x = \mathbf x^* + \delta\mathbf x$,
$\mathbf u = \mathbf u^* + \delta\mathbf u$, and keep the first-order
Taylor terms:

$$ \delta\dot{\mathbf x} = A\,\delta\mathbf x + B\,\delta\mathbf u, \qquad A = \frac{\partial \mathbf f}{\partial \mathbf x}\Big|_*, \quad B = \frac{\partial \mathbf f}{\partial \mathbf u}\Big|_* $$

(FBS §6.4, Eqs. 6.34–6.35.)

Column $j$ of $A$ is the derivative of $\mathbf f$ with respect to $x_j$.
With outputs $\mathbf y = C\mathbf x + D\mathbf u$ you have the standard
model $(A, B, C, D)$.

**Analytic Jacobians** are exact and show structure. **Finite
differences** are a fast check and work for any simulation code. A
forward difference $(f(x+h) - f(x))/h$ has a truncation error of order
$h$. A central difference $(f(x+h) - f(x-h))/(2h)$ has a truncation error
of order $h^2$. Errors in the computed $f$ (round-off) add an error of
order $\varepsilon/h$. So the step size $h$ is a trade-off (NASA
TM-86382, 1985; Shi et al., arXiv:2110.06380, §1 and §3). Find a good $h$ for the central difference yourself.
The grader asks for $10^{-8}$ accuracy.

### The cart-pole

A cart (mass $M$) moves on a frictionless track. A point mass $m$ sits at
the end of a massless rod of length $L$. The rod angle $\theta$ is
measured from the **upward** vertical. The input $u$ is a horizontal force
on the cart. The state is $[p,\ \theta,\ \dot p,\ \dot\theta]$.

Lagrange's equations give two coupled second-order equations. Here they
are, so that you can concentrate on the linearisation. They are FBS
Eq. (3.9) with no friction, a point mass ($J = 0$) and the opposite sign
of $\theta$:

$$ (M+m)\ddot p + mL\cos\theta\,\ddot\theta - mL\sin\theta\,\dot\theta^2 = u $$
$$ mL\cos\theta\,\ddot p + mL^2\ddot\theta - mgL\sin\theta = 0 $$

The upright position is an equilibrium. Linearise it yourself (derivation
D1). The result has one eigenvalue in the right half-plane: the pendulum
falls without control. FBS (Example 3.2) calls this class *balance
systems*: the centre of mass is above a pivot and a force at the bottom
keeps it upright. A rocket is one of its examples.

```python
from gnclab import try_it
try_it("m07.linearization")   # quick check: the answer and the reason come after
```

### Stability from eigenvalues

The solution of $\dot{\mathbf x} = A\mathbf x$ is a sum of terms
$e^{\lambda_i t}$ (times polynomials in $t$ when eigenvalues repeat). So:

* **Asymptotically stable** if and only if every eigenvalue has $\mathrm{Re}\,\lambda_i < 0$
  (FBS Theorem 5.1).
* Not asymptotically stable if one eigenvalue has $\mathrm{Re}\,\lambda_i \ge 0$.
  Eigenvalues on the imaginary axis give at best a lasting oscillation
  (marginal), and a double integrator even grows linearly (FBS §5.3,
  p. 5-13; Proposition 6.3).

In **discrete time**, $\mathbf x_{k+1} = A_d\mathbf x_k$ gives
$\mathbf x_k = A_d^k\mathbf x_0$. It is stable if every $|\lambda_i| < 1$: inside the
unit circle (M&C §12.1.3, p. 436). Do not mix the two tests up. A discrete system with
$\lambda = -0.5$ is stable. A continuous one with $\lambda = 0.5$ is not.

```python
from gnclab import try_it
try_it("m07.stability")   # quick check: the answer and the reason come after
```

### Transfer functions

For a SISO system, take the Laplace transform with zero initial state:

$$ G(s) = \frac{Y(s)}{U(s)} = C\,(sI - A)^{-1}B + D . $$

The denominator is the characteristic polynomial $\det(sI - A)$, so the
poles of $G$ are eigenvalues of $A$ (FBS §9.5). (Some may cancel with
zeros. Cancellation is related to a lack of controllability or
observability: FBS Example 9.7. Lesson 3 returns to this.) For the
numerator, one identity helps (the matrix determinant lemma, Vrabel,
arXiv:1608.03207, Lemma 1 with one term):

$$ C\,\mathrm{adj}(sI - A)\,B = \det(sI - A + BC) - \det(sI - A) \qquad (B\ \text{a column},\ C\ \text{a row}). $$

Check it on a $1\times 1$ case. Then use it with `np.poly`.
The DC gain is $G(0) = -CA^{-1}B + D$: the final value of a unit step,
if the system is stable (FBS §6.3, p. 6-24).

```python
from gnclab import try_it
try_it("m07.transfer-function")   # quick check: the answer and the reason come after
```

### Step-response metrics

Requirements are often written on the step response (definitions as in
FBS §6.3, p. 6-21):

* **Rise time:** time from 10 % to 90 % of the final value.
* **Overshoot:** $100\,(y_{max} - y_\infty)/y_\infty$ in percent.
* **Settling time:** time after which $y$ stays within ±2 % of $y_\infty$.

For the standard second-order system
$\omega_n^2/(s^2 + 2\zeta\omega_n s + \omega_n^2)$ with $0<\zeta<1$, the
poles are $-\zeta\omega_n \pm j\omega_n\sqrt{1-\zeta^2}$. The overshoot
depends only on $\zeta$ (derivation D2; FBS §7.3). The peak comes at the
first zero of $\dot y$ after $t = 0$,
$t_p = \pi/(\omega_n\sqrt{1-\zeta^2})$. The settling time is roughly
$4/(\zeta\omega_n)$ for the 2 % band (FBS §7.3). That is an
approximation, not an exact result. Real systems have
more poles and zeros. So you measure the metrics on the response itself.
The grader compares your `step_metrics` with `control.step_info` from
python-control.

```python
from gnclab import try_it
try_it("m07.step-response")   # quick check: the answer and the reason come after
```

---

## See it

Move the sliders. Watch the poles and the overshoot together.

```python
%matplotlib inline
from gnclab.viz_m07 import second_order_explorer
second_order_explorer()
```

---

## Do it

Implement the **Lesson 1** functions in `workspace/m07_control.py`:
`linearize`, `cartpole_linear`, `is_stable`, `ss_to_tf`, `step_metrics`.

```python
from gnclab import check
check("m07.L1")
```

## See it — with your own code

Compare your analytic cart-pole model with your numerical linearisation of
the nonlinear equations above. Then look at the eigenvalues.

```python
import numpy as np
from workspace import m07_control as ctl

M, m, L, g = 1.0, 0.2, 0.5, 9.81

def f(x, u):
    p, th, pd, thd = x
    Mm = np.array([[M + m, m * L * np.cos(th)], [m * L * np.cos(th), m * L ** 2]])
    rhs = np.array([u[0] + m * L * np.sin(th) * thd ** 2, m * g * L * np.sin(th)])
    pdd, thdd = np.linalg.solve(Mm, rhs)
    return np.array([pd, thd, pdd, thdd])

A, B = ctl.cartpole_linear(M, m, L, g)
A_fd, B_fd = ctl.linearize(f, np.zeros(4), np.zeros(1))
print("max |A - A_fd| =", np.abs(A - A_fd).max())
print("eigenvalues:", np.linalg.eigvals(A))
print("stable?", ctl.is_stable(A))
```

Which eigenvalue makes it unstable? Predict its value from D1 before you
run the cell.

---

## Derive it (paper first)

**D1.** Linearise the cart-pole about the upright equilibrium. Give
$A_{42} = \partial\ddot\theta/\partial\theta$.

**D2.** For the standard second-order system, give the overshoot as a
fraction, as a function of `zeta`.

```python
from gnclab import derive
derive("m07.D1", "...")   # symbols: M, m, L, g
derive("m07.D2", "...")   # symbol: zeta
```

---

## Drill it

`gnclab drill m07.L1` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m07.L1`.

1. You linearised a model and the controller works in simulation. When does
   the linear model stop being valid? How would you check?
2. Why does a central difference beat a forward difference? Why can a
   tiny step size make things worse?
3. A discrete system has eigenvalues $-0.9$ and $0.3 \pm 0.5j$. Stable?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m07.L1`. It comes back at your next review.

## Go deeper (optional)

* Franklin, Powell & Emami-Naeini, "Feedback Control of Dynamic Systems":
  the chapters on dynamic response and on state-space design.
* Åström & Murray, "Feedback Systems" (free online): the chapters on
  linear systems and on transfer functions.
