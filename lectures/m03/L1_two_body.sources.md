# m03.L1 — The two-body problem: claims table

Lecture source: `lectures/m03/L1_two_body.py` (five ideas, each with a prediction
pause or a quick check; recap as a picture montage; layout, helpers and colours
from the approved M01 lectures and M02 L4).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (main source for this orbit
lecture). **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014 (recap only). Pages are printed page
numbers. "Page image" means that I read the passage or equation from a rendered
image of the page, not from the text layer. Page images read in this session:
Vallado pp. 19, 20, 23, 24, 25, 26, 27, 29, 30, 33, 97, 98, 520, 525, 526, 529, 660,
724, 726; M&C p. 79. Text layer read: Vallado pp. 13, 17–33, 96–101, 525–526.

**Notation (lesson versus book).** The lecture follows the lesson. Vallado
writes ξ for the specific mechanical energy (lesson and lecture: ε), a script P
for the period (lesson and lecture: T), and m with ⊕ for the Earth's mass. The
formulas agree otherwise. Units: SI, μ = 3.986004418 × 10¹⁴ m³/s² and
R_E = 6378.137 km (Vallado §1.3.5, p. 31, Example 1-1 and text). Worked numbers
are shown in km and km/s, as in the drills.

**Examiner rule.** The lecture does not show or say the vis-viva equation
v² = μ(2/r − 1/a) (derivation D1; it says only that the two energy formulas
combine into it, as Vallado p. 27 does), |e| in terms of μ, ε and h (derivation
D2; Vallado Eq. 2-80 is not shown), the proof that ė = 0 (lesson: "show for
yourself"), a from (r, v) as one formula, e from the apsis radii, v∞ (drills).
It does not pose or answer the check-yourself questions (no comparison of two
orbits with the same a; only a constant energy offset is shown, never a
drifting one, so check-yourself 3 stays open). It does not show the notebook's
energy-error plot (the learner predicts its shape first). The worked numbers
(7000 km, 9.4 km/s; ISS and Molniya from Table 9-4; 1 and 2 parts in a million)
are fixed examples, not drill items.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Two real orbits from a table in the course textbook on orbits (Vallado's table of typical satellites: ISS perigee/apogee altitude 392/406 km, e = 0.001033 (almost a circle, about 400 km up); Molniya 1-93 1794/38 567 km, e = 0.692298. | Vallado §9.10, p. 726, Table 9-4 (p. 724 introduces the table) | page images; numeric (e recomputed from the altitudes, asserted) |
| 2 | One equation describes both (two-body equation); it is often the starting point for more complex study (p. 20: "often serve as the starting point"; the narration now says "often", verifier #2); perturbations change real orbits; the ISS executes numerous station-keeping maneuvers. | Vallado §1.3, p. 20; §1.3.1, p. 23, Eq. (1-14); §9.10, p. 724 | page images |
| 3 | Recap of M02 L4: RK4 evaluates the derivative at its own stage time and state; fourth-order global error, so halving a small step divides the error by about 16 (narration "Halve a small step", thumbnail "small step: Δt/2 → error ÷ 16", verifier #4); a conserved quantity's drift is a health check (recap of lesson m02 L4, section "Conservation drift: a free health check"; M&C p. 79 only gives dH/dt = L, so it is no longer cited for this sentence, audit SRC-V03-02, 2026-12-15). | Vallado §8.5, p. 529, Eq. (8-6) (RK4 sentences); lesson m02 L4 (conservation drift) | page image; lesson |
| 4 | Two point masses; gravity pulls them toward each other; r measured from the Earth's center; relative motion r̈ = −μ r / r³. | Vallado §1.3, pp. 21–23, Eqs. (1-12)–(1-14) | page images (p. 23 for Eqs. 1-13, 1-14) |
| 5 | μ = G(m⊕ + m_sat); the satellite mass is negligible, so μ = G m⊕ (Earth's gravitational parameter); course value 3.986004418 × 10¹⁴ m³/s². | Vallado §1.3, p. 23, Eq. (1-13); §1.3.5, p. 31, Eq. (1-28), Example 1-1 | page images (p. 23); text (p. 31) |
| 6 | Plain words: the acceleration points at the Earth's center and weakens with the square of the distance. | Vallado §1.3, pp. 21–23, Eq. (1-14) | page image |
| 7 | (Computed) μ/r²: 9.8 m/s² at the surface, 8.7 m/s² at 400 km, almost 90 %. Values of μ and R_E. | Vallado §1.3.5, p. 31 (constants) | numeric (asserted) |
| 8 | Key: gravity in orbit is not weak; the acceleration is −μ r / r³. | Vallado §1.3, p. 23, Eq. (1-14); computed ratio | page image; numeric |
| 9 | Six first-order equations, state [r; v], derivative [v; −μ r / r³]; perturbations add to the two-body acceleration. Written as one second-order equation (Eq. 8-3) this is Cowell's formulation; the six first-order equations are "a variation of Cowell's formulation" (p. 526). Narration corrected 2026-12-15 (audit SRC-V03-01): it had put the name on the first-order system. | Vallado §8.4, pp. 525–526, Eq. (8-3) and the first-order system on p. 526 | page images |
| 10 | h = r × v is the specific angular momentum. | Vallado §1.3.2, p. 24, Eq. (1-15) | page image |
| 11 | The force is along r (r × r̈ = 0), so h is constant; h is perpendicular to r and v; the motion stays in one plane, the orbital plane. | Vallado §1.3.2, pp. 23–24, Eq. (1-15) | page image |
| 12 | dt = (2/h) dA: equal areas in equal times (Kepler's second law), because h is constant. | Vallado §1.3.5, pp. 29–30 | page images; numeric (8 equal-time slices have equal areas, asserted) |
| 13 | Periapsis = closest point, apoapsis = farthest; h = r v cos φ_fpa, at the apsides h = r_p v_p = r_a v_a; so the smallest r has the largest v. | Vallado §1.2, p. 19, Fig. 1-9; §1.3.2, p. 24, Eqs. (1-16), (1-17) | page images; numeric (9.4 and 2.7 km/s, asserted) |
| 14 | Key: h constant → flat orbit; faster at periapsis than at the far end (apoapsis), from h = r_p v_p = r_a v_a at the apsides only (verifier #19). | Vallado §1.3.2, p. 24, Eqs. (1-15), (1-17) | page image |
| 15 | ε = v²/2 − μ/r is constant (energy integral, c = 0); kinetic and potential energy trade along the orbit. | Vallado §1.3.3, p. 26, Eq. (1-20) and text | page image; numeric (bars computed along the integrated orbit, ε constant asserted) |
| 16 | ε = −μ/(2a) (all orbits except the parabola); the two energy formulas combine to the vis-viva equation (not shown: D1). | Vallado §1.3.3, p. 27, Eqs. (1-21), (1-22) | page image |
| 17 | v_circle = √(μ/r), v_esc = √(2μ/r). | Vallado §1.3.6, p. 33, Eqs. (1-33), (1-34) | page image; numeric (7.55, 10.67 km/s at 7000 km, asserted) |
| 18 | Kepler's third law T = 2π √(a³/μ); depends on a only; for the ISS (a from Table 9-4 altitudes) 92.5 min, the same as from the table's mean motion 15.56 rev/day. | Vallado §1.3.5, p. 30, Eq. (1-26); §9.10, p. 726, Table 9-4 | page images; numeric (asserted) |
| 19 | (Quick check answer) doubling a multiplies T by √8 ≈ 2.8. | Vallado §1.3.5, p. 30, Eq. (1-26) | page image; numeric |
| 20 | Key: energy and period depend on a alone. | Vallado §1.3.3, p. 27, Eq. (1-21); §1.3.5, p. 30, Eq. (1-26) | page images |
| 21 | Eccentricity vector e = (v × h)/μ − r/r (= B/μ of Eq. 1-23) is constant, lies in the orbit plane (B normal to h), always points to periapsis. | Vallado §2.4.1, pp. 97–98, Eq. (2-78) and the unnumbered form on p. 97; §1.3.4, p. 28, Eq. (1-23) | page images; numeric (e constant along the integrated orbit, asserted) |
| 22 | Its magnitude is the eccentricity; for circles the vector is zero. | Vallado §2.4.1, p. 98 | page image; numeric (e = 0.55) |
| 23 | Dot with r, angle = true anomaly ν: r = p / (1 + e cos ν), p = h²/μ. | Vallado §1.3.4, pp. 28–29, Eqs. (1-19), (1-24) | page images |
| 24 | Plain words: polar form of a conic section with the Earth at one (the primary) focus; ν = 0 at periapsis, ν = 180° at apoapsis. | Vallado §1.1.3, p. 13; §1.2, p. 19, Fig. 1-9; §2.4.1, p. 97 | text (p. 13); page images (pp. 19, 97) |
| 25 | At escape speed ε = 0, e = 1, parabola; faster: ε > 0, e > 1, hyperbola with a < 0. | Vallado §1.2, p. 20, Table 1-1; §1.3.3, pp. 26–27, Eq. (1-21); §1.3.6, p. 33, Eq. (1-34) | page images; numeric (family at 7000 km, asserted) |
| 26 | Key: one constant vector sets the shape and direction; in Module 4, J2 causes apsidal motion (the perigee moves) at most inclinations; p. 660: ω̇ vanishes at the critical inclinations 63.4° and 116.6° (verifier #34; screen "(at most inclinations)"), so e turns. | Vallado §2.4.1, p. 98; §9.6.1, p. 660 | page images |
| 27 | Every integrator makes errors, from truncation and round-off (p. 520; verifier #35; the unsourced sentence "in a plot of the orbit, they are hard to see" was removed); h, ε, e must stay constant (they are integrals of Eq. 1-14), so the drift of a numerical solution measures its error. | Vallado §8.2, p. 520; §1.3.2, p. 24, Eq. (1-15); §1.3.3, p. 26, Eq. (1-20); §2.4.1, p. 98 | page images (the error-budget reading is the lesson's; the numbers are computed) |
| 28 | Recap key 1: the equation, h constant → flat, ε fixes a, a fixes T. | Vallado Eqs. (1-14), (1-15), (1-21), (1-26) | as rows 4, 11, 16, 18 |
| 29 | Recap key 2: e points to periapsis and sets the shape; the drift of the invariants measures the integrator. | Vallado §2.4.1, p. 98; §1.2, p. 20, Table 1-1 | as rows 21, 25, 27 |

## Computed on screen (no citation needed)

- Gravity μ/r²: 9.80 m/s² at R_E, 8.68 m/s² at R_E + 400 km, ratio 0.885 → "≈ 89 %", "almost ninety percent" (asserted).
- Example orbit r0 = 7000 km, v0 = 9.4 km/s ⊥ r: h = 65 800 km²/s; v0²/2 = 44.18, μ/r0 = 56.94, ε = −12.76 km²/s² (two decimals, so the displayed subtraction is exact; asserted)
  (spoken "about forty four", "fifty seven", "minus thirteen"); a = 15 616 km ("about fifteen thousand six hundred");
  e = 0.55; r0 is periapsis; r_a = 24 231 km, v_a = 2.7 km/s; T = 324 min (all asserted).
- The orbit is integrated (DOP853, rtol 1e-12) for the animations: h, ε and e stay constant to 1e-9 and the orbit closes
  after one period (asserted); 8 equal-time slices have equal areas within 0.2 % and fill πab (asserted).
- v_c = 7.55 km/s, v_esc = 10.67 km/s at 7000 km (asserted).
- ISS a = 6777 km (mean of the table's perigee and apogee radii) → T = 92.5 min; 1440/15.560843 = 92.5 min (asserted).
- ISS e = 0.001 and Molniya e = 0.69 recomputed from the table's altitudes (agree with the table to 5e-6).
- Doubling a: 2^1.5 = 2.83 (asserted).
- Conic family at 7000 km: v_c (circle, e = 0), 9.4 (ellipse), v_esc (parabola, e = 1, ε = 0), 11.5 km/s (hyperbola,
  ε > 0, a < 0), all from the invariants (asserted); the readouts are live computations.
- Energy offset δε/|ε| = 1e-6: δa/a = 1.0e-6, δT/T = 1.5e-6, δT = 0.029 s per orbit, 29 s after 1000 orbits;
  2e-6: 58 s (spoken "three hundredths of a second", "about half a minute", "about one minute"; asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| intro: ISS "392–406 km, e = 0.001", Molniya 1-93 "1794–38 567 km, e = 0.69", orbits to scale | Vallado p. 726, Table 9-4 (page image); drawn with Eq. (1-24) |
| `r̈ = −μ r / r³` | Vallado p. 23, Eq. (1-14) |
| `μ = G(m⊕ + m_sat) ≈ G m⊕` | Vallado p. 23, Eq. (1-13) and text; p. 31, Eq. (1-28) |
| `μ = 3.986004418 × 10¹⁴ m³/s²` | Vallado p. 31, Example 1-1 (3.986 004 418 × 10⁵ km³/s²) |
| `|r̈| = μ/r²` | magnitude of Eq. (1-14) |
| `x = [r; v]`, `ẋ = [v; −μ r/r³]` | Vallado p. 526 (first-order system with a_p = 0) |
| `Module 4: −μ r/r³ + a_pert`, "Cowell's formulation" | Vallado p. 525, Eq. (8-3); p. 526 |
| `h = r × v`, `h = constant`, "out of the screen" | Vallado p. 24, Eq. (1-15) |
| `dt = (2/h) dA` | Vallado p. 30 |
| `h = r_p v_p = r_a v_a` | Vallado p. 24, Eq. (1-17) |
| `ε = v²/2 − μ/r` | Vallado p. 26, Eq. (1-20), c = 0 (Vallado: ξ) |
| `ε = −μ/(2a)` | Vallado p. 27, Eq. (1-21) |
| `v_c = √(μ/r)`, `v_esc = √(2μ/r)` | Vallado p. 33, Eqs. (1-33), (1-34) |
| `T = 2π √(a³/μ)` | Vallado p. 30, Eq. (1-26) (Vallado: script P) |
| `e = (v × h)/μ − r/r`, "points to periapsis", "circle: e = 0" | Vallado p. 97 (unnumbered form before Eq. 2-78), p. 98 |
| `r = p / (1 + e cos ν)`, `p = h²/μ` | Vallado p. 29, Eq. (1-24); p. 25, Eq. (1-19) |
| `ν = 0` at periapsis, `ν = 180°` at apoapsis | Vallado p. 19, Fig. 1-9; p. 97 |
| `ε = 0, e = 1: escape speed`, shape names | Vallado p. 20, Table 1-1; p. 33 |
| "Module 4: J2 moves the perigee (at most inclinations)" (sketch) | Vallado p. 660 (apsidal motion from J2; critical inclination) |
| lateness plot, δε → δa → δT chain | computed (asserted) |

## Lesson text versus book

Checked `lessons/m03/L1_two_body.md` against the pages above. Symbols and
equations agree (Eqs. 1-13, 1-14, 1-15, 1-19, 1-20 with c = 0, 1-21, 1-24, 1-26,
1-28, 1-33, 1-34, 2-75, 8-3; Table 1-1; e = (v × h)/μ − r/r on p. 97). Remarks,
no disagreement in substance:

- Notation only: Vallado's ξ (energy) and script P (period) are the lesson's ε and T.
- The lesson cites "Vallado §2.4.1" for the eccentricity vector; the form
  (v × h)/μ − r/r is the unnumbered equation on p. 97; Eq. (2-78) on p. 98 is its
  expanded form.
- The lesson calls the eccentricity vector "special to the 1/r² law". I did not
  find this stated on the pages I read, so the lecture does not say it.
- Table 1-1 does not list the energy sign; the lecture takes it from
  Eq. (1-21) with the table's sign of a, and from p. 33 (parabola: ε = 0).

## Left out (no source read, or a spoiler)

- The vis-viva equation itself (D1), |e| from μ, ε, h (D2), the proof of ė = 0.
- Hyperbolic excess speed and ν∞ (Eq. 2-29): not needed for the five ideas.
- Assumptions list of §1.3.1 beyond "point masses" and "satellite mass negligible".
- The energy-drift plot of RK45 (notebook prediction) and any statement about a
  drifting energy error (check-yourself 3).
- Vallado §8.8.1 (propagator verification): not read in this session.

## Narration choices for the voice (Phonon, Preston)

- The symbol a (semi-major axis) is never spoken alone: the framework reads a lone
  "a" as the article. The narration says "the semi-major axis".
- "ISS" is written on screen; the narration says "the International Space Station"
  and "the station".
- "D1", "D2" are spoken "D one", "D two".

Changes after the fast check (Whisper or the signal checks found no clean take):

- "a table in Vallado's book" (heard "Velato's") → "a table in the course
  textbook on orbits"; the screen still names Vallado.
- "Real orbits also feel perturbations" (heard "fuel", and a hiccup) →
  "Perturbations change real orbits, and the station needs many maneuvers to keep
  its orbit" (Vallado p. 724: numerous station-keeping maneuvers to maintain its orbit).
- "in SI units" (two capitals were read as a matrix symbol) → "in meters cubed per
  second squared".
- Goal 3 "use the conic equation…" (heard "konig") → "find the shape, the size, and
  the period of an orbit"; the screen goal names conic, energy, Kepler III.
- "the far end, the apoapsis" (heard "apopesis") → "the far end"; the screen tag
  still says apoapsis.
- Hiccups: "…and the square root of eight is two point eight" and
  "…with p equal to h squared over mu" were split into two sentences.
- "drift of h, epsilon and e" (final "e" unclear) → "drift of h, e and epsilon";
  recap "the invariants" (heard "invariance") → "the three constants".

Recogniser ambiguities left in the take report (the audio is right): numbers
written as digits by Whisper ("seven thousand kilometers" → "7,000 km", "and a
half" → ".5", "thirty nine thousand" → "39,000"), and the spelling "Valado".
The final audio audit flags two more items that are also recogniser artefacts,
checked by a separate Whisper pass on the cut: "CUT-END" at 0:00 (the last word
"thirty nine thousand" was transcribed "39,000"; the sentence is complete) and an
inserted "minus" at 0:45 (Whisper writes "Runge Kutta four" as "Rund-Kutta-4";
the narration text has no hyphens, so the hyphen comes from the recogniser).

## Render

Final render (after the verifier's v1 findings): 8.6 min (513.4 s), 1339 words,
29 citations, 0 visual findings, 0 style warnings. The title card says "about 9
minutes". Silences longer than 1.2 s are the question and key pauses; the 1.4 s
at 8.20 min is the key-tone padding between the two recap key blocks. Audio
audit: no clipping, no clicks, no overlaps; 9 speech items, all recogniser
artefacts (numbers as digits, "Valado", the two items above).
