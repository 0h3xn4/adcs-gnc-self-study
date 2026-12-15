# Verification v1: m10.L4 "Verification and validation"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

> **Change (2026-12-15, source audit SRC-V09-02):** R-01 (#13, narration
> and screen) named "the sensor noise of Table 2"; no such table exists in
> the m10 lessons, brief or workspace. The lesson now says "with the
> nominal sensor noise of Lesson 2" (lessons/m10/L4_verification_validation.md
> line 36; lesson m10 L2 calls the same requirement R-HOVER "with the
> nominal noise"). Narration now: "with the nominal sensor noise of lesson
> two"; screen line: "R-01  In hover at 1 m, with the nominal noise of
> Lesson 2," (shortened so that the line fits the content width at font
> size 30 without SMALLFIT: 12.18 of 12.4 units). Claims table row 8 and
> the on-screen table row updated.

Verifier: independent agent. Lecture: lectures/m10/L4_verification_validation.py (51 `say` blocks; 31 cited, 20 uncited). Rendered video checked: scratchpad lectures_v4/m10/L4.mp4 (534.6 s, rendered after the last edit of the .py).
Claims table lectures/m10/L4_verification_validation.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: NASA SE Handbook Rev 2 pp. 108, 116, 142, 152, 239; Hanson & Beard 2010 pp. 4, 5, 8, 14, 60; Thulin 2013 pp. 2, 3, 4, 6; O'Neill 2021 p. 4; Gundy-Burlet 2013 pp. 3, 4, 5. Text layer read in addition: SE Handbook pp. 65–66, 150, 236, 240; Hanson & Beard pp. 1–3 (§1.1), 15–16, 19, 29, 58; Thulin p. 1; Gundy-Burlet pp. 6–7. Printed page offsets checked (SE Handbook printed = PDF − 13, Hanson & Beard printed = PDF − 18, Thulin and Gundy-Burlet printed = PDF).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m10L4/chk.py, own code: binomial tails summed with math.comb and solved with brentq, cross-checked with beta quantiles; Wilson from its closed form, not numpy.roots; Wald; binomial central 95 % ranges by cumulative sums; zero/one-failure campaign sizes by direct loops; toy campaign with seed 7; R-01 trace).
Conventions: same as lessons/m10/L4_verification_validation.md: k passes in n runs, p̂ = k/n, α = 1 − confidence with α/2 per tail, R = pass probability to show, C = confidence, R^n ≤ 1 − C. Thulin writes X for passes (same direction); Hanson & Beard Eqs. (35)–(36) count failures with β_L, β_U: the on-screen sum is Thulin Eq. (1) with X → k, and Hanson & Beard Eq. (35) has the same form for the complementary event. No lecture/lesson mismatch. Lesson note (not a lecture defect): the lesson cites traceability as "Handbook §6.2, p. 150"; p. 150 defines bidirectional traceability as parent/child requirement links only, the requirement–test link is on p. 152 (§6.2.1.2.2), which the lecture cites correctly.
ECSS and NASA TM-20200012040: the lecture makes no claim that depends on them (four methods from the NASA Handbook only; no WCET, no test-report or inspection-of-code claim).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module ten, lesson four. It is the last lesson of the course" | CONFIRMED (citation location wrong) | Hanson & Beard p.4 (image) Fig. 1: randomly vary each uncertainty → models (propulsion, aerodynamics, winds) → end-to-end simulation → loop through many times → compile statistics; pp.15–16 §2.4.1–2.4.2 and p.29 §4.5: Ares I launch vehicle modelling and "trajectory simulations for Ares I"; p.19: Ares simulation at the preliminary design level. M10 is the last module (gnclab/content has m01–m10), L4 the last lesson. Rocket and fan captioned "sketch". But Fig. 1 is in §1.1 ("A Launch Vehicle Example"), not §1.2 (the §1.2 heading starts below the figure on p.4) | cite: "Hanson & Beard 2010, §1.1, p. 4, Fig. 1; §2.4.1–2.4.2, pp. 15–16; §4.5, p. 29" |
| 2 | "You are in the last lesson of Module ten. Lesson three moved the inner loop into C" | OK-uncited | course map (m10 L1–L4 titles match gnclab/content/m10.py); L3 moves the quaternion product, the filter step and the rate PID step to C (lesson m10 L3) | none |
| 3 | "First, a short look back. Your Python design model and your C flight code" | CONFIRMED | lesson m10 L3: back-to-back tests with a tolerance; rules table: no malloc/free, no recursion, every function returns a status, never output NaN or Inf ("corrupts every result computed from it"). Thumbnails match | none (the red X lies over the text "NaN, Inf": see layout) |
| 4 | "By the end, you can do four things" (key) | OK-uncited | goals; match the lesson objectives 1–3 (goal 1 = lesson "Two questions") | none |
| 5 | "Here is the plan. Six ideas, then a recap" | OK-uncited | agenda: 6 chapters + Recap | none |
| 6 | "Two questions sound alike, but they are not. Verification asks" | CONFIRMED | SE Handbook p.116 (image) §5.4: verification "the product was done right", objective evidence that every "shall" statement in the requirements document or specification was met; validation "the right product was done", functions in the expected manner in the intended environment | none |
| 7 | "For a simulation model, validation asks how well the model reflects reality" | CONFIRMED | Gundy-Burlet p.3 (image) §III: validation determines how well the computational model reflects reality (in the range of parameters of interest); Hanson & Beard p.19: the simulation should eventually be validated with flight data | none |
| 8 | "A Monte Carlo campaign lives inside the model. Its result depends on correct input uncertainties" | CONFIRMED | Hanson & Beard p.5 (image) §1.2: "heavily dependent upon correct uncertainties in the inputs ... and upon correct modeling of the system". "Inside the model" = lesson framing | none |
| 9 | "Time for a quick check. A thousand runs all pass" | OK-uncited | question | none |
| 10 | "No. The runs verify the design inside the model" | OK-uncited | follows from #6–#8 (lesson: "only inside the model") | none |
| 11 | "Verification checks against the requirements. Validation checks against the real world" (key) | CONFIRMED | SE Handbook p.116; Gundy-Burlet p.3 | none |
| 12 | "Here is a requirement. The vehicle shall hover precisely" | CONFIRMED | SE Handbook p.239 (image) App. C.4: "free of unverifiable terms (e.g. ... quickly, easily, clearly, other 'ly' words ...)"; "precisely" is an -ly word | none |
| 13 | "A good requirement gives a measurable value, its tolerance and the conditions" | UNSUPPORTED ("and the conditions") | SE Handbook p.236 App. C.2: "Complete with tolerances for qualitative/performance values": CONFIRMED; p.239 C.4: a means to measure the accomplishment, "measurable" (and p.66: performance as a quantitative measure). No checklist item on pp.236–239 asks for operating conditions; that part is the lesson's own R-01 form. R-01 text, ±0.1 m, t ≥ 3 s = lesson; computed trace inside ±0.1 m for t ≥ 3 s (max 0.023 m) | "A good requirement gives a measurable value and its tolerance. Our R-01 also states the conditions." and cite "NASA SE Handbook Rev 2, App. C.2, p. 236; App. C.4, p. 239; lesson m10 L4 (R-01)" |
| 14 | "Each requirement also gets a verification method. NASA names four" | CONFIRMED | SE Handbook p.108 (image) box "Methods of Verification": analysis (includes modeling and simulation), demonstration, inspection, test; p.142 (image): "running a Monte Carlo simulation (analysis)" | none |
| 15 | "So your hover requirement is verified by analysis in SIL" | CONFIRMED | p.142: Monte Carlo simulation (analysis) "and also running actual tests on a few of the key cases"; p.108 test = use of an end product to obtain detailed data; lesson: analysis in SIL, test in HIL and flight | none |
| 16 | "Traceability links requirements and tests, in both directions" | CONFIRMED | SE Handbook p.152 (image) §6.2.1.2.2: bidirectional traceability between requirements ... and test plans and procedures; p.240 App. D: the matrix "defines how all the requirements are verified". Matrix R-01…R-04 × T1…T4 invented for the picture | none |
| 17 | "Time for a quick check. A gap is a requirement with no test" | OK-uncited | question; definitions from the lesson | none |
| 18 | "Requirement three has an empty row. It is a gap" | OK-uncited | computed from LINKS: row R-03 empty, column T4 empty; highlights on R-03 and T4 correct | none |
| 19 | "Ladee kept its matrix in order with naming conventions" | UNSUPPORTED ("its matrix" from the cited §VI; screen "expected tests") | Gundy-Burlet p.5 (image) §VI: naming conventions let regression suites "generate a manifest of all expected test artifacts"; Simulink Report Generator gave "bi-directional traceability between low-level requirements, models, test suites and metrics": CONFIRMED. A verification matrix appears only in §VII, p.7 ("A summary verification matrix is also generated", per level-4 requirement), not on the cited page. Screen line "→ manifest of all expected tests": the source says test artifacts (libraries, harnesses, scripts) | Narration: "Ladee kept its traceability in order with naming conventions." Screen: "→ manifest of all expected test artifacts". (Or keep "matrix" and add "§VII, p. 7" to the cite.) |
| 20 | "Every requirement needs a test. And every test needs a requirement" (key) | OK-uncited | lesson definitions of gap and orphan | none |
| 21 | "One nominal run proves little. Inputs and processes are never completely deterministic" | CONFIRMED | Hanson & Beard p.5 §1.2: Monte Carlo is used "whenever inputs or processes are not completely deterministic (which they never are)" | none (layout: nominal run hidden, curve above the axis) |
| 22 | "Where do the distributions come from? From the people who know each subsystem" | CONFIRMED | Hanson & Beard p.14 (image) §2.4: distributions "should come from the subsystem experts"; if not known, uniform "is typically a conservative choice"; §2.3.3: values near the edge as likely as in the centre. "Only bounds known" = lesson table; "normal, for example sensor bias" = lesson table | none (optional: "usually a conservative choice", the source says "typically") |
| 23 | "Here is the rule for this module. The plant gets the dispersed values" | CONFIRMED | lesson m10 L4 (controller nominal, plant dispersed); lesson m10 L2 "two worlds". m = m_nom(1+ε) is the course model | none |
| 24 | "Keep the seed and every sample. A reused seed regenerates the same random sequence" | CONFIRMED | Hanson & Beard p.29 §4.5: the entire sequence can be regenerated if the seed is reused, "a boon to debugging"; p.19 §3: "Any failed runs or significant outliers should always be investigated, even if a certain number of failures are allowed". Rebuild from the index = lesson | none |
| 25 | "Before I show it. What happens if you model the uncertainties too small?" | OK-uncited | prediction question | none |
| 26 | "Let's simulate a toy case with two hundred runs" | CONFIRMED | Hanson & Beard p.8 (image) §1.5: underestimating input variations "will usually lead to an underestimate of the output variations". Computed (seed 7): 0 of 200 above 0.1 m with σ = 0.030, 2 of 200 with σ = 0.045; screen "0 of 200 fail", "2 of 200 fail" | none |
| 27 | "Model the uncertainties too small, and the campaign hides the failures" (key) | CONFIRMED | p.8 §1.5; p.5 §1.2: underestimated uncertainties can give "a design that is not flyable" | none |
| 28 | "Your campaign gives k passes in n runs. The fraction k over n only estimates" | OK-uncited | lesson; p = 0.95 line on screen | none |
| 29 | "With forty runs, the fraction lands anywhere from about eighty eight to one hundred percent" | OK-uncited | computed: central 95 % range of k/n = 0.875–1.000 (n = 40), 0.9275–0.970 (n = 400); bars = binomial pmf | none (optional: "in ninety five of a hundred campaigns, the fraction lands between ..." since the bars below 0.875 are visible and "anywhere" reads as the full range) |
| 30 | "So you state a confidence interval. Say thirty seven of forty runs passed" | CONFIRMED | Thulin p.3 (image) Eq. (1): lower limit p_L with Σ_{k=X}^{n} C(n,k) p_L^k (1−p_L)^{n−k} = α/2; Hanson & Beard p.60 (image) Eq. (35) same form. Screen sum = Eq. (1) with X → k, j as index. Computed: p_L = 0.7961, P(X ≥ 37 | 0.796) = 0.0249 → "0.025"; tail 0.001 at p = 0.70 and 0.601 at p = 0.92 (slide values) | none |
| 31 | "The upper bound works the same way, from the other side" | CONFIRMED | Thulin p.3 Eq. (2); p.1 abstract and §1, p.2: exact intervals have coverage at least 1 − α for all p. Computed CP (0.796, 0.984) | none |
| 32 | "The Wilson score interval is usually shorter, and it always stays inside zero to one" | CONFIRMED | Thulin p.2: exact intervals "by construction are wider than the best approximate intervals"; O'Neill p.4 (image) Thm. 4: 0 ≤ L ≤ U ≤ 1; Thulin p.6 (image) §2.3: Wald p̂ ± z√(p̂q̂/n), "particularly erratic coverage", "cannot be recommended for general use". Computed Wilson (0.801, 0.974), width 0.173 < CP 0.188; Wald (0.843, 1.007), dot beyond 1 | none |
| 33 | "Time for a quick check. Forty runs, forty passes" | OK-uncited | question | none |
| 34 | "Its width drops to zero. It claims that p is exactly one" | OK-uncited | computed: Wald 40/40 = (1, 1); CP lower 0.912, Wilson lower 0.912; O'Neill Thm. 5 (positive Wilson width) | none |
| 35 | "Never report a pass fraction without its confidence bound" (key) | CONFIRMED | Hanson & Beard p.58 App. B.1: success probability is a predicted parameter with a confidence interval around it; Thulin p.6 | none |
| 36 | "The most useful case is zero failures. Suppose the true pass probability were only R" | CONFIRMED | Hanson & Beard p.58 Eq. (34) with 0 failures; Thulin p.3 Eq. (1) with X = n | none |
| 37 | "If that chance is at most one minus C, a clean campaign supports the claim" | CONFIRMED | Thulin p.4 (image) Eq. (5) one-sided bound and the symmetry remark: with X = n the lower bound solves p_L^n = 1 − C, so p ≥ R with confidence C iff R^n ≤ 1 − C; lesson rule | none |
| 38 | "Before I show it. How many clean runs show ninety nine percent" | OK-uncited | prediction question | none |
| 39 | "Let's plot zero point nine nine to the n" | OK-uncited | computed: 0.99^229 = 0.1001, 0.99^230 = 0.0991 → 230; P(≤ 1 failure) ≤ 0.1 first at n = 388; both values in the lesson | none |
| 40 | "Plan the campaign size before you run it. Derivation D seven gives the exact n" (key) | CONFIRMED | lesson m10 L4 ("Plan the campaign size before you run it"; D7 named, not solved) | none |
| 41 | "Ladee tested its flight software on a ladder of test beds" | CONFIRMED | Gundy-Burlet pp.4–5 (images) §V: WSIM (workstation, Simulink modules only, early), PIL on inexpensive "flight-like" processors, HIL with flight avionics Engineering Development Units, used in different phases | none (optional: the tag "SIL" under LADEE's "workstation" is the course's name, LADEE calls it WSIM) |
| 42 | "Processor in the loop tested software integration, timing" | CONFIRMED | Gundy-Burlet p.5 §V: PIL useful for "software integration, timing and communications and the impact of communication delay on control algorithm performance"; HIL "definitive answers on integrated performance, resource utilization" | none |
| 43 | "Ladee also tested the real interfaces early" | CONFIRMED | Gundy-Burlet p.5 §V: "Travelling Road Show", interfaces tested long before integration; where TRS was not done, "critical defects found in spacecraft integration" | none |
| 44 | "In your lab's HIL, the real flight computer runs the real flight code" | CONFIRMED | lesson m10 L4 "From SIL to HIL": PC simulator, sensor data over a serial link, motor commands back, sensors and air simulated, real aerodynamics only in flight | none |
| 45 | "So run the same scenarios and pass criteria at every level" | UNSUPPORTED ("As NASA's handbook puts it") | first two sentences = lesson rule (cited as course rule): OK. SE Handbook p.108: the saying "Test as you fly, and fly as you test" is quoted ("As the saying goes") inside the definition of Test, without explanation (its pointer to §5.3.2.5 leads to no such section in this edition). The handbook does not say it about running the same scenarios at every level; "As NASA's handbook puts it" presents the course rule as the handbook's statement | "So run the same scenarios and pass criteria at every level. Then a difference between levels points to its cause. NASA's handbook quotes a related saying. Test as you fly, and fly as you test." |
| 46 | "Time for a quick check. Your hover test passes in SIL, but it fails in HIL" | OK-uncited | question | none |
| 47 | "Not the plant, and not the scenario. The flight computer, its timing and the serial link are new" | OK-uncited | reasoning from the lesson's lab set-up (#44) and PIL timing (#42) | none |
| 48 | "Keep everything else the same, and a difference between levels points to its cause" (key) | OK-uncited | lesson rule | none |
| 49 | "Here are the six ideas again, one picture each" | OK-uncited | transition | none |
| 50 | "Verification checks against requirements, and validation against reality" (recap, key) | CONFIRMED | repeats #11, #20, #27, #35, #37, #45 (first sentence only); pages as above. Thumbnails match | none |
| 51 | "Next, open the lesson notebook. Write the six functions" | OK-uncited | lesson "Do it": six functions, `gnclab check m10.L4`; D7, D8; projects/m10_sil_verification_campaign.md exists | none |

## Counts (51 blocks)

- CONFIRMED: 28 (1, 3, 6, 7, 8, 11, 12, 14, 15, 16, 21, 22, 23, 24, 26, 27, 30, 31, 32, 35, 36, 37, 40, 41, 42, 43, 44, 50)
- WRONG: 0
- UNSUPPORTED: 3 (#13 "and the conditions"; #19 "its matrix" / "expected tests"; #45 "As NASA's handbook puts it")
- OK-uncited: 20 (2, 4, 5, 9, 10, 17, 18, 20, 25, 28, 29, 33, 34, 38, 39, 46, 47, 48, 49, 51)

Total 28 + 0 + 3 + 20 = 51. One citation location to fix in #1 (§1.1, not §1.2, for Fig. 1).

## On-screen formulas and numbers

All correct (own code): CP 37/40 = (0.796, 0.984) by the tail definitions and by beta quantiles; P(X ≥ 37 | 0.796) = 0.0249 → "0.025"; target α/2 = 0.025; Wilson (0.801, 0.974), shorter than CP; Wald (0.843, 1.007) leaves [0, 1]; 40/40: Wald width 0, Wilson and CP lower 0.912 (not shown); spread of k/n for p = 0.95: 0.875–1.0 (n = 40) and 0.9275–0.97 (n = 400) → "about 88 to 100", "about 93 and 97"; 0.99^n ≤ 0.1 first at 230; one failure 388; real-valued n not shown; toy campaign 0 of 200 and 2 of 200; R-01 trace inside ±0.1 m for t ≥ 3 s. Formulas: Σ_{j=k}^{n} C(n,j) p_L^j (1−p_L)^{n−j} = α/2 (Thulin Eq. 1); p̂ ± z√(p̂(1−p̂)/n) (Thulin p.6); P(all n pass) = R^n (Hanson & Beard Eq. 34 with 0 failures); R^n ≤ 1 − C (lesson; Thulin Eq. 5); m = m_nom(1+ε) (course model). Spoken numbers match the screen.

## Examiner rule (drills g_success_run, g_zero_fail_bound, g_wilson, g_uniform_std, g_three_sigma; derivations D7, D8)

No spoiler found. Not shown or spoken: log(1 − C)/log(R) or the real-valued n 229.1 (D7; only the lesson's inequality, the curve and the integers 230/388, which the lesson states; 230 for R = 0.99, C = 0.9 is also one g_success_run draw, but the lesson already gives it, so the lecture reveals nothing new); the Wilson centre or half-width (D8, g_wilson; the n = 40 bars are not a drill size, n ∈ {20, 50, 100, 200, 500}); the closed form (1 − C)^(1/n) (g_zero_fail_bound; the cited Thulin pp. 3–4 contain it, but only the location is on screen); σ = b/√3 (g_uniform_std); a fraction outside k σ (g_three_sigma: the toy limit is 2.2 σ with n = 200, not a drill case, and only one sample's counts are shown); the beta-quantile parameters of Clopper–Pearson; the "Check yourself" answers; the notebook case p = 0.97, n = 30/100/300; how the grader checks.

## Frame review (one frame at the end of each block, contact sheets; extra zooms at 228 s and 282 s)

No clipped text, no text outside the frame, no heading overlap. Findings:

1. 29–48 s (#3): the red X is drawn over the text "NaN, Inf", which becomes hard to read. Move the X behind the text with lower opacity, or put the X beside the text.
2. 49–64 s (#4): the continuation lines "and trace it to tests" and "and say how sure you are" start at the same x as the numbers (Text drops the leading spaces), so they read as extra items. Indent them with `shift(RIGHT*…)`.
3. 111–123 s (#10, #11): the red arrow tip touches the label "reality". Add a buffer of about 0.15.
4. 217–228 s (#21): the white "nominal run" curve is drawn first and is hidden under the 24 blue dispersed curves, so the label "nominal run" points at nothing visible; also one dispersed curve rises above the top of the y axis near "hover error". Bring the nominal curve to the front (or dim the fan), and clamp the amplitude or raise the axis.
5. 263 s (#24): the yellow replay arrow from run 37 crosses over the grid squares. Route it above the grid.
6. 271–288 s (#26, #27): one red fail dot sits next to the "2" of "2 of 200 fail" (nearly touching). Move the count label to the right by about 0.3.
7. 424–444 s (#42, #43): "HIL: integrated performance, resource use" sits right on top of the "flight avionics" chip, and the interface text in #43 crowds the "HIL" tag; seven text items are on screen at once. Move the HIL text left/up or fade the PIL text before #43.
8. 497–521 s (#49, #50): in the first recap thumbnail the word "requirements" touches its chip border. Widen the chip or reduce the word to "requirements" at 28 with the small mark.

Narration vs screen: matched in every block (frame at the end of each block).

## Listen-check (faster-whisper small.en on the mp4 audio)

Whole audio transcribed with word timestamps (1,345 words). Heard correctly: Monte Carlo, verification, validation, traceability, orphan, dispersion, deterministic, conservative, Pearson, Wilson, Wald, SIL, HIL, processor/hardware in the loop, avionics, aerodynamics, alpha, p hat, recursion, tolerance, artifact, engagement, precisely, quickly. Heard wrong or ambiguous:

- "Ares one" (≈ 9 s) → "a Res 1": stress on the second syllable. PHONON_RESPELL entry needed (e.g. "Ares" → "Air-eez").
- "Clopper" (≈ 315 s, 361 s) → "Clauper": the vowel comes out as "aw". Probably a recogniser ambiguity on a name, but worth a respelling check ("Clopper" → "Klopper").
- "Ladee" (≈ 204 s, 410 s, 436 s) → "LaDie": acceptable for a mission name (said as one word).

No other word is heard wrong.

## Claims table

32 rows for 31 cited blocks plus the recap; consistent. Row 1 should say §1.1 for Fig. 1. Row 8 should drop "and the conditions" with #13 (or cite the lesson only for it). Row 12 should name the test artifacts and either drop "matrix" or add §VII, p. 7. Row 31 should not present the course rule as the Handbook's meaning of "test as you fly".

## Optional points

- #22: "typically" in the source; the lecture says "a conservative choice".
- #29: "anywhere from" → "in ninety five of a hundred campaigns".
- #41: LADEE's WSIM is shown with the course tag "SIL"; fair, but the narration could say "a workstation simulation, like your SIL".
