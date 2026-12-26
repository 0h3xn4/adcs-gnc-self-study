# m04.L4 TLEs, SGP4 and ground tracks: claims table (v7)

Lecture: `L4_tle_sgp4.py`, script: `L4_tle_sgp4.script.md` (127 passages, 77 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
**Levit & Marshall 2010** = C. Levit, W. Marshall, "Improved orbit predictions using two-line elements", arXiv:1002.2277v1.
**Acciarini et al. 2024** = G. Acciarini, A. G. Baydin, D. Izzo, "Closing the gap between SGP4 and high-precision propagation via differentiable programming", arXiv:2402.04830v5.
**sgp4 2.27 documentation** and **sgp4/io.py** = the description and the module of the installed Python package `sgp4`, version 2.27.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | The collision of Iridium 33 and Cosmos 2251 was the first documented collision of two satellites. The paper dates it to January 2009, so the lecture only says "at the beginning of 2009". | Levit & Marshall 2010, §1, p. 2 |
| open.3 | For the majority of other objects, the publicly available TLEs are the only source of knowledge for an owner. | Levit & Marshall 2010, §1, p. 2 |
| open.4 | ESA used public TLEs to initially screen ERS-2 and Envisat for conjunctions. | Levit & Marshall 2010, §2, p. 3 |
| card.1 | The element set of the ISS that the documentation uses as its example (9 December 2019). | sgp4 2.27 documentation, Usage |
| card.2 | Two-line element set (TLE), similar but not identical to the classical elements. | Vallado §2.4.2, p. 105 |
| card.3 | The United States Space Force tracks objects in space and releases their TLEs on a public website. | Acciarini et al. 2024, §1, p. 2 |
| card.5 | TLE is an old punch-card fixed-width format. The holes on the drawn card are a sketch. | sgp4 2.27 documentation, Double-checking your TLE lines |
| card.6 | Two lines of 69 characters each. Why things were left out is our explanation. | Acciarini et al. 2024, §1, p. 2 |
| card.7 | The reference code reads fixed columns. Inclination: line 2, columns 9–16. | sgp4/io.py, twoline2rv |
| card.8 | The format is very sensitive to the right number of spaces in the right columns. The example with one space less is computed. | sgp4 2.27 documentation, Double-checking your TLE lines |
| card.9 | Line number and satellite number, in both lines. | Vallado §2.4.2, p. 107, Fig. 2-19 |
| card.10 | International designator: year, launch number, piece. | Vallado §2.4.2, p. 107, Fig. 2-19 |
| card.11 | The industry is moving away from the TLE format, because it will soon run out of satellite numbers. | sgp4 2.27 documentation, Using OMM elements instead of TLE |
| card.12 | Repeats card.6 and card.7. | sgp4/io.py, twoline2rv |
| orbit.1 | The fields of line 2. | Vallado §2.4.2, p. 107, Fig. 2-19 |
| orbit.2 | Field and unit of the inclination. | Vallado §2.4.2, pp. 106–107, Fig. 2-19 |
| orbit.3 | Field and unit of the right ascension of the node. | Vallado §2.4.2, pp. 106–107, Fig. 2-19 |
| orbit.4 | The field of the eccentricity. | Vallado §2.4.2, p. 107, Fig. 2-19 |
| orbit.5 | The implied decimal point. | Vallado §2.4.2, p. 107, Fig. 2-19 |
| orbit.6 | Argument of perigee and mean anomaly (used instead of the true anomaly). | Vallado §2.4.2, pp. 106–107, Fig. 2-19 |
| orbit.8 | The list of the elements contains the mean motion, in rev/day. | Vallado §2.4.2, p. 106, Eq. (2-97) |
| orbit.12 | Repeats orbit.2 to orbit.8. | Vallado §2.4.2, pp. 106–107, Eq. (2-97), Fig. 2-19 |
| time.2 | The time is based on UTC. | Vallado §2.4.2, p. 106 |
| time.3 | Two-digit year: below 57 is 20xx, otherwise 19xx. Sputnik as the reason is general knowledge (time.4). | sgp4/io.py, twoline2rv |
| time.5 | Day of the year with a fraction. The date and the time are computed. | sgp4/io.py, twoline2rv |
| time.7 | B* is a drag-like parameter, proportional to c_D A/m. So it goes the other way than B. | Vallado §2.4.2, p. 106, Eq. (2-97) |
| time.8 | B* in 1/Earth radii, with an implied decimal point and an exponent. | Vallado §2.4.2, p. 107, Fig. 2-19 |
| time.9 | B* can appear as a negative number (footnote). | Vallado §2.4.2, p. 106 |
| time.10 | B* is an arbitrary free parameter in the differential correction. Maneuvers, solar pressure and model errors go into it (Vallado). It often absorbs force model errors (Acciarini). | Vallado §2.4.2, p. 106; Acciarini et al. 2024, §1, p. 2 |
| time.11 | Sum of the digits of the first 68 columns, a minus sign counts as 1, modulo 10. | sgp4/io.py, compute_checksum |
| time.13 | Repeats time.2, time.7 and time.11. | Vallado §2.4.2, pp. 106–107; sgp4/io.py, compute_checksum |
| mean.6 | Osculating is mean plus short-periodic and long-periodic terms. | Vallado §9.7.2, pp. 692–693 |
| mean.7 | "In fact, all the values are means." | Vallado §2.4.2, p. 106 |
| mean.11 | The theories use mean elements that are not interchangeable. The two lines on the screen are a sketch. | Vallado §9.7.4, p. 698 |
| mean.12 | TLEs are recommended only with a simplified perturbations propagator. The change to osculating elements isn't possible without errors. | Acciarini et al. 2024, §1, p. 2 |
| mean.13 | Repeats mean.7 and mean.12. | Acciarini et al. 2024, §1, p. 2; Vallado §2.4.2, p. 106 |
| engine.1 | The development began in the 1960s and became operational in the early 1970s. SGP4 is the end of that line. Acciarini et al. date the first release of SGP4 to the 1970s. | Vallado §9.7.4, p. 696 |
| engine.3 | The secular, long-periodic and short-periodic terms are added (Vallado, for Kozai's method). General perturbations are analytical and very fast (Acciarini). | Vallado §9.7.2, pp. 692–693; Acciarini et al. 2024, §1, p. 2 |
| engine.5 | The gravity is truncated to a few zonal terms. The atmosphere is a static density field with exponential decay. | Vallado §9.7.4, p. 698 |
| engine.6 | Below 225 minutes SGP4, from 225 minutes on SDP4, selected automatically. The ring on the screen is to scale (1.92 Earth radii). | sgp4 2.27 documentation, introduction; Acciarini et al. 2024, §1, p. 2 |
| engine.7 | WGS-72 is the default. With WGS-84 the results are in general less accurate, because TLEs are most likely made with WGS-72. | sgp4 2.27 documentation, Gravity |
| engine.9 | At best about 1 km total position error at epoch for this type of theory. | Vallado §9.7.2, p. 692 |
| engine.10 | Satellites deviate from the TLE orbits by 1–3 km/day (documentation). Typical growth 1.5 km/day for four satellites with laser data (Levit & Marshall). The value after a week is computed from this. | sgp4 2.27 documentation, introduction; Levit & Marshall 2010, §3, p. 5 |
| engine.11 | The figure lists all fields. None of them is an accuracy. | Vallado §2.4.2, p. 107, Fig. 2-19 |
| engine.12 | TLE predictions aren't accurate enough to warrant an avoidance maneuver. They imply far too many possible collisions. | Levit & Marshall 2010, §1, p. 2 |
| engine.14 | Repeats engine.9 and engine.10. | Vallado §9.7.2, p. 692; sgp4 2.27 documentation, introduction |
| frame.1 | Position in kilometres, velocity in kilometres per second. | sgp4 2.27 documentation, Usage |
| frame.2 | The results of SGP4 are in TEME. The frame is centred on the Earth and doesn't rotate with it. | Vallado §3.7.4, p. 231; sgp4 2.27 documentation, introduction |
| frame.3 | True equator, mean equinox. True and mean were explained in Module 3, lecture 4. | Vallado §3.7.4, p. 231 |
| frame.4 | The true equator gives the z axis. The x axis isn't the conventional mean equinox (footnote). | Vallado §3.7.4, p. 231 |
| frame.5 | An efficient, if approximate, system. One rotation about z by the GMST leads to the Earth-fixed frame (PEF). Polar motion is neglected. | Vallado §3.7.4, pp. 231–233 |
| frame.6 | r_PEF = ROT3(θ_GMST1982) r_TEME. | Vallado §3.7.4, p. 233, Eq. (3-90) |
| frame.8 | The TEME and J2000 vectors of the example. The difference is computed from the table. | Vallado §3.7.4, p. 232, Table 3-6 |
| frame.9 | The effect of precession grows with the time from 2000 (caption of the table). | Vallado §3.7.4, p. 232, Table 3-6 |
| frame.10 | The preferred way is to rotate to PEF and to convert from there. | Vallado §3.7.4, p. 233 |
| frame.11 | Repeats frame.2, frame.6 and frame.8. | Vallado §3.7.4, pp. 231–233, Eq. (3-90) |
| track.1 | The ground track is the locus of the points directly below the satellite. | Vallado §2.7, p. 120 |
| track.2 | Over a fixed Earth, the satellite always stays over the same points. | Vallado §2.7, pp. 120–121 |
| track.5 | The inclination equals the highest latitude of the track. The latitude on the map is the geodetic one, 51.8°. | Vallado §2.7, p. 123 |
| track.8 | On a rotating Earth, the end of one revolution is shifted to the west. | Vallado §2.7, pp. 121–122 |
| track.9 | 15° per sidereal hour. The numbers are computed. | Vallado §2.7, p. 122 |
| track.11 | The node regresses for direct orbits. The rate of 5° per day is from lecture 2. | Vallado §9.6.1, p. 659 |
| track.13 | Geostationary: always over one location. | Vallado §2.7, p. 121, footnote |
| track.15 | Repeats track.1, track.5 and track.8. | Vallado §2.7, pp. 121–123 |
| up.2 | The elevation is measured from the local horizon. | Vallado §4.4.3, pp. 262–263 |
| up.3 | The slant range is the difference of the two Earth-fixed positions. | Vallado §4.4.3, p. 262, Eq. (4-6) |
| up.5 | The normal of the ellipsoid and the geodetic latitude. It's the latitude on most maps. The Earth on the screen is drawn far too flat. | Vallado §3.2.2, pp. 134–136, Fig. 3-3 |
| up.6 | The difference between the latitudes can cause errors of up to about 20 km. | Vallado §3.4.4, p. 170 |
| up.7 | sin(el) = ρ_Z/ρ. The Z axis of the station frame is the ellipsoid normal. | Vallado §4.4.3, pp. 262–263 |
| up.9 | Repeats up.2, up.3 and up.5. | Vallado §4.4.3, pp. 262–263 |
| pass.7 | The troposphere delays the signal. A simple solution is an elevation mask of 15°. Trees and houses are our own example. | Vallado §4.2.1, p. 247 |
| pass.14 | Repeats pass.7. The minutes are computed. | Vallado §4.2.1, p. 247; §4.4.3, pp. 262–263 |
| recap.1 | Repeats card.7, orbit.5 and time.11. | Vallado §2.4.2, pp. 106–107; sgp4/io.py, compute_checksum |
| recap.2 | Repeats mean.7 and mean.12. | Acciarini et al. 2024, §1, p. 2; Vallado §2.4.2, p. 106 |
| recap.3 | Repeats engine.9 and frame.6. | Vallado §9.7.2, p. 692; §3.7.4, p. 233, Eq. (3-90) |
| recap.4 | Repeats track.8 and up.7. | Vallado §2.7, pp. 121–123; §4.4.3, pp. 262–263 |
| recap.7 | Ten days are typical for the fit of a TLE in low orbits (Levit & Marshall). Batch least squares over observations gives a TLE (Acciarini). | Levit & Marshall 2010, §2, p. 3; Acciarini et al. 2024, §1, p. 2 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| card.8 | one space less: columns 18–25 read 11.2001 instead of 211.2001 | the lines |
| orbit.10 | 1440/15.5 = 92.9 min | arithmetic |
| orbit.11 | 0.0001° at 6790 km = 11.8 m | arithmetic |
| time.1 | 7.66 km/s | SGP4 |
| time.5 | day 343.69339541 of 2019: 9 December, 16:38:29 UTC | calendar |
| time.12 | 51.6439, 51.6489 and 51.6349: the first change alters the sum, the second doesn't | the rule |
| mean.2 | mean elements put into two-body formulas (μ of WGS-72): 7.64 km from the SGP4 position at the epoch (6.8 km radial, −2.5 km along the track, 2.3 km across) | SGP4 |
| mean.5 | osculating a from the SGP4 states over three turns: 12.0 km from the lowest to the highest value, twice per turn | SGP4 |
| engine.4 | one million positions in 0.45 s | measured with sgp4 2.27 |
| engine.10 | after seven days: 8 to 22 km, and 11.5 km with 1.5 km/day | arithmetic |
| engine.13 | 1 km / 7.66 km/s = 0.13 s | arithmetic |
| frame.5 | θ = 327.8° at the epoch | Vallado Eq. (3-47) |
| frame.8 | 9.78 km | Vallado, Table 3-6 |
| track.5 | highest latitude 51.8° (geodetic), Hamburg at 53.55° N: 195 km | SGP4 and WGS-84 |
| track.9, track.10 | crossings at 133.4° W and 157.0° W, 92.8 min apart: 23.6°. The Earth turns 23.3° in this time | the same |
| track.11 | 5/15.5 = 0.32° | arithmetic |
| track.12 | 23.6° on the equator: 2630 km. 15 crossings in one day | the same |
| up.6 | largest difference of the latitudes: 0.192° | WGS-84 |
| pass.2 | 48° N, 11° E, 500 m: rises at 16:36 UTC, 2357 km away, over 51.6° N, 20° W | SGP4 |
| pass.4, pass.5 | 12.8° after 2.5 min, 52.4° and 522 km after 5.4 min, sets after 10.8 min | the same |
| pass.9 | 5.2 min above 15° | the same |
| pass.10, pass.12 | 24 hours: seven passes, 15.0 hours without one, 70 min above the horizon, 26 min above 15° | the same |

## The element set

The lecture shows the ISS set from the documentation of the sgp4 package (2.27, "Usage"). No source was found for the set of 2008 in the lesson.

## Pictures

The continents are rough outlines. The path of the axis (frame.3), the two averages (mean.11), the punch card and the angle in frame.8 are sketches.

## Not shown on purpose

The sum of a checksum, a semi-major axis from the mean motion, a longitude from a right ascension and GMST, the elevation and the coverage for a round Earth (drills and derivation D8), and how the difference between the learner's J2 program and SGP4 develops (the learner predicts it first). The question of "Check yourself" about a satellite that comes two minutes early isn't answered.
