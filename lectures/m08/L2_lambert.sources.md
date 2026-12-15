# m08.L2 — Universal variables and Lambert's problem: claims table

Lecture source: `lectures/m08/L2_lambert.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures and M04/M05).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (the source the lesson cites; the
only book source of this lecture). **lesson** = `lessons/m08/L2_lambert.md`
(course conventions and the course's own statements about its grader). Pages
are printed page numbers. "Page image" means that I read the passage or
equation from a rendered image of the page, not from the text layer. Page
images read in this session: Vallado pp. 27, 62, 63, 93, 94, 323, 342, 343,
373, 468, 490, 491, 492, 493, 956. Text layer read: Vallado pp. 58, 60–61, 65,
69, 71, 83–84, 92, 425, 467, 469, 470, 489, 954–955. No open source was needed
(Izzo 2015 is named in the lesson only as "go deeper"; the lecture does not use
it).

**Notation (lesson versus book).** The lecture follows the lesson. Vallado
writes c2(ψ), c3(ψ) for the Stumpff functions C(z), S(z) with ψ = z; Δν for the
transfer angle (lesson and lecture: Δθ); r_o, r for r1, r2 in Lambert's problem
(lecture: r1, r2); ξ for the specific energy (lecture: ε on the C3 slide).
Vallado's universal Kepler equation (Eq. 2-50) is √μ Δt = χ³c3 + (r0·v0/√μ)
χ²c2 + r0 χ(1 − ψc3); the lesson's form (r0 v_r0/√μ) χ²C + (1 − α r0) χ³S + r0 χ
is the same expression (r0·v0 = r0 v_r0, r0 χ ψ c3 = r0 α χ³ S); the lecture
shows the lesson's form. Vallado's ḟ = √μ/(r r0) χ(ψc3 − 1) equals the lesson's
√μ/(r r0)(α χ³ S − χ). Vallado's A = t_m √(r r0 (1 + cos Δν)) (Algorithm 58)
and the lesson's A = sin Δθ √(r1 r2/(1 − cos Δθ)) (Eq. 7-60) are the same
number. Units: SI, μ = 3.986004418 × 10¹⁴ m³/s², R_E = 6378.137 km (lesson).

**Examiner rule (gnclab/content/m08.py).** The lecture does not show or say the
Taylor series of C(z) (derivation D3; it says "its terms are your derivation,
D three"); the reference value of the trap demo is the closed form evaluated at
50 digits (mpmath), so the code holds no series either. It gives no formula and
no number for the semi-major axis of the minimum-energy transfer (D2: "its size
is your derivation, D two"), no chord or semi-perimeter. It does not show
v1 = (r2 − f r1)/g or v2 (the lesson says "get v1 and v2 from these
yourself"; the screen says "v1, v2: your job, in the notebook"; the code forms
them only to check the propagation). It states the transfer-angle rule as the
lesson states it but computes no transfer angle for given numbers (drill
m08.lambert-geometry), shows C3 = v∞² and one v∞ but no injection delta-v
(drill m08.departure), and it does not show or explain the notebook's porkchop
grid: it asks the learner to predict the cheap valleys first and never
mentions the ridge (Vallado p. 956 explains a ridge in interplanetary plots;
not used). The Hohmann delta-v of the example orbits is not shown (the
notebook asks for that comparison). It does not pose the check-yourself
questions.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Real case: porkchop plots map departure date against arrival date for Earth–Mars; each pair of dates gives a new trajectory (new departure c3 and arrival v∞); in the 2018 opportunity the best Type I (short-way) transfers need a departure c3 of 7.7 km²/s². Screen: heliocentric sketch (captioned "sketch"; the arc is a computed Lambert arc at scaled geometry), "best short-way transfer: C3 ≈ 7.7 km²/s²" (narration: "the best short way transfer needed a C three of about seven point seven"; the book describes the design space, not a flown trip), "one point on the map = one transfer orbit". | Vallado §12.3, pp. 954–956 | text (954–955); page image (956) |
| 2 | Each such trajectory solves Lambert's problem for a departure and an arrival date (p. 954); Lambert's problem: two positions and the time of flight known, the orbit between them unknown (p. 467). | Vallado §12.3, p. 954; §7.6, p. 467 | text |
| 3 | Where you are: lesson 1 burns and transfers; lesson 3 (initial orbit determination: Gibbs, Herrick–Gibbs, Gauss) uses f and g again. | lessons/m08/L3_initial_od.md; Vallado §7.6, p. 467 | lesson text |
| 4 | Recap of M08 L1: ideal rocket equation Δv = g Isp ln(m_init/(m_init − m_prop)) (lesson: Isp g0 ln(m0/mf)); Hohmann = the two-impulse minimum change in velocity maneuver (Fig. 6-4), transfer time = half the period of the transfer orbit (Eq. 6-3); Δv of a plane change = 2 v cos φ_fpa sin(Δi/2) (Eq. 6-19): the smaller the velocity, the less Δv. Screen: Δv = Isp g0 ln(m0/mf); "half an ellipse"; 2 v sin(Δi/2) (circular orbit, φ_fpa = 0). | Vallado §6.7.1, p. 373; §6.3.1, p. 323, Fig. 6-4, Eq. (6-3); §6.4.2, p. 343, Eq. (6-19) | page images |
| 5 | Module 3 solved Kepler's equation for the ellipse and the hyperbola (lessons/m03/L3); a parabola needs a third equation. Kepler's equation has separate solutions for ellipse (KepEqtnE, eccentric anomaly E), parabola (KepEqtnP, B) and hyperbola (KepEqtnH, H). Screen: "ellipse · solve for E", "parabola · solve for B", "hyperbola · solve for H"; the three paths are computed with the universal propagator. | Vallado §2.2.5, p. 65 (Alg. 2), p. 69 (Alg. 3), p. 71 (Alg. 4) | text |
| 6 | The universal variable gives one formulation for all orbit types (an orbit-determination system for all orbit types needs a universal approach; Algorithm 8 uses universal variables and one formulation for all orbit types). α = 1/a = −v0²/μ + 2/r0 is valid for all orbits; Algorithm 8 uses its sign (α > 0 circle or ellipse, |α| ≈ 0 parabola, α < 0 hyperbola). | Vallado §2.2.4, p. 58; §2.3, pp. 92–93 (Algorithm 8) | text (58, 92); page image (93) |
| 7 | Stumpff functions c2 = (1 − cos √ψ)/ψ, c3 = (√ψ − sin √ψ)/√ψ³ (Eq. 2-49); hyperbolic forms for ψ < 0 (cosh, sinh); lesson: C = c2, S = c3, z = ψ = α χ² (Eq. 2-48: ψ = χ²/a). | Vallado §2.2.4, pp. 61–62, Eqs. (2-48), (2-49) | page image (62); text (61) |
| 8 | At z = 0: C = 1/2, S = 1/6 (Algorithm 1); the formulation allows a smooth transition over all ranges of ψ (p. 63); the lesson: both are smooth through z = 0. Plain words: the same code serves all three types. | Vallado §2.2.4, p. 63 (Algorithm 1); lesson | page image |
| 9 | (Computed, after the prediction) at z = 10⁻¹², the closed form in double precision gives C = 0.500044; the same formula at 50 digits gives 0.500000000000; the lesson: near z = 0 the closed forms subtract two nearly equal numbers and lose digits. | computed; lesson | numeric (asserted) |
| 10 | Key: near zero use a series (lesson; Vallado's Algorithm 1 treats |ψ| < 10⁻⁶ as a special case); its terms are derivation D3; the lesson check asks for 10⁻¹² relative accuracy everywhere. | Vallado §2.2.4, p. 63 (Algorithm 1); lesson. On screen: "Vallado §2.2.4; lesson m08 L2" (section only: the series is printed on p. 62, next to the cited page; SRC-V07-05) | page image; lesson text |
| 11 | Universal Kepler equation (lesson form of Eq. 2-50) links Δt and χ for known r0, v0. | Vallado §2.2.4, p. 62, Eq. (2-50); lesson | page image |
| 12 | Newton (Newton-Raphson) iteration on χ; the step divides by r (the derivative of the right-hand side is r: lesson; Algorithm 8 divides by r; computed check below); the plotted curve is Δt(χ), so its slope is r/√μ (narration: "the radius divided by root mu"; screen "slope = r/√μ", asserted); first guess for an ellipse χ0 ≈ √μ (Δt) α. | Vallado §2.3, pp. 93–94 (Algorithm 8) | page images; numeric (slope = r asserted) |
| 13 | (Computed) 40-minute step on the example ellipse: χ0 = 4529.031, χ1 = 5120.881, χ2 = 5104.458, χ3 = 5104.446 = χ4 (√m): after three steps χ stops changing in the third decimal. | computed | numeric (asserted) |
| 14 | r = f r0 + g v0, v = ḟ r0 + ġ v0; f = 1 − χ²C/r0, g = Δt − χ³S/√μ (ḟ, ġ named, not shown). | Vallado §2.3, p. 94 (Algorithm 8), Eq. (2-68); lesson | page image |
| 15 | Plain words: the new position is a mix of r0 and v0; computed f = −0.51 ("about minus one half"), g = 1419 s. | computed | numeric (asserted) |
| 16 | (Quick-check answer) Δt = 0 gives χ = 0, so f = 1, g = 0: r = r0. | lesson (the f, g formulas with χ = 0); computed | numeric (asserted) |
| 17 | Key: f ġ − ḟ g = 1 for every step; it follows from the constant angular momentum (h = (f ġ − ḟ g) h). Computed for this step: 1.000000000. | Vallado §2.3.1, pp. 83–84, Eq. (2-63) | text; numeric (asserted) |
| 18 | Lambert's problem: two position vectors and the time of flight known, find the orbit; an initial orbit-determination technique and a transfer problem (rendezvous and intercept); the two-positions-and-time solution applies to intercept, rendezvous and ballistic-missile targeting. Screen: "orbit determination · intercept · rendezvous". | Vallado §7.6, p. 467; §7.1, p. 425 | text |
| 19 | (Computed, after the prediction) the five transfers from r1 = 7000 km to r2 = 12000 km, 110° apart: 25 min is a hyperbola (z < 0), 30–120 min are ellipses. Fig. 7-13: shorter times give hyperbolic transfers. | computed; Vallado §7.6.4, p. 492, Fig. 7-13 | numeric (asserted); page image |
| 20 | Among all ellipses through the two points, one has the smallest a: the minimum-energy transfer (smaller a gives no solution, Eq. 7-37); its size is D2 (value not shown). | Vallado §7.6.1, pp. 470, 472–473; lesson. On screen: "Vallado §7.6.1" (section only: p. 473 prints the D2 result; SRC-V07-05) | text |
| 21 | Short way (Δν < 180°) and long way (Δν > 180°); two paths satisfy the requirement; if the transfer method t_m is specified, the problem has one unique solution. Screen: computed short-way (45 min) and long-way (retrograde, 120 min) transfers, Δθ = 110° and 250°. | Vallado §7.6, p. 468, Fig. 7-8; p. 469, Eq. (7-33) | page image (468); text (469); numeric |
| 22 | The trap: cos Δθ = r1·r2/(r1 r2) gives Δθ only in [0°, 180°]; check whether (r1 × r2)_z is positive or negative and compare with the wanted sense (lesson; narration avoids "sign", heard "sine"); Vallado selects the branch with t_m in sin Δν (Eq. 7-33). | lesson; Vallado §7.6, p. 469, Eq. (7-33) | lesson text; text |
| 23 | "One case breaks the method": at Δν = 180° most techniques cannot determine a solution and the plane of the transfer orbit is not uniquely determined (p. 468); "If A = 0.0, we can't calculate the orbit" (Algorithm 58). Screen sketch: several arcs through the two points, captioned "sketch". | Vallado §7.6, p. 468; p. 492 (Algorithm 58) | page images |
| 24 | Key: two positions, a time and the transfer method (direction) give one orbit; avoid exactly 180°. | Vallado §7.6, p. 468 | page image |
| 25 | Universal-variable Lambert: A (Eq. 7-60), y(z) = r1 + r2 + A(zS − 1)/√C, √μ Δt = (y/C)^{3/2} S + A√y (lesson forms of pp. 490–491 with χ = √(y/c2)). | Vallado §7.6.4, pp. 489–491, Eqs. (7-59), (7-60); lesson | page images |
| 26 | Time against z: hyperbolic transfers have negative ψ, elliptical positive, parabolic ψ = 0 (Fig. 7-13); Δt grows with z (lesson, Fig. 7-13); y must stay positive (Algorithm 58: readjust ψ_low until y > 0). Screen: the computed curve for the example (monotonic, asserted), starting where y = 0. | Vallado §7.6.4, p. 492, Fig. 7-13; p. 493 (Algorithm 58); lesson | page images; numeric |
| 27 | (Quick-check answer, key) short flights: hyperbolas, negative z (computed: 20 min lies left of z = 0, the parabola takes 27.8 min). | Vallado §7.6.4, p. 492, Fig. 7-13; computed | page image; numeric |
| 28 | Bisection: bound the value of ψ, pick a trial value halfway, readjust the bounds (p. 489); Algorithm 58: if Δt_n ≤ Δt reset ψ_low, else reset ψ_up. | Vallado §7.6.4, pp. 489, 491; p. 493 (Algorithm 58) | text (489); page images (491, 493) |
| 29 | (Computed) 45 min: 29 halvings from the bracket [−4, 12] to |Δt_n − Δt| < 10⁻⁶ s (Algorithm 58's stop rule, "to a microsecond"), z = 3.37 > 0: an ellipse. The full Algorithm 58 bracket [−4π, 4π²] with the lower bound readjusted gives the same z. | computed | numeric (asserted) |
| 30 | Newtonian iteration works fine on most problems but fails to converge on many difficult (hyperbolic) orbits; bisection works well on all orbit types (narration: "works on all orbit types") and is only about 5 % slower. | Vallado §7.6.4, p. 491 | page image |
| 31 | f = 1 − y/r1, g = A√(y/μ), ġ = 1 − y/r2; r2 = f r1 + g v1; v1, v2 left to the notebook (lesson). | Vallado §7.6.4, p. 491; p. 493 (Algorithm 58); lesson | page images |
| 32 | Test: propagate v1 for 45 min with the Kepler solver: lands on r2 within 1 cm (computed 0.96 mm); the lesson: the grader propagates v1 and checks that r2 is reached. | lesson; computed | numeric (asserted) |
| 33 | Key: bisection on z gives the orbit, propagation checks it. | Vallado §7.6.4, p. 491; lesson | as rows 28–32 |
| 34 | Porkchop: changing the departure and/or arrival date gives a new trajectory (p. 954); each cell is one Lambert solution (lesson); the cell's cost = departure burn + arrival burn (lesson's notebook definition). Screen: an empty grid "departure time" × "flight time", one cell highlighted, its transfer. | Vallado §12.3, p. 954; lesson | text |
| 35 | (Computed) one cell: circular orbit of radius 7000 km to circular 12000 km, 45 min: Δv1 ≈ 1.50 km/s, Δv2 ≈ 1.56 km/s, cell 3.07 km/s ("about three point one"). | computed | numeric (asserted) |
| 36 | departure v∞; c3 = 2ξ = v∞² (p. 950); c3 = v∞² for hyperbolic trajectories, c3 = v² − 2μ/r in general (= twice the specific energy ξ = v²/2 − μ/r, p. 27; the lesson: twice the specific orbital energy); 2018 Mars: c3 about 7.7 km²/s² (p. 956); v∞ = √7.7 = 2.8 km/s (computed). | Vallado §1.3.3, p. 27; §12.2, p. 950; §12.3, p. 956; lesson | page images; text (950); numeric (asserted) |
| 37 | The notebook builds a full grid for a LEO-to-LEO transfer and asks for a prediction of the cheap valleys first (lesson). | lesson | lesson text |
| 38 | Key: each cell is one Lambert solution; the porkchop plot quickly identifies favorable transfers. | Vallado §12.3, pp. 954–955 | text |
| 39 | Recap (one key block, five pictures): C and S let one variable cover every orbit type, with a series near zero; f and g carry the old state to the new one; Lambert takes two positions, a time and a direction; a bisection on z solves it; a porkchop grid repeats it cell by cell. | Vallado §2.2.4, pp. 62–63; §2.3, p. 94; §7.6, p. 468; §7.6.4, p. 491; §12.3, p. 954 | as rows 7–38 |

## Computed on screen (no citation needed)

- Chapter 1: three starts from r0 = 7000 km with tangential speeds 8.4 km/s, escape speed √(2μ/r0) = 10.7 km/s and 12.0 km/s; α > 0, α = 0 (to rounding), α < 0 (asserted); all three paths are sampled with the same universal-variable propagator (Newton on χ, f and g).
- Trap: C(10⁻¹²) closed form in double precision 0.500044; the same closed form at 50 digits 0.500000000000 (asserted; relative error > 5 × 10⁻⁵).
- Chapter 2: r0 = (7000, 0, 0) km, v0 = (1.5, 8.6, 0) km/s, Δt = 40 min (ellipse): Newton from Vallado's guess χ0 = √μ α Δt; the iterates χ0…χ4 (3 decimals) as on screen; the slope of √μ Δt(χ) equals the radius r, so the plotted Δt(χ) has slope r/√μ (central difference, asserted to 10⁻⁷); f = −0.51, g = 1419 s; f ġ − ḟ g = 1.000000000; the final position agrees with a 4000-step RK4 integration of the two-body equation within 1 m; Δt = 0 gives f = 1, g = 0 (asserted).
- Chapter 3: Lambert by bisection (Algorithm 58 with the lesson's A, y, Δt(z)) for 25, 30, 45, 70, 120 min: each propagated v1 lands on r2 within 5 cm; z < 0 only for 25 min; transfer angles 110° (prograde) and 250° (retrograde); the long-way 120-min transfer is retrograde and elliptic (asserted). A → 0 as Δθ → 180°.
- Chapter 4: Δt(z) for the example is finite and strictly increasing from the y = 0 point (z = −5.74) to z = 12 (137 min); y < 0 at −4π, so the lower bound must move (asserted); parabola at 27.8 min; bisection on [−4, 12]: 29 halvings, z = 3.37; propagation miss 0.96 mm (asserted < 1 cm).
- Chapter 5: one cell, circular 7000 km → circular 12000 km (target at 110° on arrival), 45 min: Δv1 = 1.50 km/s, Δv2 = 1.56 km/s, total 3.07 km/s; v∞ = √7.7 = 2.8 km/s (asserted).
- Intro sketch: a Lambert arc with the same solver at a scaled geometry (Earth orbit radius 1, Mars 1.524, 150°), drawn as a "sketch".

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| "Earth to Mars, 2018", "best short-way transfer: C3 ≈ 7.7 km²/s²", "one point on the map = one transfer orbit" | Vallado pp. 954 (text), 956 (page image) |
| r1, r2, Δt ⇒ which orbit? | Vallado p. 467 |
| recap: Δv = Isp g0 ln(m0/mf); "half an ellipse"; 2v sin(Δi/2) | Vallado p. 373; p. 323, Eq. (6-3); p. 343, Eq. (6-19) (φ_fpa = 0) |
| "ellipse · solve for E", "parabola · solve for B", "hyperbola · solve for H" | Vallado pp. 65, 69, 71 (Algorithms 2–4) |
| α = 1/a = 2/r0 − v0²/μ; α > 0 ellipse, α = 0 parabola, α < 0 hyperbola | Vallado p. 93 (Algorithm 8); lesson |
| C(z) = (1 − cos √z)/z, S(z) = (√z − sin √z)/√z³, "z < 0: cosh and sinh", z = α χ² | Vallado p. 62, Eq. (2-49); p. 61, Eq. (2-48); lesson |
| C(0) = 1/2, S(0) = 1/6 | Vallado p. 63 (Algorithm 1) |
| "check: rel. error < 10⁻¹²", "its terms: derivation D3" | lesson |
| √μ Δt = (r0 v_r0/√μ) χ² C(z) + (1 − α r0) χ³ S(z) + r0 χ | lesson; Vallado p. 62, Eq. (2-50) (same expression) |
| χ0 = √μ α Δt; "slope = r/√μ" (the plotted Δt(χ); d(√μ Δt)/dχ = r) | Vallado pp. 93–94 (Algorithm 8) |
| r = f r0 + g v0; f = 1 − χ²C/r0; g = Δt − χ³S/√μ; v = ḟ r0 + ġ v0 | Vallado p. 94 (Algorithm 8), Eq. (2-68) |
| f ġ − ḟ g = 1 | Vallado p. 84, Eq. (2-63) |
| given r1, r2, Δt; find v1, v2 | Vallado p. 467; p. 492 (Algorithm 58 inputs/outputs) |
| "one ellipse has the smallest a: the minimum-energy transfer; its size: derivation D2" | Vallado p. 470; lesson |
| short way Δθ = 110°, long way Δθ = 250° | Vallado p. 468, Fig. 7-8; computed |
| cos Δθ = r1·r2/(r1 r2) ⇒ 0 ≤ Δθ ≤ 180°; sign of (r1 × r2)_z vs. the sense of motion | Vallado p. 469, Eq. (7-33); lesson |
| Δθ = 180°: "no unique plane", A = 0 | Vallado p. 468; p. 492 (Algorithm 58) |
| A = sin Δθ √(r1 r2/(1 − cos Δθ)); y(z) = r1 + r2 + A(zS(z) − 1)/√C(z); √μ Δt(z) = (y/C)^{3/2} S + A√y | Vallado p. 490, Eq. (7-60) and the line after it; p. 491; lesson |
| hyperbola / parabola / ellipse regions of the Δt(z) curve; "start: y = 0" | Vallado p. 492, Fig. 7-13; p. 493 (Algorithm 58) |
| "too short: lower end up", "too long: upper end down" | Vallado p. 493 (Algorithm 58) |
| Newton "can fail on hard hyperbolic cases", bisection "works on all, about 5 % slower" | Vallado p. 491 |
| f = 1 − y/r1, g = A√(y/μ), ġ = 1 − y/r2, r2 = f r1 + g v1 | Vallado p. 491; p. 493 |
| C3 = v∞² = 2ε; "Mars 2018: C3 ≈ 7.7 ⇒ v∞ ≈ 2.8 km/s" | Vallado p. 27; p. 956; computed |

## Lesson text versus book

Checked `lessons/m08/L2_lambert.md` against the pages above. Symbols and
equations agree (Eqs. 2-49, 2-50, 2-63, 2-68, 7-33, 7-58 to 7-60; Algorithms 1,
8, 58). Remarks, no disagreement in substance:

- The lesson says "Vallado's Algorithm 1 (§2.2.4)"; in my copy Algorithm 1 is
  printed on p. 63 (the list of algorithms in the front matter says p. 71).
- Vallado recommends the trigonometric forms and, for the series, eight to ten
  terms (p. 62); Algorithm 1 returns exactly 1/2 and 1/6 for |ψ| < 10⁻⁶, which
  is not accurate to 10⁻¹². The lesson already says so and asks for a series;
  the lecture follows the lesson.
- Algorithm 58 starts with ψ_low = −4π, ψ_up = 4π² (p. 493). For the lecture's
  example y < 0 at −4π, so the lower bound must be readjusted, as the algorithm
  says. The lecture's bisection demo uses the bracket [−4, 12] so that it fits
  the plot; the full bracket gives the same z (asserted).
- Vallado p. 956 explains the ridge in interplanetary porkchop plots (planets
  not coplanar). The lesson's notebook asks the learner to explain its LEO
  ridge; the lecture does not discuss ridges.

## Left out (no source read, or a spoiler)

- The Taylor series of C and S (D3), the minimum-energy a (D2), the chord and
  the semi-perimeter, v1 and v2 from f, g, ġ, injection delta-v from C3 (drills).
- The porkchop grid of the notebook and the Hohmann comparison (prediction
  exercises).
- Battin's, Gooding's and Thorne's methods, Izzo (2015), multi-revolution
  solutions: side topics, dropped to keep five ideas.
- Parabolic and hyperbolic first guesses of Algorithm 8 (not needed for the
  example; the code uses continuation).

## Narration choices for the voice (Phonon, Preston)

- "Vallado" is never spoken ("the book"). "conic" is avoided ("orbit type").
- Listen-checked (cached clips transcribed with faster-whisper small.en, no
  prompt): "chi" is heard right once ("Chi") but as "g", "QI" or "she" in other
  clips; the coordinator added the respelling chi -> "kye" (heard "chi" in the
  final listen check). The narration says "chi" once and "the universal
  variable" / "that variable" elsewhere. "Stumpff" is heard "stump" (close to the German
  name, but not right); no respelling helps (coordinator), so the name is said
  once only. "bisection" at the start of a
  sentence is heard "but schench" / "but Shenan" in three clips; inside a
  sentence it is heard right ("uses bisection", "with a bisection on z"), so it
  never starts a sentence. "porkchop" is heard "pork chop" (fine). "g is zero"
  was heard "D is zero" in three variants; "g equals zero" is heard right.
  "hyperbolas" was heard "hyperbolus"; the narration uses the singular.
- The trap demo does not read the number 0.500044 aloud (two wordings were
  heard with an extra zero); it says "already goes wrong in the fifth digit".
- "C three", "v infinity", "D two", "D three", "r one", "r two", "f dot",
  "g dot" are written as words.

## Render

Final render after the verifier findings (scratchpad `lectures_v4/m08/L2.mp4`):
9.0 min, 46 narration blocks, 1459 words, 33 citations, 0 visual findings,
0 style warnings. Long silences: the two prediction pauses (2.7 s, 2.8 s) and
the two quick-check pauses (3.8 s, 4.2 s) only.

Changes after verification v1: #1 "best short way transfer needed" (screen
"best short-way transfer:"); #3 lesson three "uses f and g again"; #7 Module 3
covered the ellipse and the hyperbola; #25 "among all ellipses through these
two points", cite pp. 470, 472–473; #28 "One case breaks the method"; "sign"
reworded to "positive or negative" (heard "sine"); optional: "works on all
orbit types", "at a radius of seven thousand kilometers", "departure v
infinity" with p. 950. Layout: Earth label off the Mars orbit; "45 min" label
under the line at its right end; larger short/long panels with r1, r2 labels
and the rule in the right column; Stumpff plot ends at z = 30; longer v0 arrow
set off the arc; the family's hyperbola is now 25 min (curved, away from the
r2 arrow); larger recap f, g thumbnail.

Audio: four "no clean take" items and the full-track audit (5 cues, peak 0.889,
no clipping, clicks or overlaps) list only recogniser number normalisation
("twenty eighteen", "four thousand five hundred", "seven thousand", "twelve
thousand"), "way" -> "wave" in the full track (the cut clip is heard "short
way"), and one dropped "the". Listen check of the 12 changed blocks (cut clips,
faster-whisper small.en): every changed sentence heard as written.
