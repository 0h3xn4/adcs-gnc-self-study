# M01 · L2 — Euler angles and gimbal lock

**Read:** ~10 min · **Work:** 60–90 min · **Grader:** `gnclab check m01.L2`

**After this lesson you can:**

1. Convert between 3-2-1 Euler angles and a DCM in both directions.
2. Derive the Euler angle rates from body rates.
3. Explain gimbal lock with the rate equation and show it numerically.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m01.L2")   # recall first: the answer and the reason come after
```

### Three elementary rotations in a row

Euler angles describe an attitude as three successive elementary rotations,
each about an axis of the *current* (already rotated) frame: from the initial
frame to a first intermediate frame, then to a second, then to the final
frame (M&C §2.9.6, Eq. 2.152). M&C note that the **3-2-1** sequence is often
used for the attitude of Earth-pointing spacecraft (p. 55). By convention
roll is about axis 1, pitch about axis 2 and yaw about axis 3 (M&C p. 55):

1. yaw $\psi$ about axis 3 → intermediate frame N′
2. pitch $\theta$ about the new axis 2 → frame N″
3. roll $\phi$ about the newest axis 1 → body frame B

The chain rule from Lesson 1 gives the DCM directly:

$$ A_{BN} = R_1(\phi)\, R_2(\theta)\, R_3(\psi) $$

The first rotation is on the **right**.

*Notation — read this before you open M&C.* M&C name the angles by their
order in the sequence: their first angle is $\phi$, their last is $\psi$, so
M&C's $A_{321}(\phi,\theta,\psi) = A(\mathbf e_1,\psi)A(\mathbf e_2,\theta)A(\mathbf e_3,\phi)$
(§2.9.6). This course uses the other common convention, which M&C also
mention (p. 55): roll $\phi$, pitch $\theta$, yaw $\psi$. So **our yaw
$\psi$ is M&C's $\phi$, and our roll $\phi$ is M&C's $\psi$**. Pitch
$\theta$ is the same. Multiply it out on paper once
(derivation D2). You will see that the first row and the third column are
simple. Those elements let you read the angles back: one angle from a
single element with `arcsin`, the other two with `atan2` of two elements
(M&C Eqs. 2.171–2.172). `atan2(y, x)` gives the argument of $x + iy$
(M&C p. 56), so it keeps the quadrant; `arctan(y/x)` does not. Yaw and roll
cover the full circle; M&C give them modulo $2\pi$ (p. 56). Ranges: this
course takes $\psi,\phi \in (-\pi, \pi]$, the range of `atan2`, and
$\theta \in [-\pi/2, \pi/2]$ as the principal value of the inverse sine
(M&C p. 57).

There are 12 valid sequences (M&C p. 54). Six are **asymmetric** (all three
axes differ, e.g. 3-2-1, 1-2-3; also called Tait-Bryan angles, M&C p. 55).
Six are **symmetric** (first axis = last axis, e.g. 3-1-3). M&C use 3-1-3
for spinning spacecraft and rigid-body analysis (p. 54); Vallado's orbit
element rotation $\Omega, i, \omega$ is also a 3-1-3 sequence (Vallado §2.6,
Algorithm 10, p. 119). Always state the sequence and the angle names: M&C
warn that conventions differ between sources (p. 55).

```python
from gnclab import try_it
try_it("m01.euler321")   # quick check: the answer and the reason come after
```

### Euler angle rates

The body rate $\boldsymbol\omega$ is the sum of the three angle rates, each
expressed in B components:

$$ \boldsymbol\omega = \begin{bmatrix}\dot\phi\\0\\0\end{bmatrix} + R_1(\phi)\begin{bmatrix}0\\\dot\theta\\0\end{bmatrix} + R_1(\phi)R_2(\theta)\begin{bmatrix}0\\0\\\dot\psi\end{bmatrix} $$

Each rate vector is rotated into B by the rotations that come *after* it
(M&C §3.2.5, with M&C's angle names). This
is a linear map $\boldsymbol\omega = M(\theta,\phi)\,[\dot\psi,\dot\theta,\dot\phi]^T$.
To propagate the angles you need its inverse (derivation D3; M&C §3.2.5).

### Gimbal lock

$|\det M| = |\cos\theta|$ (M&C §3.2.5). At $\theta = \pm 90°$ the matrix
is singular:

* The yaw axis and the roll axis line up. Only the sum (or difference) of
  yaw and roll is determined (M&C Eq. 2.173 and p. 58). One degree of
  freedom is lost in the description.
* The inverse map contains $1/\cos\theta$ (M&C §3.2.5). Yaw and roll rates
  become infinitely large as $\cos\theta \to 0$, unless the body rate has a
  special direction (M&C p. 75).
* `dcm_to_euler321` cannot separate $\psi$ and $\phi$. You set one of them
  to any convenient value and compute the other from the sum or difference
  (M&C pp. 57–58).

Gimbal lock comes from the **description**: the physical axes of the first
and third rotations become collinear (M&C pp. 56–58). For a strapdown
spacecraft nothing special happens at 90 deg pitch; on a real gimbaled
platform, where the angles are the gimbal angles, it is a physical problem
(M&C p. 75). Asymmetric sequences lock at ±90 deg on the middle angle;
symmetric sequences lock at 0 and 180 deg (M&C pp. 56–57). And it is
unavoidable: the rotation group has **no** global three-parameter
description without singular points (M&C p. 45, citing Stuelpnagel 1964).
M&C call the quaternion the parameterization of choice for estimation and
control because it avoids these singularities (§7.6, p. 313; Lesson 3).

Euler angles stay useful: asymmetric (Tait-Bryan) angles have useful
small-angle approximations (M&C p. 56 and §2.10, Eq. 2.185), and 3-2-1 is
a common description for Earth-pointing spacecraft (M&C p. 55).

```python
from gnclab import try_it
try_it("m01.gimbal-lock")   # quick check: the answer and the reason come after
```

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

Type your answers, then compare with the key points: `gnclab selfcheck m01.L2`.

1. Why does `arctan(y/x)` fail for yaw, and what does `atan2` fix?
2. At $\theta = 90°$, what can you still measure about yaw and roll?
3. Is there a set of three angles without any singularity? Why not?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m01.L2`. It comes back at your next review.

## Go deeper (optional)

* M&C §2.9.6 (Euler angles) and §3.2.5 (Euler angle kinematics).
* M&C Chapter 9 collects the attitude matrices of all 12 sequences
  (p. 54) and the rate matrices for them (p. 76).
* Sources for this lesson: `sources/m01.md`.
