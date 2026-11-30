# M08 · L4 — Batch least-squares orbit determination

**Read:** ~10 min · **Work:** 3–4 h · **Grader:** `gnclab check m08.L4`

**After this lesson you can:**

1. Integrate the state transition matrix with the variational equations.
2. Linearise range and range-rate measurements.
3. Run differential correction and interpret the covariance.

---

## Read

### The problem

You have an initial guess $\mathbf x_0^*$ of the state at epoch $t_0 = 0$
(from IOD) and $m$ tracking measurements $\mathbf z_k$ at times $t_k$.
Find the state $\hat{\mathbf x}_0$ that best explains **all** of them, in
the weighted least-squares sense, and say how well you know it. This is
**batch** OD: all data at once, one estimate at epoch. (The Kalman filter
of Module 5 does the same job sequentially.)

### Measurements: range and range rate

A ground station at inertial position $\mathbf R(t)$ and velocity
$\dot{\mathbf R}(t)$ measures, with $\boldsymbol\rho = \mathbf r - \mathbf R$:

$$ \rho = |\boldsymbol\rho|, \qquad \dot\rho = \frac{\boldsymbol\rho\cdot(\mathbf v - \dot{\mathbf R})}{\rho} . $$

**Earth rotation.** In this lesson the simulation *includes* Earth
rotation: the station turns with the Earth, so $\mathbf R(t)$ and
$\dot{\mathbf R}(t) = \boldsymbol\omega_E\times\mathbf R$ change with time.
The grader gives you both in ECI at each measurement time, and you treat
them as known. A real system also models light time, the troposphere,
station biases and the Earth's precession and nutation. We ignore those.

### Linearisation

Write the true state as reference plus a small deviation:
$\mathbf x(t) = \mathbf x^*(t) + \delta\mathbf x(t)$. To first order:

$$ \delta\mathbf x(t_k) = \Phi(t_k, t_0)\,\delta\mathbf x_0, \qquad \mathbf z_k - \mathbf h(\mathbf x^*(t_k)) \approx \tilde H_k\,\delta\mathbf x(t_k) + \boldsymbol\epsilon_k $$

where $\tilde H_k = \partial\mathbf h/\partial\mathbf x$ at the reference
(a $2\times6$ matrix; derive one element in D6) and $\Phi$ is the **state
transition matrix** (STM). So each measurement links to the epoch
deviation through $H_k = \tilde H_k\,\Phi(t_k, t_0)$.

### The STM and the variational equations

For $\dot{\mathbf x} = \mathbf F(\mathbf x)$ the STM obeys

$$ \dot\Phi(t, t_0) = A(t)\,\Phi(t, t_0), \qquad \Phi(t_0, t_0) = I, \qquad A = \frac{\partial\mathbf F}{\partial\mathbf x}\Big|_{\mathbf x^*(t)} . $$

For two-body motion, $\mathbf F = [\mathbf v;\ -\mu\mathbf r/r^3]$, so

$$ A = \begin{bmatrix} 0 & I \\ G(\mathbf r) & 0 \end{bmatrix}, \qquad G = \frac{\partial}{\partial\mathbf r}\left(-\frac{\mu\mathbf r}{r^3}\right) \quad \text{(the gravity gradient; D5).} $$

Integrate the 6 state equations and the 36 STM equations **together**
(42 ODEs), because $A$ depends on the state. Test your STM against central
finite differences of the nonlinear propagation; choose the steps so that
truncation and round-off errors are both small. Two properties help to
find bugs: $\Phi(t_2,t_0) = \Phi(t_2,t_1)\Phi(t_1,t_0)$, and for two-body
motion $\Phi$ is **symplectic**: $\Phi^TJ\Phi = J$ with
$J = \begin{bmatrix}0 & I\\-I & 0\end{bmatrix}$, so $\det\Phi = 1$.

### Normal equations and differential correction

Stack all residuals $\mathbf y_k = \mathbf z_k - \mathbf h(\mathbf x^*(t_k))$.
With the measurement noise covariance $R_k$ and weight $W_k = R_k^{-1}$,
minimise $\sum_k (\mathbf y_k - H_k\delta\mathbf x_0)^TW_k(\mathbf y_k - H_k\delta\mathbf x_0)$:

$$ \Lambda = \sum_k H_k^TW_kH_k, \qquad \Lambda\,\delta\hat{\mathbf x}_0 = \sum_k H_k^TW_k\mathbf y_k . $$

$\Lambda$ is the **information matrix**. The problem is nonlinear, so
iterate: update $\mathbf x_0^* \leftarrow \mathbf x_0^* + \delta\hat{\mathbf x}_0$,
re-integrate, recompute residuals and partials, solve again. Stop when the
correction is small (or the weighted residual RMS stops changing). This is
**differential correction**. If the first guess is far off, the
linearisation fails and the iteration can diverge.

### Covariance and its meaning

If the noise is zero-mean Gaussian with covariance $R_k$ and the model is
right, the estimate error has covariance

$$ P_0 = \Lambda^{-1} . $$

Two checks tell you whether to believe $P_0$:

* **Normalised residuals.** With
  $\text{rms} = \sqrt{\frac{1}{2m}\sum_k \mathbf y_k^TW_k\mathbf y_k}$ after
  convergence, rms near 1 means the residuals match the assumed noise.
  Much larger: a model error or optimistic sigmas. Much smaller:
  pessimistic sigmas.
* **Consistency in simulation.** Repeat the OD with new noise draws. The
  normalised estimation error squared,
  $\epsilon = \mathbf e^TP_0^{-1}\mathbf e$ with
  $\mathbf e = \hat{\mathbf x}_0 - \mathbf x_{0,true}$, follows a
  $\chi^2$ distribution with 6 degrees of freedom (mean 6). This is the
  NEES test of Module 5. It is how you check **covariance realism**.

A covariance is only as good as the models behind it. Leave out drag in
LEO, and $P_0$ will look excellent while the prediction drifts by km.

### Observability, briefly

One short pass from one station leaves some directions of $\delta\mathbf x_0$
weakly determined: $\Lambda$ is nearly singular. More stations, longer
arcs and both range and range rate improve it. The eigenvectors of
$P_0$ with the largest eigenvalues show the weak directions; often they
are along-track.

---

## See it

Range, range rate and elevation of the passes of a LEO satellite over
one station during 12 hours. Count the passes and note how short they are.

```python
%matplotlib inline
from gnclab.viz_m08 import pass_geometry
pass_geometry()
```

---

## Do it

Implement the **Lesson 4** functions: `gravity_gradient`,
`propagate_with_stm`, `range_rangerate`, `range_rangerate_partials`,
`batch_ls`. Here you may use `scipy.integrate.solve_ivp` as your
integrator (or your own RK4).

```python
from gnclab import check
check("m08.L4")
```

The project of this module asks you to simulate your own tracking data
and run this OD on it. Before that, predict: with one station only, which
direction of $\delta\mathbf x_0$ is weakest? You will check it with the
largest eigenvector of $P_0$.

---

## Derive it (paper first)

**D5.** For $\mathbf a = -\mu\mathbf r/r^3$, $\mathbf r = [x, y, z]$,
give $\partial a_x/\partial x$.

**D6.** Station fixed. Give $\partial\dot\rho/\partial(dx)$, where
$[dx, dy, dz]$ and $[dvx, dvy, dvz]$ are relative position and velocity.

```python
from gnclab import derive
derive("m08.D5", "...")   # symbols: mu, x, y, z
derive("m08.D6", "...")   # symbols: dx, dy, dz, dvx, dvy, dvz
```

---

## Drill it

`gnclab drill m08.L4` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Why must the state and the STM be integrated together?
2. Your final normalised rms is 4. Name three possible causes.
3. What does $P_0$ **not** contain, and why does that matter for a
   conjunction warning?

## Go deeper (optional)

* Tapley, Schutz & Born, "Statistical Orbit Determination" (the standard
  reference for the batch processor and the STM).
* Crassidis & Junkins, "Optimal Estimation of Dynamic Systems",
  Chapter 1 (least squares).
* Vallado, Chapter 10 (estimation, differential correction).
