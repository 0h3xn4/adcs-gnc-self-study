# Verification v1: m08.L1 "Impulsive manoeuvres and delta-v budgets"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m08/L1_impulsive_manoeuvres.py (40 `say` blocks incl. `key_after`; 27 cited, 13 uncited). Render checked: lectures_v4/m08/L1.mp4 (482 s, newer than the .py) with L1.json.
Claims table lectures/m08/L1_impulsive_manoeuvres.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 27, 318, 320, 321, 322, 323, 324, 329, 330, 342, 343, 350, 352, 373, 499, 851; Lee et al. 2010 p. 2 (Eq. 1). Text layer read: Vallado pp. 326, 328, 354, 388 (Ex. 6-13); FBS §12.6, pp. 12-27–12-28 (Example 12.9); lessons/m08/L1, lessons/m07/L5, lessons/m08/L5.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad m08l1v/chk.py: own vis-viva, Eq. (6-3), Eq. (6-5), Eq. (6-7), roots of the cubics (6-6) and (6-8), own Eq. (6-9) for R = 20, R* = 60, half-period sums, Eq. (6-19), law of cosines, rocket equation with fixed dry mass, circularising burn at ν = 70° from perifocal components): v_e = 2942 m/s, ×1.40 per km/s; propellant 405 / 974 / 2895 kg; v_c1 7.546, v_p 9.242, v_a 3.081, v_c2 4.357 km/s; Δv1 1.696, Δv2 1.276, total 2.972 km/s; t = 2.29 h; Eq. (6-5) at R = 3 equals 2.972/7.546; crossing 11.93877, maximum 15.58172; R = 10: Hohmann 0.530 < limit 0.545; R = 20: 0.5347 → 0.5207 (saving 2.6 %), time 17.0 → 210.7 periods (×12.4); 1° at 7.7 km/s = 134.4 m/s; 2 sin 30° = 1; 10° plane change 1.315 (7000 km) and 0.759 km/s (21000 km); separate 2.035, combined 1.427 km/s; circularising Δv at 122.6° from v; mass ratios 1.7797 × 1.5430 = 2.7461 = exp(Δv_tot/v_e).
Conventions: the lecture follows the lesson: SI, μ = 3.986004418e14, g0 = 9.80665, ECI, Δv = I_sp g0 ln(m0/m_f) (Vallado p. 373 writes g I_sp LN(m_init/(m_init − m_prop)), g called "gravity"); vis-viva Eq. (1-22); a_t and τ_trans Eq. (6-3); R = r_final/r_initial Eq. (6-4); Δv = 2v sin(Δi/2) = Eq. (6-19) with φ_fpa = 0. Same symbols as lessons/m08/L1_impulsive_manoeuvres.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module eight. On Gemini three, its crew flew the first actual maneuver" | CONFIRMED | p.318 (image): NASA's first two-man mission "included the first actual maneuver for a manned spacecraft", Gemini 3, 23 March 1965 (screen date correct); "Historically, maneuvers have been treated as instantaneous changes in velocity". Orbit drawing labelled "sketch" | none |
| 2 | "This is Module eight, lesson one. Module seven closed the loops" | OK-uncited | course map; m08 L2 = Lambert, L5 = relative motion and Monte Carlo; m07 = Control (gnclab/content/m07.py, m08.py) | none |
| 3 | "First, a short look back at the last lesson. A fast rate loop runs inside" | CONFIRMED | lessons/m07/L5 "Why a cascade" (inner rate loop fast, outer attitude loop slower), "quadrotor X mixer", "Allocation with limits" (yaw first); FBS p.12-27 (inner loop fast relative to the outer, 10× bandwidth; FBS's example is roll inside position, so the lesson is the source of the rate/attitude split); Lee p.2 Eq. (1) linear map between (f, M) and f1…f4. Thumbnails match | none |
| 4 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives 1–3 | none |
| 5 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 6 | "Real burns are not instant. They can last several minutes" | CONFIRMED | p.318: real maneuvers "may last several minutes"; p.499 assumption 2: valid as long as the burn is a "small" fraction of the orbital period; p.321: same position immediately before and after the burn (not in the cite) | none (optional: add "§6.3, p. 321" to the cite for "same position") |
| 7 | "What does a kick cost? The ideal rocket equation answers it" | CONFIRMED | p.373 (image) ideal rocket equation (m_f = m_init − m_prop); p.388 "The exhaust velocity is gIsp" ("effective" is the lesson's word). Screen formula and m0/m_f boxes correct | none |
| 8 | "Before I show it. You double the delta v" | OK-uncited | question | none |
| 9 | "Let's compute it, for a specific impulse of three hundred seconds" | OK-uncited | computed: 405, 974, 2895 kg ("about four hundred", "almost a thousand", "almost three thousand") | none |
| 10 | "In plain words. Each extra kilometer per second multiplies the start mass" | CONFIRMED | follows from p.373 for a fixed final mass (screen "dry mass 1000 kg"); ×1.4048 → "× 1.40" | none |
| 11 | "Because of the log, the propellant grows exponentially" (key) | CONFIRMED | p.373 + lesson "Rocket equation" (fixed final mass) | none |
| 12 | "To size each kick, you need the speed at every point of an orbit" | CONFIRMED | p.27 Eq. (1-22); p.320 v_circle = √(μ/r). Screen formulas verbatim | none |
| 13 | "In plain words. Close in, you move fast" | UNSUPPORTED (last sentence) | sentences 1–3 read off Eq. (1-22): CONFIRMED. "That is all a transfer needs" is stronger than the sources: the next blocks also need a_t and the half period of Eq. (6-3) (p.323); the lesson itself says "speed formulas plus geometry" | "With a little geometry, that is all a transfer needs." (or delete the sentence) |
| 14 | "Now move from a small circle to a big one, in the same plane" | CONFIRMED | p.322 two tangential burns; p.323 Fig. 6-4 (ellipse touching both circles, burn a at the inner circle, b at the outer); p.320 Eq. (6-1) tangential = along v. Picture to scale (7000/21000 km, Earth to scale) | none |
| 15 | "The transfer ellipse has a semi-major axis equal to the mean" | CONFIRMED | p.323 Eq. (6-3) a_trans = (r_initial + r_final)/2, τ_trans = π√(a³/μ). Screen correct | none |
| 16 | "Here is a question for you. At the top of the ellipse" | OK-uncited | question | none |
| 17 | "Let's compute it, from a radius of seven thousand kilometers" | OK-uncited | computed: 3.08 and 4.36 km/s; slower at the top | none |
| 18 | "Burn one adds one point seven zero kilometers per second" | WRONG (screen arithmetic) | narration values correct (1.696 → 1.70, 1.276 → 1.28, 2.29 h). But the screen shows "Δv1 = 9.24 − 7.55 = 1.70" (9.24 − 7.55 = 1.69) and "total 2.97 km/s" under 1.70 and 1.28 (sum 2.98): rounded inputs do not give the shown results | Show three decimals on screen: "Δv1 = 9.242 − 7.546 = 1.696", "Δv2 = 4.357 − 3.081 = 1.276", "total 2.972 km/s" (all exact to the last digit); narration may stay |
| 19 | "Between two circles in one plane, the Hohmann transfer is the cheapest one with two burns" (key) | CONFIRMED | p.323 Fig. 6-4 caption "two-impulse minimum change in velocity maneuver"; p.322; p.328 (text) "most—but not all" coplanar orbits, so the "two burns" qualifier is needed and present. D1 named, not given | none |
| 20 | "Now a strange idea. Go out past the target, far beyond it" | CONFIRMED | p.323 r_b must be greater than r_final, sum of two Hohmann-like transfer times; p.324 Fig. 6-5 (burn b at r_b, −Δv_c at the final circle); Algorithm 37 p.326 | none |
| 21 | "Let's compute the total cost of both, divided by the speed of the first circle" | CONFIRMED | p.329 Eqs. (6-4), (6-5), (6-6) R = 15.58176 (maximum), (6-7) limit r_b → ∞, (6-8) crossing R = 11.93876; recomputed by root finding. Blue = Hohmann, green = limit: colours match the narration | none |
| 22 | "Time for a quick check. Your ratio is ten" | OK-uncited | question | none |
| 23 | "Below eleven point nine four, Hohmann is better" (key) | CONFIRMED | p.330 conclusions 1 and 3 ("can be superior", "very large intermediate orbit"). Dots at R = 10 computed (0.530 vs 0.545) | none |
| 24 | "But it costs time. Let's compute one case, R equal to twenty" | CONFIRMED | p.330 "significantly increasing the transfer time"; computed 0.535 → 0.521 (2.6 %, "under three percent"), 17 → 211 periods (×12.4, "about twelve times") with own Eq. (6-9) and Eq. (6-3) | none |
| 25 | "A burn changes the velocity vector, not only its size" | CONFIRMED | p.321 Eq. (6-2) law of cosines, vector form; p.352 Eq. (6-31). Screen formula correct | none |
| 26 | "Keep the speed, and only turn the plane. The triangle has two equal sides" | CONFIRMED | p.343 isosceles triangle, Eq. (6-19) with φ_fpa = 0; 134.4 m/s computed | none |
| 27 | "Time for a quick check. You turn a circular orbit by sixty degrees" | OK-uncited | question | none |
| 28 | "The triangle is equilateral. The burn equals the whole orbital speed" (key) | CONFIRMED | p.343 "if Δi = 60°, Δv_i only = v_initial", "plane changes are expensive"; triangle drawn with 60° | none |
| 29 | "Before I show it. Where in the orbit is a plane change cheapest?" | OK-uncited | question | none |
| 30 | "Where you are slow. The smaller the speed, the smaller the cost" | CONFIRMED | p.343 smaller v_initial, less Δv; p.342 and Fig. 6-10: inclination-only change at a node, the only two common points. Bars 1.32 / 0.76 computed | none |
| 31 | "Better still, combine it with a speed change" | CONFIRMED | p.350 combining "reduces the overall change in velocity"; p.352 Eq. (6-31); computed 2.04 vs 1.43; "angle drawn larger" caption present | none |
| 32 | "Turn the plane where you are slow, and do it in the same burn" (key) | CONFIRMED | p.343; p.350 | none |
| 33 | "A size alone cannot fire an engine" | CONFIRMED | p.320: selecting a motor depends only on the Δv size, "but using the motor requires a direction"; Eq. (6-1) tangential burn parallel to v; ECI = lesson convention | none |
| 34 | "Now circularize at any point of an ellipse" | CONFIRMED | lesson "Burns as vectors"; p.320 v_circle; p.321 Eq. (6-2) vector line Δv = v_final − v_trans. Drawn v_target ⊥ r, same sense (computed) | none |
| 35 | "This burn is not along the velocity. It also removes the motion along r" | CONFIRMED | computed: Δv at 122.6° from v, radial part of Δv = −radial part of v; Eq. (6-2) | none |
| 36 | "Here is a question for you. Which cross product gives that direction?" | OK-uncited | exercise; lesson grader integrates the orbit (lesson text) | none |
| 37 | "Last, the budget. A mission is designed with a fuel budget" | UNSUPPORTED (sentence 2) | p.851 (image): in the stationkeeping context, after long-term perturbation studies, "the mission may be designed with the proper fuel budget to do its task and keep the proper orbit for the designed lifetime". The narration makes it a general fact. Nominal + margin and Monte Carlo in L5: lesson L1 "Delta-v budgets", lessons/m08/L5 (percentile of total Δv for the budget): CONFIRMED | "A mission can be designed with a fuel budget that covers its task and keeps its orbit for the design lifetime." |
| 38 | "Because of the log, add the delta v first, and convert to mass once" (key) | WRONG (screen arithmetic + examiner rule) | statement follows from p.373 (product of exponentials) and the lesson. But (a) screen "1.78 × 1.54 = 2.75": 1.78 × 1.54 = 2.74, while the narration says "exactly"; (b) the caption "= exp((Δv1 + Δv2)/v_e)" under "mass ratios" shows the inverted rocket equation m0/m_f = exp(Δv/v_e), which the lesson leaves to the learner ("Invert the equation yourself") and which is the core step of drill m08 prop-mass; block 11 even says "Turn the equation around yourself" | Delete the exp caption (keep "mass ratios" and the product). Show "1.780 × 1.543 ≈ 2.746" or "1.78 × 1.54 ≈ 2.75" and say "multiply, to the ratio of the total" (drop "exactly") |
| 39 | "Here are the five ideas again, one picture each" (recap, key) | UNSUPPORTED (sentence 2) | sentences 3–6 repeat #19, #23/#24, #32, #38: CONFIRMED (p.322–323, p.330, p.343, p.350). "Every burn is an instant kick" contradicts #6 ("Real burns are not instant"); the source makes it a model valid for burns short against the period (p.499) | "A short burn is an instant kick, and its cost in mass is a log." |
| 40 | "Next, open the lesson notebook. Write the eight functions" | OK-uncited | lesson "Do it": eight functions, `gnclab check m08.L1`, D1 | none |

## Counts (40 blocks)

- CONFIRMED: 23 (1, 3, 6, 7, 10, 11, 12, 14, 15, 19, 20, 21, 23, 24, 25, 26, 28, 30, 31, 32, 33, 34, 35)
- WRONG: 2 (#18 screen subtraction and total do not match the shown inputs; #38 product 1.78 × 1.54 shown as 2.75 with "exactly", and the exp caption reveals the inverted rocket equation)
- UNSUPPORTED: 3 (#13 "That is all a transfer needs"; #37 general "A mission is designed with a fuel budget"; #39 "Every burn is an instant kick")
- OK-uncited: 12 (2, 4, 5, 8, 9, 16, 17, 22, 27, 29, 36, 40)

Total 23 + 2 + 3 + 12 = 40.

## On-screen formulas and numbers

Correct: Δv = I_sp g0 ln(m0/m_f); v_e = I_sp g0; ×1.40 per km/s; 405 / 974 / 2895 kg; v² = μ(2/r − 1/a); a = r: v_c = √(μ/r); a_t = (r1 + r2)/2; t = π√(a_t³/μ); r1 = 7000, r2 = 21000 km; top 3.08 → 4.36 km/s; t ≈ 2.3 h; Δv2 = 4.36 − 3.08 = 1.28; Δv/v_c1 against R = r2/r1; 11.94; 15.58; R = 20, r_b = 60 r1, 0.535 → 0.521; 17 → 211; law of cosines; Δv = 2v sin(Δi/2); 7.7 km/s, 1° ≈ 134 m/s; Δi = 60°: Δv = v; 1.32 / 0.76; 7.55 / 4.36 km/s; separate 1.28 + 0.76 = 2.04; combined 1.43; size √(μ/r); Δv = v_target − v; recap R > 15.58. Wrong: "9.24 − 7.55 = 1.70" and "total 2.97" (#18); "1.78 × 1.54 = 2.75" (#38).

## Examiner rule (drills m08 rocket-dv, prop-mass, hohmann-total, hohmann-tof, pure-plane-change, combined-burn; derivation D1)

One spoiler found: #38, the caption "= exp((Δv1 + Δv2)/v_e)" (inverted rocket equation; drill m08 prop-mass, lesson "Invert the equation yourself"). Not a spoiler: D1 is not shown in symbols (only vis-viva, a_t and the numeric 9.24 − 7.55, which the lesson's Read section describes in words); Eq. (6-5) not shown; the cross product is not named; Eq. (6-19), the law of cosines and Eq. (6-3) are stated in the lesson's Read section; the lesson's "Do it" case (400 km to GEO, 28.5°) and the drill shapes (GTO apogee to GEO, LEO altitudes) are not used.

## Layout and frame review (one frame at the end of each block, contact sheets; zoomed crops where needed)

- 3:11–3:44 (#17–#19): the burn-2 arrow at the top is tiny (about 0.25 units) and lies on the outer circle and the dashed ellipse; the label "2" touches the dashed ellipse. Make the speed scale larger (e.g. 0.4 units per km/s) or draw the three arrows beside the orbit, with clear space around "2".
- 3:58–4:50 (#21–#24) and recap thumbnail 3 (7:40–7:53): both curves are clipped by the x-axis. The Hohmann curve starts in the axis corner (H(5) = 0.480 = vmin) and the bi-elliptic limit ends on the axis at R = 40 (0.4795 < 0.48). Use vmin = 0.47 (or R from 6 to 36).
- 6:26–7:00 (#34–#36): the label "r" sits on the Earth disc edge, the right-angle mark overlaps the Earth outline and the ellipse, and the green v_target arrow runs along the ellipse line. Move "r" to the outside of the disc and the right-angle mark away from the ellipse.
- 7:53 (recap thumbnail 1): the m0 of the caption formula touches the x-axis of the mini plot. Add about 0.15 units of space.
- 6:15 (#33): the "Δv ∥ v" arrow is very short (about 0.3 units). It is readable but small on a phone.
- 5:42–5:54 (#30): the node sketch shows two concentric ellipses and no equator or Earth, while the narration says "where the orbit crosses the equator". Optional: label the grey ellipse "equator plane".
- Silences: 1.3 s at 2:01 between #10 and #11 (unplanned, plain → key tone), 1.2 s at 7:00 and 1.4 s at 7:29 at chapter changes; the others are the intended think pauses.
- No text below the size rules, nothing outside the frame, no overlaps beyond the items above.

## Listen check (faster-whisper small.en, full audio with word timestamps and cut clips)

- "bi-elliptic" is heard "bioliptic" in every occurrence (0:49, 3:53, 4:05, 4:30): add a PHONON_RESPELL entry.
- "Hohmann" is heard "home and" at 7:37 (recap) in the full transcription; the cut clip gives "Hohmann". Intermittent; add a respelling (the claims table proposes "Hoe-man").
- "a equals r" (2:21) was heard "it equals r" in the full run; the clip is correct. Correct in all runs: vis-viva, semi-major, Gemini, Lambert's, inclination, equilateral, circularize, Monte Carlo, specific impulse, g zero.

## Claims table

Consistent in count with the lecture (23 rows for 27 cited blocks; rows 4a, 6a, 15a, 20a cover the plain/key blocks). Row 4/5 and row 22 should drop the exp caption with #38. Row 21 should say "may be designed" (#37). Row 23 should carry the "short burn" wording (#39). The remarks on the lesson are correct where checked: Table 6-3 caption says "about 5% to 10%" (p.354), Example 6-1 goes to 6.61 ER (p.326).

## Optional points

- #6: add "§6.3, p. 321" to the cite for "same position, new velocity".
- #3: FBS §12.6 is a roll-inside-position cascade; the rate-inside-attitude split comes from the m07 L5 lesson, which is cited.
- #7: Vallado calls g "gravity" and I_sp g "exhaust velocity"; "g zero" and "effective" are the lesson's words.

## Changes 2026-12-15 (source audit)

- Sources file, "Lesson text versus book": the remark on the lesson's Example 6-1 vs 6-2
  comparison was out of date. The lesson now compares Example 6-2 (1.03 → 60 ER, about
  594 h) with a Hohmann transfer between the same two orbits (about 119 h, 3.97 km/s;
  recomputed 118.7 h, 3.966 km/s with μ = 398600.4418 km³/s², R⊕ = 6378.137 km). The note
  now says so. The lecture was not changed.
