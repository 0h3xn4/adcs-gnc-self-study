# M09 · L1 — Ascent guidance: gravity turn and linear tangent steering

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m09.L1`

**After this lesson you can:**

1. Write the gravity-turn equations (flat and round planet) and state their assumptions.
2. Explain why linear tangent steering is optimal for the flat-planet problem.
3. Target an ascent to altitude and horizontal speed with an iterative (Newton) solver.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m09.L1")   # recall first: the answer and the reason come after
```

### The model in this lesson

All of Lesson 1 uses one simple model. Write it down; the grader uses it too.

* **Point mass**, planar motion, **no drag**, no lift.
* **Flat planet**, **uniform gravity** $g$ (a positive number), pointing down.
* State $[x, h, v_x, v_h]$: downrange, altitude, and their rates.
* The thrust acceleration has a known magnitude $a(t) = F / m(t)$. With
  constant thrust $F$ and mass flow $\dot m = F/(I_{sp} g_0)$, $a(t)$ grows
  as propellant burns. ($g_0 = 9.80665$ m/s² only converts $I_{sp}$; the
  exhaust speed is $I_{sp} g_0$, Vallado §6.7, p. 373.)
* Angles are measured from the **local horizontal**: the thrust pitch
  $\theta$ and the flight-path angle $\gamma$ (velocity direction).

Flight guidance laws such as the Shuttle's Powered Explicit Guidance (PEG)
use this flat-planet assumption for the steering law (Mahajan & Condon
2025, p. 2). The model is **not** good near orbital speed: a real planet is
round, and the term $V^2/r$ (centrifugal acceleration, Chapman 1958, p. 11)
cancels gravity there. We come back to this below.

### The gravity turn

A simple ascent profile flies at zero angle of attack through the
high-dynamic-pressure region (other profiles allow some non-zero angle). This keeps the aerodynamic load indicator $Q\alpha$
(dynamic pressure times angle of attack) small (Hanson et al. 1995,
pp. 309–310, 314). With the thrust along the velocity, gravity alone turns
the flight path: this is the *gravity turn* (Han et al. 2024, §II.A). In
speed and flight-path angle, with $\theta = \gamma$:

$$ \dot V = a - g\sin\gamma, \qquad \dot\gamma = -\frac{g\cos\gamma}{V}, \qquad \dot s = V\cos\gamma, \qquad \dot h = V\sin\gamma . $$

(Han et al. 2024, Eqs. 1a–1d, flat planet, constant mass. They treat a
*descent* with thrust against the velocity, so their $\dot V$ has $-T/m$;
for an ascent the thrust term is $+a$.)

Look at $\dot\gamma$. At low speed the turn rate is large. So a small
**pitch kick** just after lift-off decides the whole turn. The "See it"
cell shows this sensitivity.

On a **round** planet the local horizontal itself turns as the vehicle
moves downrange. That adds a term to $\dot\gamma$ (the entry equations in Ridderhof et al. 2022, §II, contain
it). Derivation **D1** asks you for it. Check your answer: at
circular orbital speed and $\gamma = 0$, $\dot\gamma$ must be zero.

```python
from gnclab import try_it
try_it("m09.gravity-turn")   # quick check: the answer and the reason come after
```

### Optimal steering in vacuum

Above the bulk of the atmosphere, launchers typically switch to closed-loop vacuum
guidance, for example IGM (Saturn) or PEG (Shuttle) (Hanson et al. 1995,
p. 310). Now we ask: which pitch history $\theta(t)$ reaches a target with
**minimum propellant**, with the engine at full thrust for the whole burn
(Mahajan & Condon 2025, Eqs. 4–9)? With constant mass flow, this is the
same as **minimum time**.

Target: altitude $h_f$, horizontal speed $v_{x,f}$, vertical speed $0$.
Downrange $x_f$ is **free**. Three conditions; the final time $t_f$ is
unknown.

Use Pontryagin's principle. The Hamiltonian (Mahajan & Condon 2025, Eq. 5,
specialised to a flat planet and a known $a(t)$) is

$$ H = \lambda_x v_x + \lambda_h v_h + \lambda_{v_x} a\cos\theta + \lambda_{v_h}(a\sin\theta - g) $$

and each costate obeys $\dot\lambda = -\partial H/\partial(\text{state})$.
Three facts do all the work:

* $H$ does not depend on $x$ or $h$ (flat planet, uniform $g$). So
  $\lambda_x$ and $\lambda_h$ are constant.
* $x_f$ is free. So $\lambda_x = 0$.
* The best $\theta$ points the thrust along $-[\lambda_{v_x}, \lambda_{v_h}]$
  (Mahajan & Condon 2025, Eq. 6).

Put these together (derivation **D2**) and you get the **linear tangent
law**:

$$ \tan\theta(t) = \tan\theta_0 - c\,t . $$

Two numbers, $\tan\theta_0$ and $c$, define the whole steering history.
The costate equations do not contain $a(t)$, so the result holds for
**any** known thrust history $a(t)$. If $x_f$ is also fixed,
$\lambda_x \ne 0$ and you get the *bilinear* tangent law instead
(Mahajan & Condon 2025, section "PEG Derivation from First Principles";
Hanson et al. 1995, p. 319: linear tangent steering is optimal in vacuum
over a flat Earth). Check every sign in your own derivation (D2).

```python
from gnclab import try_it
try_it("m09.lts")   # quick check: the answer and the reason come after
```

### Targeting: three equations, three unknowns

Unknowns: $p = (\tan\theta_0, c, t_f)$. Conditions:

$$ F(p) = \begin{bmatrix} h(t_f) - h_f \\ v_x(t_f) - v_{x,f} \\ v_h(t_f) \end{bmatrix} = 0 . $$

In this lesson you **simulate** to evaluate $F$. Then use Newton's method
with a finite-difference Jacobian: $p \leftarrow p - J^{-1}F(p)$.
Suggestions for your solver:

* **Scale** the residuals (metres and m/s differ by orders of magnitude).
* Use a step-size **line search**: halve the step until $|F|$ decreases,
  and reject steps that give $t_f < 0$.
* Start, for example, from $t_f \approx v_{x,f}/a(0)$, a pitch of about
  45 deg and a small $c$.
* Make the integrator much more accurate than the target tolerance, so
  that the finite differences are not dominated by integration error.

This is a two-point boundary-value problem (Mahajan & Condon 2025, p. 6).
The Shuttle ran PEG again and again during the burn (every 1.94 s) to
update the steering from the current state (Mahajan & Condon 2025, p. 2).
That closes the loop.

### Limits of the flat model

The flat model ignores $V^2/r$. With the lunar values of Vallado
(Table D-3, p. 1041: $R = 1738$ km, $\mu = 4902.8$ km³/s², so
$g \approx 1.62$ m/s² at the surface), a speed of 1.7 km/s gives
$V^2/r \approx 1.66$ m/s², about equal to lunar gravity. So near burnout
the flat model overstates the net downward acceleration. We use it here
because it shows the structure of the optimal law exactly. PEG keeps the
linear-tangent steering form but predicts the burnout state with a better
method, and re-runs every cycle (Mahajan & Condon 2025, p. 2).

```python
from gnclab import try_it
try_it("m09.ascent-budget")   # quick check: the answer and the reason come after
```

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

Type your answers, then compare with the key points: `gnclab selfcheck m09.L1`.

1. Why does a launcher fly a gravity turn in the atmosphere, but not in vacuum?
2. Which assumption makes $\lambda_h$ constant? Which one makes $\lambda_x = 0$?
3. Your flat-planet solution flies a lunar ascent to orbital speed. What is wrong with it?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m09.L1`. It comes back at your next review.

## Sources and further reading

All statements in this lesson are checked in `sources/m09.md`.

* B. Mahajan, G. L. Condon, "Enhancements to Space Shuttle Powered Explicit
  Guidance for Planetary Ascent and Descent", AAS 25-844, 2025
  (NTRS 20250011251): the costate derivation of the linear and bilinear
  tangent laws.
* J. M. Hanson, M. W. Shrader, C. A. Cruzen, "Ascent Guidance Comparisons",
  *J. Astronautical Sciences* 43(3), 1995 (NTRS 19970022700).
* S. Han, B.-U. Jo, K. Ho, "Terminal Soft Landing Guidance Law Using
  Analytic Gravity Turn Trajectory", arXiv:2409.01465, 2024.
* T. J. Brand, D. W. Brown, J. P. Higgins, "Unified Powered Flight
  Guidance", Space Shuttle GN&C Equation Document No. 24, 1973
  (NTRS 19740004402): a flight implementation of linear tangent guidance.
