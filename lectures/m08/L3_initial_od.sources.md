# m08.L3 Initial orbit determination: claims table (v7)

Lecture: `L3_initial_od.py`, script: `L3_initial_od.script.md` (82 passages, 36 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Piazzi of Palermo discovered Ceres on 1 January 1801 and observed it until 11 February, when the Sun obscured it. | Vallado §7.1, p. 425 |
| open.2 | Only about 9° of the orbit could be observed. | Vallado §7.1, p. 425 |
| open.3 | Gauss predicted where Ceres would reappear. On 7 December 1801, Zach and Olbers observed it very near to Gauss's prediction. | Vallado §7.1, p. 425 |
| start.4 | If the initial nominal is not near the global minimum, the iteration may diverge or converge on an incorrect value. | Vallado §10.3, p. 756 |
| start.5 | When little is known about the orbit, the initial (nominal) orbit comes from the techniques of Chapter 7 (initial orbit determination). | Vallado §10.4, p. 766 |
| start.6 | The state requires six independent quantities. | Vallado §7.3, p. 433 |
| three.1 | Some sensors give only position vectors. Three of them give the velocity. | Vallado §7.5, p. 454 |
| three.6 | Gibbs is considered a pioneer of vector analysis. Algorithm 54: N, D, S. The input is r₁, r₂, r₃, without times. | Vallado §7.5.1, pp. 455 and 460 |
| three.7 | Algorithm 54, v₂ = (L_g/r₂) D × r₂ + L_g S with L_g = √(μ/(ND)). | Vallado §7.5.1, p. 460 |
| three.9 | The vectors must be in time order. Another order gives erroneous results. | Vallado §7.5.1, p. 454 |
| three.10 | Set the tolerance for the coplanar test before solving the problem. Real data from a sensor site can be off by as much as 2° or 3°. | Vallado §7.5.1, pp. 455 and 460 |
| close.1 | The pass of a satellite over a sensor site usually gives hundreds of observations that are very close together. | Vallado §7.5.2, p. 461 |
| close.2 | Gibbs works "tolerably" with angles as close as about 1°, but quickly degrades with smaller angles. | Vallado §7.5.1, p. 459 |
| close.6 | The accelerations are replaced with two-body motion, r̈ = −μ r/r³. | Vallado §7.5.2, p. 465 |
| close.7 | Algorithm 55, Herrick-Gibbs. "Only the times" and "gravity" are the two parts of each bracket (wording of the lesson). | Vallado §7.5.2, p. 466 |
| close.10 | With 3° between the vectors the results may be acceptable, 70° gives erroneous results. The closer the vectors, the greater the impact of observational errors. | Vallado §7.5.2, p. 462 |
| close.11 | Crossover between 1° and 5°. Below 1° Herrick-Gibbs is superior, above 5° Gibbs. | Vallado §7.5.2, p. 467 |
| look.1 | Optical sensors take pictures. The place of the satellite is compared with known stars, which gives the direction but no range. | Vallado §7.3, p. 433 |
| look.2 | Each observation is a pair of topocentric right ascension and declination. | Vallado §7.3, p. 434 |
| look.4 | Eq. (7-4), L̂ = [cos δ cos α, cos δ sin α, sin δ]. | Vallado §7.3, p. 434, Eq. (7-4) |
| look.6 | Eq. (7-5), r = ρ L̂ + r_site. The lesson writes R for r_site. | Vallado §7.3, p. 434, Eq. (7-5) |
| look.7 | The site vectors are in the inertial (ECI) frame, one for each observation. | Vallado §7.3.2, p. 442 |
| look.9 | Three sets of angular measurements give the six independent quantities. Gauss used three observation times for Ceres (p. 425). | Vallado §7.3.1, p. 435 |
| plane.2 | Gauss's technique assumes that the three position vectors lie in a single plane. | Vallado §7.3.2, p. 439 |
| plane.3 | Eq. (7-14), c₁r₁ + c₂r₂ + c₃r₃ = 0 with c₂ = −1. | Vallado §7.3.2, p. 439, Eq. (7-14) |
| plane.9 | r_i = f_i r₂ + g_i v₂ and the expressions for c₁ and c₃. | Vallado §7.3.2, p. 439 |
| plane.10 | The velocity is still unknown, therefore f and g are not known yet. | Vallado §7.3.2, p. 440 |
| first.1 | The series form of f and g is used, with u = μ/r₂³. | Vallado §7.3.2, p. 440 |
| first.2 | ρ₂ = d₁ + d₂u. The lesson writes A + μB/r₂³. | Vallado §7.3.2, p. 441 |
| first.3 | Eq. (7-6), the square of r = ρ L̂ + r_site. | Vallado §7.3, p. 435, Eq. (7-6) |
| first.7 | Eq. (7-16), a polynomial of degree eight with the powers 8, 6, 3 and 0. | Vallado §7.3.2, p. 441, Eq. (7-16) |
| first.8 | The choice between the positive real roots is a difficulty. | Vallado §7.3.2, p. 441 |
| again.1 | On the iterations, the f and g functions should be used instead of the series (after Prussing and Conway). | Vallado §7.3.2, p. 441 |
| again.2 | Solve again and repeat until the slant ranges converge. | Vallado §7.3.2, p. 442 |
| again.7 | Works best below about 60° between the observations and performs remarkably well at 10° or less (after Long et al.). | Vallado §7.3.2, p. 439 |
| again.8 | The technique seldom finds an exact answer. It is best suited for use with differential correction. | Vallado §7.3.2, p. 442 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| three.2, three.7 | orbit with a = 9000 km and e = 0.1, places after 0, 15 and 30 minutes: 46.2° and 45.6° apart, 8276, 8104 and 8391 km, speed in the middle 7.354 km/s | conic |
| three.9 | the reverse order gives exactly −v₂ | Gibbs in gnclab-sources |
| close.4, close.5 | places after 0, 60 and 120 s (3.0° apart): straight way / time = 7230.8 m/s, true speed 7233.9 m/s | conic |
| close.8 | velocity error 3.1 m/s without and 1.7 mm/s with the μ terms | Herrick-Gibbs in gnclab-sources |
| look.7 | station at 35° latitude, 240 s: 91 km | rotation with 7.292115 · 10⁻⁵ rad/s |
| plane.4 | c₁ = 0.700, c₃ = 0.698 | linear equations |
| first.6, first.9 | satellite at a = 7200 km, e = 0.01, looks at −120, 0, 120 s, 7° of the orbit between them: root 7171 km, true 7175 km, first place wrong by 4.3 km | Gauss in gnclab-sources |
| again.3, again.4 | middle distance 874.39, 880.17, 878.14, 878.85 … 878.67 km, error about 0.35 of the one before, 19 rounds to 0.1 mm | the same |
| again.6 | for long arcs and eccentric orbits, the plain loop often jumps between two sets of ranges | 250 random cases, not on screen |
| which.2, which.3 | 10 s on the radar orbit: 0.5° | conic |

## Pictures

The radar example is to scale. The pictures of the telescope, the wires and the orbit of Ceres are sketches. In p_close_3 to p_close_6 the orbit is bent much more than in reality. The two curves in p_first_4 to p_first_6 belong to the example. The curves in p_first_8 and the points in p_again_6 are sketches. The hills in the fog are a made-up function.

## Not shown on purpose

The series of f and g (D4 and a drill) and of c₁ and c₃. A, B and the coefficients of the polynomial. The result of the dot products ("work this out on paper"). The formula of the coplanarity angle and a line of sight for given angles (drills). The error curves of Gibbs and Herrick-Gibbs with noise (notebook). Answers to the three questions at the end of the lesson. The picture file holds none of the four methods.
