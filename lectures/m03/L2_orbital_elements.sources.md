# m03.L2 Classical orbital elements: claims table (v7)

Lecture: `L2_orbital_elements.py`, script: `L2_orbital_elements.script.md` (94 passages, 60 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.3 | The two-line element set of the U.S. military, publicly available. The numbers on screen are the ones of the printed example. | Vallado §2.4.2, pp. 105–107 |
| open.5 | The three constants of the last lecture: h, the eccentricity vector and the energy. | Vallado §1.3, pp. 23–30 |
| six.1 | Six quantities define the state of a satellite. | Vallado §2.4, p. 95 |
| six.3 | Observations give position and velocity. These vectors do not describe the orbit well to a person. | Vallado §2.5, p. 112 |
| six.5 | The six classical elements and what they mean. | Vallado §2.4.1, pp. 95–100, Fig. 2-16 |
| six.6 | Without perturbations only the true anomaly changes. | Vallado §2.3.1, p. 80 |
| six.8 | The state and the elements hold the same information. | Vallado §2.4, p. 95 |
| six.9 | Repeats six.6 and six.8. | Vallado §2.4, p. 95; §2.3.1, p. 80 |
| frame.1 | Size and shape of a conic: semi-major axis and eccentricity. | Vallado §1.2.1, pp. 13–14 |
| frame.3 | The equator is the fundamental plane, the axis K goes through the North Pole. | Vallado §3.3.2, p. 151 |
| frame.5 | The vernal equinox: the Sun crosses the equator from south to north, about March 21. I points to it. | Vallado §3.2.1, pp. 146–147, Fig. 3-7; §3.3.2, p. 151 |
| frame.6 | J is 90 degrees to the east in the equator. The origin is the center of the Earth. The frame does not turn with the Earth. | Vallado §3.3.2, p. 151 |
| frame.8 | Repeats frame.3, frame.5 and frame.6. | Vallado §3.3.2, p. 151 |
| plane.2 | The inclination is the tilt of the orbital plane. | Vallado §2.4.1, p. 99 |
| plane.3 | Equatorial and polar orbits. The inclination of the Space Station is about 51.6 degrees. | Vallado §2.4.1, p. 99 |
| plane.4 | The range of the inclination is 0 to 180 degrees. | Vallado §2.4.1, p. 99 |
| plane.5 | The inclination is the angle between K and h. From 90 to 180 degrees the orbit is retrograde. | Vallado §2.4.1, p. 99 |
| plane.6 | The ascending node: crossing of the equator from south to north. | Vallado §2.4.1, p. 99 |
| plane.7 | The right ascension of the ascending node, measured eastward from I. | Vallado §2.4.1, p. 99 |
| plane.9 | The node vector n = K × h. | Vallado §2.4.1, p. 99, Eq. (2-83) |
| plane.10 | cos i = h_K/h and cos Ω = n_I/n. | Vallado §2.4.1, p. 99, Eqs. (2-82) and (2-84) |
| plane.11 | Repeats plane.2 and plane.7. | Vallado §2.4.1, p. 99 |
| inside.2 | The argument of perigee (here: of periapsis), from the ascending node to periapsis in the direction of the motion. | Vallado §2.4.1, p. 100 |
| inside.3 | cos ω = n·e/(n e). | Vallado §2.4.1, p. 100, Eq. (2-85) |
| inside.6 | cos ν = e·r/(e r). | Vallado §2.4.1, p. 100, Eq. (2-86) |
| inside.7 | All six elements in one picture. | Vallado §2.4.1, pp. 95–100, Fig. 2-16 |
| inside.8 | Only ν changes without perturbations. With perturbations the five others are slow variables, the coordinates are fast. | Vallado §2.3.1, p. 80; §9.2, p. 615 |
| inside.9 | Repeats inside.7 and inside.8. | Vallado §2.4.1, pp. 95–100; §2.3.1, p. 80 |
| back.2 | The three vectors at the start of the algorithm RV2COE. | Vallado §2.5, pp. 112–113 |
| back.4 | Energy, a = −μ/(2ξ), and e as the length of the eccentricity vector. | Vallado §2.5, p. 114, Algorithm 9 |
| back.5 | The inclination from h_K/h. | Vallado §2.5, p. 114, Algorithm 9 |
| back.6 | The node from n_I/n. | Vallado §2.5, p. 114, Algorithm 9 |
| back.7 | ω and ν from their dot products. | Vallado §2.5, p. 114, Algorithm 9 |
| back.9 | Repeats back.2 to back.7. | Vallado §2.5, pp. 112–114 |
| trap.5 | The inclination ends at 180 degrees and needs no check. The other three go to 360 degrees. | Vallado §2.4.1, pp. 99–100 |
| trap.6 | One quadrant check for each of the three angles. The check itself is NOT shown (exercise). | Vallado §2.4.1, pp. 99–100; §2.5, p. 114 |
| trap.10 | Many satellites have orbits close to circular or equatorial. | Vallado §2.4.1, p. 101 |
| trap.11 | Repeats trap.5 and trap.6. | Vallado §2.4.1, pp. 99–100 |
| there.1 | The task of COE2RV. | Vallado §2.6, p. 116 |
| there.3 | The perifocal frame PQW. | Vallado §3.3.3, p. 155 |
| there.4 | The position in PQW. | Vallado §2.6, p. 116, Eq. (2-104) |
| there.5 | The velocity in PQW. | Vallado §2.6, p. 117, Eq. (2-106) |
| there.6 | At ν = 0 the velocity points along Q. | Vallado §2.6, p. 117, Eq. (2-106) |
| there.8 | The three turns with Ω, i and ω, and the elementary matrices. | Vallado §2.6, pp. 118–119; §3.4.1, p. 162, Eq. (3-15) |
| there.9 | A 3-1-3 sequence. The order of the matrices is NOT shown (exercise). | Vallado §2.6, pp. 118–119 |
| there.11 | Both algorithms can be tested with the same data. | Vallado §2.6, p. 118 |
| there.12 | Repeats there.4, there.5 and there.8. | Vallado §2.6, pp. 116–119 |
| none.1 | Orbits that are close to circular or equatorial need other angles. | Vallado §2.4.1, p. 101 |
| none.2 | A circular orbit has no periapsis: ω and ν are undefined. The argument of latitude u = ω + ν remains. | Vallado §2.4.1, p. 100 and p. 102, Eqs. (2-89) and (2-90) |
| none.3 | An equatorial orbit has no node. The true longitude of periapsis remains. | Vallado §2.4.1, p. 99 and p. 101, Eq. (2-87) |
| none.4 | Circular and equatorial: the true longitude. | Vallado §2.4.1, p. 103, Eq. (2-92) |
| none.5 | Undefined angles are set to zero, and the combined angle takes the free place. The lesson uses the same convention. | Vallado §2.6, pp. 117–118, Eqs. (2-105) and (2-107) |
| none.6 | We never see perfectly circular and equatorial orbits. | Vallado §2.4.1, p. 101 |
| none.7 | Near the limits some angles change fast. | Vallado §2.4.1, p. 98, footnote |
| none.9 | u = ω + ν. | Vallado §2.4.1, p. 102, Eq. (2-90) |
| none.10 | Other sets of elements for these cases, for example equinoctial elements. | Vallado §2.4.1, p. 98, footnote; §2.4.3, p. 108 |
| none.11 | Repeats none.2 to none.5. | Vallado §2.4.1, pp. 98–103 |
| recap.2 | Repeats inside.7. | Vallado §2.4.1, pp. 95–100 |
| recap.3 | Repeats back.9. | Vallado §2.5, pp. 112–114 |
| recap.4 | Repeats there.12. | Vallado §2.6, pp. 116–119 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| open.1, six, back | the example orbit: a = 12 000 km, e = 0.25, i = 60°, Ω = 30°, ω = 50°, ν = 70° gives r = (−6732, 1295, 7773) km and v = (−4.95, −4.02, −1.75) km/s. The running numbers use the time-true motion | two-body motion |
| open.2 | a satellite at 400 km flies 7.67 km/s | circular speed |
| back.4 | energy −16.61 km²/s², a = 12 000 km, e = 0.25 | from r and v |
| back.5 | h_z = 33 482, h = 66 965 km²/s (rounded to 33 500 and 67 000), ratio 0.5, angle 60° | from r and v |
| back.6 | n_x/n = 0.866, angle 30° | from r and v |
| back.7 | angles 50° and 70° | from r and v |
| trap.2–4 | cos 70° = cos 290° = 0.342. The two places are 19 478 km apart | the example orbit |
| trap.9 | cos(10⁻⁶) = 1 − 5·10⁻¹³ = 0.9999999999995. In double precision the arc cosine gives the angle back with a relative error of 4.4·10⁻⁵ | computed |
| there.6 | e + cos 0 = 1.25 | arithmetic |
| none.7 | r_a − r_p = 2 a e = 14 m | arithmetic |
| none.8, none.9 | a = 7000 km, e = 10⁻⁶, i = 50°, Ω = 40°, ω = 30°, ν = 110°. After +1 cm/s along the velocity: ω = 117.8°, ν = 22.2°, u = 140.0° | computed |

## Not shown on purpose

The sign test for the quadrant of each angle, the order of the matrices of A_PN, the radial velocity (derivation D3), the flight-path angle (D4), a formula for a small inclination that keeps its digits, and the answers to the check-yourself questions. The picture with the two places of the same cosine has no velocity arrows.

## Names

Vallado writes I, J, K for the axes of the frame of the Earth, ξ for the energy and "argument of perigee". The course writes x̂, ŷ, ẑ, ε and "argument of periapsis".
