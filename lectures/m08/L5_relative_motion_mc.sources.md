# m08.L5 — Relative motion and Monte Carlo: claims table

Lecture source: `lectures/m08/L5_relative_motion_mc.py` (five ideas, each with
a prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures and M04/M05/M08 L1–L4).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (the book source the lesson
cites). **Hall** = W. I. Hall, "An Introduction to Shuttle/LDEF Retrieval
Operations: The R-bar Approach Option", NASA TM-78668, Langley Research Center,
February 1978, NTRS 19780010162 (PDF in `$S/open/hall/`; printed page = PDF
page − 9). **Hanson & Beard** = J. M. Hanson, B. B. Beard, "Applying Monte
Carlo Simulation to Launch Vehicle Design and Requirements Analysis",
NASA/TP-2010-216447, September 2010, NTRS 20100038453 (PDF in
`$S/open/hanson/`; printed page = PDF page − 18). **lesson** =
`lessons/m08/L5_relative_motion_mc.md` (course conventions and the course's own
statements about its error model, notebook and grader). Vallado pages are
printed page numbers. "Page image" means that I read the passage or equation
from a rendered image of the page, not from the text layer. Page images read in
this session: Vallado pp. 24, 167, 389, 393, 400, 781; Hall p. 12; Hanson &
Beard pp. 2, 54. Text layer read: Vallado pp. 388–412, 591, 774–775, 825;
Hall pp. 1, 3, 4, 12, 41; Hanson & Beard pp. 2–3, 29, 53–54 and the contents.

**Notation (lesson versus book).** The lecture follows the lesson: RIC with
x = R radial, y = I in-track, z = C cross-track, mean motion n. Vallado writes
the same axes as RSW (R, S, W; Fig. 6-25, p. 389), the chief as "target", the
deputy as "interceptor", and the mean motion as ω (Eq. 6-61, p. 393); the CW
equations are the same with ω = n. Hall's Shuttle LVLH frame (p. 12) has +Z
toward the centre of the Earth, +Y opposite the angular momentum and +X along
the direction of travel; the lecture shows it only as the "other axes"
example. Vallado's transport theorem (Eq. 3-25) is written v_Inertial = v_Rot +
ω × r_Rot (+ v_org); the lesson and lecture write ρ̇|RIC = ρ̇|N − ω × ρ with
ρ = r_d − r_c (the same relation for the relative vector). Vallado propagates a
covariance with P = ΦPΦᵀ + Q (Eq. 10-29); the lecture's P_miss = Φ_rv P_Δv
Φ_rvᵀ is the lesson's form for the velocity-to-position block, Q = 0.
Units: SI, μ = 3.986004418 × 10¹⁴ m³/s², R_E = 6378.137 km (lesson).
Screen direction: in every RIC plot, in-track (I, ahead) points right and radial
(R, up) points up, so the cross-track axis C points into the screen; the first
orbit picture (motion counterclockwise) has C out of the screen. Both are drawn
so.

**Examiner rule (gnclab/content/m08.py).** The lecture does not show or say the
CW solution x(t) or any row of Φ (derivation D7: "its radial row is your
derivation, D seven"; the 6 × 6 grid is drawn empty), nor the drift-free
condition on ẏ0 (D8: "that condition is your derivation, D eight"); the closed
2 : 1 loop starts on the in-track axis with no radial offset and its start
velocity is not shown. It gives no drift rate and no drift per orbit (drill
m08.cw "phasing drift"): the lower-orbit and drift plots carry no in-track
ticks and say "axes not to scale". It shows no cross-track solution (drill
m08.cw "cross-track"). It does not show the first-order burn-error covariance
or its trace (drill "exec sigma"; the cloud is shown, its sigmas are not
printed), the binomial standard error (drill "mc std err"), or the inequality
or formula for the number of zero-failure runs (drill "zero fail": "the lesson
gives the rule, and the drill makes you use it"); it shows only Hanson &
Beard's Eq. (26), (1 − p)^N, with p = 2 % (not a drill value) and no
confidence-to-N conversion. The worked cases differ from the lesson's notebook
case (2 km → 100 m, 0.4 orbit, 2 % and 1°): here 3 km → 200 m, 0.35 orbit,
2 % and 0.5°. The check-yourself questions are not posed; the facts they rest
on are stated as the lesson's Read section states them (≈ 1 m/s at 1 km; lower
orbit moves ahead because of the shorter period; zero failures bound the rate).

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Real case: a 1978 NASA report on Shuttle retrieval of LDEF. In Gemini/Apollo rendezvous the target suffered plume impingement during the braking sequence (p. 1). The Orbiter (≈ 180,000 lb) is about an order of magnitude heavier than the 18,000 lb LDEF; simulations showed that with the Gemini/Apollo direct approach the momentum transfer to the target "can be significant" (narration: "could disturb LDEF significantly") (p. 3). Screen: sketch, captioned; the plume onto LDEF appears only with the "Simulations showed" sentence and is labelled "simulated". | Hall, NASA TM-78668, pp. 1, 3 | text |
| 2 | One proposal (of several studied) was the R-bar approach; orbital mechanics forces brake the final closing velocity (p. 4); the Orbiter approaches from below LDEF on R-bar (p. 41: station keeping on R-bar 1000 ft below LDEF). Narration: "One answer". | Hall, NASA TM-78668, pp. 4, 41 | text |
| 3 | Where you are: L5 is the last lesson of the module; L4 batch least squares; next the module project and the exam ("gnclab next leads you to the project and the exam"). | lesson m08 L5 ("Drill it") | lesson text |
| 4 | Recap of M08 L4: the STM carries a small deviation from the epoch to later times (Eq. 10-16, δx = Φ δx0 in the lesson); the normal equations collect all measurements (Eq. 10-14); P = Λ⁻¹ is accurate only if the models match reality (p. 757). | Vallado §10.4.1, Eq. (10-16); §10.3, pp. 756–757, Eq. (10-14) | as in the L4 lecture's table; text (756–757) |
| 5 | Rendezvous happens near a chief (target); the deputy (chaser) is described relative to it in a frame turning with the chief's orbit; Vallado: target and interceptor, geometry relative to the target. | lesson m08 L5; Vallado §6.8, pp. 388–389 | text |
| 6 | RIC: R = r_c/r_c away from the Earth; C along h_c = r_c × v_c; I = C × R, along the velocity for a circular chief. Vallado: R colinear with the position vector, S toward the velocity in the local horizontal, W normal to the orbit plane; S along the velocity only for circular orbits (Fig. 6-25 caption). | lesson m08 L5; Vallado §6.8, p. 389, Fig. 6-25 | page image (389) |
| 7 | Shuttle LVLH: +Z toward the centre of the Earth, +Y opposite the angular momentum, +X along the direction of travel. Clohessy–Wiltshire's own geometry has R and S switched and S opposite to the motion; "several signs change". So state your axes (lesson). | Hall, NASA TM-78668, p. 12; Vallado §6.8, p. 389 (footnote); lesson | page images (Hall p. 12, Vallado p. 389) |
| 8 | ω = h_c/r_c² (two-body chief; from h = r²ν̇, Eq. 1-18); ρ̇|RIC = ρ̇|N − ω × ρ, ρ = r_d − r_c (transport theorem, Eq. 3-25: v_I = v_Rot + ω × r_Rot). | lesson m08 L5; Vallado §1.3.2, p. 24, Eq. (1-18); §3.4.2, p. 167, Eq. (3-25) | page images (24, 167) |
| 9 | (Computed, after the prediction) one circular 400 km orbit, deputy 1 km ahead: |ρ̇|N| = 1.13 m/s, |ω × ρ| = 1.13 m/s, ρ̇|RIC = 0 (< 10⁻⁹ m/s). | computed | numeric (asserted) |
| 10 | Key: forgetting ω × ρ is the most common bug; about 1 m/s at 1 km in LEO (lesson; the computed 1.13 m/s above). | lesson m08 L5 | lesson text; numeric |
| 11 | Linearise the two-body motion of the deputy about a circular chief with mean motion n = √(μ/a³) (lesson); valid while within a few kilometres (p. 411, assumption 1), circular target (assumption 4), no external forces (assumption 5). | lesson m08 L5; Vallado §6.8, pp. 388, 393; p. 411 | text; page image (393) |
| 12 | CW (Hill's) equations ẍ − 3n²x − 2nẏ = 0, ÿ + 2nẋ = 0, z̈ + n²z = 0 (Vallado writes ω, with f terms = 0 when there is no thrust); the 2n terms are Coriolis (p. 393: in the f_x equation "total, Coriolis, and centripetal"); cross-track is uncoupled, a harmonic oscillator (pp. 396, 401); in-plane is coupled (lesson). | Vallado §6.8, p. 393, Eq. (6-61); §6.8.1, p. 396; lesson | page image (393); text |
| 13 | Linear, time-invariant: x(t) = Φ(t) x0, Φ = e^{At}, closed form in sin nt and cos nt (Algorithm 48); the radial row is derivation D7. | lesson m08 L5; Vallado §6.8.1, pp. 396–397 (Algorithm 48). On screen: "lesson m08 L5; Vallado §6.8.1" (section only: p. 397 prints x(t); SRC-V07-05) | text |
| 14 | (After the prediction) a deputy on a lower circular orbit moves ahead: the lower orbit has the shorter period (Vallado p. 401: higher appears to move backward, period longer, velocity slower; p. 407 trends 1–2; Hall p. 41: the Orbiter in the lower orbit has a faster orbital rate). Screen: CW motion computed from Φ, axes not to scale. | Vallado §6.8.2, pp. 401, 407; Hall, NASA TM-78668, p. 41 | text |
| 15 | A closed relative path is an ellipse with semi-minor axis C (radial) and semi-major axis 2C (in-track): "twice as long in track as it is tall" (Eq. 6-64 and the ellipse x_m²/C² + y_m²/4C² = 1); an initial ellipse centre on the target needs a suitable start (p. 405). Screen: computed loop, equal scales, ±0.5 km by ±1 km. | Vallado §6.8.2, p. 400, Eq. (6-64); p. 405 | page image (400); text |
| 16 | The in-track position has a term linear in time, the drift (p. 396: "the term multiplied by time … represents the drift"); one condition on ẏ0 stops it (p. 407, trend 4; the condition itself is D8 and is not shown). Screen: computed drift from 250 m above at rest, axes not to scale, no ticks. | Vallado §6.8.1, p. 396; §6.8.2, p. 407; lesson. On screen: "Vallado §6.8.1; §6.8.2; lesson m08 L5" (section only: p. 407, item 4, prints the D8 condition; SRC-V07-05) | text |
| 17 | Key: without that condition the deputy drifts away. | lesson m08 L5; Vallado §6.8.2, p. 407 (on screen: "lesson m08 L5; Vallado §6.8.2", section only, the D8 slide is still shown; SRC-V07-05) | text |
| 18 | Φ in 3 × 3 blocks; r_f = Φ_rr r0 + Φ_rv v0⁺; solve for v0⁺; Δv1 = v0⁺ − v0; the second burn cancels the arrival velocity (lesson). Vallado solves the same rendezvous problem by setting the Hill solution to zero (Eq. 6-66). | lesson m08 L5; Vallado §6.8.2, pp. 408–410, Eq. (6-66) | lesson text; text |
| 19 | (Computed) chief 400 km circular; deputy 3 km behind at rest → 200 m behind in 0.35 orbit (32 min): |Δv1| = |Δv2| = 1.41 m/s, total 2.82 m/s; Δv1 mostly radial, downward (−1.37 m/s radial, +0.35 m/s in-track). | computed | numeric (asserted) |
| 20 | (Quick-check answer, computed) total Δv against flight time 0.2–0.9 orbit falls monotonically here; at 2/3 orbit 0.86 m/s (< 1 m/s). Narration says "in this example". | computed | numeric (asserted) |
| 21 | Some flight times make Φ_rv singular; one is a full orbit; avoid them (det Φ_rv = 0 at one orbit is also asserted numerically). Key: targeting is one linear solve away from those flight times. | lesson m08 L5 | lesson text; numeric |
| 22 | Actual motor firings are not ideal: "the thrust profile is never ideal". | Vallado §8.6.5, p. 591 | text |
| 23 | Course error model: two independent parts; magnitude |Δv_act| = (1 + ε)|Δv|, ε ~ N(0, σm); pointing: tilt by a small rotation vector a e1 + b e2 ⊥ Δv, a, b ~ N(0, σa). | lesson m08 L5 | lesson text |
| 24 | (Computed) 2000 samples, seed 7, σm = 2 %, σa = 0.5°, exact rotation: the error cloud is stretched along the burn (std along > 2 × std across, in the orbit plane). | computed | numeric (asserted) |
| 25 | CW is linear: a velocity error at t = 0 maps exactly to a position error at t_f through Φ_rv; the same idea propagates a covariance with the STM (P = ΦPΦᵀ + Q, Eq. 10-29; §10.8.4): linear covariance analysis. | lesson m08 L5; Vallado §10.6, p. 781, Eq. (10-29); §10.8.4, p. 825 | page image (781); text (825) |
| 26 | (After the prediction, computed) the arrival misses spread mostly in-track (long axis of the linear ellipse 20° from the in-track axis; eigenvalue ratio > 5); in-track 1σ: Monte Carlo 70 m, linear 71 m; radial 36 m both; agreement within 2 % (asserted). | computed | numeric (asserted) |
| 27 | Key: use both; the linear result checks the Monte Carlo, and a Monte Carlo of a (possibly nonlinear) simulation checks the linearisation. | lesson m08 L5 | lesson text |
| 28 | A Monte Carlo answer is not exact; it carries a standard error (p. 2). Screen: the in-track 1σ estimate from 40 seeds. | Hanson & Beard, §1, p. 2 | page image |
| 29 | Uncertainty goes as 1/√N: to double the accuracy, four times as many samples (pp. 2–3). (Computed) scatter of the 40 estimates: 4.4 m (N = 100), 2.2 m (400), 1.1 m (1600). | Hanson & Beard, §1, pp. 2–3 | page image (2); text (3); numeric (asserted) |
| 30 | Zero failures in N runs: P(0 | N, p) = (1 − p)^N. (Computed) p = 2 %, N = 150: 4.8 %. | Hanson & Beard, App. A.4.1, p. 54, Eq. (26) | page image |
| 31 | Clean runs only bound the failure probability at a chosen risk (p. 54: "upper bound … given the willingness to accept 10 % CR"); the lesson gives the rule, the drill uses it. | Hanson & Beard, App. A.4.1, p. 54; lesson | page image; lesson text |
| 32 | Key: fix and record the seed; reusing the seed regenerates the whole sequence (p. 29); a Monte Carlo that cannot be repeated cannot be reviewed (lesson). Screen: the same seed twice gives the same cloud (asserted). | Hanson & Beard, §4.5, p. 29; lesson | text; numeric |
| 33 | Recap (one key block, five pictures) of rows 7–10, 14–17, 18–21, 25–27, 29. Wording: "A deputy on a lower circular orbit moves ahead. And any deputy drifts unless one condition holds." | lesson; Vallado §6.8, pp. 389, 401, 407; Hanson & Beard, pp. 2–3 | as above |

## Computed on screen (no citation needed)

- Chapter 1: chief on a 400 km circular orbit (r = 6778.137 km, n = 1.1314 × 10⁻³ rad/s, period 92.6 min); deputy on the same orbit 1 km ahead: |ρ̇|N| = 1.13 m/s, |ω × ρ| = 1.13 m/s, ρ̇|RIC = 0 to 10⁻⁹ m/s (asserted). The orbit pictures are sketches.
- Chapter 2: Φ(t) = expm(A t) of the CW system. Lower circular deputy (x = −1 km) stays at −1 km and moves ahead (0.4 orbit shown). Closed loop from 1 km ahead: radial ±500 m, in-track ±1000 m, closed after one orbit (asserted). Drift from 250 m above at rest: drifts behind, 1.5 orbits shown, no ticks.
- Chapter 3: 3 km → 200 m behind in 0.35 orbit (32 min): |Δv1| = |Δv2| = 1.41 m/s, total 2.82 m/s; lowest point of the path about 740 m below; total Δv against flight time (0.2–0.9 orbit) decreasing, 0.86 m/s at 2/3 orbit; det Φ_rv = 0 at one orbit (asserted).
- Chapter 4: first burn of the transfer; 2000 samples (seed 7) of the lesson error model with σm = 2 %, σa = 0.5° (exact Rodrigues rotation); misses Φ_rv δv; linear covariance Φ_rv P_Δv Φ_rvᵀ; 1σ in-track 70 m (MC) vs 71 m (linear), radial 36 m vs 36 m; 1σ and 3σ ellipses.
- Chapter 5: in-track 1σ estimated 40 times (seeds 1000–1039) for N = 100, 400, 1600: scatter 4.4, 2.2, 1.1 m; (1 − 0.02)^N for N ≤ 300, 4.8 % at N = 150; the same seed twice gives identical samples (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| "Shuttle retrieves LDEF (NASA report, 1978)", "Gemini, Apollo: the braking plume hit the target", "Orbiter ≈ 10 × heavier than LDEF" | Hall pp. 1, 3 (text) |
| "R-bar approach: come up from below", "orbital mechanics brakes the closing speed" | Hall pp. 4, 41 |
| recap: δx(t) = Φ δx0; Λ = Σ HᵀWH; P0 = Λ⁻¹ | lesson m08 L4; Vallado Eqs. (10-14), (10-16) |
| R radial, C along h, I completes the set, along v for a circular chief | lesson; Vallado p. 389 (image) |
| Shuttle LVLH: +Z to Earth, +X travel, +Y (out of the screen = opposite h) | Hall p. 12 (image) |
| ρ = r_d − r_c; ω = h_c/r_c²; ρ̇|RIC = ρ̇|N − ω × ρ | lesson; Vallado p. 24, Eq. (1-18), p. 167, Eq. (3-25) (images) |
| n = √(μ/a³); "within a few km", "no other forces" | lesson; Vallado p. 411 |
| ẍ − 3n²x − 2nẏ = 0; ÿ + 2nẋ = 0; z̈ + n²z = 0; "Coriolis terms" | Vallado p. 393, Eq. (6-61) (image) |
| x(t) = Φ(t) x0, Φ(t) = e^{At}; "closed form: sin nt, cos nt"; "radial row: D7" | lesson; Vallado pp. 396–397 |
| "ahead: shorter period" | Vallado p. 401; Hall p. 41 |
| "closed loop, 2 : 1, longer in-track" | Vallado p. 400 (image) |
| "secular drift"; "one condition on ẏ0 removes it: D8" | Vallado pp. 396, 407; lesson |
| Φ = [[Φ_rr, Φ_rv], [Φ_vr, Φ_vv]]; r_f = Φ_rr r0 + Φ_rv v0⁺; Δv1 = v0⁺ − v0; "burn 2 cancels the arrival velocity" | lesson |
| "singular flight times: one full orbit is one" | lesson; numeric |
| |Δv_act| = (1 + ε)|Δv|, ε ~ N(0, σm); tilt a e1 + b e2 ⊥ Δv, a, b ~ N(0, σa) | lesson |
| δr_f = Φ_rv δv0; P_miss = Φ_rv P_Δv Φ_rvᵀ | lesson; Vallado p. 781, Eq. (10-29) (image) |
| P(0 fail) = (1 − p)^N | Hanson & Beard p. 54, Eq. (26) (image) |
| "clean runs: a bound, at a stated confidence" | Hanson & Beard p. 54 |
| "seed 7 = seed 7, again", "fix it, record it" | Hanson & Beard p. 29; lesson |

## Lesson text versus book

Checked `lessons/m08/L5_relative_motion_mc.md` against the pages above. The CW
equations, the RSW/RIC axes, the transport theorem, ω = h/r², Eq. (10-29) and
Hanson & Beard Eqs. (24)–(26) agree. Remarks, no disagreement in substance:

- The lesson cites the transport theorem as "§3.4.2, Eqs. 3-25 and 3-26";
  Eq. (3-25) is on p. 167, which the PDF bookmarks place under §3.4.3 (the
  §3.4.3 heading starts lower on the same page). The lecture cites §3.4.2.
- The lesson attributes the split 3n²x = 2n²x (gravity) + n²x (centripetal) to
  Vallado p. 393; the expanded equation on p. 393 shows it, and the text names
  the f_x terms "total, Coriolis, and centripetal". The lecture does not use
  the split.
- Hanson & Beard state the zero-failure bound for a 10 % consumer risk
  (ln 10 / N); the lesson extends it to 95 % (rule of three). The lecture shows
  neither formula (drill).

## Left out (no source read, or a spoiler)

- The CW solution, the drift-free condition, drift per orbit, cross-track
  solution, the burn-error covariance formula and its trace, the binomial
  standard error, the zero-failure N formula and the rule of three (drills and
  derivations D7, D8).
- Tschauner–Hempel / Yamanaka–Ankersen for eccentric chiefs (Vazquez et al.,
  arXiv:1511.00869) and perturbed relative motion (Vallado §6.8.3): side topics,
  dropped to keep five ideas.
- Percentiles and order statistics (Hanson & Beard §1.3, App. B): dropped to keep
  five ideas.
- V-bar and R-bar station keeping details (Hall pp. 39–41): only the R-bar idea
  is used in the intro.

## Narration choices for the voice (Phonon, Preston)

- "Vallado" is never spoken. "LDEF", "RIC", "CW" are written unspaced (spelled
  by the framework). "Clohessy and Wiltshire" is spoken once.
- "batch least squares" (not "a least squares fit"); "omega", "rho", "Phi r v",
  "Phi r r", "D seven", "D eight" as words (Phi is respelled "fee" by the
  framework); "in track", "cross track", "two body" without hyphens.
- Reworded after the take checks: "The two n terms" (heard "two men") became
  "The yellow terms are Coriolis terms"; "halve" (heard "have") became "cut in
  half"; "a hundred and fifty" became "one hundred fifty"; the cost block had a
  signal hiccup in three wordings and now reads "Less, in this example. With
  two thirds of an orbit, you need under one meter per second in total. …";
  "through Phi r v" at the end of a clause was transcribed "Rv, Rv" and now
  reads "the r v block of Phi maps a velocity error …" ("Phi r v" was heard
  "V R V"; the verifier heard "the r v block of Phi" right 6 of 6). The same
  wording is used in the singular-flight-time block. "the in track sigma" was
  heard "intract"; it now reads "the sigma along the track".
- Changes after the independent claim check (verification v1): plume shown
  only with the simulation sentence ("simulated"); recap wording for the lower
  circular orbit and the drift; deputy label moved off the orbit arc; the
  (1 − p)^N plot uses a log scale (0.001 to 1) so the curve stays apart from
  the N axis; the cost plot's flight-time axis starts at 0 with an origin label.
- Listen check (faster-whisper small.en, cut clips): LDEF, Orbiter, Gemini,
  Apollo, R-bar, Hill's, Coriolis, oscillator, secular drift, phi (fee),
  D seven / D eight, "one minus p, raised to the power N" are heard right.
  "Clohessy" is transcribed "Chlohesi" (the sound is close; spelling only).
- Remaining take-check items are recogniser ambiguities: "nineteen seventy
  eight" written 1978, "brakes" written "breaks", "an" / "in", "two thousand"
  written 2,000, "simulations" / "simulation", "braking" / "breaking".
  Open: "one matrix, Phi r v," is transcribed "Vrv" in this one clip (three
  wordings tried; "Phi r v" is heard "phi rv" in the other clips). Audio audit
  (43 cues): no clipping, clicks or overlaps, peak 0.766.

## Render

Final render (scratchpad `lectures_v4/m08/L5.mp4`): 8.1 min (484 s), 43
narration blocks, 1282 words, 30 citations. 0 visual findings, 0 style warnings, five intended pauses
(2.7 s prediction pauses in chapters 1, 2, 4, 5; 3.7 s quick-check pause in
chapter 3). Frame review: a frame at the end of every block (contact sheets)
after each full render; fixes made: label overlaps (deputy/chief, +Y and C
axis symbols, closed-loop ticks, burn 2 label, scale bars moved out of the
clouds), cross-track symbol direction (C into the screen when R is up and I to
the right; Shuttle +Y out of the screen), font sizes at the phone minimum.
