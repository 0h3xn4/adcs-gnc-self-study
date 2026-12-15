# Verification v1: m10.L3 "Flight code in C"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

> **Change (2026-12-15, source audit SRC-V09-01):** the intro narration
> said "the core flight software began as models". In Gundy-Burlet 2013
> §II (Fig. 2 text, p. 3) "Core Flight Software" names the hand-coded
> layer; the parts modelled in Simulink and autocoded are the spacecraft
> control applications ("the core of the spacecraft control and simulation
> software is modeled in Simulink"). The narration now says "the spacecraft
> control software began as models". Claims table row 1 updated. Also
> (#11): the listed compile flags now include `-fPIC`, as in the grader
> CFLAGS (`graders/m10/_support.py`); the static-sum snippet re-compiled
> with these flags (gcc 13.3): no warning.

Verifier: independent agent. Lecture: lectures/m10/L3_flight_code_c.py (44 `say` blocks; 19 cited, 25 uncited). Rendered video checked: scratchpad lectures_v4/m10/L3.mp4 (504 s, rendered after the last edit of the .py).
Claims table lectures/m10/L3_flight_code_c.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Gundy-Burlet 2013 (text layer pp. 1–6, abstract, §§II, V, VI); Bagnara et al. 2021 (arXiv:2112.12823) pp. 7, 8; Holzmann P10 pp. 2–5 (text layer, all ten rules, page split checked); N1256 p. 216; FBS pp. 11-15, 11-20, 12-28, 15-23; Caparroz et al. 2026 pp. 8, 11 (§3 starts before p. 8, §4 starts on p. 10); Benner & Liu 2026 p. 3 (Table 1.1); Bagnara et al. 2021b (arXiv:1903.06119v2) pp. 2, 5, 6 (and p. 10 for §2).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m10L3/chk.py, own code: running sum with one NaN; isfinite classes and 5e−324 subnormal; quarter turn in place and through locals; own Euler PI loop from the stated plant and gains with Caparroz Algorithm 1 without back-calculation and Algorithm 2 Option 1; derivative term on error and on measurement; 24 log10 2, 53 log10 2; float32 spacing at 86400 s and absorption; own back-to-back PI on the same 2000 inputs in three versions). The static-sum snippet compiled with the grader's gcc options: no warning. Narration listened through faster-whisper small.en.
Conventions: the lecture uses no frame or sign convention. Names (gnc.h, gnc_pid_state_t, GNC_ERR_BAD_INPUT, "integrator, last measurement") and the contract rules match lessons/m10/L3_flight_code_c.md. FBS symbols (r reference, y output, β, γ) are used as in Eq. (11.15).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module ten, lesson three. On NASA's Ladee mission, the flight software began as models" | UNSUPPORTED ("the flight software began as models"; "with flight hardware in the loop") | Abstract p.1: model-based methodology, C code "automatically generated from the models", tested in "real time Processor-in-the-Loop and Hardware-in-the-Loop test beds": CONFIRMED; §II p.2: core modeled in Simulink (screen chip OK). But §II p.2: the model-based approach is "layered on hand-code", GOTS and COTS elements (cFE/cFS, drivers are hand code), so not the whole flight software began as models. §V p.4: the HIL systems used flight avionics Engineering Development Units, not flight hardware. Moon-and-orbit sketch is schematic (LADEE orbits the Moon, abstract) and not captioned as the spacecraft: OK | "On NASA's Ladee mission, the core flight software began as models. ... That code was tested on real-time processors, and with hardware in the loop." |
| 2 | "You are in Module ten, lesson three. In lesson two, you closed every loop on your PC" | OK-uncited | course map; m10.L4 = "Verification and validation" (gnclab/content/m10.py); L2 SIL runs on the workstation (lesson m10 L2) | none |
| 3 | "First, a short look back. The flight software sees only sensors" | CONFIRMED | lesson m10 L2 "Software-in-the-loop" (sensor outputs only), "The cascade" (rate PID innermost, fastest; FBS Ex. 12.9 p.12-28: inner bandwidth 10 times the outer, page image), "The complementary filter" (propagate with the gyro, rotate a fraction k toward the accelerometer; FBS §15.4 p.15-23 complementary filtering, page image). Thumbnails match | none |
| 4 | "This lecture gives you three skills" (key) | OK-uncited | = lesson objectives 1–3 | none |
| 5 | "Here is the plan. Five ideas, then a recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 6 | "Your Python functions are the design model" | OK-uncited | lesson "From design model to flight code": three pieces, gnc.h is the contract (types, return codes, exact algorithms), read it first, do not edit | none |
| 7 | "The real question is this. Does the C code do exactly what the model does?" | OK-uncited | question; lesson wording | none |
| 8 | "Rule one. No dynamic memory allocation. Over a long run, free memory can split" | WRONG (picture contradicts the narration) | Text CONFIRMED: p.8 (image) fragmentation of long-running systems can cause an out-of-storage condition; variable latency of allocation; JSF recommendation: allocation at system start-up only, memory-sufficiency check during start-up with the other self-tests; p.7 Dir 4.12, p.8 Rule 21.3; P10 Rule 3 p.2 "after initialization". But the heap bar (x −5.6…5.6) is only filled to x = 3.7 (blocks sum 9.3 of 11.2), so a free tail 1.9 wide stays at the right end, and the "new request" (width 1.8) fits into it. On screen (112 s) the crossed request is visibly narrower than the free tail | Make the blocks fill the bar (e.g. scale `sizes` to sum 11.2) so that every free hole (0.9, 1.0, 1.2 before scaling) is narrower than the request. Optional: "The Misra guidelines forbid it" → "The Misra guidelines rule it out, except with a strong deviation case" (p.7: Dir 4.12 is required and "can be deviated with a proper motivation") |
| 9 | "Rule two. No recursion. A function that calls itself, directly or indirectly" | CONFIRMED | p.8 (image) Rule 17.2; recursion "considerably complicates" bounding the maximum stack size; stack overflow "potentially catastrophic". P10 p.2 Rule 1 (no direct or indirect recursion, acyclic call graph exploitable by analyzers), Rule 2 (fixed upper bound on every loop), Rule 3 rationale (stack bound derived statically without recursion). Screen labels correct | none |
| 10 | "The other rules come from this course's contract" | CONFIRMED | lesson rule table (no global/static data, caller-owned gnc_pid_state_t, status return, never NaN/Inf); gnc.h header comment says the same; P10 Rule 7 p.4 (return values checked by callers) | none |
| 11 | "Time for a quick check. This function compiles without a warning" | OK-uncited | question; compiled here with `gcc -std=c99 -O2 -Wall -Wextra -pedantic -ffp-contract=off -fno-stack-protector -fPIC` (the grader flags, `graders/m10/_support.py` CFLAGS): no warning | none |
| 12 | "The culprit is the static sum" | OK-uncited | computed: step(1.0) → 1.0, then 2.0; contract rule (lesson) | none |
| 13 | "Fixed memory, no recursion, and state that the caller owns" (key) | OK-uncited | restates #8–#10 | none |
| 14 | "Suppose one sensor sample arrives as not a number" | OK-uncited | lesson "Defensive inputs" (NaN from a bus error, Δt = 0 from a timer glitch) | none |
| 15 | "Before I show it. What does one bad sample do to a running sum?" | OK-uncited | question | none |
| 16 | "Let's compute it. The sum is fine until the bad sample" | OK-uncited | computed: 0.20, 0.30, 0.20, NaN, NaN, NaN | none |
| 17 | "So check every input. C ninety nine has a macro" | CONFIRMED | N1256 §7.12.3.2 p.216 (image): isfinite determines a finite value "(zero, subnormal, or normal, and not infinite or NaN)". 5e−324 is subnormal (computed); chips/ticks correct | none |
| 18 | "The contract says what to do next. A zero length quaternion" | OK-uncited | lesson "Defensive inputs" bullets 2–4 | none |
| 19 | "Derivation D five shows a way to renormalize without a square root" | OK-uncited | lesson D5 note; names D5 only | none |
| 20 | "One more trap is aliasing" | OK-uncited | lesson (gnc_quat_mult(q, p, q) must work) | none |
| 21 | "Before I show it. What comes out?" | OK-uncited | question | none |
| 22 | "Zero, zero. The first line overwrites x" | OK-uncited | computed (Python and a C build): in place (0, 0), through locals (0, 1); lesson: locals first, then copy | none |
| 23 | "Check every input. And never overwrite a value you still need to read" (key) | OK-uncited | restates #17, #22 | none |
| 24 | "Now the rate PID. Your motors have limits" | CONFIRMED | FBS §11.4 p.11-15 (image): actuator limits ("a motor has limited speed"), loop broken, runs open loop, integral term builds up since the error is nonzero | none |
| 25 | "Before I show it. What happens after the error changes sign?" | OK-uncited | question | none |
| 26 | "Let's simulate a simple rate loop. The output stays saturated" | CONFIRMED | FBS p.11-15: control signal remains saturated even when the error changes; "integrator windup". Computed (own loop): overshoot 25.5 % → "25 %"; output at the limit 0.200–0.892 s, error changes sign at 0.544 s; red bar and dashed line placed correctly | none |
| 27 | "One common cure is conditional integration, also called integrator clamping" | CONFIRMED | Caparroz §3 p.8 (image): "Conditional integration, also known as integrator clamping", integration switched off when a condition is met, e.g. "when the controller saturates"; Algorithm 2 p.11 (image): integrate only if e_sat(k−1) = 0, matches the simulation. Computed: overshoot 2.35 % → "2 %". Contract condition = lesson "The PID, exactly" | none (optional: screen text "your contract: stop only when the error pushes further into the limit" omits "the output would saturate"; add it so the screen matches the narration) |
| 28 | "Put plainly, do not let the integrator charge up" | OK-uncited | restatement of #24–#27 | none |
| 29 | "One more detail. The PID takes the derivative of the measurement" | CONFIRMED | FBS §11.5 p.11-20 (image) Eq. (11.15) on screen verbatim apart from (r − y) for (r(τ) − y(τ)); large initial peak caused by the derivative of the reference; γ "normally zero to avoid large transients". "D acts on the measurement only" with γ = 0: correct. Computed: one-sample peak k_d·1.5/Δt = 1.875 on the error; on the measurement 0.040 (47 times smaller). D6 named only | none |
| 30 | "Limit the output, and stop the integrator from winding up" (key) | CONFIRMED | FBS p.11-15; Caparroz p.8; lesson contract (output clamp) | none |
| 31 | "Your contract uses double. If your target only computes fast in float" | CONFIRMED | Benner & Liu Table 1.1 p.3 (image): binary32 t = 24, binary64 t = 53 (incl. implicit bit). Computed: 24 log10 2 = 7.2, 53 log10 2 = 15.95 → "7", "16" | none (optional: C `float` = binary32 is the usual IEEE mapping the lesson states, not a claim of Table 1.1) |
| 32 | "Here is a trap for you. A flight time counter in float seconds" | OK-uncited | question | none |
| 33 | "Let's compute it. After a day, neighboring floats are seven point eight milliseconds apart" | CONFIRMED | computed: spacing of float32 at 86400 = 2⁻⁷ = 7.8125 ms; float32(86400) + float32(0.001) = 86400; in float64 the sum changes. Bagnara 2021b §1.3 p.6 (image): absorption = result equals one operand although the other is not the neutral element, e.g. adding a number with a relatively very small exponent; Definition 1 | none |
| 34 | "Keep time in integer ticks, never in float seconds" (key) | CONFIRMED | lesson "Floating point": "Use integer ticks for time"; 86 400 000 + 1 = 86 400 001 (computed) | none |
| 35 | "Two runs of the same C code, with the same inputs, must give bit identical results" | UNSUPPORTED (screen labels) | Narration CONFIRMED: lesson (bit-identical runs; model and C differ in the last bits); Bagnara 2021b §1 p.2 (image): compilers "may transform the code", some compilers have options to refrain from rearranging; mathematical libraries "often come with little or no guarantee". But the three rows labelled "C, run 1", "C, run 2", "Python" show numbers that were not produced by C: rows 1–2 are a Python float64 step with one multiplication regrouped (0.49302441608361497), row 3 the reference (…491), sample 86 (recomputed). The labels present a Python order change as measured C output | Relabel the rows as what they are, e.g. "version A, run 1", "version A, run 2", "version B (order changed)", or keep the labels and add a caption "illustration". Optional: cite "§1, p. 2" (the introduction is on p. 2; p. 1 is the abstract) |
| 36 | "Let's compute it. Feed the same long input sequence into two versions" | OK-uncited | computed: max difference order change 1.11×10⁻¹⁶, float32 1.64×10⁻⁷ → "1.1 × 10⁻¹⁶", "1.6 × 10⁻⁷"; dots on the log axis correct | none |
| 37 | "So back to back tests need a tolerance" | CONFIRMED | lesson "Floating point" (too loose / too tight, 10⁻⁹ in float64, every warning a failure); P10 Rule 10 p.5 (all warnings at the most pedantic setting, compile without warnings). 1.1×10⁻¹⁶ < 10⁻⁹ < 1.6×10⁻⁷: pass/fail sides correct | none (layout item below) |
| 38 | "Real projects test in the same spirit. Ladee tested its generated C code" | CONFIRMED | Gundy-Burlet abstract p.1; §V pp.4–5 (PIL with flight-like processors, HIL with flight avionics EDUs); §VI p.5 (unit test suite with "an eye toward permanently capturing" it as a regression test suite; regression suites exercised). Screen "PIL/HIL" expansions correct | none |
| 39 | "Time for a quick check. Someone loosens the tolerance to ten to the minus six" | OK-uncited | question | none |
| 40 | "It is the float version. Its error now falls below the line" | OK-uncited | computed: 1.6×10⁻⁷ < 10⁻⁶, passes; float32 is a real bug for a double contract (lesson) | none (optional: the line is vertical and the dot is to its left; "falls below the tolerance" matches the screen better) |
| 41 | "So the question from the start has a precise answer" (key) | CONFIRMED | lesson "Floating point" / "Back-to-back testing" | none |
| 42 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 43 | "Fixed memory, no recursion, and state that the caller owns" (recap, key) | CONFIRMED | repeats #13, #23, #30, #34, #41; sources as above. Thumbnails match | none |
| 44 | "Next, open the lesson notebook. Implement every function" | OK-uncited | lesson "Do it", `gnclab check m10.L3`, D5/D6 "paper first" | none |

## Counts (44 blocks)

- CONFIRMED: 16 (3, 9, 10, 17, 24, 26, 27, 29, 30, 31, 33, 34, 37, 38, 41, 43)
- WRONG: 1 (#8 the new request fits into the free tail of the heap bar while the narration says it no longer fits)
- UNSUPPORTED: 2 (#1 "the flight software began as models" and "flight hardware in the loop"; #35 numbers computed in Python labelled "C, run 1/2")
- OK-uncited: 25 (2, 4, 5, 6, 7, 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22, 23, 25, 28, 32, 36, 39, 40, 42, 44)

Total 16 + 1 + 2 + 25 = 44.

## On-screen formulas and numbers

All correct: running sum 0.20, 0.30, 0.20, NaN ×3; isfinite true for 0, subnormal, normal and false for ±∞, NaN; quarter turn (0, 0) in place, (0, 1) through locals; step(1.0) → 1.0, 2.0; overshoot 25 % and clamped 2 %; saturation 0.20–0.89 s against the sign change at 0.54 s; FBS Eq. (11.15) and γ = 0; derivative spike 1.875 vs 0.04; 24 and 53 bits, 7 and 16 digits; 7.8 ms; 86400 + 0.001 → 86400 (float); 86400000 + 1 = 86400001 ms; 1.1×10⁻¹⁶ and 1.6×10⁻⁷; tolerances 10⁻⁹ and 10⁻⁶. Issues: #8 heap picture, #35 row labels.

## Frame review (one frame at the end of each block, contact sheets, zoomed crops)

- 87.6–112.5 s (#8): the crossed "new request" fits into the free space at the right end of the heap bar (WRONG above).
- 177.3–184.4 s (#14): "Δt = 0" touches the start of its arrow; the upper arrow starts inside the border of the "NaN" chip. Start both arrows about 0.3 further right.
- 385.7–400.5 s (#35): the text "same inputs" touches the chip border on both sides; the arrow tips touch "C, run 1" and "C, run 2". Widen the chip (w ≈ 3.3) and end the arrows about 0.15 before the labels.
- 418–434 s (#37): the green tolerance line at 10⁻⁹ runs through the label "float version / 1.6 × 10⁻⁷". Place the float label to the right of its dot (left-aligned at the dot) or end the line below the label.
- Minor: 236–266 s (#20–#22) the green dashed "expected" target lies on the grey y axis and is hard to see (offset the axis or draw the target solid); 370–385 s (#33) the red return arrow tip touches the 86400 tick.
- No clipped text, no text outside the frame, no long silence except the six intended pauses (2.7–3.9 s); recap blocks have no 1.3–1.5 s gaps. Duration 8.4 min, below the 10–12 min target of the brief (not a verdict).

## Speech (faster-whisper small.en on the clips of #1, 3, 8, 9, 12, 17, 19, 20, 22, 24, 26, 27, 29, 31, 33, 35, 37, 38, 41, 43)

All technical terms heard correctly: MISRA, Power of Ten, JPL, subnormal, aliasing, quaternion, renormalize, integrator clamping, conditional integration, set point, gamma, absorption, regression. "Ladee" is transcribed "LADEE" in #1 and "LaDie" in #38 (spelling of a name). One-word slips of "in" heard as "and": #31 "computes fast in float" → "fast and float", #38 "test beds in processor in the loop" → "and processor". Nothing to add to PHONON_RESPELL.

## Examiner rule (drills m10.g_pid_output, g_pid_integrator, g_float_spacing, g_norm_newton; derivations D5, D6)

No spoiler found. Not shown or spoken: the Taylor polynomial of 1/√s or the (3 − s)/2 form (D5, g_norm_newton; D5 only named); I(z)/E(z) or any z-domain form (D6; only named); any step of the contract's PID with numbers (the simulated loop is Caparroz Algorithm 2, which differs from gnc.h: no derivative, no integrator clamp, previous-step saturation test); a general spacing formula (only the lesson's own one-day example 2⁻⁷ s ≈ 7.8 ms, which the lesson states); the notebook's q ⊗ p for two 90° rotations; why "unchanged" beats "reset"; the Check-yourself questions as asked (#29 states the γ = 0 benefit at the level of the lesson's Read section). C code on screen (static-sum counter-example, a loop header, a 2-D quarter turn and its locals fix) is not part of a gnc.c solution; the state struct fields are named only as the lesson names them.

## Lesson citation check (absorption)

The lesson cites "Bagnara et al. 2021b, §2". This is wrong. In arXiv:1903.06119v2 the absorption definition is in §1.3 "Applications of Constraint Propagation to Program Analysis" (section starts p. 5), on p. 6, Definition 1 (with the prose definition just above it on p. 6). §2 "Preliminaries" starts on p. 10 and does not define absorption. The writer and the lecture (#33: "§1.3, p. 6, Def. 1") are right; the lesson should read "Bagnara et al. 2021b, §1.3, p. 6, Def. 1".

## Claims table

Consistent in count with the lecture (19 cited blocks). Row 1 should carry the §II "layered on hand-code, GOTS and COTS" limit and "HIL with flight avionics EDUs" with the #1 fix. Row 14: "§1, p. 2" instead of "pp. 1–2". The "Computed on screen" list should say that the "C, run 1/2" digits are a Python float64 order change (with the #35 fix).

## Optional points

- #8: "forbid" for Dir 4.12, which p.7 calls a required directive that can be deviated with a proper motivation.
- #27: add "output would saturate" to the on-screen contract text.
- #31: the mapping C float = binary32 comes from the lesson (IEEE binary32), not from Table 1.1.
- #40: "below the tolerance" instead of "below the line" (the line is vertical).
