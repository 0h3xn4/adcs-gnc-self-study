# Verification v1: m09.L3 "Convex powered-descent guidance"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m09/L3_convex_descent.py (46 `say` blocks; 32 cited, 14 uncited). Render checked: scratchpad lectures_v4/m09/L3.mp4 (511.9 s).
Claims table lectures/m09/L3_convex_descent.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES (rendered again by the verifier with pdftoppm, 120 dpi): Malyuta Survey (arXiv:2108.02335v2) pp. 20, 21, 31, 32, 33, 34; Malyuta Tutorial (arXiv:2106.09125v1) pp. 3, 5, 6, 8, 10, 30, 44, 45, 46, 47, 52 (p. 4 and the reference list read as text: ref. [85] = Blackmore, Açıkmeşe, Scharf, JGCD 2010).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m09L3/chk.py, chk2.py): an own minimum-fuel SOCP typed from Tutorial Problem 104 (Taylor bounds Eqs. 101–103 kept in the scratchpad only), 2-D, ω = 0, own ZOH step, glide slope 30° elevation, N = 40, vehicle Eq. (108): t_f grid 44–92 s, bisection of the feasibility edge, golden-section search on [54, 58] s, thrust pattern, |‖T‖ − Γ|, glide-slope margins, fuel slope 76→86 s, αρ₁; minimum-energy thrust from Survey Eq. (60) with mass integrated; ring average.
Conventions: the lecture uses the lesson's: slack Γ, u = T/m, σ = Γ/m, z = ln m (Tutorial: slack σ, ξ = σ/m, Eq. 98); α = 1/(I_sp g₀) (Tutorial Eq. 96 writes g_e ≈ 9.807); glide slope as minimum elevation above the horizontal (lesson; Tutorial Eq. S9 and Survey Eq. 63e measure from the vertical). Same as lessons/m09/L3_convex_descent.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module nine, lesson three. Picture a test rocket built by Masten Space Systems" | CONFIRMED | Survey p.33–34: flight tests by NASA JPL, Masten Space Systems and university partners; "3-year 7-flight test campaign" of the Masten Xombie sounding rocket. Tutorial p.44 Fig. 18: Xombie near the end of a 750 m divert maneuver. Screen picture captioned "sketch, not to scale" | none |
| 2 | "The campaign showed that real time optimization on board is feasible" | CONFIRMED | Survey p.34: the campaign showed robust onboard real-time optimization is feasible on spaceflight processors; G-FOLD computes landing trajectories in 100 ms on a 1.4 GHz Intel Pentium M; it solves a tailored version of Problem 63 ("the basic problem behind it") | none |
| 3 | "Here is where you are. Lesson two gave you polynomial guidance, with no engine limits" | UNSUPPORTED (sentence 2) | Course map correct (m09 L1/L2/L3, project = polynomial vs convex trade study). But lessons/m09/L2_polynomial_descent.md (objective 3, "Choosing the time-to-go") searches t_f "subject to \|a(t)\| ≤ a_max", a limit set by what "the engine can give". "No engine limits" is stronger than lesson 2 | "Lesson two gave you polynomial guidance. Its law has no thrust limits built in." |
| 4 | "Let's look back at lesson two. ZEM is the miss of a coast" | CONFIRMED | Survey p.31 Eq. (61a) ZEM = r_f − (r + t_go v + 0.5 t_go² g) (gravity inside); p.32: (60) "results in an affine acceleration profile"; L2 lesson: Δv search. Thumbnails (coast arc, two straight lines, Δv vs t_f) consistent | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives 1–3 (the fuel comparison of objective 3 is left to the project) | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Lesson two ignored the engine. A real engine has a maximum thrust" | UNSUPPORTED (sentence 1 only) | Survey p.20 / Tutorial p.8: thrust upper bound from engine performance, lower bound from combustion instability at small thrust; annulus Fig. S1; Eq. (37), (S1): CONFIRMED. Sentence 1 is the L3 lesson's wording, but L2 used an acceleration limit (see #3) | "Lesson two treated the engine as one acceleration limit." (and fix the lesson, see Lesson issues) |
| 8 | "Here is the full problem. Minimize the integral of the thrust magnitude" | CONFIRMED | Survey pp.32–33 Eqs. (63a)–(63f); Tutorial p.45 Eqs. (95a), (95c) (ω = 0), (95d), (96). Screen formulas match (g₀ for g_e) | none |
| 9 | "Here is a question for you. Take two allowed thrust vectors" | OK-uncited | question; vectors at 160° and 20°, length 1.55 inside [0.844, 2.25] (computed) | none |
| 10 | "No. The average lands in the hole, below the minimum thrust" | CONFIRMED | Tutorial p.5 Eq. (2) and Fig. 3a; p.8 Fig. S1. Computed: \|mean\| = 1.55 sin 20° = 0.530 < inner radius 2.25·ρ₁/ρ₂ = 0.844 | none |
| 11 | "Why care? In a convex problem, every local minimum is a global minimum" | CONFIRMED | Tutorial p.6: local = global; IPM iterations grow polynomially; p.3: operations a polynomial function of the problem size; p.4–5: "This makes convex programming safer than other optimization methods for autonomous applications". Curves are sketches (labelled by idea only) | none |
| 12 | "The ring of allowed thrust is not convex" (key) | CONFIRMED | Tutorial p.8 Fig. S1 | none |
| 13 | "Now here is the trick. Across, you see one thrust component" | CONFIRMED | Survey p.20 Eq. (38), Fig. 4 (lift into one more dimension); Tutorial p.8 Eq. (S2). Screen: 1-D slice, ρ₁ ≤ \|T₁\| ≤ ρ₂ on the T₁ axis, ρ₁ ≤ Γ ≤ ρ₂, ‖T‖ ≤ Γ; trapezoid vertices (±ρ₁, ρ₁), (±ρ₂, ρ₂) correct, one scale | none (audio: see Listen check) |
| 14 | "The new set is a solid wedge, with no hole, so it is convex" | CONFIRMED | Survey p.20: lifted set "clearly" convex; Tutorial p.8 (S3)–(S4): on the boundary the input is feasible; inputs with ‖u‖ < ρ_min become feasible; p.45 Eq. (97d) mass flow on the slack ("wastes fuel") | none |
| 15 | "Before I show it. Where on the wedge" | OK-uncited | question | none |
| 16 | "On the edge. A paper from two thousand seven proved it" | CONFIRMED | Survey p.20: Eq. (38) lossless convexification (Açıkmeşe and Ploen, 2007); p.21: proof via the maximum principle that the optimum lies on the boundary, so the solution with (38) is optimal for (37); Fig. 4 caption. Tutorial p.3: name "lossless convexification" | none |
| 17 | "In plain words, the relaxed engine may claim more thrust" (plain) | CONFIRMED | as #14, #16; Tutorial p.47: ‖T‖ < ρ_min is feasible for the relaxed problem but never occurs | none |
| 18 | "This proof needs conditions on the problem" | CONFIRMED | Tutorial pp.46–47: conditions checked for Problem 104 (Condition 1 controllability, 3 pointing, glide slope only instantaneously active, Condition 2 transversality, velocity bound via Theorem 5) | none |
| 19 | "Fill the hole with a slack" (key) | CONFIRMED | Survey pp.20–21 | none |
| 20 | "One problem is left. The acceleration is thrust over mass" | CONFIRMED | Tutorial p.45: "approximate the nonlinearity T_c/m in (97c)" | none |
| 21 | "So change variables. Let u be thrust over mass" | CONFIRMED | Tutorial p.45 Eq. (98), (99); p.46 Eqs. (104c) (ω = 0), (104d), (104g); lesson renaming. Screen u = T/m, σ = Γ/m, z = ln m; r̈ = u + g; ż = −ασ; ‖u‖ ≤ σ | none |
| 22 | "So the hard part, the division by the mass, is gone" (plain) | CONFIRMED | Eq. (99): ż = −ασ, so z is linear in t while σ is constant (direct consequence; the lesson states the exact log-mass update) | none |
| 23 | "Here is a question for you. You want the least fuel" | OK-uncited | question | none |
| 24 | "The largest one. Minimum fuel means the most mass left" | CONFIRMED | Tutorial p.45 Eq. (99) and the text after it: the cost maximises m(t_f), α > 0, so minimise ∫ξ dt. Screen z(t_f) = z(0) − α∫σ dt ⇒ min ∫σ dt | none |
| 25 | "One catch remains. The thrust bounds become rho times e to the minus z" | UNSUPPORTED (sentence 4 scope) | Eq. (100): CONFIRMED; Taylor approximations about z₀ (Eqs. 101–102, from Açıkmeşe and Ploen, ref. [45]): CONFIRMED. But p.46: "(101) and (103) together" are conservative ([45, Lemma 2]); the second-order lower bound alone is conservative only for z ≥ z₀, which Eq. (103) enforces. The narration credits the polynomials alone | "Together with bounds on z, the result is conservative. It never allows a thrust outside the true limits." (screen: "conservative, with bounds on z:") |
| 26 | "Thrust and slack per unit mass, and the log of the mass" (key) | CONFIRMED | Tutorial p.45 Eqs. (98)–(99), "the new variables linearize all constraints except..." | none |
| 27 | "Now make it finite. Split the flight into N equal steps" | CONFIRMED | lesson Step 3; Tutorial p.30: interpolating-polynomial discretization gives states that match the continuous ones at the nodes (ZOH = constant case, lesson). Fine path through all 41 nodes (scene assert; my own ZOH step gives the same nodes) | none |
| 28 | "Find the two matrices of each step yourself, in the notebook" | CONFIRMED | lesson ("Find A and B yourself"); Tutorial p.52: clipping is "the direct result of imposing constraints only at the discrete-time nodes"; more discretization points mitigate it | none |
| 29 | "Malyuta and coauthors use this same method for their own Mars example" | CONFIRMED | Tutorial p.47: Problem 104 solved with a ZOH discretized input, Δt = 1 s | none |
| 30 | "Now everything is a second order cone program. Let's solve one" | CONFIRMED | Tutorial p.45 ("To keep the optimization problem an SOCP"), p.46 Problem 104; p.47 Eq. (108a)–(108d): m_wet 1905 kg, m_dry 1505 kg, I_sp 225 s, g 3.71, ρ_min 4.971 kN, ρ_max 13.258 kN — screen identical. Start (2000, 1500) m, (40, −30) m/s: own | none (see Optional points: the scene's solver is not this SOCP) |
| 31 | "Before I show it. What shape will the thrust magnitude have?" | OK-uncited | question | none |
| 32 | "Max, min, max. Full thrust, then minimum thrust" | CONFIRMED | Survey p.33: max-min-max profile (Açıkmeşe and Ploen, 2007), "proven to be optimal for 3-DoF PDG" (Lawden 1963; Topcu et al. 2007); Fig. 11(b) p.34; Tutorial p.44: 3-DoF = point mass; p.47: bang-bang. Computed (own SOCP): 11 nodes at ρ₂, 1 switch, 16 at ρ₁, 1 switch, 11 near ρ₂ | none (optional: add "Malyuta Tutorial p. 44" to the cite for "point mass") |
| 33 | "Now the slack check. At every node, the thrust magnitude equals gamma" | UNSUPPORTED ("in mid flight") | computed: max \|‖T‖ − Γ\| = 0.004 N (own SOCP), < 0.01 N: CONFIRMED. Glide-slope margin 0 at nodes 9–10 (t = 12.5–13.9 s of 55.5 s, 23–25 % of the flight) and from node 35 (48.6 s) to the end. The first contact is early, and on screen its dots sit at the top of the path just after the start hook, not in the middle | "...touches the glide slope cone early in the flight, and again near the end." |
| 34 | "Time for a quick check. Does the minimum energy law of lesson two stay within these limits?" | OK-uncited | question | none |
| 35 | "No. With the same flight time, its smooth thrust starts above the maximum" | CONFIRMED | computed: Survey Eq. (60) at t_f = 55.5 s, mass integrated: thrust starts at 14.08 kN > 13.258 kN, minimum 7.67 kN > ρ₁. Survey p.32: closed-form polynomial guidance "is unable to handle many operational constraints"; p.33: Problem 63 handles thrust bounds and glide slope | none |
| 36 | "Hold the inputs, impose the cones at the nodes, and one solver call" (key) | CONFIRMED | Tutorial pp.45–47; p.3: LCvx problems "can often be solved with a single call to a convex solver" | none (optional: add p. 3 to the cite) |
| 37 | "One number is still fixed inside the program, the final time" | CONFIRMED | lesson Step 4 (t_f fixed inside the SOCP; too short can be infeasible); Survey p.20: with t_f a decision variable, a sequence of instances is solved by a line search. Computed: infeasible at 44 and 46 s | none (optional: Survey p.20 supports only the line search; the infeasibility comes from the lesson and the computation) |
| 38 | "Here is a question for you. How does the fuel change" | OK-uncited | question | none |
| 39 | "Let's compute it, solving once every two seconds" | OK-uncited | computed: 44, 46 s infeasible; edge by bisection 47.78 s ("below about forty eight") | none |
| 40 | "The fuel falls to a minimum near fifty six seconds" | OK-uncited | computed: grid minimum at 56 s, 242.81 kg → "243"; 277.3 kg at 48 s, rising to 311.0 kg at 92 s; one minimum | none |
| 41 | "Why does it climb for long flights? The engine can never switch off" | CONFIRMED | Survey p.33 Eqs. (63c)–(63d): ρ_min > 0, mass flow α‖T‖. Computed: (297.02 − 274.70)/10 = 2.23 kg/s → "+2.2"; αρ₁ = 4971/(225·9.807) = 2.253 → "2.25" | none |
| 42 | "Malyuta and coauthors note that the fuel is unimodal in the final time" | CONFIRMED | Tutorial p.47: golden search "is a valid choice because the cost function is unimodal with respect to t_f [85]"; coarse grid then bracket: lesson. Computed: bracket [54, 58] s, 9 fuel evaluations, t_f = 55.51 s, 242.75 kg | none |
| 43 | "Search the final time outside the solver" (key) | CONFIRMED | lesson Step 4 ("Every evaluation is a full solve"); Tutorial p.47 | none |
| 44 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 45 | "First, the thrust ring has a hole, so it is not convex" (recap, key) | CONFIRMED | repeats #12, #19, #26, #32/#36, #43; thumbnails (ring with mean in the hole, wedge with green edges, r̈ = u + g / ż = −ασ, max·min·max profile, fuel vs t_f with infeasible band) match chapters | none |
| 46 | "Next, open the lesson notebook. Write the three functions" | OK-uncited | lesson "Do it" (zoh_discretize, solve_pdg, tof_search), `gnclab check m09.L3`, D5, D6 exist | none |

## Counts (46 blocks)

- CONFIRMED: 30 (1, 2, 4, 8, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 24, 26, 27, 28, 29, 30, 32, 35, 36, 37, 41, 42, 43, 45)
- WRONG: 0
- UNSUPPORTED: 4 (#3 "no engine limits"; #7 "Lesson two ignored the engine"; #25 conservative without the z bounds; #33 "in mid flight")
- OK-uncited: 12 (5, 6, 9, 15, 23, 31, 34, 38, 39, 40, 44, 46)

Total 30 + 0 + 4 + 12 = 46.

## On-screen formulas and numbers

All correct: ρ₁ ≤ ‖T‖ ≤ ρ₂ (Survey Eq. 37, Tutorial S1); min ∫‖T‖dt, r̈ = T/m + g, ṁ = −α‖T‖, α = 1/(I_sp g₀) (Survey 63a–d, Tutorial 95, 96); convex-set definition (Tutorial Eq. 2); ρ₁ ≤ Γ ≤ ρ₂, ‖T‖ ≤ Γ (Survey Eq. 38, Tutorial S2); ρ₁ ≤ |T₁| ≤ ρ₂ (slice); edge |T| = Γ (S4); u = T/m, σ = Γ/m, z = ln m, r̈ = u + g, ż = −ασ, ‖u‖ ≤ σ (Tutorial 98, 99, 104c/d/g); z(t_f) = z(0) − α∫σdt ⇒ min ∫σdt (Eq. 99 and text); ρ₁e^{−z} ≤ σ ≤ ρ₂e^{−z} (Eq. 100); x_{k+1} = A x_k + B w_k (lesson); ZOH, Δt = 1 s (p.47); vehicle values (Eq. 108); "N = 40 steps"; ‖T‖ = Γ at every node (0.004 N); 47.8 s edge; 56 s : 243 kg; +2.2 kg/s and αρ₁ = 2.25 kg/s; zoom 54–58 s, solves: 9; ring ratio ρ₁/ρ₂ = 0.375 and mean 0.53 < 0.84.
My own Taylor SOCP (Tutorial Problem 104 form) reproduces every number above to the displayed precision; its last maximum arc sits 0.15 % below ρ₂ (conservative upper bound), not visible on screen.

## Examiner rule (drills m09.convexification, m09.zoh-mass, m09.glide-slope; derivations D5, D6)

No spoiler found. Not shown or spoken: the Taylor polynomial of ρ₁e^{−z} (D5); z₀(t) or "full thrust" as its definition (D6); the ZOH matrices A, B or the one-step update (g_zoh_pos); the mass after a constant σ (g_mass_final; only "z falls along a straight line", which the lesson's exact log-mass update already states); σ bounds for given numbers (g_sigma_bounds; only Eq. 100 in symbols, as in the lesson); any glide-slope altitude (g_glide_slope; the 30° cone is drawn without a computed altitude); the grader's MARS case (own start in a vertical plane). Note only: #34–#35 preview the kind of finding asked in project task 2 (same-t_f comparison), on a different case and without a magnitude; this is not a drill or derivation.

## Listen check (faster-whisper small.en, per block and per clip)

- #13, 158.96 s: "Bound gamma between..." is heard as "Found gamma" (p = 0.35 in the block, again in a 4-s clip and a 1.3-s clip). Reword, e.g. "Keep gamma between the minimum and the maximum thrust."
- #42, 456.9 s: "Malyuta" written "Malyuda" once (5 other instances written right); recogniser variance, no change needed.
- "Masten" → "Mastin", "gigahertz" → "GHz", "kilonewtons" → "kN", "two thousand seven" → "2007": spelling only, the audio is right. "convexification", "unimodal", "golden section", "coauthors", "interior point", "ZEM", "D five" heard right.

## Layout and frame review (one frame at the end of every block, contact sheets)

- 268.7–279.6 s (#24): the propellant gauge refills from 35 % to 60 % while the narration says "most mass left". A rising gauge shows mass being added. Show the target level as a dashed mark (or a second, fuller gauge) instead of raising the fill.
- 362–412 s (#32–#36): the path lies within 72 m (≤ 0.17 scene units) of the glide-slope line over the whole descent, so the two contacts do not read as separate events; the first contact dots sit at the top right, just after the start hook (see #33). Optional: enlarge the contact dots or add a margin inset.
- 456.9–473 s (#42): the last five golden-section dots overlap into one blob near 55.5 s (spacing < dot radius). Optional: smaller dots for later evaluations.
- No overlaps, clipped text, tiny text or labels touching objects found in the other frames; the renderer reports no visual findings and no style warnings. Six silences of 2.7–3.7 s, all intended pauses after questions; recap gaps 1.0 s and 0.9 s.

## Claims table

Consistent in count (32 cited rows + uncited rows). Row 33 gives glide-slope margins zero at "nodes 9–10 and 35–39": node 40 (touchdown) is also at zero margin. Row 35 "first 7.7 % of the flight": my continuous Eq. (60) profile is above ρ₂ for 3.9 % of the flight (not on screen; no change to the lecture). Row 25 must add the z bounds with #25. Row 33 must change "mid flight" with #33.

## Lesson issues

- lessons/m09/L3_convex_descent.md, "The real problem": "Lesson 2 ignored the engine" conflicts with lessons/m09/L2_polynomial_descent.md (objective 3; "Choosing the time-to-go": search "subject to \|a(t)\| ≤ a_max", "more than the engine can give"). Suggest: "Lesson 2 modelled the engine only as an acceleration limit."
- All page and equation citations met were checked and match: Survey p.20 (combustion stability, Eqs. 37–38), pp.20–21, Problem 63, p.33 and Fig. 11 p.34, §3.1; Tutorial Fig. S1 (p.8), Eq. S9 and p.10, pp.3, 6, p.45 (mass nonlinearity, exponential cone, Eqs. 98–100), Lemma 2 citation and Eq. 103 (p.46), p.30, p.52, p.47 (golden search, ref. [85] = Blackmore et al. 2010, bang-bang, Eq. 108, isolated glide-slope activity). Minor: the lesson cites "Eqs. 98–100" for the definitions of u, σ, z; they are in Eq. 98 (99 and 100 use them).

## Optional points

- #30/#36: the scene does not solve the SOCP that the narration describes. `solve_landing` keeps the lower bound exact as an exponential cone and re-linearises the upper bound up to 30 times per t_f, so "one solver call" and "nine solves" are not literally what the code does. The numbers on screen agree with the SOCP of Problem 104 (verified above), so no narration change is required; a comment in the scene code would keep the claims honest.
- #32: add "Malyuta Tutorial p. 44" (3-DoF = point mass) to the cite.
- #36: add "Malyuta Tutorial p. 3" (single call to a convex solver) to the cite.
- #37: the cited Survey p.20 supports only the line search over t_f.
