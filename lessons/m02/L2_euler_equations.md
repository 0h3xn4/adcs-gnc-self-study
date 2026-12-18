# M02 · L2 — Euler's equations and spin stability

**Read:** ~10 min · **Work:** 90–120 min · **Grader:** `gnclab check m02.L2`

**After this lesson you can:**

1. Derive Euler's equations from $d\mathbf H/dt$ in a rotating frame, with wheels.
2. Predict the polhode from $\|\mathbf H\|$ and $T$.
3. Predict spin stability for a rigid body and for a body with energy loss.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m02.L2")   # recall first: the answer and the reason come after
```

### Newton for rotation

About the CM (or an inertial point), the angular momentum changes with
the external torque (M&C Eqs. 3.53 and 3.58):

$$ \left.\frac{d\mathbf H}{dt}\right|_N = \boldsymbol\tau . $$

The derivative is taken in the **inertial** frame N: the equation holds
only in a non-rotating frame, even if the CM accelerates (M&C p. 79). But $I$ is constant
only in the **body** frame. So we need the derivative of a vector seen
from a rotating frame.

### The transport theorem

For any vector $\mathbf v$ and a frame B that turns at $\boldsymbol\omega$
relative to N:

$$ \left.\frac{d\mathbf v}{dt}\right|_N = \left.\frac{d\mathbf v}{dt}\right|_B + \boldsymbol\omega\times\mathbf v $$

(M&C §3.1.3, Eq. 3.14, written there in components). You can check it
with Module 1: differentiate $\mathbf v_N = A_{BN}^T\mathbf v_B$
and use $\dot A = -[\boldsymbol\omega\times]A$ (M&C Eq. 3.3).

### Euler's equations

With $\mathbf H = I\boldsymbol\omega$ and constant $I$ in B, the transport
theorem gives, in body components,

$$ I\dot{\boldsymbol\omega} = -\boldsymbol\omega\times(I\boldsymbol\omega) + \boldsymbol\tau . $$

These are **Euler's equations** (M&C Eqs. 3.80–3.81). With a full
(non-diagonal) $I$ you must solve a linear system for
$\dot{\boldsymbol\omega}$ ($I^{-1}$ in M&C Eq. 3.81). Dividing by the
diagonal is wrong. A simulator does not need principal axes: it can use
the full $I$ (M&C p. 84).

### Reaction wheels

Wheels store momentum $\mathbf h$ relative to the body. The total momentum
is $\mathbf H = I\boldsymbol\omega + \mathbf h$, where $I$ is the inertia
of the whole spacecraft, wheels included but not spinning. Apply the same
steps to this $\mathbf H$:

$$ I\dot{\boldsymbol\omega} = -\boldsymbol\omega\times(I\boldsymbol\omega + \mathbf h) - \dot{\mathbf h} + \boldsymbol\tau $$

(M&C Problem 3.8, p. 120). $\dot{\mathbf h}$ is the derivative seen in B.
The wheels act on the body through $-\dot{\mathbf h}$: this is how a wheel
controls attitude. **Convention note:** M&C's main text (Eqs. 3.139–3.147)
splits $\mathbf H$ differently. There, the wheel momentum is the wheel's
axial momentum relative to *inertial* space, and $I$ leaves out the wheels'
axial inertia. In that form the rate of the wheel momentum is exactly the
motor torque, and the body feels its negative (Newton's third law, M&C
p. 102). Both forms describe the same motion (M&C Problem 3.8, p. 120). The term
$\boldsymbol\omega\times\mathbf h$ couples the stored wheel momentum to
the body rate (M&C calls the $\boldsymbol\omega\times\mathbf H$ terms
gyroscopic torques, p. 112). So a wheel at constant speed still changes
the body's motion when the body turns.

```python
from gnclab import try_it
try_it("m02.euler-equations")   # quick check: the answer and the reason come after
```

### Two invariants

With $\boldsymbol\tau = 0$ (and no wheels), two quantities stay constant:

* the **angular momentum vector** in inertial space, $\mathbf H_N = A_{BN}^T I\boldsymbol\omega$,
  and so its magnitude $\|I\boldsymbol\omega\|$ (M&C Eq. 3.58, p. 85);
* the **kinetic energy** $T = \tfrac12\boldsymbol\omega^T I\boldsymbol\omega$
  (M&C Eqs. 3.75–3.77: only external torques change it for a rigid body).

Show both from Euler's equations: dot them with $I\boldsymbol\omega$ and
with $\boldsymbol\omega$. Careful: a sign error in
$\boldsymbol\omega\times I\boldsymbol\omega$ keeps **both** scalars
constant. Only the inertial **vector** $\mathbf H_N$ exposes it. The grader
uses exactly that.

### The polhode

Work in principal axes with $\mathbf H_B = (I_1\omega_1, I_2\omega_2, I_3\omega_3)$.
The two invariants are a **sphere** ($\|\mathbf H_B\| = H$) and an
**ellipsoid** ($\sum H_i^2/I_i = 2T$, M&C Eq. 3.85). $\mathbf H_B$ moves on
their intersection, a closed path on the momentum sphere (M&C Fig. 3.2).
Each such path maps to a *polhode*: the path of $\boldsymbol\omega$ on the
inertia ellipsoid $\boldsymbol\omega^T I\boldsymbol\omega = 2T$ (M&C
§3.3.3.3, p. 89). Seen in the body, the motion circles either the major
axis or the minor axis. Between the two families lie the *separatrices*.
They pass through the intermediate axis (M&C p. 87, Eqs. 3.89–3.90). The
number $H^2/(2T)$ has units of inertia and lies between $I_{min}$ and
$I_{max}$ (M&C Eq. 3.86). Compare it with one moment to know which family
you are in. Which one?

```python
from gnclab import try_it
try_it("m02.energy-momentum")   # quick check: the answer and the reason come after
```

### Spin stability

Spin at rate $\Omega$ about principal axis $s$. Add small rates on the two
other axes $j, k$. Linearise Euler's equations: products of two small
rates are dropped. You get

$$ \ddot\omega_j = -k\,\omega_j $$

with a constant $k$ (derivation D3). If $k > 0$, the perturbation
oscillates: **stable**. If $k < 0$, it grows exponentially: **unstable**.
The result: spin about the **major** or the **minor** axis is stable. Spin
about the **intermediate** axis is unstable (M&C §3.3.3.1).
Throw a tennis racket or a mobile phone with a spin about its intermediate
axis: it makes an extra half-turn flip (the *tennis-racket effect*; Van
Damme, Mardešić & Sugny 2016; Mardešić et al. 2020). Cosmonaut
V. Dzhanibekov saw the same in orbit in 1985 with a spinning wing nut that
flipped suddenly after many turns (Mardešić et al. 2020). Near the
separatrix the motion is still periodic, with a long period (M&C
pp. 95–96), so the flips repeat.

### Energy dissipation: the major-axis rule

Real spacecraft are not perfectly rigid (M&C p. 99). Fuel slosh, flexible
parts and nutation dampers dissipate kinetic energy (M&C pp. 88, 102).
Internal forces cannot change $\mathbf H$ (M&C Eq. 3.53). So the body moves
at constant $H$ and decreasing $T$. For a pure spin about axis $i$,
$T = H^2/(2I_i)$. The lowest-energy state for a given $H$ is the spin about
the **major** axis (M&C Eq. 3.86). So with dissipation **only the major
axis is stable**. A minor-axis spinner ends in a *flat spin* about an axis
perpendicular to the intended one (M&C §3.3.3.2, p. 88). Explorer 1
(launched 1 February 1958 GMT, Pilkington 1958, App. D) did exactly this.
Its flat spin is attributed to energy dissipation in its flexible wire
turnstile antennas (M&C p. 88; Pilkington 1958, App. C).

```python
from gnclab import try_it
try_it("m02.spin-stability")   # quick check: the answer and the reason come after
```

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

Type your answers, then compare with the key points: `gnclab selfcheck m02.L2`.

1. Why does a sign error in $\boldsymbol\omega\times I\boldsymbol\omega$ keep $T$ and $\|\mathbf H\|$ constant?
2. A wheel spins at constant speed. Why does it still change the body's motion?
3. Why does energy loss make the minor axis unstable, but not the major axis?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m02.L2`. It comes back at your next review.

## Go deeper (optional)

* Markley & Crassidis, §3.3.2–3.3.5 (Euler's equations, rigid-body motion, reaction wheels).
* Schaub & Junkins, "Analytical Mechanics of Space Systems": Euler's equations, polhodes and spin stability.

Full references for the citations in this lesson: `sources/m02.md`.
