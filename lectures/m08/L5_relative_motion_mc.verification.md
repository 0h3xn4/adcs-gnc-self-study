# Verification v1: m08.L5 "Relative motion and Monte Carlo"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m08/L5_relative_motion_mc.py (43 `say` blocks incl. `key_after`; 30 cited, 13 uncited). Render checked: lectures_v4/m08/L5.mp4 + .json (484.6 s; narration in the .json equals the .py; .py older than the render).
Claims table lectures/m08/L5_relative_motion_mc.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 24, 166, 167, 388, 389, 393, 396, 397, 400, 401, 405, 407, 408, 409, 411, 591, 757, 763, 781, 825; Hall (NASA TM-78668) pp. 1, 3, 12, 41 (p. 4 and the cover from the text layer); Hanson & Beard (NASA/TP-2010-216447) pp. 2, 3, 29, 54. Section numbers checked in the text layer (Vallado §6.8.2 starts p. 398, §6.8.3 p. 411; H&B §4.5 starts p. 28, App. A.4.1 p. 53).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_l5/chk.py: own CW closed form typed from Vallado Algorithm 48, p. 397, checked against a numerical integration of Eq. 6-61 (1e-10 m); own Φ from it; own two-burn solve, own burn sampler with the same draw order and seed, own linear covariance): n = 1.1314e-3 rad/s, period 92.56 min; 1 km on one circle: |Δv_N| = |ω×ρ| = 1.131 m/s, ρ̇_RIC = 3e-13; lower circular deputy stays at −1000 m and moves +3770 m in 0.4 orbit; loop ±500 m radial / ±1000 m in-track, closed after one orbit; 250 m above at rest: x in 250..1750 m, y only behind (−14.1 km after 1.5 orbits); tof 0.35 orbit = 32.4 min; Δv1 = (−1.366, +0.348) m/s, |Δv1| = |Δv2| = 1.410, total 2.819; burn 1 is 75.7° below the horizontal; transfer dips to −740 m; cost 5.47 (0.2 orbit) falling to 0.39 (0.9), 0.865 at 2/3 orbit; in-plane det Φ_rv = 0 at 1.000 orbit (next zero 1.407); MC 1σ in-track 70.00 m vs linear 71.18 m (−1.65 %), radial 35.77 vs 35.63; along/across std 2.78/1.23 cm/s; linear ellipse long axis −19.8° from in-track; 40-seed scatter 4.36/2.22/1.14 m (estimates 62.0..81.5 m); 0.98^150 = 4.83 %.
Conventions: the lecture uses the lesson's RIC (x = R = r_c/r_c, z = C along h_c, y = I = z × x), mean motion n, CW as ẍ − 3n²x − 2nẏ = 0, ÿ + 2nẋ = 0, z̈ + n²z = 0 = Vallado Eq. (6-61) (p. 393, RSW, ω = n). RIC sketch: R up, I right, C into the page (right-handed, correct). Shuttle LVLH sketch: +Z down, +X right, +Y out of the page (= −h; right-handed; matches Hall p. 12). Same as lessons/m08/L5_relative_motion_mc.md. The lesson's "Vallado §3.4.2, Eqs. 3-25 and 3-26" is correct: both equations are on p. 167 under §3.4.2 "Rotating Transformations"; §3.4.3 starts after Eq. (3-27) on the same page.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module eight, lesson five. In nineteen seventy eight, a NASA report" | WRONG (visual, not the words) | Cover: TM-78668, February 1978. p.1 (image): in Gemini/Apollo the target suffered plume impingement from the chaser's jets during the braking sequence. p.3 (image): Orbiter ≈ 180,000 lb, "an order of magnitude heavier" than the 18,000 lb LDEF; simulations showed the momentum transfer "can be significant" with the Gemini/Apollo direct approach. All spoken claims CONFIRMED. But the plume arrows grow from a box labelled "Orbiter" onto a box labelled "LDEF" during sentence 3 (Gemini/Apollo), next to the caption "Gemini, Apollo: the braking plume hit the target". The screen shows an Orbiter plume hitting LDEF as a past event; that was only simulated | Grow the plume at sentence 5 ("Simulations showed ...") together with the wiggle, and add a small label "simulated" near the plume; or keep the plume at sentence 3 but label the boxes "chaser" / "target" |
| 2 | "One answer was the R bar approach, from below the target" | CONFIRMED | p.4 (text): R-bar approach is one solution of several studied; orbital mechanics forces brake the final closing velocity. p.41 (image): station keeping on R-bar 1000 ft below LDEF; Orbiter in the lower orbit | none |
| 3 | "This is Module eight, lesson five, the last lesson of the module" | CONFIRMED | course map / gnclab/content/m08.py: five lessons, L4 = batch least-squares OD; lesson: `gnclab next` leads to the project and the exam | none |
| 4 | "First, a short look back. The state transition matrix carries a small error" | CONFIRMED | p.763 Eq. (10-16) A = HΦ, Φ relates the state errors at t to those at t₀; p.757 (§10.3 header) Eq. (10-14) and P = (AᵀWA)⁻¹, accurate "only if" the models match reality | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals; match the lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Rendezvous happens close to a target, the chief" | CONFIRMED | p.388: equations of motion between two close-orbiting satellites, target and interceptor; lesson: chief/deputy, frame turns with the chief's orbit | none |
| 8 | "This module calls it RIC. R points radially, away from the Earth" | CONFIRMED | p.389 Fig. 6-25 and text: R along the position vector, W normal to the orbit plane, S along the velocity only for circular orbits; lesson RIC = RSW. Screen labels correct | none |
| 9 | "Here is the trap. The Shuttle's frame put plus Z toward the Earth" | CONFIRMED | Hall p.12 (image): +Z to the centre of the Earth, +Y opposite h, +X in the direction of travel. Vallado p.389 footnote: CW geometry has R and S switched and S opposite to the motion; "several signs change" | none |
| 10 | "Now the velocity. The frame turns with omega, the chief's h over r squared" | CONFIRMED | p.24 Eq. (1-18) h = r²ν̇; p.167 Eq. (3-25) v_inertial = v_rot + ω×r_rot (+ v_org), §3.4.2 (see Conventions). Screen ρ̇_RIC = ρ̇_N − ω×ρ = lesson | none |
| 11 | "Two satellites share one circular orbit, one kilometer apart" | OK-uncited | question | none |
| 12 | "Let's compute it. The inertial velocities differ by one point one three" | OK-uncited | computed: 1.131 → 1.13, 1.131 → 1.13, ρ̇_RIC = 3e-13 → 0 | none |
| 13 | "Forget omega cross rho, and you are off by about one meter per second" (key) | CONFIRMED | lesson: "most common bug", about 1 m/s at 1 km in LEO; computed 1.13 m/s | none |
| 14 | "Now the motion. Linearize the deputy's two body motion" | CONFIRMED | p.393: circular target (ω̇ = 0); p.411 assumptions 1, 4, 5: within a few kilometers, circular target, no external forces. n = √(μ/a³) = lesson | none |
| 15 | "You get the CW equations, also called Hill's equations" | CONFIRMED | p.393 Eq. (6-61) (= screen with ω = n); in the f_x equation the 2ωẏ term is the Coriolis term (lesson: the 2n terms); p.396: z equation uncoupled, simple harmonic oscillator | none |
| 16 | "The equations are linear, and they do not change with time" | CONFIRMED | lesson (linear, time-invariant, x = Φx₀, Φ = e^{At}); pp.396–397 Algorithm 48: closed form in sin ωt, cos ωt. Empty 6×6 grid, row 1 = x (radial): correct | none |
| 17 | "Here is a question for you. A deputy flies on a circular orbit, one kilometer below" | OK-uncited | question | none |
| 18 | "It moves ahead. The lower orbit has the shorter period" | CONFIRMED | p.401: higher satellite moves backward (longer period), lower moves forward; p.407 trend 1; Hall p.41: lower Orbiter has the faster rate and moves ahead. Computed path ahead, stays at −1 km | none |
| 19 | "Give it a different start, and the deputy loops around the chief instead" | CONFIRMED | p.400 Eq. (6-64): x_m²/C² + y_m²/4C² = 1, 2C in y, C in x; p.405: center on the target when y₀ = 2ẋ₀/ω (computed y₀ = 1000 = 2ẋ₀/n). ±1 km / ±0.5 km and closure computed | none |
| 20 | "In general, the in track position also has a term that grows with time" | CONFIRMED | p.396: the term multiplied by time in y is the drift; p.407 trend 4: one ẏ₀ value stops the drift (not shown in the lecture). Drift picture (250 m above, at rest) computed: behind only | none |
| 21 | "Without that one condition, the deputy drifts away" (key) | CONFIRMED | p.407 trends 1, 2, 4 | none |
| 22 | "Now a rendezvous. The deputy waits three kilometers behind the chief" | OK-uncited | computed: 0.35 orbit = 32.4 min → "32 min" | none |
| 23 | "Split Phi into three by three blocks" | CONFIRMED | lesson (blocks, r_f = Φ_rr r₀ + Φ_rv v₀⁺, Δv₁ = v₀⁺ − v₀, burn 2 cancels the arrival velocity); pp.408–409: solve Algorithm 48 for the initial velocity (Vallado targets the origin, the lecture a point 200 m behind: same method) | none |
| 24 | "Let's compute it. The first burn is one point four one" | OK-uncited | computed: 1.410 → 1.41 (both), total 2.819 → 2.82 (1.41 + 1.41 = 2.82 adds up); radial −1.366 of 1.410 = "mostly downward" | none |
| 25 | "Time for a quick check. Give the transfer more time" | OK-uncited | question | none |
| 26 | "Less, in this example. With two thirds of an orbit" | CONFIRMED | computed: cost falls monotonically 0.2→0.9 orbit, 0.865 at 2/3 → "0.86 m/s", "under one"; lesson: some flight times make Φ_rv singular, one is a full orbit (computed det = 0 at 1.000 orbit) | none (optional: the 3-D Φ_rv is also singular at half an orbit through its cross-track entry sin(nt)/n; the plotted in-plane cost passes 0.5 orbit smoothly. Say "for in-plane targeting" or leave as is) |
| 27 | "So targeting is one linear solve" (key) | CONFIRMED | lesson | none |
| 28 | "No thruster gives exactly the commanded delta v" | CONFIRMED | p.591: firings are finite, ignition and tail-off diverge from the commanded behaviour, "the thrust profile is never ideal" | none |
| 29 | "This lesson models two independent errors" | CONFIRMED | lesson error model (magnitude (1+ε), pointing a e₁ + b e₂ ⊥ Δv). Screen = lesson | none |
| 30 | "Let's sample it. Two percent in size and half a degree in pointing" | OK-uncited | computed: std along 2.78 cm/s (≈ 2 % × 1.41), in-plane across 1.23 cm/s (≈ 0.5° × 1.41): stretched along, spread sideways | none |
| 31 | "In plain words, each dot is one possible burn" | CONFIRMED | lesson: a Monte Carlo samples the errors, runs the simulation many times and computes statistics | none (optional: screen "fly each one, then count" → "fly each one, then compute statistics", to match the narration) |
| 32 | "Because the CW model is linear, one matrix, Phi r v" | CONFIRMED | lesson (maps exactly through Φ_rv); p.781 Eq. (10-29) P = ΦPΦᵀ + Q; p.825 §10.8.4 propagating the error covariance | none |
| 33 | "Before I show it. Which way does the arrival miss spread the most?" | OK-uncited | question | none |
| 34 | "Mostly in track. Here are the two thousand misses" | OK-uncited | computed: 70.00 → 70, 71.18 → 71, −1.65 % ("within two percent"; 1.4 % at the shown precision); radial 36: mostly in-track; ellipse orientation −19.8° matches the cloud | none |
| 35 | "Use both. The linear result checks the Monte Carlo" (key) | CONFIRMED | lesson | none |
| 36 | "Monte Carlo results are random too" | CONFIRMED | H&B p.2: the Monte Carlo answer is not exact, it carries a standard error; 40-seed scatter computed | none |
| 37 | "With a hundred runs, the estimates scatter by about four meters" | CONFIRMED | H&B pp.2–3: accuracy grows as √N, "four times as many samples" to double it (stated for the mean; the computed 4.36/2.22/1.14 m shows the same rate for the σ estimate) | none |
| 38 | "Now failures. Say no run fails" | OK-uncited | question | none |
| 39 | "No. If the true failure rate is p, all N runs still succeed" | CONFIRMED | H&B p.54 Eq. (26) P(0|N,p) = (1−p)^N; computed 0.98^150 = 4.83 % → "4.8 %", "about five percent" | none |
| 40 | "So clean runs only bound the failure rate, at a stated confidence" | CONFIRMED | H&B p.54: p_10% is the upper bound given a 10 % consumer risk; lesson gives the rule, drill uses it | none |
| 41 | "And always fix and record the seed" (key) | CONFIRMED | H&B p.29 (§4.5): the entire sequence can be regenerated if the seed is reused; lesson: fix and record, repeatable, reviewable | none |
| 42 | "Here are the five ideas. State your axes, and subtract omega cross rho" (recap, key) | UNSUPPORTED (sentence 3) | "A lower deputy moves ahead, and it drifts unless one condition holds": the recap drops "circular". Block 18 and the sources (p.401, p.407 trend 1: "will tend to drift ahead") hold for a lower circular orbit; a lower deputy that meets the condition (p.407 trend 4) does not move ahead, so the sentence contradicts itself. Other sentences repeat #9/#10, #23/#27, #32/#35, #37: CONFIRMED | "A deputy on a lower circular orbit moves ahead. And any deputy drifts unless one condition holds." |
| 43 | "Next, open the lesson notebook. Write the seven functions" | OK-uncited | lesson: seven functions, `gnclab check m08.L5`, four motions in the explorer, D7 and D8 | none |

## Counts (43 blocks)

- CONFIRMED: 28 (2, 3, 4, 7, 8, 9, 10, 13, 14, 15, 16, 18, 19, 20, 21, 23, 26, 27, 28, 29, 31, 32, 35, 36, 37, 39, 40, 41)
- WRONG: 1 (#1 plume from "Orbiter" onto "LDEF" shown with the Gemini/Apollo sentence)
- UNSUPPORTED: 1 (#42 "A lower deputy moves ahead" without "circular")
- OK-uncited: 13 (5, 6, 11, 12, 17, 22, 24, 25, 30, 33, 34, 38, 43)

Total 28 + 1 + 1 + 13 = 43.

## On-screen formulas and numbers

All correct: ρ = r_d − r_c; ω = h_c/r_c²; ρ̇_RIC = ρ̇_N − ω×ρ; 1.13, 1.13, 0; n = √(μ/a³); CW equations (Eq. 6-61, ω = n) with the 2n terms marked as Coriolis; x = Φx₀, Φ = e^{At}; −1 km tick; ±1 km / ±0.5 km; Φ blocks, r_f = Φ_rr r₀ + Φ_rv v₀⁺, Δv₁ = v₀⁺ − v₀; 32 min; 1.41 + 1.41 = 2.82 m/s; burn arrows (burn 1 down and forward, burn 2 down and back = −v_f); cost axes 0.2–0.9 orbit, 0–6 m/s, curve inside the frame; 2/3 orbit 0.86 m/s; error model; 5 cm/s scale; δr_f = Φ_rv δv₀, P_miss = Φ_rv P_Δv Φ_rvᵀ; 100 m scale (equal scales); MC 70 m, linear 71 m; ±4.4, ±2.2, ±1.1 m on a 60–80 m axis (all estimates inside 62–82 m); P(0 fail) = (1−p)^N, p = 2 %, N = 150: 4.8 %; 5 % line. Every spoken slope or comparison matches the plotted axes: cost falls with flight time; the scatter halves per 4× runs; the miss spreads most in-track; the lower deputy moves to +I.

## Examiner rule (drills m08.cw: phasing-drift, cross-track; m08.monte-carlo: zero-fail, mc-std-err, exec-sigma; derivations D7, D8)

No spoiler found. Not shown or spoken: any element of Φ or x(t) (D7: empty grid, "radial row: D7"); the ẏ₀ condition (D8: "one condition on ẏ₀ removes it: D8"; the closed loop starts at x₀ = 0 with no start velocity shown, the drift case starts at rest); the circular relative rate −3/2 n x and the drift per orbit (the lower-orbit and drift plots carry no in-track ticks and no time); the cross-track solution; P_Δv or its trace (exec-sigma); the binomial standard error (mc-std-err); the N formula or ln/rule-of-three (zero-fail). The (1−p)^N plot with a 5 % line and p = 2 % shows the same inequality the lesson's Read section states; p = 2 % is not in the zero-fail drill pool. No screen is one substitution away from D7, D8 or a drill answer.

## Claims table

33 rows (cited blocks plus computed rows); content consistent with the lecture. Row 33 (recap) needs the "circular" qualifier with #42. Row 1 should say that the screen plume is the simulated case (with the #1 fix). It lists Vallado §10.3 for pp. 756–757: correct (page header), although the text layer tags p. 757 as §10.2.2.

## Frame review (one frame at the end of each block, contact sheets, full-resolution crops)

- 0–25 s (#1): plume arrows on the Orbiter/LDEF sketch during the Gemini/Apollo sentence (see #1).
- 136–167 s (#11–#13): the label "deputy" touches the grey orbit arc at its top-left letter ("d"). Move it 0.15 lower (buff 0.4) or to the left of the dot.
- 420–442 s (#39–#40): beyond N ≈ 200 the (1−p)^N curve (below 2 %) lies on the N axis; not clipped, but it merges with the axis. Optional: end the curve at N = 250 or raise the plot.
- 285–315 s (#25–#27): the axes cross at 0.2 orbit, not 0, and the origin has no label. Optional: tick "0.2" at the origin.
- No other overlap, clipped or tiny text found; the .json has no visual findings and no style warnings. Long silences (2.6–3.6 s) are only the planned question pauses; no 1.3–1.5 s gap between recap blocks.

## Listen check (faster-whisper small.en, clips cut from the mp4)

- "Phi r v" is heard as "V R V" in #26 (299–306 s) and #32 (352–360 s); in #23 "phi r v" is heard correctly. Report for PHONON_RESPELL: the "Fee" respelling fails before "r v" in these sentences (for example "Fee, r v" or "the Phi r v block").
- "in track" heard as "intract" in #36 (398–403 s); heard correctly elsewhere. Low priority.
- "Clohessy" (#9, 118–122 s) transcribed "Chlohesi": a rare name, so the transcript cannot judge it; a human should listen once.
- "Simulations" (#1) is heard correctly when cut alone ("simulation showed"); "brakes" → "breaks" is a homophone. LDEF, Coriolis, Hill's, Monte Carlo, linearize, secular, sigma: heard correctly.

## Changes 2026-12-15 (source audit)

- SRC-V07-05: D7 slide ("Its radial row is your derivation, D seven"): on-screen citation
  "lesson m08 L5; Vallado §6.8.1" (was "pp. 396–397 (Algorithm 48)"; p. 397 prints x(t)).
  D8 slide and its key block: "Vallado §6.8.1; §6.8.2; lesson m08 L5" and "lesson m08 L5;
  Vallado §6.8.2" (was p. 396 / p. 407; p. 407, item 4, prints the condition). Pages stay in
  the sources table (rows 13, 16, 17).
- "Actual motor firings are not ideal" (chapter on errors): citation corrected to Vallado
  §8.6.5, p. 591 (was §8.6.4). p. 591 lies in §8.6.5 "Other Perturbations" (starts p. 584;
  §8.6.4 is "Solar-Radiation Pressure", pp. 578–583; §8.7 starts lower on p. 591); checked in
  the text layer and the table of contents. Sources row 22 updated.
