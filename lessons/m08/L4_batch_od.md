# M08 · L4 — Batch least-squares orbit determination

**Read:** ~10 min · **Work:** 3–4 h · **Grader:** `gnclab check m08.L4`

**After this lesson you can:**

1. Integrate the state transition matrix with the variational equations.
2. Linearise range and range-rate measurements.
3. Run differential correction and interpret the covariance.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m08.L4")   # recall first: the answer and the reason come after
```

### The problem

You have an initial guess $\mathbf x_0^*$ of the state at epoch $t_0 = 0$
(from IOD) and $m$ tracking measurements $\mathbf z_k$ at times $t_k$.
Find the state $\hat{\mathbf x}_0$ that best explains **all** of them, in
the weighted least-squares sense, and say how well you know it. This is
**batch** OD: all data at once, one estimate at epoch (Vallado §10.3–10.4).
(The Kalman filter of Module 5 processes the data sequentially; Vallado
§10.6.)

### Measurements: range and range rate

A ground station at inertial position $\mathbf R(t)$ and velocity
$\dot{\mathbf R}(t)$ measures, with $\boldsymbol\rho = \mathbf r - \mathbf R$:

$$ \rho = |\boldsymbol\rho|, \qquad \dot\rho = \frac{\boldsymbol\rho\cdot(\mathbf v - \dot{\mathbf R})}{\rho} $$

(Vallado Algorithm 26, p. 260).

**Earth rotation.** In this lesson the simulation *includes* Earth
rotation: the station turns with the Earth, so $\mathbf R(t)$ and
$\dot{\mathbf R}(t) = \boldsymbol\omega_E\times\mathbf R$ (Vallado Eq. 6-14) change with time.
The grader gives you both in ECI at each measurement time, and you treat
them as known. A real system also models signal delays in the
ionosphere and troposphere (Vallado §4.2.1), sensor biases and site
errors (Vallado pp. 827–828: "Sensor Modeling" in §10.8.5, and §10.8.6),
and the full Earth-orientation transformation with precession and
nutation (Vallado §3.7). We ignore those.

### Linearisation

Write the true state as reference plus a small deviation:
$\mathbf x(t) = \mathbf x^*(t) + \delta\mathbf x(t)$. To first order:

$$ \delta\mathbf x(t_k) = \Phi(t_k, t_0)\,\delta\mathbf x_0, \qquad \mathbf z_k - \mathbf h(\mathbf x^*(t_k)) \approx \tilde H_k\,\delta\mathbf x(t_k) + \boldsymbol\epsilon_k $$

where $\tilde H_k = \partial\mathbf h/\partial\mathbf x$ at the reference
(a $2\times6$ matrix; derive one element in D6) and $\Phi$ is the **state
transition matrix** (STM). So each measurement links to the epoch
deviation through $H_k = \tilde H_k\,\Phi(t_k, t_0)$ (Vallado §10.4.1,
Eq. 10-16, where $\Phi$ is called the error state transition matrix).

### The STM and the variational equations

For $\dot{\mathbf x} = \mathbf F(\mathbf x)$ the STM obeys (Vallado §10.6,
Eqs. 10-25 to 10-27)

$$ \dot\Phi(t, t_0) = A(t)\,\Phi(t, t_0), \qquad \Phi(t_0, t_0) = I, \qquad A = \frac{\partial\mathbf F}{\partial\mathbf x}\Big|_{\mathbf x^*(t)} . $$

For two-body motion, $\mathbf F = [\mathbf v;\ -\mu\mathbf r/r^3]$, so

$$ A = \begin{bmatrix} 0 & I \\ G(\mathbf r) & 0 \end{bmatrix}, \qquad G = \frac{\partial}{\partial\mathbf r}\left(-\frac{\mu\mathbf r}{r^3}\right) \quad \text{(the gravity gradient; D5).} $$

Integrate the 6 state equations and the 36 STM equations **together**
(42 ODEs), because $A$ depends on the state (Vallado p. 780: the STM is
often integrated along with the equations of motion; §10.7 for the
partial derivatives). Test your STM against central finite differences of
the nonlinear propagation; choose the steps so that truncation and
round-off errors are both small. Two properties help to find bugs:
$\Phi(t_2,t_0) = \Phi(t_2,t_1)\Phi(t_1,t_0)$ (Vallado p. 780), and the
STM of a Hamiltonian flow (two-body motion in $[\mathbf r, \mathbf v]$
per unit mass is one) is **symplectic**: $\Phi^TJ\Phi = J$ with
$J = \begin{bmatrix}0 & I\\-I & 0\end{bmatrix}$, so $\det\Phi = 1$
(Cunningham, Margolis & Woffinden, AAS 26-795, NTRS 20260005716,
Eqs. 9–11).

```python
from gnclab import try_it
try_it("m08.od-models")   # quick check: the answer and the reason come after
```

### Normal equations and differential correction

Stack all residuals $\mathbf y_k = \mathbf z_k - \mathbf h(\mathbf x^*(t_k))$.
With the measurement noise covariance $R_k$ and weight $W_k = R_k^{-1}$,
minimise $\sum_k (\mathbf y_k - H_k\delta\mathbf x_0)^TW_k(\mathbf y_k - H_k\delta\mathbf x_0)$:

$$ \Lambda = \sum_k H_k^TW_kH_k, \qquad \Lambda\,\delta\hat{\mathbf x}_0 = \sum_k H_k^TW_k\mathbf y_k $$

(Vallado Eq. 10-14, written there as $A^TWA$).

$\Lambda$ is the **information matrix**. The problem is nonlinear, so
iterate: update $\mathbf x_0^* \leftarrow \mathbf x_0^* + \delta\hat{\mathbf x}_0$,
re-integrate, recompute residuals and partials, solve again. Stop when the
correction is small (or the weighted residual RMS stops changing; Vallado
prefers the RMS test, Eq. 10-13). This is **differential correction**
(Vallado §10.3). If the first guess is far off, the iteration can diverge
or converge to a wrong solution (Vallado p. 756).

### Covariance and its meaning

If the noise model and the dynamics model are right, the estimate error
has covariance

$$ P_0 = \Lambda^{-1} $$

(Vallado Eq. 10-14 and p. 757: these values are accurate only if the
models match reality).

Two checks tell you whether to believe $P_0$:

* **Normalised residuals.** With
  $\text{rms} = \sqrt{\frac{1}{2m}\sum_k \mathbf y_k^TW_k\mathbf y_k}$ (Vallado's
  weighted RMS, p. 768) after convergence, rms near 1 means the residuals
  match the assumed noise (each residual divided by its sigma; compare
  Vallado's residual/sigma plots, §10.8.2).
  Much larger: a model error or optimistic sigmas. Much smaller:
  pessimistic sigmas.
* **Consistency in simulation.** Repeat the OD with new noise draws. The
  normalised estimation error squared,
  $\epsilon = \mathbf e^TP_0^{-1}\mathbf e$ with
  $\mathbf e = \hat{\mathbf x}_0 - \mathbf x_{0,true}$, follows a
  $\chi^2$ distribution with 6 degrees of freedom (mean 6) if the
  estimator is consistent. This is the NEES test of Module 5 (Chen et al.,
  "Weak in the NEES?", arXiv:1807.08855, Eq. 18). It is how you check
  **covariance realism**.

A covariance is only as good as the models behind it (Vallado p. 757).
Even a perfect epoch state degrades over time through force-model errors
(Vallado §10.8.4), and drag-model uncertainty is a known problem in LEO
(Vallado §10.8.1, consider parameters).

```python
from gnclab import try_it
try_it("m08.lsq")   # quick check: the answer and the reason come after
```

### Observability, briefly

The covariance shows how the type, amount, quality and distribution of
the data determine the state (Vallado p. 757). Too little data, or too
short a fit span, leaves some directions of $\delta\mathbf x_0$ weakly
determined: $\Lambda$ is nearly singular (compare Vallado pp. 816, 825).
The eigenvectors of $P_0$ with the largest eigenvalues show the weak
directions; as a general rule the longest error axis lies along-track
(Vallado p. 772).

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

Type your answers, then compare with the key points: `gnclab selfcheck m08.L4`.

1. Why must the state and the STM be integrated together?
2. Your final normalised rms is 4. Name three possible causes.
3. What does $P_0$ **not** contain, and why does that matter for a
   conjunction warning?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m08.L4`. It comes back at your next review.

## Go deeper (optional)

* Tapley, Schutz & Born, "Statistical Orbit Determination" (the standard
  reference for the batch processor and the STM).
* Crassidis & Junkins, "Optimal Estimation of Dynamic Systems",
  Chapter 1 (least squares).
* Vallado, Chapter 10 (estimation, differential correction).
