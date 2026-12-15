# Verification v1: m04.L2 "Secular J2 effects and Sun-synchronous orbits"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m04/L2_secular_j2.py (51 `say` blocks incl. `key_after`; 33 cited, 18 uncited). Render: scratchpad lectures_v4/m04/L2.mp4 (497.7 s, 51 narration clips).
Claims table lectures/m04/L2_secular_j2.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 521, 547, 614, 615, 616, 647, 649, 651, 652, 655, 656, 658, 659, 660, 661, 662, 714, 715, 726, 862, 863, 864, 865, 866, 867. Text layer: Vallado p. 724 (start of §9.10).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad m04l2v/chk.py, chk2.py: own closed-form J2 gradient checked by central differences, not the lecture's complex step; own two-body + J2 integration, DOP853, rtol 1e-11, 20 days, 40001 samples; own node rate typed from Eq. 9-37, own ω̇ from Eq. 9-39, own Sun-synchronous root from Eq. 11-14): lesson R̄ = Eq. (9-36) with n²a³ = μ (numeric, two cases); Lagrange route = Eq. (9-37); T = 92.56 min, 15.56 orbits/day; osculating a swing day 1 = 11.99 km → "12 km"; 31 maxima of a in one day = 1.99 per orbit ("twice per orbit"); orbit averages of a: ptp 46 m ("on average, it does not move"); node drop in day 1 = 5.00°; 20-day fit −5.02 → "−5.0 °/day"; Eq. (9-37) at 400 km, 51.6°: −5.00 °/day, one turn 71.97 → "72 days"; wrapped Ω jumps once, at day 7.97; unwrapped Ω from 40° to −60.5° (inside the −70…50 axis); ripple 0.05°; |Ω̇| max 8.05 °/day, zero at 90°; Sun rate 1.99106385e-7 rad/s = 0.98565 °/day; Sun-synchronous i: 96.67° (300 km), 97.03° (400 km → "≈ 97°"), 98.60° (800 km → "98.6°"), 100.42° (1200 km), monotone; Ω̇ at i_ss+1° = 1.12 > 0.986 > 0.85 at i_ss−1°; critical i = 63.435°, 116.565° (= arcsin 2/√5); ω̇ at 400 km: max 16.1, min −4.0 °/day; 5 cos² 45° − 1 = 1.5 > 0; lesson ω̇ and Ṁ forms equal Eqs. (9-39), (9-41) numerically; quarter-orbit fits over 200 start phases: −1.12 … −8.92 °/day (the lecture's 40 phases give the same extremes); J2 radial pull at 500 km inward at the equator, outward at the pole.
Conventions: the lecture uses the lesson's: a = +∇U, U_J2 = −(μ/r)J2(R/r)²P2, R̄ = μJ2R²(2 − 3 sin² i)/(4a³η³) (= Vallado Eq. 9-36), Lagrange equation for Ω as printed on p. 649, ω̇ and Ṁ in the lesson form of Eqs. (9-39), (9-41), Ω̇_⊙ = 360°/365.2422 days (p. 863), Ω positive eastward. Same as lessons/m04/L2_secular_j2.md and gnclab/content/m04.py. No lesson-versus-book disagreement found.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson two of Module four. Canada launched the Radarsat satellite" | CONFIRMED | p.864 (Example 11-2): the Canadian government launched RADARSAT to monitor the motion of the polar icecap; a Sun-synchronous orbit was selected; p.862: constant orientation towards the Sun over time; p.863: line of nodes keeps a constant angular separation from the Sun. Sketch labelled "top view · sketch"; node kept at a fixed angle to the Sun line (code) | none |
| 2 | "Nobody steers that plane around. The Earth's bulge turns it" | UNSUPPORTED (sentence 1) | p.863: for low orbits the dominant secular motion of Ω comes from J2; design the orbit so the rate matches the Sun: CONFIRMED. But p.866 says periodic orbit-adjustment burns are required to keep the node–Sun angle, and block #32 tells the learner that operators burn. "Nobody steers that plane" is stronger than the source and contradicts #32 | "No engine drives that turn. The Earth's bulge turns the plane, if you pick the right inclination. Today you see how." |
| 3 | "This is Module four, lesson two. Lesson one gave you the J two force" | OK-uncited | course map; m04 L1 = Cowell and J2, L3 = drag (gnclab/content/m04.py) | none |
| 4 | "First, a short look back. J two pulls inward over the equator" | CONFIRMED | sentence 1: computed in L1 and here (radial pull inward at the equator, outward at the pole); p.521: total energy constant for conservative forces; p.655: total energy constant, two-body a varies only periodically; Eq. (9-43) h cos i constant (polar-axis component of h). Thumbnails a_J2 = ∇U_J2, "E constant", "h_z constant" match | none (optional: the cited pp. 521/547 do not state the inward/outward pattern; say "In lesson one, we computed that J two pulls…") |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals; match the lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Take the position and velocity at one instant" | CONFIRMED | p.616: position and velocity at an instant define the osculating elements with the two-body techniques; the osculating ellipse is the two-body orbit the satellite would follow if the perturbing forces were "suddenly removed". Screen text matches | none |
| 8 | "The name comes from the Latin word for kiss" (plain) | CONFIRMED | p.616: from a Latin word meaning "to kiss"; the osculating orbit touches the trajectory at that instant; each point has its own osculating elements | none |
| 9 | "Let's integrate a real case. Four hundred kilometers up, at fifty one point six degrees" | WRONG (citation on screen) | p.726 Table 9-4: ISS (ZARYA) 406 × 392 km, 51.6°: CONFIRMED. But p.726 is in §9.10 "Summary of Perturbation Effects" (page header "9.10"; §9.10 starts on p.724), not §9.9.3 | cite "Vallado §9.10, p. 726, Table 9-4" |
| 10 | "The semi-major axis swings by about twelve kilometers, twice per orbit" | OK-uncited | computed: swing 11.99 km, 1.99 maxima per orbit, orbit averages within 46 m; node −5.00° in day 1. Screen "swings 12 km / no drift", "drifts / 5° per day" match | none |
| 11 | "The orbit textbook sorts the changes into three kinds" | CONFIRMED | pp.614–615: secular (linear or a power of time, unbounded error growth), short-periodic (order of the period or less), long-periodic (one or two orders longer; node and perigee, a few weeks to a month or more); p.662: typical fundamental long period 20–60 days. Sketch labelled "sketch" | none |
| 12 | "Mean elements average the short period wiggles away" | CONFIRMED | p.616: averaged, relatively smoothly varying, do not chase the short-periodic variations, most useful for long-range mission planning | none |
| 13 | "Time for a quick check. Which kind of term ruins a long prediction?" | OK-uncited | question | none |
| 14 | "The secular one. An error in a secular rate grows without bound" | CONFIRMED | p.615: errors in secular terms produce unbounded error growth; periodic terms repeat (bounded) | none |
| 15 | "Osculating elements wiggle. Mean elements show the steady drift" (key) | CONFIRMED | p.616 | none |
| 16 | "Why does the node drift? The bulge adds a pull toward the equator" | CONFIRMED | pp.658–659: the added attraction of the equatorial bulge gives a force component toward the equator; the satellite reaches the node short of the spherical-Earth crossing. Sketch labelled "sketch, effect exaggerated"; arrows point to the equator | none |
| 17 | "Before I show it. Where does it cross the equator now?" | OK-uncited | question | none |
| 18 | "Early. It reaches the equator before the point it would reach over a round Earth" | UNSUPPORTED (sentence 2 scope) | p.659 (image): crossing short of the spherical-Earth point; regression of the node "for direct orbits"; plane counter-rotates about the polar axis; behaves like a spinning top (Fig. 9-3): CONFIRMED. But "Orbit after orbit, the node slides backward, to the west" is said without the prograde condition; block #21 then shows retrograde nodes moving east | "Orbit after orbit, the node of a prograde orbit like ours slides backward, to the west." |
| 19 | "Now average the J two potential over one orbit" | CONFIRMED | p.649 Eq. (9-36) (average over M; on screen in the lesson's rearranged form, equal numerically); p.662: ȧ needs ∂R/∂M only, so no secular a; pp.655–656 Eqs. (9-43), (9-44): no secular i and e; screen (da/dt)sec = (de/dt)sec = (di/dt)sec = 0 is printed on p.656 | none |
| 20 | "Three angles do drift. The node, the argument of perigee, and the mean anomaly" | CONFIRMED | p.647: zonal harmonics cause secular motion in node, argument of perigee and mean anomaly; p.649: Lagrange VOP equation for Ω (screen formula identical, η = √(1−e²)). Points to D3 without the result | none |
| 21 | "Let's compute this rate at four hundred kilometers, for every inclination" | CONFIRMED | p.660 Fig. 9-4: negative below 90°, positive above, zero at exactly 90°; p.656: polar orbit lies in a fixed plane. Curve recomputed (Eq. 9-37) | none (layout: see below, the polar dot is not drawn) |
| 22 | "Our space station orbit sits here. Its plane turns about five degrees per day" | WRONG (screen does not match narration) | numbers correct (−5.0 °/day, 72 days; lesson "about 70 days"). But the ISS dot is never visible: `self.play(FadeIn(iss), Indicate(iss, …))` on one mobject leaves it transparent (checked at 224.3, 225.0, 226.5, 231.6 s, full resolution). "Sits here" points at nothing | play `FadeIn(iss)` first, then `Indicate(iss)` in a second `play` (line 1006; same fix for `polar`, line 995). Optional: say "about seventy two days" or show "≈ 70 days" so voice and screen agree |
| 23 | "On average, J two leaves a, e and i alone. It turns the node and the perigee" (key) | CONFIRMED | p.647; p.656 | none |
| 24 | "Now use this drift on purpose. The Earth goes once around the Sun in a year" | CONFIRMED | p.863: 360° in 365.2421897 days, 0.98564736 °/day, 1.991063853e-7 rad/s; eastward follows from Ω̇ > 0 with Ω measured eastward. Screen 360°/365.2422 days = 0.9856 °/day correct | none |
| 25 | "A plane that stays fixed in space meets the Sun at a different angle each season" | OK-uncited | computed geometry: Earth moves 90° in the animation (30° → 120°), node fixed | none |
| 26 | "Now match the node rate to the Sun's rate" | CONFIRMED | p.863; p.862 | none |
| 27 | "Before I show it. Must this node move east, or west?" | OK-uncited | question | none |
| 28 | "East, with the Sun. So the node rate must be positive" | CONFIRMED | p.863 Eq. (11-14) (cos i < 0); p.660 Fig. 9-4. Dot "i ≈ 97°" = 97.03° (computed) | none |
| 29 | "Across this range of low orbits, the inclination is about ninety seven to one hundred degrees" | CONFIRMED | p.863 Eq. (11-14) (image); p.865 Example 11-2: 98.6° at 800 km, e = 0 (image). Computed 96.7–100.4° over 300–1200 km ("about"); points to D4 without cos i | none |
| 30 | "Then the satellite crosses the equator at the same local time, day after day" | CONFIRMED | p.864 Fig. 11-11 caption: named by the time of the ascending node; an 0800 orbit reaches the node at 8:00 a.m. local time. Sketch: node 60° (4 h) before the Sun direction, on the day side | none |
| 31 | "That gives the solar cells a steady supply of sunlight" | CONFIRMED | p.862: constant source of solar radiation for the solar cells; a certain viewing condition when observing the Earth | none |
| 32 | "The match does not hold by itself. The node rate is most sensitive to the inclination" | CONFIRMED | p.865: particularly sensitive to i, more than to a and e (Eq. 11-17 on p.866); p.866: primary inclination drift caused by the Sun; periodic burns required; W-axis impulse changes i; extra −Δi so the node drifts back; p.867: window Ω0 ± ΔΩ, node drifts from one end to the other. Drift sketch labelled "sketch" | none |
| 33 | "Time for a quick check. Your inclination is a little too high" | OK-uncited | question | none |
| 34 | "East. A higher inclination gives a faster eastward node" | CONFIRMED | p.866 Eq. (11-17): ΔΩ̇ = (3/2) n (R/p)² J2 sin i Δi > 0 for Δi > 0; computed 1.12 vs 0.986 °/day | none |
| 35 | "Sun synchronous orbits are retrograde. J two turns the node east" (key) | CONFIRMED | p.863 Eq. (11-14) | none |
| 36 | "The perigee drifts too. Its rate carries the factor five cos squared i, minus one" | CONFIRMED | p.651 Eq. (9-39) = ¾ n J2 (R/p)² (5 cos² i − 1); p.652 Eq. (9-41) = the J2 part of Ṁ, so Ṁ = n[1 + ¾ J2 (R/p)² η (3 cos² i − 1)]; both checked symbolically and numerically; p = a(1 − e²) | none |
| 37 | "Before I show it. At which inclination does the perigee stop turning?" | OK-uncited | question | none |
| 38 | "Where five cos squared i equals one. That happens at sixty three point four degrees" | CONFIRMED | p.660: 63.4° (sin i = 2/√5) and 116.6°. Curve (Eq. 9-39, 400 km) recomputed | none |
| 39 | "Here is what that means. At forty five degrees, the long axis of the orbit turns" | CONFIRMED | pp.660–661 Fig. 9-5 (apsidal rotation); Eq. (9-39) nonzero at 45°, zero at 63.4°. Labelled "sketch, rate exaggerated" | none |
| 40 | "The Soviet Union used this for its Molniya communication orbits" | CONFIRMED | pp.714–715: Former Soviet Union, communications over its northern landmass, inclination near the critical inclination, apogee over the country for long periods; p.726: e = 0.69 ("very eccentric"). The book ties the long dwell to the eccentricity; "near the critical inclination, it can stay there" also needs p.660 (ω̇ = 0) | none (optional: add "§9.6.1, p. 660" to the cite; screen "i ≈ 63.4°" could read "i near 63.4°", Table 9-4 lists 64.8°) |
| 41 | "At the critical inclination, J two does not turn the perigee" (key) | CONFIRMED | p.660 | none |
| 42 | "In the notebook, you measure these rates yourself" | OK-uncited | lesson "Measuring a secular rate"; computed wrapped Ω (one jump at day 7.97) | none (optional: the 0.05° ripple is invisible at this scale while the narration says "they wiggle") |
| 43 | "How do you get one clean rate out of this?" | OK-uncited | question | none |
| 44 | "Two steps. First, unwrap the angle, so it is continuous" | CONFIRMED | lesson method; p.614 (secular change linear in time); p.660 Ω = Ω0 + Ω̇Δt. Fit −5.02 → "−5.0 °/day" | none |
| 45 | "Time for a quick check. You fit over just a quarter of an orbit" | OK-uncited | question | none |
| 46 | "No. The wiggle has not averaged out yet" | OK-uncited | computed: quarter-orbit fits −1.12 … −8.92 °/day (independent of the phase sampling); 20-day fit −5.0. Spoken numbers match the screen | none |
| 47 | "Unwrap the angle. Then fit one straight line, over many orbits" (key) | OK-uncited | lesson method | none |
| 48 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 49 | "Osculating elements wiggle, mean elements show the drift" (recap, key) | CONFIRMED | p.616; p.660 Fig. 9-4; p.863. Thumbnails match | none |
| 50 | "At the critical inclination, the perigee stays put" (recap, key) | CONFIRMED | p.660; lesson method. Thumbnails "i = 63.4°: ω̇ = 0", "unwrap, fit a line" match | none |
| 51 | "Next, open the lesson notebook. Write the three functions" | OK-uncited | instruction; lesson: three functions, `gnclab check m04.L2`, D3–D5, frozen-orbit section | none |

## Counts (51 blocks)

- CONFIRMED: 30 (1, 4, 7, 8, 11, 12, 14, 15, 16, 19, 20, 21, 23, 24, 26, 28, 29, 30, 31, 32, 34, 35, 36, 38, 39, 40, 41, 44, 49, 50)
- WRONG: 2 (#9 citation §9.9.3 for a §9.10 table; #22 "sits here" with no ISS dot on screen)
- UNSUPPORTED: 2 (#2 "Nobody steers that plane"; #18 westward node without "prograde")
- OK-uncited: 17 (3, 5, 6, 10, 13, 17, 25, 27, 33, 37, 42, 43, 45, 46, 47, 48, 51)

Total 30 + 2 + 2 + 17 = 51.

## On-screen formulas and numbers

All correct: R̄ = μJ2R²/(4a³η³)(2 − 3 sin² i), η = √(1 − e²) (= Eq. 9-36); (da/dt)sec = (de/dt)sec = (di/dt)sec = 0 (p.656); Ω̇ = ∂R̄/∂i /(n a² η sin i) (p.649); ω̇ = ¾ n J2 (R/p)² (5 cos² i − 1) (Eq. 9-39); Ṁ = n[1 + ¾ J2 (R/p)² η (3 cos² i − 1)] (n + Eq. 9-41); p = a(1 − e²); Ω̇_⊙ = 360°/365.2422 days = 0.9856 °/day; "swings 12 km", "5° per day"; "51.6°: −5.0 °/day", "one turn ≈ 72 days"; "i ≈ 97°"; "800 km: 98.6°"; y ticks 97/100 over 300–1200 km; 5 cos² i = 1, i = 63.4°, 116.6°; "i ≈ 63.4°"; "fit: −5.0 °/day"; "quarter orbit: −1.1 … −8.9 °/day", "20 days: −5.0 °/day"; wrapped 0…360° with one jump at day 8. Plot axes (±9 °/day, −6…18 °/day, −70…50°) contain the curves.

## Frame review (frame at the end of every block, 1 frame/s over the moving passages 3–20 s, 176–183 s, 247–263 s, 378–387 s, full 1920×1080 at 182.7, 224–232, 278.6, 310.4, 400.0 s)

- 211–238 s (#21–#23): the polar dot (P(90, 0)) and the ISS dot (P(51.6, −5.0)) are never visible. Cause: FadeIn and Indicate of the same mobject in one `play` (lines 995, 1006). Fix: two separate `play` calls.
- 178–197 s (#18 end and on): the "h" label stays at the start position, about 1.6 units right of the h arrow, which has turned to the left. Fix: make the label follow the tip (`always_redraw`), or fade it out before the turn.
- 270–293 s (#28): the orange Sun-rate line has no label (optional: "Sun" as in the zoomed plot of #33).
- 422–455 s (#44–#46): the unwrapped Ω curve lies exactly under the yellow fit line (ripple 0.05°), so "1 · unwrap" shows no separate curve (optional: draw the unwrapped curve alone first and hold it, then the fit). MathTex "−5.0" after "fit:", "20 days:" and "…" renders as a binary minus with a gap ("– 5.0") (optional: `{-}5.0`). The two red quarter-orbit segments cross each other in mid-plot (optional).
- No clipped text, no text below the size minimums, no labels touching objects found elsewhere. Intro, Sun-angle, h-precession and apsides animations match the narration.

## Audio (listen check with faster-whisper small.en on blocks 1, 20, 21, 36, 38, 40; render audit log)

"osculating" excluded as instructed. "RADARSAT" (heard "RADAR-SAT"), "Lagrange", "Molniya", "prograde", "retrograde", "apogee", "J two", "D three" are clear. "cos" in "five cos squared i" (#36, #38) is weak: word probability 0.25–0.40, one transcription "co-squared". Suggest a PHONON_RESPELL entry for "cos" (e.g. "coz"), or say "cosine squared" (already respelled). No clipping or overlaps in the audit.

## Examiner rule (drills m04.nodal-rates, m04.sun-sync, m04.critical-frozen; derivations D3, D4, D5)

No spoiler found. Not shown or spoken: the closed form of Ω̇ (D3; only R̄ and the Lagrange equation, both in the lesson and the D3 prompt, and a computed curve like Vallado Fig. 9-4); cos i of a Sun-synchronous orbit (D4; only the lesson's 97–100° and 98.6° at 800 km, a curve without fine ticks, not to drill tolerance 0.01°); ω̇/Ω̇ (D5); the 4-minutes-per-degree node-time drift (g_ltan_drift); the frozen eccentricity (g_frozen_e). ω̇ formula and 63.4°/116.6° are at the lesson's Read level. Note: the module docstring says the lecture does not answer the check-yourself questions; it does answer questions 1 and 2, but only at the level of the lesson's Read section (no change required).

## Claims table

Consistent in count with the lecture (33 rows = 33 cited blocks). Row 6 needs §9.10 (with #9). Row 12 needs "for direct (prograde) orbits" in the narration (with #18). Row 2 needs the reworded hook (with #2). The "On-screen formulas" table lists "short-period: about one orbit", "long-period: weeks or more", "secular: grows without bound", "same sunlight on the solar cells"; the screen shows "~ one orbit", "weeks", "unbounded", "steady sunlight for the solar cells" (wording only).

## Optional points

- #4: the inward/outward J2 pattern is a computed result of L1; the cited pp. 521/547 do not state it.
- #22: "about seventy days" vs screen "≈ 72 days".
- #40: add p.660 to the cite; "i near 63.4°" on screen.
- #42: the wiggle is not visible on the 20-day wrapped plot.

## Source audit fixes (2026-12-15)

- SRC-V03-05 (block "what does not drift", about 03:07-03:21): the narration said "with h z constant, e and i cannot drift either". With a fixed, h_z = sqrt(μ a (1 − e²)) cos i fixes only (1 − e²) cos² i, one relation for two elements, so the reason was incomplete (the conclusion was right). New narration: "The mean anomaly, the node and the argument of perigee have dropped out. In the Lagrange equations, the rates of a, e and i need derivatives with respect to these three angles only. So J two cannot drift the mean a, e or i." Checked against the Lagrange planetary equations, Vallado §9.3.1, p. 626, Eq. (9-12) (text layer: da/dt has ∂R/∂M0; de/dt has ∂R/∂M0 and ∂R/∂ω; di/dt has ∂R/∂ω and ∂R/∂Ω) and Eq. (9-36), p. 649 (R̄ has a, e, i only), and p. 662 (ȧ needs ∂R/∂M only). Screen label changed from "averaged over one orbit: no mean anomaly left" to "averaged: no mean anomaly, node or perigee left" (Text 30, width 10.3 < 12.6). The (da/dt)sec = (de/dt)sec = (di/dt)sec = 0 line now appears with the last sentence (T[4]) instead of T[3]. Cite now "Vallado §9.3.1, p. 626, Eq. (9-12); §9.6.1, pp. 649, 662, Eq. (9-36)". No derivation target is shown: D3 still asks for the node rate; the zero secular rates of a, e, i were already stated in the lesson and the video. Claims row 13 and the screen table updated.
- SRC-V03-06 (block "the match does not hold by itself", about 05:14-05:30): cite "pp. 865-867" named Fig. 11-13, which is on p. 868 (text layer re-read). Now "pp. 865–868". Claims row 23 and the screen table updated.
