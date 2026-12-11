# Verification v1: m06.L3 "Static attitude determination"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m06/L3_wahba.py (52 `say` blocks; 31 cited, 21 uncited). Render checked: scratchpad `lectures_v4/m06/L3.mp4` + `.json` (519.7 s, rendered 18:08 after the last edit of the .py at 17:55; 52 narration cues = 52 blocks; 0 visual findings, 0 style warnings; 10 long silences = 9 intended think pauses after #8, #13, #18, #22, #27, #33, #37, #44, #47, plus 1.2 s at 214.1 s between #21 and #22; 4 take warnings, all "Wahba" → "waba", see the listen check).
Claims table lectures/m06/L3_wahba.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 2, 46, 128, 143, 183, 184, 185, 186, 187, 188, 189, 191, 205, 206, 207, 208. Text layer: M&C pp. 190 (characteristic equation), 204 (attitude error in the true body frame); lessons/m06/L3_wahba.md; gnclab/content/m06.py.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v3m06/: chk.py own A(e,φ) typed from Eq. 2.108, own A(q) from Eq. 2.125, own K from Eqs. 5.17–5.18 (checked qᵀKq = tr(A(q)Bᵀ)), own TRIAD from Eq. 5.6, own QMM noise (isotropic in the tangent plane, Eq. 5.107); mc_big.py 10⁵ TRIAD snapshots; ch45.py own q method on the lecture's snapshot, the in-plane covariance of Eq. 5.114 and a 4·10⁴-run q-method Monte Carlo): Sun–field angle 70.65°; TRIAD RMS error, own seeds 101/202/303 (2000 runs): Sun first 1.069/1.092/1.064°, field first 1.475/1.491/1.448°; 10⁵ runs: 1.072° and 1.461°; of 50 independent 2000-run batches only 6 % round to "1.0" for Sun first (range 1.03–1.11), 72 % round to "1.5" for field first; the lecture's seed gives 1.045 and 1.452; 3 × noise → w1 : w2 = 9 : 1; planar sketch: loss minimum at 41.2° (lecture grid 41.0°), L(0)/L_min = 180, L(80°)/L_min = 161; 2-D sketch: top eigenvector of K₂ at 25.4°; snapshot (lecture's three noisy vectors, own K): eigenvalues −0.986, −0.603, 0.589, 1.000 (two negative, two positive bars, as shown), q̂ = (0.0915, 0.1834, 0.2735, 0.9398) → (0.09, 0.18, 0.27, 0.94), q_true = (e sin 20°, cos 20°) with e = (1,2,3)/√14 = (0.0914, 0.1828, 0.2742, 0.9397), attitude error 0.110° → "0.1°"; two parallel vectors: eigenvalues −1, −1, 1, 1 (tie of the two largest, as shown); in-plane error ellipse: √(P_xx/P_yy) = 1.000 at 90°, 5.671 = cot 10° at 20° → "5.7"; q-method Monte Carlo, 4·10⁴ runs: ratio 5.65, σ_x/σ_pred = 0.995, σ_y/σ_pred = 0.999, 86.7 % inside the 2σ ellipse (theory 1 − e⁻² = 86.5 %); 2000-run batches: ratio 5.39–5.92, only 2 of 20 round to "5.4"; lecture seed 5.40 and 86.3 % → "5.4", "86 %". Information count 2 + 2 = 4 > 3.
Conventions: the lecture uses the lesson's: b_i ≈ A r_i with A = A_BN (M&C Eq. 5.1, "rotates vectors from the reference frame to the spacecraft body frame", p. 185), weights w_i (M&C a_i), L(A) of Eq. 5.7, B = Σ w_i b_i r_iᵀ (Eq. 5.11), scalar-last q, A(q) of Eq. 2.125, K of Eq. 5.17 (block shown verbatim), q̂ = top eigenvector (Eq. 5.23), w_i = 1/σ_i² (Eq. 5.112 with c = 1, p. 207), P_θθ = F⁻¹ with F of Eq. 5.114 (b_i in place of b_i^true, δϑ written δθ), triad t₁ = v₁/‖v₁‖, t₂ ∝ v₁ × v₂, t₃ = t₁ × t₂ (Eq. 5.5 in lesson notation). Same as lessons/m06/L3_wahba.md. One lesson-versus-book difference, see "Claims table".

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module six, lesson three. A spacecraft measures two directions" | CONFIRMED | p.184: the two vectors are typically the Sun and the Earth's magnetic field; two unit-vector measurements are required to determine A "in general" (not parallel, p.184). Screen "two measured directions → the full attitude" | none (optional, see Optional points) |
| 2 | "This problem has real history. Davenport's method computed the attitude" | CONFIRMED | p.189 (image): q method used for HEAO-B in 1978; it could not give the more frequent computations required by MAGSAT, launched 1 year later, with the computers of the time; QUEST "devised to answer this need". p.2: Shuster developed QUEST for the throughput demands of Magsat, launched late 1979; no eigen-decomposition needed (= faster). Screen 1978 HEAO-B / 1979 MAGSAT / "QUEST (Shuster)": correct. No "first" claim made for Davenport or QUEST | none |
| 3 | "This is Module six, lesson three. Lesson two gave you the sensor models" | OK-uncited | course map: L2 Sensor models and Allan variance, L4 Multiplicative EKF for attitude (gnclab/content/m06.py) | none |
| 4 | "First, a short look back. A gyro adds a wandering bias and white noise" | CONFIRMED | p.143 Eq. (4.31a/b): ω = ω^true + β^true + η_v, β̇ = η_u (screen ω̃ = ω + β + η_v uses the course's tilde for the measured rate); p.184: one vector leaves the rotation about itself free (gravity is vertical → yaw free: direct application); p.128: rotation about the boresight, "often called roll", cannot be determined with equal accuracy | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives ("predict" → "estimate") | none |
| 6 | "Here is the plan. Five short ideas, then a recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Your Sun sensor reports a direction in the body frame. Call it b one" | CONFIRMED | p.184: b₁, b₂ in the body frame, r₁, r₂ in the reference frame; p.185 Eq. (5.1) A r_i = b_i; screen b₁ = A r₁ | none |
| 8 | "Before I show it. Is one direction enough to find the attitude?" | OK-uncited | question | none |
| 9 | "Watch. Spin the spacecraft about the Sun line" | CONFIRMED | p.184: with parallel vectors the attitude is fixed only up to a rotation about them; one unit vector has two pieces of attitude information. Animation: body spins about the Sun line, Sun arrow fixed | none |
| 10 | "Now add the magnetometer. Its arrow is fixed to the body" | CONFIRMED | p.184: two non-parallel unit vectors determine A. Animation computed: body-fixed field arrow sweeps a cone about the Sun line and meets the real field once per turn | none |
| 11 | "Count the numbers. A unit vector carries only two numbers" | CONFIRMED | p.184: norm constraint → two independent scalar pieces of attitude information per unit vector; three parameters for A; two vectors overdetermine; pp.183–184: TRIAD uses three of the four | none |
| 12 | "This is static attitude determination. It uses one snapshot" | UNSUPPORTED (sentence 3) | p.183 (image): static approaches use measurements at one time (or close enough that motion can be ignored); filters use a "memory": CONFIRMED. But the book says static approaches "typically require no a priori attitude estimate"; the narration drops "typically". The screen never shows the matching line (see Layout findings) | "And it usually needs no earlier estimate of the attitude." Fade in the screen line with it ("usually no earlier estimate needed") |
| 13 | "Time for a quick check. Your two directions are parallel" | OK-uncited | question | none |
| 14 | "No. Parallel directions act like one, and leave the spin free" (key) | CONFIRMED | p.184: not unique if b₁, b₂ (or r₁, r₂) are parallel or antiparallel; rotation about them free. p.185: A undefined in that case | none |
| 15 | "Triad was the first published method of its kind" | CONFIRMED | p.183: Black's 1964 TRIAD "the first published method" for attitude from body and reference observations, combining only two measurements; p.184: "earliest published algorithm" from two vector measurements, uses exactly two; p.2: Black 1964, renamed TRIAD by Shuster. Screen "Black, 1964" correct | none |
| 16 | "It builds a new frame from the two vectors. The first axis is the first vector" | CONFIRMED | p.185 Eq. (5.5a/b): v₁ = r₁, v₂ = r₁×r₂/‖r₁×r₂‖, v₃ = r₁×v₂ (same for b). Screen t₁, t₂, t₃ = lesson notation of Eq. (5.5) | none |
| 17 | "Do this twice, once with the body vectors" | CONFIRMED | p.185 Eqs. (5.3)–(5.4): A v_i = w_i for the two triads. Screen A t_i^(r) = t_i^(b) = Eq. (5.4). The step to A (Eq. 5.3/5.6) is not shown ("your first exercise") | none |
| 18 | "Before I show it. The field reading has an error" | OK-uncited | question | none |
| 19 | "The first axis is the Sun vector, exactly. So the field error can only turn the triad" | CONFIRMED | p.185: estimate satisfies A r₁ = b₁ exactly, A r₂ = b₂ only approximately; independent of the component of b₂ along b₁; b₁ assumed much more accurate. "only a turn about b₁" follows from A r₁ = b₁ exact. Animation (v₂ turned about v₁, "(error exaggerated)") consistent | none |
| 20 | "Let's test the order with many simulated snapshots" | UNSUPPORTED (sentence 3 number) | own recomputation (Eq. 5.6, QMM noise): Sun first 1.07° (10⁵ runs; 94 % of independent 2000-run batches give "1.1"); the "1.0" is the lecture's one seed (1.045). Field first 1.46° → "1.5" confirmed. The narration says "the typical error is one point zero degrees", the screen "1.0°" | Show the converged value: more runs (≥ 20 000) or report 1.1. Narration "...the typical error is one point one degrees." Screen "1.1°". Keep "1.5" |
| 21 | "So put the more accurate sensor first" (key) | CONFIRMED | p.185: b₁ conventionally the much more accurately determined vector | none |
| 22 | "Time for a quick check. A star tracker sees ten stars" | OK-uncited | question | none |
| 23 | "Only two. Triad uses exactly two vectors, and gives them no weights" (key) | CONFIRMED | p.184: exactly two vector measurements; p.186: improve on TRIAD by arbitrary weighting and more than two measurements, important for star trackers with many stars; p.185: trusts b₁ | none |
| 24 | "Now you have many vectors, and some are better than others" | OK-uncited | planar sketch (computed); legend b_i measured / A r_i candidate / misfit matches the narration | none |
| 25 | "Turn the candidate, and add up the squared gaps" | OK-uncited | computed: minimum 41.2°, L rises to 180× and 161× the minimum at 0° and 80° | none |
| 26 | "This is Wahba's problem, posed one year after Triad" | CONFIRMED | p.183: one year after Black's 1964 TRIAD; p.186 Eq. (5.7): posed in 1965 by Grace Wahba, orthogonal A with determinant +1 minimizing L. Screen L(A) (a_i → w_i), AᵀA = I, det A = +1, "Grace Wahba, 1965" correct | none |
| 27 | "Before I show it. One sensor has three times the noise" | OK-uncited | question | none |
| 28 | "Nine times less. The weight is one over the noise variance" | CONFIRMED | p.206 Eq. (5.112) a_i = c/σ_i², p.207 "most recent work sets c = 1"; p.206: this choice of weights "also results in the best estimate". 9 : 1 computed | none |
| 29 | "For unit vectors, expand the square" | CONFIRMED | p.186 Eqs. (5.8)–(5.11): L = λ₀ − tr(ABᵀ), minimized when tr(ABᵀ) is maximized; B "attitude profile matrix" | none |
| 30 | "Wahba's problem asks for the rotation that best fits all the weighted vectors" (key) | CONFIRMED | p.186 | none |
| 31 | "How do you find that best rotation? Davenport wrote A in terms of the quaternion" | CONFIRMED | p.187: Davenport substituted Eq. (2.129) A(q) into the loss; Eq. (5.16) L = λ₀ − qᵀKq with (5.9) → tr(A(q)Bᵀ) = qᵀKq (also own numeric check); p.46: A(q) homogeneous quadratic in q | none |
| 32 | "K is a symmetric four by four matrix, built only from B" | CONFIRMED | p.187 Eq. (5.17) symmetric traceless K(B), block form shown verbatim; p.188 Eq. (5.18) z from B₂₃ − B₃₂ etc. (= from B − Bᵀ). "Signs depend on the convention" is the lesson's sentence (M&C give one convention; the general warning is p.38) | none |
| 33 | "Before I show it. Which unit q makes q transpose K q largest?" | OK-uncited | question | none |
| 34 | "In two dimensions you can see it" | OK-uncited | computed: xᵀK₂x on the unit circle peaks at 25.4° = top eigenvector of K₂ | none |
| 35 | "The same holds in four dimensions. The optimal quaternion is the eigenvector" | CONFIRMED | p.188 Eqs. (5.19)–(5.23): q̂ = normalized eigenvector of the largest eigenvalue | none |
| 36 | "Let's run it on one snapshot with three vectors" | OK-uncited | computed (see header): four eigenvalues, q̂ = q_true to two decimals, error 0.11° → "0.1°" | none |
| 37 | "Time for a quick check. The two vectors are parallel" | OK-uncited | question | none |
| 38 | "They tie. Then the answer is not unique" | CONFIRMED | p.189: no unique solution if the two largest eigenvalues are equal; "the data are not sufficient to determine the attitude uniquely". Tie for parallel vectors computed (−1, −1, 1, 1) | none |
| 39 | "Early computers could not run the q method often enough for Magsat" | CONFIRMED | p.189 (MAGSAT, computers of the time); p.191: Shuster's observation, λ_max by Newton–Raphson iteration of the characteristic equation (p.190 Eq. 5.31: "the characteristic equation of K(B)"); p.189: Davenport's method "remains the best method" if a robust eigenvalue algorithm is available. p.2: 4×4 eigen-decomposition not practical on 1970s mainframes. Screen "QUEST (Shuster)" correct (p.2, p.191). "numpy.linalg.eigh is fine" = lesson | none |
| 40 | "The best quaternion is the eigenvector of K with the largest eigenvalue" (key) | CONFIRMED | p.188 Eq. (5.23) | none |
| 41 | "How good is the answer? Start with one vector" | CONFIRMED | p.207: each term of Eq. (5.114) is the information of one vector; I − b bᵀ has b in its null space (no information about a turn about b) | none |
| 42 | "Add up the information of all the vectors" | CONFIRMED | p.205 Eq. (5.107): QMM, errors axially symmetric about the true vectors, higher-order terms ignored (small); p.206 Eqs. (5.112)–(5.114): P = F⁻¹, F = Σ σ_i⁻² (I − b_i b_iᵀ); p.204: error mapped into the true body frame. Screen formula = Eqs. (5.113)–(5.114) with b_i | none |
| 43 | "Let's draw it for two vectors with equal noise" | OK-uncited | computed: circle at 90° (ratio 1.000) | none |
| 44 | "Before I show it. The two directions move closer" | OK-uncited | question | none |
| 45 | "The error about their common direction grows. At twenty degrees apart" | CONFIRMED | p.208 Eq. (5.120): in-plane part (σ₂²b₁b₁ᵀ + σ₁²b₂b₂ᵀ)/‖b₁×b₂‖², largest along the bisector; computed 5.671 = cot 10° → "5.7"; spoken "larger than across" = screen "longer along the common direction" | none |
| 46 | "Let's check it. We simulate many snapshots" | OK-uncited | computed: lecture seed 5.40, 86.3 % (theory 86.5 %); converged ratio 5.65 | none (optional, see Optional points) |
| 47 | "Time for a quick check. A vector points along b three" | OK-uncited | question | none |
| 48 | "About b three itself. A vector carries no information" | CONFIRMED | p.207 Eq. (5.114) | none |
| 49 | "And directions close together give a large error about their common direction" (key) | CONFIRMED | p.208 Eq. (5.120) | none |
| 50 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 51 | "Two directions that are not parallel fix the attitude" (recap, key) | WRONG (sentence 3) | sentences 1, 2, 4, 5 repeat #14, #21/#23, #40, #49: CONFIRMED. "Wahba weights every vector by one over its noise variance" credits the 1/σ² choice to Wahba. p.183 (image): in Wahba's (and Black's) formulations "explicit relations to stochastic errors in the body measurements are not shown"; the link to random noise came later (Farrell); M&C introduce a_i = c/σ_i² in §5.5.2 (Eq. 5.112), not as Wahba's | "Wahba's problem weights every vector. Use one over its noise variance." (or "In Wahba's problem, weight every vector by one over its noise variance.") |
| 52 | "Next, open the lesson notebook. Write the four functions" | OK-uncited | lesson: triad, davenport_K, q_method, attitude_covariance; `gnclab check m06.L3`; D5 | none |

## Counts (52 blocks)

- CONFIRMED: 29 (1, 2, 4, 7, 9, 10, 11, 14, 15, 16, 17, 19, 21, 23, 26, 28, 29, 30, 31, 32, 35, 38, 39, 40, 41, 42, 45, 48, 49)
- WRONG: 1 (#51 "Wahba weights every vector by one over its noise variance")
- UNSUPPORTED: 2 (#12 drops "typically" from "no a priori attitude estimate"; #20 Sun-first RMS "1.0" holds only for the lecture's seed, converged 1.07 → 1.1)
- OK-uncited: 20 (3, 5, 6, 8, 13, 18, 22, 24, 25, 27, 33, 34, 36, 37, 43, 44, 46, 47, 50, 52)

Total 29 + 1 + 2 + 20 = 52 (31 cited = 29 + #12 + #51; 21 uncited = 20 + #20).

## On-screen formulas and numbers

Correct: ω̃ = ω + β + η_v (Eq. 4.31a, course tilde); b₁ = A r₁ (Eq. 5.1); counts 2/3/4; "Black, 1964"; t₁, t₂, t₃ (Eq. 5.5, lesson notation); A t_i^(r) = t_i^(b) (Eq. 5.4); A r₁ = b₁ exactly (p.185); 1978 HEAO-B, 1979 MAGSAT, QUEST (Shuster) (pp. 2, 189, 191); L(A) = ½ Σ w_i‖b_i − A r_i‖², AᵀA = I, det A = +1 (Eq. 5.7); "Grace Wahba, 1965" (p.186); w_i = 1/σ_i² (Eq. 5.112, c = 1); w₁ : w₂ = 9 : 1; min L ⟺ max tr(ABᵀ), B = Σ w_i b_i r_iᵀ (Eqs. 5.9, 5.11); tr(A(q)Bᵀ) = qᵀKq (Eqs. 5.9 + 5.16); K block (Eq. 5.17 verbatim); "z: from B − Bᵀ" (Eq. 5.18); q̂ = top eigenvector (Eq. 5.23); four eigenvalue bars (two negative, two positive), q̂ = q_true = (0.09, 0.18, 0.27, 0.94), 0.1°; parallel tie (−1, −1, 1, 1); P_θθ = [Σ σ_i⁻²(I − b_i b_iᵀ)]⁻¹ (Eqs. 5.113–5.114); circle at 90°, 5.7 at 20°, 2σ ellipse 86 %, "simulated 5.4" (lecture seed; converged 5.65); 1.5° field first. Only issue: "1.0°" Sun first (#20).

## Examiner rule (drills m06.g_K_parts, g_wahba_loss, g_two_vectors; derivation D5)

No spoiler found. Not shown or spoken: the components or signs of z (g_K_parts; only "from B − Bᵀ, its exact signs: your exercise", as in the lesson); K₄₄ = tr(B) is visible in the K block, but the lesson's Read section prints the same block, so it adds nothing; the relation L_min = Σw_i − λ_max (g_wahba_loss; Eqs. 5.9/5.24 not shown, eigenvalue bars carry no numbers, the snapshot's λ_max ≈ 1 is not shown); any per-axis error of two perpendicular vectors or the error about the axis normal to both (g_two_vectors, D5; Eqs. 5.118–5.121 not shown; the ellipse has no σ values; only the 20° equal-noise ratio). TRIAD: only Eq. (5.4), not how A follows from the two triads (lesson exercise); the scene file builds TRIAD with scipy and K by polarization, so it holds neither recipe. "Check yourself" items: Q1 (which vector first) is answered at the level of the lesson's own Read text; Q2 (smallest eigenvalue) and Q3 (10° Sun–magnetometer) are not answered.

## Layout findings (frames at the end of all 52 blocks; 1 fps over 88–111 s, 185–195 s, 247–256 s, 337–349 s, 447–463 s; full-resolution crops of #11, #17, #34, #49)

- #12 (123.6–132.1 s): the fifth line of the "static attitude determination" list, "no earlier estimate needed", is built but never faded in (the code fades stat[0]–stat[3] only), so sentence 3 has no visual. Fade it in at sentence 3 (with the wording of #12).
- #34–#35 (≈ 346–355 s): the pointer line to "top eigenvector" ends inside the "t" of the label. Stop the line about 0.15 units left of the text.
- #48–#49 (≈ 474–483 s): the red spin arc around b₃ crosses the b₃ arrowhead and touches the "b₃" label. Move the arc down the shaft (e.g. at height 1.6 instead of 2.0) or the label right.
- #10 (≈ 104–105 s): during the sweep the thin blue magnetometer arrow tip touches "Sun, b₁"; #10–#12 (105–132 s): the dashed cone rim passes within about 0.1 units of the same label. Move "Sun, b₁" about 0.3 units right or up.
- #25 (247–256 s, and recap thumbnail 3): the loss curve's minimum (0.6 % of the maximum) lies on the x axis, and the bottom of the white curve merges with the axis line over about 10° of turn; the "best fit" dot sits on the axis. Lift the curve (offset the y origin by about 0.25 units) so the axis does not cut it.
- #17 (172–178 s): the subscript of t_i^(b) in "A t_i^(r) = t_i^(b)" is about 0.1 units from the curved arrowhead (tight, not touching).
- #51 (≈ 503 s, recap thumbnail 5): the two arrowheads touch the ellipse outline (minor).
- #10: the "magnetometer" label sits in the right column, far from the thin blue arrow (colour link only; acceptable).
- No clipped text, no text below the phone minimum, no element outside the grid. 214.1 s: 1.2 s silence between key #21 and quick check #22 (at the threshold; acceptable, or merge #21 into #20's slide timing).

## Listen check (faster-whisper small.en, whole mp4 audio and clips)

- "Wahba" (#5, #26, #30, #51): without a prompt Whisper writes "WABBA's" (#5, #30), "Waba's" (#26), "WABA" (#51); with "Grace Wahba" in the prompt the same clips of #26 and #30 come out as "Wahba's". So the voice says "WAH-ba", which is the name's pronunciation (silent h); a learner hears the name correctly. The take warnings are a recogniser-spelling artefact: add "Wahba" to the names in LEXICON (the audit's prompt), not to PHONON_RESPELL.
- All other new terms transcribed correctly without a prompt: Triad, Davenport's q method, Magsat ("MagSat"), Quest, Newton-Raphson, quaternion, eigenvector, eigenvalue, Numpy's, boresight ("bore sight"), antisymmetric, magnetometer, attitude profile matrix. #7 "Sun sensor" came out as "Sun's sensor" (s–s junction; not a defect).

## Claims table

Consistent in count with the lecture (31 rows = 31 cited blocks). Row 8 says "no a priori attitude estimate needed": add "typically" (p.183) with #12. Row 31 lists "weights 1/σ²" as recap content; the recap sentence must not credit the weights to Wahba (#51). "Computed on screen", chapter 2: "1.0° with the Sun first" is the lecture's seed; the converged value is 1.07° (#20). Lesson versus book: lessons/m06/L3_wahba.md says static determination "needs no a priori attitude estimate (M&C Ch. 5 introduction, p. 183)"; the page says "typically"; the lesson should add "usually" (tool work, not in this file's scope).

## Optional points

- #1: "From these two arrows alone" also needs the two reference directions from models (shown in #7); "From these two arrows, and a model of where they point in space, ..." is more exact.
- #46: "simulated 5.4" is a low draw (2 of 20 independent 2000-run batches give 5.4; converged 5.65). The narration "close to the prediction" is honest; more runs would show 5.6–5.7.
- #32: "the exact signs depend on the convention" is the lesson's sentence; M&C p.38 carries the general warning about quaternion conventions.
- #4: "gravity fixes roll and pitch, but not yaw" applies p.184 (one vector) to gravity; no page names gravity.
