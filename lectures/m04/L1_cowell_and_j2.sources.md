# m04.L1 Cowell's method and the J2 acceleration: claims table (v7)

Lecture: `L1_cowell_and_j2.py`, script: `L1_cowell_and_j2.script.md` (120 passages, 56 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
SciPy
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.5 | Without the oblateness of the central body, the position of any satellite can't be predicted accurately over a long time. | Vallado §8.2, p. 519 |
| miss.1 | The list of the usual perturbing forces. | Vallado §8.2, p. 519 |
| miss.2 | Perturbations are deviations from an ideal or undisturbed motion. | Vallado §8.2, p. 519 |
| miss.4 | Near the Earth: first the oblateness, then drag. In the last revolutions drag can be stronger. Farther out, third bodies and the radiation pressure of the Sun dominate. | Vallado §8.6.2, p. 551 |
| miss.5 | About 21 km between the equatorial and the polar radius. At scale, the figure looks like a circle. | Vallado §3.2.2, p. 135, Fig. 3-2 |
| miss.10 | Repeats miss.4 and open.5. | Vallado §8.2, p. 519; §8.6.2, p. 551 |
| cowell.2 | The equation of two bodies plus the perturbing accelerations. Each effect is added linearly. | Vallado §8.4, p. 525, Eq. (8-3) |
| cowell.3 | Cowell and the eighth satellite of Jupiter. Cowell and Crommelin and the comet of Halley. The book separates "formulation" and "method"; the passage says that the second word is used in everyday language. | Vallado §8.1, p. 518; §8.4, p. 526 |
| cowell.4 | Six equations of first order. | Vallado §8.4, p. 526 |
| cowell.6 | The accelerations are usually evaluated in the frame of the Earth, but the integration is done in an inertial frame. | Vallado §8.6.1, p. 549 |
| cowell.8 | Encke integrates the difference from a reference orbit. It was popular when computing was limited. | Vallado §8.1, p. 518; §8.3, p. 523 |
| cowell.9 | A numerical result is only valid for the given data. New data needs a new integration. | Vallado §8.2, pp. 519–520 |
| cowell.10 | Repeats cowell.2. | Vallado §8.4, p. 525, Eq. (8-3) |
| steps.2 | The example with the rate cos(t). The exact value is 0.479 425 5. | Vallado §8.2, pp. 520–521, Examples 8-1 and 8-2 |
| steps.3 | One step of 0.5: 0.5. | Vallado §8.2, p. 521, Example 8-2 |
| steps.4 | Five steps of 0.1: 0.485 146 8. | Vallado §8.2, p. 521, Example 8-2 |
| steps.6 | A very small step costs too much time, and at some point roundoff and truncation errors overwhelm the benefit. | Vallado §8.2, pp. 520–521 |
| steps.7 | The classical Runge Kutta method of fourth order: four rates and a weighted average. | Vallado §8.5, pp. 528–529, Eq. (8-6), Fig. 8-2 |
| steps.8 | About 100 steps per revolution for standard applications. The rule doesn't hold for eccentric orbits with a fixed step. | Vallado §8.5, p. 536 |
| steps.9 | Landsat 4 and 6, about 800 km: a step of one minute gives an error of about 47 m. | Vallado §8.5, p. 536 |
| steps.10 | A step of three minutes gives about 936 m (average). | Vallado §8.5, p. 536 |
| steps.11 | Eccentric orbits need a variable step: too small near apogee, maybe too large near perigee. | Vallado §8.5, p. 527 and p. 536 |
| steps.12 | Repeats steps.8 and steps.11. | Vallado §8.5, p. 527 and p. 536 |
| trust.2 | Runge Kutta Fehlberg: two integrations of different order at each step. The step follows from their difference. | Vallado §8.5, p. 530 |
| trust.4 | The solver keeps the estimate of the local error below atol + rtol·|y|. | SciPy 1.18 documentation, solve_ivp |
| trust.5 | The default values are rtol = 1e-3 and atol = 1e-6. | SciPy 1.18 documentation, solve_ivp |
| trust.12 | Repeats trust.2 and trust.5. | Vallado §8.5, p. 530; SciPy 1.18 documentation, solve_ivp |
| hill.2 | The gradient: the rate of change of a scalar function in a direction. A vector. The map of the mountains is our own picture. | Vallado §8.2, p. 522 |
| hill.3 | The three partial derivatives. | Vallado §8.2, p. 522 |
| hill.4 | The gradient of μ/r is the acceleration of two bodies. | Vallado §8.2, pp. 522–523 |
| hill.8 | Two conventions. The book and the course take the potential function as the negative potential energy. | Vallado §8.2, p. 522 |
| hill.10 | The potential of a body is the sum (the integral) over its mass elements. | Vallado §8.6.1, p. 538 |
| hill.11 | Repeats hill.4. | Vallado §8.2, pp. 522–523, Eqs. (8-1) and (8-2) |
| belt.6 | The potential. The arrows are its gradient, computed numerically at 500 km. True directions, true ratio of the lengths. | Vallado §8.6.1, p. 545, Eq. (8-21); p. 540 |
| formula.1 | The term with l = 2, m = 0, with J2 = −C2,0. | Vallado §8.6.1, p. 545, Eq. (8-21) |
| formula.2 | The common factor μ/r. | Vallado §8.6.1, p. 545, Eq. (8-21) |
| formula.3 | J2 is the negative of C2,0. The coefficients are found from observations of satellites. J2 = 0.001 082 63. | Vallado §8.6.1, pp. 545–547, Eqs. (8-20) and (8-23); constants table |
| formula.4 | The factor (R/r)². | Vallado §8.6.1, p. 545, Eq. (8-21) |
| formula.5 | P2 of the sine of the geocentric latitude. Legendre polynomials. | Vallado §8.6.1, p. 540 and p. 545 |
| formula.6 | P2(x) = (3x² − 1)/2. The values are P2(0) = −1/2 and P2(1) = 1. | Vallado §8.6.1, p. 540, Eq. (8-11) |
| formula.8 | Term 0 is the point mass. Term 1 vanishes for an origin at the centre of mass. The zonal terms are bands of latitude. | Vallado §8.6.1, p. 545 and p. 547 |
| formula.9 | J2/|J3| = 427 from the table. The text on p. 547 says "almost 1000 times", and the table doesn't support that. The lecture uses the table. | Vallado, constants table, inside back cover |
| formula.12 | Repeats formula.1. | Vallado §8.6.1, p. 545, Eq. (8-21) |
| spin.2 | For m = 0 the dependence on longitude vanishes. The field is symmetric about the polar axis. | Vallado §8.6.1, p. 547 |
| spin.4 | General precession about 50 arc seconds per year in longitude. The nutation is a small oscillation of the axis. | Vallado §3.7, pp. 206–207 |
| spin.6 | Sectoral terms look like the sectors of an orange, tesseral terms like tiles. | Vallado §8.6.1, pp. 548–549 |
| spin.7 | Evaluated in the frame of the Earth, integrated in an inertial frame. | Vallado §8.6.1, p. 549 |
| spin.8 | Repeats spin.2. | Vallado §8.6.1, p. 547 |
| keep.4 | The gravity of the central body is conservative. The total energy of such a system is constant. | Vallado §8.2, pp. 521–522 |
| keep.5 | The energy with the full potential function. The sign follows the convention of p. 522. That E is constant is derivation D2 of the learner; the lecture shows only the computed curve. | Vallado §8.2, pp. 521–522 |
| keep.10 | For m = 0, ∂U/∂λ is zero. So the pull has no part along the direction of the longitude. | Vallado §8.6.1, p. 550, Eq. (8-25) |
| keep.12 | Drag isn't conservative. The terms that turn with the Earth: spin.6. | Vallado §8.2, pp. 521–522; §8.6.2, p. 551 |
| recap.1 | Repeats open.5. | Vallado §8.2, p. 519 |
| recap.2 | Repeats cowell.2. | Vallado §8.4, p. 525, Eq. (8-3) |
| recap.3 | Repeats formula.1. | Vallado §8.6.1, p. 545, Eq. (8-21) |
| recap.4 | Repeats keep.4 and keep.10. | Vallado §8.2, pp. 521–522 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| open.3, miss.8 | 1119 km after one day between the orbit of a point and the orbit with J2 (circle at 420 km, 51.6°, start at the equator to the north) | both orbits integrated |
| miss.9 | 311 km, if the same circle starts 50° after the equator | the same |
| open.4 | Berlin to Paris: 877 km | coordinates of the cities, sphere |
| miss.8 | 15.5 turns per day (period 92.97 min) | μ and R |
| steps.4 | error 0.0206 with one step, 0.0057 with five steps, ratio 3.6 | sin 0.5 |
| steps.8 | 0.93 min for 1/100 turn at 420 km | period |
| steps.10 | 936/47 = 19.9 | arithmetic |
| trust.3 | about 40 steps per turn from 2.9 min to 58 min (500 km × 39 000 km, DOP853) | integration |
| trust.6 | 0.001 · 6798 km = 6.8 km | arithmetic |
| trust.7 | with the default settings (state in m, point mass): below 100 km after 81 min, below the ground after 2 h 17 min | integration with SciPy |
| hill.5, hill.6 | μ/r = 57.9518 and 57.9434 km²/s², difference 0.0084, μ/r² = 8.4 m/s² | μ and R |
| belt.3, belt.4 | a ring with 0.3 of the distance pulls 7 % harder in its plane and 12 % less on its axis than a point | sum over the ring |
| belt.5–belt.10 | the gradient at 500 km: in at the equator, out at the pole, ratio 2.00 | numerical gradient |
| belt.8 | the pull on the ground: 9.814 m/s² at the equator, 9.832 m/s² at the pole (with J2, without rotation) | numerical gradient |
| formula.10 | extra pull at 500 km: 1.40·10⁻³ of μ/r². 70 kg · 0.0014 = 98 g | numerical gradient |
| keep.2–keep.6 | the old energy goes up and down six times in three turns. a swings by 12.0 km. The energy with J2 and h_z change by less than 10⁻¹² (relative) | integration |
| test.7 | R² in m² instead of km²: factor 10⁶ | arithmetic |

## Pictures

The Earth is drawn much flatter than it is, and the belt much larger. The screen says "not to scale" in miss.5. The drift lines in test.3 and test.4, the curves in trust.11 and the turning orbit in miss.2 are sketches without numbers. The wrong J2 in test.5 is an invented typing error.

SciPy documentation: read from the installed SciPy 1.18.1 (`help(scipy.integrate.solve_ivp)`).

## Not shown on purpose

The components of the J2 acceleration (derivation D1), the expanded J2 term of the energy (D2), the J2 acceleration in mm/s² and its radial part against the latitude (drills), the J2 energy in kJ/kg (drill), the rate of the node (lecture 2), recommended values for rtol and atol, and the curve of the error against rtol (the learner predicts it first).
