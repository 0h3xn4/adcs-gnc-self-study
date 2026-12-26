# m04.L2 Secular J2 effects and Sun-synchronous orbits: claims table (v7)

Lecture: `L2_secular_j2.py`, script: `L2_secular_j2.script.md` (117 passages, 67 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.2 | Sun-synchronous orbits: the same lighting for pictures taken over a long time. | Vallado §11.4.1, p. 862 |
| open.5 | The secular motion of the node, caused by J2, is matched to the mean motion of the Sun. | Vallado §11.4.1, p. 863 |
| kiss.2 | A position and a velocity give six osculating elements at this time. | Vallado §9.2, p. 616 |
| kiss.3 | The osculating ellipse: the path of two bodies that the satellite would follow, if the perturbations were removed at this moment. | Vallado §9.2, p. 616 |
| kiss.4 | "Osculate" comes from the Latin word for "to kiss". | Vallado §9.2, p. 616 |
| kiss.8 | A secular change grows without limit with time. | Vallado §9.2, p. 615 |
| kiss.9 | Repeats kiss.3 and kiss.8. | Vallado §9.2, p. 616 |
| kinds.2 | Short periodic effects repeat within about one revolution. The curve in the picture is a sketch. | Vallado §9.2, pp. 614–615, Fig. 9-1 |
| kinds.3 | Long periodic effects have cycles much longer than a revolution, often a few weeks or months. | Vallado §9.2, p. 615 |
| kinds.4 | Secular effects change an element linearly, or with a power of the time. | Vallado §9.2, pp. 614–615 |
| kinds.6 | Mean elements are averaged over some time, so they are smooth. | Vallado §9.2, p. 616 |
| kinds.7 | There are several kinds of mean elements. They are only useful together with the theory that made them. | Vallado §9.2, p. 616; §9.9, p. 708 |
| kinds.8 | Mean elements must not be used in a numerical propagation without a conversion. The size of the error (several km) is our own number: half of 12 km, see below. | Vallado §9.9, p. 708 |
| kinds.9 | The definition of a secular change. | Vallado §9.2, p. 615 |
| kinds.10 | The definitions of secular and short periodic. | Vallado §9.2, p. 615 |
| kinds.11 | Repeats kinds.2, kinds.3, kinds.4 and kinds.6. | Vallado §9.2, pp. 614–616 |
| node.2 | The force towards the equator bends the path. | Vallado §9.6.1, pp. 658–659, Fig. 9-3 |
| node.3 | The satellite reaches the equator before the crossing point of the undisturbed orbit. | Vallado §9.6.1, pp. 658–659, Fig. 9-3 |
| node.4 | The node moves to the west for a prograde orbit (regression of the node). | Vallado §9.6.1, p. 659 |
| node.6 | The extra pull of the equatorial bulge gives a torque on the orbit. | Vallado §9.6.1, p. 659 |
| node.7 | The book compares it with a gyroscope or a spinning top: the angular momentum moves at a right angle to the pull. | Vallado §9.6.1, p. 659 |
| node.9 | For a retrograde orbit the node moves to the east. | Vallado §9.6.1, p. 659 |
| node.10 | At 90° the secular rate of the node is zero. | Vallado §9.6.1, p. 656 and p. 660 |
| node.11 | Repeats node.4, node.9 and node.10. | Vallado §9.6.1, pp. 658–660 |
| speed.2 | The potential of J2 is averaged over the mean anomaly. | Vallado §9.6.1, pp. 647–649 |
| speed.3 | The averaged potential. The screen has the form μ J2 R²/(4 a³ (1−e²)^(3/2)) · (2 − 3 sin² i). With n² a³ = μ it is the same as Eq. (9-36). It contains only a, e and i. | Vallado §9.6.1, p. 649, Eq. (9-36) |
| speed.4 | The equation of Lagrange for the semimajor axis. "Time along the orbit" in the narration stands for the mean anomaly. | Vallado §9.3.1, p. 626, Eq. (9-12); §9.6.1, p. 656 |
| speed.5 | J2 gives no secular change in a, e and i. | Vallado §9.6.1, p. 656 |
| speed.6 | The equation of Lagrange for the node. The result (derivation D3) isn't shown. | Vallado §9.6.1, p. 649 |
| speed.7 | The daily motion of the node against the inclination. | Vallado §9.6.1, p. 660, Fig. 9-4 |
| speed.9 | The largest rate is near 0° and 180°, and the zero is at 90°. | Vallado §9.6.1, p. 660, Fig. 9-4 |
| speed.11 | The curves for higher orbits are flatter. | Vallado §9.6.1, p. 660, Fig. 9-4 |
| speed.12 | Repeats speed.5 and speed.6. | Vallado §9.6.1, p. 649 and p. 656 |
| sun.4 | The local time of the ascending node names the orbit. | Vallado §11.4.1, p. 864, Fig. 11-11 |
| sun.7 | 360° in 365.242 189 7 days: 0.985 647 36° per day. | Vallado §11.4.1, p. 863 |
| sun.8 | The angle between the line of nodes and the Sun stays constant. | Vallado §11.4.1, pp. 862–863 |
| sun.9 | Similar lighting on the ground, and orbits near 6:00 for the power of the solar panels. | Vallado §11.4.1, p. 862; p. 864 |
| sun.10 | Repeats sun.7 and sun.8. | Vallado §11.4.1, pp. 862–863 |
| design.2 | The rate must be positive (to the east), so the inclination is above 90°. | Vallado §11.4.1, p. 863; §9.6.1, p. 660, Fig. 9-4 |
| design.7 | Example 11-2: RADARSAT, launched by Canada in 1995, a circle at 800 km, i = 98.6°. | Vallado §11.4.1, pp. 864–865, Example 11-2 |
| design.8 | In practice, the size and the shape come from other needs of the mission, and the equation is solved for the inclination. | Vallado §11.4.1, p. 863 |
| design.9 | The local time follows from the initial value of the node, so from the time of the launch. | Vallado §11.4.1, p. 864 |
| design.11 | Always retrograde. The numbers are computed (below). | Vallado §11.4.1, p. 863; §9.6.1, Fig. 9-4 |
| hold.2 | The sensitivity of the rate of the node to an error in the inclination. The value for 0.1° is computed (below). | Vallado §11.4.1, pp. 865–866, Eq. (11-17) |
| hold.3 | The Sun causes a secular change of the inclination, because the geometry to the Sun is constant. | Vallado §11.4.1, p. 866 |
| hold.6 | A correction of the node alone doesn't remove the cause. | Vallado §11.4.1, p. 866 |
| hold.7 | The inclination is changed past its nominal value, and the node drifts back. | Vallado §11.4.1, pp. 866–867 |
| hold.8 | The profile of the drift between two burns: a parabola inside the allowed band. The picture is a sketch. | Vallado §11.4.1, pp. 867–868, Fig. 11-13 |
| hold.9 | Repeats hold.2 and hold.7. | Vallado §11.4.1, pp. 865–867 |
| perigee.1 | J2 also gives secular changes of the argument of perigee and of the mean anomaly. | Vallado §9.6.1, p. 647 |
| perigee.2 | The rate of the perigee. The screen has the form 5 cos² i − 1, the book has 4 − 5 sin² i. They are equal. | Vallado §9.6.1, pp. 651–652, Eq. (9-39) |
| perigee.5 | The critical inclination: 63.4° and 116.6°. | Vallado §9.6.1, p. 660 |
| perigee.7 | The Molniya orbits and their use. | Vallado §9.9.2, pp. 714–715 |
| perigee.9 | Molniya orbits have an inclination close to the critical value. | Vallado §9.9.2, pp. 714–715; §9.6.1, p. 660 |
| perigee.10 | The mean anomaly has a secular rate from J2, too. | Vallado §9.6.1, pp. 651–652 |
| perigee.11 | Repeats perigee.1 and perigee.5. | Vallado §9.6.1, p. 647 and p. 660 |
| frozen.4 | J3 describes the "pear shape": it is not symmetric about the equator. | Vallado §8.6.1, p. 548, Fig. 8-4; §11.4.4, p. 886 |
| frozen.5 | For nearly circular orbits, the term with J3 has e in the denominator, so it can balance the term with J2. | Vallado §11.4.4, p. 886 |
| frozen.6 | ω = 90° and e of about 0.001. The example of the book (Landsat 6) has 0.001 05. | Vallado §11.4.4, pp. 886–887 |
| frozen.7 | Started beside the frozen point, e cos ω and e sin ω move on a closed circle around it. | Vallado §11.4.4, pp. 886–887 |
| frozen.8 | The frozen values are mean elements. The short periodic part must be added before a numerical integration. | Vallado §11.4.4, p. 886 |
| frozen.9 | Repeats frozen.5 and frozen.6. | Vallado §11.4.4, pp. 886–887 |
| measure.6 | A secular change is a straight line in time. | Vallado §9.2, p. 614; §9.6.1, p. 660 |
| recap.1 | Repeats kiss.3 and kinds.6. | Vallado §9.2, pp. 614–616 |
| recap.2 | Repeats node.4, node.9 and speed.5. | Vallado §9.6.1, pp. 656–660 |
| recap.3 | Repeats sun.7 and sun.8. | Vallado §11.4.1, pp. 862–863 |
| recap.4 | Repeats perigee.5 and frozen.5. | Vallado §9.6.1, p. 660; §11.4.4, p. 886 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| kiss.5, kiss.7 | the size swings between 6766.2 and 6778.2 km: 12 km (circle at 400 km, 51.6°, start at the ascending node) | integration with J2 |
| kiss.6 | inclination 51.56° to 51.60°, node −0.97° after three turns | the same |
| kiss.8 | 30 days · 5.0° = 150° | arithmetic |
| node.5 | −0.32° per turn, 36 km on the equator | rate and period |
| speed.7–speed.11 | rate of the node at 400 km: −8.05° per day near 0°, −5.00° at 51.6° (72 days for a full turn). At 1200 km: −5.45° near 0° | slope of the averaged potential, taken numerically |
| sun.6 | three months: 90° | geometry |
| design.3, design.6, design.7 | inclination for the Sun: 96.7° (300 km), 97.0° (400 km), 98.6° (800 km), 100.4° (1200 km) | the rate solved numerically |
| design.10 | with the wrong sign: 180° − 98.6° = 81.4° | arithmetic |
| hold.2 | 0.1° too much at 800 km: 4.15° in one year | rate of the node |
| perigee.3 | +16.1° per day at 0°, −4.0° at 90° (400 km) | formula of perigee.2 |
| perigee.5 | cos² i = 1/5: 63.43° and 116.57° | arithmetic |
| perigee.8 | Molniya orbit (1794 km × 38 567 km) at 50°: 0.133° per day, 97° in two years | formula of perigee.2 |
| frozen.2 | e = 0.001 at 800 km changes the height by ±7 km | a · e |
| frozen.4 | J2/abs(J3) = 427 | table of constants |
| measure.9 | the fit over ten turns gives −5.03° per day, the formula −5.00° per day | integration and rate |

## Pictures

The orbits, the ring for the belt and the shifted crossing points in node.2 to node.9 aren't to scale (node.3 says so on the screen). The shadows in the pictures of the town are longer in January than in July, but they fall to the same side. The curves in the chapter "Wobble and drift", in speed.2 and in hold.8 are sketches. The curves of the size, the inclination and the node in "kiss" and "measure" come from the integration.

## Not shown on purpose

The closed form of the rate of the node (derivation D3), the condition for the Sun-synchronous inclination (D4), the ratio of the two rates (D5), the drift of the local time in minutes (drill), a formula for the frozen eccentricity, and the reason for the difference between 5.03 and 5.00 (question 3 of "Check yourself").
