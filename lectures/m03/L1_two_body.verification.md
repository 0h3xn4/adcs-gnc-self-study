# Verification v1: m03.L1 "The two-body problem"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m03/L1_two_body.py (44 `say` blocks incl. `key_after`; 29 cited, 15 uncited). Rendered video lectures_v4/m03/L1.mp4 (512.1 s, title card "about 9 minutes" correct); its narration text and its 29 citations match the .py exactly.
Claims table lectures/m03/L1_two_body.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 13, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 97, 98, 520, 525, 526, 529, 660, 724, 726; M&C p. 79.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m03L1/chk.py, own code in km and km/s, μ = 398600.4418 km³/s², R_E = 6378.137 km: Table 9-4 a and e of the ISS and Molniya 1-93, ISS period from a and from 1440/n; μ/r² at the surface and at 400 km and their ratio; for r0 = 7000 km, v0 = 9.4 km/s ⊥ r: h, v²/2, μ/r, ε, a, e vector, p two ways, r_a, v_a by Eq. 1-17 and by energy, T; v_c, v_esc; 2^1.5; the conic family at v_c, 9.4, v_esc, 11.5 km/s (ε, e, a), the live readout at v_esc in SI (ε prints "+0.0", no "−0.0"); δε → δa → δT chain for 1 and 2 parts per million and the lateness after 1000 orbits; equal areas of 8 equal-time slices by my own Kepler-equation solver, not the lecture's integrator).
Conventions: the lecture uses the lesson's symbols throughout (Vallado's ξ → ε, script P → T, otherwise Vallado's equations): r̈ = −μ r/r³ (Eq. 1-14), h = r × v (1-15), ε = v²/2 − μ/r (1-20, c = 0), ε = −μ/(2a) (1-21), e = (v × h)/μ − r/r (p. 97), r = p/(1 + e cos ν), p = h²/μ (1-24, 1-19), T = 2π√(a³/μ) (1-26). Same as lessons/m03/L1_two_body.md; no lesson-versus-book disagreement found.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module three. Here are two real orbits from a table" | CONFIRMED | p.726 Table 9-4: ISS (ZARYA) apogee/perigee alt 406/392 km, e = 0.001033; MOLNIYA 1-93 38567/1794 km, e = 0.692298; p.724 introduces the table. "almost perfect circle, about four hundred", "below two thousand … almost thirty nine thousand" match. Screen labels "392–406 km, e = 0.001", "1794–38 567 km, e = 0.69" correct; e recomputed from the radii agrees with the table to 1e-6; orbits drawn from the real a, e | none |
| 2 | "Very different shapes, yet one equation describes both" | UNSUPPORTED (sentence 2 drops "often") | p.20: two-body techniques "often serve as the starting point for more complex study"; the lecture says it is "the starting point". p.23 Eq. (1-14); p.23: perturbations significantly change the orbit; p.724: the ISS executes numerous station-keeping maneuvers to maintain its orbit: CONFIRMED | "It is the two body problem, often the starting point for more complex study." |
| 3 | "This is Module three, lesson one. Next come orbital elements" | OK-uncited | course map; m03 L2–L4 = orbital elements, Kepler's equation and propagation, frames and time; m04 = "Orbital mechanics II: perturbations and propagation" (gnclab/content) | none |
| 4 | "A quick look back at the last lesson. Runge Kutta four gives every stage" | UNSUPPORTED (sentence 3 true only for a small step) | p.529 Eq. (8-6): each stage has its own time and state: CONFIRMED. p.529: fourth-order global error, so the error drops about 16-fold per halving only once the step is small; the approved M02 L4 says "once the step is small" (its verification #16/#29). The thumbnail "Δt/2: error ÷ 16" carries the same claim. M&C p.79 Eq. (3.58) (torque-free: H constant) supports the health-check recap as in M02 L4 | "Halve a small step, and the error drops about sixteen fold." (thumbnail optional: "small Δt: Δt/2 → error ÷ 16") |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals; match the lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Picture two point masses, the Earth and your satellite" | CONFIRMED | p.21 Eq. (1-12): Earth's gravity on the satellite along r; p.22: vector from the Earth to the satellite, relative acceleration; p.23 assumption 3 (spherically symmetric bodies treated as point masses), Eqs. (1-13), (1-14) "relative form". Screen r̈ = −μ r/r³ = Eq. (1-14) | none |
| 8 | "Mu is G times the sum of the two masses" | CONFIRMED | p.23 Eq. (1-13) G(m⊕ + m_sat); satellite mass much smaller → replace Gm⊕ with μ; p.31 Eq. (1-28) μ = G(m1 + m2), "the gravitational parameter"; p.31 Example 1-1 3.986 004 418 × 10⁵ km³/s² = 3.986004418 × 10¹⁴ m³/s² | none |
| 9 | "In plain words, the acceleration always points at the Earth's center" (plain) | CONFIRMED | Eq. (1-14): direction −r/r, magnitude μ/r². Arrow lengths ∝ 1/d² (1.05, 0.47, 0.23) correct; screen |r̈| = μ/r² | none |
| 10 | "Before I show it. The station flies four hundred kilometers up" | OK-uncited | question | none |
| 11 | "Let's compute it. At the surface, mu over r squared gives nine point eight" | CONFIRMED | constants p.31; computed 9.798 → 9.8, 8.676 → 8.7 m/s², ratio 0.886 → "≈ 89 %", "almost ninety percent" | none |
| 12 | "Gravity in orbit is not weak at all" (key) | CONFIRMED | Eq. (1-14), p.23; the 89 % just computed | none |
| 13 | "For a computer, write it as six first order equations" | CONFIRMED | p.526: six first-order equations, X = [r; v], Ẋ = [v; −μr/r³ + a_p] (screen = a_p = 0); p.525 Eq. (8-3): perturbing accelerations added to the two-body equation; p.526: Eq. (8-3) "has come to be known as Cowell's formulation" ("this" = adding the perturbations: correct). Screen "Module 4: −μ r/r³ + a_pert", "Cowell's formulation" correct | none |
| 14 | "Here is our example orbit. It starts seven thousand kilometers" | CONFIRMED | p.24 Eq. (1-15); computed h = 7000 × 9.4 = 65 800 km²/s. Orbit drawn to scale from the computed a, e | none |
| 15 | "Gravity pulls along r, so it cannot change h" | CONFIRMED | pp.23–24: r × r = 0, h constant (1-15), h perpendicular to r and v, motion confined to the orbital plane | none |
| 16 | "There is more. h also sets how fast the line to the satellite sweeps" | CONFIRMED | p.30: dt = (2/h) dA "proves Kepler's second law" because h is constant. 8 equal-time slices have equal areas (own Kepler solver: spread 1e-7, sum = πab) | none |
| 17 | "Time for a quick check. Where does the satellite move fastest?" | OK-uncited | question | none |
| 18 | "At periapsis, the closest point. There, h is just r times v" | CONFIRMED | p.19 Fig. 1-9: periapsis closest, apoapsis farthest; p.24 Eqs. (1-16), (1-17): at the apsides h = r_a v_a = r_p v_p, so the smaller r has the larger v. Computed v_a = h/r_a = 65 800/24 231 = 2.72 → 2.7 km/s (equal to the energy value) | none |
| 19 | "h is constant. So the orbit is flat, and the satellite is fastest where it is closest" (key) | UNSUPPORTED (general claim from the apsides only) | Eq. (1-17) compares only periapsis and apoapsis; h = r v cos φ_fpa (Eq. 1-16) alone does not give the maximum over the whole orbit (that follows from the energy, Eq. 1-20, which comes only in chapter 3). "Flat": p.24 CONFIRMED | "h is constant. So the orbit is flat, and the satellite is faster at periapsis than at apoapsis." (or keep the sentence and add "Vallado §1.3.3, p. 26, Eq. (1-20)" with a word on energy) |
| 20 | "Next, energy. As the satellite climbs, gravity takes speed away" | CONFIRMED | p.26: d/dt(v²/2) + d/dt(−μ/r) = 0, energy integral Eq. (1-20) with c = 0 (p.26), sum of kinetic and potential energy. Live bars from the integrated orbit consistent with constant ε | none |
| 21 | "Let's compute it for our example. Nine point four squared over two" | OK-uncited | computed: 44.18, 56.94, ε = −12.76 → spoken 44, 57, −13; screen 44.2, 56.9, −12.8 (see optional point on the screen arithmetic) | none |
| 22 | "Here is the surprise. The energy depends on the semi-major axis alone" | CONFIRMED | p.27 Eq. (1-21) ξ = −μ/(2a) ("for orbits other than parabolic", see optional points); p.27: the equations are combined into the vis-viva equation (1-22), not shown. Computed a = 15 615.6 → "15 616 km", "about fifteen thousand six hundred". Line from the ellipse centre to periapsis labelled a: correct | none |
| 23 | "Two special speeds follow. On a circle, v is the square root of mu over r" | CONFIRMED | p.33 Eqs. (1-33), (1-34) (§1.3.6 starts p.32); computed 7.546 → 7.55, 10.672 → 10.67 km/s; 9.4 between them | none |
| 24 | "And the period. Kepler's third law says T is two pi" | CONFIRMED | p.30 Eq. (1-26); depends on a only (same equation). Computed T = 323.7 → 324 min; ISS a = 6777.1 km → 92.54 min; Table 9-4 n = 15.560843 rev/day → 1440/n = 92.54 min ("fifteen and a half", "the same") | none |
| 25 | "Time for a quick check. You double the semi-major axis" | OK-uncited | question | none |
| 26 | "About two point eight times. The cube grows eight fold" | CONFIRMED | Eq. (1-26); computed 2^1.5 = √8 = 2.83 | none |
| 27 | "Energy and period depend on the semi-major axis alone" (key) | CONFIRMED | Eqs. (1-21), (1-26) (ellipse context; see optional points) | none |
| 28 | "The third constant is a vector. Take v cross h over mu" | CONFIRMED | p.97: e = (v × h)/μ − r/r (= B/μ of Eq. 1-23); p.28: B is a vector constant of integration and lies in the orbital plane; p.98: "always points to periapsis". Computed e vector (0.5517, 0, 0) at the periapsis start point; proof of constancy left to the learner | none |
| 29 | "Its length is the eccentricity, e" | CONFIRMED | p.97: eccentricity = magnitude of the vector; p.98: zero for circles. Computed e = 0.5517 → 0.55 | none |
| 30 | "Now dot e with r, and call the angle between them the true anomaly" | CONFIRMED | p.28: dot multiply Eq. (1-23) by r, angle = true anomaly; p.29 Eq. (1-24); p.25 Eq. (1-19) p = h²/μ. Computed p = 10 862 km = a(1 − e²) | none |
| 31 | "In plain words, this is a conic section, with the Earth at one focus" (plain) | CONFIRMED | p.28 (polar form of a conic); p.13 (centre of attraction at one focus, the primary focus); p.19 Fig. 1-9 (periapsis ν = 0°, apoapsis ν = 180°); p.97 | none |
| 32 | "Before I show it. You speed up at seven thousand kilometers" | OK-uncited | question | none |
| 33 | "At escape speed. There the energy is exactly zero, e is one" | CONFIRMED | p.33: parabola ξ = 0, v_esc = v_parabola (1-34); p.20 Table 1-1: parabola e = 1, hyperbola e > 1, a < 0; Eq. (1-21) with a < 0 → ε > 0; p.26: positive energy, further motion possible. Readouts recomputed: v_esc ε = 0.0, e = 1.00; 11.5 km/s ε = 9.2, e = 1.32, a = −21 705 km (see layout finding at 387.6 s) | none |
| 34 | "One constant vector sets the shape and its direction. In Module four, J two makes the perigee move" (key) | UNSUPPORTED (true only away from the critical inclination) | p.98: e constant, direction to periapsis, magnitude = shape: CONFIRMED. p.660: J2 causes apsidal motion, but on the same page the rate ω̇ vanishes at the critical inclinations 63.4° and 116.6° (the Molniya orbit of the intro, i = 64.8°, is close to it). Screen "Module 4: J2 moves the perigee" has the same scope | "In Module four, J two makes the perigee move, at most inclinations." Label: "Module 4: J2 moves the perigee (most inclinations)" |
| 35 | "Now integrate the equation. Every integrator makes small errors" | UNSUPPORTED (sentences 2–3) | Cited p.529 gives the truncation error of RK4 only; the general statement is on p.520 (§8.2: numerical methods suffer from errors that build up with truncation and round-off), not cited. "In a plot of the orbit, they are hard to see" has no source and is not shown by a computation. Sentences 4–5: h, ε, e constant (pp.24, 26, 98): CONFIRMED; the error-budget reading is the lesson's | "Now integrate the equation. Every integrator makes errors, from truncation and round-off. But h, epsilon and e must stay constant. So their drift is your error budget." Cite add: "Vallado §8.2, p. 520" |
| 36 | "Why does energy matter so much? Say your energy is off by one part in a million" | OK-uncited | computed (from Eqs. 1-21, 1-26): δa/a = 1.0e-6, δT/T = 1.5e-6, δT = 0.0291 s → "0.029 s", "three hundredths of a second" | none |
| 37 | "The error adds up, orbit after orbit" | OK-uncited | computed: 1000 × 0.0291 s = 29.1 s → "29 s", "about half a minute"; constant δT per orbit → straight line. Late dot behind the reference dot in the direction of motion: correct | none |
| 38 | "Time for a quick check. Your energy is off by two parts in a million" | OK-uncited | question | none |
| 39 | "About one minute. Twice the error, twice the delay" | OK-uncited | computed: 58.3 s → "58 s", "about one minute" | none |
| 40 | "So when you report a propagation, state the integrator, the tolerances" (key) | OK-uncited | course rule (lesson "Integrate, then check the invariants") | none |
| 41 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 42 | "One equation, minus mu r over r cubed. h is constant" (key) | CONFIRMED | Eqs. (1-14), (1-15), (1-21), (1-26); thumbnails match | none |
| 43 | "The eccentricity vector points to periapsis and sets the shape" (key) | CONFIRMED | p.98; p.20 Table 1-1; drift sentence = #35 sentences 4–5 | none |
| 44 | "Next, open the lesson notebook. Integrate a low orbit for one day" | OK-uncited | lesson "See it — with your own code" (420 km LEO, one day, predict the energy-error curve first), D1, D2 and `gnclab check m03.L1` exist | none |

## Counts (44 blocks)

- CONFIRMED: 24 (1, 7, 8, 9, 11, 12, 13, 14, 15, 16, 18, 20, 22, 23, 24, 26, 27, 28, 29, 30, 31, 33, 42, 43)
- WRONG: 0
- UNSUPPORTED: 5 (#2 "the starting point" without "often"; #4 "about sixteen fold" without "small step"; #19 "fastest where it is closest" from the apsides relation; #34 J2 moves the perigee without the critical-inclination exception; #35 uncited general integrator claim and unsourced "hard to see")
- OK-uncited: 15 (3, 5, 6, 10, 17, 21, 25, 32, 36, 37, 38, 39, 40, 41, 44)

Total 24 + 0 + 5 + 15 = 44.

## On-screen formulas and numbers

All correct: r̈ = −μ r/r³ (Eq. 1-14); μ = G(m⊕ + m_sat) ≈ G m⊕; μ = 3.986004418 × 10¹⁴ m³/s²; |r̈| = μ/r²; 9.8 and 8.7 m/s², ≈ 89 %; x = [r; v], ẋ = [v; −μ r/r³]; −μ r/r³ + a_pert, Cowell's formulation; r0 = 7000 km, v0 = 9.4 km/s; h = r × v, h = 65 800 km²/s; dt = (2/h) dA; h = r_p v_p = r_a v_a; 9.4 and 2.7 km/s; ε = v²/2 − μ/r; 44.2, 56.9, −12.8 km²/s²; ε = −μ/(2a); a = 15 616 km; v_c = √(μ/r) = 7.55, v_esc = √(2μ/r) = 10.67 km/s; T = 2π√(a³/μ); 324 min; ISS a = 6 777 km → 92.5 min; 1440/15.56 = 92.5 min; a → 2a: T → 2.83 T, √(2³) = √8; e = (v × h)/μ − r/r; |e| = e = 0.55; circle: e = 0; r = p/(1 + e cos ν); p = h²/μ; ν = 0 / ν = 180° at the apsides; live readouts of the family (7.55: e = 0.00; 10.67: ε = 0.0, e = 1.00, parabola; 11.50: ε = 9.2, e = 1.32, hyperbola); δε/|ε| = 10⁻⁶ → δa/a = 10⁻⁶, δT/T = 1.5 × 10⁻⁶, δT = 0.029 s per orbit; 29 s and 58 s after 1000 orbits. No "−0.0" in the readout at v_esc (it prints +0.0 with a reserved sign). Only remark: the displayed operands give 44.2 − 56.9 = −12.7, while the result shows −12.8 (rounding of 44.18 − 56.94 = −12.76; optional fix below).

## Examiner rule (drills m03.energy, m03.period, m03.conics; derivations D1, D2)

No spoiler found. Not shown or spoken: vis-viva v² = μ(2/r − 1/a) (D1; only named, as in the lesson and Vallado p.27); |e| in terms of μ, ε, h (D2; Vallado Eq. 2-80 not shown); a from r and v as one formula (g_sma_from_rv; only ε and ε = −μ/(2a) separately, as in the lesson, and one fixed worked example); v∞ (g_vinf); a from the period (g_sma_from_period); e from the apsis radii (g_ecc_from_radii; the intro e values are read from Table 9-4, the formula is only in the code); the proof that ė = 0. The ISS period (a = 6777 km) applies the lesson's Kepler III formula to a fixed example, not a drill instance. The notebook's energy-error plot is not shown. Note: the key #27 "Energy and period depend on the semi-major axis alone" answers check-yourself 2 at the level of the lesson's Read section ("depends only on a", "not on e"); not a drill or derivation item.

## Claims table

Consistent in count with the lecture (29 rows = 29 cited blocks). Row 2 says "often serves" but the lecture does not: fix the lecture (#2). Row 3 needs "once the step is small" with #4. Row 14 needs the narrower apsides wording (or Eq. 1-20) with #19. Row 26 needs the critical-inclination qualifier (p.660) with #34. Row 27 should cite §8.2, p.520 for the general integrator error, and drop the "hard to see" sentence with #35.

## Layout and frame review

Frames at the end of all 44 blocks and 1 frame/s over 387.6–410.6 s were read (1920 × 1080). No clipped text, no text below the size limits, no content in the citation band.

- 387.6–389.1 s (#33): after the question "You speed up … When does the orbit break open?", the readout first slows from 9.40 to 7.55 km/s (the circle, hugging the Earth) while the narration says "At escape speed." The visual contradicts the narration. Start the animation at 9.4 km/s and go straight up to v_esc (or show the circle earlier, with its own sentence).
- 110.9–145.8 s (#9–12): the gravity arrow of the nearest satellite runs into the Earth disc; the arrow of the farthest satellite is very short (about 0.2 scene units), hard to see on a phone.
- 204.1–222.8 s (#18–19): the label "apoapsis" touches the orbit line and the apoapsis velocity arrow; the label "periapsis" crosses the orbit curve.
- 250.8–329.3 s (#22–27): the label "a" touches the Earth's outline.
- 354.6–378.8 s (#30–31): the label "e" sits on the right end of the ν arc. Minor: the "ν = 180°" label is right above the satellite at ν ≈ 195°, and can be read as the satellite's ν.
- 452.5–467.2 s (#38–39): the question "δε/|ε| = 2 × 10⁻⁶ : ?" nearly touches the axis label "late (s)" (about 10 px).

## Optional points

- #21: show 44.18, 56.94 and −12.76 (or round ε to −12.8 from operands that add up), so that the on-screen subtraction is exact.
- #22/#27/#42: p.27 states ε = −μ/(2a) "for orbits other than parabolic"; the ellipse context makes this harmless, and #33 says ε = 0 for the parabola.
- #13: p.526 calls the first-order system "a variation of Cowell's formulation"; the narration attaches the name to Eq. (8-3), which is correct.

## Source audit fixes (2026-12-15)

- SRC-V03-01 (#13, chapter 1, about 02:27): the narration said "Vallado calls this Cowell's formulation" right after the six first-order equations. Vallado p. 526 (text layer re-read) gives the name to the second-order Eq. (8-3) and calls the first-order system "a variation of Cowell's formulation". New narration: "Written as one second order equation, this is called Cowell's formulation. The six first order equations are a variation of it." The label "Cowell's formulation" stays under the acceleration line (−μ r/r³ + a_pert) and fades in with the second-order sentence. The new text also avoids the word "Vallado", which the voice mispronounces. Claims row 9 updated.
- SRC-V03-02 (#3, recap, about 00:45): the cite "M&C §3.3.1, p. 79, Eq. (3.58)" does not support "the drift of a quantity that should stay constant is a free health check" (p. 79 gives dH/dt = L only). The sentence is a recap; it now cites its origin, "lesson m02 L4 (conservation drift)", next to Vallado p. 529 for the RK4 sentences. Claims row 3 updated. No number or drawing changed.
