# Verification v1: m05.L3 "From continuous to discrete models"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m05/L3_discretization.py (50 `say` blocks; 31 cited, 19 uncited). Render checked: lectures_v4/m05/L3.mp4 (521.6 s; its JSON narration equals the current .py text).
Claims table lectures/m05/L3_discretization.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 144, 145, 146, 246, 251, 285, 434, 435, 436, 464, 466; NFBP (NASA/TP-2018-219822, printed page = PDF page − 18) pp. 2, 6, 16, 17, 18, 43, 44, 45. Text layer: M&C p. 263 ("spectral density σ_v²"), p. 247.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m05L3/chk.py: own expm and own quadrature, own Monte Carlo with a different seed and step): A² = 0, Φ(0.5 s) = [[1, 0.5], [0, 1]], shear p → p + 0.5 v; spring Δt = 2π/21: exact radius 1.000 after 21 steps, (I + AΔt)²¹ grows the radius by 2.460 (closed form (1 + Δt²)^10.5 agrees) → "×2.5"; ZOH Φx₀ = (1, 1), Γu₀ = (1, 2), x₁ = (2, 3), det A = 0; window variances 50.0 (Q_c/0.02 = 50) and 5.59 (Q_c/0.18 = 5.56); cart Q_d by quadrature, correlation 0.866, shortcut [[0, 0], [0, 1]]; Van Loan e^M for the cart (lower-left block 0, blocks consistent with Eq. 6.57); Gauss–Markov τ = 10 s, Δt = 0.5 s: P reaches the steady state by 100 s, random-walk 2σ envelope at 100 s is 4.47 times the Gauss–Markov band, first step 0.476 vs 0.5.
Conventions: the lecture uses the lesson's symbols: ẋ = Ax + Bu + Gw, Φ = e^{AΔt}, x_{k+1} = Φx_k + Γu_k, Γ = (∫₀^Δt e^{As} ds)B, E[w(t)w(s)ᵀ] = Q_c δ(t − s), Q_d = ∫₀^Δt e^{As}GQ_cGᵀe^{Aᵀs} ds. M&C write F for A (Eqs. 12.44–12.50, 6.56–6.59) and Q, Q_k for Q_c, Q_d; NFBP writes Φ(t_i, τ), B(τ), Q(τ), S_i (Eqs. 1.42, 2.44). The substitution s = t_i − τ turns Eq. (1.42) into the lecture's integral (checked). Same as lessons/m05/L3_discretization.md. The L2 recap thumbnails use F, Q of the discrete filter (lesson L2).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson three of Module five. NASA's navigation best practice report describes process noise" | CONFIRMED | NFBP p.18 §2.2.3.2: SNC-style process noise for maneuver direction errors, built on the continuous integral (2.44) with B(t) of Eq. (2.50) and an intensity q_θ (Eq. 2.51); "A version of this method was used by the Space Shuttle during powered flight with IMU-sensed accelerations". Screen text matches | none (optional, see O1) |
| 2 | "The same report warns you. If you choose the process noise without regard for the dynamics" | CONFIRMED | NFBP p.17: a process noise covariance chosen "without regard for the dynamics" (e.g. a diagonal of user parameters): the tuning "will be invalidated by a change in the time step". Δt and Δt/2 tick rows correct (5 and 9 ticks) | none |
| 3 | "This is Module five, lesson three. In lesson two, the filter got F and Q as given" | OK-uncited | course map; m05.L4 = "Tuning, consistency and smoothing"; m06.L2 "Simulate a gyro with bias, ARW and RRW" (gnclab/content/m06.py), so "in Module six, you build a full gyro model" matches the course | none (see "Lesson text versus sources") |
| 4 | "First, a short look back. The prediction pushed the cloud through F" | CONFIRMED | M&C p.464 Eq. (12.122) update x̂⁺ = x̂⁻ + K[y − Hx̂⁻]; p.466 Eq. (12.131) P⁻ = ΦPΦᵀ + ΥQΥᵀ; p.464 gain "identical to the sequential least-squares problem" (Q = 0: as verified in L2, #39/#45). Thumbnails match captions | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives (content m05.L3) | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Picture a cart on a frictionless track" | OK-uncited | model of the example; A = [[0, 1], [0, 0]] (same matrix as NFBP Eq. 5.17) | none |
| 8 | "Your filter sees the state only once per time step, delta t" | CONFIRMED | M&C p.435 Eqs. (12.46), (12.47a) with u = 0; p.436 Eq. (12.50) series I + FΔt + F²Δt²/2! + …. Screen formulas = Eqs. (12.47a), (12.50) with F → A | none |
| 9 | "Before I show it. For the cart, how many terms do you need?" | OK-uncited | question | none |
| 10 | "Only two. A squared is zero, so the series stops" | OK-uncited | computed: A² = 0, Φ = [[1, 0.5], [0, 1]], shear by 0.5 v | none |
| 11 | "In plain words, Phi carries any state one step forward" (plain) | OK-uncited | restatement of #8; "Φ is the F of your filter" = lesson | none |
| 12 | "The trap is to keep only the first two terms" | UNSUPPORTED (sentence 3 and the screen quote) | M&C p.251 Eq. (6.59a): I + ΔtF is a "first-order approximation": CONFIRMED. But NFBP p.16 says Lear's Method A "appears to be a poor choice for many applications" (hedged; context: STM for orbit propagation, Table 1), and adds that it plays "a central role" in useful process-noise approximations. The narration drops "appears to be" and the screen quotes the phrase without it | Narration: "NASA's report says it appears to be a poor choice for many applications." Screen: "NFBP: “appears to be a poor choice / for many applications”" |
| 13 | "Let's compute it for a mass on a spring, in twenty one steps per cycle" | OK-uncited | computed: exact radius 1.000 after 21 steps; first order 2.46 → "about two and a half times", "×2.5" | none |
| 14 | "One step of physics is one matrix exponential" (key) | CONFIRMED | M&C p.435 Eq. (12.47a) | none for the claim (layout finding L3) |
| 15 | "Now add a control input. The flight computer sends numbers through a digital to analog converter" | CONFIRMED | M&C p.434 §12.1.3: numbers sent to the system input through the D/A converter; p.435: the zero-order hold "holds the sampled point to a constant value throughout the interval", Fig. 12.2 | none (optional, see O2) |
| 16 | "With the input held, the solution over one step is exact" | CONFIRMED | M&C p.435 Eqs. (12.44)–(12.47b) (F, B constant, u(0) held); p.436 Eq. (12.49a). Screen Γ = (∫₀^Δt e^{As} ds)B = Eq. (12.47b) | none |
| 17 | "Let's compute it. The cart moves at one meter per second" | OK-uncited | computed: Φx₀ = (1, 1), Γu₀ = (1, 2), x₁ = (2, 3); spoken "one meter", "one more meter, and two meters per second" match | none |
| 18 | "Before I show it. Does the sample land exactly on the true path?" | OK-uncited | question | none |
| 19 | "Yes, exactly. Nothing was approximated" | CONFIRMED | M&C p.435 Eqs. (12.44)–(12.46): exact solution for constant F, B and held u; computed path p = t + t² lands on (1 s, 2 m) | none |
| 20 | "Here is a trap. You may want to write Gamma as A inverse" | OK-uncited | lesson (the formula not to use); det A = 0 computed | none |
| 21 | "One cleaner way treats the input as a state that never changes" | OK-uncited | lesson hint ([x; u], u̇ = 0); block matrix not shown | none |
| 22 | "Hold the input over the step, and Phi and Gamma give the next state exactly" (key) | CONFIRMED | M&C pp.435–436 Eqs. (12.44), (12.47b), (12.49a) | none |
| 23 | "Now the noise. Continuous white noise has zero mean" | CONFIRMED | NFBP p.2 Eq. (1.5): E[w] = 0, E[w(t)wᵀ(τ)] = Q(t)δ(t − τ), Q "the power spectral density function of w(t)" | none |
| 24 | "Before I show it. Is Q c the variance of w?" | OK-uncited | question | none |
| 25 | "No. Let's simulate it. Average w over a window" | CONFIRMED | M&C p.144 Eq. (4.35) (average over Δt), p.146 Eqs. (4.48), (4.50): white part σ_v²/Δt; numeric 50.0 and 5.59 vs 50 and 5.56 | none |
| 26 | "In plain words, the variance you see depends on your window" (plain) | CONFIRMED | follows from Eq. (4.50) (p.146) and NFBP p.2 (PSD); units: NFBP p.18 √q in m/s^{3/2} for a velocity random walk, i.e. q in (m/s²)²·s | none |
| 27 | "A gyro is a real example. Its rate noise is white" | CONFIRMED | M&C p.144 Eq. (4.32a) white η_v with E = σ_v²δ(t − τ); p.263 "spectral density σ_v²"; Eq. (4.35) average over Δt; Eq. (4.50) σ_v²/Δt | none |
| 28 | "Q c is a density. Divide it by delta t" (key) | CONFIRMED | NFBP p.2 Eq. (1.5); M&C p.146 Eq. (4.50) | none |
| 29 | "Now push the noise through the dynamics. Each kick is carried forward" | CONFIRMED | NFBP p.6 Eq. (1.42) (one integral survives the Dirac delta), p.17 Eq. (2.44); s = t_i − τ, Φ(t_i, τ) = e^{As} for constant A | none (layout finding L2) |
| 30 | "For a small step, there is a shortcut approximation" | CONFIRMED | M&C p.251 Eq. (6.59b) Q_k ≈ ΔtGQGᵀ ("first-order approximation") | none |
| 31 | "Before I show it. The noise kicks only the velocity" | OK-uncited | question | none |
| 32 | "Let's simulate two thousand carts for one second" | WRONG (narration and caption vs the drawn cloud) | Claim CONFIRMED: NFBP p.44 §5.2.2: for the random run (Eq. 5.17) the covariance S(t) has non-zero position and cross terms; the shortcut GQ_cGᵀΔt = [[0, 0], [0, 1]] (computed); correlation 0.87 → tilted. But the screen caption "2000 simulated carts" and the narration "two thousand carts" stand over only 700 dots, which the code also clips to \|p\| < 2.2, \|v\| < 2.1 (`CLOUD4[...][:700]`) | Draw all 2000 points without the clip (they fit inside the axes at kc = 1.25 except a few; shrink kc if needed), or caption "700 of 2000 simulated carts" |
| 33 | "In plain words, the shortcut misses the correlation" (plain) | OK-uncited | restatement of #32; lesson Read section | none |
| 34 | "Van Loan showed how to get the exact Q d with one matrix exponential" | CONFIRMED | M&C p.251 Eqs. (6.56)–(6.57), ref. [40] at the 2n × 2n matrix; p.285 ref. 40 = van Loan, IEEE TAC AC-23(3), 1978. Screen M = Eq. (6.56) with F → A | none |
| 35 | "One block of the result is Phi transpose. Another is Phi inverse times Q d" | CONFIRMED | M&C p.251 Eq. (6.57); which block is which is not said (as in the lesson) | none |
| 36 | "The method assumes that A, G and Q c are constant over the step" | CONFIRMED | M&C p.251: Eq. (6.56) "only valid for constant system and covariance matrices" | none |
| 37 | "This cart with white acceleration noise has a name" | CONFIRMED | NFBP p.17: SNC and DMC (names from Tapley, Schutz and Born, ref. 69) "have proven useful in both ground- and onboard-OD applications"; §2.2.3.1: SNC = velocity error as a random walk (white acceleration) | none |
| 38 | "Q d is the noise integrated through the dynamics" (key) | CONFIRMED | NFBP p.6 Eq. (1.42); M&C p.251 Eqs. (6.56)–(6.58) | none |
| 39 | "Last idea. A gyro's bias is not really constant" | CONFIRMED | M&C p.246 §6.2.2: the offset "actually drifts and is typically modeled using a random walk process" | none |
| 40 | "A random walk is integrated white noise" | CONFIRMED | NFBP p.43 Eqs. (5.12)–(5.15) (ḃ = w, p_b grows by q(t − t₀), increments N(0, qΔt)); M&C p.145 Eqs. (4.39)–(4.40) | none |
| 41 | "A first order Gauss Markov process also pulls back toward zero" | WRONG (sentence 1) | Eq. (5.25) and the 1/e definition of τ (NFBP p.45): CONFIRMED. But "also pulls back" follows the random walk and reads as if the random walk pulled back too; it does not (Eq. 5.12; the traces on screen spread out) | "A first order Gauss Markov process adds a pull back toward zero." |
| 42 | "Time for a quick check. Your bias goes unobserved for a long time" | OK-uncited | question | none |
| 43 | "The Gauss Markov. The variance of a random walk grows without limit" | CONFIRMED | NFBP p.44: unconditional variance becomes infinite; overflow possible in a long gap between measurements; p.45: p_b approaches a finite steady-state value | none (optional, see O3) |
| 44 | "NASA's report recommends this model for biases in sequential navigation filters" (key) | UNSUPPORTED (sentence 2 and screen line 3) | NFBP p.45: FOGM "recommended as a best practice for bias modeling in sequential navigation filters": CONFIRMED. NFBP p.44 says the random walk "finds frequent application" in sequential filters, particularly when continuous measurements keep the bias observable, "such as often occurs for GPS data". That is a statement of use, not "works well" / "fine" | Narration: "The random walk is often used when frequent measurements, such as GPS, keep the bias observable." Screen: "random walk: often used when frequent data" |
| 45 | "Derive its exact discrete form yourself, in D six" | OK-uncited | lesson (D6 prompt) | none |
| 46 | "Both the random walk and the Gauss Markov have the form x dot equals A x" (key) | CONFIRMED | NFBP Eqs. (5.12), (5.18), (5.25), pp.43–45; M&C p.251 (constant matrices) | none |
| 47 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 48 | "One step of physics is one matrix exponential. Hold the input" (recap, key) | CONFIRMED | repeats #14, #22, #28; pages as above. Thumbnails match captions | none |
| 49 | "Q d is the noise integrated through the dynamics. And biases drift" (recap, key) | CONFIRMED | repeats #38, #40, #41; pages as above. Thumbnails match captions | none |
| 50 | "Next, open the lesson notebook. Write the four functions" | OK-uncited | instruction; the lesson's four functions (discretize_zoh, van_loan, cv_model, gauss_markov), `gnclab check m05.L3`, D5, D6 | none |

## Counts (50 blocks)

- CONFIRMED: 27 (1, 2, 4, 8, 14, 15, 16, 19, 22, 23, 25, 26, 27, 28, 29, 30, 34, 35, 36, 37, 38, 39, 40, 43, 46, 48, 49)
- WRONG: 2 (#32 "two thousand carts" over 700 drawn dots; #41 "also pulls back toward zero")
- UNSUPPORTED: 2 (#12 "a poor choice" without NFBP's "appears to be"; #44 random walk "works well" / "fine")
- OK-uncited: 19 (3, 5, 6, 7, 9, 10, 11, 13, 17, 18, 20, 21, 24, 31, 33, 42, 45, 47, 50)

Total 27 + 2 + 2 + 19 = 50.

## On-screen formulas and numbers

All correct: P⁻ = FP⁺Fᵀ + Q, x̂⁺ = x̂⁻ + Kν, "Q = 0: least squares"; ṗ = v, v̇ = 0, ẋ = Ax, A = [[0, 1], [0, 0]]; x_{k+1} = Φx_k, Φ = e^{AΔt} = I + AΔt + ½A²Δt² + … (Eqs. 12.47a, 12.50); A² = 0, Φ = I + AΔt = [[1, 0.5], [0, 1]], Δt = 0.5 s; Φ ≈ I + AΔt (Eq. 6.59a); spring 21 steps, ×2.5 (2.46); x_{k+1} = Φx_k + Γu_k, Γ = (∫₀^Δt e^{As} ds)B (Eqs. 12.49a, 12.47b); x₀ = (0 m, 1 m/s), u₀ = 2 m/s², Δt = 1 s, Φx₀ = (1, 1), Γu₀ = (1, 2), x₁ = (2, 3); Γ = A⁻¹(Φ − I)B ? crossed out, det A = 0; [x; u], u̇ = 0; E[w] = 0, E[w(t)w(s)ᵀ] = Q_cδ(t − s) (Eq. 1.5); var(average) = Q_c/Δt, windows 0.02 s and 0.18 s; units (units of w)²·s; σ_v², σ_v²/Δt (Eqs. 4.32a, 4.50); Q_d integral (Eq. 1.42 with s = t_i − τ); Q_d ≈ GQ_cGᵀΔt (Eq. 6.59b); G = [0; 1]; M = [[−A, GQ_cGᵀ], [0, Aᵀ]]Δt, e^M = [[E₁₁, E₁₂], [0, E₂₂]] (Eqs. 6.56–6.57); Φᵀ, Φ⁻¹Q_d; ḃ = w, var(b(t) − b(0)) = K²t, b_{k+1} = b_k + w_k, var(w_k) = K²Δt (Eqs. 5.12–5.15, 4.39–4.40); ẋ = −x/τ + w (Eq. 5.25); ẋ = Ax + Gw. Spoken against screen: #32 (count) and #14 (layout L3) disagree.

## Examiner rule (drills g_zoh_scalar, g_cv_qd, g_gm, g_gm_qc, g_arw, g_rrw; derivations D5, D6)

No spoiler found. Not shown or spoken: any element of the constant-velocity Q_d (D5, g_cv_qd: cloud and ellipse without numbers or ticks); the exact discrete Gauss–Markov Φ or q_d, or its stationary variance (D6, g_gm, g_gm_qc: band without numbers); which Van Loan block is which, or how they combine; the gyro noise per sample from a datasheet value (g_arw) or a bias change after a given time (g_rrw); the "Check yourself" 100 Hz → 400 Hz case. Notes, not findings: (1) the crossed-out Γ = A⁻¹(Φ − I)B equals the g_zoh_scalar answer for a scalar a ≠ 0, but the lesson's Read section prints the same expression, so the lecture adds nothing; (2) "correlation fades to 1/e over τ" is NFBP's definition of τ and gives no formula for Φ; (3) the citations of #32 (NFBP p.44), #41/#43 (NFBP p.45) and #35 (M&C p.251) point to pages that hold the D5/D6 targets and Eq. (6.58), but the lesson cites the same sections.

## Layout and audio findings (frame at the end of every block, 1 frame per 3 s over 76–160 s)

- L1 (≈5.0–13.9 s, block 1): the "Δv" label touches the end of the upper dashed cone line. Move the label up or shorten the cone.
- L2 (303.6–322.8 s, blocks 29–30): the upper curved "carry" arrow touches the tip of the third kick arrow. Raise the curve or shorten the kick.
- L3 (154.1–158.9 s, block 14, key): the narration says "Phi equals e to the A delta t", but the screen shows only the red Φ ≈ I + AΔt, "first order only" and the spiral; the key formula is not on screen. Show Φ = e^{AΔt} (yellow) in this block.
- L4 (502.6–503.9 s): unintended silence of 1.4 s between recap blocks 48 and 49 (renderer long_silences). Only the five intended think pauses (106.6, 202.8, 253.9, 328.3, 442.7 s) should remain.
- No text below the phone minimum sizes, no clipping, no label on a wrong object found. Renderer: 0 visual findings, 0 style warnings.
- Audio audit (`python -m gnclab.audio_audit`, clips and mp4): no clipping, clicks or overlaps. Not reported (known or recogniser forms): "Van Loan" → "Lohn"; "Phi" → "fee"/"v" (120.9 s, 139.4 s; valid "fee" pronunciation); "two thousand" → digits; "cart's" → "kartz" (210.9 s).
- A1 (446.4–455.9 s, block 43): "Gauss" is heard "Goss" twice in the clip audit (the whole-mp4 pass hears it correctly). It is a technical name; it needs a PHONON_RESPELL entry (the author asked for one), or reword the block's first sentence to "The Gauss Markov model." and re-check.

## Claims table

32 rows for 31 cited blocks (row 19 is the uncited plain restatement #33). Row 5 drops "appears to be" like the lecture (fix with #12). Row 29 is correct ("finds frequent application"); the lecture overstates it (#44). Row 18 cites Eqs. (5.17)–(5.19); the non-zero S(t) is Eq. (5.21) on the same page.

## Lesson text versus sources

- The lesson says "The drone lab of this module builds a gyro model from these blocks and checks it with the Allan deviation". The Allan deviation and the gyro simulation are in m06.L2 (gnclab/content/m06.py, lessons/m06/L2_sensor_models.md); the lecture's "in Module six" matches the course content. Fix the lesson sentence (tool work).
- Lesson "M&C Eq. 12.120" for the Lyapunov equation: p.464 image confirms Ṗ = FP + PFᵀ + GQGᵀ.

## Optional points

- O1 (#1): the delta-wing sketch beside "Space Shuttle, powered flight" is labelled "sketch", but it looks like an orbiter alone. Consider a neutral vehicle shape.
- O2 (#15): M&C link the hold to the zero-order hold, not to the D/A converter; the chip "D/A converter / holds each number until the next sample" could read "D/A converter" then "zero-order hold: each number held until the next sample".
- O3 (#43): NFBP p.44 says the overflow occurs "if q is large"; "a long gap can overflow it" omits the condition.
- O4 (#26, 268.2–281.8 s): "Q_c: a density, not a covariance" sits ≈ 0.1 units below the deepest 0.02 s spikes (close, not touching).
- O5 (#10): the original box is morphed into the sheared one; a grey ghost of the original box would make the shear easier to see.
- O6 (#49): the Q_d thumbnail of the recap is small (≈ 1.1 units tall, dots r = 0.025).
