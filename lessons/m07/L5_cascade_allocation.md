# M07 · L5 — Cascaded loops and allocation

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m07.L5`

**After this lesson you can:**

1. Design an inner rate loop and an outer attitude loop with bandwidth separation.
2. Derive the quadrotor X mixer from the geometry.
3. Allocate thrust and torque under motor limits with roll/pitch before yaw.

---

## Read

### Why a cascade

Lesson 4 used one PD law from attitude error to torque. Most drones, and
many launchers and landers, split it in two:

* an **inner rate loop**: body-rate error → torque command, fast;
* an **outer attitude loop**: attitude error → body-rate command, slower.

Reasons: the gyro measures the rate directly, with little delay and noise.
The rate loop rejects torque disturbances (gusts, motor mismatch, centre of
gravity offset) before they become attitude errors. The outer loop then
sees a nearly ideal "rate actuator", and a limit on the rate command
limits the slew rate in a natural way. You can also tune and test the rate
loop alone, first (rate mode on a test stand).

### One axis

For small angles and a near-diagonal inertia each axis is decoupled:

```text
theta_ref ─►(+)─► k_att ─► omega_cmd ─►(+)─► kp + ki/s ─► 1/(tau_m s+1) ─► 1/(J s) ─┬─► omega ─► 1/s ─┬─► theta
             ▲ -                         ▲ -                                          │                  │
             │                           └──────────────── gyro ──────────────────────┘                  │
             └──────────────────────────────────────── attitude estimate ────────────────────────────────┘
```

$\tau_m$ models the motor and ESC response (thrust does not change
instantly). A PI rate controller gives the inner open loop

$$ L_{in}(s) = \left(k_p + \frac{k_i}{s}\right)\frac{1}{\tau_m s + 1}\,\frac{1}{Js}, \qquad T_{in} = \frac{L_{in}}{1 + L_{in}} . $$

With the inner loop closed, the outer open loop is
$L_{out}(s) = k_{att}\,T_{in}(s)/s$. Write $T_{out}$ yourself.

### Bandwidth separation

Close the inner loop with crossover $\omega_{c,in}$. Up to roughly that
frequency $T_{in} \approx 1$. The outer loop then sees a pure integrator
$1/s$, and a proportional gain $k_{att}$ puts its crossover at
$\approx k_{att}$. That simple picture holds only if the outer crossover
is well below $\omega_{c,in}$.

To see the coupling, model the closed inner loop as a first-order lag,
$T_{in}\approx\omega_i/(s+\omega_i)$, and close the outer loop. You get a
second-order system. Its damping ratio (D8) falls as $k_{att}$ approaches
$\omega_i$. A common rule: outer crossover 3 to 10 times below the inner
one. Too close: oscillation. Too far: a sluggish attitude response.

For tuning by crossover frequency you must invert $|L(j\omega)| = 1$.
The actuator lag and the integral term both change $|L_{in}|$ at the
crossover. The PI zero is usually placed about a decade below the
crossover ($k_i = 0.1\,\omega_{c,in}\,k_p$ in the workspace default), so
the integral term costs only a few degrees of phase there. The outer gain
must use the real $T_{in}$, not $T_{in} = 1$.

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

with $d = l/\sqrt2$ for arm length $l$ (rotors on the diagonals).
Diagonally opposite rotors spin the same way, so the reaction torques of
the two pairs cancel in hover.

* **Thrust** $T_i$ acts along $-z$ (up). Its torque is
  $\mathbf r_i\times(0, 0, -T_i)$. Expand this cross product yourself. It
  gives the roll and pitch rows.
* **Yaw** comes from the rotor drag. Each rotor needs a shaft torque to
  turn against the air. The body feels the opposite torque. Model:
  $|\tau_{z,i}| = k_{yaw}T_i$, opposite to the spin. Both thrust and drag
  torque grow with the square of the rotor speed, so $k_{yaw}$ (in m) is
  the ratio of the two coefficients. Find the sign for a
  counter-clockwise rotor in FRD yourself (D7 depends on it).

$k_{yaw}$ is about a hundredth of a metre, much smaller than the arm. So
**yaw has the least authority**, and yaw saturates first.

### Allocation with limits

Motors can only push, and only up to a maximum:
$t_{min} \le T_i \le t_{max}$. If $M^{-1}[T;\boldsymbol\tau]$ leaves that
box, you must decide what to give up. Roll and pitch keep the vehicle
upright. Yaw errors are harmless for a short time. So:

1. Clip the total thrust to the achievable range.
2. If the full command fits, use it.
3. Otherwise keep $T$, $\tau_x$, $\tau_y$ and scale $\tau_z$ by the
   largest $\alpha\in[0,1]$ that fits.
4. If even $\tau_z = 0$ does not fit, scale $\tau_x$, $\tau_y$ together
   by the largest $\beta \in [0,1]$.

Each motor thrust is linear in $\alpha$ (or $\beta$), so the largest
factor is a minimum over four motors. Flight stacks add one more trick:
when roll/pitch do not fit at the commanded thrust, they **shift the
collective thrust** to make room (often called "air mode"). The workspace
keeps $T$ fixed; the project asks you to discuss the alternative.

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

1. Why must the outer loop be slower than the inner loop? What happens if
   it is not?
2. Which motors speed up for a positive yaw torque in this geometry? Why?
3. At full throttle the drone cannot both roll and yaw. What does your
   allocator give up, and why that one?

## Go deeper (optional)

* Beard & McLain, "Small Unmanned Aircraft": the chapter on successive
  loop closure (cascaded design) for fixed-wing autopilots.
* The PX4 and Betaflight documentation on their multicopter control
  architecture and mixers: compare their loop structure with yours.
