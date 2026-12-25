# m08.L2 Universal variables and Lambert's problem: claims table (v7)

Lecture: `L2_lambert.py`, script: `L2_lambert.script.md` (90 passages, 29 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.4 | Lambert first formed the solution of this problem in 1761. The name: Lambert's problem. | Vallado §7.6, p. 467 |
| open.5 | Intercept, rendezvous and interplanetary transfers need it. Every point of a launch map comes from a Lambert solution. | Vallado §12.3, p. 954 |
| throw.7 | The transfer with minimum energy has the smallest semimajor axis. A smaller one does not reach the second point. | Vallado §7.6.1, pp. 470 and 472 |
| ways.2 | Two paths satisfy the two positions in a given time: the short way and the long way, Fig. 7-8. With the direction given, the solution is unique. | Vallado §7.6, p. 468, Fig. 7-8 |
| ways.4 | A transfer must not pass through the Earth. The Lambert routine does not test this. | Vallado §7.7, p. 499 |
| ways.5 | Eq. (7-33), the cosine of the transfer angle from the dot product. | Vallado §7.6, p. 469, Eq. (7-33) |
| ways.9 | With a transfer angle of 180° most techniques fail, and the plane of the transfer is not determined. | Vallado §7.6, p. 468 |
| plan.6 | Sundman (1912) introduced the transformation that leads to the universal variable. | Vallado §2.2.4, p. 58 |
| chi.2 | Eq. (2-40): the rate of χ is √μ/r. | Vallado §2.2.4, p. 58, Eq. (2-40) |
| chi.3 | χ/√a = ΔE. | Vallado §2.2.4, p. 62 |
| chi.4 | α = 1/a is used for all orbits: positive for ellipses, zero for parabolas, negative for hyperbolas. | Vallado §2.3, p. 93 |
| chi.8 | Eq. (2-49) and the forms with hyperbolic functions for ψ < 0. The lecture writes z, C, S for ψ, c₂, c₃. | Vallado §2.2.4, p. 62, Eq. (2-49) |
| chi.9 | c₂ = 1/2 and c₃ = 1/6 at ψ = 0, with a smooth transition between the kinds of orbit. | Vallado §2.2.4, p. 63 |
| near.7 | Algorithm 1 treats |ψ| < 1e-6 as a special case. The lecture asks for a series and leaves the limit and the terms to the learner. | Vallado §2.2.4, p. 63 |
| fly.1 | Eq. (2-50), first line. With ψ = αχ² it is the form of the lesson. | Vallado §2.2.4, p. 62, Eq. (2-50) |
| fly.2 | Algorithm 8: Newton steps for χ. The divisor of the step is the distance r. | Vallado §2.3, pp. 93 to 94 |
| fly.5 | r = f r₀ + g v₀. | Vallado §2.3, p. 94 |
| fly.7 | v = ḟ r₀ + ġ v₀. | Vallado §2.3, p. 94 |
| fly.8 | Eq. (2-63), f ġ − ḟ g = 1, from the angular momentum. Algorithm 8 uses it as a check. | Vallado §2.3.1, pp. 83 to 84, Eq. (2-63) |
| knob.4 | The variables y and A turn the problem into a search over ψ alone. | Vallado §7.6.4, pp. 490 to 491 |
| knob.5 | y from ψ, then the time from y and ψ. | Vallado §7.6.4, pp. 490 to 491 |
| knob.6 | Fig. 7-13: hyperbolic for negative ψ, parabolic at zero, elliptical for positive ψ. | Vallado §7.6.4, p. 492, Fig. 7-13 |
| knob.9 | Algorithm 58 searches ψ with bisection. | Vallado §7.6.4, p. 493 |
| knob.11 | Newton fails to converge on many difficult (hyperbolic) orbits. Bisection works for all orbit types and is only about 5 % slower. | Vallado §7.6.4, p. 491 |
| knob.12 | If y is negative, the lower limit of ψ is moved up until y > 0. | Vallado §7.6.4, p. 493 |
| map.4 | Porkchop plot: departure date and arrival date on the axes, each point from a Lambert solution, Fig. 12-7. | Vallado §12.3, pp. 954 to 955, Fig. 12-7 |
| map.5 | The name, and its use for the choice of launch dates. | Vallado §12.3, p. 954 |
| map.6 | c₃ = v∞². | Vallado §1.3.3, p. 27 and §12.2, p. 950 |
| map.7 | The best Type I transfer to Mars in 2018 has c₃ = 7.7 km²/s². | Vallado §12.3, p. 956 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| throw.4 to throw.6 | 7000 km and 12 000 km, 110° apart. 27, 40, 70 and 120 minutes: hyperbola, then three ellipses, highest point 16 636 km for 120 minutes | start velocity found by flying, compared with the universal-variable solution in gnclab-sources |
| ways.3 | long way in 40 minutes: closest point 2863 km from the centre | the same |
| near.3 | (1 − cos 10⁻⁶)/10⁻¹² = 0.500044 in double precision | evaluated |
| fly.3, fly.6 | r₀ = (7000, 0, 0) km, v₀ = (1.5, 8.6, 0) km/s, 40 minutes: χ = 143.2, 161.9, 161.4, 161.4 √km, f = −0.51, g = 1419 s | universal variables, compared with the integrated orbit |
| knob.6, knob.12 | flight time 27.8 minutes at z = 0, y becomes zero near z = −5.7 | y and time formula of the lesson |
| knob.10 | bisection from −4 to 12: 48.9, 27.8, 37.4, 42.8, 40.0 minutes, 31 steps to 10⁻⁶ s, z = 2.495 | bisection |
| check.1, check.3 | 8.900 km/s, miss 2.7 mm | universal variables both ways |
| map.3 | sum of two kicks between the circles: 3.68, 3.04, 7.22 km/s for 40, 50, 90 minutes | vector differences |
| map.7 | √7.7 = 2.77 | closed form |

## Pictures

The Earth, the two points and all transfer paths are to scale. The paths come from integrated flights. The curves in p_plan_5, p_chi_6 and p_fly_2 and the rings in p_map_5 are sketches. In p_near_4 the digits are cut after 16 decimals. A computer cuts in binary, which is why the real result is 0.500044 and not exactly one half.

## Not shown on purpose

The size of the minimum-energy ellipse and its construction (D2). The terms of the series of C (D3). The formulas for f, g and their rates in symbols, and the step from f and g to the two velocities ("get them yourself" in the lesson). A transfer angle for given vectors and the injection from a parking orbit (drills). The valleys and the ridge of the notebook's map. The picture file holds no Lambert or Kepler solver.
