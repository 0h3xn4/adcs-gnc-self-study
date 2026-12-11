# Verification v1: m03.L3 "Kepler's equation and propagation"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m03/L3_kepler_propagation.py (60 `say` blocks incl. `key_after`; 35 cited, 25 uncited). Rendered video: lectures_v4/m03/L3.mp4 (606.3 s; all 60 narration texts in L3.json match the .py; the video is newer than the .py).
Claims table lectures/m03/L3_kepler_propagation.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 43, 44, 45, 46, 47, 48, 53, 54, 55, 57, 63, 64, 65, 71, 74, 79, 80, 81, 82, 83, 84, 85, 95, 714, 725, 726. Text layer: pp. 70, 72 (Fig. 2-9 caption).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m03L3/chk.py, fgt.py: own bisection Kepler solver, own Newton loop typed from Eq. 2-51 with the lesson's F and F', own ν(E) half-angle route, own f and g from Eq. 2-65 (E form, not the lecture's cross-product route), own DOP853 check): Molniya 1-93 a = 26 558.6 km, e = 0.69230, T = 717.91 min (table 2.005829 rev/day → 717.91 min) = 11.97 h; e = 39.67°, M(90°) = 50.33°, M(270°) = 309.67°, far half 0.7204 = 8.62 h; T/4: E = 123.2°, ν = 154.0°; twelve equal-time arcs 113.8° … 7.7°; Newton 50.334°, 105.045°, 91.139°, 90.0077°, 90.0000°, 5 steps; trap e = 0.99, M = 0.05 rad: slope 0.0112 at E₀, E₁ = 255.2°, root 37.0°, 10 steps; 750° → 30°; e = 2: H(10) = 2.535, H(20) = 3.144, ν limit 120°; f/g from 0.4 T for 6 h: f = 0.018, g = 3.248 h, f ġ − ḟ g = 1.000000, f r₀ + g v₀ = r to 1e-11 km, DOP853 agrees to 0.08 mm; round trip 6 h out and back: 1.5·10⁻⁸ m (lecture's own route: 7.3·10⁻⁹ m).
Conventions: the lecture uses the lesson's and Vallado's: M = n(t − t_p) (Vallado T), n = √(μ/a³), perifocal x = a(cos E − e), y = a√(1 − e²) sin E (Eq. 2-8 rearranged), r = a(1 − e cos E) (2-11), F(E) = E − e sin E − M (Vallado's f has the opposite sign, p.65: same root and step), hyperbola a < 0, M = e sinh H − H, r = a(1 − e cosh H), r = f r₀ + g v₀ (2-58), f ġ − ḟ g = 1 (2-63). Same as lessons/m03/L3_kepler_propagation.md. Lesson remark: the lesson says "reduce M to one revolution (Vallado §2.2.5)"; p.65 asks for M within ±2π and does not mention adding the turns back (see #36).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson three. The Soviet Union used Molniya orbits" | CONFIRMED | p.714: the former Soviet Union used the orbit for communications over its northern latitude landmass; p.725 Fig. 9-28 caption: apogee location over Russia; p.726 Table 9-4: Molniya 1-93 apogee 38 567 km, perigee 1794 km (altitudes), e = 0.692298. Screen tag, altitudes and "e = 0.69" correct | none |
| 2 | "Watch it move. It rushes through perigee" | OK-uncited | computed: far half (E 90°→270°) 72 % = 8.6 h of 12.0 h (11.97 h) | none |
| 3 | "So how do you predict where it is, at any time?" | OK-uncited | question | none |
| 4 | "This is Module three, lesson three. Frames and time come next" | OK-uncited | course map; m03.L4 = "Frames and time"; m04 content covers J2 (gnclab/content/m04.py); Circumscribe on module 04 | none |
| 5 | "Here is a quick look back at lesson two. Six numbers fix the state" | CONFIRMED | p.95: six quantities, state vector or element set; p.80: between positions the only variable to change (no perturbations) is ν "or associated parameters for the special orbits" | none (optional: the special-orbit caveat is dropped; acceptable in a recap) |
| 6 | "By the end, you can do three things" (key) | OK-uncited | goals; match the lesson objectives | none |
| 7 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 8 | "Lesson one gave you the shape, r as a function of nu" | CONFIRMED | p.43: Kepler's problem of relating angular position to time; from his second law equal areas in equal times; Eq. (2-2) | none |
| 9 | "Before I show them. Take twelve points" | OK-uncited | question | none |
| 10 | "Near apogee. Out there the satellite is slow" | OK-uncited | computed dots (arcs 113.8° at perigee, 7.7° at apogee); same picture as p.43 Fig. 2-1 | none (optional: cite p.43, Fig. 2-1 for "slow near apogee") |
| 11 | "So Kepler introduced an angle that does grow evenly" | CONFIRMED | p.45 Eqs. (2-4), (2-5): Kepler introduces the mean anomaly; mean motion; n is a function of a; p.46: E = M = ν = 0° at periapsis, Eq. (2-6). Screen M = n(t − t_p), n = √(μ/a³) correct (T → t_p) | none |
| 12 | "In plain words, M is a clock hand" | CONFIRMED | p.46: uniform angular motion on a circle of radius a; cannot be pictured as a physical element, related to time | none |
| 13 | "M and nu agree at perigee, and again at apogee" | CONFIRMED | p.46: all three equal at periapsis (0°) and at apoapsis (180°). Screen "M = ν = 0°, 180°" | none |
| 14 | "Time for a quick check. A quarter period after perigee" | OK-uncited | question | none |
| 15 | "Ninety degrees, just a quarter turn of the clock" | OK-uncited | computed: M = 90°, E = 123.2°, ν = 154.0° | none |
| 16 | "M grows evenly with time. Nu does not." (key) | CONFIRMED | pp.45–46 Eq. (2-6); p.43 | none |
| 17 | "To connect M and nu, draw a helper circle" | CONFIRMED | p.44 Fig. 2-2: auxiliary circle of radius a about the ellipse centre O, B projected perpendicular to the major axis to B′, E measured at O | none |
| 18 | "In terms of E, the position is simple" | CONFIRMED | p.47 Eq. (2-8): sin E = r sin ν/(a√(1−e²)), cos E = (ae + r cos ν)/a → x, y on screen; p.48 Eq. (2-11) r = a(1 − e cos E). x from the focus (Earth) | none |
| 19 | "Now the area. Seen from Earth, the region swept since perigee" | CONFIRMED | p.45: A₁ = (ab/2)(E − e sin E); substitute into (2-2), then (2-4). Screen area formula = A₁; sector drawn from the focus | none |
| 20 | "M equals E minus e sine E. That is Kepler's equation." (key) | CONFIRMED | p.45 Eq. (2-4), p.46 Eq. (2-6) | none |
| 21 | "In plain words, M trails E by e sine E" | UNSUPPORTED (true only for 0 < E < 180°) | Eq. (2-6): E − M = e sin E is negative for 180° < E < 360°, where M is ahead of E. Screen "E − M = e sin E" is correct; "zero at perigee and apogee" correct | "In plain words, E and M differ by e sine E. That gap is zero at perigee and at apogee, and largest in between." |
| 22 | "Let's check the Molniya number from the start" | OK-uncited | computed: e = 39.7°, M = 50.3°, 309.7°, (309.7 − 50.3)/360 = 0.72; "about two hundred sixty" = 259.3° | none |
| 23 | "Notice the direction. E to M is easy" | CONFIRMED | p.63: M → E transcendental, the inverse needs no iteration; p.79: no exact algebraic solutions | none |
| 24 | "Once you have E, nu follows from a half angle formula" | CONFIRMED | p.47: ν, E and M always in the same half-plane (0°–180° or 180°–360°); p.48 Eq. (2-13) half-angle form (not shown; D5 named only) | none (optional: add p.48 to the cite) |
| 25 | "Time for a quick check. For a circular orbit" | OK-uncited | question | none |
| 26 | "They are equal. With e equal to zero the correction vanishes" | CONFIRMED | p.81: iteration unnecessary with circular orbits because the two quantities are equal | none |
| 27 | "Kepler's equation turns E into time" (key) | CONFIRMED | p.45 Eq. (2-4); p.63 | none |
| 28 | "To get E from M, the book recommends Newton's method" | CONFIRMED | p.63: recommends Newton's iteration because it converges to about 10⁻⁸ in three or four steps for most applications; F(E) as in the lesson (p.65 f = −F) | none |
| 29 | "Newton uses the slope. The slope of F is one minus e cosine E" | CONFIRMED | p.64: uses the slope, Taylor series with second-order terms dropped; p.65 Eq. (2-51); f′ = −1 + e cos E → F′ = 1 − e cos E | none |
| 30 | "Let's run it from E equal to M. Fifty degrees" | OK-uncited | computed: 50.3°, 105.0°, 91.1°, 90.0077°, 90.0000°, five steps to |ΔE| < 10⁻⁸ | none |
| 31 | "Now make the ellipse very thin" | OK-uncited | parameters e = 0.99, M = 0.05 rad | none |
| 32 | "What does the first Newton step do?" | OK-uncited | question | none |
| 33 | "Newton's first step flies far off. At perigee the slope is one minus e" | CONFIRMED | p.65: initial estimates must be close enough not to violate the linear assumption. Computed: F′(0) = 0.01 (0.011 at E₀ = 0.05 rad), E₁ = 255°, root 37° | none |
| 34 | "Newton assumes that F is almost straight" | CONFIRMED | p.65 (linear assumption); p.74 Fig. 2-10 caption: with E = M, difficulty at low M and e near 1.0. Computed: ten steps | none |
| 35 | "So the start value matters. Look at where F curves up" | OK-uncited | instruction; same hint as the lesson ("where is it convex"); no start value given | none |
| 36 | "Two more guards. Reduce M to one revolution" | UNSUPPORTED (sentence 2 not on the cited page) | p.65: input M within ±2π; stop when the step is below the tolerance (Algorithm 2 UNTIL): CONFIRMED. "add the turns back at the end" is not on p.65; the 2πk term of Eq. (2-7), p.46, supports it. Step cap = lesson (said so) | Cite "Vallado §2.2.5, p. 65; §2.2, p. 46, Eq. (2-7)" (or attribute the add-back to the lesson in the narration) |
| 37 | "Time for a quick check. M is seven hundred fifty degrees" | OK-uncited | question | none |
| 38 | "Thirty degrees. Take off two full turns" | OK-uncited | computed: 750° = 2·360° + 30°; E(750°) = 4π + E(30°) | none |
| 39 | "Newton converges fast, but only from a start that is close enough" (key) | CONFIRMED | p.63; p.65; p.74 Fig. 2-10 | none |
| 40 | "A hyperbola has positive energy, so its semi-major axis is negative" | WRONG (sentence 2 contradicts the source and the next screen) | p.53: energy always positive → a always negative: CONFIRMED; p.55 Eq. (2-33), p.57 Eq. (2-38): CONFIRMED, screen formulas correct. But "The helper angle becomes the hyperbolic anomaly, H" calls H an angle; p.54: "Instead of an angular measure", H represents an area, and block 41 and its label say "not an angle" | "In place of E, you use the hyperbolic anomaly, H." |
| 41 | "H is not an angle. It measures an area." | CONFIRMED | p.54 and Fig. 2-4 caption (H a measure of area); p.54: trajectory approaches the asymptotes at infinite distance. "M can be any real number": derived from Eq. (2-39), p.57 (M − M₀ = n(t − t₀) for any t); lesson | none (optional: add p.57, Eq. (2-39) to the cite) |
| 42 | "Here is a question for you. M doubles." | OK-uncited | question | none |
| 43 | "No. For e equal to two, an M of ten gives an H of two point five" | OK-uncited | computed: H = 2.53 → 2.5, 3.14 → 3.1 | none |
| 44 | "Newton works here too, with its own start values" | CONFIRMED | p.71: Newton–Raphson for H, "very similar to the elliptical case except for the initial guess", Algorithm 4; p.74 Hybrid Solutions. Sentence 3 ("check that the first step does not overshoot") is the lesson's instruction, not on these pages | none |
| 45 | "Same recipe for the hyperbola, with hyperbolic functions" (key) | CONFIRMED | p.71; p.54; p.57 Eq. (2-38) | none |
| 46 | "Now the real job, called Kepler's problem" | CONFIRMED | p.79: find future location from last known position and velocity; "basis of virtually all planning and operational simulations" | none |
| 47 | "The orbit is flat, so every later position lies in the plane" | CONFIRMED | p.82: linear combination of initial position and velocity; p.83 Eq. (2-58), f multiplies as a magnitude (scalar); planarity: lesson 1 / lesson text | none |
| 48 | "With the change in true anomaly, delta nu, they have closed forms" | CONFIRMED | p.84 Eq. (2-64): f, g, ġ on screen verbatim | none |
| 49 | "Angular momentum is constant. That forces f times g dot" | CONFIRMED | p.84 Eq. (2-63) from h = (f ġ − ḟ g) h; p.83: constant h lets us check accuracy; "fixes ḟ" = lesson | none |
| 50 | "Let's run it on the Molniya orbit, for six hours" | OK-uncited | computed: final f = 0.02, g = 3.25 h (video at 519.9 s), identity 1.000000 throughout | none |
| 51 | "Every propagator has four steps" | UNSUPPORTED (general claim; step 4 not in the cited algorithm) | p.80: three broad ways to solve Kepler's problem; p.81 Algorithm 7 (KeplerCOE) uses RV2COE (full element set) and COE2RV, no f and g. The four steps are the lesson's propagate_kepler ("compare Vallado Algorithm 7") | "Your propagator has four steps. …"; cite "compare Vallado §2.3.1, p. 81, Algorithm 7; p. 85, Eq. (2-65)" |
| 52 | "You need only a, e and the anomaly, not the full element set" | CONFIRMED | p.85 Eq. (2-65): f, g, ḟ, ġ use a, r₀, r, ΔE, Δt only (no p, no ν); e enters through Kepler's equation (derived; lesson). D7 named, not shown | none |
| 53 | "Time for a quick check. Propagate forward by delta t, then back" | OK-uncited | question | none |
| 54 | "Exactly at the start. Let's run it with f and g" | UNSUPPORTED (screen bound depends on rounding) | narration "far below a millimeter": correct. Screen "|Δr| < 10⁻⁸ m": the lecture's route gives 7.3·10⁻⁹ m, an independent Eq. (2-65) round trip gives 1.5·10⁻⁸ m; at float-noise level the bound is implementation-dependent | Show "|Δr| < 10⁻⁶ m" (assert ROUND_ERR_M < 1e-6), which any correct code meets and still matches "far below a millimeter" |
| 55 | "r is f r zero plus g v zero. Check f g dot minus f dot g" (key) | CONFIRMED | p.83 Eq. (2-58); p.84 Eq. (2-63); round trip = lesson check | none |
| 56 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 57 | "M is a clock that grows evenly with time" (recap, key) | CONFIRMED | pp.45–48 Eqs. (2-4)–(2-6), (2-8), (2-11) | none |
| 58 | "Newton finds E fast, from a safe start" (recap, key) | CONFIRMED | pp.63, 65, 74; p.71; p.57 Eq. (2-38) | none |
| 59 | "And f and g carry r zero and v zero forward" (recap, key) | CONFIRMED | p.83 Eq. (2-58); p.84 Eq. (2-63) | none |
| 60 | "Next, open the lesson notebook. Build your solver" | OK-uncited | instruction; D5–D7 belong to m03.L3; `gnclab check m03.L3` matches the lesson | none |

## Counts (60 blocks)

- CONFIRMED: 32 (1, 5, 8, 11, 12, 13, 16, 17, 18, 19, 20, 23, 24, 26, 27, 28, 29, 33, 34, 39, 41, 44, 45, 46, 47, 48, 49, 52, 55, 57, 58, 59)
- WRONG: 1 (#40 "The helper angle becomes the hyperbolic anomaly")
- UNSUPPORTED: 4 (#21 "M trails E"; #36 add-back not on p.65; #51 "Every propagator" / Algorithm 7 has no f and g; #54 "< 10⁻⁸ m")
- OK-uncited: 23 (2, 3, 4, 6, 7, 9, 10, 14, 15, 22, 25, 30, 31, 32, 35, 37, 38, 42, 43, 50, 53, 56, 60)

Total 32 + 1 + 4 + 23 = 60.

## On-screen formulas and numbers

All formulas correct against the page images: M = n(t − t_p), n = √(μ/a³) (2-4)–(2-6); M = ν = 0°, 180° (p.46); x = a(cos E − e), y = a√(1−e²) sin E (2-8), r = a(1 − e cos E) (2-11); area = (ab/2)(E − e sin E) (p.45); M = E − e sin E, E − M = e sin E; F(E), F′(E) (lesson, p.65 opposite sign); a < 0, M = e sinh H − H, r = a(1 − e cosh H) (pp.53, 55, 57); r = f r₀ + g v₀, v = ḟ r₀ + ġ v₀ (2-58); f, g, ġ in Δν (2-64); f ġ − ḟ g = 1 (2-63). All numbers recomputed and correct (list in the header). Only issue: the round-trip bound (#54).

## Examiner rule (drills m03.kepler-eq, m03.anomalies, m03.time-of-flight, m03.lagrange-fg; derivations D5, D6, D7; design task)

No spoiler found. Not shown or spoken: tan(E/2) in e and ν (D5, only "half angle formula"); the written Newton iterate in Ek, M, e (D6, only F, F′ and the tangent picture, as in the lesson's Read section; the numeric 50.3° → 105.0° is the lecture's own example, not a drill item); f = 1 − (a/r₀)(1 − cos ΔE) (D7, only "no p and no ν"); any safe start value (design task; Vallado's M ± e not shown); the ν↔E conversions; time of flight. The Δν forms of f and g (drill m03.lagrange-fg) and M = e sinh H − H (m03.kepler-eq) are on screen, but the lesson's Read section prints them too. Note: blocks 47/49 answer check-yourself question 2 at the level of the lesson text, so the code docstring's "does not answer the lesson's check-yourself questions" is not quite accurate.

## Frame review (one frame at the end of every block; full 1920×1080 for details)

- Text below the phone minimum (exempted with mark_small, so the audit did not report it): 215–234 s "E = 90°: M = 90° − 39.7° = 50.3°" (≈ 38 < 44); 279–316 s "F(E) = E − e sin E − M" (≈ 38.5); 306–316 s "the exact step: derivation D6" (≈ 22 < 30); 343–356 s "hard: small M, e near 1" (≈ 27); 357–380 s design-task text (≈ 26); 368–380 s three guards (≈ 24); 390–401 s "solve at 30°, then add two turns to E" (≈ 24); 420–428 s "H measures an area…", "M: any real number" (≈ 26). Shorten the texts or give them more width.
- 170–186 s: the "y" axis label sits on the ellipse line beside the arrow tip.
- 291–316 s: the red F curve runs through the "E₁" label.
- 368–380 s: the axis label "E" touches "1 · reduce M to one turn"; row 2 starts at the axis end.
- 142–153 s: the yellow ν arc (radius 0.85 around the focus) crosses the orbit and the dashed circle near perigee.
- 465–520 s: the "r₀" label touches the satellite dot.
- 556–571 s: the green return arrow starts outside the ellipse below p₁, not at p₁; the forward arrow head touches the p₁ dot.
- Silences > 1.2 s that are not think pauses: 205.0 s (1.3 s), 582.2 s (1.5 s), 590.3 s (1.4 s); 24.7 s (1.2 s, borderline).
- Visuals match the narration elsewhere (live f, g readout reaches f = 0.02, g = 3.25 h at 519.9 s; recap thumbnails match their captions).

## Claims table

Consistent in count (35 rows = 35 cited blocks). Row 20 needs Eq. (2-7), p.46 (or the lesson) for the add-back (#36). Row 30 must say "compare Algorithm 7" and add Eq. (2-65) for f and g (#51). Row 22 should drop "the helper angle becomes" with #40. The "Computed on screen" round-trip line changes with #54.

## Optional points

- #5: p.80 says ν "or associated parameters for the special orbits".
- #10: cite p.43, Fig. 2-1 for "slow near apogee".
- #24: add p.48 (half-angle Eq. 2-13 exists, not shown).
- #41: add p.57, Eq. (2-39) for "M can be any real number".
- #44: "check that the first step does not overshoot" is the lesson's advice, not Vallado's.
