# Verification v1: m09.L2 "Powered descent: polynomial guidance"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

> **Change (2026-12-15, source audit, Everett & Iyer sign note):** the
> on-screen citation of #32 ("Apollo added one more target", the slide
> that announces D4) was "Malyuta Survey §3.1, p. 32, Eq. (62); Everett &
> Iyer 2020, p. 3, Eqs. (8)–(9)". Everett & Iyer's printed Eqs. 3, 4 and 9
> have sign errors (r0/r_f swapped; Eq. 9 velocity sign), and Malyuta
> Eq. (62) prints the D4 command. It is now "Malyuta Survey §3.1; Everett &
> Iyer 2020, Heritage Descent Steering Laws" (section level). For the same
> reason the citations of #19 (announces D3; was "p. 31, Eq. (60)") and #20
> (D3 label still on screen; was "pp. 31–32; … p. 3") are now at section
> level. Narration and numbers are unchanged. The claims table rows 19, 20
> and 32 and its "Lesson text versus sources" note (which wrongly called
> the Everett & Iyer signs "the opposite sign convention") are updated to
> agree with `sources/m09.md`.

Verifier: independent agent. Lecture: lectures/m09/L2_polynomial_descent.py (45 `say` blocks incl. `key_after`; 27 cited, 18 uncited). Render: scratchpad lectures_v4/m09/L2.mp4 (536.3 s = 8.9 min, "about 9 minutes" correct; 45 narration clips; rendered after the last change of the .py; every narration text matches the .py).
Claims table lectures/m09/L2_polynomial_descent.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES (own pdftoppm renders, 130 dpi): Malyuta Survey (arXiv:2108.02335v2) pp. 30, 31, 32; Everett & Iyer 2020 (NTRS 20230009339) pp. 2, 3, 4; Kraft et al. 1970 (NASA TM X-58038) printed pp. 2, 3 (PDF 8, 9); Han et al. 2024 (arXiv:2409.01465) p. 4; Mahajan & Condon 2025 (AAS 25-844) pp. 2, 6; Vallado p. 373 (§6.7, Eq. 6-42). Text layer: Vallado p. 1041 (Table D-3, μ_Moon = 4902.799 km³/s²; used only in code).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m09L2/chk.py: own E-guidance command typed from Malyuta Eq. (60), own ZEM/ZEV from Eqs. (61a)–(61b), own affine profile from the two integral conditions (exact integrals, not samples), own quadratic profile with a(t_f) = −1.2 g from three exact conditions and cross-checked against Eq. (62), own feedback flight with re-planning every 0.1 s, own Δv(t_f) search on 25–130 s with step 0.05 s and 40 001-point trapezoid integration of |a|): ZEM = (1000, 2525) m, ZEV = (60, 121) m/s, coast end (−1000, −2525) m; plan starts with a downrange command of 0 and ends tilted 33.5° (→ "34°"); planned path reaches the target, never below ground, never past the site; feedback commands differ from the plan by at most 0.018 m/s², land to < 1e-13 m; 5 m/s kick at t = 20 s: feedback lands, open-loop replay misses by 150.0 m; (1/10²)/(1/50²) = 25; quadratic profile ends at (0, +1.944) m/s² = upright, its first value equals Eq. (62); Δv minimum at 42.6 s, 130.4 m/s, peak |a| 6.04 m/s²; with |a| ≤ 5 m/s²: every t_f ≥ 46.65 s is allowed and none below, best 46.65 s, 132.6 m/s (+2.16 m/s); Δv(50 s) = 136.2 m/s; tail slope 1.620 m/s per s (120–130 s).
Conventions: the lecture uses the lesson's: vertical plane (downrange, up), uniform g = [0, −1.62] m/s², r̈ = a + g with a the thrust acceleration (Malyuta Eq. 59b), t_go = t_f − t, ZEM/ZEV as Malyuta Eqs. (61a)–(61b) (ṙ written v), J = ½∫|a|² (Everett & Iyer Eq. 5), Δv = ∫|a| dt. Same as lessons/m09/L2_polynomial_descent.md, with one exception for a_f (see "Lesson issues", item 1).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module nine, lesson two. Picture the powered descent of Apollo eleven" | CONFIRMED | Kraft p.2 (image): three operational phases, braking (for efficiency), approach (for crew visibility), landing (for manual control to touchdown); high gate = braking→approach at "approximately 7000 feet", low gate = 150 ft. Screen labels and "sketch, not to scale" match | none |
| 2 | "In the first two phases, one guidance law flew the lander" | CONFIRMED | Kraft p.2: braking guidance "based on quadratic acceleration equations", switches from braking to approach targets at t_go 60 s, the same quadratic-acceleration law is used in the approach phase; Malyuta p.32: EG and APG belong to the "polynomial guidance" family, EG affine (simpler) | none |
| 3 | "Here is where you are. Lesson one covered guidance on the way up" | OK-uncited | course map; L3 = convex descent | none |
| 4 | "Let's look back at lesson one. In a gravity turn" | UNSUPPORTED ("the best steering angle") | Han p.4 (image): gravity turn = thrust aligned with the velocity, gravity alters the flight-path angle: CONFIRMED. Mahajan & Condon p.2: Shuttle 1.94 s between PEG calls, run repetitively: CONFIRMED. p.6 Eq. (22): the linear tangent law follows only when the downrange distance is free (λ_r1 = 0); with fixed downrange the optimum is bilinear tangent (Eq. 21). The sentence states the optimum without that condition (L1 itself says "The downrange distance is free") | "In vacuum, over a flat planet, with the downrange distance free, the best steering angle has a tangent that changes linearly with time." |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives (objective 2 says "show"; "explain why" is acceptable) | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Here is the setup. A lander flies the last few kilometers above an airless body" | CONFIRMED | Malyuta p.30: PDG spans "the last few kilometers of altitude"; p.31 Eq. (59b) r̈ = g + a, g a gravitational acceleration vector, no aerodynamic term; Han p.4: flat planet model reasonable in the terminal phase. Screen r̈ = a + g, "flat ground, uniform gravity / point mass, no air" | none |
| 8 | "Here, a means the thrust acceleration" | CONFIRMED | Malyuta p.31: a = acceleration control input, g separate, no mass in Problem 59; Vallado p.373 Eq. (6-42): accumulated velocity change = time integral of the current thrust acceleration (a_thrust,i/(1 + ṁ_spec t) = thrust over current mass). Screen Δv = ∫|a| dt, "thrust = mass × a" | none |
| 9 | "Now a simple question. If you switch the engine off now" (question) | OK-uncited | question | none |
| 10 | "You coast on a ballistic arc, and the arc misses the target" | CONFIRMED | Malyuta pp.31–32 Eqs. (61a)–(61b) (images) = screen with ṙ → v; t_go = t_f − t (p.31); "zero-effort-miss and zero-effort-velocity terms" (p.32) | none |
| 11 | "Let's compute it for our example" | OK-uncited | computed: ZEM (1000, 2525) m, ZEV (60, 121) m/s, coast end 1 km past and 2.525 km below ("more than two and a half") | none |
| 12 | "Time for a quick check. Gravity sits inside ZEM and ZEV" (question) | OK-uncited | question | none |
| 13 | "No, it does not. ZEM and ZEV already contain the pull of gravity" | CONFIRMED | Malyuta p.31: Eq. (60) has no separate g, a is the control input; g enters only through (61a)–(61b). Boxes on ½g t_go² and g t_go correct | none |
| 14 | "ZEM and ZEV hold everything the guidance must correct" (key) | CONFIRMED | as #10, #13; lesson wording | none |
| 15 | "Now choose the command. You must reach the target position and velocity" | CONFIRMED | Malyuta p.31 Problem (59): min ∫aᵀa, fixed boundary values (59c); Everett & Iyer p.3 Eq. (5) J = ½∫a_cᵀa_c dτ = screen; fixed final time: Everett & Iyer p.2 ("an a-priori total burn time"). Note: Malyuta's Problem 59 lists t_f as a decision variable, so it does not support "fixed final time" | none (cite: add Everett & Iyer p. 2 for the fixed final time) |
| 16 | "Before I show it. What shape does the best command have" (question) | OK-uncited | question | none |
| 17 | "A straight line. Each axis gets an acceleration that changes linearly" | CONFIRMED | Malyuta p.32: "(60) results in an affine acceleration profile"; Everett & Iyer p.2 Eq. (1): linear profile on each Cartesian axis. Numerical check legitimate (the minimum-norm solution of the sampled problem is affine; own closed-form profile agrees) | none |
| 18 | "Integrate a straight line twice, and the position is a cubic" (plain) | CONFIRMED | calculus on the affine profile; four boundary values Malyuta Eq. (59c). See layout finding L2 (the drawn path looks straight) | none (layout L2) |
| 19 | "Now solve for the acceleration right now, and write it with ZEM and ZEV" | CONFIRMED | Malyuta p.31 Eq. (60) has the form k₁ ZEM/t_go² + k₂ ZEV/t_go; gains boxed, not shown | none |
| 20 | "This law is called E guidance. It minimizes energy, not fuel" | CONFIRMED | Malyuta p.31 "E-Guidance (EG) law (Cherry, 1964 …)"; p.32 "not fuel optimal since the cost (59a) rather penalized energy"; Everett & Iyer p.3 minimum control, not minimum fuel. "fuel: ∫|a| dt" acceptable (Δv, monotonic in propellant by the rocket equation, Vallado p.373) | none |
| 21 | "Time for a quick check. You sit at rest on the target" (question) | OK-uncited | question | none |
| 22 | "Zero. ZEM and ZEV are both zero" | OK-uncited | lesson check case; follows from the Eq. (60) form | none |
| 23 | "The minimum energy command is a straight line in time" (key) | CONFIRMED | as #17, #19 | none |
| 24 | "So far, this is a plan, computed once" | CONFIRMED | Malyuta p.31: explicit guidance "directly considering the targeting condition each time the guidance command is generated" = screen caption | none |
| 25 | "Before I show it. On the path of the plan" (question) | OK-uncited | question | none |
| 26 | "Let's fly it. The dots are the feedback commands, once per second" | CONFIRMED | computed: max difference 0.018 m/s², dots every 1 s; "tail of the same problem" and notebook task = lesson "Feedback = open loop", objective 2 | none |
| 27 | "Now the real world. At twenty seconds" | OK-uncited | computed: open-loop replay misses by 150.0 m, feedback lands on the target | none |
| 28 | "There is a price. Look at the ZEM part of the law" | CONFIRMED | Eq. (60): ZEM term ∝ t_go⁻²; computed ratio 25; "small errors give large commands" = lesson | none |
| 29 | "Apollo, under automatic guidance, did not fly its law to touchdown" | CONFIRMED | Kraft p.2: under automatic guidance a vertical descent is initiated when the time to go reaches 10 s; "Normally, a 3-ft/sec rate of descent is used throughout the vertical descent", guidance = nulling of the velocity error | none |
| 30 | "On the plan, feedback gives the same command as the plan" (key) | CONFIRMED | as #24, #26, #27 | none |
| 31 | "The straight line law has one weakness" | UNSUPPORTED ("one weakness") | Everett & Iyer p.3: a linear profile "does not allow for a constraint on the final acceleration", final pointing unconstrained, Apollo engineers saw this as a setback because final attitude constraints helped crewed missions with visibility requirements: CONFIRMED. But Malyuta p.32 names further limits of the same law (not fuel optimal; cannot handle many operational constraints), and #20 already said "not fuel". End tilt 33.5° → "34°" correct | "The straight line law has a weakness that mattered to Apollo." |
| 32 | "Apollo added one more target, the acceleration at the end" | WRONG (label) | Malyuta p.32: quadratic profile, extra DoF fixed by a(t_f) = a_f → APG, Eq. (62); Everett & Iyer p.3 Eqs. (8)–(9), a_Tf = −κ g with κ ≥ 1.0 gives a vertical attitude at cutoff: narration CONFIRMED; quartic position by calculus. The green caption "Apollo law · a_f = −1.2 g" over an upright lander names the real Apollo law with the lecture's own example value: κ = 1.2 is not in any source, and Kraft p.2 says the approach phase was targeted for attitudes that let the crew see the landing area through the forward window (not an upright end state). Also the a_f here is a THRUST acceleration (Everett & Iyer a_Tf; Malyuta's a = control input), while the lesson's D4 uses a_f as the TOTAL acceleration (Lesson issue 1) | Caption: "Apollo-type law" / "example: a_f = −1.2 g (thrust)"; optionally say once "for example, a final thrust acceleration of one point two times the pull of gravity, straight up". Same caption change in #33–#36 (same mobject) |
| 33 | "Time for a quick check. With the final acceleration added" (question) | OK-uncited | question | none |
| 34 | "Five. Position and velocity now" | OK-uncited | 2 + 3 conditions, quartic has 5 coefficients (Malyuta p.32 one extra DoF; Eq. 59c) | none |
| 35 | "Apollo flew this law in its first two phases" | CONFIRMED | Kraft p.2 (same law, braking and approach targets); Everett & Iyer p.3: Apollo guidance "slightly underperforms in payload mass carried to the surface" vs the linear law (citing their ref. 1) | none |
| 36 | "Target the final acceleration, and you choose the final attitude" (key) | CONFIRMED | Everett & Iyer p.3 | none (audio: see listen check) |
| 37 | "One number is still open, the final time" | CONFIRMED | Everett & Iyer p.4: t_go "can be handled in a wide variety of ways"; quartic Eq. (11), computed once and stepped down each cycle; loadable parameter found by simulations before flight | none |
| 38 | "Here, you search it. Look at the trade" | CONFIRMED | lesson "Choosing the time-to-go"; hover r̈ = 0 ⇒ |a| = g (Eq. 59b) and Δv = ∫|a| dt (Vallado Eq. 6-42) ⇒ g t | none |
| 39 | "Before I show it. Is there a cheapest final time" (question) | OK-uncited | question | none |
| 40 | "Let's compute the delta v of each plan for our example" | OK-uncited | computed: 42.6 s → "near forty three", 130.4 m/s, tail slope 1.620 per s = g | none (optional: "one point six two meters per second for every extra second") |
| 41 | "Now add an engine limit. Say five meters per second squared" | OK-uncited | computed: cheapest plan needs 6.04 ("about six", screen "6.0"); allowed from 46.65 s ("about forty seven", screen "47 s: 133 m/s"); +2.16 m/s ("less than three"); red band 25–46.65 s correct | none |
| 42 | "Search the final time for the least delta v, and check the limit" (key) | CONFIRMED | lesson method; Everett & Iyer p.4 (t_go found by trial in simulations) | none |
| 43 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 44 | "ZEM and ZEV are the misses of a coast, with gravity inside" (recap, key) | CONFIRMED | repeats #10, #17, #26–27, #31–32, #37–41; thumbnails match captions | none |
| 45 | "Next, open the lesson notebook. Write the five functions" | OK-uncited | lesson "Do it": five functions, `gnclab check m09.L2`, thrust-bias run; D3, D4 | none |

## Counts (45 blocks)

- CONFIRMED: 24 (1, 2, 7, 8, 10, 13, 14, 15, 17, 18, 19, 20, 23, 24, 26, 28, 29, 30, 35, 36, 37, 38, 42, 44)
- WRONG: 1 (#32 caption "Apollo law · a_f = −1.2 g": real Apollo law labelled with the lecture's example value; a_f is a thrust acceleration, unlike the lesson's D4)
- UNSUPPORTED: 2 (#4 linear tangent "best" without "downrange free"; #31 "one weakness")
- OK-uncited: 18 (3, 5, 6, 9, 11, 12, 16, 21, 22, 25, 27, 33, 34, 39, 40, 41, 43, 45)

Total 24 + 1 + 2 + 18 = 45.

## On-screen formulas and numbers

Correct (page images and own computation): r̈ = a + g (Eq. 59b); Δv = ∫|a| dt (Eq. 6-42); ZEM, ZEV (Eqs. 61a–61b), t_go = t_f − t; r = (2000, 1500) m, v = (−60, −40) m/s, t_go = 50 s, ZEM = (1000, 2525) m, ZEV = (60, 121) m/s; J = ½∫_t^{t_f}|a|² dτ (Everett & Iyer Eq. 5); r(t_f) = r_f, v(t_f) = v_f; "2000 free samples" (code); a = k₁ ZEM/t_go² + k₂ ZEV/t_go (form of Eq. 60); energy ∫|a|² ≠ fuel ∫|a|; ZEM = ZEV = 0 ⇒ a = 0; 1/t_go², ×25 at 10 s vs 50 s; t_go = 10 s vertical descent, 3 ft/s (Kraft p.2); end tilt 34°; acceleration quadratic, position quartic; 5 conditions = 5 coefficients; |a| ∼ 1/t_go²; hover |a| = g, Δv = g t; Δv(t_f) curve, "43 s: 130 m/s", "+1.62 per s", "limit 5 m/s²", "needs 6.0", "47 s: 133 m/s"; high gate ≈ 7000 ft, low gate 150 ft; recap thumbnail tan θ(t) = tan θ0 − c t (Eq. 22 form) and 1.94 s (Mahajan & Condon p.2). Only the a_f caption needs a change (#32).

## Examiner rule (drills m09.zem-zev, m09.e-guidance, m09.descent-dv; derivations D3, D4)

No spoiler found. Not shown or spoken: the two E-guidance gains (D3, g_eguid_cmd; boxed k₁, k₂ only, as in the lesson); the Apollo command (D4; neither Eq. 62 nor any first value); any numeric command at the start or the end of a profile (g_eguid_end; acceleration axes carry no numbers; the 34° end tilt is an angle of the lecture's own example, not the drill quantity); the closed-form Δv of an affine profile (g_dv_affine; Δv values come only from the plotted search); the thrust-bias result (named as a prediction only). The hover rule Δv = g t (g_hover_dv) and the general ZEM/ZEV formulas (g_zem) are shown at the same level as the lesson's Read section (no drill numbers), so they are not spoilers.

## Listen check (faster-whisper small.en, full track and isolated clips)

All technical terms heard correctly: ZEM, ZEV, E guidance ("e-guidance"), ballistic, downrange, quadratic, quartic (380.6 s, 426.4 s), coefficients, explicit guidance, delta v, D three, D four, Apollo eleven, approach, braking. One weak take:
- #36 (416.9 s, key_after): the first word "Target" was heard "Set" on the full track and "Target" with probability 0.38 in the isolated clip. A verb at the very start of a clip. Reword with the verb later, e.g. "If you target the final acceleration, you choose the final attitude." No new PHONON_RESPELL entry needed.
- #34 "fix" heard "fixed" once on the full track, "fix" (0.92) in the isolated clip: recogniser ambiguity, no change.

## Layout findings (frames at the end of all 45 blocks, plus 28 frames inside blocks: 2, 10, 14, 100, 120, 138, 160, 200, 205, 212, 228, 245, 300, 312, 316, 320, 330, 345, 360, 378, 398, 410, 440, 462, 478, 500, 510, 515 s)

No text outside the grid, no text below the size minimums, no empty frames.
- L1, 158.8–174.0 s (#13–#14): the red boxes around "+ ½g t_go²" and "+ g t_go" touch the closing parentheses of the ZEM and ZEV formulas. Use a smaller `buff` or box the terms without the closing bracket.
- L2, 208.0–220.2 s (#18): the caption "position: a cubic in t / 4 coefficients ← 4 conditions" sits over the planned path in the downrange–altitude plane, which is almost a straight line (own computation: largest distance from the chord 30 m over 2.5 km). The viewer sees a straight line labelled "cubic". Show the cubic in time (for example h(t) or x(t) against t), or mark positions at equal time steps along the path so the deceleration is visible, or caption the picture "path in space (position is cubic in t)".
- L3, 309.1–323.0 s (#27): the labels "feedback: lands on target" (upper right) and "old plan: misses by 150 m" (lower right) are 4–5 units away from the yellow and red path ends near the target, at the far left; "feedback: lands on target" sits beside the white pre-error segment. Move each label next to its own path end (or add short leader lines).
- L4, 116.5–174.0 s (#10–#14): the dashed coast arc crosses the ground 505 m (0.65 units) right of the target ring, so on a phone it looks as if the coast nearly hits the target while the narration says "the arc misses the target". Optional: start the shaded "below ground" region at the crossing, or move the target label so the crossing is clearly separate.
- L5, 472.9–492.4 s (#41–#42): the red infeasible band covers the y-axis label "Δv (m/s)" and its right edge runs through the "43 s: 130 m/s" label; the white minimum dot turns pink under the band. Move the label "43 s: 130 m/s" fully inside or outside the band, or lower the band opacity behind text.
- L6, 337.5–348.4 s (#29), 421.5–433.7 s (#37) and recap (497–520 s): plain Text shows "t_go" and "search t_f" with an underscore, while every formula shows t_go as a subscript. Use MathTex or "time-to-go" in these captions.
- L7, 493.3–497.1 s (#43): only the first recap thumbnail (≈1.3 units tall, top left) is on screen for about 3 s; the thumbnails are small on a phone (ZEM arrow, lander icon in thumbnail 4). Optional.

## Lesson issues

1. **a_f in D4 versus the sources.** The lesson's D4 (and gnclab/content/m09.py D4) defines a_f as the TOTAL acceleration (thrust plus gravity) at T. Malyuta Eq. (62) and Everett & Iyer Eq. (9) define a_f / a_Tf as the thrust (control) acceleration at t_f; Everett & Iyer's a_Tf = −κ g is a thrust value. The lesson's "Apollo" section cites these sources without saying that D4 uses a different a_f. The lecture uses the source meaning (a_f = −1.2 g is thrust). A learner who takes the lecture's a_f into D4 gets a wrong answer. Fix: in the lesson, name the D4 quantity differently (for example "total acceleration at T, a_f,tot = a_Tf + g") and add one sentence on the difference; in the lecture, label the example "(thrust)" (#32).
2. Minor: the lesson cites Malyuta §3.1 for "fixed final time"; Malyuta's Problem 59 minimises over t_f as well. Everett & Iyer p.2 ("a-priori total burn time") is the support for a fixed t_f.

## Claims table

Consistent in count with the lecture (45 rows = 45 blocks, every cited block covered). Row 4 must add "with free downrange" (#4). Row 31 should say "a weakness" (#31). Row 32 must state that κ = 1.2 is the lecture's example and that a_f is the thrust acceleration (#32). Row 15 already notes that Malyuta's Problem 59 has t_f free; the on-screen citation of #15 should add Everett & Iyer p. 2. The "Lesson text versus sources" section misses the a_f convention difference (Lesson issue 1).

## Optional points

- #29: the narration places Apollo's vertical descent right after "small errors give large commands"; Kraft does not give the 1/t_go² growth as the reason. The wording does not claim it; keep it that way.
- #40: say the unit with "one point six two" ("meters per second, for every extra second").
- #45: the question "what do you expect near touchdown?" sits in a normal-tone block; a separate `tone="question"` block would follow the brief.
