# m09.L2 — Powered descent: polynomial (E-guidance) laws: claims table

Lecture source: `lectures/m09/L2_polynomial_descent.py` (five ideas, each ending in a
quick check or a prediction pause; recap as a picture montage; layout, helpers and
colours from the approved M01 lectures and M04 L1).

Keys (open sources only; all downloaded in this session into the scratchpad
`src/open/<short-name>/` and read as page IMAGES, pdftoppm at 110–120 dpi):

- **Malyuta Survey**: D. Malyuta, Y. Yu, P. Elango, B. Açıkmeşe, "Advances in
  Trajectory Optimization for Space Vehicle Control", arXiv:2108.02335v2, 2021.
  Printed preprint pages (= PDF pages). Page images read: pp. 30, 31, 32.
- **Everett & Iyer 2020**: J. M. Everett, A. R. Iyer, "Path-Adaptive Guidance
  Algorithm Trades for a Two-Stage Lunar Descent Vehicle", NASA MSFC, M20-7880
  (NTRS 20230009339). Page images read: pp. 2 (text layer), 3, 4.
- **Kraft et al. 1970**: C. C. Kraft Jr. et al., "Development of
  Guidance-Monitoring Techniques and Guidance-Monitoring Experience During the
  Apollo 11 Lunar Descent", NASA TM X-58038 (NTRS 19700023940). Printed pages
  2–3 = PDF pages 8–9; page images read.
- **Han et al. 2024**: S. Han, B.-U. Jo, K. Ho, "Terminal Soft Landing Guidance
  Law Using Analytic Gravity Turn Trajectory", arXiv:2409.01465v1. Page image
  read: p. 4 (§II, §II.A, Eqs. 1a–1d).
- **Mahajan & Condon 2025**: B. Mahajan, G. L. Condon, "Enhancements to Space
  Shuttle Powered Explicit Guidance for Planetary Ascent and Descent", AAS 25-844
  (NTRS 20250011251). Page images read: pp. 2, 6.
- **Vallado**: D. A. Vallado, *Fundamentals of Astrodynamics and Applications*,
  4th ed., 2013 (book; cited and paraphrased only). Page images read: p. 373
  (§6.7, Eq. 6-42), p. 1041 (Table D-3).

The lesson's sources map (`sources/m09.md`, claims 25–44) was used as a map
only; every row below was checked again on the page images.

**Examiner rule.** The lecture does not show or say the two gains of the
E-guidance law (derivation D3); on screen the law is `a = k1 ZEM/t_go² + k2
ZEV/t_go` with both gains boxed and the label "derivation D3". The scene code
does not contain the gains either: the profile is solved numerically as a
minimum-norm problem on 2000 free thrust samples (two linear constraints per
axis whose right-hand sides are ZEV and ZEM), and the "command now" is the
first sample extrapolated to t = 0. The Apollo command (derivation D4) is
neither shown nor written in the code: the quadratic profile is solved from its
three conditions numerically. The acceleration axes of all profile plots carry
no numbers, and no numeric command at the start or at the end of a profile is
shown (drills m09.e-guidance: `g_eguid_cmd`, `g_eguid_end`). No affine-profile
delta-v in closed form and no hover exercise with numbers (drills
m09.descent-dv). The notebook's thrust-bias experiment is named as a prediction
exercise only; its result is not shown (the lecture's own disturbance demo is a
one-time 5 m/s velocity error, not the notebook's constant bias). The lesson
check "at rest on the target with g = 0 the command must be zero" is used as a
quick check, as in the lesson text.

| # | say block (first words) | claim (paraphrase) | source + location | how checked |
|---|---|---|---|---|
| 1 | "Welcome to Module nine, lesson two" | The Apollo 11 powered descent had three operational phases: braking (for efficiency), approach (for crew visibility), landing (for manual control to touchdown); high gate ≈ 7000 ft, low gate 150 ft (on screen; the picture is a sketch, not to scale). | Kraft et al. 1970, p. 2 | page image |
| 2 | "In the first two phases, one guidance law" | Braking-phase guidance is based on quadratic acceleration equations; it switches from braking to approach targets; the same quadratic-acceleration law is used in the approach phase. E-guidance is the affine-acceleration member of the same family (APG = EG with a quadratic acceleration). | Kraft et al. 1970, pp. 2–3; Malyuta Survey §3.1, p. 32 | page images |
| 3 | "Here is where you are" | Course map: L1 ascent, L2 this lesson, L3 convex descent. | gnclab/content/m09.py (lesson list) | — (no citation) |
| 4 | "Let's look back at lesson one" | Gravity turn: thrust aligned with the velocity, gravity alters the flight-path angle (Eq. 1b); linear tangent law with the downrange distance free (λr1 = 0), flat-Earth PEG (Eq. 22); narration says "with the downrange distance free"; PEG run repetitively, Shuttle 1.94 s between calls. | Han et al. 2024, §II.A, p. 4, Eq. (1b); Mahajan & Condon 2025, p. 6, Eq. (22); p. 2 | page images |
| 5 | "By the end, you can do three things" (key) | Goals = the three lesson objectives. | lessons/m09/L2_polynomial_descent.md | — |
| 6 | "Here is the plan" | Agenda. | — | — |
| 7 | "Here is the setup" | Powered descent guidance spans the last few kilometers of altitude; uniform gravity vector, r̈ = g + a (Eq. 59b); flat planet reasonable in the terminal phase. | Malyuta Survey §3.1, p. 30 and p. 31, Eq. (59b); Han et al. 2024, §II, p. 4 | page images |
| 8 | "Here, a means the thrust acceleration" | a is the acceleration control input, gravity is separate (Eq. 59b; Everett & Iyer Eqs. 6–7 also separate a_c and g); no mass in Problem 59; the accumulated velocity change is the time integral of the thrust acceleration. | Malyuta Survey p. 31; Vallado §6.7, p. 373, Eq. (6-42) | page images |
| 9 | "Now a simple question" (question) | — | — | — |
| 10 | "You coast on a ballistic arc" | ZEM = r_f − (r + t_go ṙ + 0.5 t_go² g), ZEV = ṙ_f − (ṙ + t_go g), t_go = t_f − t; named zero-effort-miss and zero-effort-velocity. | Malyuta Survey §3.1, pp. 31–32, Eqs. (61a)–(61b) | page images |
| 11 | "Let's compute it for our example" | ZEM = (1000, 2525) m, ZEV = (60, 121) m/s; coast end 1 km past the site, 2.5 km below. | computed | numeric (asserted) |
| 12 | "Time for a quick check" (question) | — | — | — |
| 13 | "No, it does not. ZEM and ZEV already contain the pull of gravity" | The E-guidance command, Eq. (60), is written in ZEM and ZEV only; g enters only through Eqs. (61a)–(61b); a is the thrust (control) acceleration. (Everett & Iyer's Eq. 4 subtracts g because their Eq. 3 is written without ZEM/ZEV and omits gravity.) | Malyuta Survey §3.1, p. 31, Eqs. (60)–(61); Everett & Iyer 2020, p. 3, Eqs. (3)–(4) | page images |
| 14 | "ZEM and ZEV hold everything" (key) | As 10 and 13 (lesson wording). | Malyuta Survey §3.1, pp. 31–32 | page images |
| 15 | "Now choose the command" | Minimise ∫ aᵀa dt subject to r̈ = g + a and fixed boundary values (Problem 59); J = ½ ∫ a_cᵀ a_c (Everett & Iyer Eq. 5); fixed final time = an a-priori burn time (Everett & Iyer p. 2). Malyuta's Problem 59 also lists t_f as a decision variable; the lesson and the lecture fix it (as Everett & Iyer). | Malyuta Survey §3.1, p. 31, Problem (59); Everett & Iyer 2020, pp. 2–3, Eq. (5) | page images |
| 16 | "Before I show it" (question) | — | — | — |
| 17 | "A straight line" | Eq. (60) gives an affine acceleration profile; Everett & Iyer: a linear acceleration profile on each Cartesian axis. Then shown numerically (2000 free samples line up; asserted). | Malyuta Survey §3.1, p. 32; Everett & Iyer 2020, p. 2, Eq. (1) | page images; numeric |
| 18 | "Integrate a straight line twice" (plain) | Position cubic; four coefficients, four boundary conditions (calculus on the affine profile). | Malyuta Survey §3.1, p. 32 (affine acceleration); Eq. (59c) (four boundary values) | page images |
| 19 | "Now solve for the acceleration right now" | Feedback form a = k₁ ZEM/t_go² + k₂ ZEV/t_go (Eq. 60 has this form; gains withheld, derivation D3). | Malyuta Survey §3.1 (on screen at section level only, because Eq. (60) prints the D3 gains; checked on p. 31, Eq. (60)) | page image |
| 20 | "This law is called E guidance" | Named E-Guidance (Cherry 1964); not fuel-optimal because the cost penalises energy; minimum control, not minimum fuel. | Malyuta Survey §3.1; Everett & Iyer 2020, Heritage Descent Steering Laws (on screen at section level only, because the D3 label is still on screen; checked on Malyuta pp. 31–32 and Everett & Iyer p. 3) | page images |
| 21 | "Time for a quick check" (question) | — | — | — |
| 22 | "Zero. ZEM and ZEV are both zero" | Lesson check case: at rest on the target, g = 0 → ZEM = ZEV = 0 → zero command. | no citation on screen; lesson m09 L2 (check case); Malyuta Eqs. (60)–(61) | follows from the form |
| 23 | "The minimum energy command is a straight line" (key) | As 17 and 19. | Malyuta Survey §3.1, pp. 31–32, Eq. (60) | page images |
| 24 | "So far, this is a plan, computed once" | Explicit guidance considers the targeting condition directly each time the command is generated. | Malyuta Survey §3.1, p. 31 | page image |
| 25 | "Before I show it" (question) | — | — | — |
| 26 | "Let's fly it" | Feedback commands (re-planned every 0.1 s, shown once per second) equal the open-loop plan to 0.02 m/s². "Tail of the same problem": lesson; showing it is objective 2 (grader). | computed; lesson m09 L2 | numeric (asserted) |
| 27 | "Now the real world" | 5 m/s velocity error at t = 20 s: open-loop replay misses by 150 m; feedback lands on the target. | computed | numeric (asserted) |
| 28 | "There is a price" | ZEM term divided by t_go² (Eq. 60 form); 1/10² vs 1/50² = 25 (computed); small errors give large commands near touchdown (lesson). | Malyuta Survey §3.1, p. 31, Eq. (60); lesson m09 L2 | page image; numeric |
| 29 | "Apollo, under automatic guidance" | Under automatic guidance a vertical descent is initiated when the time to go reaches 10 s; normally a 3-ft/s rate of descent is used in the vertical descent (nulling of velocity error). | Kraft et al. 1970, pp. 2–3 | page images |
| 30 | "On the plan, feedback gives the same command" (key) | As 24, 26, 27. | Malyuta Survey p. 31; lesson | page image; numeric |
| 31 | "The straight line law has a weakness that mattered to Apollo" | A linear acceleration profile does not allow a constraint on the final acceleration, so the final pointing direction is unconstrained; Apollo guidance engineers saw this as a setback because final attitude constraints helped crewed missions with visibility requirements. End tilt 34° of the example (computed). | Everett & Iyer 2020, p. 3 | page image; numeric |
| 32 | "Apollo added one more target" | Quadratic acceleration with terminal acceleration a(t_f) = a_f → APG, Eq. (62); position quartic; a_Tf = −κ g, κ ≥ 1 gives a vertical attitude at cutoff (κ = 1.2 used in the example). Command withheld (D4). Spoken and on screen: the example a_f = −1.2 g is a thrust acceleration (gravity separate); caption "Apollo-type law · example (thrust)", so it is not the real Apollo targets and not the D4 input (D4 uses the total acceleration). | Malyuta Survey §3.1; Everett & Iyer 2020, Heritage Descent Steering Laws (on screen at section level only, because the slide announces D4 and Malyuta Eq. (62) prints its command; checked on Malyuta p. 32, Eq. (62) and Everett & Iyer p. 3, Eq. (8) and the a_Tf = −κ g text; Everett & Iyer Eq. (9) is not used, see below) | page images |
| 33 | "Time for a quick check" (question) | — | — | — |
| 34 | "Five. Position and velocity now" | Five conditions (r, v now; r_f, v_f, a_f) ↔ five coefficients of a quartic. | no citation on screen (answer of the quick check); follows from Malyuta Survey p. 32 (one additional DoF fixed by a_f) and the boundary values of Eq. (59c) | page image |
| 35 | "Apollo flew this law in its first two phases" | Same law in braking and approach, own targets; Apollo guidance slightly underperforms the linear law in payload mass to the surface, but gains the final-state constraint. | Kraft et al. 1970, pp. 2–3; Everett & Iyer 2020, p. 3 | page images |
| 36 | "If you target the final acceleration" (key) | Final acceleration constraint → final attitude. | Everett & Iyer 2020, p. 3 | page image |
| 37 | "One number is still open" | t_go can be handled in a wide variety of ways: e.g. a quartic in t_go (Eq. 11), computed once and stepped down each cycle; or a loadable parameter found by simulations before flight. | Everett & Iyer 2020, p. 4, Eq. (11) | page image |
| 38 | "Here, you search it" | Trade (lesson); hover needs |a| = g, so Δv = g t with Eq. (6-42). | lesson m09 L2; Vallado §6.7, p. 373, Eq. (6-42) | page image |
| 39 | "Before I show it" (question) | — | — | — |
| 40 | "Let's compute the delta v of each plan" | Δv(t_f) minimum near 43 s, ≈ 130 m/s; tail slope 1.62 m/s per s = g. | computed | numeric (asserted) |
| 41 | "Now add an engine limit" | Limit 5 m/s² (example value): cheapest plan needs ≈ 6.0; best allowed t_f ≈ 47 s, Δv ≈ 133 m/s (+2.2 m/s). | computed | numeric (asserted) |
| 42 | "Search the final time" (key) | Lesson method (search t_f under the limit along the whole profile). | lesson m09 L2; Everett & Iyer 2020, p. 4 | page image |
| 43 | "Here are the five ideas again" | — | — | — |
| 44 | "ZEM and ZEV are the misses of a coast" (key) | Recap: as 10, 17, 26–27, 31–32, 37–41. | Malyuta Survey §3.1, pp. 31–32, Eqs. (60)–(61); Everett & Iyer 2020, pp. 3–4 | page images |
| 45 | "Next, open the lesson notebook" | Pointer to the notebook, gnclab check m09.L2, D3, D4. | — | — |

## Computed on screen (no citation needed)

All in the scene code with asserts, numpy only, the lesson's g = [0, −1.62] m/s²
(Vallado Table D-3: 4902.799 km³/s² / 1738.0² km² = 1.623 m/s²).

- Example: r = (2000, 1500) m, v = (−60, −40) m/s, r_f = 0, v_f = 0, t_go = 50 s.
  Coast end (−1000, −2525) m; ZEM = (1000, 2525) m; ZEV = (60, 121) m/s.
- Minimum-energy profile: min-norm solution over 2000 piecewise-constant samples
  meets r_f, v_f to 1e-6; it is affine to 1e-9 (both axes); the cubic path stays
  above ground and never passes the site. End thrust direction tilted 34° from
  vertical (no numeric acceleration values shown).
- Feedback: re-planned every 0.1 s; commands equal the plan to < 0.03 m/s²; lands
  to < 1 mm, < 1 mm/s. With a 5 m/s downrange velocity error at t = 20 s:
  feedback lands to < 1 mm; open-loop replay misses by 150.0 m.
- 1/t_go² at 10 s vs 50 s: factor 25.
- Apollo-style profile with a_f = −1.2 g: quadratic, upright at the end (0°).
- Δv(t_f) on 25–130 s (step 0.1 s): minimum at 42.6 s, 130.4 m/s, peak |a| 6.04 m/s²;
  with |a| ≤ 5 m/s² along the profile: best 46.7 s, 132.6 m/s; Δv(50 s) = 136 m/s;
  tail slope 1.620 m/s per s.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| `r̈ = a + g` | Malyuta Survey p. 31, Eq. (59b) |
| `Δv = ∫|a| dt` | Vallado p. 373, Eq. (6-42) (accumulated velocity change = integral of thrust acceleration) |
| `ZEM = r_f − (r + v t_go + ½ g t_go²)`, `ZEV = v_f − (v + g t_go)`, `t_go = t_f − t` | Malyuta Survey pp. 31–32, Eqs. (61a)–(61b) (ṙ written v) |
| `J = ½ ∫_t^{t_f} |a|² dτ`, `r(t_f) = r_f, v(t_f) = v_f` | Malyuta Survey p. 31, Problem (59) (cost without ½); Everett & Iyer p. 3, Eq. (5) (with ½) |
| `a = k₁ ZEM/t_go² + k₂ ZEV/t_go` (gains boxed, "D3") | form of Malyuta Survey Eq. (60), p. 31 |
| `energy: ∫|a|² dt ≠ fuel: ∫|a| dt` | Malyuta Survey p. 32 (cost penalises energy, not fuel optimal) |
| `ZEM = 0, ZEV = 0 ⇒ a = 0` | from the form of Eq. (60) |
| `1/t_go²`, `×25` | Eq. (60) form; computed |
| `a_f = −1.2 g` | Everett & Iyer p. 3 (a_Tf = −κ g, κ ≥ 1) |
| linear-tangent thumbnail `tan θ(t) = tan θ0 − c t`; `1.94 s` | Mahajan & Condon p. 6, Eq. (22) (lesson's form); p. 2 |

## Lesson text versus sources

Checked `lessons/m09/L2_polynomial_descent.md` against the pages above; symbols
and conventions agree (r̈ = a + g with a the thrust acceleration; ZEM/ZEV as Eqs.
61a–b; t_go = t_f − t). Remarks, no disagreement:

- Malyuta's Problem 59 minimises over t_f and a, and its cost has no ½; the
  lesson fixes t_f and adds ½ (as Everett & Iyer, Eq. 5). The optimal command for a
  given t_f is the same.
- Everett & Iyer's Eqs. (3), (4) and (9) as printed (p. 3) have r0 and r_f
  swapped, and Eq. (9) also has the sign of the velocity term reversed; these are
  sign errors, not a different convention (test: with g = 0 on a coasting path
  that meets the target, the command must be zero). Their Eq. (3) also leaves
  gravity out (their Eq. 4 subtracts g). See the sign note in `sources/m09.md`.
  The lecture uses Malyuta Survey Eqs. (60)–(62) for the signs, shows only the
  Malyuta form without gains, and cites Everett & Iyer only at section level for
  the Apollo law.

## Left out (no source read, or a spoiler)

- The E-guidance gains (D3), the Apollo command (D4), the command at touchdown
  (drill), closed-form Δv of an affine profile (drill).
- Cherry 1964 and Klumpp 1974 themselves (not open): cited only through Malyuta.
- "Apollo landings came close to the fuel optimum" (Malyuta p. 32): not needed.
- Where the maximum of |a(t)| sits along the profile: a lesson hint/exercise; the
  lecture says only "check the limit along the whole profile".
- The notebook's thrust-bias experiment result.

## Narration changes for the voice (Phonon, Preston)

- "braking and approach" was heard "breaking an": the narration now says "the
  first two phases" (the screen still names braking and approach).
- Dropped "-ed": "steered", "planned" reworded ("Lesson one covered guidance on
  the way up", "the path of the plan", "the line of the plan").
- "two thousand samples" (Whisper wrote digits): "Every sample is free to move".
- "a quartic" in the quick-check answer was heard "quartet" once: reworded to
  "the position polynomial" (other "quartic" clips passed the check).
- "g times t" (heard "ten"): "g times the hover time".
- Single letter "a" was heard "egg" in "the integral of a squared": now "Energy
  adds up the square of the command. Fuel adds up its length."
- Long blocks with signal hiccups were split or reworded (setup, gain-growth
  block split into the 1/t_go² part and the Apollo vertical-descent part).
- The two recap key blocks were merged (no 1.5 s gap between them).
- ZEM and ZEV are spelled as letters ("Z E M") by the framework.

### Changes after the independent claim check (2026-12-09)

- #32: caption "Apollo law · a_f = −1.2 g" was wrong (example value on the real Apollo law). Now "Apollo-type law · example (thrust): a_f = −1.2 g", and the narration adds "In our example, the final target is a thrust acceleration, pointing straight up. Gravity stays separate."
- #4: "with the downrange distance free" added to the linear tangent recap (Mahajan & Condon p. 6, Eq. 22).
- #31: "one weakness" → "a weakness that mattered to Apollo" (Malyuta p. 32 names other limits).
- #36: key sentence reworded ("Target" was heard "Set"): "If you target the final acceleration, you choose the final attitude."
- Layout: padding between the gravity boxes and the closing parentheses; the "cubic" caption now sits over a small inset of h(t) (a visible cubic) and the "4 coefficients" line below the ground; "old plan" label under the red path end, "feedback" label with a leader to the target; the infeasible band stops below the Δv axis label and the "43 s" label (which now has a leader); "t_go"/"t_f" plain-text labels replaced by words; smaller target ring in chapter 1; larger recap thumbnails.
