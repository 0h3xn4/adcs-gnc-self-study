# M10 · L2 — Closed-loop software-in-the-loop

**Read:** ~10 min · **Work:** 3–4 h · **Grader:** `gnclab check m10.L2`

**After this lesson you can:**

1. Build the position, attitude and rate cascade with a mixer and an attitude filter.
2. Explain what an accelerometer on a quadrotor measures and what that means for the filter.
3. Run a noisy SIL and check it against requirements.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m10.L2")   # recall first: the answer and the reason come after
```

### Software-in-the-loop

In a **SIL** simulation, the flight software runs on a workstation (your
PC), not on its target processor, in a closed loop with the plant model of
Lesson 1 (compare JPL's workstation testing of embedded flight software,
NASA Tech Briefs NPO-30689). The flight software sees only
**sensor outputs**: noisy, biased, sampled. It never reads the true state.
It uses the **nominal** vehicle parameters, while the plant may use
different ("true") ones. Keep these two worlds apart in your code. If the
controller reads the true mass, your SIL proves nothing.

### The cascade

A quadrotor has four inputs and six degrees of freedom. It moves sideways
only by tilting. So the controller is a chain of loops (Module 7). Each
loop commands the one inside it:

```
p_ref → [position PID] → a_cmd → [thrust & attitude cmd] → T, q_cmd
      → [attitude P] → ω_cmd → [rate PID] → τ → [allocation] → f → plant
```

The inner loops must be faster. Then the outer loop can treat the inner
loop as nearly ideal. Åström & Murray's vectored-thrust example uses an
inner bandwidth 10 times the outer one (Feedback Systems, Example 12.9,
p. 12-28). Design and tune loop by loop, from the inside out
(Feedback Systems §15.4, p. 15-19).

**Position.** A PID on each NED axis gives a commanded acceleration. The
integrator removes steady errors (Feedback Systems §11.1, p. 11-4), for
example from a wrong mass
(derivation **D3** shows what happens without it). Limit the result: a
horizontal limit keeps the tilt small, a vertical limit keeps the thrust
positive. The workspace docstring gives the exact form.

**Thrust and attitude command.** The rotors can only push along
$-\mathbf z_B$. So the total force $\mathbf F = m(\mathbf a_{cmd} - g\,\mathbf e_3)$
fixes two things: $T = \|\mathbf F\|$, and the direction of the body $z$
axis. The heading is still free. We define it as in 3-2-1 Euler angles:
the body $x$ axis, projected on the horizontal plane, points at azimuth
$\psi$. Build the three body axes in N, stack them as the rows of $A_{BN}$
(Module 1: rows of $A_{BN}$ are the B axes in N), and convert to $q$. Be
careful: the simple construction "$\mathbf y_B = \mathbf z_B\times\mathbf x_c$"
gives a heading that is slightly different from $\psi$ when the vehicle
tilts. Find the construction that gives exactly $\psi$.

**Attitude.** Use the error quaternion of Module 1,
$\delta q = q\otimes q_{cmd}^{-1}$ (M&C §7.2), and a proportional law on
twice its vector part. Choose the sign of $\delta q$ so that the vehicle
takes the short way round (M&C §7.2 discusses this sign choice). The
output is a rate command.

**Rate.** A PID per body axis gives the torque. It is the innermost,
fastest loop, so it moves to C in Lesson 3. Its exact algorithm is
in `workspace/m10_c/gnc.h`. Your Python version must do exactly the same,
so that you can test one against the other.

**Allocation.** Invert the mixer of Lesson 1. Clip each rotor to
$[0, f_{max}]$. Each rotor appears in every row of $B$, so clipping one
rotor changes the thrust and all three torques. Here, keep it simple and
keep the margins large. Real autopilots do more. PX4, for example, offers
a pseudo-inverse with output clipping or with sequential desaturation
(parameter `CA_METHOD`); its optional air-mode lets the mixer raise the
total thrust to keep attitude and rate control (`MC_AIRMODE`); and its
attitude controller gives yaw less priority than roll and pitch
(`MC_YAW_WEIGHT`) (PX4 Parameter Reference).

```python
from gnclab import try_it
try_it("m10.cascade")   # quick check: the answer and the reason come after
```

### What an accelerometer measures

An accelerometer measures **specific force**: the sum of all external
forces except gravity, per unit mass (Martin & Sarras 2016, §II),

$$ \mathbf f = \mathbf a - \mathbf g . $$

On a table, $\mathbf a = 0$, so the body reading is $-g$ along the down
axis: in FRD, about $[0, 0, -g]$. In free fall it reads zero. Control laws that use only
inertial sensors usually assume that the accelerometer measures gravity in
body axes, so the reading points "up" (Martin & Sarras 2016, §I).

Now look at an ideal quadrotor in flight. The only non-gravitational
force is the thrust. So the reading is **always** $[0, 0, -T/m]$ in body
components, at any tilt, also while the vehicle accelerates sideways. It
contains **no tilt information** at all. It points "up" only on average,
because a vehicle that holds its position has zero mean acceleration.
(Real rotors also make drag forces. They are small, but they dominate
the horizontal accelerometer readings and carry velocity information:
Martin & Sarras 2016, §II. We ignore them.)

Consequence: a tilt correction from the accelerometer is only a weak
"probably level" hint. This course uses a small gain and a gate. The
alternatives are a model with rotor drag (Martin & Sarras 2016) or a
Kalman filter (Module 6).

```python
from gnclab import try_it
try_it("m10.specific-force")   # quick check: the answer and the reason come after
```

### The complementary filter

The attitude estimator here is a **complementary filter**. Each step:

1. Propagate with the gyro: rotate the estimate by $\boldsymbol\omega\,\Delta t$
   (the exact constant-rate step of Module 1; M&C §6.2.2, p. 251).
2. If $\big|\,\|\mathbf f\| - g\,\big|$ is small (the gate), compare the
   measured "down" direction $-\mathbf f/\|\mathbf f\|$ with the predicted one,
   the third column of $A(q)$. Rotate the estimate a fraction $k$ of the
   way toward the measurement.

The drifting sensor (the integrated gyro) goes through a high-pass, the
noisy but drift-free sensor (the accelerometer) through a low-pass, and the
two filters add to one, hence the name (Feedback Systems §15.4,
pp. 15-23–15-24). With $k$ per step, a tilt error decays like
$(1-k)^n$. A small $k$ filters accelerometer noise and the false "level"
hint during manoeuvres. But it lets more gyro bias through (derivation
**D4**). The yaw is not corrected at all: it drifts with the gyro bias.
That is acceptable for a short hover, not for a long flight
(magnetometer or vision in Module 6).

`gnc.h` gives the algorithm step by step. The grader compares your Python
function with it to 1e-9.

```python
from gnclab import try_it
try_it("m10.cf")   # quick check: the answer and the reason come after
```

### Sensors and requirements

The SIL adds white noise and constant biases to the gyro and the
accelerometer, and white noise to a position/velocity sensor (think of a
motion-capture system). `run_sil` in the workspace gives the exact loop
order. The order matters for reproducibility.

A SIL run is useful only against **requirements**. Here:

* **R-HOVER:** with the nominal noise, $|p_i - p_{ref,i}| \le 0.1$ m on
  each axis for $t \ge 3$ s.
* **R-STEP:** a 1 m step settles to within 0.15 m in 3 s with at most
  0.25 m overshoot.
* **R-EST:** the attitude estimate stays within 2 deg of the truth in
  hover.

The grader runs these scenarios twice. First with **its** loop and gains
around **your** functions; there the hover check is stricter and starts at
$t \ge 2$ s. Then with **your** `run_sil` and your own gains, against
R-HOVER as written ($t \ge 3$ s).
It also checks that your logged states really follow the Lesson 1 plant,
step by step. A SIL that does not obey its plant is not a SIL.

---

## See it

The filter's two paths and their crossover frequency. Try $k = 0.003$ and
$k = 0.05$:

```python
%matplotlib inline
from gnclab.viz_m10 import complementary_filter_bode
complementary_filter_bode(k=0.003, rate=250)
```

---

## Do it

Implement the **Lesson 2** functions: `allocate`, `position_controller`,
`thrust_attitude_cmd`, `attitude_controller`, `rate_pid_reset`,
`rate_pid_step`, `complementary_filter_step`, `run_sil`. Then choose and
tune your gains inside `run_sil`.

```python
from gnclab import check
check("m10.L2")
```

## See it — with your own code

A 1 m step north in your SIL. Plot the truth, and the pitch estimate
against the true pitch:

```python
%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from workspace import m10_sixdof as sim

sc = sim.default_scenario()
sc["t_end"] = 6.0
sc["p_ref"] = np.array([1.0, 0.0, -1.0])
log = sim.run_sil(sc, seed=1)

def pitch(q):   # 3-2-1 pitch: theta = -asin(A13)
    return np.degrees(-np.arcsin(np.clip(2 * (q[:, 0] * q[:, 2] - q[:, 1] * q[:, 3]), -1, 1)))

fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
ax[0].plot(log["t"], log["p"]); ax[0].set(title="position (NED, m)", xlabel="t (s)")
ax[1].plot(log["t"], pitch(log["q"]), label="true pitch")
ax[1].plot(log["t"], pitch(log["q_est"]), "--", label="estimated pitch")
ax[1].set(title="pitch (deg)", xlabel="t (s)"); ax[1].legend()
plt.show()
```

While the vehicle accelerates, does the estimate show more or less pitch
than the truth? Explain it with the specific force, before you zoom in.

---

## Derive it (paper first)

**D3.** PD altitude loop, controller mass $m$, true mass $m(1+\delta)$.
Give the steady-state error $z - z_{ref}$ (NED).

**D4.** Complementary filter, level and still, constant gyro bias $b$,
gain $k$ per step, step $\Delta t$. Give the steady-state tilt error
(small angles, right after the correction).

```python
from gnclab import derive
derive("m10.D3", "...")   # symbols: g, delta, kp
derive("m10.D4", "...")   # symbols: k, b, dt
```

---

## Drill it

`gnclab drill m10.L2` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m10.L2`.

1. Your SIL passes, but the controller reads `scenario["plant"]["m"]`.
   What is wrong?
2. Why can a quadrotor accelerometer not tell a 10 deg bank from level
   flight?
3. You double the filter gain $k$. Which error grows, and which shrinks?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m10.L2`. It comes back at your next review.

## Go deeper (optional)

* P. Martin, I. Sarras, "A semi-global model-based state observer for the
  quadrotor using only inertial measurements", arXiv:1510.03249 (what the
  accelerometer of a quadrotor really measures).
* Åström & Murray, "Feedback Systems", 2nd ed., Chapter 11 (PID control,
  integrator windup) and §15.4 (cascade control, complementary filtering).
* R. Mahony, T. Hamel, J.-M. Pflimlin, "Nonlinear complementary filters
  on the special orthogonal group", IEEE Transactions on Automatic
  Control 53, 2008, pp. 1203–1218.
