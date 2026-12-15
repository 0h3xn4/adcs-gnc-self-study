# m04.L2 — Secular J2 effects and Sun-synchronous orbits: claims table

Lecture source: `lectures/m04/L2_secular_j2.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures, M03 L1–L4 and M04 L1).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (the source the lesson cites; the
only source of this lecture). Pages are printed page numbers. "Page image" means
that I read the passage or equation from a rendered image of the page, not from
the text layer. Page images read in this session: Vallado pp. 521, 547, 550, 649,
651, 652, 656, 659, 660, 726, 863, 864. Text layer read: Vallado pp. 99, 614–616,
647–662, 714–715, 862–868, 872, 885–887.

**Section numbers.** The lesson cites "§9.6.1" for the secular rates; in my copy
the pages 647–662 are §9.6.1 "Central-Body Analysis" (page header 9.6). The
running section map of the text layer labels them 9.5.1, which is wrong (the
page images show 9.6). Citations below use §9.6.1, as the lesson does.

**Notation (lesson versus book).** The lecture follows the lesson. Vallado
writes R⊕ for R, R_avg for the lesson's R̄, Ω̇_SunSyn for the lesson's Ω̇_⊙.
The lesson's R̄ = μJ2R²/(4a³η³)(2 − 3 sin² i) equals Vallado Eq. (9-36),
−(3/2) n²R²J2 (1 − e²)^(−3/2) (sin² i/2 − 1/3), with n²a³ = μ (expanded by hand
and checked numerically in the scene code through the complex-step derivative,
which also matches a central difference). The lesson's ω̇ = ¾ n J2 (R/p)²
(5 cos² i − 1) equals Eq. (9-39), 3nR²J2/(4p²)(4 − 5 sin² i); the lesson's
Ṁ = n[1 + ¾ J2 (R/p)² η (3 cos² i − 1)] is n plus Eq. (9-41),
−3nR²J2η/(4p²)(3 sin² i − 2). The Lagrange equation for the node on screen is the
one printed on p. 649. The lesson's value of the Sun's mean motion, 360°/365.2421897
days = 0.9856 °/day = 1.991 × 10⁻⁷ rad/s, is printed on p. 863. No disagreement.

**Examiner rule.** The lecture does not show or say the closed form of Ω̇
(derivation D3; the scene code computes Ω̇ from the Lagrange equation on p. 649
and the lesson's R̄ with a complex-step derivative, so the closed form is not in
the file either), the Sun-synchronous cos i (D4: Vallado Eqs. 11-14/11-15 are not
shown) or the ratio ω̇/Ω̇ (D5). It says "derivation D three" and "derivation D
four" instead. It gives only the lesson's own numbers: ISS orbit about 5 °/day,
one turn in about 70 days; 97–100° between 300 and 1200 km; 98.6° at 800 km;
critical 63.4° and 116.6°. The node-rate curve and the Sun-synchronous
inclination curve are plots like those of Vallado Fig. 9-4 and of the notebook's
`sun_sync_curve`; they carry no value labels other than these. The lecture gives
no node-time drift in minutes (drill m04.sun-sync), no frozen eccentricity (drill
m04.critical-frozen; frozen orbits are left to the lesson text), and it does not
answer the notebook question about the mean versus the initial a or the
check-yourself questions.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Canada launched RADARSAT to monitor the motion of the polar icecap; a Sun-synchronous orbit was selected (for viewing of the polar regions); a Sun-synchronous orbit keeps a constant orientation (angle) towards the Sun over time. | Vallado §11.4.1, p. 864 (Example 11-2); p. 862 | page image (864); text (862) |
| 2 | "No engine drives that turn. The Earth's bulge turns the plane, if you pick the right inclination": for low orbits J2 causes the dominant secular motion of the node (the burns of p. 866 only correct the drift, row 23); design the orbit (pick i) so that the node rate matches the Sun's motion. | Vallado §11.4.1, p. 863 | page image |
| 3 | Recap of M04 L1: J2 pull inward over the equator, outward over the poles (computed gradient, as in L1); central-body gravity is conservative, the total energy is constant (the two-body energy wiggles: L1, computed); zonal field symmetric about the polar axis, so the polar component of h is constant (h cos i = const, Eq. 9-43) and the plane can only turn about the spin axis. | Vallado §8.2, p. 521; §8.6.1, p. 547; §9.6.1, p. 655, Eq. (9-43) | page images (521, 547); text (655) |
| 4 | Osculating elements: from r and v at one instant with the two-body formulas (Chap. 2 / Module 3); the osculating orbit is the two-body orbit the satellite would follow if the perturbing forces were suddenly removed at that instant. | Vallado §9.2, p. 616 | text |
| 5 | "Osculate" comes from the Latin word for "to kiss": the osculating ellipse touches the trajectory at that instant (same r and v); each point has its own osculating elements ("a moment later, a slightly different ellipse"). | Vallado §9.2, p. 616 | text |
| 6 | The example orbit is like the space station's: ISS (ZARYA) 406 × 392 km, 51.6°. | Vallado §9.10, p. 726, Table 9-4 (§9.10 starts on p. 724) | page image |
| 7 | Three kinds of change: short-periodic repeat on the order of the period or less; long-periodic one or two orders longer, weeks to a month or more; secular change varies linearly (or as a power of time) and grows with time without bound. Sketch is my own. | Vallado §9.2, pp. 614–615, Fig. 9-1 | text |
| 8 | Mean elements are averaged, vary smoothly and do not chase the short-periodic variations; most useful for long-range mission planning. | Vallado §9.2, p. 616 | text |
| 9 | Quick-check answer: errors in secular terms produce unbounded error growth (a periodic error stays bounded: it repeats). | Vallado §9.2, p. 615 | text |
| 10 | Key: osculating elements include all periodic effects (wiggle); mean elements show the smooth (secular) drift. | Vallado §9.2, pp. 615–616 | text |
| 11 | The added attraction of the equatorial bulge gives a force component toward the equator; so the satellite comes down toward the equator earlier. | Vallado §9.6.1, pp. 658–659, Fig. 9-3 | text; page image (659) |
| 12 | It reaches the equator short of the crossing point for a spherical Earth; this causes regression of the node for direct (prograde) orbits (narration: "the node of a prograde orbit like ours slides backward, to the west"); the node regresses to the west; the plane counter-rotates around the polar axis; the orbit behaves like a precessing (spinning) top. Picture: h computed from the integrated orbit (20 days). | Vallado §9.6.1, pp. 658–659, Fig. 9-3; §11.4, p. 872; §2.4.1, p. 99 | page image (659); text (658, 872: "regress secularly to the west"; 99: Ω measured positive eastward) |
| 13 | Averaging over one revolution of M gives R_avg (Eq. 9-36), a function of a, e, i only: M, Ω and ω do not appear. In the Lagrange planetary equations (Eq. 9-12) ȧ needs ∂R/∂M only (also p. 662), ė needs ∂R/∂M and ∂R/∂ω, and di/dt needs ∂R/∂ω and ∂R/∂Ω; all vanish for R_avg, so (da/dt)sec = (de/dt)sec = (di/dt)sec = 0. (Until 2026-12-15 the narration gave h_z constant as the reason for e and i; with a fixed, that fixes only (1 − e²) cos² i, one relation for two elements. Reworded after audit SRC-V03-05; Vallado's own order, pp. 655–656, Eqs. 9-43, 9-44, is no longer cited here.) | Vallado §9.3.1, p. 626, Eq. (9-12); §9.6.1, pp. 649, 662, Eq. (9-36) | page image (649); text (626, 662) |
| 14 | Zonal harmonics cause secular motion in three elements: node, argument of perigee, mean anomaly; the Lagrange (VOP) equation for Ω with R = R_avg gives the node rate (equation on p. 649, shown); D3 asks for it. | Vallado §9.6.1, pp. 647, 649 | page images (647 text, 649 image) |
| 15 | (Computed, Lagrange route, 400 km circular) the node rate against i: negative (west) for prograde, positive (east) for retrograde, zero at 90° (polar orbit lies in a fixed plane, p. 656; zero point at exactly 90°, p. 660). Shape as in Fig. 9-4. | Vallado §9.6.1, pp. 656, 660, Fig. 9-4 | page images |
| 16 | Key: on average J2 leaves a, e, i alone and turns the node and the perigee (secular motion of node, argument of perigee, mean anomaly). | Vallado §9.6.1, pp. 647, 656 | text (647); page image (656) |
| 17 | The Earth completes 360° around the Sun in one year (365.242 189 7 days); the required node rate is 0.985 647 36 °/day (spoken "just under one degree per day"; the screen shows 0.9856). | Vallado §11.4.1, p. 863 | page image |
| 18 | If the nodal rate matches the average rate of the Sun's motion, the line of nodes keeps a constant angular separation from the Sun: a Sun-synchronous orbit (constant orientation towards the Sun). | Vallado §11.4.1, pp. 862–863 | page image (863); text (862) |
| 19 | Answer: east, with the Sun, so Ω̇ > 0; on the node-rate curve that needs i > 90° (cos i < 0 in Eq. 11-14 / Fig. 9-4): retrograde. | Vallado §11.4.1, p. 863; §9.6.1, Fig. 9-4 (p. 660) | page images |
| 20 | (Computed) the Sun-synchronous inclination between 300 and 1200 km is about 97–100° (96.7–100.4°; lesson: 97–100°); at 800 km 98.6° (Example 11-2, RADARSAT, circular, 800 km); i follows from Eq. (11-14) given a and e: D4. | Vallado §11.4.1, pp. 863, 865 (Eq. 11-14, Example 11-2) | page image (863); text (865); numeric (asserted) |
| 21 | Sun-synchronous orbits are named by the (local) time of the ascending node; an 0800 orbit reaches its ascending node at 8:00 a.m. local time. "Same local time day after day" follows from the constant node–Sun angle (row 18). Picture: own top-view sketch with the node 60° (four hours) before noon. | Vallado §11.4.1, p. 864, Fig. 11-11 | page image |
| 22 | Reasons: a constant source of solar radiation for the solar cells; a certain (constant) viewing condition when observing the Earth. | Vallado §11.4.1, p. 862 | text |
| 23 | The node rate is particularly sensitive to i (more than to a and e, Eq. 11-17); the primary drift of i is caused by the Sun; periodic burns keep the node–Sun angle in a tolerance; the efficient strategy corrects i only, with an extra −Δi (overshoot) so that the node drifts back to the nominal value, and uses the window Ω0 ± ΔΩ (drift from one end to the other). Sketch of the drift profile is my own, after the idea of Fig. 11-13. | Vallado §11.4.1, pp. 865–868, Eq. (11-17), Fig. 11-13 (Eq. 11-17 on p. 866, Fig. 11-13 on p. 868; range corrected 2026-12-15, audit SRC-V03-06) | text |
| 24 | Quick-check answer: a higher i gives a faster eastward node (ΔΩ̇ = −Ω̇ tan i Δi > 0 for i > 90°, Δi > 0), so the node runs ahead of (east of) the Sun. Picture: the computed curve, zoomed. | Vallado §11.4.1, pp. 865–866, Eq. (11-17) | text; numeric (asserted) |
| 25 | Key: Sun-synchronous orbits are retrograde; J2 turns the node east, with the Sun (same rate). | Vallado §11.4.1, p. 863 | page image |
| 26 | ω̇ = ¾ n J2 (R/p)² (5 cos² i − 1) (Eq. 9-39 rearranged); Ṁ = n + Eq. (9-41) (lesson form); p = a(1 − e²). | Vallado §9.6.1, pp. 651–652, Eqs. (9-39), (9-41) | page images |
| 27 | ω̇ vanishes at the critical inclination 63.4° (sin i = 2/√5, i.e. 5 cos² i = 1) and 116.6°. Curve: Eq. (9-39) at 400 km, computed. | Vallado §9.6.1, p. 660 | page image; numeric |
| 28 | Away from it the long axis of the orbit (line of apsides) turns (apsidal rotation, Fig. 9-5); at the critical inclination the J2 secular rate of ω is zero. Own sketch, rates exaggerated, ratio from Eq. (9-39). | Vallado §9.6.1, pp. 660–661, Fig. 9-5 | page image (660); text (661) |
| 29 | Molniya: used by the Former Soviet Union for communications over its northern landmass; inclination near the critical inclination; the eccentric orbit lets the apogee remain over the country for long periods; very eccentric (Table 9-4: Molniya 1-93, e = 0.69, 38 567 × 1794 km). | Vallado §9.9.2, pp. 714–715; §9.6.1, p. 660 (ω̇ = 0); Table 9-4, p. 726 | text (714–715); page image (726) |
| 30 | Key: at the critical inclination J2 does not turn the perigee (secular ω̇ = 0). | Vallado §9.6.1, p. 660 | page image |
| 31 | Measuring a rate: a secular change is linear in time (p. 614), Ω = Ω0 + Ω̇Δt (p. 660), so the slope of a straight-line fit of the unwrapped angle is the secular rate; the wiggles average out over many orbits (the lesson's method; computed on screen). | Vallado §9.2, p. 614; §9.6.1, p. 660 | text (614); page image (660); numeric |
| 32 | Recap key 1: osculating elements wiggle, mean elements show the drift; J2 turns the node west for prograde, east for retrograde orbits; a Sun-synchronous orbit turns its node with the Sun. | Vallado §9.2, p. 616; §9.6.1, Fig. 9-4; §11.4.1, p. 863 | as rows 8, 15, 18 |
| 33 | Recap key 2: at the critical inclination the perigee stays put; to measure a rate, unwrap, then fit a line over many orbits. | Vallado §9.6.1, p. 660 | as rows 27, 31 |

## Computed on screen (no citation needed)

- Example orbit: 400 km altitude, circular speed, i = 51.6°, start at the ascending node with Ω0 = 40°, two-body + J2 (Cowell; J2 pull = complex-step gradient of U_J2, as in L1), DOP853, rtol 1e-10, atol 1e-6, 20 days. Osculating a from the two-body energy, osculating Ω from h.
- Day 1: osculating a swings by 12.0 km ("about twelve kilometers"), twice per orbit; the orbit averages of a stay within 2 % of that swing ("on average, it does not move"); Ω drops by about 5° in the day (all asserted).
- Node-rate curve at 400 km circular from the Lagrange equation and the lesson's R̄ (complex-step ∂R̄/∂i, checked against a central difference): negative for i < 90°, positive for i > 90°, zero at 90° (asserted). ISS-like orbit: −5.0 °/day; one turn in 72 days ("about seventy two days", screen "≈ 72 days"; lesson: "about 70 days").
- 20-day straight-line fit of the unwrapped osculating Ω: −5.0 °/day (asserted to round to −5.0, like the Lagrange value at the initial a). The wrapped angle jumps once, after about 8 days (asserted).
- Fits over a quarter orbit, for 40 start phases: from −1.1 to −8.9 °/day (asserted ranges; the two extreme windows are drawn).
- Sun-synchronous inclination (root of Ω̇(a, 0, i) = 0.9856 °/day): 96.7° at 300 km, 98.6° at 800 km (Vallado Example 11-2 also gives 98.6°), 100.4° at 1200 km, growing with altitude (asserted); 97.0° at 400 km (marked "≈ 97°"). With i 0.5° above the root the node rate exceeds the Sun's, below it falls short (asserted).
- Seasons: a plane fixed in space against the Sun line changes its angle by the Earth's orbital angle: 90° after a quarter year ("three months later … ninety degrees").
- Perigee rate (Eq. 9-39) at 400 km: +16 °/day at i → 0, zero at 63.4° and 116.6° (asserted), negative between.
- Local time sketch: 08:00 is four hours before noon, 15° per hour, so the node is drawn 60° from the Sun direction.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| "RADARSAT (Canada)", "watch the polar ice", "Sun-synchronous orbit" | Vallado p. 864 (Example 11-2) |
| "the bulge turns the plane: pick the right inclination" | Vallado p. 863 |
| recap: a_J2 = ∇U_J2 (arrows computed), "E constant", "h_z constant" | Vallado pp. 521, 547; p. 655 Eq. (9-43); L1 |
| "osculating elements: the two-body orbit it would follow if the perturbations stopped at this instant"; "osculate: Latin for kiss" | Vallado p. 616 |
| "400 km, 51.6°, integrated with J2"; "swings 12 km, no drift"; "drifts 5° per day" | Vallado p. 726 (ISS); computed |
| "short-period: ~ one orbit", "long-period: weeks", "secular: unbounded" | Vallado pp. 614–615 |
| "mean elements: short-period wiggles averaged out" | Vallado p. 616 |
| "round Earth" / "with bulge" node markers, pull arrows toward the equator, "like a spinning top" | Vallado pp. 658–659, Fig. 9-3 |
| R̄ = μJ2R²/(4a³η³)(2 − 3 sin² i), η = √(1 − e²) | Vallado p. 649, Eq. (9-36) (rearranged, see Notation) |
| "averaged: no mean anomaly, node or perigee left" | Vallado p. 649, Eq. (9-36) |
| (da/dt)sec = (de/dt)sec = (di/dt)sec = 0 | Vallado p. 626, Eq. (9-12) with Eq. (9-36); p. 656 |
| Ω̇ = 1/(n a² η sin i) ∂R̄/∂i | Vallado p. 649 |
| "drift: Ω, ω, M" | Vallado p. 647 |
| Ω̇ (°/day) against i, "west", "east", polar dot; "51.6°: −5.0°/day", "one turn ≈ 72 days" | computed; Vallado Fig. 9-4, pp. 656, 660 |
| Ω̇_⊙ = 360°/365.2422 days = 0.9856 °/day | Vallado p. 863 |
| "plane fixed in space", "angle to the Sun changes"; "node turns with the Sun", "angle to the Sun stays" | Vallado pp. 862–863; computed geometry |
| Sun line on the rate curve (labelled "Sun"), "i ≈ 97°", "retrograde" | Vallado p. 863; computed |
| Sun-synchronous inclination against altitude, "800 km: 98.6°" | computed; Vallado p. 865 (Example 11-2) |
| "named by the local time of the ascending node", "e.g. an 0800 orbit", "node at 08:00" | Vallado p. 864, Fig. 11-11 |
| "steady sunlight for the solar cells", "same viewing conditions" | Vallado p. 862 |
| "node rate: most sensitive to i", "the Sun's pull drifts i", "burns change i, with overshoot", window sketch | Vallado pp. 865–868 (Fig. 11-13 on p. 868) |
| zoomed rate curve, "faster than the Sun: the node runs east" | Vallado Eq. (11-17), pp. 865–866; computed |
| ω̇ = ¾ n J2 (R/p)² (5 cos² i − 1); Ṁ = n[1 + ¾ J2 (R/p)² η (3 cos² i − 1)]; p = a(1 − e²) | Vallado pp. 651–652, Eqs. (9-39), (9-41) |
| 5 cos² i = 1, i = 63.4°, 116.6°, "critical inclination" | Vallado p. 660 |
| i = 45° vs 63.4° apsides sketch | Vallado pp. 660–661; Eq. (9-39) |
| "Molniya orbits", "Soviet communications", i ≈ 63.4°, "apogee: north" | Vallado pp. 714–715; p. 726 |
| wrapped Ω (0…360°), unwrapped Ω, "fit: −5.0°/day"; quarter-orbit fits "−1.1 … −8.9°/day", "20 days: −5.0°/day" | computed; method: lesson, Vallado pp. 614, 660 |

## Lesson text versus book

Checked `lessons/m04/L2_secular_j2.md` against the pages above. Symbols and
equations agree (Eqs. 9-36, 9-39, 9-41, the Lagrange equation on p. 649, the Sun
rate on p. 863, the critical inclinations on p. 660). Remarks:

- Molniya: Vallado p. 714–715 says the near-critical inclination "yields little to
  no precession of the nodes". Physically the critical inclination stops the
  apsidal rotation (p. 660), not the nodal motion; the lesson (and the lecture) say
  only that Molniya uses an inclination near the critical one with the apogee over
  the northern latitudes, which is supported. No change needed in the lesson.
- The lesson's "10:30 descending" example has no page in Vallado that I found;
  the lecture uses Vallado's own "0800 orbit" (Fig. 11-11) instead.
- The lesson says the ISS plane turns once in about 70 days; computed with the
  first-order rate at 400 km, 51.6°: 72 days. Consistent.

## Left out (no source read, or a spoiler)

- Frozen orbits (J3, the eccentricity vector circle): dropped to keep five ideas;
  the closing pointer sends the learner to that part of the lesson. The frozen
  eccentricity is a drill answer.
- Kozai and Brouwer mean elements and their differences (Vallado §9.7): not needed
  for the five ideas.
- The closed forms of Ω̇ (D3), of the Sun-synchronous cos i (D4) and the ratio
  ω̇/Ω̇ (D5).
- The notebook comparison (fit versus formula with mean a versus a0) and the
  check-yourself questions.

## Narration choices for the voice (Phonon, Preston)

- Words the voice is known to get wrong are avoided: "apoapsis", "conic",
  "Vallado's" ("the orbit textbook"), "oblate" ("the Earth's bulge"),
  "separatrix". "precess" is not used; the narration says "turns".
- "RADARSAT" is written "Radarsat" in the narration (an all-capital word is
  spelled letter by letter); the screen shows "RADARSAT".
- "J2" is written "J two"; "h z"; "D three", "D four"; numbers as words.
- Symbols: "a, e and i", "five cosine squared i, minus one" ("cos" alone was weak in the listen check).

## Render

Final render after verification v1 (scratchpad `lectures_v4/m04/L2.mp4`):
8.4 min (502 s), 51 narration blocks, 1320 words, 33 citations, 0 visual
findings, 0 style warnings. Long silences: the four prediction pauses
(2.7–2.8 s), the three quick-check pauses (3.7–3.8 s), and 1.5 s between the
two recap key sentences (key tone pause plus GAP). Frame review: a frame at the
end of every block (first render); full-resolution frames of every changed block
in the final render (hook, ISS cite, node sketch with the turning h and its
label, polar and ISS dots, Sun-rate line label, unwrapped curve under the dashed
fit, the "−5.0" and "−1.1 … −8.9" labels). Every `fitw` shrink was checked
against the size minimums (Text 30, MathTex 44).

Audio (audit of the final render: peak 0.78, no clipping, clicks or overlaps):
- "osculating" (PHONON_RESPELL "osk-you-lat*"): 4 of 7 clips are clean in the
  listen check; in 3 the recognizer writes "osk u lating" / "oscu-lating", that is
  the word split into its sounds (similarity 0.80–0.95). The audit marks two of
  them CUT-START because the first word differs; the clip start is not cut.
- Recap key: "A Sun synchronous orbit" heard as "Sun's synchronous" (the two
  s sounds join; the same wording passes in other blocks). Recognizer ambiguity.
- "five cosine squared i": cosine 0.74–0.81, squared 0.90–0.93 (clear).

Changes after verification v1: #2 "No engine drives that turn. The Earth's bulge
turns the plane…"; #9 cite "Vallado §9.10, p. 726, Table 9-4"; #18 "the node of a
prograde orbit like ours slides backward, to the west"; #21/#22 the polar and ISS
dots fade in before the Indicate (two `play` calls); #22 "about seventy two
days" (screen ≈ 72 days); #36/#38 "five cosine squared i"; #40 cite adds §9.6.1,
p. 660; #42 "they wiggle" removed (no wiggle visible at that scale); the "h"
label follows the arrow; the Sun-rate line is labelled "Sun"; the unwrapped curve
is drawn wider under a dashed fit line; "{-}5.0" and the quarter-orbit range use
a unary minus. Earlier audio fixes: the chapter-3 key is now "Sun synchronous
orbits are retrograde. J two turns the node east, with the Sun." ("in step" was
heard as "and step"); "Across this range of low orbits" replaces "twelve hundred
kilometers"; chapter 1 says "The node is different. It drifts steadily".
