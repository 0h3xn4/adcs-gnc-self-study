# M10 · L1 — The 6-DOF quadrotor model

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m10.L1`

**After this lesson you can:**

1. Write the 13-state rigid-body model of a quadrotor in NED/FRD with a quaternion.
2. Build the quad-X mixer from rotor positions and spin directions.
3. Verify a simulator with equilibria, free fall, conservation laws and convergence order.

---

## Read

### Why one more simulator

Modules 2, 7 and 9 each used a piece of the vehicle: rotation only, a
linear plant, a point mass. Real GNC software is tested against **one**
model that has all six degrees of freedom at once. Translation and
rotation couple: to move north, the vehicle must first tilt. This module
builds that model, closes all loops around it (Lesson 2), moves the inner
loop to C (Lesson 3), and proves with statistics that the whole system
meets its requirements (Lesson 4). The vehicle is the quadrotor of your
drone track (`hardware/drone.md`).

### Frames: write them down first

Most 6-DOF bugs are frame bugs. This module uses the aerospace standard:

* **World frame N = NED:** $x$ north, $y$ east, $z$ **down**. Gravity is
  $+g\,\mathbf e_3$. Altitude is $h = -z$, so "1 m up" is $z = -1$.
* **Body frame B = FRD:** $x$ forward, $y$ right, $z$ down, origin at the
  centre of mass (CoM).
* **Attitude:** $q = q_{BN}$, scalar last, $A(q) = A_{BN}$ passive, the M&C
  product (Module 1). $\boldsymbol\omega$ is the rate of B relative to N,
  in B.

Robotics code (ROS) uses ENU/FLU instead. Both are fine. A sign error at
the interface between them is not. Every function in your workspace
states its frames.

### The state and the equations

The state has 13 numbers:

$$ \mathbf x = [\,\mathbf p_N,\;\mathbf v_N,\;q_{BN},\;\boldsymbol\omega_B\,] \quad (3 + 3 + 4 + 3). $$

Position and velocity of the CoM are in N. Newton's law is simplest in an
inertial frame, so write it there:

$$ \dot{\mathbf p} = \mathbf v, \qquad \dot{\mathbf v} = g\,\mathbf e_3 + \frac1m\,\mathbf F_N . $$

The rotors push along $-\mathbf z_B$, so the thrust force is
$\mathbf F_B = [0, 0, -T]^T$ in body components. You have $A_{BN}$. Which
way must you rotate $\mathbf F_B$ to get $\mathbf F_N$? Decide it
yourself; the grader has a test for the wrong direction.

The rotation is simplest in the body frame, where $J$ is constant
(Module 2):

$$ J\dot{\boldsymbol\omega} = \boldsymbol\tau - \boldsymbol\omega\times J\boldsymbol\omega, \qquad \dot q = \tfrac12\begin{bmatrix}\boldsymbol\omega\\0\end{bmatrix}\otimes q . $$

This model has no aerodynamic drag, no motor dynamics, no rotor
gyroscopic effects and no ground effect. Lesson 4 and the drone lab show
what that costs.

### Rotors and the mixer

The vehicle is a quad **X** with PX4 numbering. Arm length $l$ is from
the CoM to each rotor; each rotor sits at $(\pm a, \pm a, 0)$ in B with
$a = l/\sqrt2$:

| Rotor | Position | Yaw sign $s_i$ |
| --- | --- | --- |
| 1 | front right $(+a, +a)$ | $+1$ |
| 2 | rear left $(-a, -a)$ | $+1$ |
| 3 | front left $(+a, -a)$ | $-1$ |
| 4 | rear right $(-a, +a)$ | $-1$ |

Rotor $i$ makes thrust $f_i \ge 0$ along $-\mathbf z_B$. Its torque about
the CoM has two parts: the lever $\mathbf r_i \times [0,0,-f_i]^T$, and
the reaction (drag) torque of the spinning propeller, modelled as
$s_i\,c_\tau f_i$ about $+\mathbf z_B$. Rotors 1 and 2 spin
counter-clockwise seen from above. The air pushes back, so the body feels
a clockwise torque seen from above. With $z$ down, that is a positive yaw
torque. This explains the signs.

Stack thrust and torque into one linear map:

$$ \begin{bmatrix}T\\L\\M\\N\end{bmatrix} = B\,\mathbf f, \qquad B\in\mathbb R^{4\times4}. $$

$L, M, N$ are the roll, pitch and yaw torques. Build $B$ yourself, column
by column, from the cross products (derivation **D1** asks for one row).
Sanity check: with rotor 1 alone, the right front corner goes up. So the
vehicle rolls left (negative $L$) and pitches nose up (positive $M$).
$B$ is invertible, so you can also go backwards: Lesson 2 calls that the
**allocation**.

### How to trust a simulator

You cannot compare a new simulator with flight data yet. But physics
gives you exact answers in special cases. Use them as tests:

1. **Equilibrium.** Level, with $f_i = mg/4$: every derivative is zero, at
   any yaw.
2. **Free fall.** Rotors off: $\dot{\mathbf v} = g\,\mathbf e_3$ at every
   attitude.
3. **Conservation.** Equal thrusts give zero torque. Then the angular
   momentum **in N**, $A^T J\boldsymbol\omega$, and the rotational energy
   stay constant, even while the body tumbles. With rotors off, the total
   energy $\tfrac12 m\|\mathbf v\|^2 + \tfrac12\boldsymbol\omega^TJ\boldsymbol\omega - m g z$
   is constant. (Why the minus sign? Look at the direction of $z$.)
4. **Convergence order.** Halve the step; the RK4 error must drop about
   16 times.
5. **Independent model.** Compare with a different formulation, for
   example the DCM instead of the quaternion, integrated by a different
   method.

The grader uses all five. Engineers call this **code verification**: does
the code solve the equations correctly? **Model validation** (are they the
right equations?) needs data from the real vehicle. That is the drone lab.

### Integration

Use one RK4 step of length $\Delta t$ with the rotor thrusts held constant
over the step (zero-order hold, like a real controller output). Normalise
$q$ after the step (Module 1). A 4 ms step is accurate here. But the
step must also be short compared with the fastest closed-loop dynamics of
Lesson 2.

A practical tip: `np.cross` on 3-vectors is slow in a loop of thousands
of steps. Lesson 2 runs many steps.

---

## See it

The open-loop vehicle at exact hover thrust, released with 1 deg of roll.
Nothing pulls it back. Change the tilt and watch the drift grow:

```python
%matplotlib inline
from gnclab.viz_m10 import open_loop_hover
open_loop_hover(tilt_deg=1.0)
```

---

## Do it

Implement the **Lesson 1** functions in `workspace/m10_sixdof.py`:
`mixer_matrix`, `hover_thrusts`, `derivatives`, `step`, `energy`.
You may import your Module 1 quaternion functions.

```python
from gnclab import check
check("m10.L1")
```

## See it — with your own code

A torque-free tumble near the intermediate axis (Module 2). Your
simulator must keep $|\mathbf H_N|$ and the energy while $\boldsymbol\omega$
flips:

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m10_sixdof as sim

p = sim.default_params()
x = np.concatenate([np.zeros(6), [0, 0, 0, 1.0], [0.02, 6.0, 0.02]])
f = np.full(4, 1.0)                      # equal thrusts: zero torque
W = []
for k in range(2000):
    x = sim.step(x, f, 0.004, p)
    W.append(x[10:13])
W = np.array(W)
plt.plot(np.arange(2000) * 0.004, W)
plt.xlabel("t (s)"); plt.ylabel("omega_B (rad/s)"); plt.title("intermediate-axis flips")
plt.show()
```

What do you expect for the sign of $\omega_y$ after each flip? Write it
down before you run.

---

## Derive it (paper first)

**D1.** Give the roll torque $L$ in terms of `f1..f4` and the arm length `l`.

**D2.** Pitch $\theta$ (nose up positive), zero roll and yaw, thrust
$T = mg/\cos\theta$ (altitude held). Give the north acceleration $\ddot x$.

```python
from gnclab import derive
derive("m10.D1", "...")   # symbols: f1, f2, f3, f4, l
derive("m10.D2", "...")   # symbols: g, theta
```

---

## Drill it

`gnclab drill m10.L1` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Why do we write Newton's law in N but Euler's equation in B?
2. A colleague's simulator falls up when the rotors stop. Name two
   possible causes.
3. Which invariants would you check after you change the integrator?

## Go deeper (optional)

* Beard & McLain, "Small Unmanned Aircraft", Chapter 3 (kinematics and
  dynamics of a rigid aircraft, NED/FRD).
* Schaub & Junkins, "Analytical Mechanics of Space Systems", the chapter
  on rigid-body kinetics (Euler's equations, torque-free motion).
