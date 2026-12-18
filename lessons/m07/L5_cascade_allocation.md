# M07 · L5 — Cascaded loops and allocation

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m07.L5`

**After this lesson you can:**

1. Design an inner rate loop and an outer attitude loop with bandwidth separation.
2. Derive the quadrotor X mixer from the geometry.
3. Allocate thrust and torque under motor limits with roll/pitch before yaw.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m07.L5")   # recall first: the answer and the reason come after
```

### Why a cascade

Lesson 4 used one PD law from attitude error to torque. A nested
(cascaded) loop structure is common in control (FBS §1.5, Fig. 1.13).
Here it splits the attitude controller in two:

* an **inner rate loop**: body-rate error → torque command, fast;
* an **outer attitude loop**: attitude error → body-rate command, slower.

Reasons: the gyro measures the rate directly; a rate from differenced
attitude amplifies noise (M&C §12.2.1.1, p. 440). With a well-designed
inner loop, the outer loop sees a simple, nearly ideal "rate actuator"
followed by an integrator. The inner loop can also be designed to reduce
disturbances that enter there, such as torque disturbances. FBS (§1.5,
p. 1-17) says this for the velocity loop of a motor drive; there the
current loop makes the velocity dynamics nearly an integrator. A limit
on the rate command limits the slew rate. You can also tune and test
the loops one at a time, starting with the inner loop (FBS §1.5) — rate
mode on a test stand.

PX4, an open-source flight stack, uses this structure for multicopters:
a P attitude loop gives a rate setpoint, and a PID rate loop gives the
torque command (PX4 Guide, "Controller Diagrams").

### One axis

For small angles and a near-diagonal inertia each axis is decoupled:

```text
theta_ref ─►(+)─► k_att ─► omega_cmd ─►(+)─► kp + ki/s ─► 1/(tau_m s+1) ─► 1/(J s) ─┬─► omega ─► 1/s ─┬─► theta
             ▲ -                         ▲ -                                          │                  │
             │                           └──────────────── gyro ──────────────────────┘                  │
             └──────────────────────────────────────── attitude estimate ────────────────────────────────┘
```

$\tau_m$ models the motor and ESC response as a first-order lag (a
modelling choice of this course; Lee et al., arXiv:1003.2005, §II, note
that their model can be extended with linear rotor dynamics). A PI rate controller gives the inner open loop

$$ L_{in}(s) = \left(k_p + \frac{k_i}{s}\right)\frac{1}{\tau_m s + 1}\,\frac{1}{Js}, \qquad T_{in} = \frac{L_{in}}{1 + L_{in}} . $$

With the inner loop closed, the outer open loop is
$L_{out}(s) = k_{att}\,T_{in}(s)/s$. Write $T_{out}$ yourself.

### Bandwidth separation

Close the inner loop with crossover $\omega_{c,in}$. Well below that
frequency $|L_{in}| \gg 1$, so $T_{in} \approx 1$ (FBS §12.3, Fig. 12.8). The outer loop then sees a pure integrator
$1/s$, and a proportional gain $k_{att}$ puts its crossover at
$\approx k_{att}$. That simple picture holds only if the outer crossover
is well below $\omega_{c,in}$.

To see the coupling, model the closed inner loop as a first-order lag,
$T_{in}\approx\omega_i/(s+\omega_i)$, and close the outer loop. You get a
second-order system. Its damping ratio (D8) falls as $k_{att}$ approaches
$\omega_i$. How far apart? In Example 12.9 (FBS §12.6, pp. 12-27 to
12-28), the inner loop gets 10 times the bandwidth of the outer loop, and
the split relies on the assumption that the inner loop is fast relative
to the outer one (the book says this must be verified). Use D8 to
see what a smaller ratio costs in damping.

For tuning by crossover frequency you must invert $|L(j\omega)| = 1$.
The actuator lag and the integral term both change $|L_{in}|$ at the
crossover. The workspace default places the PI zero a decade below the
crossover ($k_i = 0.1\,\omega_{c,in}\,k_p$), so the integral term costs
about $\arctan(0.1) \approx 6°$ of phase there. The outer gain
must use the real $T_{in}$, not $T_{in} = 1$.

```python
from gnclab import try_it
try_it("m07.cascade")   # quick check: the answer and the reason come after
```

### The quadrotor X mixer

The controllers ask for a total thrust $T$ and a body torque
$\boldsymbol\tau$. The vehicle has four motor thrusts. The **mixer** is the
linear map between them.

Geometry of the workspace (body FRD: $x$ forward, $y$ right, $z$ down):

| Motor | Position | Spin (seen from above) |
| --- | --- | --- |
| 1 | front right $(+d, +d)$ | counter-clockwise |
| 2 | rear left $(-d, -d)$ | counter-clockwise |
| 3 | front left $(+d, -d)$ | clockwise |
| 4 | rear right $(-d, +d)$ | clockwise |

with $d = l/\sqrt2$ for arm length $l$ (rotors on the diagonals). This is
the motor numbering and spin of the PX4 "Quadrotor x" airframe (PX4 Guide,
"Airframes Reference").
Two rotors spin each way, so the reaction torques cancel in hover;
diagonally opposite rotors share a spin. (Lee et al., arXiv:1003.2005, §II, use the
same kind of model for a "+" layout: opposite rotors with the same spin,
thrust along $-\mathbf b_3$, rotor torque proportional to thrust. Your
motor numbers and layout differ, so derive your own matrix.)

* **Thrust** $T_i$ acts along $-z$ (up). Its torque is
  $\mathbf r_i\times(0, 0, -T_i)$. Expand this cross product yourself. It
  gives the roll and pitch rows.
* **Yaw** comes from the rotor drag. Each rotor needs a shaft torque to
  turn against the air. Model (a course
  choice): the body feels the opposite torque,
  $|\tau_{z,i}| = k_{yaw}T_i$, opposite to the spin. Both thrust and drag
  torque grow with the square of the rotor speed (a common model
  assumption, e.g. Demirbilek, arXiv:2202.07021, §II, pp. 1–2), so $k_{yaw}$ (in m)
  is the ratio of the two coefficients. Find the sign for a
  counter-clockwise rotor in FRD yourself (D7 depends on it).

For one example vehicle, Lee et al. (§VII) give $k_{yaw} = 8.0\cdot10^{-3}$ m
and a centre-to-rotor arm of 0.315 m (a plus layout, so the lever is the whole arm $l$). When $k_{yaw}$ is much smaller than $l/\sqrt2$, the same
thrust differences give much less yaw torque than roll or pitch torque:
**yaw has the least authority**. PX4 gives yaw a lower priority than roll
and pitch in its attitude controller for this reason (parameter
`MC_YAW_WEIGHT`, PX4 Parameter Reference).

```python
from gnclab import try_it
try_it("m07.mixer")   # quick check: the answer and the reason come after
```

### Allocation with limits

In the workspace model, motors only push, and only up to a maximum:
$t_{min} \le T_i \le t_{max}$. If $M^{-1}[T;\boldsymbol\tau]$ leaves that
box, you must decide what to give up. The thrust vector is along the body
$z$ axis (Lee et al., §II), so roll and pitch set its direction. Yaw turns
the body about that axis and does not change the thrust direction. So the
workspace gives up yaw first:

1. Clip the total thrust to the achievable range.
2. If the full command fits, use it.
3. Otherwise keep $T$, $\tau_x$, $\tau_y$ and scale $\tau_z$ by the
   largest $\alpha\in[0,1]$ that fits.
4. If even $\tau_z = 0$ does not fit, scale $\tau_x$, $\tau_y$ together
   by the largest $\beta \in [0,1]$.

Each motor thrust is linear in $\alpha$ (or $\beta$), so the largest
factor is a minimum over four motors. Another option is to **shift the
collective thrust** to make room when roll/pitch do not fit at the
commanded thrust. PX4 calls this "Airmode": it raises the thrust so that
no motor command is below zero. The price: the vehicle can climb even
at zero throttle, for example when it oscillates. With Airmode off, PX4 reduces the roll/pitch
torque instead. At the upper limit PX4 reduces the thrust in both cases
(PX4 Guide, "Multicopter PID Tuning Guide (Manual/Advanced)", section
"Airmode & Mixer Saturation"). The workspace keeps $T$ fixed; the project
asks you to compare the two.

```python
from gnclab import try_it
try_it("m07.allocation")   # quick check: the answer and the reason come after
```

---

## See it

Attitude step responses for three bandwidth ratios. The gains are found
numerically so that the crossovers sit exactly where requested:

```python
%matplotlib inline
from gnclab.viz_m07 import cascade_steps
cascade_steps(ratios=(2, 4, 8))
```

---

## Do it

Implement the **Lesson 5** functions: `cascade_tfs`, `tune_cascade`,
`mixer_matrix`, `allocate`.

```python
from gnclab import check
check("m07.L5")
```

## See it — with your own code

Sweep the yaw command at a high thrust and watch which quantities your
allocator keeps.

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m07_control as ctl

l, k, tmin, tmax = 0.125, 0.016, 0.3, 6.0
M = ctl.mixer_matrix(l, k)
yaw = np.linspace(0, 0.3, 61)
got = np.array([M @ ctl.allocate(18.0, np.array([0.15, -0.1, tz]), l, k, tmin, tmax) for tz in yaw])
for i, name in enumerate(["T (N)", "tau_x (N m)", "tau_y (N m)", "tau_z (N m)"]):
    plt.plot(yaw, got[:, i] / max(1e-9, np.abs(got[:, i]).max()), label=name)
plt.xlabel("commanded tau_z (N m)"); plt.ylabel("achieved (normalised)"); plt.legend(); plt.show()
```

---

## Derive it (paper first)

**D7.** Invert the X mixer. Give the thrust of motor 1 in terms of
`T, tx, ty, tz, l, k`.

**D8.** Inner loop modelled as $\omega_i/(s+\omega_i)$, outer law
$\omega_{cmd} = k\,\theta_{err}$. Give the damping ratio of the attitude loop.

```python
from gnclab import derive
derive("m07.D7", "...")   # symbols: T, tx, ty, tz, l, k
derive("m07.D8", "...")   # symbols: wi, k
```

---

## Drill it

`gnclab drill m07.L5` in a terminal. Then the module is ready for
`gnclab next`: the project, the test-stand lab and the exam.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m07.L5`.

1. Why must the outer loop be slower than the inner loop? What happens if
   it is not?
2. Which motors speed up for a positive yaw torque in this geometry? Why?
3. At full throttle the drone cannot both roll and yaw. What does your
   allocator give up, and why that one?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m07.L5`. It comes back at your next review.

## Go deeper (optional)

* Beard & McLain, "Small Unmanned Aircraft": the chapter on successive
  loop closure (cascaded design) for fixed-wing autopilots.
* PX4 Guide (docs.px4.io, main branch): "Controller Diagrams", "Airframes
  Reference" and "Multicopter PID Tuning Guide (Manual/Advanced)". Compare their
  loop structure, motor numbering and mixer saturation with yours.
