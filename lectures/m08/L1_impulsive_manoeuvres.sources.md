# m08.L1 Impulsive manoeuvres and delta-v budgets: claims table (v7)

Lecture: `L1_impulsive_manoeuvres.py`, script: `L1_impulsive_manoeuvres.script.md` (98 passages, 24 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| kick.1 | Gemini 3 (23 March 1965, Grissom and Young) "included the first actual maneuver for a manned spacecraft". | Vallado §6.1, p. 318 |
| kick.2 | Historically, manoeuvres are treated as instantaneous changes in velocity. Real burns take a finite time, may last several minutes, and need numerical integration. | Vallado §6.1, p. 318 |
| kick.4 | The impulsive assumption is valid as long as the burn is a "small" fraction of the orbital period. | Vallado §7.7, p. 499 |
| kick.6 | The satellite has the same position immediately before and after the burn. | Vallado §6.3, p. 321 |
| fuel.3 | The exhaust velocity is g I_sp. | Vallado Example 6-13, p. 388 |
| fuel.5 | Ideal rocket equation, Δv = g I_sp ln(m_init / (m_init − m_prop)). The lecture writes v_e, m₀ and m_f. | Vallado §6.7.1, p. 373 |
| speed.2 | Eq. (1-22), the traditional form of the vis-viva equation. | Vallado §1.3.3, p. 27, Eq. (1-22) |
| speed.4 | v_circle = √(μ/r). | Vallado §6.3, p. 320 |
| two.4 | Hohmann (1925): the minimum change in velocity is achieved with two tangential burns. The transfer orbit between two circles is an ellipse. | Vallado §6.3.1, p. 322 |
| two.5 | a_trans = (r_initial + r_final)/2. | Vallado §6.3.1, p. 323, Eq. (6-3) |
| two.11 | t_trans is half the period of the transfer orbit, π√(a³/μ). | Vallado §6.3.1, p. 323, Eq. (6-3) |
| two.12 | "The two-impulse minimum change in velocity maneuver is the Hohmann transfer." | Vallado §6.3.1, p. 323, Fig. 6-4 |
| three.2 | Bi-elliptic transfer: two Hohmann-like transfers in series, by way of a point farther out than the final orbit. The last burn slows the satellite down. | Vallado §6.3.1, pp. 323 to 324, Fig. 6-5 |
| three.8 | Below R = 11.94 Hohmann is superior, above 15.58 the bi-elliptic transfer can be superior (it may need a very large intermediate orbit), in between another test is needed. | Vallado §6.3.2, p. 330 |
| turn.3 | An inclination change with the same speed is an isosceles triangle: Δv = 2 v sin(Δi/2) on a circle, Eq. (6-19) with a flight path angle of zero. | Vallado §6.4.2, p. 343 |
| turn.6 | "For circular orbits, if Δi = 60°, Δv = v_initial." | Vallado §6.4.2, p. 343 |
| turn.7 | The smaller the initial speed, the less Δv is needed to change planes. | Vallado §6.4.2, p. 343 |
| turn.10 | An inclination-only change must be done at a node, because the nodes are the only two points common to the old and the new orbit. | Vallado §6.4.2, p. 342, Fig. 6-10 |
| both.4 | Two sides and the angle between them give the third side with the law of cosines, Δv = v_final − v_trans as vectors. | Vallado §6.3, p. 321, Eq. (6-2) |
| both.5 | One combined manoeuvre reduces the overall change in velocity. | Vallado §6.5, p. 350 |
| both.6 | Table 6-3: the optimum puts about 5 % to 10 % of the inclination change into the first burn. The savings in the table are 5 to 62 m/s. | Vallado §6.5.1, p. 354, Table 6-3 |
| arrow.1 | Selecting a motor depends only on the size of the change in velocity, but using it requires a direction. | Vallado §6.3, p. 320 |
| arrow.5 | As both.4: the vector relation of Eq. (6-2). | Vallado §6.3, p. 321, Eq. (6-2) |
| budget.1 | A mission may be designed with the proper fuel budget to do its task and to keep its orbit for the designed lifetime. | Vallado §11.2, p. 851 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| kick.3 | 1000 kg · 100 m/s / 400 N = 250 s, about 4 minutes. Period at 7000 km: 97.1 minutes | closed form, constant mass |
| fuel.3 | 300 s · 9.80665 m/s² = 2.94 km/s | closed form |
| fuel.7, fuel.8 | e^(1000/2942) = 1.405. For 1000 kg at the end: 405, 974 and 2895 kg of fuel for 1, 2 and 4 km/s | rocket equation |
| speed.5 | circular speeds at 7000 and 21 000 km: 7.546 and 4.357 km/s | vis viva |
| two.3 | 100 m/s at 7000 km: the other side rises by 384 km | vis viva |
| two.5 to two.12 | a = 14 000 km, speeds on the ellipse 9.242 and 3.081 km/s, kicks 1.696 and 1.276 km/s, sum 2.972 km/s, 2.29 h | vis viva |
| three.4, three.5, three.7 | 7000 km to 20 times as far: Hohmann 4.035 km/s and 1.15 days, by way of 60 times as far 3.930 km/s and 14.2 days. At the far point 0.176 km/s and a kick of 0.512 km/s | vis viva |
| three.8 | the two curves cross at 11.94, the maximum of the Hohmann curve is at 15.58 | vis viva, Eqs. (6-6) and (6-8) |
| three.9 | from 6671.5 km to 42 164 km: ratio 6.3 | radii of Table 6-3 |
| turn.5, turn.7 | 1° at 7.7 km/s: 134 m/s. 10° at 7000 and 21 000 km: 1.315 and 0.759 km/s | closed form |
| both.2, both.5 | at the top with 10°: 1.276 + 0.759 = 2.035 km/s apart, 1.427 km/s together | law of cosines |
| arrow.4, arrow.7 | 70° after the lowest point (8967 km): speed 7.774 km/s, 21.9° above the horizon, circular speed 6.667 km/s, vector difference 2.946 km/s | vectors |
| budget.5, budget.6 | e^(1.696/2.942) = 1.780, e^(1.276/2.942) = 1.543, product 2.746 | rocket equation |

## Pictures

The orbits of the example (7000 and 21 000 km) and the Earth are to scale. In p_three_2 the radii are 1, 3 and 5.5 (a sketch). In p_both_2 and p_both_4 the lengths are to scale and the angle is drawn three times larger (written on the picture). In p_three_8 the three kick curve is the limit for a far point at infinity, scaled by the first circular speed.

## Not shown on purpose

The first Hohmann kick in symbols (D1), also not as Vallado's Eq. (6-5). The rocket equation solved for the propellant (exercise of the lesson, drill). The cross product that gives the direction of the circular velocity (question of the lesson). The case of "Do it" (400 km to GEO with 28.5°).
