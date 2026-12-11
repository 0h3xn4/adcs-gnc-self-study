# m09.L3 — Convex powered-descent guidance: claims table

Lecture source: `lectures/m09/L3_convex_descent.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures, M04 L1 and M09 L2).

Rendered: 8.5 min (511.9 s), 46 say blocks, 1,353 words, 32 citations; full
audio audit: 0 clipping, 0 clicks, 0 overlaps, only recogniser ambiguities
(listed at the end); 6 silences > 1.2 s, all intended think pauses after
questions.

Keys (open sources only; all downloaded in this session into the scratchpad
`src/open/<short-name>/` and read as page IMAGES, pdftoppm at 110 dpi):

- **Malyuta Tutorial**: D. Malyuta, T. P. Reynolds, M. Szmuk, T. Lew,
  R. Bonalli, M. Pavone, B. Açıkmeşe, "Convex Optimization for Trajectory
  Generation", arXiv:2106.09125v1, 2021. Printed preprint pages (= PDF pages).
  Page images read: pp. 3, 5, 6, 8, 10, 30, 44, 45, 46, 47, 52.
- **Malyuta Survey**: D. Malyuta, Y. Yu, P. Elango, B. Açıkmeşe, "Advances in
  Trajectory Optimization for Space Vehicle Control", arXiv:2108.02335v2, 2021.
  Printed preprint pages (= PDF pages). Page images read: pp. 20, 21, 31, 32,
  33, 34.

The lesson cites Vallado only for constants of other lessons; this lecture
needs no book page. The lesson's sources map (`sources/m09.md`, claims 47–80)
was used as a map only; every row below was checked again on the page images.

**Notation.** The lecture follows the lesson: slack Γ, u = T/m, σ = Γ/m,
z = ln m. The Malyuta Tutorial calls the slack σ and the scaled slack ξ = σ/m
(Eq. 98); the Malyuta Survey calls the slack σ (Eq. 38). The glide slope is
given, as in the lesson, by its minimum elevation above the horizontal (30°);
the sources measure the cone angle from the vertical (Tutorial Eq. S9,
Survey Eq. 63e).

**Examiner rule.** The lecture does not show or say the Taylor polynomial of
the lower bound (derivation D5), the reference log-mass z₀(t) (derivation D6),
the zero-order-hold matrices A and B (the lesson asks the learner to find
them; on screen only `x_{k+1} = A x_k + B w_k` and "find A and B yourself"),
the one-step update of drill `g_zoh_pos`, the mass after a constant σ (drill
`g_mass_final`), a σ-bound exercise (drill `g_sigma_bounds`) or a glide-slope
altitude (drill `g_glide_slope`). It does not use the lesson's notebook case
(the grader's MARS case: start (2000, 500, 1500) m, (−75, 40, −10) m/s); the
example has its own start in a vertical plane, and its fuel numbers are not
the grader's. The lesson's "fuel versus polynomial guidance" comparison is the
module project: the lecture shows only that the minimum-energy thrust leaves
the thrust band, with no fuel number for it. The scene code does not contain
D5 or D6 either: the minimum-fuel problem is Malyuta Tutorial Problem 104 (2-D,
ω = 0) as a second-order cone program, with the Taylor bounds (Eqs. 101–102) and
the z bounds (Eq. 103), solved with cvxpy/Clarabel by a script kept in the
scratchpad (outside the repository, because it holds the D5/D6 forms). The
scene stores only the solver output (fuel per t_f, bisection and golden-section
solves, and u, σ, z of the solution at 55.5 s) and checks it with numpy: the
ZOH step from a matrix exponential reproduces the path and the landing, the z
update, ‖u‖ ≤ σ, the true bounds ρ₁e^(−z) ≤ σ ≤ ρ₂e^(−z), the glide slope. The
bisection and the golden-section search are replayed in the scene from the
stored solves.

| # | say block (first words) | claim (paraphrase) | source + location | how checked |
|---|---|---|---|---|
| 1 | "Welcome to Module nine, lesson three" | Flight tests by NASA JPL, Masten Space Systems and university partners; a 3-year, 7-flight test campaign of the Masten Xombie sounding rocket; figure of Xombie near the end of a 750 m divert maneuver. The picture is a sketch, captioned "sketch, not to scale". | Malyuta Survey §3.1, p. 34; Malyuta Tutorial p. 44, Fig. 18 | page images |
| 2 | "The campaign showed that real time optimization" | The campaign demonstrated that robust onboard real-time optimization is feasible on spaceflight processors; the resulting algorithm (G-FOLD) computes rocket landing trajectories in 100 ms on a 1.4 GHz Intel Pentium M; it solves a tailored version of Problem 63 ("the basic problem behind it"). | Malyuta Survey §3.1, pp. 33–34 | page images |
| 3 | "Here is where you are" | Course map: L2 gave polynomial guidance, "its law has no thrust limits built in" (the L2 law has no bound inside it; L2 only searched t_f under an acceleration limit); L3 this lesson; the module project compares the two (lesson text). | lessons/m09/L2_polynomial_descent.md (objective 3), lessons/m09/L3_convex_descent.md | — (no citation on screen) |
| 4 | "Let's look back at lesson two" | ZEM: miss of a coast, gravity inside (Eqs. 61a–b); minimum-energy command affine in time (Eq. 60 gives an affine acceleration profile); the t_f search for the least Δv (lesson L2). | Malyuta Survey §3.1, pp. 31–32, Eqs. (60)–(61); lesson m09 L2 | page images |
| 5 | "By the end, you can do three things" (key) | Goals = the three lesson objectives, in words. | lessons/m09/L3_convex_descent.md | — |
| 6 | "Here is the plan" | Agenda. | — | — |
| 7 | "Lesson two treated the engine as one acceleration limit" | L2 modelled the engine only as an acceleration limit (lesson L2, "Choosing the time-to-go"). Thrust upper bounded by engine performance, lower bounded by combustion instability for small thrust: ρ_min ≤ ‖T‖ ≤ ρ_max (S1, Eq. 37); in 2-D the set is an annulus (Fig. S1). | Malyuta Survey §2.3, p. 20, Eq. (37); Malyuta Tutorial p. 8, Eq. (S1), Fig. S1 | page images |
| 8 | "Here is the full problem" | min ∫‖T‖ dt; r̈ = g + T/m; ṁ = −α‖T‖; ρ_min ≤ ‖T‖ ≤ ρ_max; glide slope; r(t_f) = 0, ṙ(t_f) = 0 (Problem 63a–f); α = 1/(I_sp g_e) (Eq. 96). The lecture writes g₀ for the tutorial's g_e (lesson notation). | Malyuta Survey §3.1, pp. 32–33, Problem (63); Malyuta Tutorial p. 45, Eqs. (95), (96) | page images |
| 9 | "Here is a question for you. Take two allowed thrust vectors" (question) | — | — | — |
| 10 | "No. The average lands in the hole" | Convex set: contains the segment between any two of its points (Eq. 2); the annulus is non-convex (Fig. S1). Average of the two example vectors: |mean| = 0.53 < inner radius 0.84 (computed). | Malyuta Tutorial p. 5, Eq. (2); p. 8, Fig. S1 | page images; numeric (asserted) |
| 11 | "Why care? In a convex problem" | Any local minimum of a convex function is a global minimum (p. 6); IPMs: iterations grow polynomially with problem size, bounded work (pp. 3, 6); "This makes convex programming safer than other optimization methods for autonomous applications" (p. 5). The curves are sketches. | Malyuta Tutorial pp. 3, 5–6 | page images |
| 12 | "The ring of allowed thrust is not convex" (key) | As 7 and 10. | Malyuta Tutorial p. 8, Fig. S1 | page image |
| 13 | "Now here is the trick" ("Keep gamma between…") | Slack σ (lesson: Γ): ρ_min ≤ σ ≤ ρ_max, ‖T‖ ≤ σ (Eq. 38; S2); the relaxation lifts the input space into one more dimension (Fig. 4, Fig. S1). On screen a slice: one thrust component across, Γ up, one scale (kN). | Malyuta Survey §2.3, p. 20, Eq. (38), Fig. 4; Malyuta Tutorial p. 8, Eq. (S2) | page images |
| 14 | "The new set is a solid wedge" | Lifted set convex (Survey p. 20–21 "clearly convex"); on the boundary ‖u‖ = σ the input is feasible for the original set (S4); inputs with ‖u‖ < ρ_min become feasible in the relaxation (p. 8). Wasted fuel: the mass flow uses the slack, ṁ = −ασ (Tutorial Eq. 97d), so ‖T‖ < Γ burns for Γ (lesson wording "wasted propellant"). | Malyuta Tutorial p. 8, Eqs. (S2)–(S4); p. 45, Eq. (97d); Malyuta Survey pp. 20–21 | page images |
| 15 | "Before I show it. Where on the wedge" (question) | — | — | — |
| 16 | "On the edge. A paper from two thousand seven" | Lossless convexification of the thrust lower bound (Açıkmeşe and Ploen, 2007, Eq. 38); backbone: proof via the maximum principle that the optimum lies on the boundary (Fig. 4: "optimal solution lies on boundary"); the relaxed solution is optimal for the original problem. Name "lossless convexification" (Tutorial p. 3). | Malyuta Survey §2.3, pp. 20–21, Eq. (38), Fig. 4; Malyuta Tutorial pp. 3, 8 | page images |
| 17 | "In plain words, the relaxed engine" (plain) | Restatement of 14 and 16: a relaxed input with ‖T‖ < Γ is allowed but never optimal. | Malyuta Survey §2.3, pp. 20–21; Malyuta Tutorial p. 8 | page images |
| 18 | "This proof needs conditions on the problem" | Conditions must be checked to ascertain lossless convexification; the tutorial checks Conditions 1–5 for its Mars example (controllability, transversality, glide slope instantaneous, velocity bound). | Malyuta Tutorial pp. 46–47 | page images |
| 19 | "Fill the hole with a slack" (key) | As 13–17. | Malyuta Survey §2.3, pp. 20–21 | page images |
| 20 | "One problem is left" | The nonlinearity T_c/m in (97c) ("Next, we approximate the nonlinearity"); mass is a state, ṁ = −α‖T‖. | Malyuta Tutorial p. 45, Eq. (97c) | page image |
| 21 | "So change variables" | ξ = σ/m (lesson σ = Γ/m), u = T_c/m, z = ln m (Eq. 98); ż = −αξ (Eq. 99); new dynamics v̇ = g + u (Eq. 104c, ω = 0 in the lesson's flat, non-rotating frame); ‖u‖ ≤ ξ (Eq. 104g). | Malyuta Tutorial p. 45, Eqs. (98)–(99); p. 46, Eqs. (104c), (104g) | page images |
| 22 | "So the hard part, the division by the mass" (plain) | Restatement of 20; with σ constant, ż = −ασ is constant, so z falls linearly (Eq. 99). | Malyuta Tutorial p. 45, Eqs. (98)–(99) | page image |
| 23 | "Here is a question for you. You want the least fuel" (question) | — | — | — |
| 24 | "The largest one" | z(t) = z(0) − α∫ξ dτ (Eq. 99); since the cost maximises m(t_f) and α > 0, an equivalent cost is to minimise ∫ξ dt (text after Eq. 99). | Malyuta Tutorial p. 45, Eq. (99) and text after it | page image |
| 25 | "One catch remains" | Bounds ρ_min e^(−z) ≤ ξ ≤ ρ_max e^(−z) (Eq. 100); Taylor approximations about a reference profile z₀ (Eqs. 101–102, shown only as "Taylor polynomials about a reference mass, derivations D5 and D6"); "(101) and (103) together" are conservative w.r.t. the original constraint and "will not generate solutions that are infeasible for the original problem" (Lemma 2 of Açıkmeşe & Ploen, as cited). Narration and screen: "Together with bounds on z, the result is conservative" / "conservative, with bounds on z". | Malyuta Tutorial pp. 45–46, Eqs. (100)–(103) | page images |
| 26 | "Thrust and slack per unit mass" (key) | As 21 ("the new variables linearize ..."; dynamics linear). | Malyuta Tutorial p. 45, Eqs. (98)–(99) | page image |
| 27 | "Now make it finite" | N equal intervals, u and σ held constant (ZOH) — lesson; interpolating-polynomial discretization (a ZOH is the constant case) gives an exact discrete representation: continuous and discrete states match at the nodes. Shown numerically: the fine path of the held inputs passes through all 41 solver nodes (to 1e-5 m). | lesson m09 L3; Malyuta Tutorial p. 30 | page image; numeric (asserted) |
| 28 | "Find the two matrices of each step yourself" | Lesson instruction; constraints imposed only at the nodes cause clipping between nodes; more discretization points mitigate it. | lesson m09 L3; Malyuta Tutorial p. 52 | page image |
| 29 | "Malyuta and coauthors solve their own Mars example" | Problem 104 solved with a ZOH discretized input, Δt = 1 s. | Malyuta Tutorial p. 47 | page image |
| 30 | "Now everything is a second order cone program" | Problem 104 is an SOCP relaxation ("To keep the optimization problem an SOCP", p. 45; Problem 104, p. 46); vehicle: m_wet 1905 kg, m_dry 1505 kg, I_sp 225 s, ρ_min 4.971 kN, ρ_max 13.258 kN, g 3.71 m/s² (Eq. 108). Narration: "between about five and thirteen kilonewtons". Start (2000, 1500) m, (40, −30) m/s, glide slope 30° elevation: our own. | Malyuta Tutorial pp. 45–47, Problem (104), Eq. (108) | page images |
| 31 | "Before I show it. What shape" (question) | — | — | — |
| 32 | "Max, min, max" | Optimal thrust has a max–min–max profile (Açıkmeşe & Ploen numerical simulations; Fig. 11 (b) 3-DoF translation-only); proven optimal for 3-DoF PDG (Lawden 1963; Topcu et al. 2007) — narration "Researchers proved this shape optimal for point mass landing" (3-DoF = point mass, Tutorial p. 44). Computed profile: 11 nodes at ρ₂, 16 at ρ₁, 11 at ρ₂, one switch node between each (asserted); narration "stays on its bounds, except for brief switches". Tutorial p. 47: the optimal thrust profile is bang-bang. | Malyuta Survey §3.1, p. 33, and Fig. 11, p. 34; Malyuta Tutorial pp. 44, 47 (cite on screen includes p. 44 for "point mass") | page images; numeric (asserted) |
| 33 | "Now the slack check" | Computed (stored SOCP solution): max |‖T‖ − Γ| over the nodes = 0.004 N (< 0.01 N, "to a hundredth of a newton"); glide-slope margin zero at nodes 9–10 (t = 12.5–13.9 s of 55.5 s, "early in the flight") and 35–40 (from 48.6 s to touchdown, "near the end"); no contact in between (asserted). On screen: the contact nodes as bright dots with labels "contact 1", "contact 2". | computed | numeric (asserted) |
| 34 | "Time for a quick check. Does the minimum energy law" (question) | — | — | — |
| 35 | "No. With the same flight time" | Computed: the minimum-energy thrust (lesson 2 plan, same start and t_f, mass integrated) starts at 14.1 kN > ρ₂ = 13.258 kN (first 7.7 % of the flight). "Closed-form polynomial guidance is unable to handle many operational constraints" (p. 32); Problem 63 handles thrust bounds and glide slope, unlike Problem 59 (p. 33). | Malyuta Survey §3.1, pp. 32–33; computed | page images; numeric (asserted) |
| 36 | "Hold the inputs, impose the cones" (key) | As 27–32; one SOCP solve per t_f; LCvx problems "can often be solved with a single call to a convex solver" (p. 3); the tutorial solves Problem 104 with a ZOH, Δt = 1 s (p. 47). | Malyuta Tutorial pp. 3, 45–47 | page images |
| 37 | "One number is still fixed" | t_f fixed inside the SOCP; too short a t_f can make it infeasible (lesson; grader case). | lesson m09 L3 | — |
| 38 | "Here is a question for you. How does the fuel change" (question) | — | — | — |
| 39 | "Let's compute it, solving once every two seconds" | Computed (2-s grid, 44–92 s): infeasible at 44 and 46 s, boundary 47.79 s by bisection ("below about forty eight seconds"). | computed | numeric (asserted) |
| 39b | "The fuel falls to a minimum near fifty six seconds" | Computed: grid minimum 56 s, 242.8 kg ("about 243"); fuel rises on both sides (asserted). | computed | numeric (asserted) |
| 40 | "Why does it climb for long flights?" (plain) | The thrust magnitude is bounded below by ρ_min > 0 (Eq. 63d) and the mass flow is α‖T‖ (Eq. 63c): the engine never switches off, each second burns at least αρ₁. Computed: fuel slope between 76 s and 86 s = 2.2 kg/s; αρ₁ = 2.25 kg/s (asserted within 3 %). | Malyuta Survey §3.1, p. 33, Eqs. (63c)–(63d); computed | page image; numeric (asserted) |
| 41 | "Malyuta and coauthors note that the fuel is unimodal" | Golden search is used to find the optimal t_f; valid because the cost is unimodal in t_f (citing [85], Blackmore et al. 2010); coarse grid then golden-section search on the bracket (lesson). Computed: bracket [54, 58] s, 9 solves, t_f ≈ 55.5 s (242.7 kg); zoom curve on 0.25-s grid unimodal (asserted). | Malyuta Tutorial p. 47; lesson m09 L3; computed | page image; numeric (asserted) |
| 42 | "Search the final time outside the solver" (key) | As 37–41; "every evaluation is a full solve" (lesson). | lesson m09 L3; Malyuta Tutorial p. 47 | page image |
| 43 | "Here are the five ideas again" | — | — | — |
| 44 | "First, the thrust ring has a hole" (key) | Recap of 7–41. | Malyuta Survey §2.3, pp. 20–21; §3.1, p. 33; Malyuta Tutorial pp. 45–47 | page images |
| 45 | "Next, open the lesson notebook" | Pointer: three functions, `gnclab check m09.L3`, D5 and D6. | — | — |

## Computed on screen (no citation needed)

All in the scene code with asserts (numpy, scipy `expm`), from the stored output
of the Problem 104 SOCP (cvxpy/Clarabel, solved in the scratchpad; see above).
Vehicle and g from Malyuta Tutorial Eq. (108); g_e = 9.807 m/s² (p. 45);
start r = (2000, 1500) m, v = (40, −30) m/s, glide slope 30° above the
horizontal, N = 40 intervals.

- Ring: radii in the ratio ρ₁/ρ₂ = 0.375; two allowed vectors of length 1.55
  at 160° and 20°: their mean has length 0.53, inside the hole (radius 0.84).
- Final-time scan (2-s grid 44–92 s): infeasible at 44, 46 s; feasibility
  boundary 47.79 s (bisection); fuel 277.3 kg at 48 s, minimum 242.8 kg at 56 s,
  311.0 kg at 92 s; one minimum.
- Golden-section search on [54, 58] s: 9 solves, t_f = 55.51 s, 242.75 kg.
- Solution at 55.5 s: thrust max–min–max (11 nodes at ρ₂, 16 at ρ₁, 11 at ρ₂,
  two switch nodes; the last arc sits up to 0.16 % below ρ₂ because the
  first-order upper bound is conservative); |‖T‖ − Γ| ≤ 0.004 N at all nodes;
  glide-slope margin 0 at nodes 9–10 (12.5–13.9 s) and 35–40 (48.6 s to
  touchdown); the lander first moves away (max downrange 2160 m),
  then lands on the site; the exact path of the held inputs passes through all
  nodes (1e-5 m).
- Minimum-energy plan of lesson 2 (min-norm on 2000 samples, same start and
  t_f, mass integrated with ṁ = −α‖T‖): thrust starts at 14.1 kN > 13.258 kN.
- Intro recap thumbnails: the L2 lecture's Moon example (coast arc, affine
  command, Δv versus t_f), recomputed numerically.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| `ρ₁ ≤ ‖T‖ ≤ ρ₂` | Survey p. 20, Eq. (37); Tutorial p. 8, Eq. (S1); Survey Eq. (63d) |
| `min ∫₀^{t_f} ‖T‖ dt`, `r̈ = T/m + g`, `ṁ = −α‖T‖`, `α = 1/(I_sp g₀)` | Survey pp. 32–33, Eqs. (63a)–(63d); Tutorial p. 45, Eqs. (95a)–(95d), (96) (g_e there) |
| `x, y ∈ C ⇒ θx + (1−θ)y ∈ C`, `θ ∈ [0, 1]` | Tutorial p. 5, Eq. (2) |
| `ρ₁ ≤ Γ ≤ ρ₂`, `‖T‖ ≤ Γ`, `ρ₁ ≤ |T₁| ≤ ρ₂` (1-D slice) | Survey p. 20, Eq. (38); Tutorial p. 8, Eq. (S2) |
| "edge: |T| = Γ" | Tutorial p. 8, Eq. (S4); Survey Fig. 4 |
| `r̈ = T/m + g` (boxed T/m) | Tutorial p. 45, Eq. (97c) (ω = 0) |
| `u = T/m, σ = Γ/m, z = ln m`; `r̈ = u + g`; `ż = −ασ`; `‖u‖ ≤ σ` | Tutorial p. 45, Eqs. (98)–(99); p. 46, Eqs. (104c), (104d), (104g) |
| `z(t_f) = z(0) − α∫₀^{t_f} σ dt ⇒ min ∫₀^{t_f} σ dt` | Tutorial p. 45, Eq. (99) and text after it |
| `ρ₁e^{−z} ≤ σ ≤ ρ₂e^{−z}` | Tutorial p. 45, Eq. (100) |
| `x_{k+1} = A x_k + B w_k` | lesson m09 L3 (Step 3); form of Survey Eq. (36b) |
| `m_wet = 1905 kg, m_dry = 1505 kg, I_sp = 225 s, g = 3.71 m/s², ρ₁ = 4.971 kN, ρ₂ = 13.258 kN` | Tutorial p. 47, Eqs. (108a)–(108d) |
| `‖T‖ = Γ at every node` | computed |
| L2 thumbnails `ZEM, ZEV`, straight line, Δv search | Survey pp. 31–32, Eqs. (60)–(61); computed |

## Lesson text versus sources

Checked `lessons/m09/L3_convex_descent.md` against the pages above; symbols
and conventions agree after the renaming noted above (lesson Γ = tutorial σ,
lesson σ = tutorial ξ). Remarks, no disagreement:

- The lesson's glide-slope angle is an elevation above the horizontal; the
  tutorial (Eq. S9) and the survey (Eq. 63e) measure the cone angle from the
  vertical. The lesson says so.
- The tutorial's Mars example (Eq. 108) uses g = 3.71 m/s²; the lesson's
  notebook uses 3.7114 m/s² (a course value, as the lesson says). The lecture
  uses the tutorial's 3.71 m/s².

## Left out (no source read, or a spoiler)

- The Taylor polynomials (D5), z₀(t) and the z bounds of Eq. (103) (D6), the
  ZOH matrices, the closed-form one-step and mass updates (drills).
- Pointing (tilt) and velocity constraints of Problem 95: not in the lesson.
- How the golden-section search places its points (no source read for the
  method itself): the lecture only shows the computed search.
- The fuel of the minimum-energy law and the fuel margin versus polynomial
  guidance: the subject of the module project.
- The tutorial's Mars example result (t_f* = 75 s): not needed.

## Narration changes for the voice (Phonon, Preston)

- The rocket's name (Xombie) and the authors' name (Açıkmeşe) are not spoken:
  "a test rocket from Masten Space Systems", "a paper from two thousand seven";
  both names are on screen.
- Dropped "-ed": "you searched the final time" (heard "search") is now "the final
  time came from a search".
- "Malyuta and coauthors solve their own Mars example" (heard "solved"): now
  "use this same method for their own Mars example".
- Blocks with short signal hiccups were reworded (intro, the slack "trick",
  the fuel scan, the recap) until a clean take was found.
- Recogniser ambiguities left as they are (the audio is right, Whisper writes
  digits or units): "Masten" (written "Mastin"), "gigahertz" ("GHz"), "two
  thousand seven" ("2007"), "kilonewtons" ("kN"), "kilograms" ("kg"), "fifty five
  and a half" ("55.5").

### Changes after the independent claim check (2026-12-09)

- #3: "with no engine limits" → "Its law has no thrust limits built in" (L2
  searched t_f under an acceleration limit).
- #7: "Lesson two ignored the engine" → "Lesson two treated the engine as one
  acceleration limit".
- #25: "Together with bounds on z, the result is conservative" (Tutorial p. 46:
  Eqs. 101 and 103 together); screen label "conservative, with bounds on z:".
- #33: "in mid flight" → "early in the flight" (first contact 12.5–13.9 s);
  contact nodes now bright dots with "contact 1" / "contact 2" labels.
- #13: "Bound gamma" (heard "Found gamma") → "Keep gamma between".
- #24: the propellant gauge no longer refills; it drains once (ch. 3, first
  block) to the propellant the optimum leaves (computed) and stays there.
- #42: golden-section dots: older evaluations shrink and turn grey, so the
  last ones do not merge into one blob.
- Solver: the scene now uses the output of the Problem 104 SOCP (Taylor bounds
  and z bounds), solved in the scratchpad, instead of the iterated
  exponential-cone solve; every number on screen is unchanged after rounding.
- Cites: #32 adds Tutorial p. 44 ("point mass"); #36 adds Tutorial p. 3
  ("single call to a convex solver").
