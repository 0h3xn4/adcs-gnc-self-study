# m09.L1 — Ascent guidance: gravity turn and linear tangent steering: claims table

Lecture source: `lectures/m09/L1_ascent_guidance.py` (five ideas, each ending in a
key sentence, with prediction pauses or quick checks; recap as a picture montage;
layout, helpers and colours from the approved M01 lectures and M04 L1).

Keys (all open sources; downloaded into the scratchpad `src/open/` folder and read as
page images, rendered with `pdftoppm`):

- **Mahajan & Condon 2025**: B. Mahajan, G. L. Condon, "Enhancements to Space Shuttle
  Powered Explicit Guidance for Planetary Ascent and Descent", AAS 25-844 (preprint),
  NTRS 20250011251. Page images read: pp. 1, 2, 3, 4, 5, 6. Text layer: pp. 1–7.
- **Hanson et al. 1995**: J. M. Hanson, M. W. Shrader, C. A. Cruzen, "Ascent Guidance
  Comparisons", *J. Astronautical Sciences* 43(3), 307–326 (NASA-TM-112493), NTRS
  19970022700. Printed pages = journal pages (PDF page n = p. 306 + n). Page images read:
  pp. 308, 309, 310, 311, 313, 314, 315, 319. Text layer: pp. 307–324.
- **Han et al. 2024**: S. Han, B.-U. Jo, K. Ho, "Terminal Soft Landing Guidance Law Using
  Analytic Gravity Turn Trajectory", arXiv:2409.01465v1. Page image read: p. 4. Text: pp. 3–6.
- **Ridderhof et al. 2022**: J. Ridderhof, P. Tsiotras, B. J. Johnson, "Stochastic Entry
  Guidance", arXiv:2103.05168v2. Page image read: p. 5 (Eq. 1e).
- **Chapman 1958**: D. R. Chapman, NACA TN 4276, NTRS 19930085059. Page image read: p. 11
  (Eqs. 6–7). Text layer: pp. 1, 2, 9, 12, 15 (p. 15: "gravity minus centrifugal force").
- **Hanson & Beard 2010**: J. M. Hanson, B. B. Beard, "Applying Monte Carlo Simulation to
  Launch Vehicle Design and Requirements Analysis", NASA/TP-2010-216447, NTRS 20100038453.
  Page image read: p. 2. Text: pp. 1–2.
- **Vallado**: D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed.,
  2013. Page images read: p. 373 (§6.7), p. 393 and p. 396 (§6.8), p. 1041 (Table D-3).

**Conventions (stated in the lecture, as in the lesson).** Flat planet, uniform gravity
g > 0 pointing down, point mass, no drag, no lift; state [x, h, v_x, v_h]; thrust pitch θ
and flight-path angle γ from the local horizontal (Mahajan & Condon's in-plane angle β of
Eq. 20 is also measured from the horizontal); a(t) = F/m(t), ṁ = F/(I_sp g0). The
equations of motion on screen (v̇_x = a cos θ, v̇_h = a sin θ − g) are Mahajan & Condon
Eqs. (1)–(2) with û of Eq. (20) at α = 0 and g = [0, 0, −g]. Han et al. treat a descent
with the thrust against the velocity (−T/m in Eq. 1a); the lecture says so and uses +a.

**Examiner rule.** Not shown or said: the round-planet turn rate (derivation D1; the
lecture shows only that the horizon turns, "one extra term", and the lesson's check
"circular speed, level flight ⇒ γ̇ = 0"); the costate solution, Mahajan & Condon's
Eqs. (16), (21), (22) in costate symbols, or tan θ in terms of p, q, r (derivation D2). The
lecture states the three facts and the resulting law tan θ = tan θ0 − c t at the level of
the lesson's Read section. The sliding-point picture uses the solved example's numbers
(tan θ0 − c t) and no costate names. No drill numbers appear. The targeting example uses
a target (20 km, 1700 m/s) that differs from the notebook's (18 km, 1680 m/s), shows no
Newton iteration history and no constant-pitch or linear-pitch comparison (notebook
exercise), and is solved in the scene code with `scipy.optimize.root` (a root finder, as
the narration says), so the repository holds no reference solution of `lts_target`.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | The Space Shuttle flew an open-loop (stored) pitch profile through the atmosphere (the Shuttle's open-loop tables use Mach number as the independent variable); its exo-atmospheric flight started at roughly 43 km after the two solid boosters were jettisoned; from there PEG guided the orbiter to the target orbit. | Mahajan & Condon 2025, p. 1; Hanson et al. 1995, pp. 308, 311 | page images |
| 2 | PEG (like IGM) had to be run repeatedly; the Shuttle used a 1.94 s delay between PEG calls; PEG is based on the linear tangent optimal guidance law ("the steering law inside it"). | Mahajan & Condon 2025, p. 2 | page image |
| 3 | Recap of M08 L5: Hill's (Clohessy–Wiltshire) equations are linear, for near-circular orbits; the term multiplied by time in the in-track equation is the drift; Monte Carlo draws random numbers and repeats; its uncertainty goes as 1/√N. | Vallado §6.8, p. 393 (Hill's/CW equations), p. 396 (drift term); Hanson & Beard 2010, pp. 1–2 | page images |
| 4 | Model: point mass, vertical plane, flat planet, uniform gravity pointing down, no drag and no lift; state x, h and their rates. | lesson m09 L1 "The model in this lesson"; Mahajan & Condon 2025, Eqs. (1)–(2), p. 3 (r̈ = g + (T/m) û) | page image; lesson text |
| 5 | Both angles from the local horizontal: θ thrust direction, γ velocity direction. | Mahajan & Condon 2025, Eq. (20), p. 6 (in-plane thrust angle "measured from the horizontal direction"); Han et al. 2024, p. 4 (γ flight-path angle) | page images |
| 6 | Full thrust; mass flow = thrust / exhaust speed; exhaust speed = I_sp g0; mass drops, thrust acceleration grows. | Mahajan & Condon 2025, Eq. (3), p. 3 (ṁ = −T/c), p. 5 (thrust at its maximum the whole burn); Vallado §6.7, p. 373 (ideal rocket equation Δv = g I_sp ln(…)) | page images |
| 7 | Key: the steering law rests on the flat-planet, uniform-gravity, full-thrust model. | Mahajan & Condon 2025, p. 2 (flat-Earth assumption, linear tangent law), p. 5 (constant gravity for the costate dynamics; thrust at maximum) | page images |
| 8 | A simple open-loop pitch profile flies at zero angle of attack through the high-dynamic-pressure region; the load indicator Qα is the product of dynamic pressure and angle of attack. | Hanson et al. 1995, p. 309 (method 1), p. 313 (Q-α definition) | page images |
| 9 | Thrust aligned with the velocity: gravity alters the flight-path angle — the gravity turn. | Han et al. 2024, §II.A, p. 4 | page image |
| 10 | V̇ = a − g sin γ, γ̇ = −g cos γ / V; the source treats a landing (−T); for an ascent +a. | Han et al. 2024, Eqs. (1a)–(1b), p. 4 (constant mass; sign of the thrust term converted) | page image |
| 11 | In one NASA (MSFC) design method the vehicle lifts off vertically, then pitches over at a few constant rates (Hanson's Method 2 procedure); in a gravity turn, the early pitch-over sets up the whole turn (Eq. 1b and the computed fan, not Hanson). | Hanson et al. 1995, p. 314; Fig. 4, p. 315 | page images |
| 12 | On a round planet the local horizontal turns as the vehicle flies downrange: one extra term in the turn rate (not shown: D1); check: at circular speed and level flight the path does not turn. | Ridderhof et al. 2022, §II, Eq. (1e), p. 5 (term not shown); Chapman 1958, Eq. (6), p. 11 (vertical acceleration g − u²/r: zero at circular speed) | page images |
| 13 | Key: thrust along the velocity, gravity turns the path; the turn is fastest at low speed (γ̇ ∝ 1/V), so the early pitch kick decides it. | Han et al. 2024, §II.A, Eq. (1b), p. 4; fan computed | page image; numeric |
| 14 | Launchers typically switch to closed-loop vacuum guidance — IGM (Saturn vehicles), PEG (Shuttle) — is typically released just after the vehicle leaves the bulk of the atmosphere. | Hanson et al. 1995, p. 310 (and p. 308: two phases, open loop then closed loop) | page images |
| 15 | Problem: minimum propellant with thrust at its maximum for the whole burn; then the mass flow is fixed and less propellant means a shorter burn. | Mahajan & Condon 2025, Eq. (4), p. 4 (J = −m(t_f)); p. 5 (thrust at maximum the whole burn); Eq. (3) (ṁ = −T/c) | page images; the "shorter burn" step is arithmetic |
| 16 | Pontryagin's principle: a Hamiltonian with one costate per state; λ̇ = −∂H/∂(state). H on screen = lesson's specialisation of Eq. (5) (flat planet, known a(t)). | Mahajan & Condon 2025, Eqs. (5), (6), (10)–(11), p. 4 | page image |
| 17 | Three facts: H has no x, h ⇒ λ_x, λ_h constant (constant gravity); x_f free ⇒ λ_x = 0; optimal thrust along −λ_v. | Mahajan & Condon 2025, p. 5 (constant gravity: λ_r constant), p. 6 (free downrange ⇒ λ_r1 = 0, from Eq. 15), Eq. (6), p. 4 | page images |
| 18 | Linear tangent law: tan θ(t) = tan θ0 − c t ("tangent of the optimal in-plane thrust angle is a linear function of time"); two numbers define the steering. | Mahajan & Condon 2025, text before Eq. (22), p. 6; Hanson et al. 1995, p. 319 | page images (law in the lesson's form; Eq. 22 itself not shown) |
| 19 | The costate equations contain no thrust term ⇒ the law holds for any known a(t); fixed downrange ⇒ bilinear tangent law. | Mahajan & Condon 2025, Eqs. (10)–(11), p. 4; Eq. (21) and text, p. 6; p. 2 (bilinear form for fixed downrange) | page images |
| 20 | Key: in vacuum, over a flat planet, with the downrange free, steering with a tangent that is linear in time is optimal. | Hanson et al. 1995, p. 319 ("optimal for flight in a vacuum over a flat Earth"); Mahajan & Condon 2025, p. 6 | page images |
| 21 | Three unknowns, three conditions: a two-point boundary-value problem. | Mahajan & Condon 2025, p. 6 (TPBVP, unknowns t_f and costates) | page image |
| 22 | Round planet, coasting (no thrust, lift or drag; Chapman's equations hold "in the absence of thrust-type forces"): vertical acceleration = g − u²/r (u horizontal speed); u²/r is the centrifugal term; the flat model leaves it out. | Chapman 1958, Eq. (6), p. 11; pp. 1, 15 ("gravity minus centrifugal force") | page image (p. 11); text (pp. 1, 15) |
| 23 | Lunar radius 1738.0 km, μ = 4902.799 km³/s²: u²/R ≈ 1.66 m/s² at 1.7 km/s, g ≈ 1.62 m/s²; they almost cancel. | Vallado Table D-3, p. 1041; numbers computed | page image; numeric |
| 24 | Near burnout the flat model overstates the net pull down; PEG keeps the linear tangent form, uses a more accurate state prediction at the final time, and is run repeatedly. | Chapman 1958, Eq. (6), p. 11; Mahajan & Condon 2025, p. 2 | page images |
| 25 | Key: the flat model gives the structure of the steering law ("exact" removed); near orbital speed the loop must correct it repeatedly. | Mahajan & Condon 2025, p. 2 ("due to these simplifications … run repetitively … to update the steering commands") | page image |
| 26 | Recap (key, one block): one model (flat planet, full thrust, angles from the horizontal); gravity turn and early kick; in vacuum, over a flat planet, with the downrange free, the pitch tangent drops linearly in time; the three unknowns are found by flying and correcting; near orbital speed the centrifugal term almost cancels gravity, so the loop keeps correcting. | Mahajan & Condon 2025, pp. 2, 5, 6, Eq. (22); Han et al. 2024, Eqs. (1a)–(1b); Chapman 1958, p. 11 | as rows 7, 13, 18, 21, 23–25 |

## Computed on screen (no citation needed)

- Example vehicle (the notebook's): F = 15 600 N, m0 = 4900 kg, I_sp = 311 s, g0 = 9.80665:
  ṁ = 5.11 kg/s, a(0) = 3.18 ≈ 3.2 m/s², a(400 s) = 5.47 ≈ 5.5 m/s² (asserted).
- Turn rate at γ = 85°, g = 1.62: 0.27 °/s at 30 m/s, 0.008 °/s at 1000 m/s (ratio 33,
  "more than thirty times slower") (asserted).
- Gravity-turn fan (flat Moon, the example vehicle, thrust along the velocity, start 30 m/s,
  γ0 = 84°, 86°, 88°, 420 s): end flight-path angles 12°, 29°, 55° (asserted); curves are
  the integrated paths.
- Targeted example (flat Moon, g = 1.62, target h_f = 20 km, v_x,f = 1700 m/s, v_h = 0):
  first guess θ0 = 45°, c = 0.001 1/s, t_f = v_x,f/a(0) = 534 s ≈ 9 min (lesson's
  suggested start) → misses +104 km, +339 m/s, +534 m/s; solution (scipy.optimize.root)
  θ0 = 39°, θ_f = 7°, t_f ≈ 439 s, misses 0 (asserted). θ(t) deviates from the straight
  chord by up to 2.1° (asserted); tan θ(t) is a straight line.
- Sliding-point picture: the point moves along a vertical line at constant speed from
  tan θ0 to tan θ0 − c t_f of the solved example.
- u²/R = 1700²/1 738 000 = 1.66 m/s²; μ/R² = 1.62 m/s²; circular speed at the surface
  radius 1680 m/s (asserted; 1700 m/s is above it).
- Recap of M08: CW relative motion of a deputy 200 m below a circular chief (period
  5554 s, sketch scale), integrated from Vallado's Hill equations: drifts ahead; Monte
  Carlo cloud: 300 samples of a fixed 2-D Gaussian (seed 9), illustration only.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| `[x, h, v_x, v_h]`, `v̇_x = a cos θ`, `v̇_h = a sin θ − g` | Mahajan & Condon Eqs. (1)–(2), p. 3, with Eq. (20), p. 6 (α = 0); lesson model |
| `a(t) = F/m(t)`, `ṁ = F/(I_sp g0)` | Mahajan & Condon Eq. (3), p. 3 (c = exhaust speed); Vallado p. 373 (g I_sp); lesson |
| `Qα = dynamic pressure × α` | Hanson et al. p. 313 |
| `V̇ = a − g sin γ`, `γ̇ = −g cos γ / V` | Han et al. Eqs. (1a)–(1b), p. 4 (thrust sign converted for ascent) |
| "circular speed, level flight ⇒ γ̇ = 0" | lesson check; Chapman Eq. (6), p. 11 (g − u²/r = 0 at circular speed) |
| `H = λ_x v_x + λ_h v_h + λ_vx a cos θ + λ_vh (a sin θ − g)` | lesson (specialisation of Mahajan & Condon Eq. (5), p. 4) |
| `λ̇ = −∂H/∂(state)` | Mahajan & Condon Eqs. (10)–(11), p. 4 |
| three facts (λ_x, λ_h constant; λ_x = 0; thrust along −[λ_vx, λ_vh]) | Mahajan & Condon p. 5, p. 6, Eq. (6) |
| `tan θ(t) = tan θ0 − c t` | lesson; Mahajan & Condon p. 6 (linear in time; Eq. 22 in costate form not shown); Hanson p. 319 |
| `p = (tan θ0, c, t_f)`, `F(p) = [h(t_f) − h_f; v_x(t_f) − v_x,f; v_h(t_f)] = 0`, `p ← p − J⁻¹F(p)` | lesson "Targeting" (notebook method; not a source claim) |
| `−v̇_h = g − u²/r`, label "coasting: no thrust, no lift, no drag" | Chapman Eq. (6), p. 11 (his v = vertical velocity; no thrust in his model; lift and drag terms dropped) |
| `u²/R ≈ 1.66`, `g ≈ 1.62 m/s²`, `R = 1738 km` | Vallado Table D-3, p. 1041; computed |

## Lesson text versus sources

- The lesson cites Hanson et al. 1995 "p. 322" for "linear tangent steering is optimal in
  vacuum over a flat Earth". The sentence is on **p. 319** (PDF page 13, page image read);
  p. 322 is about BOMAAG and closed-loop atmospheric guidance. The lecture cites p. 319.
  The same row (claim 18) in `sources/m09.md` has the same page.
- The lesson says a launcher "usually" flies at zero angle of attack in the high-Q region
  (Hanson pp. 309–310, 314). Hanson p. 309 gives zero angle of attack as an example of a
  simple open-loop profile ("for example, nominally fly zero angle-of-attack through the
  high dynamic pressure region"); the definition of Qα is on p. 313. The lecture says "A
  simple pitch profile flies at zero angle of attack", which matches the source.
- Mahajan & Condon's Eqs. (21)–(22) carry a leading minus sign that does not follow from
  Eqs. (16) and (20) (already recorded in `sources/m09.md`). The lecture shows only the
  lesson's form tan θ = tan θ0 − c t and the source's sentence that the tangent is linear
  in time.
- Lunar μ: lesson 4902.8 km³/s², Vallado Table D-3 4902.799 (rounding only).

## Left out (no source read, or a spoiler)

- The round-planet γ̇ (Ridderhof Eq. 1e reduced): derivation D1.
- The costate solution and Eqs. (16), (21), (22): derivation D2.
- Newton iteration history, scaling, line search details, and the constant-pitch and
  linear-pitch comparisons: notebook work.
- The analytic gravity-turn solution of Han et al. (Eqs. 3–5): not part of the lesson.
- Brand et al. 1973 (UPFG): not needed for the lecture.

## Narration changes for the voice (Phonon, Preston)

Changes after the fast checks (Whisper or the signal checks found no clean take):

- "Clohessy Wiltshire" (heard "chlohesi") → "Hill equations" (Vallado p. 393 gives both names;
  the screen says "CW").
- "their two rates" (heard "there are") → "the rates of both"; "the flight path angles"
  instead of "their".
- "the thrust acceleration a grows" (heard "gross", then the lone "a" dropped) → "the thrust
  acceleration increases".
- "That adds one term to the turn rate" (heard "turn") → "one more piece to the turn rate".
- "the x costate is zero" (heard "acosta") → "the costate of x is zero".
- "the example we solve next" (heard "solved") → "the example from the next chapter".
- "seventeen hundred meters per second" (Whisper writes digits) → "one point seven kilometers
  per second"; the question in chapter 5 now says "near orbital speed" (the value is on screen).
- "a small c" (heard "sea") → "a small turning rate".
- "Let's try it" and "The first guess is" triggered the style check (prompt words) → "Here is
  an example", "We start from".
- Short signal hiccups (40–70 ms) in eight blocks: reworded until a clean take was found
  (intro, fan, D2 law, chapter-3 key, centrifugal term, chapter-5 key, recap).
- Chapter 1 numbers block: hiccups around the sentence break → one flowing block ("Now put in the
  numbers of the notebook's example vehicle. …"); "five and a half" (Whisper writes 5.5) →
  "five point five".
- The two recap key blocks are merged into one (no 1.4 s gap between them); "almost cancels"
  (Whisper inserted a word) → "nearly cancels"; the gravity-turn recap sentence had a short
  hiccup in three wordings and now reads "A gravity turn keeps the thrust on the velocity, so
  the first kick shapes the whole turn".
- "PEG" and "IGM" are spoken as letters (framework rule for all-capital words).
- Listen check (faster-whisper small.en on the clips of the first full render): Pontryagin,
  Hamiltonian, bilinear, centrifugal, Q alpha, IGM, PEG, Saturn, Hill, Monte Carlo heard
  correctly. "costate" was heard as "cost state" in one block (the voice stresses "cost") and as
  "kostate" in another: respelling requested (PHONON_RESPELL: costate → "co-state").

## Final render and audits (2026-12-09)

- Render: 8.7 min, 45 say blocks, 1385 words, 26 citations, 0 VISUAL, 0 AUDIO, 0 style warnings;
  silences > 1.2 s only at the four intended think pauses (2.93, 3.47, 5.86, 7.45 min).
- Frame review: a frame at the end of every say block, and 1 frame/s over the moving passages
  (intro sketch, a(t) curve, gravity-turn fan, round planet, sliding point, θ(t) plot,
  targeting, centrifugal plot); no overlaps or clipping left.
- Audio audit (`gnclab.audio_audit`): 0 clipping, 0 clicks, 0 overlaps; two recogniser
  items, both checked by transcribing the clip with faster-whisper small.en (beam 5):
  "costate" written "kostate" (same sound; spelling only) and "nearly" written "merely" in the
  recap (heard as "nearly" on re-transcription). Open: "costate" is heard as "cost state" in
  the "Three facts" block — respelling requested.

## Changes after the independent claim check (verification.md)

- #17: the Hanson procedure is now "pitches over at a few constant rates" (Method 2); the link to the
  gravity turn is a separate sentence based on Eq. (1b) and the computed fan.
- #22: "launchers typically switch" (Hanson p. 310: "Typically … released just after …").
- #32 and the recap: optimality now states "with the downrange free" and "a tangent that is linear in
  time" (Mahajan & Condon p. 6; fixed downrange gives the bilinear form).
- #38: Chapman's Eq. (6) has no thrust: the narration says "When you coast", the label says
  "coasting: no thrust, no lift, no drag".
- #42: "exact" removed ("the structure of the steering law").
- Layout: the gravity-turn sketch now starts with a short vertical segment; the "vertical lift-off,
  then pitch-over" label sits below the path with an arrow to the corner; the thrust label moved
  clear of it; "γ = 85°, g = 1.62" moved up away from V̇; "stored pitch table" is two lines away from
  the PEG path; the u²/r plot has a dashed 1.7 km/s tick.
- "costate" is now respelled by the framework (PHONON_RESPELL, "co state"); the text keeps "costate".
- Re-render after the check: 8.9 min, 45 blocks, 1410 words, 0 VISUAL, 0 AUDIO, only the four think
  pauses; audio audit 45 clips 0 problems, mp4 0 clipping/clicks/overlaps. Listen check (faster-whisper,
  beam 5) of the changed blocks and of "costate" (#24, #25): heard as "co-state" in all; changed
  blocks heard as written. In #31 the transcript drops the first word "In"; the take check and the
  audit pass it.
