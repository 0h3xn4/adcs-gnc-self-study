# M02 · L3 — Axisymmetric torque-free motion

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m02.L3`

**After this lesson you can:**

1. Solve the axisymmetric torque-free problem in closed form.
2. Give nutation rate (with sign), precession rate and nutation angle.
3. Explain gyroscopic stiffness with $d\mathbf H/dt = \boldsymbol\tau$.

---

## Read

### Why this case

Most bodies have no closed-form solution. The **axisymmetric** body does.
Spin-stabilised satellites, upper stages, spinning re-entry vehicles and
momentum wheels are all (nearly) axisymmetric. The closed form is also the
best test for your numerical simulator in Lesson 4 and in the project.

### Set-up and conventions

Body axis $\mathbf b_3$ is the symmetry axis. In principal axes

$$ I = \operatorname{diag}(I_t,\; I_t,\; I_a), $$

with $I_t$ the **transverse** and $I_a$ the **axial** moment. The body is
*oblate* (disk-like) if $I_a > I_t$, and *prolate* (rod-like) if
$I_a < I_t$. No external torque.

### Motion seen in the body

Write Euler's equations for this $I$. The third equation gives
$\dot\omega_3 = 0$: the axial rate is constant. The first two equations
are linear in $(\omega_1, \omega_2)$ with constant coefficients:

$$ \dot\omega_1 = -\lambda\,\omega_2, \qquad \dot\omega_2 = \lambda\,\omega_1 . $$

So the transverse rate $\boldsymbol\omega_\perp = (\omega_1, \omega_2)$
keeps its length and turns about $\mathbf b_3$ at the constant rate
$\lambda$, the **body nutation rate**. Find $\lambda$ yourself (D5).

**Sign convention.** $\lambda > 0$ means $\boldsymbol\omega_\perp$ turns
right-handed about $+\mathbf b_3$, seen in the body frame. With this
convention $\lambda$ has the sign of $\omega_3$ for an oblate body and the
opposite sign for a prolate body. Other texts define the nutation rate as
a magnitude, or with the opposite sign. Always state your convention.

### Motion seen in inertial space

$\mathbf H$ is fixed in N. $\mathbf b_3$, $\boldsymbol\omega$ and
$\mathbf H$ always lie in one plane. Show this: write $\mathbf H$ and
$\boldsymbol\omega$ in body components and compare them. So you can split
the angular velocity into two parts:

$$ \boldsymbol\omega = \dot\phi\,\hat{\mathbf h} + \dot\psi\,\mathbf b_3 , $$

with $\hat{\mathbf h} = \mathbf H/\|\mathbf H\|$ and both rates constant.
The body turns about the fixed $\hat{\mathbf h}$ at the **inertial
precession rate** $\dot\phi$ (D6). At the same time it turns about its own
symmetry axis at $\dot\psi$. Relate $\dot\psi$ to $\lambda$ yourself.

The **nutation angle** $\theta$ is the angle between $\mathbf b_3$ and
$\mathbf H$. It is constant:

$$ \cos\theta = \frac{I_a\,\omega_3}{\|\mathbf H\|}. $$

It is **not** the angle between $\boldsymbol\omega$ and $\mathbf b_3$. The
two angles differ in general. With $\omega_3 < 0$, $\theta$ is
larger than 90 deg. Use a function that gets the quadrant right.

Geometrically: a *body cone* (around $\mathbf b_3$) rolls without
slipping on a *space cone* (around $\mathbf H$). The contact line is
$\boldsymbol\omega$.

### The closed-form attitude

Both rotations have constant rates about axes that are fixed in their own
frames: $\hat{\mathbf h}$ is fixed in N, $\mathbf b_3$ is fixed in B. So
the attitude at time $t$ is a product of **three** rotations: one about
$\mathbf b_3$ by $\dot\psi t$, the initial attitude, and one about
$\hat{\mathbf h}_N$ by $\dot\phi t$. You must find the **order**. Use
Module 1: $\dot A = -[\boldsymbol\omega\times]A$, and check that your
product gives $\boldsymbol\omega = \dot\phi\,\hat{\mathbf h}_B + \dot\psi\,\mathbf b_3$.
A good tool: the derivative of $R(\mathbf e, \alpha(t))$ for a fixed axis
$\mathbf e$ is $-\dot\alpha[\mathbf e\times]R$, and
$[(A\mathbf v)\times] = A[\mathbf v\times]A^T$.

The grader compares your closed form with a numerical integration over
1000 s. An error in the order of the rotations shows at once.

### Gyroscopic stiffness

With a torque, $\dot{\mathbf H} = \boldsymbol\tau$ (inertial derivative). A
torque perpendicular to $\mathbf H$ does not change $\|\mathbf H\|$. It
turns $\mathbf H$ at the rate $\|\boldsymbol\tau\|/\|\mathbf H\|$, **at 90
deg to the push**. A large $\mathbf H$ makes the spin axis stiff against
disturbance torques. Spin-stabilised spacecraft and momentum-bias wheels
use this for passive pointing of one axis. The cost: you need large torques
or long times to move that axis on purpose.

---

## See it

The body cone and the space cone. Compare an oblate and a prolate body.
Which way does $\mathbf b_3$ go around $\mathbf H$? Which way does
$\boldsymbol\omega$ go around $\mathbf b_3$ in the body?

```python
%matplotlib inline
from gnclab.viz_m02 import nutation_cones
nutation_cones(It=10.0, Ia=14.0)   # oblate
nutation_cones(It=10.0, Ia=4.0)    # prolate
```

---

## Do it

Implement the **Lesson 3** functions: `nutation_rate`, `precession_rate`,
`nutation_angle`, `axisym_omega`, `axisym_attitude`. You may import your
quaternion functions from Module 1.

```python
from gnclab import check
check("m02.L3")
```

---

## Derive it (paper first)

**D5.** Give the signed body nutation rate $\lambda$, with
$\dot\omega_1 = -\lambda\omega_2$ and $\dot\omega_2 = \lambda\omega_1$.

```python
from gnclab import derive
derive("m02.D5", "...")   # in It, Ia, w3
```

**D6.** Transverse rate magnitude $w_t$, axial rate $w_3$. Give the
inertial precession rate $\dot\phi$.

```python
derive("m02.D6", "...")   # in It, Ia, wt, w3
```

---

## Drill it

`gnclab drill m02.L3` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Why are $\mathbf b_3$, $\boldsymbol\omega$ and $\mathbf H$ always coplanar?
2. For an oblate spinner, which is larger: the angle ($\boldsymbol\omega$, $\mathbf b_3$) or the angle ($\mathbf H$, $\mathbf b_3$)?
3. A thruster pushes on a spinning stage for 2 s. In which direction does the spin axis move?

## Go deeper (optional)

* Markley & Crassidis, Chapter 3 (attitude dynamics).
* Schaub & Junkins, "Analytical Mechanics of Space Systems": torque-free rigid-body motion.
* Wie, "Space Vehicle Dynamics and Control": spinning spacecraft.
