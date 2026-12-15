# Verification v1: m08.L2 "Universal variables and Lambert's problem"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m08/L2_lambert.py (46 `say` blocks incl. `key_after`; 33 cited, 13 uncited). Render checked: lectures_v4/m08/L2.mp4 (532 s, newer than the .py) with L2.json.
Claims table lectures/m08/L2_lambert.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 27, 58, 62, 63, 65, 69, 71, 83, 84, 92, 93, 94, 323, 343, 373, 467, 468, 469, 470, 471, 489, 490, 491, 492, 493, 954, 955, 956. Text layer read: Vallado pp. 472–473 (minimum-energy semimajor axis, Eq. 7-37), 950 (c3 = 2ξ = v∞²); lessons/m08/L2_lambert.md, lessons/m08/L3_initial_od.md, lessons/m03/L3_kepler_propagation.md.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad m08l2v/chk.py, chk2.py: own Stumpff c2/c3 typed from Eq. (2-49) and Algorithm 1, own Algorithm 8 (KEPLER) typed from pp. 93–94, own Algorithm 58 typed from pp. 492–493 with A = t_m √(r r0 (1 + cos Δν)), mpmath at 50 digits): C(10⁻¹²) closed form 0.5000444503, true 0.4999999999999583 (→ 0.500000000000); v_esc(7000 km) 10.67 km/s, α signs for 8.4 / v_esc / 12 km/s; 40-min step χ = 4529.031, 5120.881, 5104.458, 5104.446, 5104.446 (√m), f = −0.5092, g = 1418.7 s, f ġ − ḟ g = 1 − 1e-16; Δt = 0: f = 1, g = 0; family 20/30/45/70/120 min: z = −1.888, 0.490, 3.369, 6.787, 10.978, each lands on r2 within 7 mm; long way (t_m = −1) retrograde, z > 0; tof(z) rises monotonically from y = 0 at z = −5.73, parabola at 27.8 min; bisection on [−4, 12] for 45 min: 29 evaluations, z = 3.3685, miss 0.96 mm; full Algorithm 58 start gives the same z; A = 0 at 180°; cell Δv1 1.504, Δv2 1.562, total 3.066 km/s; √7.7 = 2.775 km/s; transfer angle 110° (z part of r1 × r2 > 0), long way 250°.
Conventions: the lecture follows the lesson: SI, μ = 3.986004418e14, α = 1/a = 2/r0 − v0²/μ, z = αχ² (Vallado ψ), C = c2, S = c3; universal Kepler equation in the lesson's rearranged form of Eq. (2-50) (algebra checked: r0 χ(1 − ψ c3) = r0 χ − α r0 χ³ c3); A = sin Δθ √(r1 r2/(1 − cos Δθ)) equals Vallado's Eq. (7-60) and Algorithm 58's t_m √(r r0 (1 + cos Δν)); √μ Δt(z) = (y/C)^{3/2} S + A√y equals p.491 with χ = √(y/c2). Lesson ḟ = (√μ/(r r0))(αχ³S − χ) equals Algorithm 8 (p.94). Same symbols as lessons/m08/L2_lambert.md; no lesson/book conflict found.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module eight, lesson two. Picture the twenty eighteen launch window to Mars" | UNSUPPORTED (sentence 5) | p.954–955 (image): porkchop plots map Earth departure date against Mars arrival date; a new departure/arrival date gives "a new trajectory": CONFIRMED. p.956: the best Type I (short way) transfers "require" a departure c3 of 7.7 km²/s², a mission "could launch" with c3 about 7.7. The book describes the design space, not a trip that flew; "The best short way trip left the Earth" claims a flown trip. Screen sketch labelled "sketch"; arc computed with the same solver | "The best short way transfer needed a C three of about seven point seven." Screen: "best short-way transfer:" |
| 2 | "Each of those orbits answers one question" | CONFIRMED | p.954: the Lambert solution gives the trajectory for a particular departure and arrival date; p.467: two position vectors and the time of flight known, orbit between unknown | none |
| 3 | "This is Module eight, lesson two. Lesson one gave you burns" | WRONG (sentence 4) | lessons/m08/L3_initial_od.md: Gibbs, Herrick–Gibbs and Gauss's method; Gauss uses Lagrange coefficients f, g; Lambert's problem is not used. The preceding sentence makes "the same tool" = connecting two points in a given time (Lambert). Vallado p.467 calls Lambert an IOD technique, but that is not what the course's lesson 3 does. Course map labels correct (gnclab/content/m08.py) | "Lesson three then uses f and g again, to find orbits from observations." |
| 4 | "First, a short look back. The rocket equation turns delta v into propellant" | CONFIRMED | p.373 ideal rocket equation (LN of mass ratio); p.323 Fig. 6-4 "two-impulse minimum change in velocity" between the circles, Eq. (6-3) τ = half the transfer period; p.343 Eq. (6-19): the smaller v_initial, the less Δv. Thumbnails Δv = I_sp g0 ln(m0/m_f), "half an ellipse", 2v sin(Δi/2) correct | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals match the lesson objectives (content m08.py) | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "In Module three, you solved Kepler's equation for an ellipse" | UNSUPPORTED (course history) | p.65, 69, 71: Algorithms 2–4 KepEqtnE (E), KepEqtnP (B), KepEqtnH (H): CONFIRMED, screen "solve for E / B / H" correct. But lessons/m03/L3 objective 1: "Solve Kepler's equation robustly … and for hyperbolas"; the learner already solved the hyperbolic form in Module 3, while the narration presents it as new | "In Module three, you solved Kepler's equation for the ellipse and the hyperbola, with two different equations. A parabola needs a third one." |
| 8 | "The universal variable, chi, removes that split" | CONFIRMED | p.58 §2.2.4: a universal approach for all orbit types; p.92: Algorithm 8 uses "one formulation for all orbit types"; p.93: α = −v0²/μ + 2/r0, "valid for all orbits", branches on the sign of α. Screen α = 1/a = 2/r0 − v0²/μ and the three sign rows correct | none |
| 9 | "The equation needs two helper functions, C and S" | CONFIRMED | p.62 Eq. (2-49) and the cos/cosh, sin/sinh forms for ψ ≥ 0 / ψ < 0; p.93 ψ = χ²α. Screen C(z), S(z) = Eq. (2-49) with ψ = z | none |
| 10 | "Look at z equals zero. Both curves pass straight through it" | CONFIRMED | p.63 Algorithm 1: c2 = 1/2, c3 = 1/6 for |ψ| ≤ 10⁻⁶; "smooth transition over all ranges of ψ". Dots at (0, 1/2), (0, 1/6) correct | none |
| 11 | "Here is the trap. Near zero, the formula takes one minus the cosine" | OK-uncited | question | none |
| 12 | "Let's compute it, for z equal to ten to the minus twelve" | OK-uncited | computed: 0.500044 (wrong from the fifth digit), true 0.500000000000 (12 decimals); cancellation stated in the lesson | none |
| 13 | "Near zero, switch to a series. Its terms are your derivation, D three" (key) | CONFIRMED | lesson: Taylor series for small |z|, D3, "the grader asks for 1e-12 relative accuracy everywhere" (public lesson text); p.62–63: series representation, Algorithm 1 special case | none |
| 14 | "Now propagate. You know the start, r zero and v zero" | CONFIRMED | p.62 Eq. (2-50) (image); screen equation = lesson's rearranged form (algebra checked) | none |
| 15 | "You solve it with Newton's method. The slope of this curve is simply the radius" | CONFIRMED | p.94 Algorithm 8: the Newton step divides by r; p.58 Eq. (2-40) χ̇ = √μ/r, so d(√μ Δt)/dχ = r; p.93: χ0 ≈ √μ Δt α for an ellipse. Screen χ0 = √μ α Δt correct | none |
| 16 | "Let's run it, for a forty minute step on this ellipse" | OK-uncited | computed χ0…χ3 = 4529.031, 5120.881, 5104.458, 5104.446 (χ4 equal to 3 decimals); unit √m | none |
| 17 | "Then f and g build the new position from the old state" | CONFIRMED | p.94 Algorithm 8: f = 1 − χ²c2/r0, g = Δt − χ³c3/√μ, r = f r0 + g v0, v = ḟ r0 + ġ v0; p.83 Eq. (2-58) | none |
| 18 | "In plain words, the new position is a mix" | OK-uncited | computed f = −0.509 → "−0.51", g = 1418.7 s → "1 419 s"; f r0 drawn opposite r0 | none |
| 19 | "Time for a quick check. You propagate for zero seconds" | OK-uncited | question | none |
| 20 | "The coefficient f equals one, and g equals zero" | CONFIRMED | lesson f, g formulas with χ = 0 (Δt = 0); computed f = 1, g = 0 | none |
| 21 | "Here is one more check, for every step" (key) | CONFIRMED | p.84 Eq. (2-63): h = (f ġ − ḟ g) h, so 1 = f ġ − ḟ g; p.83: angular momentum is constant; p.94 "Check f ġ − ḟ g = 1". Screen "this step: 1.000000000" computed | none |
| 22 | "Now turn the problem around. You know two positions" | CONFIRMED | p.467: two position vectors and time of flight known; IOD technique and transfer problem (rendezvous and intercept); p.425 | none |
| 23 | "Before I show it. How does the flight time change the orbit?" | OK-uncited | question | none |
| 24 | "Let's compute five of them. A short flight needs a fast, flat path" | OK-uncited | computed: 20 min z < 0 (hyperbola), 30–120 min z > 0; each lands on r2 (mm); arcs nest, longer flights further out | none |
| 25 | "Among all these ellipses, one has the smallest semi-major axis" | WRONG (sentence 1 vs screen) | pp.472–473: semimajor axes below the minimum-energy value give no solution (Eq. 7-37), so the minimum-energy transfer is the ellipse with the smallest a among ALL ellipses through r1 and r2: CONFIRMED. But "these ellipses" points at the four drawn ones; the one with the smallest a among them (70 min, computed) is not the minimum-energy transfer. Cite p.470 only names the topic | "Among all ellipses through these two points, one has the smallest semi-major axis." Cite: "Vallado §7.6.1, pp. 470, 472–473" |
| 26 | "There is a second choice. From r one to r two, you can go the short way" | CONFIRMED | p.468 Fig. 7-8: short way Δν < 180°, long way > 180°; "two paths will satisfy the requirement"; p.469 Eq. (7-33) t_m = ±1. Screen 110° / 250° computed | none |
| 27 | "Here is the trap. The dot product gives the angle only between zero and one hundred eighty" | CONFIRMED | p.469 Eq. (7-33): cos Δν from the dot product, sign of sin Δν from t_m; lesson: sign of (r1 × r2)_z against the wanted sense. Screen formula and rule correct | none |
| 28 | "One case has no answer. At exactly one hundred eighty degrees" | UNSUPPORTED (sentence 1) | p.468: at Δν = 180° most techniques "can't determine a solution because many answers yield the same final position vector", and the plane is not uniquely determined; p.492 Algorithm 58: if A = 0, "we can't calculate the orbit"; p.493: Battin's method does not suffer from this. So the case has many answers, and this method fails; "no answer" is wrong in kind. Screen "no unique plane", "A = 0" (computed 0), "sketch": correct | "One case breaks the method. At exactly one hundred eighty degrees, …" |
| 29 | "Two positions, a flight time, and the direction of motion give one orbit" (key) | CONFIRMED | p.468: if the transfer method t_m is specified, "the problem has one unique solution"; "avoid 180°" from p.468 | none (optional: "one zero-revolution orbit", p.469 Fig. 7-9) |
| 30 | "The universal variable solves Lambert's problem too" | CONFIRMED | p.490 Eqs. (7-59), (7-60) and y = r0 + r + A(ψc3 − 1)/√c2; p.491 t − t0 = (χ³c3 + A√y)/√μ, χ = √(y/c2). Screen A, y(z), √μ Δt(z) equal (checked) | none |
| 31 | "Plot that flight time against z" | CONFIRMED | p.492 Fig. 7-13: hyperbolic ψ < 0, elliptical ψ > 0, parabolic ψ = 0; p.493 Algorithm 58: if A > 0 and y < 0, readjust ψ_low; lesson: Δt(z) grows with z. Computed curve rises monotonically from y = 0 (z = −5.73) to z = 12 | none |
| 32 | "Time for a quick check. Your flight time is very short" | OK-uncited | question | none |
| 33 | "On the left. A short flight needs a hyperbola" (key) | CONFIRMED | p.492 Fig. 7-13 caption (negative ψ hyperbolic; in a short time "almost all hyperbolic"); computed parabolic time 27.8 min, 20 min lies left of z = 0 | none |
| 34 | "To find z, the book uses bisection" | CONFIRMED | p.489: bound ψ, pick a trial value halfway, readjust the bounds; p.493 Algorithm 58: Δt_n ≤ Δt → ψ_low ⇐ ψ_n, else ψ_up ⇐ ψ_n | none |
| 35 | "Let's run it, for forty five minutes. Each step halves the bracket" | OK-uncited | computed: 29 evaluations on [−4, 12], |Δt_n − Δt| < 10⁻⁶ s (Algorithm 58 stop value), z = 3.3685 → 3.37 > 0 | none |
| 36 | "Why not Newton's method? It works on most problems" | CONFIRMED | p.491: Newtonian iteration "works fine on most problems but fails to converge on many difficult (hyperbolic) orbits"; bisection "works well on all orbit types and is only about 5% slower" | none (optional: "works on all orbit types", the book's scope) |
| 37 | "With z found, three coefficients follow" | CONFIRMED | p.491 f = 1 − y/r0, ġ = 1 − y/r, g = A√(y/μ), r = f r0 + g v0; p.493 Algorithm 58. v1, v2 not given: matches the lesson | none |
| 38 | "Then test the answer. Propagate v one with your Kepler solver" | CONFIRMED | lesson: the grader propagates v1 and checks that r2 is reached (public lesson text); computed miss 0.96 mm < 1 cm | none |
| 39 | "The bisection on z gives you the orbit. Propagation proves it" (key) | CONFIRMED | as #34–#38 | none |
| 40 | "Now repeat this many times. Pick a departure time and a flight time" | CONFIRMED | p.954: new departure/arrival date → new trajectory; lesson notebook: departure time × time of flight, total Δv = departure + arrival burn ("porkchop-style") | none (optional: "a porkchop-style grid", since Vallado's plots show c3 and v∞, not a Δv sum) |
| 41 | "Let's compute one cell. The chaser circles at seven thousand kilometers" | OK-uncited | computed Δv1 1.504, Δv2 1.562, cell 3.066 → 1.50 / 1.56 / 3.07, "about 3.1" | none (optional: "at a radius of seven thousand kilometers"; 7000 km is a radius, the notebook uses altitudes) |
| 42 | "For a trip that escapes the Earth, planners plot C three instead" | CONFIRMED | p.27 c3 = v∞², v∞² = −μ/a, Eq. (1-21) ξ = −μ/2a → c3 = 2ξ; p.950 c3 = 2ξ = v∞²; p.954–956 porkchop of departure c3, 2018 Type I c3 7.7; √7.7 = 2.77 → 2.8 computed | none (optional: "departure v infinity": p.956 gives an arrival v∞ "near 3 km/s" for the same window; add p.950 to the cite) |
| 43 | "Your notebook fills a whole grid, for a transfer between two low orbits" | CONFIRMED | lesson "See it": 400 km → 800 km grid, "where do you expect the cheap valleys" (question only, no answer) | none |
| 44 | "Each cell is one Lambert solution" (key) | CONFIRMED | p.954–956: the porkchop plot "quickly identifies favorable transfers"; lesson: each cell is one Lambert solution | none |
| 45 | "Here are the five ideas. C and S let one variable cover every orbit type" (recap, key) | CONFIRMED | repeats #13, #17, #29, #34, #40; thumbnails computed from the same data | none |
| 46 | "Next, open the lesson notebook. Write the four functions" | OK-uncited | lesson: stumpff_C, stumpff_S, kepler_propagate, lambert; `gnclab check m08.L2`; D2, D3 exist | none |

## Counts (46 blocks)

- CONFIRMED: 28 (2, 4, 8, 9, 10, 13, 14, 15, 17, 20, 21, 22, 26, 27, 29, 30, 31, 33, 34, 36, 37, 38, 39, 40, 42, 43, 44, 45)
- WRONG: 2 (#3 "Lesson three then uses the same tool"; #25 "Among all these ellipses" equates the drawn ellipse with the smallest a with the minimum-energy transfer)
- UNSUPPORTED: 3 (#1 "The best short way trip left the Earth"; #7 hyperbola presented as new after Module 3; #28 "One case has no answer")
- OK-uncited: 13 (5, 6, 11, 12, 16, 18, 19, 23, 24, 32, 35, 41, 46)

Total 28 + 2 + 3 + 13 = 46.

## On-screen formulas and numbers

All correct: C3 ≈ 7.7 km²/s² (2018); r1, r2, Δt ⇒ which orbit; Δv = I_sp g0 ln(m0/m_f), 2v sin(Δi/2); E / B / H; α = 1/a = 2/r0 − v0²/μ and its three signs; C(z), S(z) (Eq. 2-49), "z < 0: cosh and sinh", z = αχ²; C(0) = 1/2, S(0) = 1/6; 0.500044 / 0.500000000000; rel. error < 10⁻¹² (lesson); universal Kepler equation; χ0 = √μ α Δt; χ0…χ3 = 4529.031, 5120.881, 5104.458, 5104.446; χ in √m; r = f r0 + g v0, f, g formulas, v = ḟ r0 + ġ v0; f = −0.51, g = 1 419 s; Δt = 0: f = 1, g = 0; f ġ − ḟ g = 1, 1.000000000; given r1, r2, Δt / find v1, v2; 20 min hyperbola, 30–120 min ellipses; Δθ = 110° / 250°; cos Δθ rule; Δθ = 180°, A = 0; A, y(z), √μ Δt(z); flight-time curve over z (y = 0 start, parabola line at z = 0); 20 min: z < 0; 29 halvings, z = 3.37 > 0; "about 5 % slower"; f = 1 − y/r1, g = A√(y/μ), ġ = 1 − y/r2, r2 = f r1 + g v1; miss < 1 cm; Δv1 ≈ 1.50, Δv2 ≈ 1.56, cell 3.07 km/s; C3 = v∞² = 2ε, v∞ ≈ 2.8 km/s. Only issues: the caption "best short-way trip" (#1) and the narration of #25 against the drawn family.

## Examiner rule (drills m08.lambert-geometry, m08.departure; derivations D2, D3)

No spoiler found. Not shown or spoken: the Taylor series of C(z) or any of its terms (D3; the reference value uses the closed form at 50 digits); a_min, the chord, the semiperimeter or any minimum-energy number (D2, drill g_amin; only "smallest a: minimum-energy transfer, its size: derivation D2"); v1, v2 from f and g (only r2 = f r1 + g v1, as printed in the lesson); the injection Δv from C3 (drill m08.departure; only C3 = v∞², which the lesson states); no transfer-angle exercise numbers (the 110°/250° example uses the lecture's own geometry and the rule stated in the lesson's Read section); the porkchop ridge and the cheap valleys (question only). The 10⁻¹² check and "the grader propagates v1" are stated in the lesson itself. Note: #29 also answers the lesson's "Check yourself" question 1, at the level of the Read section (t_m selects, Δt(z) grows); that question is not a drill item.

## Layout and frame review (one frame at the end of each block, contact sheets; zoomed crops where needed)

- 0:00–0:27 (#1–#2): the red Mars-orbit circle runs through the "Earth" label (between "r" and "t"). Move the label inside the Earth orbit (left of the dot) or outside the Mars circle.
- 6:14–6:41 (#34–#35): the "45 min" label touches the y-axis tick at 50 and sits right of the "50" tick label; it reads as "50 -45 min". Put the label at the right end of the dashed 45-min line.
- 4:46–5:12 (#26–#27): the short-way/long-way panels are small (Earth radius 0.16, direction marks about 0.45 units, r1/r2 unlabelled) and the right third of the frame is empty. Scale the panels up (about ×1.4) and label r1, r2.
- 1:41–2:46 (#9–#13) and recap thumbnail 1 (8:17): both Stumpff curves lie on the z axis for z > about 25 (values below 0.06 at vmax 1.6; C = 0 at z = 4π²). Minor: end the plot at z = 30, or accept.
- 3:17–4:05 (#17–#21): the v0 arrow is short (0.9 units) and lies along the grey orbit arc at r0. Minor.
- 4:25–4:46 (#24–#25): the red 20-min hyperbola runs along the r2 arrow near its tip. Minor.
- 8:17–8:38 (#45): recap thumbnail 2, the f r0 arrow is tiny (about 0.25 units). Minor.
- 0:41–0:57 (#4): L1 thumbnail 3 shows the low-speed velocity arrow alone, without its triangle and Δv, so the picture does not show "cheaper where the speed is low". Optional.
- 7:33–7:46 (#41): the narration names the radii 7000 and 12000 km; nothing on screen labels the two circles. Optional.
- Silences: only the four intended question pauses (2.6 s at 2:18, 3.6 s at 3:44, 2.6 s at 4:22, 4.1 s at 6:04); no other gap above 1.1 s.
- No text below the size rules, nothing outside the frame, no overlaps beyond the items above.

## Listen check (faster-whisper small.en, full audio and cut clips)

- "Stumpff" is heard "stump" ("the stump functions", 1:44) in the full run and in the cut clip. The word is in LEXICON (ʃtˈʊmpf); if the learner also hears "stump", add a PHONON_RESPELL entry (for example "Shtoompf").
- "The sign of a single number" (1:33) is heard "sine" in the full run, "sign" in the cut clip: homophone risk in a lesson full of sines. Optional: "the plus or minus sign".
- Correct in all runs: chi ("kye"), Lambert's, Hohmann, logarithm, semi-major, hyperbolic, bisection, rendezvous, Newton's, f dot, g dot, C three, v infinity, D two, D three, porkchop ("pork chop"), "twenty eighteen", "four thousand five hundred", "seven thousand", "twelve thousand" (the four take warnings are number normalisation only).

## Claims table

Consistent in count with the lecture (39 rows for 33 cited blocks plus computed rows). Row 3 must change with #3 (lesson 3 uses f and g, not Lambert). Row 1 should say "require"/"needed" instead of a flown trip (#1). Row 5 should say that Module 3 covered the ellipse and the hyperbola (#7). Row 20 should cite pp. 472–473 for "smallest a" (#25). Row 23 is correct ("cannot determine a solution", "many answers"); the lecture's "no answer" does not match it (#28).

## Optional points

- #29: "one zero-revolution orbit" (Vallado p.469 Fig. 7-9 shows multi-revolution solutions).
- #36: "works on all orbit types" matches p.491 exactly.
- #40: "porkchop-style grid" (Vallado's porkchop plots show c3 and v∞, the lesson's grid shows a Δv sum).
- #41: "at a radius of seven thousand kilometers".
- #42: "departure v infinity" (p.956 also gives an arrival v∞ near 3 km/s for 2018); add p.950 to the cite.

## Changes 2026-12-15 (source audit, SRC-V07-05)

- D3 slide ("its terms: derivation D3"): on-screen citation "Vallado §2.2.4; lesson m08 L2"
  (was "…, p. 63 (Algorithm 1)"; the series is printed on p. 62, next to it).
- D2 slide ("its size: derivation D2"): on-screen citation "Vallado §7.6.1" (was
  "pp. 470, 472–473"; p. 473 prints the result).
- Reason: a slide that announces a learner derivation cites at section level only. The pages
  stay in the sources table (rows 10, 20). No narration or number changed.
