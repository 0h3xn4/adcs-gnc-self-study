# M07 · L1 — Linear systems

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m07.L1`

**After this lesson you can:**

1. Linearise a nonlinear model about an equilibrium, analytically and by finite differences.
2. Decide stability from eigenvalues, in continuous and discrete time.
3. Get a transfer function from state space and read step-response metrics.

---

## Read

### Why linear models

Every vehicle in this course is nonlinear: a pendulum, a rigid body, a
quadrotor. Most controller design tools are linear. The bridge is the
**linearisation about an equilibrium**. Near the equilibrium, the linear
model predicts the motion well. Far from it, the model can be wrong. You
must always know which case you are in.

### Equilibrium and Jacobians

A model in state-space form is

$$ \dot{\mathbf x} = \mathbf f(\mathbf x, \mathbf u) . $$

An **equilibrium** $(\mathbf x^*, \mathbf u^*)$ satisfies
$\mathbf f(\mathbf x^*, \mathbf u^*) = 0$. Write
$\mathbf x = \mathbf x^* + \delta\mathbf x$,
$\mathbf u = \mathbf u^* + \delta\mathbf u$, and keep the first-order
Taylor terms:

$$ \delta\dot{\mathbf x} = A\,\delta\mathbf x + B\,\delta\mathbf u, \qquad A = \frac{\partial \mathbf f}{\partial \mathbf x}\Big|_*, \quad B = \frac{\partial \mathbf f}{\partial \mathbf u}\Big|_* $$

Column $j$ of $A$ is the derivative of $\mathbf f$ with respect to $x_j$.
With outputs $\mathbf y = C\mathbf x + D\mathbf u$ you have the standard
model $(A, B, C, D)$.

**Analytic Jacobians** are exact and show structure. **Finite
differences** are a fast check and work for any simulation code. A
forward difference $(f(x+h) - f(x))/h$ has an error of order $h$. A
central difference $(f(x+h) - f(x-h))/(2h)$ has an error of order $h^2$.
Round-off adds an error of order $\varepsilon_{mach}/h$. So the step size
$h$ is a trade-off. Find a good $h$ for the central difference yourself.
The grader asks for $10^{-8}$ accuracy.

### The cart-pole

A cart (mass $M$) moves on a frictionless track. A point mass $m$ sits at
the end of a massless rod of length $L$. The rod angle $\theta$ is
measured from the **upward** vertical. The input $u$ is a horizontal force
on the cart. The state is $[p,\ \theta,\ \dot p,\ \dot\theta]$.

Lagrange's equations give two coupled second-order equations. Here they
are, so that you can concentrate on the linearisation:

$$ (M+m)\ddot p + mL\cos\theta\,\ddot\theta - mL\sin\theta\,\dot\theta^2 = u $$
$$ mL\cos\theta\,\ddot p + mL^2\ddot\theta - mgL\sin\theta = 0 $$

The upright position is an equilibrium. Linearise it yourself (derivation
D1). The result has one eigenvalue in the right half-plane: the pendulum
falls without control. This model is the classic test case for a launcher
or lander: an unstable vehicle balanced by a force at its base.

### Stability from eigenvalues

The solution of $\dot{\mathbf x} = A\mathbf x$ is a sum of terms
$e^{\lambda_i t}$ (times polynomials in $t$ when eigenvalues repeat). So:

* **Asymptotically stable** if every eigenvalue has $\mathrm{Re}\,\lambda_i < 0$.
* Not asymptotically stable if one eigenvalue has $\mathrm{Re}\,\lambda_i \ge 0$.
  Eigenvalues on the imaginary axis give at best a lasting oscillation
  (marginal), and a double integrator even grows linearly.

In **discrete time**, $\mathbf x_{k+1} = A_d\mathbf x_k$ gives
$\mathbf x_k = A_d^k\mathbf x_0$. The test is $|\lambda_i| < 1$: inside the
unit circle. Do not mix the two tests up. A discrete system with
$\lambda = -0.5$ is stable. A continuous one with $\lambda = 0.5$ is not.

### Transfer functions

For a SISO system, take the Laplace transform with zero initial state:

$$ G(s) = \frac{Y(s)}{U(s)} = C\,(sI - A)^{-1}B + D . $$

The denominator is the characteristic polynomial $\det(sI - A)$, so the
poles of $G$ are eigenvalues of $A$. (Some may cancel with zeros. Then the
mode is uncontrollable or unobservable. Lesson 3 returns to this.) For the
numerator, one identity helps:

$$ C\,\mathrm{adj}(sI - A)\,B = \det(sI - A + BC) - \det(sI - A) \qquad (B\ \text{a column},\ C\ \text{a row}). $$

Check it on a $1\times 1$ case. Then use it with `np.poly`.
The DC gain is $G(0) = -CA^{-1}B + D$: the final value of a unit step,
if the system is stable.

### Step-response metrics

Requirements are often written on the step response:

* **Rise time:** time from 10 % to 90 % of the final value.
* **Overshoot:** $100\,(y_{max} - y_\infty)/y_\infty$ in percent.
* **Settling time:** time after which $y$ stays within ±2 % of $y_\infty$.

For the standard second-order system
$\omega_n^2/(s^2 + 2\zeta\omega_n s + \omega_n^2)$ with $0<\zeta<1$, the
poles are $-\zeta\omega_n \pm j\omega_n\sqrt{1-\zeta^2}$. The overshoot
depends only on $\zeta$ (derivation D2). The peak comes at
$t_p = \pi/(\omega_n\sqrt{1-\zeta^2})$. The settling time is roughly
$4/(\zeta\omega_n)$ for the 2 % band. That is an approximation from the
envelope $e^{-\zeta\omega_n t}$, not an exact result. Real systems have
more poles and zeros. So you measure the metrics on the response itself.
The grader compares your `step_metrics` with `control.step_info` from
python-control.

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

1. You linearised a model and the controller works in simulation. When does
   the linear model stop being valid? How would you check?
2. Why does a central difference beat a forward difference? Why can a
   tiny step size make things worse?
3. A discrete system has eigenvalues $-0.9$ and $0.3 \pm 0.5j$. Stable?

## Go deeper (optional)

* Franklin, Powell & Emami-Naeini, "Feedback Control of Dynamic Systems":
  the chapters on dynamic response and on state-space design.
* Åström & Murray, "Feedback Systems" (free online): the chapters on
  linear systems and on transfer functions.
