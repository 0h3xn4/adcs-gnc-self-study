# m10.L3 — Flight code in C: claims table

Lecture source: `lectures/m10/L3_flight_code_c.py` (five ideas, each ending in a
quick check or a prediction pause and a key sentence; recap as a picture
montage; layout, helpers and colours from the approved M01 lectures and M10 L2).

Keys and open sources (downloaded in this session to `$S/open/`):

- **Bagnara et al. 2021** = R. Bagnara, A. Bagnara, P. M. Hill, *A
  Rationale-Based Classification of MISRA C Guidelines*, arXiv:2112.12823
  (`$S/open/misra/`; printed page = PDF page).
- **Holzmann P10** = G. J. Holzmann, *The Power of Ten — Rules for Developing
  Safety Critical Code*, NASA/JPL Laboratory for Reliable Software,
  spinroot.com/gerard/pdf/P10.pdf (`$S/open/p10/`; no printed page numbers, so
  "p." = PDF page of the 6-page file).
- **N1256** = ISO/IEC 9899:TC3, Committee Draft WG14/N1256, 7 Sep 2007
  (open-std.org; `$S/open/n1256/`; printed page numbers).
- **FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., v3.1.5
  (`$S/open/fbs/`; printed chapter-page numbers).
- **Caparroz et al. 2026** = M. Caparroz, K. Soltesz, T. Hägglund, J. L.
  Guzmán, *Anti-Windup in PID Control: Review, Analysis, and New Tuning
  Directions*, arXiv:2606.01959 (`$S/open/caparroz/`; printed page numbers).
- **Benner & Liu 2026** = P. Benner, X. Liu, *Mixed-precision iterative
  refinement for low-rank Lyapunov equations*, arXiv:2510.02126v3
  (`$S/open/benner/`; printed page numbers).
- **Bagnara et al. 2021b** = R. Bagnara, A. Bagnara, F. Biselli, M. Chiari,
  R. Gori, *Correct Approximation of IEEE 754 Floating-Point Arithmetic for
  Program Verification*, arXiv:1903.06119v2 (`$S/open/fpverif/`; printed page
  numbers).
- **Gundy-Burlet 2013** = K. Gundy-Burlet, *Validation and Verification of LADEE
  Models and Software*, AIAA 2013, NTRS 20130011682 (`$S/open/ladee/`; printed
  page numbers).
- Chen et al. 2026 (arXiv:2601.09549v1) was downloaded but is only named
  through derivation D6; no claim of the lecture rests on it.

"Page image" means that I read the passage or equation from a rendered image of
the page, not from the text layer. Page images read in this session: N1256
p. 216; Benner & Liu p. 3 (Table 1.1); FBS pp. 11-15, 11-20; Bagnara et al.
2021 p. 8; Caparroz et al. p. 11. Text layer read: Bagnara et al. 2021
pp. 7–8 (§III-G); Holzmann P10 pp. 1–6 (all ten rules); N1256 p. 216; FBS
pp. 11-15 to 11-17, 11-20, 12-28, 15-23; Caparroz et al. pp. 5, 7–8, 10–11;
Bagnara et al. 2021b pp. 1–2 (§1), 5–6 (§1.3); Gundy-Burlet 2013 pp. 1–5.

**Conventions.** The lecture uses no frame or sign convention of its own. It
names the three functions that move to C (quaternion product and
normalisation, complementary-filter step, rate-PID step) as the lesson does,
and the contract names from the lesson (`gnc.h`, `gnc_pid_state_t`,
`GNC_ERR_BAD_INPUT`). FBS write the process output y and the reference r; in
the drone loop y is the measured body rate ω.

**Examiner rule.** Not shown or spoken: the Taylor polynomial of 1/√s (D5,
drill g_norm_newton), the transfer function I(z)/E(z) (D6), any numeric step of
the contract's rate PID (drills g_pid_output, g_pid_integrator), a general
formula for float32 spacing (drill g_float_spacing; only the lesson's own
one-day example is shown, computed with `np.spacing`), the notebook's q ⊗ p for
two 90° rotations, the lesson's question why "unchanged" is safer than
"reset", and the "Check yourself" questions as asked. The windup simulation is
a generic PI loop with the conditional integration of Caparroz et al.
(Algorithm 2: integrate only while the output was not saturated), not the
contract's condition; the narration says that the contract uses a different
condition and states it only as the lesson's Read section does. The C code on
screen is a counter-example (a static sum) and a 2-D quarter turn; neither is
part of `gnc.c`.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | LADEE's spacecraft control software was developed model-based (Simulink applications autocoded and integrated with the hand-coded Core Flight Executive and Core Flight Software through a hand-coded Simulink Interface Layer, with GOTS and COTS elements, §II, Fig. 2 text) (models built in a graphical modelling package, Simulink); C code was generated automatically from the models and tested in real-time processor-in-the-loop and hardware-in-the-loop test beds (HIL with engineering development units of the flight avionics, §V). | Gundy-Burlet 2013, abstract, p. 1; §II, pp. 2–3 | text |
| 2 | Recap of L2: the flight software sees only sensor outputs (course rule); the rate PID is the innermost, fastest loop (lesson L2; inner loop faster than the outer one, FBS Ex. 12.9: 10 times the bandwidth); a complementary filter fuses a fast but drifting sensor with a slow but accurate one (gyro propagation, accelerometer correction: course algorithm). | lesson m10 L2; FBS Ex. 12.9, p. 12-28; FBS §15.4, p. 15-23 | text |
| 3 | MISRA C Dir 4.12 ("Dynamic memory allocation shall not be used") and Rule 21.3 (no `<stdlib.h>` allocation functions): free memory of a long-running system can fill with small fragments until an out-of-storage condition; allocation latency is variable. Power of Ten Rule 3: no dynamic memory allocation after initialization. Allocation at system start-up only (the JSF C++ recommendation) lets the memory-sufficiency check run during start-up with the other self-tests. | Bagnara et al. 2021, §III-G, pp. 7–8; Holzmann P10, Rule 3, pp. 2–3 | text; page image (p. 8) |
| 4 | MISRA C Rule 17.2: functions shall not call themselves, directly or indirectly; recursion complicates bounding the maximum stack size; stack overflow is serious and potentially catastrophic. Power of Ten Rule 1 (no direct or indirect recursion; without recursion the call graph is acyclic) and Rule 2 (a fixed upper bound on every loop); Rule 3 rationale: without recursion an upper bound on stack use can be derived statically. | Bagnara et al. 2021, §III-G, p. 8; Holzmann P10, Rules 1–3, pp. 2–3 | text; page image (p. 8) |
| 5 | Course contract rules: no global or static data in algorithms; the PID memory lives in a caller-owned state struct (`gnc_pid_state_t`); every function returns a status (the caller must know when an output is a fallback); never output NaN or Inf. Power of Ten Rule 7: the return value of non-void functions must be checked by each caller. | lesson m10 L3 (contract table); Holzmann P10, Rule 7, p. 4 | text |
| 6 | C99 `isfinite` is true for zero, subnormal and normal values and false for infinite values and NaN. | N1256 §7.12.3.2, p. 216 | text + page image |
| 7 | Integrator windup: when the actuator saturates, the loop runs open loop; the integral term builds up because the error is nonzero; the control signal stays saturated even when the error changes; large transients follow. | FBS §11.4, p. 11-15 | text + page image |
| 8 | Conditional integration, also known as integrator clamping: integration is switched off when a condition is met, e.g. when the controller saturates (Algorithm 2: integrate only if the saturation error of the previous step is zero). The contract's condition (output would saturate and the error pushes further into saturation) is the lesson's. | Caparroz et al. 2026, §3, p. 8; Algorithm 2, p. 11; lesson m10 L3 | text; page image (p. 11) |
| 9 | Setpoint weighting, Eq. (11.15): u = k_p(βr − y) + k_i∫(r − y)dτ + k_d(γ dr/dt − dy/dt); γ is normally zero to avoid large transients in the control signal when the reference changes; the large initial peak comes from the derivative of the reference. | FBS §11.5, p. 11-20, Eq. (11.15) | page image |
| 9a | Plain restatement: do not let the integrator charge up while the actuator cannot respond (rows 7–8). | as rows 7–8 | — |
| 10 | Key: limit the output and stop the integrator from winding up. | FBS §11.4, p. 11-15; Caparroz et al. 2026, §3, p. 8 | as rows 7–8 |
| 11 | binary32: significand precision t = 24 bits (including the implicit bit); binary64: t = 53 bits. ("About 7 and 16 decimal digits" is computed: 24 log10 2 = 7.2, 53 log10 2 = 16.0.) | Benner & Liu 2026, Table 1.1, p. 3 | page image; numeric |
| 12 | Absorption: the result of an operation equals one of its operands although the other is not the neutral element, e.g. adding a number with a much smaller exponent. | Bagnara et al. 2021b, §1.3, p. 6, Definition 1 | text |
| 13 | Key: keep time in integer ticks (course rule from the lesson). | lesson m10 L3 | — |
| 14 | Two runs of the same C code must give bit-identical results (course requirement); Python model and C code usually differ in the last bits: compilers may transform (rearrange) floating-point code, and mathematical libraries often give little or no guarantee about what is computed. | lesson m10 L3; Bagnara et al. 2021b, §1, p. 2 | text |
| 15 | Back-to-back tests need a tolerance: too loose hides real bugs, too tight fails on round-off; the grader uses 1e-9 in float64 and treats every warning as a failure (lesson). Power of Ten Rule 10: compile with all warnings at the most pedantic setting, with zero warnings. | lesson m10 L3; Holzmann P10, Rule 10, p. 5 | text |
| 16 | LADEE tested its autocoded C code in processor-in-the-loop (flight-like processors) and hardware-in-the-loop (flight avionics engineering development units) test beds, and captured its unit tests permanently as a regression test suite. | Gundy-Burlet 2013, abstract, p. 1; §V, pp. 4–5; §VI, p. 5 | text |
| 16a | Plain restatement: the C code matches the model within a chosen tolerance (rows 14–15). | lesson m10 L3 | — |
| 17 | Key: choose the tolerance between round-off and real bugs. | lesson m10 L3 | — |
| 18 | Recap (key): rows 3–4, 5, 6, 7–8, 12–15. | as listed | as above |

Uncited blocks: course map, goals, agenda; the design-model versus flight-code
framing and the header as the contract (lesson instructions); the question
"does the C code do exactly what the model does?"; the hypothetical NaN sample
and zero time step; the contract's handling of bad inputs (zero-length
quaternion, gated accelerometer sample, PID on bad input: course contract from
the lesson); the aliasing trap and its fix (lesson, shown as a computed
example); the quick checks and predictions; the computed simulations; the
notebook pointer.

## Computed on screen (no citation needed)

- Static sum: `step(1.0)` twice gives 1.0, then 2.0 (asserted; the C snippet
  compiles with `gcc -std=c99 -O2 -Wall -Wextra -pedantic -ffp-contract=off`
  without warnings, checked in this session).
- Running sum of 0.20, 0.10, −0.10, NaN, 0.30, 0.20: 0.20, 0.30, 0.20, then NaN
  for every later sum (`np.cumsum`, asserted).
- `isfinite` classes with numpy: 0, 5e−324 (a subnormal double), 1.5 → true;
  +∞, −∞, NaN → false (asserted).
- Quarter turn of (1, 0) with c = 0, s = 1: written in place gives (0, 0),
  through locals gives (0, 1) (asserted).
- Rate loop: plant ω' = (−ω + 4u)/0.25, PI with k_p = 0.6, k_i = 6, |u| ≤ 0.5,
  Δt = 4 ms, command step 0 → 1.5 rad/s at 0.2 s. Without anti-windup: overshoot
  25 %, the output stays at its limit until 0.89 s although the error changes
  sign at 0.54 s; with conditional integration (Algorithm 2): overshoot 2 %
  (asserted).
- Derivative term with k_d = 0.005 on the clamped run: on the error, a one-sample
  peak k_d · 1.5/Δt = 1.875; on the measurement, more than 20 times smaller
  (asserted).
- 24 log10 2 = 7.2 and 53 log10 2 = 16.0 digits; numpy `finfo` confirms 24 and
  53 bits. float32 spacing at 86400 s = 2⁻⁷ s = 7.8 ms, and
  float32(86400) + float32(0.001) = 86400 (asserted); in float64 the sum
  differs (asserted). Integer ticks: 86 400 000 ms + 1 = 86 400 001 ms.
- Back-to-back: the same 2000 inputs (deterministic seed) into one PI step
  (Algorithm 2 style) in three versions: float64 reference; float64 with one
  multiplication reordered (k_i(eΔt) instead of k_iΔt e): max difference
  1.1 × 10⁻¹⁶; float32: 1.6 × 10⁻⁷ (asserted ranges). The tolerance 10⁻⁹ lies
  between them; 10⁻⁶ lies above the float32 difference.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| "MISRA C: Dir 4.12, Rule 21.3", "Rule 17.2" | Bagnara et al. 2021, pp. 7–8 (rule numbers and texts) |
| "Power of Ten, rule 3: not after initialization", "rules 1 and 2" | Holzmann P10, p. 2 |
| `for (i = 0; i < 4; i++)` as "a fixed upper bound" | Holzmann P10, Rule 2, p. 2 (illustration) |
| `isfinite(x)` true for 0, subnormal, normal; false for ±∞, NaN | N1256 p. 216 (page image) |
| windup curves, "overshoot 25 %", "clamped: 2 %" | computed; FBS p. 11-15, Caparroz p. 11 |
| u = k_p(βr − y) + k_i∫₀ᵗ(r − y)dτ + k_d(γ dr/dt − dy/dt), γ = 0 | FBS p. 11-20, Eq. (11.15) (page image) |
| "float: 24-bit significand", "double: 53 bits" | Benner & Liu p. 3, Table 1.1 (page image) |
| "7.8 ms", "86400 + 0.001 → 86400 (float)" | computed (numpy float32); lesson m10 L3 states the same example |
| tolerance 10⁻⁹, 10⁻⁶; difference values | lesson m10 L3 (10⁻⁹); computed |

## Lesson text versus sources

- The lesson cites "Bagnara et al. 2021b, §2" for absorption. In
  arXiv:1903.06119v2 the absorption definition is in §1.3 ("Applications of
  Constraint Propagation to Program Analysis"), p. 6, Definition 1; §2 is
  "Preliminaries". The lecture cites §1.3. Suggest correcting the lesson.
- No other discrepancy found. MISRA rule texts are quoted only as far as the
  open paper prints them.

## Left out (no source read, or a spoiler)

- The gcc option details (`-ffp-contract`, `-ffast-math`): the GCC manual was
  not read in this session, so the lecture says only that the grader treats
  every warning as a failure (lesson; Power of Ten Rule 10).
- Chen et al. 2026 (discretising an integrator): named only through D6.
- Why "unchanged" is safer than "reset" (the lesson asks the learner).

## Narration changes for the voice (Phonon, Preston)

- "Misra C forbids it" was heard "misreceiv": now "The Misra guidelines forbid
  it" (heard "MISRA guidelines"; the screen keeps "MISRA C").
- "significand" was heard "significant": narration says "twenty four bits of
  precision" (Benner & Liu: "significand precision t"); the screen keeps
  "24-bit significand". Respelling requested.
- "the macro is finite" was heard "as finite" in every take: now "a macro that
  tests whether a value is finite"; the screen shows `isfinite(x)`.
- "two thousand inputs" was transcribed as digits: now "the same long input
  sequence" (screen shows 2000).
- "the pass side of the line" was heard "past": reworded.
- The D5 pointer was dropped by the voice at the end of a long block: it is now
  its own block.
- Blocks with detached sounds ("hiccups") were reworded (goals, design model,
  static sum, contract cases, trap question); the final render has none.
- A rhetorical question in question tone and a plain block before a key block
  left 1.3 s silences: the question is now normal tone, the plain sentence is
  part of the key block.

## Render and audit (final)

- 8.4 min (504 s), 45 say blocks, 1,340 words, 19 citations; 0 visual
  findings; 0 style warnings; long silences only the six intended prediction
  and quick-check pauses (2.7–3.9 s).
- Clip audit: 44 clips, one item: "Ladee" transcribed "Ladie"/"LaDie"
  (spelling of a name; Whisper hears "LADEE" in the intro clip).
- Video audit: no clipping, clicks or overlaps; two speech items: the Ladee
  spelling above, and "outputs zero torque" heard "output zero torque" (the
  final s merges with the z of "zero"; the clip audit passes the same clip).

## Changes after the independent claim check

- #8 (WRONG): the heap blocks now fill the whole bar (sizes scaled to the bar
  width, asserted); every freed hole (1.08, 1.20, 1.45) is narrower than the
  1.8-wide request, so the picture matches "until a request no longer fits".
  The recap thumbnail heap was filled the same way.
- #1 (UNSUPPORTED): narration now says "the core flight software began as
  models" (2026-12-15, source audit SRC-V09-01: now "the
  spacecraft control software began as models", because in Gundy-Burlet §II
  "Core Flight Software" names the hand-coded layer; the models are the
  spacecraft control applications) (Gundy-Burlet §II: the model-based part is layered on hand code,
  GOTS and COTS) and "with hardware in the loop" (§V: engineering development
  units of the flight avionics), not "flight hardware".
- #35 (UNSUPPORTED): the rows are relabelled "A, run 1", "A, run 2" and "B",
  with the caption "illustration in double: B regroups one product"; the
  numbers are what they are (a Python float64 step and the same step with one
  multiplication regrouped). Citation now "Bagnara et al. 2021b, §1, p. 2".
- Layout: the NaN and Δt = 0 sources moved left and their arrows start
  outside them; the "same inputs" chip is wider; the row labels start right of
  the arrow tips; the float label on the log axis is now "float" and sits
  between the two tolerance lines (asserted), so neither line crosses it; the
  aliasing picture has no y axis, so the dashed "expected" target is visible;
  the +1 ms arrow and the return arrow sit higher and no longer touch the tick.
- Lesson citation for absorption: fixed in the lesson by the coordinator;
  the lecture keeps §1.3, p. 6, Def. 1.
- Final render after these changes: 8.4 min, 0 visual findings, only the six
  intended pauses as long silences; audio audit items unchanged ("Ladee"
  spelled "Ladie"; "outputs zero" heard "output zero", s merged into z). The
  changed intro block is heard: "...the core flight software began as models
  ... and with hardware in the loop."
