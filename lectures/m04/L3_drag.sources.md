# m04.L3 Atmospheric drag and orbit lifetime: claims table (v7)

Lecture: `L3_drag.py`, script: `L3_drag.script.md` (114 passages, 57 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
Shukla & Sawant 2024
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Skylab reentered on July 11, 1979 (also p. 851). Pages 552 and 678 say 1980; the two dated statements are used. | Vallado §10.10.2, p. 833 |
| open.2 | The last few orbits couldn't be predicted accurately. The impact in a remote part of Australia was fortunate, but unpredictable. | Vallado §9.6.2, p. 678 |
| wind.1 | The book compares drag with the resistance of the air on a bicycle, on a perfectly calm day. | Vallado §9.6.2, p. 675 |
| wind.2 | The cause of drag is the atmospheric particles, which retard the motion. | Vallado §8.6.2, p. 551 |
| wind.5 | The equation for the acceleration by drag. The screen writes it with B = m/(C_D A). | Vallado §8.6.2, p. 551, Eq. (8-28) |
| wind.6 | The force opposes the velocity vector relative to the atmosphere at all times. | Vallado §8.6.2, pp. 551–552, Eq. (8-28) |
| wind.7 | The square of the speed, read from the equation. | Vallado §8.6.2, p. 551, Eq. (8-28) |
| wind.10 | The density is "perhaps the most difficult parameter to determine". | Vallado §8.6.2, p. 552 |
| wind.11 | C_D is often about 2.2 (flat plate model). A is the area normal to the velocity. | Vallado §8.6.2, pp. 551–552 |
| wind.12 | A low ballistic coefficient means that drag affects the satellite a lot, and vice versa. The stone and the paper are our own picture. | Vallado §8.6.2, p. 552 |
| wind.13 | Many organizations use the reciprocal, so it is very important to know which one is in use. | Vallado §8.6.2, p. 552 |
| wind.14 | Repeats wind.6, wind.7 and wind.12. | Vallado §8.6.2, pp. 551–552 |
| turning.2 | The atmosphere has a mean motion due to the rotation of the Earth. | Vallado §8.6.2, p. 552 |
| turning.3 | v_rel = v − ω × r. | Vallado §8.6.2, p. 552 |
| turning.6 | The factor for the rotation of the atmosphere, Q = (1 − (r ω/v) cos i)². The number for 300 km is computed (below). | Vallado §9.6.2, p. 675 |
| turning.8 | The atmosphere follows a little behind the Earth, slower at higher altitudes. Winds are superimposed. | Vallado §8.6.2, p. 552 |
| turning.10 | Repeats turning.3 and turning.6. | Vallado §8.6.2, p. 552; §9.6.2, p. 675 |
| thin.3 | The density decays exponentially with increasing altitude. | Vallado §8.6.2, p. 565, Eq. (8-33) |
| thin.5 | The exponential model with a reference density, a reference altitude and the scale height. | Vallado §8.6.2, pp. 565–566, Eq. (8-33) |
| thin.6 | Read from the equation: one H higher gives the factor 1/e. | Vallado §8.6.2, p. 565, Eq. (8-33) |
| thin.8 | Scale heights from the table: 5.877 km from 100 km on, 268.00 km from 1000 km on. | Vallado §8.6.2, p. 567, Table 8-4 |
| thin.9 | Closely related bands, each with its own values. The course uses the 19 rows from 100 km to 1000 km. The screen shows four of them. | Vallado §8.6.2, pp. 566–567, Table 8-4 |
| thin.10 | The curve is computed from the table. | Vallado §8.6.2, p. 567, Table 8-4 |
| thin.13 | "A very simple approach", "moderate results for general studies". It works for simulating drag for design studies. | Vallado §8.6.2, pp. 565–567, Table 8-4 |
| thin.14 | Repeats thin.3 and thin.8. | Vallado §8.6.2, p. 565, Eq. (8-33) |
| weather.2 | The heating by the Sun affects the density. Together the effects increase the density at higher altitudes. | Vallado §8.6.2, p. 553 |
| weather.3 | The diurnal bulge at a local time of 2:00–2:30 p.m., the minimum about opposite at 4:00 a.m. | Vallado §8.6.2, p. 554 |
| weather.5 | The cycle of 11 years strongly varies the incoming solar radiation. The heating comes from the extreme ultraviolet. The curve is a sketch. | Vallado §8.6.2, p. 553 and p. 555 |
| weather.6 | Charged particles from the Sun heat the atmosphere (p. 553). Magnetic storms can have a large effect (p. 555). They are hard to predict (p. 553). | Vallado §8.6.2, pp. 553–556 |
| weather.7 | Time-varying models with accurate input data. The figure shows their history. | Vallado §8.6.2, pp. 565–566, Fig. 8-16 |
| weather.8 | The level of the solar flux and the geomagnetic activity are difficult to predict, but very important. | Vallado §8.6.2, p. 553 |
| weather.9 | Repeats weather.2, weather.3 and weather.5. | Vallado §8.6.2, pp. 553–555 |
| energy.2 | The work of a force in a short time: force times distance, F · v Δt. | Vallado §9.6.2, p. 676, Eq. (9-51) |
| energy.3 | The force opposes the motion, so the energy falls. p. 551: drag is nonconservative (friction). | Vallado §9.6.2, p. 676, Eq. (9-51) |
| energy.5 | The energy −μ/2a and its change with a. | Vallado §9.6.2, p. 676 |
| energy.6 | The predominant effect of drag is to shrink the orbit. | Vallado §9.6.2, p. 675 |
| energy.8 | Repeats energy.3 and energy.5. | Vallado §9.6.2, p. 676 |
| paradox.4 | The drag paradox and the table of its effects. | Vallado §9.6.2, pp. 676–677, Table 9-3 |
| paradox.5 | The potential energy goes down while the kinetic energy goes up. | Vallado §9.6.2, p. 676, Eq. (9-52) |
| paradox.7 | ΔKE = −Δξ and ΔPE = 2 Δξ for a circle (averages). | Vallado §9.6.2, p. 676, Eq. (9-52) |
| paradox.9 | Drag diminishes the kinetic energy, the satellite is pulled towards the Earth, and trades potential for kinetic energy until the balance is back. | Vallado §9.6.2, p. 677 |
| paradox.12 | Repeats paradox.4 and paradox.7. | Vallado §9.6.2, pp. 676–677, Table 9-3 |
| round.3 | Drag is strongest at perigee, where the speed and the density are greatest. | Vallado §9.6.2, p. 676 |
| round.5 | The radius of perigee tends to remain constant, while apogee shrinks. The figure in the book is also exaggerated. | Vallado §9.6.2, pp. 676–677, Fig. 9-10 |
| round.7 | The orbit becomes increasingly circular with each revolution. | Vallado §9.6.2, p. 676 |
| round.8 | Repeats round.3 and round.5. | Vallado §9.6.2, pp. 676–677 |
| range.2 | The time of the reentry depends heavily on the atmospheric model and the predicted solar flux. | Vallado §10.10.2, p. 833 |
| range.5 | The drag coefficient, the area and the attitude. Satellites may begin to tumble near reentry. | Vallado §9.6.2, pp. 678–679 |
| range.6 | The effective drag coefficient is almost always solved for in the orbit determination. | Vallado §9.6.2, p. 679 |
| range.7 | A tumbling reentry vehicle such as Skylab: the attitude is nearly impossible to know (p. 552). The last orbits (p. 678). The distance in one minute is computed. | Vallado §8.6.2, p. 552; §9.6.2, p. 678 |
| range.8 | IADC guidelines: 25 years after the mission. FCC: no more than 5 years for satellites in LEO. | Shukla & Sawant 2024, abstract, p. 1 |
| range.11 | Drag sails as a passive way to deorbit. | Shukla & Sawant 2024, abstract, p. 1 |
| range.12 | Repeats range.2 and range.5. | Vallado §10.10.2, p. 833 |
| recap.1 | Repeats wind.6, wind.7 and turning.3. | Vallado §8.6.2, pp. 551–552 |
| recap.2 | Repeats thin.3, weather.3 and weather.5. | Vallado §8.6.2, pp. 553–565 |
| recap.3 | Repeats paradox.7 and round.5. | Vallado §9.6.2, pp. 676–677 |
| recap.4 | Repeats range.2. The rest is computed. | Vallado §10.10.2, p. 833 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| wind.3 | 1 m² at 400 km sweeps 2.47 g of air in one day, as much as 2.0 litres at 1.225 kg/m³ | density of the table, 7.67 km/s |
| turning.4, turning.6, turning.7 | 300 km over the equator: air 0.49 km/s, satellite 7.73 km/s, 6.3 %. Drag factor 0.88 to the east, 1.13 to the west | ω, μ and R |
| thin.4 | e⁻¹ = 0.37, e⁻¹⁰ = 4.5·10⁻⁵ | arithmetic |
| thin.11 | 1.225 / 3.725·10⁻¹² = 3.3·10¹¹ | Table 8-4 |
| thin.12 | from 1000 km to 150 km: factor 6.86·10⁵ | Table 8-4 |
| paradox.3 | B = 0.1 kg/m², point mass, air at rest: from 400 to 250 km in about five turns, 7.67 to 7.75 km/s | integration |
| paradox.10 | 400 to 399 km: +0.57 m/s | √(μ/a) |
| round.6 | 220 km × 2000 km, B = 100 kg/m², over the equator to the east, 120 days: apogee −180 km, perigee −1.9 km | average over one turn, and a full integration in the check |
| life.5 | 400 km, B = 100 kg/m²: 309 days (air at rest). m/A = 100 · 2.2 = 220 kg/m² | sum over the heights |
| life.6 | after half of the life: 365 km | the same |
| life.8, life.9 | from 250 to 100 km: 10.6 days. End at 150 km: 3.5 hours less | the same |
| life.10 | H divided by the first rate: 350 days | the same |
| life.12 | 300 km: 39 days, 500 km: 5.1 years, 600 km: 26 years, 700 km: 115 years | the same |
| range.4 | double and half density: 155 days (5 months) and 1.69 years | the same |
| range.7 | 7.8 km/s · 60 s = 468 km | arithmetic |
| range.10 | five years: 499 km | the same |

## Pictures

The atmosphere, the spirals and the ellipses aren't to scale. The factor of two for the density in range.3 is an assumption ("let's say"), not a value from a source.

The paper of Shukla and Sawant was downloaded again and its page 1 read (arXiv:2408.13562v1).

## Not shown on purpose

The closed form of the rate of a (derivation D6) and of the lifetime (D7), the loss of height per turn, the drag acceleration for given inputs, a density inside a band (drills), which of the two rates in the notebook is faster (the learner predicts it first), and the answers to the questions of "Check yourself" about the solar panel and the range for six years.
