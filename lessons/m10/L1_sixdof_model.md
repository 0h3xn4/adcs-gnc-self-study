# M10 · L1 — The 6-DOF quadrotor model

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m10.L1`

**After this lesson you can:**

1. Write the 13-state rigid-body model of a quadrotor in NED/FRD with a quaternion.
2. Build the quad-X mixer from rotor positions and spin directions.
3. Verify a simulator with equilibria, free fall, conservation laws and convergence order.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m10.L1")   # recall first: the answer and the reason come after
```

### Why one more simulator

Modules 2, 7 and 9 each used a piece of the vehicle: rotation only, a
linear plant, a point mass. Real GNC software is tested against **one**
model that has all six degrees of freedom at once. Translation and
rotation couple: to move north, the vehicle must first tilt. This module
builds that model, closes all loops around it (Lesson 2), moves the inner
loop to C (Lesson 3), and proves with statistics that the whole system
meets its requirements (Lesson 4). The default vehicle is a 5-inch quadrotor
model. In the drone labs you use the values of your own whoop
(`hardware/drone.md`).

### Frames: write them down first

Most 6-DOF bugs are frame bugs. This module uses the aerospace standard:

* **World frame N = NED:** $x$ north, $y$ east, $z$ **down**. Gravity is
  $+g\,\mathbf e_3$. Altitude is $h = -z$, so "1 m up" is $z = -1$.
* **Body frame B = FRD:** $x$ forward, $y$ right, $z$ down, origin at the
  centre of mass (CoM).
* **Attitude:** $q = q_{BN}$, scalar last, $A(q) = A_{BN}$ passive, the M&C
  product (Module 1; M&C §2.9.3). $\boldsymbol\omega$ is the rate of B
  relative to N, in B.

Other sources use other frames. For example, Faessler et al. (2018) use a
world frame with $z$ up and gravity along $-z$. ROS (REP 103) uses a body
frame with $x$ forward, $y$ left, $z$ up (FLU) and east-north-up (ENU) for
local positions; NED is only an extra frame with a `_ned` suffix. M&C (§2.9.6, p. 55) warn:
check the convention of every source before you use an equation from it.
A sign error at the interface between two conventions is a bug. Every
function in your workspace states its frames.

### The state and the equations

The state has 13 numbers:

$$ \mathbf x = [\,\mathbf p_N,\;\mathbf v_N,\;q_{BN},\;\boldsymbol\omega_B\,] \quad (3 + 3 + 4 + 3). $$

Position and velocity of the CoM are in N. Newton's law holds in an
inertial frame (M&C §3.3.1, p. 79). Here N is **treated** as inertial: the
model ignores the rotation of the Earth, so the Coriolis and centripetal
terms of a rotating frame (M&C §3.1.3, Eq. 3.15) are not in it. Write
Newton's law in N:

$$ \dot{\mathbf p} = \mathbf v, \qquad \dot{\mathbf v} = g\,\mathbf e_3 + \frac1m\,\mathbf F_N . $$

The rotors push along $-\mathbf z_B$, so the thrust force is
$\mathbf F_B = [0, 0, -T]^T$ in body components. You have $A_{BN}$. Which
way must you rotate $\mathbf F_B$ to get $\mathbf F_N$? Decide it
yourself; the grader has a test for the wrong direction.

The rotation is simplest in the body frame, where $J$ is constant
(Module 2; Euler's rotational equation and the quaternion kinematics,
M&C §3.3.2, p. 84, and §3.2.1, p. 71):

$$ J\dot{\boldsymbol\omega} = \boldsymbol\tau - \boldsymbol\omega\times J\boldsymbol\omega, \qquad \dot q = \tfrac12\begin{bmatrix}\boldsymbol\omega\\0\end{bmatrix}\otimes q . $$

This model has no aerodynamic drag, no motor dynamics, no rotor
gyroscopic effects and no ground effect. (Rotor drag and propeller
gyroscopic torques are real effects: Faessler et al. 2018 model them.) Lesson 4 and the drone lab show
what that costs.

```python
from gnclab import try_it
try_it("m10.euler-eq")   # quick check: the answer and the reason come after
```

### Rotors and the mixer

The vehicle is a quad **X**. The rotor numbering and spin directions are
those of the PX4 "Quadrotor x" airframe (PX4 Airframes Reference:
rotors 1 and 2 turn counter-clockwise, 3 and 4 clockwise). Arm length $l$ is from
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
$s_i\,c_\tau f_i$ about $+\mathbf z_B$. In this course, rotors 1 and 2
spin counter-clockwise seen from above. The motor turns the propeller
against the air drag, and the motor pushes back on the body. So the body
feels a clockwise torque seen from above. With $z$ down, that is a
positive yaw torque. This explains the signs.

Stack thrust and torque into one linear map:

$$ \begin{bmatrix}T\\L\\M\\N\end{bmatrix} = B\,\mathbf f, \qquad B\in\mathbb R^{4\times4}. $$

$L, M, N$ are the roll, pitch and yaw torques. Build $B$ yourself, column
by column, from the cross products (derivation **D1** asks for one row).
Sanity check: with rotor 1 alone, the right front corner goes up. So the
vehicle rolls left (negative $L$) and pitches nose up (positive $M$).
$B$ is invertible, so you can also go backwards: Lesson 2 calls that the
**allocation**.

```python
from gnclab import try_it
try_it("m10.mixer", "m10.hover")   # quick check: the answer and the reason come after
```

### How to trust a simulator

You cannot compare a new simulator with flight data yet. But physics
gives you exact answers in special cases. Use them as tests:

1. **Equilibrium.** Level, with $f_i = mg/4$: every derivative is zero, at
   any yaw.
2. **Free fall.** Rotors off: $\dot{\mathbf v} = g\,\mathbf e_3$ at every
   attitude.
3. **Conservation.** Equal thrusts give zero torque. Then the angular
   momentum **in N**, $A^T J\boldsymbol\omega$, and the rotational energy
   stay constant, even while the body tumbles (M&C §3.3.1–3.3.2,
   pp. 79–84). With rotors off, the total
   energy $\tfrac12 m\|\mathbf v\|^2 + \tfrac12\boldsymbol\omega^TJ\boldsymbol\omega - m g z$
   is constant. (Why the minus sign? Look at the direction of $z$.)
4. **Convergence order.** RK4 has a fourth-order global error (Vallado
   §8.5, p. 529). So halve the step, and the error must drop about
   $2^4 = 16$ times.
5. **Independent model.** Compare with a different formulation, for
   example the DCM instead of the quaternion, integrated by a different
   method.

The grader uses all five. In the computational-science sense, this is
**verification**: does the code solve the equations correctly? **Validation**
asks how well the model reflects reality, and needs data from the real
vehicle (Gundy-Burlet 2013, §III). That is the drone lab.

### Integration

Use one RK4 step of length $\Delta t$ with the rotor thrusts held constant
over the step (zero-order hold, like a controller output that is updated
once per step). Normalise $q$ after the step (Module 1). The grader checks
that a 4 ms step is accurate enough for this model. The step must also be
short compared with the fastest closed-loop dynamics of Lesson 2.

Lesson 2 runs many thousands of steps, so time your `derivatives`
function.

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

Type your answers, then compare with the key points: `gnclab selfcheck m10.L1`.

1. Why do we write Newton's law in N but Euler's equation in B?
2. A colleague's simulator falls up when the rotors stop. Name two
   possible causes.
3. Which invariants would you check after you change the integrator?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m10.L1`. It comes back at your next review.

## Go deeper (optional)

* Markley & Crassidis, §3.3 (rigid-body dynamics, torque-free motion).
* M. Faessler, A. Franchi, D. Scaramuzza, "Differential flatness of
  quadrotor dynamics subject to rotor drag", arXiv:1712.02402 (a quadrotor
  model with rotor drag; z-up frames).
