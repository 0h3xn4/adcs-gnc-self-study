# m10.L4 — Verification and validation: claims table

Lecture source: `lectures/m10/L4_verification_validation.py` (six ideas, each ending in a
quick check, a prediction pause or a key sentence; recap as a picture montage;
layout, helpers and colours from the approved M01 lectures and M10 L2).

Keys and open sources (downloaded in this session to `$S/open/`):

- **NASA SE Handbook** = *NASA Systems Engineering Handbook*, NASA/SP-2016-6105
  Rev 2, NTRS 20170001761 (in `$S/open/seh/`). Printed page numbers (printed =
  PDF page − 13).
- **Hanson & Beard 2010** = J. M. Hanson, B. B. Beard, *Applying Monte Carlo
  Simulation to Launch Vehicle Design and Requirements Analysis*,
  NASA/TP-2010-216447, NTRS 20100038453 (in `$S/open/hanson/`). Printed page
  numbers (printed = PDF page − 18).
- **Thulin 2013** = M. Thulin, *The cost of using exact confidence intervals for a
  binomial proportion*, arXiv:1303.1288v1 (in `$S/open/thulin/`; printed page =
  PDF page).
- **O'Neill 2021** = B. O'Neill, *Mathematical properties and finite-population
  correction for the Wilson score interval*, arXiv:2109.12464 (in
  `$S/open/oneill/`; "Page n of 24").
- **Gundy-Burlet 2013** = K. Gundy-Burlet, *Validation and Verification of LADEE
  Models and Software*, AIAA 2013, NTRS 20130011682 (in `$S/open/gundy/`; page
  numbers as printed at the page foot).

"Page image" means that I read the passage or equation from a rendered image of
the page, not from the text layer. Page images read in this session: NASA SE
Handbook pp. 108, 116, 142, 152, 239; Hanson & Beard pp. 4, 5, 8, 14, 16, 19, 29,
60; Thulin pp. 3, 4, 6; O'Neill p. 4; Gundy-Burlet pp. 3, 4, 5. Text layer read
in addition: NASA SE Handbook pp. 150, 151, 236–238, 240; Hanson & Beard pp. 1,
7, 21–22, 58–61, 82–83; Thulin pp. 1–2, 5; O'Neill pp. 1–3.

**Not used (gap).** The lesson cites ECSS-E-ST-10-02C Rev.1 for the four ECSS
verification methods and their order, inspection of code against coding
standards (§5.2.2.5), simulation as analysis (§5.2.2.3) and the test-report
contents (Annex C). ecss.nl is not reachable from this container and I found no
other official copy, so I could not read those pages. The lecture makes no
ECSS-specific claim: it names NASA's four methods (Handbook p. 108) and Monte
Carlo as analysis (Handbook p. 142), and it leaves out the test-report section
and the inspection example. NASA TM-20200012040 (worst-case execution time in
PIL/HIL, lesson §"From SIL to HIL") returned "not found" from NTRS; that claim is
left out as well.

**Conventions (lesson m10 L4, kept exactly).** R-01 as worded in the lesson; k
passes in n runs, p̂ = k/n, α = 1 − confidence; for the zero-failure rule R =
pass probability to show and C = confidence, with the lesson's inequality
R^n ≤ 1 − C. Thulin writes X for the number of successes and α for 1 −
confidence; Hanson & Beard count failures (k, N) and write β_L, β_U for the
error probabilities. The lecture uses the lesson's symbols. No lesson-versus-
source discrepancy found. One wording note: the lesson attributes the
"inside the model" warning to Hanson & Beard §1.2; the text is on p. 5 (§1.2
continues there), as cited here.

**Examiner rule.** Not shown or spoken: the real-valued n of D7 (only the lesson's
inequality and a computed curve are shown; the narration points to "derivation
D seven"), the Wilson centre or half-width (D8, drill g_wilson; the intervals are
computed bars for n = 40, not a drill size), the beta-quantile parameters of
Clopper–Pearson (the lesson asks the learner to find them; the lecture code solves
the binomial-tail definition by bisection), the closed-form zero-failure bound
(drill g_zero_fail_bound), σ = b/√3 (drill g_uniform_std), any fraction outside
k σ (drill g_three_sigma), the lesson's "Check yourself" questions as asked, and
the notebook question (p = 0.97 with n = 30, 100, 300; the lecture uses p = 0.95
with n = 40 and 400). The lecture does not describe how the grader checks the
functions.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | For NASA's Ares I launch vehicle, Monte Carlo trajectory simulations were run; the Monte Carlo process varies each uncertainty at random (propulsion, aerodynamics, winds), runs the end-to-end simulation, loops many times and compiles the statistics. | Hanson & Beard 2010, §1.1, p. 4, Fig. 1; §2.4.1–2.4.2, pp. 15–16 (Ares I aero, J-2X engines); §4.5, p. 29 ("trajectory simulations for Ares I") | page images |
| 2 | Recap of L3: Python design model and C flight code must agree within a tolerance; no dynamic memory, no recursion, a status from every function; never output NaN/Inf, a bad value corrupts every later step. | lesson m10 L3 (course rules) | text |
| 3 | Verification: "was the product done right", objective evidence that every "shall" statement in the requirements document or specification is met; validation: "was the right product done", the system functions as expected in its intended environment. | NASA SE Handbook, §5.4, p. 116 | page image |
| 4 | For a simulation model, validation determines how well the model reflects reality; the simulation should eventually be validated with flight data. | Gundy-Burlet 2013, §III, p. 3; Hanson & Beard 2010, §3, p. 19 | page images |
| 5 | Monte Carlo results depend heavily on correct input uncertainties and on correct modelling of the system. | Hanson & Beard 2010, §1.2, p. 5 | page image |
| 6 | Quick-check answer and key: the runs verify the design inside the model; only comparison with reality validates the model; verification checks against requirements, validation against the real world. | from rows 3–5 | as rows 3–5 |
| 7 | NASA's requirement checklist asks whether requirements are free of unverifiable terms, listing "quickly", "easily" and "other 'ly' words" ("precisely" is an -ly word). | NASA SE Handbook, App. C.4, p. 239 | page image |
| 8 | A good requirement gives a measurable value and its tolerance (complete with tolerances; a means to measure accomplishment); the course's R-01 also states the conditions (lesson form; the noise condition is "the nominal sensor noise of Lesson 2", lesson m10 L4 line 36, = lesson m10 L2 R-HOVER "with the nominal noise"; 2026-12-15, SRC-V09-02: was "the sensor noise of Table 2", a table that does not exist). | NASA SE Handbook, App. C.2, p. 236; App. C.4, p. 239; lesson m10 L4 (R-01) | text (p. 236); page image (p. 239); lesson text |
| 9 | NASA's four verification methods: analysis, demonstration, inspection, test; analysis includes modelling and simulation; a Monte Carlo simulation is named as analysis. | NASA SE Handbook, §5.3 box "Methods of Verification", p. 108; Verification Plan, p. 142 | page images |
| 10 | The hover requirement is verified by analysis in SIL; real tests add the test method in HIL and flight (Handbook example: Monte Carlo simulation as analysis plus actual tests on a few key cases; test = use of the end product to obtain detailed data). | NASA SE Handbook, p. 142; p. 108 | page images |
| 11 | Traceability links requirements and tests in both directions (bidirectional traceability between requirements and test plans and procedures); a verification matrix shows how each "shall" is verified. Gap / orphan are the lesson's terms. | NASA SE Handbook, §6.2.1.2.2, p. 152; App. D, p. 240; lesson m10 L4 | page image (p. 152); text (p. 240) |
| 12 | LADEE kept its traceability in order with naming conventions: regression suites could generate a manifest of all expected test artifacts, with bidirectional traceability between low-level requirements, models, test suites and metrics. | Gundy-Burlet 2013, §VI, p. 5 | page image |
| 13 | One nominal run proves little: Monte Carlo is used when inputs or processes are not completely deterministic (which they never are). | Hanson & Beard 2010, §1.2, p. 5 | page image |
| 14 | Distributions should come from the subsystem experts; if unknown, a uniform distribution is typically a conservative choice: values near the edge are as likely as in the centre. | Hanson & Beard 2010, §2.4, p. 14; §2.3.3, p. 14 | page image |
| 15 | Plant gets the dispersed values, the controller keeps the nominal ones (two worlds of L2). | course rule, lessons m10 L2 and L4 | lesson text |
| 16 | A reused seed regenerates the entire random sequence (a boon to debugging); failed runs or significant outliers should always be investigated, even if a certain number of failures are allowed. | Hanson & Beard 2010, §4.5, p. 29; §3, p. 19 | page images |
| 17 | Underestimating the input variations usually leads to underestimated output variations (toy campaign computed on screen). | Hanson & Beard 2010, §1.5, p. 8 | page image; numeric |
| 18 | Key: model the uncertainties too small and the campaign hides the failures. | Hanson & Beard 2010, §1.5, p. 8; §1.2, p. 5 | as row 17 |
| 19 | Clopper–Pearson lower bound: the p at which P(X ≥ k) = α/2 (Thulin Eq. 1); Hanson & Beard Eq. 35 is the same definition in failure counts. | Thulin 2013, §2.1, p. 3, Eq. (1); Hanson & Beard 2010, App. B.2, p. 60, Eq. (35) | page images; numeric |
| 20 | Upper bound from the other tail (Eq. 2); exact intervals have coverage at least 1 − α for all p (conservative). | Thulin 2013, §2.1, p. 3, Eq. (2); abstract and §1, pp. 1–2 | page image (p. 3); text (pp. 1–2) |
| 21 | Wilson is usually shorter (exact intervals are wider by construction than the best approximate ones; "usually" as in the lesson); Wilson stays in [0, 1]; Wald p̂ ± z√(p̂q̂/n) has erratic coverage and is not recommended. | Thulin 2013, §1, p. 2; §2.3, p. 6; O'Neill 2021, §1, p. 4, Thm. 4 | page images (p. 6, O'Neill p. 4); text (p. 2) |
| 22 | Quick-check answer: at p̂ = 1 the Wald width is zero (computed); Wilson keeps a positive width (O'Neill Thm. 5) and Clopper–Pearson a lower bound below one. | computed; O'Neill 2021, p. 4, Thm. 5 | numeric; page image |
| 23 | Key: state a pass fraction with its confidence bound (success probability is a predicted parameter with a confidence interval around it). | Hanson & Beard 2010, App. B.1, p. 58; Thulin 2013, §2.3, p. 6 | text (p. 58); page image (p. 6) |
| 24 | With true pass probability R and independent runs, P(all n pass) = R^n (binomial formula with zero failures). | Hanson & Beard 2010, App. B.2, p. 58, Eq. (34); Thulin 2013, §2.1, p. 3, Eq. (1) with X = n | text (p. 58); page image (p. 3) |
| 25 | If R^n ≤ 1 − C, all-pass supports p ≥ R with confidence C (one-sided Clopper–Pearson bound; lesson rule). | lesson m10 L4; Thulin 2013, §2.1, p. 4, Eq. (5) and the symmetry remark | page image |
| 26 | Key: plan the campaign size first; 230 runs (zero failures) and 388 (one failure) for R = 0.99, C = 0.9 (lesson values, recomputed); D7 named. | lesson m10 L4 | numeric |
| 27 | LADEE test environments: workstation simulation (models only), processor-in-the-loop on inexpensive flight-like processors, hardware-in-the-loop with flight avionics engineering development units. | Gundy-Burlet 2013, §V, pp. 4–5 | page images |
| 28 | PIL was useful for testing software integration, timing, communications and the impact of communication delay on control; HIL gave definitive answers on integrated performance and resource utilization. | Gundy-Burlet 2013, §V, p. 5 | page image |
| 29 | LADEE tested interfaces early ("Travelling Road Show"); where this was not done, critical defects were found in spacecraft integration. | Gundy-Burlet 2013, §V, p. 5 | page image |
| 30 | The lab's HIL: real flight computer, real flight code; PC simulates the plant and sends sensor data over a serial link; sensors and air still simulated; real aerodynamics only in flight. | course lab setup, lesson m10 L4 | lesson text |
| 31 | Same scenarios and pass criteria at every level (course rule); the NASA handbook quotes the related saying "Test as you fly, and fly as you test" (in its definition of Test; the handbook does not tie it to the course rule). | lesson m10 L4; NASA SE Handbook, §5.3 box, p. 108 | lesson text; page image |
| 32 | Recap (key, one block): rows 6, 11, 18, 23, 25 and 31. | NASA SE Handbook pp. 116, 152; Hanson & Beard pp. 5, 8, 60; Thulin pp. 3–6; Gundy-Burlet pp. 4–5 | as above |

Notes: the mission is written "Ladee" in the narration so that the voice says it
as a word; the screen shows "Ladee" in the chapter 2 caption only. "Ares I" is
written "Ares one". The rocket in the intro and the trajectory fan are a sketch
(captioned "sketch"); the fan curves are not Ares I data. The intro recap uses
the previous lesson in course order, M10 L3 (lesson Markdown; no lecture file
exists for it). The quick check in chapter 6 ("what changed between SIL and
HIL?") is reasoning from the lesson's list of what HIL adds (row 28 and the lab
setup), given as advice, not as a sourced claim.

Narration changes after the first renders (audio checks): "every shall in the
requirements" became "every requirement in the specification" (Whisper heard
"shalom" / "Shell"; the source's "every 'shall' statement in the requirements
document or specification" supports both wordings); "R zero three" became
"Requirement three"; "for every p" became "for every possible p value"; small
rewordings of three blocks to remove 50–70 ms hiccups. Listen-check of the clips
cut from the mp4 (faster-whisper small.en): Monte Carlo, verification,
validation, traceability, dispersion, deterministic, conservative, orphan,
Wilson, Wald, SIL, HIL heard correctly; "Ladee" heard "LaDee/LaDie" and
"Clopper" heard "Clauper/Kloper" (recogniser ambiguity on names, audible as
intended); "Ares one" heard "a Res 1" (stress on the second syllable: a
PHONON_RESPELL entry for "Ares" → "Air-eez" is requested).

Uncited blocks: course map, goals, agenda; the quick-check questions and
predictions; the computed scatter, intervals and curves; the matrix example
(R-01 … R-04, T1 … T4: invented for the picture); the key sentences "every
requirement needs a test, every test needs a requirement" (lesson definitions of
gap and orphan) and "keep everything else the same, and a difference between
levels points to its cause" (lesson reasoning); the notebook pointer.

## Computed on screen (no citation needed)

- Toy campaign, 200 runs (seeded normal samples, max hover error = |0.030 u| and
  |0.045 u|), limit 0.1 m: 0 of 200 fail with the small spread, a few fail with
  the true spread (counts asserted; no percentage shown).
- Pass-fraction scatter, true p = 0.95: central 95 % range of k/n is 0.875–1.0
  for n = 40 ("about 88 to 100 %") and 0.9275–0.97 for n = 400 ("about 93 to
  97 %") (scipy binomial quantiles, asserted).
- 37 of 40, 95 %: Clopper–Pearson (0.796, 0.984) from the tail definitions by
  bisection (P(X ≥ 37 | 0.796) = 0.025 asserted); Wilson (0.801, 0.974) as the two
  roots of the lesson's quadratic (numpy.roots); Wald (0.843, 1.007), above 1.
  Wilson shorter than Clopper–Pearson here (asserted).
- 40 of 40: Wald width 0; Wilson and Clopper–Pearson lower bounds < 0.95 (no value
  shown).
- Zero failures: 0.99^n ≤ 0.1 first at n = 230; one failure allowed:
  P(≤ 1 failure) ≤ 0.1 first at n = 388 (asserted; both values in the lesson).
- R-01 example trace (generic decaying oscillation) inside ±0.1 m for t ≥ 3 s
  (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| `Σ_{j=k}^{n} C(n,j) p_L^j (1 − p_L)^{n−j} = α/2` | Thulin p. 3, Eq. (1) (X → k); Hanson & Beard p. 60, Eq. (35) |
| `P(X ≥ 37)`, target `α/2 = 0.025` | Thulin p. 3, Eq. (1); computed |
| `p̂ ± z √(p̂(1 − p̂)/n)` (Wald) | Thulin p. 6, §2.3 |
| `P(all n pass) = R·R⋯R = R^n` | Hanson & Beard p. 58, Eq. (34) with zero failures; Thulin p. 3, Eq. (1) with X = n |
| `R^n ≤ 1 − C`, "p ≥ R with confidence C" | lesson m10 L4; Thulin p. 4, Eq. (5) with the symmetry remark |
| `0.99^n`, `1 − C = 0.1`, 230, 388 | lesson m10 L4; computed |
| `m = m_nom(1 + ε)`, `m_nom` | course model (lesson L4 dispersion table: uniform ± a tolerance) |
| R-01 text, ±0.1 m band, t = 3 s | lesson m10 L4 ("with the nominal sensor noise of Lesson 2"; screen line shortened to "with the nominal noise of Lesson 2" to fit the width, as lesson m10 L2 words R-HOVER) |
| four methods, "Test as you fly, and fly as you test." | NASA SE Handbook p. 108 |

## Render and audit (final)

Final render (after the claim-check fixes): 9:01 (540.7 s), 51 say blocks, 1,377 words, 31 citations, 0 visual
findings, 6 long silences (the 4 quick-check pauses and 2 prediction pauses,
all intended). Frames reviewed at the end of every block and at 1 frame/s over
the Clopper–Pearson slide; the slide ends at p = 0.796, P(X ≥ 37) = 0.025.
Audio audit (whisper small.en): no clipping, clicks or overlaps; 5 speech items,
all recogniser ambiguities on names ("Ladee" → "ladi/ledie", "Clopper" →
"clauper/kloper", "its" → "it's", and "Ares one" → "Ares I", which is the correct name; the "CUT-START" marks fall on these name
starts and the clip transcripts begin with the full first word). Two blocks
keep a 60–70 ms "hiccup" flag in every take (zero-failure rule at 6.94 s inside
"confidence"; recap at 9.6 s, in the pause before "A campaign"); their
transcripts are word-perfect, and two rewordings did not remove the flag.

## Changes after the independent claim check

From `L4_verification_validation.verification.md` (v1: 0 WRONG, 3 UNSUPPORTED):

- #13 (UNSUPPORTED "and the conditions"): now "A good requirement gives a
  measurable value and its tolerance. Our hover requirement also states the
  conditions." Cite adds NASA SE Handbook App. C.4, p. 239.
- #19 (UNSUPPORTED "its matrix"): now "Ladee kept its traceability in order
  with naming conventions."; screen "→ manifest of all expected test
  artifacts" (Gundy-Burlet §VI, p. 5).
- #45 (UNSUPPORTED "As NASA's handbook puts it"): now "NASA's handbook quotes
  a related saying. Test as you fly, and fly as you test."
- #1 citation: Fig. 1 is in Hanson & Beard §1.1 (not §1.2); pp. 15–16 for
  §2.4.1–2.4.2.
- Optional points taken: #22 "usually a conservative choice" (source:
  "typically"); #29 "ninety five percent of all campaigns land between about
  eighty eight and one hundred percent" (central 95 % range, not the full
  range).
- Layout: the red X now stands beside "NaN, Inf"; goal continuation lines
  indented; the arrow to "reality" ends 0.2 earlier; the nominal hover run is
  drawn on top of the fan and all fan curves are clipped to the axes; the
  replay arrow starts at the right edge of the grid (row of run 37) and no
  longer crosses it; the fail counts moved right, away from the last dot; the
  PIL/HIL texts moved up-left and fade out before the interface text; the
  recap "requirements" chip is wider.
- Pronunciation: the framework now respells "Ares" (PHONON_RESPELL, added by
  the verifier); "Clopper" stays plain (no respelling tested better). The two
  hiccup flags with word-perfect transcripts are accepted.
