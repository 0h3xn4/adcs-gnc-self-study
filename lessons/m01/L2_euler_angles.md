# M01 · L2 — Euler angles and gimbal lock

**Read:** ~10 min · **Work:** 60–90 min · **Grader:** `gnclab check m01.L2`

**After this lesson you can:**

1. Convert between 3-2-1 Euler angles and a DCM in both directions.
2. Derive the Euler angle rates from body rates.
3. Explain gimbal lock with the rate equation and show it numerically.

---

## Read

### Three elementary rotations in a row

Euler angles describe an attitude as three successive elementary rotations,
each about an axis of the *current* (already rotated) frame. The
aerospace standard is the **3-2-1** sequence (yaw–pitch–roll):

1. yaw $\psi$ about axis 3 → intermediate frame N′
2. pitch $\theta$ about the new axis 2 → frame N″
3. roll $\phi$ about the newest axis 1 → body frame B

The chain rule from Lesson 1 gives the DCM directly:

$$ A_{BN} = R_1(\phi)\, R_2(\theta)\, R_3(\psi) $$

The first rotation is on the **right**. Multiply it out on paper once
(derivation D2). You will see that the first row and the third column are
simple. Those elements let you read the angles back: one angle from a
single element with `arcsin`, the other two with `atan2` of two elements.
Always use `atan2(y, x)`, never `arctan(y/x)`: only `atan2` keeps the
quadrant, and yaw and roll cover the full circle. Ranges:
$\psi,\phi \in (-\pi, \pi]$, $\theta \in [-\pi/2, \pi/2]$.

There are 12 valid sequences. Six are **asymmetric** (all three axes
differ, e.g. 3-2-1, 1-2-3). Six are **symmetric** (first axis = last axis,
e.g. 3-1-3, used for orbit elements). Always state the sequence: "Euler
angles" alone means nothing.

### Euler angle rates

The body rate $\boldsymbol\omega$ is the sum of the three angle rates, each
expressed in B components:

$$ \boldsymbol\omega = \begin{bmatrix}\dot\phi\\0\\0\end{bmatrix} + R_1(\phi)\begin{bmatrix}0\\\dot\theta\\0\end{bmatrix} + R_1(\phi)R_2(\theta)\begin{bmatrix}0\\0\\\dot\psi\end{bmatrix} $$

Each rate vector is rotated into B by the rotations that come *after* it.
This is a linear map $\boldsymbol\omega = M(\theta,\phi)\,[\dot\psi,\dot\theta,\dot\phi]^T$.
To propagate the angles you need its inverse (derivation D3).

### Gimbal lock

$\det M \propto \cos\theta$. At $\theta = \pm 90°$ the matrix is singular:

* The yaw axis and the roll axis line up. Only the sum (or difference) of
  yaw and roll changes the attitude. One degree of freedom is lost in the
  description.
* The inverse map contains $1/\cos\theta$. A small, finite body rate needs an
  **unbounded** Euler rate.
* `dcm_to_euler321` cannot separate $\psi$ and $\phi$. You must choose one
  (for example $\phi = 0$) and compute the other.

Gimbal lock is a property of the **description**, not of the motion. The
spacecraft does nothing special at 90 deg pitch. Asymmetric sequences lock
at ±90 deg on the middle angle. Symmetric sequences lock at 0 and 180 deg.
And it is unavoidable: **no** set of three parameters describes every
attitude without a singularity. That is the main reason flight software
uses quaternions (Lesson 3).

Euler angles stay useful for people: telemetry displays, small-angle
pointing errors, and launch vehicle attitude near a known trajectory.

---

## See it

Set pitch to 90. Then move yaw and roll. Which combination leaves the
frame unchanged?

```python
%matplotlib inline
from gnclab.viz import euler_explorer, gimbal_lock_rates
euler_explorer()
```

The same small body rate needs larger and larger Euler rates:

```python
gimbal_lock_rates()
```

---

## Do it

Implement the **Lesson 2** functions in `workspace/m01_attitude.py`:
`euler321_to_dcm`, `dcm_to_euler321`, `euler321_rates`. Reuse your
Lesson 1 functions.

```python
from gnclab import check
check("m01.L2")
```

Then show gimbal lock with **your own** code. Print `euler321_rates` for
pitch 80, 89, 89.9 and 89.99 deg with a fixed body rate:

```python
import numpy as np
from workspace import m01_attitude as att
omega = np.array([0.0, 0.05, 0.05])
for pitch in [80, 89, 89.9, 89.99]:
    rates = att.euler321_rates((0.0, np.radians(pitch), 0.5), omega)
    print(f"pitch {pitch:6.2f} deg -> Euler rates {np.degrees(rates)} deg/s")
```

---

## Derive it (paper first)

**D2.** Multiply out $R_1(\phi)R_2(\theta)R_3(\psi)$. Give the element in
row 2, column 1.

**D3.** Invert the rate equation above. Give $\dot\psi$ in terms of `theta`,
`phi`, `w1`, `w2`, `w3`.

```python
from gnclab import derive
derive("m01.D2", "...")   # symbols: psi, theta, phi
derive("m01.D3", "...")   # symbols: theta, phi, w1, w2, w3
```

---

## Drill it

`gnclab drill m01.L2` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Why does `arctan(y/x)` fail for yaw, and what does `atan2` fix?
2. At $\theta = 90°$, what can you still measure about yaw and roll?
3. Is there a set of three angles without any singularity? Why not?

## Go deeper (optional)

* M&C, Chapter 2 (Euler angles) and Chapter 3 (kinematics).
* J. Diebel, "Representing Attitude: Euler Angles, Unit Quaternions, and
  Rotation Vectors", Stanford tech report, 2006 — all 12 sequences, both
  directions, with rate equations.
