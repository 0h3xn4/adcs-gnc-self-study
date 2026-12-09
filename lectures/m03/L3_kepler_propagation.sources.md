# m03.L3 — Kepler's equation and propagation: claims table

Lecture source: `lectures/m03/L3_kepler_propagation.py` (five ideas, each ending in a
quick check or a prediction pause; recap as a picture montage; layout, helpers and
colours from the approved M01 lectures and the M02/M03 lectures).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and Applications*,
4th ed., Microcosm Press, 2013. Pages are printed page numbers. "Page image" means that
I read the passage or equation from a rendered image of the page, not from the text
layer. Page images read in this session: Vallado pp. 43, 44, 45, 46, 47, 48, 53, 54, 55,
57, 63, 64, 65, 74, 79, 81, 83, 84, 85, 714, 726. Text layer read: Vallado pp. 43–57,
63–66, 71–86, 95, 714, 725–726.

**Conventions (stated in the lecture and checked on the pages).** The lecture follows
the lesson and Vallado §2.2–2.3:

- M = n (t − t_p), n = √(μ/a³) (Vallado Eqs. 2-4 to 2-6, pp. 45–46; Vallado writes T for
  the lesson's t_p);
- perifocal position x = a(cos E − e), y = a√(1 − e²) sin E (Eq. 2-8, p. 47, written for
  r cos ν and r sin ν), r = a(1 − e cos E) (Eq. 2-11, p. 48); focus at the origin,
  periapsis on +x;
- Kepler's equation M = E − e sin E (Eqs. 2-4, 2-6);
- Newton on F(E) = E − e sin E − M with F′ = 1 − e cos E (lesson). Vallado writes
  f(E) = M − E + e sin E and f′(E) = −1 + e cos E (p. 65): the same root, opposite sign;
- hyperbola: a < 0, M = e sinh H − H (Eqs. 2-38, 2-39, p. 57), r = a(1 − e cosh H)
  (Eq. 2-33, p. 55);
- r = f r₀ + g v₀, v = ḟ r₀ + ġ v₀ (Eq. 2-58, p. 83), f ġ − ḟ g = 1 (Eq. 2-63, p. 84),
  f, g, ġ in Δν (Eq. 2-64, p. 84).

Units: km and s; μ = 398 600.4418 km³/s², R_E = 6378.137 km (as in the lesson and the
course content).

**Examiner rule.** The lecture does not show or say the half-angle relation between E
and ν (derivation D5; it names D5), the written-out Newton update for Kepler's equation
(derivation D6; the picture shows only the tangent construction, which is the general
Newton step of Vallado Eq. 2-51 and the lesson's F and F′), f in terms of a, r₀ and ΔE
(derivation D7; it says only that the E form needs no p and no ν), a safe start value
for Newton (the lesson's design task; it shows only that E₀ = M fails for e = 0.99 and
small M, which the lesson states itself), the sine/cosine conversions between the
anomalies (graded functions), Vallado's start values (Algorithm 2 and 4), or the
notebook's error plot against `solve_ivp`. It does not answer the lesson's
check-yourself questions. The scene code contains no Kepler solver and no propagator:
E comes from a bracketed root finder (scipy `brentq`) on the equation shown on screen,
and f and g from their cross-product definitions (Eqs. 2-59 to 2-62).

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | The (former) Soviet Union used the Molniya orbit for communications over its northern landmass; the orbit's apogee lies over Russia; Molniya 1-93: perigee 1794 km, apogee 38 567 km altitude, e = 0.692298. | Vallado §9.9.2, p. 714; §9.9.3, p. 725 (figure caption); Table 9-4, p. 726 | page images (pp. 714, 726); text (p. 725) |
| 2 | Recap of L2: six quantities define the state, as position and velocity or as an element set; in the two-body problem only the true anomaly changes. | Vallado §2.4, p. 95; §2.3.1, p. 80 | text (p. 95, p. 80) |
| 3 | The orbit shape does not give the time; Kepler's problem of relating angular position to time; his second law: equal areas in equal times (Eq. 2-2). | Vallado §2.2, p. 43, Eq. (2-2) | page image |
| 4 | Mean anomaly M grows at a constant rate, the mean motion n = √(μ/a³), which depends only on a; M = n(t − t_p) is zero at perigee. | Vallado §2.2, pp. 45–46, Eqs. (2-4), (2-5), (2-6) | page images |
| 5 | Plain words: M corresponds to uniform motion on a circle of radius a; it is not a physical element but related to time. | Vallado §2.2, p. 46 | page image |
| 6 | M and ν (and E) are equal at periapsis (0°) and at apoapsis (180°). | Vallado §2.2, p. 46 | page image; numeric (asserted) |
| 7 | Key: M grows evenly with time; ν does not. | Vallado §2.2, pp. 45–46, Eq. (2-6) | page images; numeric (12 equal-time points) |
| 8 | Auxiliary circle of radius a around the centre of the ellipse; the satellite projected perpendicular to the major axis onto it; seen from the centre, that point has the angle E (eccentric anomaly). | Vallado §2.2, p. 44, Fig. 2-2 | page image |
| 9 | x (along the major axis from the focus) and y follow from cos E and sin E; r = a(1 − e cos E). | Vallado §2.2, pp. 47–48, Eqs. (2-8), (2-11) | page images; numeric (asserted against r(ν)) |
| 10 | The area swept from periapsis, seen from Earth, is (ab/2)(E − e sin E); by the second law time is proportional to it; scaling to one revolution gives Kepler's equation. | Vallado §2.2, pp. 43–45, Eqs. (2-2), (2-4) | page images |
| 11 | Key: M = E − e sin E is Kepler's equation. | Vallado §2.2, pp. 45–46, Eqs. (2-4), (2-6) | page images |
| 12 | E → M needs no iteration; M → E is transcendental; there are no exact algebraic solutions, so it is solved by iteration. | Vallado §2.2.5, p. 63; §2.3, p. 79 | page images |
| 13 | ν, E and M always lie in the same half-plane (0°–180° or 180°–360°). ν follows from E by a half-angle formula (Eq. 2-13; D5, not shown). | Vallado §2.2, pp. 47–48 | page images |
| 14 | Quick check: for circular orbits the iteration is unnecessary because the anomalies are equal (e = 0 in Kepler's equation). | Vallado §2.3.1, p. 81 | page image; Eq. (2-6) with e = 0 |
| 15 | Key: Kepler's equation gives time from E; the way back needs iteration. | Vallado §2.2, p. 45, Eq. (2-4); §2.2.5, p. 63 | page images |
| 16 | Vallado recommends Newton's iteration because it converges fast (to about 10⁻⁸ in three or four steps for most applications). F(E) = E − e sin E − M (lesson; Vallado's f has the opposite sign). | Vallado §2.2.5, pp. 63, 65 | page images |
| 17 | Newton: Taylor series with second-order terms dropped, i.e. the tangent line to zero gives the next estimate (Eq. 2-51); the slope of F is 1 − e cos E. | Vallado §2.2.5, pp. 64–65, Eq. (2-51) | page images |
| 18 | At periapsis the slope 1 − e is 0.01 for e = 0.99 (lesson; numeric); initial estimates must be close enough so the linear assumption is not violated. | Vallado §2.2.5, p. 65; lesson L3 "Solving Kepler's equation" | page image; numeric |
| 19 | Newton assumes F is close to linear between guess and root; with E = M as the start, small M and e near 1 are the difficult region (Fig. 2-10). | Vallado §2.2.5, p. 65; p. 74, Fig. 2-10 (caption) | page images |
| 20 | Reduce M to one revolution (Vallado: input M within ±2π) and add the turns back at the end (the 2πk term of Eq. 2-7); stop when the change is below a tolerance (usually about 10⁻⁸). The step cap is the lesson's requirement. | Vallado §2.2.5, p. 65; §2.2, p. 46, Eq. (2-7); lesson L3 | page images |
| 21 | Key: Newton converges fast, but only from a start close enough to the root. | Vallado §2.2.5, pp. 63, 65; p. 74, Fig. 2-10 | page images |
| 22 | Hyperbola: positive energy, negative a; the hyperbolic anomaly H is used in place of E (an area measure, not an angle); Kepler's equation for the hyperbola M = e sinh H − H; r = a(1 − e cosh H). | Vallado §2.2.3, p. 53 (energy, a < 0), p. 54 (H), p. 55, Eq. (2-33), p. 57, Eqs. (2-38), (2-39) | page images |
| 23 | H is not an angle but a measure of area; the trajectory approaches its asymptotes and does not return, so M is not periodic and can be any real number. | Vallado §2.2.3, p. 54; p. 53, Fig. 2-4 and text; p. 57, Eq. (2-39) | page images |
| 24 | Newton for the hyperbolic case with its own start values (Algorithm 4, hybrid solutions); check that the first step does not overshoot (lesson). | Vallado §2.2.5, p. 71, Algorithm 4; pp. 74–77 | text (pp. 71, 74–77); page image (p. 74) |
| 25 | Key: same recipe for hyperbolas with hyperbolic functions; H measures an area. | Vallado §2.2.3, pp. 54, 57, Eq. (2-38) | page images |
| 26 | Kepler's problem (propagation): the future location from the last known position and velocity; its solution is the basis of virtually all planning and operational simulations. | Vallado §2.3, p. 79 | page image |
| 27 | The motion stays in one plane (h constant, lesson 1); r = f r₀ + g v₀ and v = ḟ r₀ + ġ v₀, a linear combination of the initial vectors with scalar f and g ("f and g functions"). | Vallado §2.3.1, pp. 82–83, Eq. (2-58) | page image (p. 83); numeric (asserted) |
| 28 | Closed forms in Δν: f = 1 − (r/p)(1 − cos Δν), g = r r₀ sin Δν / √(μp), ġ = 1 − (r₀/p)(1 − cos Δν). | Vallado §2.3.1, p. 84, Eq. (2-64) | page image; numeric (asserted against the cross-product definitions) |
| 29 | Constant angular momentum forces f ġ − ḟ g = 1; it fixes ḟ (lesson) and checks accuracy. | Vallado §2.3.1, pp. 83–84, Eq. (2-63) | page images; numeric (asserted, live readout) |
| 30 | "Your propagator" (the lesson's propagate_kepler) has four steps: state → a, e, anomaly; M = M₀ + n Δt; solve Kepler's equation; f and g → new state. Compare Algorithm 7 (KeplerCOE goes through the full element set and has no f and g); f and g in E from Eq. (2-65). | Vallado §2.3.1: compare Algorithm 7, p. 81; Eq. (2-65), p. 85 | page images |
| 31 | In terms of E the f and g functions contain no p and no ν (only a, r₀, r, ΔE, Δt); f in E is derivation D7 (not shown). Only a, e and the anomaly are needed (lesson). | Vallado §2.3.1, p. 85, Eq. (2-65); lesson L3 | page image |
| 32 | Key: r = f r₀ + g v₀; check f ġ − ḟ g = 1 and the round trip. | Vallado §2.3.1, pp. 83–84, Eqs. (2-58), (2-63) | page images; numeric |
| 33 | Recap (key): M is an even clock; Kepler's equation links it to E, and E gives the position. | Vallado §2.2, pp. 45–48, Eqs. (2-4) to (2-6), (2-8), (2-11) | as rows 4, 9, 11 |
| 34 | Recap (key): Newton from a safe start; hyperbolas with hyperbolic functions. | Vallado §2.2.5, pp. 63–65, 74; §2.2.3, p. 57, Eq. (2-38) | as rows 16–25 |
| 35 | Recap (key): f and g carry r₀, v₀ forward, with a built-in check. | Vallado §2.3.1, pp. 83–84, Eqs. (2-58), (2-63) | as rows 27, 29 |

## Computed on screen (no citation needed)

- Molniya 1-93 from Table 9-4: a = 26 559 km, e = 0.692 ("0.69"), period 2π√(a³/μ) =
  717.9 min = 12.0 h (agrees with the table's 2.005829 rev/day; asserted).
- Far half of the orbit (E from 90° to 270°): M from 50.3° to 309.7°, (309.7 − 50.3)/360
  = 0.72 of the period = 8.6 h of 12.0 h; equal to 1/2 + e/π (asserted). e = 39.7° in
  degrees.
- Twelve points equally spaced in time: largest true-anomaly step > 90° (at perigee),
  smallest < 10° (at apogee) (asserted).
- A quarter period after perigee (3.0 h): M = 90°, E = 123°, ν = 154° (asserted).
- Newton from E₀ = M for e = 0.692, M = 50.3°: 50.3°, 105.0°, 91.1°, 90.01°, 90.0000°;
  five steps to |ΔE| < 10⁻⁸; root E = 90° (asserted).
- Trap, e = 0.99, M = 0.05 rad: slope at perigee 1 − e = 0.01 (at E₀ = 0.05 rad: 0.011);
  first step lands at 255°; root 37°; ten steps to |ΔE| < 10⁻⁸ (asserted).
- 750° = 2 · 360° + 30° (asserted with the root finder: E(750°) = 4π + E(30°)).
- Hyperbola e = 2: M = 10 → H = 2.5, M = 20 → H = 3.1 (asserted); asymptote limit
  ν < 120° for the sketch (Eq. 2-29).
- f and g on the Molniya orbit, six hours from a start before apogee: f, g (in hours) and
  f ġ − ḟ g = 1.000000 live (asserted at 25 times); the analytic states agree with a
  DOP853 integration to < 1 m (asserted).
- Round trip with f and g, six hours out and back: |Δr| ≈ 7 · 10⁻⁹ m (an independent
  Eq. 2-65 route gives 1.5 · 10⁻⁸ m: float-noise level). Shown as "< 10⁻⁶ m", a bound
  that any correct code meets (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L2 recap `(r, v) ⇔ (a, e, i, Ω, ω, ν)`, "a, e, i, Ω, ω: fixed", "ν: moves" | Vallado p. 95; p. 80 |
| `r(ν) ✓`, `ν(t) ?`, "equal areas in equal times" | Vallado p. 43, Eq. (2-2) |
| `M = n (t − t_p)`, `n = √(μ/a³)` | Vallado pp. 45–46, Eqs. (2-4) to (2-6) (T → t_p) |
| `M = ν = 0°, 180°` | Vallado p. 46 |
| helper circle radius a, `E` at the centre, projection perpendicular to the major axis | Vallado p. 44, Fig. 2-2 |
| `x = a(cos E − e)`, `y = a√(1−e²) sin E`, `r = a(1 − e cos E)` | Vallado p. 47, Eq. (2-8); p. 48, Eq. (2-11) |
| `area = (ab/2)(E − e sin E)` | Vallado p. 45 (A₁) |
| `M = E − e sin E`, `E − M = e sin E` | Vallado p. 45, Eq. (2-4); p. 46, Eq. (2-6) |
| `E → M: evaluate`, `M → E: iterate` | Vallado p. 63 |
| "ν, E, M: same half of the orbit" | Vallado p. 47 |
| `e = 0: M = E` | Vallado p. 81; Eq. (2-6) |
| `F(E) = E − e sin E − M`, `F′(E) = 1 − e cos E` | lesson; Vallado p. 65 (opposite sign) |
| tangent construction, `E₀`, `E₁` | Vallado pp. 64–65, Eq. (2-51) (general Newton step) |
| `F′(0) = 1 − e = 0.01` | lesson; computed |
| "hard region: small M, e near 1" | Vallado p. 74, Fig. 2-10 caption |
| guards "M into one turn", "stop: small step", "cap the steps"; "solve at 30°, then add two turns to E" | Vallado p. 65; p. 46, Eq. (2-7); lesson |
| `a < 0`, `M = e sinh H − H`, `r = a(1 − e cosh H)` | Vallado p. 53; p. 57, Eq. (2-38); p. 55, Eq. (2-33) |
| "H: an area, not an angle", "M: any real number" | Vallado p. 54; p. 53; p. 57, Eq. (2-39) |
| plot M(H) = 2 sinh H − H | Eq. (2-38) with e = 2; computed |
| `r = f r₀ + g v₀`, `v = ḟ r₀ + ġ v₀` | Vallado p. 83, Eq. (2-58) |
| `f = 1 − (r/p)(1 − cos Δν)`, `g = r r₀ sin Δν/√(μp)`, `ġ = 1 − (r₀/p)(1 − cos Δν)` | Vallado p. 84, Eq. (2-64) |
| `f ġ − ḟ g = 1` | Vallado p. 84, Eq. (2-63) |
| four propagator steps, `M = M₀ + n Δt` | lesson; compare Vallado p. 81, Algorithm 7, and p. 85, Eq. (2-65) |
| "f in terms of E: derivation D7" | Vallado p. 85, Eq. (2-65) (not shown) |

## Lesson text versus book

Checked `lessons/m03/L3_kepler_propagation.md` against the pages above. The formulas
agree. Remarks, no disagreement in substance:

- The lesson calls f and g "Lagrange coefficients" (citing Eq. 2-58); Vallado calls them
  the "f and g functions" (pp. 80–85). The lecture uses Vallado's name.
- The lesson writes F(E) = E − e sin E − M; Vallado writes f(E) = M − E + e sin E with
  f′(E) = −1 + e cos E (p. 65). Same root and the same Newton step.
- The lesson writes t_p for the time of periapsis passage; Vallado writes T (Eqs. 2-4, 2-6).
- The lesson says "reduce M to one revolution"; Vallado asks for M within ±2π (p. 65).
- The lesson cites "Vallado §2.2, pp. 43–46" for the anomalies; the text-layer section map
  labels pp. 45–46 as §1.4.2, but the printed pages are in §2.2 (checked on the images).

## Left out (no source read, or a spoiler)

- Universal variables (Vallado §2.2.4, §2.3.1): optional in the lesson; not in the lecture.
- Parabolic orbits (Vallado §2.2.2): not in the lesson's goals.
- Vallado's start values (Algorithm 2, M ± e; Algorithm 4; Eq. 2-52 series start): they would
  answer the lesson's design task.
- The comparison with `solve_ivp` and its error growth near perigee: the notebook's
  prediction exercise.

## Narration changes for the voice (Phonon, Preston)

- Symbols read as words: "a" alone is avoided where it would sound like the article
  ("the semi-major axis" instead of "a times …"); the area formula and n = √(μ/a³) are on
  screen but not read symbol by symbol.
- "J2" is written unspaced (spoken "J two" by the framework).

Changes after the first fast check (Whisper or the signal checks found no clean take):

- "Vallado" was heard "valado", "volato", "balato": the narration now says "the book"
  (the citation on screen names Vallado). Respelling request for the framework.
- "only one hundredth" (heard "one hundred": a meaning change) → "just zero point zero one".
- "so a is negative" ("a" heard "it") → "so its semi-major axis is negative".
- "M of ten gives H of …" (garbled) → "an M of ten gives an H of …".
- "add the two turns back to E" ("E" heard "ear") → "… back to the eccentric anomaly".
- "Measure x along the long axis …, and y across it" ("y" heard "yi") → "Measure one
  coordinate along the long axis …, and one across it" (x and y stay on screen).
- "At perigee and at apogee, M and nu agree" (garbled) → "M and nu agree at perigee, and
  again at apogee."
- "out of three sixty" (Whisper inserted "hundred") → "out of three hundred sixty".
- "hyperbolas" (heard "hyperbolus") → "the hyperbola"; "millimetre" → "millimeter"
  (the recogniser's spelling).
- "guess" (style rule for prompts) → "estimate"; "You derive f yourself" (f dropped) →
  "The formula for f is yours to derive".
- Short hiccups (50–70 ms) at the start of three blocks: openings reworded ("Here is a
  quick look back …", "Newton's first step flies far off.", "Every propagator has …").
- Full render: two 80 ms hiccups on the isolated words "It" and "at" in "It crosses zero
  far away, at two hundred fifty five degrees" → "So the next estimate lands at two
  hundred fifty five degrees."

Recogniser ambiguities (not fixed): "nu" is written "new" by Whisper (homophone);
"apogee" spelled "apaji".

## Changes after the independent claim check (verification v1)

- Block "A hyperbola has positive energy …": "The helper angle becomes the hyperbolic
  anomaly, H" called H an angle (WRONG; p. 54: H is not an angular measure) → "In place
  of E, you use the hyperbolic anomaly, H." The screen never called H an angle.
- "In plain words, M trails E by e sine E" (true only for 0° < E < 180°) → "E and M
  differ by e sine E". The screen shows E − M = e sin E.
- Guards block: cite now adds §2.2, p. 46, Eq. (2-7) for adding the turns back (row 20).
- "Every propagator has four steps" → "Your propagator has four steps"; cite "compare
  Algorithm 7, p. 81; Eq. (2-65), p. 85" (row 30).
- Round trip on screen: "< 10⁻⁸ m" → "< 10⁻⁶ m" (the 10⁻⁸ level is rounding noise).
- Optional cites added: p. 48 to the half-angle block (row 13); p. 57, Eq. (2-39) to
  "M can be any real number" (row 23).
- Text size: no informative label is exempt from the size audit any more (Text ≥ 30,
  MathTex ≥ 44). The Newton axes are narrower to widen the right column; long labels
  are split into two lines or shortened. The only exemption left is the framework's
  course map (as in all other lectures).
- Overlaps fixed: the "y" label is off the ellipse; "E₁" sits below the axis, clear of
  F; the axis label "E" is clear of the guards; the ν arc lies between Earth and the
  orbit; "r₀" is clear of the satellite dot; the return arrow starts at p₁.
- Silences after key blocks (Kepler's equation, recap): the next block now starts in
  the key-tone padding, so these gaps are below 1.2 s.
- "… and again at apogee." was heard "apaji" (Whisper small.en, no prompt, beam and
  sampling) in all sixteen seeds tried; with "apogee" last before the pause the take is
  weak. → "M and nu agree at perigee, and at the apogee point too." (heard "apogee" in
  the framework's first take, with and without the names prompt).
- ν arc: radius 0.4, drawn over the Earth disc, so it clears the orbit at perigee.
