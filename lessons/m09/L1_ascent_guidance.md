# M09 · L1 — Ascent guidance: gravity turn and linear tangent steering

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m09.L1`

**After this lesson you can:**

1. Write the gravity-turn equations (flat and round planet) and state their assumptions.
2. Explain why linear tangent steering is optimal for the flat-planet problem.
3. Target an ascent to altitude and horizontal speed with an iterative (Newton) solver.

---

## Read

### The model in this lesson

All of Lesson 1 uses one simple model. Write it down; the grader uses it too.

* **Point mass**, planar motion, **no drag**, no lift.
* **Flat planet**, **uniform gravity** $g$ (a positive number), pointing down.
* State $[x, h, v_x, v_h]$: downrange, altitude, and their rates.
* The thrust acceleration has a known magnitude $a(t) = F / m(t)$. With
  constant thrust $F$ and mass flow $\dot m = F/(I_{sp} g_0)$, $a(t)$ grows
  as propellant burns. ($g_0 = 9.80665$ m/s² only converts $I_{sp}$.)
* Angles are measured from the **local horizontal**: the thrust pitch
  $\theta$ and the flight-path angle $\gamma$ (velocity direction).

This model is good for a short ascent from an airless body, for example a
lunar ascent stage. It is **not** good near orbital speed: a real planet is
round, and the term $V^2/r$ ("centrifugal relief") cancels gravity there.
We come back to this below.

### The gravity turn

A launcher in the atmosphere keeps its thrust along the velocity
(zero angle of attack). This keeps aerodynamic side loads small. Gravity
then bends the path by itself. In speed and flight-path angle, with
$\theta = \gamma$:

$$ \dot V = a - g\sin\gamma, \qquad \dot\gamma = -\frac{g\cos\gamma}{V}, \qquad \dot s = V\cos\gamma, \qquad \dot h = V\sin\gamma . $$

Look at $\dot\gamma$. At low speed the turn rate is large. So a small
**pitch kick** just after lift-off decides the whole turn. The "See it"
cell shows this sensitivity.

On a **round** planet the local horizontal itself turns as the vehicle
moves downrange. That adds a term to $\dot\gamma$. Derivation **D1** asks
you for it. Check your answer: at circular orbital speed and
$\gamma = 0$, $\dot\gamma$ must be zero.

### Optimal steering in vacuum

Above the atmosphere, side loads do not matter. Now we ask: which pitch
history $\theta(t)$ reaches a target in **minimum time** (= minimum
propellant for constant thrust)?

Target: altitude $h_f$, horizontal speed $v_{x,f}$, vertical speed $0$.
Downrange $x_f$ is **free**. Three conditions; the final time $t_f$ is
unknown.

Use Pontryagin's principle. The Hamiltonian is

$$ H = \lambda_x v_x + \lambda_h v_h + \lambda_{v_x} a\cos\theta + \lambda_{v_h}(a\sin\theta - g) $$

and each costate obeys $\dot\lambda = -\partial H/\partial(\text{state})$.
Three facts do all the work:

* $H$ does not depend on $x$ or $h$ (flat planet, uniform $g$). So
  $\lambda_x$ and $\lambda_h$ are constant.
* $x_f$ is free. So $\lambda_x = 0$.
* The best $\theta$ points the thrust along $-[\lambda_{v_x}, \lambda_{v_h}]$
  (this direction is called the *primer vector*).

Put these together (derivation **D2**) and you get the **linear tangent
law**:

$$ \tan\theta(t) = \tan\theta_0 - c\,t . $$

Two numbers, $\tan\theta_0$ and $c$, define the whole steering history.
The result holds for **any** known thrust history $a(t)$. If $x_f$ is also
fixed, $\lambda_x \ne 0$ and you get the *bilinear* tangent law instead.

### Targeting: three equations, three unknowns

Unknowns: $p = (\tan\theta_0, c, t_f)$. Conditions:

$$ F(p) = \begin{bmatrix} h(t_f) - h_f \\ v_x(t_f) - v_{x,f} \\ v_h(t_f) \end{bmatrix} = 0 . $$

There is no closed form for $F$ when $a(t)$ varies. You **simulate** to
evaluate $F$. Then use Newton's method with a finite-difference Jacobian:
$p \leftarrow p - J^{-1}F(p)$. Practical points:

* **Scale** the residuals (metres and m/s differ by orders of magnitude).
* Use a step-size **line search**: halve the step until $|F|$ decreases.
  A full Newton step can give $t_f < 0$.
* A good start: $t_f \approx v_{x,f}/a(0)$, a pitch of about 45 deg, a
  small $c$.
* Your integrator must be much more accurate than the target tolerance.
  Otherwise the finite-difference Jacobian is noise.

This is "shooting" on a two-point boundary-value problem. Flight ascent
guidance (for example the Space Shuttle's PEG) re-solves a similar problem
every guidance cycle, from the current state. That closes the loop.

### Limits of the flat model

The flat model ignores $V^2/r$. For a lunar ascent to 1.7 km/s,
$V^2/r \approx 1.6$ m/s², almost equal to lunar gravity. So the flat
answer asks for far more vertical thrust than needed near burnout. We use
it here because it shows the structure of the optimal law exactly. Flight
ascent guidance adds the round-planet terms and re-targets every cycle.

---

## See it

Gravity turns that start at 30 m/s with slightly different flight-path
angles. Look how much the end state changes:

```python
%matplotlib inline
from gnclab.viz_m09 import gravity_turn_fan
gravity_turn_fan()
```

---

## Do it

Implement the **Lesson 1** functions in `workspace/m09_guidance.py`:
`gravity_turn_rhs`, `lts_pitch`, `lts_fly`, `lts_target`.

```python
from gnclab import check
check("m09.L1")
```

Then compare with your own code: fly your solution and a constant-pitch
program with the same $t_f$. Which one meets the targets? Then try a
*linear pitch angle* ($\theta = \theta_0 - kt$, targeted with the same
Newton solver). How much longer is its burn? Write your guess down first.

```python
import numpy as np
from workspace import m09_guidance as gd

F, m0, isp = 15600.0, 4900.0, 311.0
mdot = F / (isp * 9.80665)
a = lambda t: F / (m0 - mdot * t)
p = gd.lts_target(18000.0, 1680.0, a, 1.62, np.zeros(4))
print("tan(theta0), c, t_f =", p)
print("final state:", gd.lts_fly(*p, a, 1.62, np.zeros(4)))
```

---

## Derive it (paper first)

**D1.** Gravity turn over a round, non-rotating planet. Give $\dot\gamma$.

**D2.** From the Hamiltonian above, with $\lambda_h = p$, $\lambda_{v_x} = q$
and $\lambda_{v_h}(0) = r$, give $\tan\theta(t)$.

```python
from gnclab import derive
derive("m09.D1", "...")   # symbols: g, V, R, h, gamma
derive("m09.D2", "...")   # symbols: p, q, r, t
```

---

## Drill it

`gnclab drill m09.L1` in a terminal.

---

## Check yourself (answer aloud, no notes)

1. Why does a launcher fly a gravity turn in the atmosphere, but not in vacuum?
2. Which assumption makes $\lambda_h$ constant? Which one makes $\lambda_x = 0$?
3. Your flat-planet solution flies a lunar ascent to orbital speed. What is wrong with it?

## Go deeper (optional)

* A. E. Bryson and Y.-C. Ho, *Applied Optimal Control*: the linear
  tangent law appears there as a worked example of Pontryagin's principle.
* Curtis, *Orbital Mechanics for Engineering Students*, chapter on rocket
  vehicle dynamics (gravity turn, gravity loss).
