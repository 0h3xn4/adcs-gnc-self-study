# Verification v1: m03.L2 "Classical orbital elements"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m03/L2_orbital_elements.py (50 `say` blocks incl. `key_after`; 37 cited, 13 uncited). Rendered video: lectures_v4/m03/L2.mp4 (494.5 s; title card "about 8 minutes" matches; all 50 narration texts in L2.json match the .py; the video is newer than the .py).
Claims table lectures/m03/L2_orbital_elements.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 24, 27, 29, 80, 95, 96, 97, 98, 99, 100, 101, 102, 103, 105, 106, 107, 108, 112, 113, 114, 116, 117, 118, 119, 151, 155, 162, 615.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m03L2/chk.py: own COE2RV with the expanded [IJK/PQW] matrix typed from p.119, not the lecture's R3 R1 R3 product; own RV2COE typed from Algorithm 9, p.114, with its quadrant tests; own ROT1/ROT3 typed from Eq. 3-15): example a = 15 000 km, e = 0.4, i = 50°, Ω = 40°, ω = 60°, ν = 80° → r = (−10 042.78, −2 072.31, 5 801.33) km, v = (−2.94664, −5.14398, −2.43887) km/s; from the rounded screen values: a = 15 000.0 km, e = 0.39999, i = 49.998°, Ω = 39.998°, ω = 60.002°, ν = 79.999° (all round to the screen values); r_P = (2 045.9, 11 602.7, 0) km, A_PNᵀ r_P = r_N; [IJK/PQW] = ROT3(−Ω)ROT1(−i)ROT3(−ω) = A_PNᵀ; cos 80° = cos 280° = 0.17365, r = 11 781.65 km at both; v_P at ν = 0 = (0, 7.874, 0) km/s; at the ascending node v·east = +4.34 (i = 50°), −3.37 (i = 120°), 0 (i = 90°) km/s; TLE a from n = 6 768.357 km (Vallado 6 768.3568 km), screen roundings 51.62, 13.33, 0.00058, 102.57, 257.60, 15.59; near-circular a = 7000 km, e = 10⁻⁶, i = 50°, Ω = 40°, ω = 30°, ν = 110°, +1 cm/s along the local horizontal → ω = 117.85°, ν = 22.15°, Δω = +87.85°, Δν = −87.85°, u = 140.000° before and after, Ω and i unchanged, e after the push 2.49·10⁻⁶; live state at ν = 80°: (−10.0, −2.1, 5.8) 10³ km, (−2.9, −5.1, −2.4) km/s.
Conventions: the lecture uses the lesson's (lessons/m03/L2_orbital_elements.md) and Vallado's: frame N with x̂ to the vernal equinox, ẑ to the north pole (p.151; Vallado IJK); h = r × v, n = ẑ × h, e of Eq. 2-78; a = −μ/(2ε) (Vallado ξ); cos i = h_z/h, cos Ω = n_x/n, cos ω = n·e/(n e), cos ν = e·r/(e r) (p.114); PQW with p̂ to periapsis, ŵ along h, q̂ 90° ahead (p.155); r_P, v_P of Eqs. 2-104, 2-106; r_N = A_PNᵀ r_P with A_PN a passive 3-1-3 sequence (ROT matrices of Eq. 3-15 are passive; p.119 writes the transpose). Same as the lesson. Vallado measures ω̃_true and λ_true eastward, the lesson in the direction of motion (p.101 footnote names the alternative); the lecture states neither direction (prograde pictures only).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson two. The United States military uses a compact format" | CONFIRMED | p.105: the U.S. military uses the two-line element set, "similar but not identical" to the classical elements, available to the general public through AFSPC; p.107: the format dates from when large file transfers were not possible (compact: fair paraphrase); p.107: decoded i = 51.6190°, Ω = 13.3340°, e = 0.0005770, ω = 102.5680°, M = 257.5950°, n = 15.59114070 rev/day. Screen roundings correct; e = 0.00058 "almost circular" (computed) | none |
| 2 | "These are close relatives of the classical orbital elements" | CONFIRMED | p.105 "similar but not identical"; p.106: first six values are the independent quantities, M instead of ν (screen "(lesson 3)" beside M); p.95: six quantities define the state; Fig. 2-16, p.96 (geometric meaning of each) | none |
| 3 | "This is Module three, lesson two. Next come Kepler's equation and Earth frames" | CONFIRMED | course map: m03.L3 "Kepler's equation and propagation", m03.L4 "Frames and time", Module 4 "Orbital mechanics II: perturbations and propagation" (gnclab/content/m03.py, m04.py); p.615: slow variables a, e, i, node, argument of perigee change very little during one revolution | none |
| 4 | "A quick look back at lesson one. The angular momentum h is constant" | CONFIRMED | p.24 Eq. (1-15): h = r × v constant, motion confined to the orbital plane; p.27 Eq. (1-21) ξ = −μ/(2a); p.98: e always points to periapsis; p.100: periapsis = closest point; p.29 Eq. (1-24) (thumbnail caption). Thumbnails: a drawn from the centre to periapsis (correct) | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals; match the lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Start with a picture. The equator defines a plane" | CONFIRMED | p.151: geocentric equatorial system, origin at the Earth's centre, fundamental plane the equator, I to the vernal equinox, K through the North Pole | none |
| 8 | "Now add the orbit. It lies in its own plane, tilted against the equator" | CONFIRMED | p.99 Eq. (2-82): i = tilt, measured from K̂ to h, 0° to 180°; p.114 form cos i = h_K/h = screen h_z/h | none |
| 9 | "The orbit crosses the equator twice. At the ascending node" | CONFIRMED | p.99: ascending node = crossing from south to north, all inclined orbits also have a descending node; Eq. (2-83) n = K̂ × h; p.112: "the vector pointing to the node" | none |
| 10 | "Capital Omega, the right ascension of the ascending node" | CONFIRMED | p.99 Eq. (2-84): angle in the equatorial plane, positive eastward from Î to the ascending node, 0° to 360°; screen cos Ω = n_x/n = p.114 form | none |
| 11 | "In plain words, i tilts the plane, and capital Omega swings it" (plain) | CONFIRMED | p.99 (i = tilt; Ω measured in the equatorial plane about K); Fig. 2-16, p.96. Animation tilts i to 70° and back, then turns Ω to 75° and back | none |
| 12 | "Time for a quick check. An orbit has an inclination of one hundred twenty degrees" | OK-uncited | question | none |
| 13 | "Against the Earth's rotation. Above ninety degrees, an orbit is retrograde" | CONFIRMED | p.99: 0°–90° travel "with the Earth", 90°–180° oppose the Earth's rotation (retrograde), exactly 90° = polar, over the poles. Node arrows: v·east = −3.37 km/s at i = 120° (computed) | none |
| 14 | "Two angles fix the plane. The inclination tilts it" (key) | CONFIRMED | p.99 | none |
| 15 | "Inside the plane, two more angles. The eccentricity vector e points to periapsis" | CONFIRMED | p.98 (e points to periapsis); p.100 Eq. (2-85): ω from the ascending node in the direction of satellite motion to periapsis; screen formula and "from n to e, with the motion" correct | none |
| 16 | "Then the satellite itself. The true anomaly, nu, is the angle from e to r" | CONFIRMED | p.100 Eq. (2-86); Fig. 2-16 caption, p.96: the six classical elements a, e, i, Ω, ω, ν; p.95 a = size, p.97 e = shape | none |
| 17 | "In plain words, two angles place the plane. Small omega turns the ellipse" (plain) | CONFIRMED | pp.99–100; Fig. 2-16 | none |
| 18 | "Before I show it. The satellite flies along its orbit. Which of the six numbers change?" | OK-uncited | question | none |
| 19 | "Only nu. Without perturbations, the other five stay fixed" | UNSUPPORTED (sentence 4, general) | p.80: between positions only ν changes ("or associated parameters for the special orbits"; non-special example: CONFIRMED). p.615: Cartesian coordinates "change dramatically" during one revolution. "All six of its numbers change all the time" is true for the inclined example on screen but not in general: an equatorial orbit keeps r_z = v_z = 0 | "The state vector is different. Its numbers change a lot during every orbit." (or "Here, all six of its numbers keep changing.") |
| 20 | "Five elements describe the orbit. Only nu tells you where the satellite is" (key) | CONFIRMED | p.80; p.100: ν determines the current position relative to periapsis | none |
| 21 | "Now the real task. Observations of a satellite usually reduce to a position and a velocity" | CONFIRMED | p.112: observations "usually reduce to position and velocity vectors"; need the elements from them | none |
| 22 | "First, build three helper vectors. h is r cross v" | CONFIRMED | pp.112–113, Algorithm 9: h = r × v, n = K̂ × h, e from Eq. (2-78) | none |
| 23 | "Then each element takes one line. The energy gives the semi-major axis" | CONFIRMED | p.113: a = −μ/(2ξ); the remaining elements from dot products (Eqs. 2-82, 2-84 to 2-86); p.114 Algorithm 9. Screen list = p.114 with ξ → ε, K → z, I → x | none |
| 24 | "In plain words, h fixes the plane, n marks the node, and e marks periapsis" (plain) | CONFIRMED | pp.99–100 (i from h; Ω from n; ω from n and e; ν from e and r) | none |
| 25 | "Let's compute it for our example. Out come round numbers" | OK-uncited | computed: from the rounded screen r, v: 15 000 km, 0.400, 50.0°, 40.0°, 60.0°, 80.0° | none |
| 26 | "Here is the trap. Arc cosine only returns angles from zero to one hundred eighty degrees" | CONFIRMED | p.99: arccos always returns 0°–180°, no further check for i; Ω 0°–360° (p.99); ω, ν 0°–360° (p.100) | none |
| 27 | "Time for a quick check. Arc cosine says nu is eighty degrees" | OK-uncited | question | none |
| 28 | "Two hundred eighty degrees. It is the mirror image across the line to periapsis" | CONFIRMED | computed: cos 80° = cos 280°, same radius; p.99–100 and p.114: each of Ω, ω, ν has one IF test (tests not said or shown) | none |
| 29 | "Arc cosine is enough for i. Capital Omega, omega and nu each need a quadrant check" (key) | CONFIRMED | p.99; p.100; p.114 | none |
| 30 | "Now the way back. Start in a frame that lies in the orbit plane, PQW" | CONFIRMED | p.155: fundamental plane = satellite orbit, origin at the Earth's centre, P towards perigee, Q 90° from P in the direction of motion, W normal to the orbit; lesson: ŵ along h, q̂ = ŵ × p̂ | none |
| 31 | "In this frame, the state is simple. r is the conic radius" | CONFIRMED | p.116 Eq. (2-104); p.117 Eq. (2-106); p.114 p = a(1 − e²); screen formulas match the images | none |
| 32 | "Before I show it. At periapsis, nu is zero. Which way does v point?" | OK-uncited | question | none |
| 33 | "Straight along q. Its first component, minus sine nu, is zero there" | CONFIRMED | p.117 Eq. (2-106); v_P(ν = 0) = (0, 7.874, 0) km/s (computed) | none |
| 34 | "Next, turn a copy of frame N into PQW, in three elementary turns" | CONFIRMED | p.119: r_IJK = ROT3(−Ω)ROT1(−i)ROT3(−ω) r_PQW, i.e. frame turns about K by Ω, about the node line by i, about W by ω; p.162 Eq. (3-15) ROT1/ROT3 passive; lesson "turn to the node, tilt the plane, turn to periapsis". Animated triad ends on p̂ ∥ e, ŵ ∥ h (computed) | none |
| 35 | "This is a three one three sequence, as in Module one" | CONFIRMED | lesson (passive 3-1-3, Ω, i, ω; r_N = A_PNᵀ r_P); p.119 transpose form; numeric: [IJK/PQW] = A_PNᵀ | none |
| 36 | "Let's check it with our example. Rotate r in P" | OK-uncited | computed: r_P = (2046, 11 603, 0) km → r_N = (−10 043, −2072, 5801) km | none |
| 37 | "In PQW, the state is simple. Three turns, capital Omega, i, then omega" (key) | CONFIRMED | pp.116–119. Correct read as turns of the frame about its moving axes (block 34); see optional points | none (optional, see below) |
| 38 | "Now the edge cases. Make the orbit circular. Where is periapsis?" | OK-uncited | question | none |
| 39 | "There is none. With e equal to zero, omega and nu are undefined" | CONFIRMED | p.100: ω undefined for e = 0, ν undefined for circular orbits; p.102 Eq. (2-89): u from the ascending node to r in the direction of motion; Eq. (2-90) u = ω + ν always valid | none |
| 40 | "Now lay an elliptical orbit in the equator. The node vector shrinks to zero" | CONFIRMED | p.99: equatorial orbits have no nodes, Ω undefined; p.112: |n| = 0 indicates equatorial; p.101 Eq. (2-87): ω̃_true from the vernal equinox (Î) to e | none |
| 41 | "If the orbit is circular and equatorial, only one angle is left" | CONFIRMED | p.103 Eq. (2-92): λ_true from the I axis to the satellite position | none |
| 42 | "Your code follows one rule. Set the undefined angles to zero" | CONFIRMED | lesson "Course convention" table; p.117 Eq. (2-105), p.118 Eq. (2-107) and Algorithm 10: same substitution (screen table rows match) | none |
| 43 | "Real orbits are never exactly circular or equatorial" | CONFIRMED | p.101: "We never see perfectly circular and equatorial orbits", orbits close to these limits may cause problems in computer solutions | none |
| 44 | "Before I show it. You push the satellite forward by one centimeter per second" | OK-uncited | question | none |
| 45 | "Let's compute it. Omega jumps by almost ninety degrees" | OK-uncited | computed: ω 30.0° → 117.8° (+87.85°), ν 110.0° → 22.2°, u = 140.0° unchanged | none (optional, see below) |
| 46 | "Near a special case, trust the combined angle" (key) | UNSUPPORTED (sentence 1; cited pages) | p.98 footnote: near the circular boundary some angles change rapidly, choose an alternate set such as equinoctial; p.108: equinoctial elements overcome the special-geometry difficulties (sentence 2 CONFIRMED). Neither cited page says to use the combined angle; the lecture shows it only for one near-circular example. p.101 does support it: astronomers use the combined angles ω̃ and λ_M for real-world orbits close to circular and equatorial | Add "§2.4.1, p. 101" to the cite (and to row 33), or narrow sentence 1 to the example: "Near a circular orbit, trust their sum." |
| 47 | "Here are the five ideas again, one picture each" | OK-uncited | recap intro | none |
| 48 | "The inclination and capital Omega place the plane. Small omega and nu" (key) | UNSUPPORTED (sentence 3, "every element") | p.113: a comes from the energy and e is the magnitude of e; "the final step uses the dot product" for the remaining elements (Eqs. 2-82, 2-84 to 2-86). Block 23 says this correctly ("each angle"); the recap widens it to every element | "Three helper vectors give every angle through a dot product." |
| 49 | "Arc cosine needs a quadrant check for three of the angles" (key) | CONFIRMED | p.114; pp.116–119; p.101 (combined angles for near-circular and near-equatorial real-world cases); p.98 footnote | none |
| 50 | "Now open the lesson notebook and move the sliders" | OK-uncited | lesson "See it" (sliders), D3, D4, `gnclab check m03.L2` | none |

## Counts (50 blocks)

- CONFIRMED: 34 (1, 2, 3, 4, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 20, 21, 22, 23, 24, 26, 28, 29, 30, 31, 33, 34, 35, 37, 39, 40, 41, 42, 43, 49)
- WRONG: 0
- UNSUPPORTED: 3 (#19 "All six of its numbers change all the time"; #46 "trust the combined angle" not on the cited pages; #48 "every element through a dot product")
- OK-uncited: 13 (5, 6, 12, 18, 25, 27, 32, 36, 38, 44, 45, 47, 50)

Total 34 + 0 + 3 + 13 = 50.

## On-screen formulas and numbers

All correct: TLE card i = 51.62°, Ω = 13.33°, e = 0.00058, ω = 102.57°, M = 257.60°, n = 15.59 rev/day (p.107); L1 thumbnails ε = −μ/(2a) (1-21), r = p/(1 + e cos ν) (1-24); x̂ → vernal equinox, ẑ → north pole (p.151); cos i = h_z/h, 0° ≤ i ≤ 180° (2-82, p.114); n = ẑ × h (2-83); cos Ω = n_x/n, eastward 0°…360° (2-84, p.114); i > 90° retrograde, i < 90° with the Earth, i = 90° polar (p.99); cos ω = n·e/(n e) (2-85); cos ν = e·r/(e r) (2-86); element card a = 15 000 km, e = 0.40, i = 50.0°, Ω = 40.0°, ω = 60.0°, ν live; state card r in 10³ km and v in km/s (values at ν = 80° recomputed); h = r × v, n = ẑ × h, e (lesson 1) (p.113); a = −μ/(2ε), e = |e| and the four cosines (p.114); r = (−10 043, −2072, 5801) km, v = (−2.9466, −5.1440, −2.4389) km/s; results 15 000 km, 0.400, 50.0°, 40.0°, 60.0°, 80.0°; arccos 0°…180°, Ω, ω, ν 0°…360° (pp.99–100); 80°/280° same cosine, same distance; perifocal frame p̂ → periapsis, ŵ ∥ h, q̂ = ŵ × p̂ (p.155, lesson); r_P, v_P, p = a(1 − e²) (2-104, 2-106, p.114); turns about ẑ by Ω, about n by i, about ŵ by ω (p.119); A_PN: 3-1-3, Ω, i, ω; r_N = A_PNᵀ r_P (lesson, p.119); r_P = (2046, 11 603, 0) km → r_N as in chapter 3; e = 0: ω, ν undefined; u = ω + ν (2-90); i = 0: n = 0, Ω undefined; ω̃_true: x̂ → e (2-87); λ_true: x̂ → r (2-92); substitution table (2-105, 2-107, lesson); e = 10⁻⁶, ω 30.0° → 117.8°, ν 110.0° → 22.2°, u = 140.0°, push +1 cm/s (computed). Only the e label stays at 10⁻⁶ after the push (optional point).

## Examiner rule (drills m03.coe-h, m03.coe-quadrants, m03.special-angles; derivations D3, D4)

No spoiler found. Not shown or spoken: any quadrant sign test (the RAAN, ω, ν, u and longitude tests of the drills; "one sign test each: your exercise" only, as in the lesson); cos ν from p, e and r; the retrograde direction rule for the true longitude; the product order of A_PN (the turn sequence Ω, i, ω and "passive 3-1-3" are stated at the level of the lesson's Read section; "the order of the product: your exercise"); the radial velocity (D3) and the flight-path angle (D4), only named. v_P of Eq. (2-106) is shown, as in the lesson. Block 26 ("for i, that is enough; the other three can go all the way around") answers check-yourself 3 at the level of the lesson's Read section; check-yourself 1 and 2 (no GEO example) are not answered. The worked examples are fixed, not drill instances.

## Frame review (one frame at the end of every block, 1 frame/s over 80–147 s, 186–201 s, 325–346 s, 376–413 s, 438–448 s; full 1920×1080 for details)

- 0–19 s: the TLE orbit is drawn as a straight yellow line across the Earth disc, with no equator or axes. The narration names "fifty one point six degrees" and "an almost circular shape", but the picture shows neither. Add the equator (and ẑ), or tilt the view so the orbit reads as a ring.
- 93–147 s: the ascending node and n point almost at the viewer. The node dot sits on the Earth disc and the n arrow is a short red stub under the dot while the narration says n "points to that node" (99–103 s). Labels "n" and "Ω" touch the equator outline (also 148–237 s, 383–392 s).
- 148–200 s: the in-plane angles are tiny. The ν arc (radius 7600 km) is a ~40 px squiggle next to the satellite, the "ν" label touches the orbit and the e arrow, the ω arc and label lie on the Earth disc, and the r arrow is a stub.
- 187–200 s: the units label "10³ km, km/s" touches the "v_z" row.
- 201–237 s: the "v" label sits on the ẑ axis, "r" touches the ẑ axis, and the v arrow is a ~50 px stub.
- 250–290 s: the 80° and 280° arcs are drawn on top of the Earth disc; "80°" touches the orbit ellipse and "280°" touches the Earth outline.
- 304–330 s: the v arrow and the satellite dot touch the "q̂" label; the ŵ symbol overlaps the Earth outline.
- 383–392 s: the "u" label lies on the r arrow and the orbit line.
- 393–412 s: with Ω + ω = 100°, the e arrow lies almost on the ŷ axis, so e and ŷ are hard to tell apart; "ω̃_true" (400–406 s) and "λ_true" (411–413 s) touch the equator outline.
- 423–454 s: "r" touches the orbit circle.
- 459–481 s: thumbnail 2 is captioned "ω, ν: in the plane" but shows only the e arrow and the ν arc (no node, no ω), so the thumbnail does not match its caption.
- Silences > 1.2 s that are not think pauses: 119.0 s (1.5 s), 444.4 s (1.3 s, inside block 45), 468.9 s (1.4 s).
- Audio take warnings: the "matrix" items (blocks 30, 34, 37, 49) are audit artefacts. The TTS text is "P Q W" without "matrix" (checked with phonon_text), but the audit's reference adds it. "nu" → "new" and "fifteen thousand" → digits are recogniser ambiguities. "equinoctial" heard as "equinoxial" (block 46) needs a PHONON_RESPELL entry (already requested in the sources file).
- No content in the citation band and no clipped text. vcollect and the render report 0 visual findings. Visuals match the narration elsewhere: retrograde arrows at i = 120°, live element and state cards, v along q̂ at ν = 0, the three turns in order, and ω/ν/u values during the push.

## Claims table

Consistent in count with the lecture (37 rows incl. 15a and 18a = 37 cited blocks). Row 14 must change with #19. Row 33 must add §2.4.1, p.101 (or narrow with #46). Row 34 must say "every angle" with #48.

## Optional points

- #37 and recap thumbnail "PQW →(Ω, i, ω) N": correct for turns of the frame about its moving axes. Applied to the vector in that order, though, the turns give the wrong product (p.119 applies ROT3(−ω) first). Consider "Three turns of the frame, capital Omega, i, then omega, connect it to N", or label the thumbnail "N →(Ω, i, ω) PQW".
- #45: sentence 2 starts with "Omega", which a listener cannot tell from capital Omega. Use "Small omega jumps…".
- 423–454 s: the "e = 10⁻⁶" label stays after the push, but e becomes 2.5·10⁻⁶ (computed). Label it "before the push", or drop it after the push.
- #42 table: the row "equatorial" means "equatorial, not circular" (lesson wording); the lesson's label avoids a misreading.
- #35: the step text "2. about n by i" is blue, while n is red everywhere else.
