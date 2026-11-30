# M02 · L2 — Euler's equations and spin stability

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m02.L2`

**After this lesson you can:**

1. Derive Euler's equations from $d\mathbf H/dt$ in a rotating frame, with wheels.
2. Use $\|\mathbf H\|$ and $T$ to predict the polhode.
3. Predict spin stability for a rigid body and for a body with energy loss.

---

## Read

### Newton for rotation

About the CM (or an inertial point), the angular momentum changes with
the external torque:

$$ \left.\frac{d\mathbf H}{dt}\right|_N = \boldsymbol\tau . $$

The derivative is taken in the **inertial** frame N. But $I$ is constant
only in the **body** frame. So we need the derivative of a vector seen
from a rotating frame.

### The transport theorem

For any vector $\mathbf v$ and a frame B that turns at $\boldsymbol\omega$
relative to N:

$$ \left.\frac{d\mathbf v}{dt}\right|_N = \left.\frac{d\mathbf v}{dt}\right|_B + \boldsymbol\omega\times\mathbf v . $$

You can check it with Module 1: differentiate $\mathbf v_N = A_{BN}^T\mathbf v_B$
and use $\dot A = -[\boldsymbol\omega\times]A$.

### Euler's equations

With $\mathbf H = I\boldsymbol\omega$ and constant $I$ in B, the transport
theorem gives, in body components,

$$ I\dot{\boldsymbol\omega} = -\boldsymbol\omega\times(I\boldsymbol\omega) + \boldsymbol\tau . $$

These are **Euler's equations**. With a full (non-diagonal) $I$ you must
solve a linear system for $\dot{\boldsymbol\omega}$. Dividing by the
diagonal is wrong.

### Reaction wheels

Wheels store momentum $\mathbf h$ relative to the body. The total momentum
is $\mathbf H = I\boldsymbol\omega + \mathbf h$, where $I$ is the inertia
of the whole spacecraft, wheels included but not spinning. Apply the same
steps to this $\mathbf H$:

$$ I\dot{\boldsymbol\omega} = -\boldsymbol\omega\times(I\boldsymbol\omega + \mathbf h) - \dot{\mathbf h} + \boldsymbol\tau . $$

$\dot{\mathbf h}$ is the derivative seen in B. The wheel motors push on
the body with $-\dot{\mathbf h}$: this is how a wheel controls attitude. The
term $\boldsymbol\omega\times\mathbf h$ is the **gyroscopic coupling**. A
wheel at constant speed still makes the body respond when the body turns.

### Two invariants

With $\boldsymbol\tau = 0$ (and no wheels), two quantities stay constant:

* the **angular momentum vector** in inertial space, $\mathbf H_N = A_{BN}^T I\boldsymbol\omega$,
  and so its magnitude $\|I\boldsymbol\omega\|$;
* the **kinetic energy** $T = \tfrac12\boldsymbol\omega^T I\boldsymbol\omega$.

Show both from Euler's equations: dot them with $I\boldsymbol\omega$ and
with $\boldsymbol\omega$. Careful: a sign error in
$\boldsymbol\omega\times I\boldsymbol\omega$ keeps **both** scalars
constant. Only the inertial **vector** $\mathbf H_N$ exposes it. The grader
uses exactly that.

### The polhode

Work in principal axes with $\mathbf H_B = (I_1\omega_1, I_2\omega_2, I_3\omega_3)$.
The two invariants are a **sphere** ($\|\mathbf H_B\| = H$) and an
**ellipsoid** ($\sum H_i^2/I_i = 2T$). The state moves on their
intersection: the *polhode*. Seen in the body, $\mathbf H_B$ circles
either the major axis or the minor axis. Between the two families lies the
*separatrix*. It passes through the intermediate axis. The number
$H^2/(2T)$ has units of inertia and lies between $I_{min}$ and $I_{max}$.
Compare it with one moment to know which family you are in. Which one?

### Spin stability

Spin at rate $\Omega$ about principal axis $s$. Add small rates on the two
other axes $j, k$. Linearise Euler's equations: products of two small
rates are dropped. You get

$$ \ddot\omega_j = -k\,\omega_j $$

with a constant $k$ (derivation D3). If $k > 0$, the perturbation
oscillates: **stable**. If $k < 0$, it grows exponentially: **unstable**.
The result: spin about the **major** or the **minor** axis is stable. Spin
about the **intermediate** axis is unstable. A free tennis racket, a phone
or a T-handle in orbit (the Dzhanibekov effect) flips periodically when you
spin it about its middle axis.

### Energy dissipation: the major-axis rule

Real spacecraft are not rigid. Fuel slosh, flexible booms and dampers turn
kinetic energy into heat. Internal forces cannot change $\mathbf H$. So the
body moves at constant $H$ and decreasing $T$. For a pure spin about axis
$i$, $T = H^2/(2I_i)$. The lowest-energy state for a given $H$ is the spin
about the **major** axis. So with dissipation **only the major axis is
stable**. A minor-axis spinner slowly grows its nutation and ends in a
major-axis flat spin. Explorer 1 (1958), with flexible whip antennas, did
exactly this.

---

## See it

The polhodes on the momentum sphere. Move the intermediate moment. Where
is the separatrix?

```python
%matplotlib inline
from gnclab.viz_m02 import polhode_explorer, intermediate_axis_demo
polhode_explorer()
```

The tennis-racket effect. Spin about the intermediate axis (index 1)
with a perturbation of 1e-3 rad/s. Then try index 0 (minor axis) and
index 2 (major axis).

```python
intermediate_axis_demo(axis=1)
```

---

## Do it

Implement the **Lesson 2** functions: `kinetic_energy`, `angular_momentum`,
`euler_rhs`, `spin_k`, `spin_stable`, `polhode_axis`.

```python
from gnclab import check
check("m02.L2")
```

---

## Derive it (paper first)

**D3.** Spin $W$ about principal axis 1. Linearise for small
$\omega_2, \omega_3$ and give $k$ in $\ddot\omega_2 = -k\,\omega_2$.

```python
from gnclab import derive
derive("m02.D3", "...")   # in I1, I2, I3, W
```

**D4.** Principal axes, constant wheel momentum $\mathbf h$, no external
torque. Give $\dot\omega_1$.

```python
derive("m02.D4", "...")   # in I1, I2, I3, w1, w2, w3, h1, h2, h3
```

---

## Drill it

`gnclab drill m02.L2` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Why does a sign error in $\boldsymbol\omega\times I\boldsymbol\omega$ keep $T$ and $\|\mathbf H\|$ constant?
2. A wheel spins at constant speed. Why does it still change the body's motion?
3. Why does energy loss make the minor axis unstable, but not the major axis?

## Go deeper (optional)

* Markley & Crassidis, Chapter 3 (attitude dynamics, including momentum wheels).
* Schaub & Junkins, "Analytical Mechanics of Space Systems": Euler's equations, polhodes and spin stability.
