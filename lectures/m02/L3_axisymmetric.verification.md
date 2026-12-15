# Verification v1: m02.L3 "Axisymmetric torque-free motion"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m02/L3_axisymmetric.py (52 `say` blocks incl. `key_after`; 36 cited, 16 uncited).
Claims table lectures/m02/L3_axisymmetric.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 6, 7, 8, 79, 84, 85, 86, 87, 88, 90, 91, 92, 93, 94, 100, 114, 116.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad m02l3v/chk.py: own A(e,φ) typed from Eq. 2.108; own torque-free integration of dA/dt = −[ω×]A and Euler's equation Eq. 3.81 with rtol 1e-12; ω_p from Eq. 3.98, ω_ℓ = H/J_t from Eq. 3.109, θ from Eq. 3.106 and cross-checked with Eq. 3.107, β from Eq. 3.114, α = |θ − β| (p. 94): H = (6, 0, 9), ‖H‖ = 10.8167, cos θ = 0.8321, θ = 33.69°; λ = −ω_p = +0.40 (oblate), −0.30 (prolate), −0.40 (coin, ω₃ < 0); ω₁ = 0.6 cos λt, ω₂ = 0.6 sin λt; oblate θ + α = β (space cone inside), prolate θ = α + β (outside); closed form R(b₃, ψ̇t) A(0) R(n₃, φ̇t) vs. 1000 s integration: error 1e-9, reversed order 0.6–1.7; stiffness τΔt/H = 0.2 rad = 11.46° and 0.02 rad = 1.15°, exact arctan 11.31°/1.15°; 1000 s = 16.7 min).
Frames: one at the end of each `say` block (52, from L3.json "narration"), plus dense sheets (2 fps 3:06–3:12; 1/3 s⁻¹ 3:42–5:27; 1/2 s⁻¹ 5:27–6:09) and full 1920×1080 frames for blocks 2, 4, 18, 27, 28, 32, 35, 37, 42, 48 and six crops of the space view.
Conventions: the lecture follows lessons/m02/L3_axisymmetric.md: I = diag(I_t, I_t, I_a) (M&C J_t, J₃, p. 87 "t" = transverse, p. 90), ω̇₁ = −λω₂, ω̇₂ = λω₁ with λ = −ω_p (from Eqs. 3.94a,b and 3.98), λ > 0 = right-handed about +b₃ (checked: ω̇_⊥ = λ b₃ × ω_⊥), ω = φ̇ĥ + ψ̇b₃ (Eq. 3.111 with φ̇ = ω_ℓ, ψ̇ = ω_p, Eqs. 3.108–3.110), cos θ = I_a ω₃/‖H‖ (Eq. 3.106), course "inertial precession rate" = M&C "inertial nutation rate" (p. 92). Lesson and book agree. M&C p. 91 writes "triaxial symmetry" for the coplanarity of H, ω, e₃; Eq. (3.101) shows the axisymmetric case is meant (slip in the book, as the claims table says).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson three. Pioneer ten and eleven were spinning spacecraft" | CONFIRMED | p.6: the Pioneer series is an example of "early spinners"; Pioneer 10 and 11 each carried the imaging photopolarimeter; p.7: the telescope axis was swept about the spin axis through 360° as the spacecraft rotated, and the data made up the images of Jupiter. Screen is captioned "spinner (sketch)" (generic, OK) | none |
| 2 | "The book gives the reason to spin" | UNSUPPORTED ("the reason", sentence 1) | p.6: spin stabilization "depends on" H direction being "relatively immune to disturbances" ("hard to disturb": OK); p.84 Eq. 3.58 basis. But p.7 names another advantage of spinning (the spin scans targets for sensors), which the lecture itself just showed in block 1; "the reason" makes stability the only one | "The book names one more reason to spin." (or "Spin stabilization rests on one fact.") |
| 3 | "This is Module two, lesson three. Lesson two gave you Euler's equations" | OK-uncited | course map; lesson L3 "Why this case": the closed form tests the simulator in Lesson 4 | none |
| 4 | "A quick look back at lesson two. Euler's equations give the rate of change of omega" | CONFIRMED | p.84 Eq. (3.81) ω̇ = J⁻¹[L − ω×(Jω)] (screen Iω̇ = −ω×Iω + τ equivalent); p.85 ‖H_B‖ = H constant; p.87 conservation of energy confines H_B to a path on the sphere; p.86 Eq. (3.85) ellipsoid; p.88 with dissipation the stable rotation is about the major axis (minor axis → flat spin) | none (optional: label the three lines of thumbnail 3 "minor / intermediate / major") |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives 1–3 | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Take a body with a symmetry axis, b three" | CONFIRMED | p.90: e₃ the axis of symmetry; p.87: two principal moments equal, J₁ = J₂ ≡ J_t, "t" = transverse; "axial moment" = lesson name for J₃ | none (optional: add p.87 to the cite for "transverse") |
| 8 | "When the axial moment is the larger one, the body has an oblate shape" | CONFIRMED | p.94 Fig. 3.4(b) caption "Oblate rigid body J₃ > J_t", drawn as a disc; p.88 "disc-shaped" | none |
| 9 | "When it is the smaller one, the body has a prolate shape" | CONFIRMED | p.94 Fig. 3.4(a) "Prolate rigid body J₃ < J_t", drawn as a rod; p.88 "pencil-shaped" | none |
| 10 | "Spin stabilized spacecraft are often designed more like a disc than a pencil" | CONFIRMED | p.88: steady spin about the major axis is "commonly the desired outcome", spin-stabilized spacecraft designed "more nearly disc-shaped than pencil-shaped"; major-axis spin is the outcome with dissipation. Screen "often more like a disc / spin axis = major axis" | none |
| 11 | "An ideal reaction wheel is such a symmetric body too" | CONFIRMED | p.100: each wheel is axially symmetric about its spin axis; footnote 12: "an ideal wheel" | none |
| 12 | "Before I show it. Which part of omega stays constant?" | OK-uncited | question; split of ω = ω₃ b₃ + ω_⊥ drawn as a parallelogram (correct) | none |
| 13 | "It is omega three, the part along the symmetry axis" | CONFIRMED | p.90 Eqs. (3.94a–c): ω̇₃ = 0, the other two linear in ω₁, ω₂. Screen pair = Eqs. 3.94a,b with ω_p = −λ (checked) | none |
| 14 | "Let's compute it. The transverse moment is ten, the axial moment is eighteen" | OK-uncited | computed: ω₃ = 0.5 flat; ω₁ = 0.6 cos 0.4t, ω₂ = 0.6 sin 0.4t (same size), matches Eqs. 3.104a,b with ω₀₂ = 0. Plot labels ±0.6, t = 40 s, I_t = 10, I_a = 18 kg m², ω(0) = (0.6, 0, 0.5) correct; no rate value printed | none |
| 15 | "With two equal moments, omega three is constant" (key) | CONFIRMED | p.90 Eq. 3.94c; pp.90–91 Eqs. 3.97, 3.100 (in the body frame only ω₁, ω₂ vary) | none |
| 16 | "Now ride along with the body. Look down the symmetry axis" | CONFIRMED | pp.90–91 Eqs. (3.97), (3.100): constant amplitude ω_t; "motion 3x faster" matches the code (time scale 3) | none (layout: see below, ω_⊥ label) |
| 17 | "Omega perp turns around b three at a steady rate" | CONFIRMED | p.91: ω_p is the "body nutation rate", the rate at which ω rotates about the symmetry axis in the body frame; the lesson calls the signed rate λ | none |
| 18 | "Lambda is positive when omega perp turns right handed about plus b three" | CONFIRMED | lesson "Sign convention"; Eqs. (3.94a,b), (3.98): ω_p = −λ (checked numerically, own integration). Screen "M&C: ω_p = −λ" correct | none (spoiler note: the on-screen cite "Eq. (3.98)" points at the D5 target; see Examiner rule) |
| 19 | "Both bodies spin the same way. Does omega perp turn the same way?" | OK-uncited | question; both ω₃ > 0, spin arcs counter-clockwise seen from +b₃ (right-handed) | none |
| 20 | "No. For the oblate body, omega perp turns with the spin" | CONFIRMED | p.91: ω_p has the sign of ω₃ if J_t > J₃, the opposite sign if J_t < J₃; so λ = −ω_p: same sign for oblate, opposite for prolate (p.94 says the same). Animation (2 fps, 3:06–3:12): oblate counter-clockwise, prolate clockwise, both correct | none |
| 21 | "Seen from the body, omega perp circles b three at a constant rate" (key) | CONFIRMED | pp.90–91 as #17, #20 | none (optional: "Its direction relative to the spin depends on the shape", cf. #51) |
| 22 | "Time for a quick check. A coin spins with negative omega three" | OK-uncited | question | none |
| 23 | "Negative. For a coin, lambda has the sign of omega three" | CONFIRMED | p.91 sign statement; computed λ = −0.40 for ω(0) = (0.6, 0, −0.5); spin arc clockwise, ω_⊥ clockwise | none |
| 24 | "Now step outside, into inertial space. Without torque, H is fixed" | CONFIRMED | p.79 Eq. (3.58) Ḣ_I = L_I; p.84 H_I constant without external torque; p.91 H, ω, e₃ coplanar (Eq. 3.101; reason not given, left to the lesson). det[b₃, ω, H] ≈ 0 (computed) | none |
| 25 | "So omega splits into two parts. One part is along H" | CONFIRMED | p.92 Eq. (3.111) ω = H/J_t + ω_p e₃, "sum of two (nonorthogonal) vectors"; Eqs. (3.108), (3.110): ψ, φ linear in t (constant rates). Screen ω = φ̇ĥ + ψ̇b₃ = lesson form, consistent with Eq. 3.111 | none |
| 26 | "In plain words, the body does two turns at once" (plain) | CONFIRMED | p.92 Eqs. 3.108–3.111; p.93 (precession about H, rotation about e₃) | none |
| 27 | "Watch what that means. The body turns about the fixed H" | CONFIRMED | p.92: ω_ℓ is the "inertial nutation rate", the rate at which ω and the symmetry axis rotate about the fixed H; course name "inertial precession rate" (lesson). Screen labels correct; precession right-handed (code assert, consistent with ω_ℓ > 0) | none (spoiler note: the on-screen cite "Eq. (3.109)" points at the D6 target; see Examiner rule) |
| 28 | "Before I show it. Does the tilt of b three change?" | OK-uncited | question | none |
| 29 | "No. The angle between b three and H stays constant" | CONFIRMED | p.92 Eq. (3.106) θ = cos⁻¹(J₃ω₃/H), constant, between 0 and π; screen cos θ = I_a ω₃/‖H‖ = Eq. 3.106 with J₃ → I_a | none |
| 30 | "Let's compute it. H has a size of ten point eight two" | OK-uncited | computed: ‖H‖ = √117 = 10.82, 18·0.5/10.82 = 0.832 → 0.83, θ = 33.69° → 33.7° (Eq. 3.107 route agrees). Fixed example, not a drill item | none |
| 31 | "Careful. Theta is not the angle between omega and b three" | CONFIRMED | p.93: ω precesses "at an angle β from the e₃ axis" around the body cone; Eq. (3.114) cos β = ω₃/‖ω‖; here β = 50.2° ≠ θ = 33.7° (computed, not shown). ω₃ < 0 ⇒ cos θ < 0 ⇒ θ > 90° (Eq. 3.106, θ ∈ [0, π]) | none |
| 32 | "This motion has a name. H is not along a principal axis" | CONFIRMED | p.85: if H is not aligned with a principal axis, the resulting motion of H and ω is called nutation; footnote 7: usual aerospace meaning, used differently elsewhere in classical mechanics | none |
| 33 | "In space, H stays fixed, and b three cones around it" (key) | CONFIRMED | pp.91–93 as #24, #27, #29 | none |
| 34 | "Here is the whole motion in one picture. Around b three sits the body cone" | CONFIRMED | p.93: space cone fixed in inertial space, body cone fixed in the body; tangent along ω; Fig. 3.4 | none |
| 35 | "As the body turns, its cone rolls on the space cone, without slipping" | CONFIRMED | p.93: no slippage along the line of tangency, the axis of the rotation; from the inertial frame the body cone rolls without slipping around the fixed space cone | none |
| 36 | "Time for a quick check. For a pencil shape, where is the space cone?" | OK-uncited | question; screen "oblate: space cone inside" (p.94) | none (see Examiner rule, check-yourself 2) |
| 37 | "Outside. For a prolate body, the two cones touch from the outside" | CONFIRMED | p.94: the space cone rolls on the outside of the body cone for a prolate body and on the inside for an oblate body; computed: prolate θ = α + β, oblate θ + α = β | none |
| 38 | "The body cone rolls on the space cone, and they touch along omega" (key) | CONFIRMED | pp.93–94 | none |
| 39 | "This picture also gives the closed form. Both turns run at constant rates" | WRONG (spoiler by layout) | Content CONFIRMED: pp.91–92 3-1-3 angles with ψ, φ linear in t and θ constant; rewriting A₃₁₃ gives a product of three rotations (lesson). But the three tiles sit left to right as R(b₃, ψ̇t), A(0), R(ĥ_N, φ̇t) (tile centres x = −4, 0, +4), and read as a product this is exactly the order the lesson asks the learner to find (verified numerically: this order matches a 1000 s integration to 1e-9, the reversed order does not). The narration then says "Their order is your task" over a picture that shows it | Do not show the three factors in a left-to-right row or triangle with A(0) in the middle. E.g. A(0) alone at the top centre, the two rotation tiles side by side below it (and not touching), label "three factors, order = ?" |
| 40 | "Their order is your task in the lesson. The automatic check compares your answer" | UNSUPPORTED ("a numerical run that lasts about seventeen minutes") | lesson: the grader compares with a numerical integration "over 1000 s" (graders/m02 test at t = 1000 s); "lasts" reads as wall-clock time of the check, which is not meant. Screen "1000 s ≈ 17 min" (16.7) OK | "...with a numerical run over about seventeen minutes of motion." |
| 41 | "Now add a small torque, across H. What does H do?" | OK-uncited | question | none |
| 42 | "The torque changes H, a little every second" | CONFIRMED | p.79 Eq. (3.58); p.85 Eq. (3.82) ‖ΔH_I‖ = LΔt ≈ HΔϑ for a torque transverse to H. "Length barely changes" = first-order consequence (lesson). Screen Ḣ = τ, ‖ΔH‖ = τΔt ≈ HΔϑ (L → τ), turn rate = τ/H (Eq. 3.82 / Δt) | none |
| 43 | "Let's compute it. A torque of zero point zero one newton meters" | OK-uncited | computed: 0.01·100/5 = 0.2 rad = 11.5° → "about eleven degrees", "≈ 11°"; drawn angle arctan 0.2 = 11.3° | none |
| 44 | "Time for a quick check. Now H is fifty" | OK-uncited | question | none |
| 45 | "One tenth as far, about one degree. That is gyroscopic stiffness" | CONFIRMED | p.85: a larger H gives a smaller angular motion for a given disturbance torque; 0.02 rad = 1.15° (computed). The name "gyroscopic stiffness" is the lesson's (not used in M&C) | none |
| 46 | "Careful with the direction. H moves along the torque vector" | CONFIRMED | p.79 Eq. (3.58): ΔH = τΔt, along τ; "not along the force" = lesson rule | none |
| 47 | "This is how spin stabilization holds one axis steady" | CONFIRMED | p.84: stabilize the pointing of one axis by spinning about it; p.8: Earth-pointing spacecraft with momentum bias along pitch; p.114/p.116: a large enough bias h "can provide roll/yaw stabilization" ("helps keep": OK) | none |
| 48 | "There is a price, and it comes from the same equation" | CONFIRMED | p.85 Eq. (3.82): τΔt = HΔϑ, so a deliberate turn needs a large torque or a long time (lesson; direct consequence) | none |
| 49 | "A torque across H turns it at the torque divided by H" (key) | CONFIRMED | p.85 Eq. (3.82) | none |
| 50 | "Here are the five ideas again, one picture each" | OK-uncited | transition; 5 thumbnails | none |
| 51 | "For a symmetric body, omega three is constant. Seen from the body" (recap, key) | UNSUPPORTED ("the shape sets its direction") | p.91: the shape sets the sign of ω_p relative to ω₃; the absolute direction also depends on the sign of ω₃, as the lecture's own quick check (#22–23, coin with ω₃ < 0 turns clockwise) shows. Other four sentences CONFIRMED (#15, #33, #38, #49) | "...omega perp circles b three, and the shape sets its direction relative to the spin." |
| 52 | "Next, open the lesson notebook. Compare the cones" | OK-uncited | instruction; gnclab/viz_m02.py nutation_cones() exists; D5, D6 and `gnclab check m02.L3` match the lesson | none |

## Counts (52 blocks)

- CONFIRMED: 33 (1, 4, 7, 8, 9, 10, 11, 13, 15, 16, 17, 18, 20, 21, 23, 24, 25, 26, 27, 29, 31, 32, 33, 34, 35, 37, 38, 42, 45, 46, 47, 48, 49)
- WRONG: 1 (#39 tile layout shows the rotation order of the closed form: lesson exercise and grader target)
- UNSUPPORTED: 3 (#2 "the reason to spin"; #40 "a numerical run that lasts about seventeen minutes"; #51 "the shape sets its direction")
- OK-uncited: 15 (3, 5, 6, 12, 14, 19, 22, 28, 30, 36, 41, 43, 44, 50, 52)

Total 33 + 1 + 3 + 15 = 52.

## On-screen formulas and numbers

All correct: Iω̇ = −ω×Iω + τ (Eq. 3.81 rearranged); I = diag(I_t, I_t, I_a); I_a > I_t oblate, I_a < I_t prolate (Fig. 3.4); ω̇₃ = 0, ω̇₁ = −λω₂, ω̇₂ = λω₁ (Eqs. 3.94 with ω_p = −λ); I_t = 10, I_a = 18 kg m², ω(0) = (0.6, 0, 0.5) rad/s; plot ±0.6, t = 40 s, ω₁ cosine, ω₂ sine, ω₃ flat at 0.5; ω_⊥ = (ω₁, ω₂), ‖ω_⊥‖ = const; λ > 0 right-handed about +b₃; M&C ω_p = −λ; λ < 0 for the coin with ω₃ < 0; ω = φ̇ĥ + ψ̇b₃, φ̇, ψ̇ constant (Eq. 3.111); cos θ = I_a ω₃/‖H‖ (Eq. 3.106); ‖H‖ = 10.82, cos θ = 18·0.5/10.82 = 0.83, θ = 33.7°; θ = ∠(b₃, H), ∠(b₃, ω) ≠ θ (Eq. 3.114); ω₃ < 0 ⇒ θ > 90°; body cone fixed in B, space cone fixed in N, touch along ω, prolate outside / oblate inside (p.94); R(b₃, ψ̇t), A(0), R(ĥ_N, φ̇t) (content correct; layout is the #39 spoiler); 1000 s ≈ 17 min; Ḣ = τ, ‖ΔH‖ = τΔt ≈ HΔϑ, turn rate = τ/H (Eq. 3.82); τ = 0.01 N m, Δt = 100 s, H = 5 → 0.2 rad ≈ 11°, H = 50 → 0.02 rad ≈ 1°; τΔt = HΔϑ. Motions: own integration reproduces the shown turning senses (oblate with the spin, prolate against, coin clockwise), H fixed, θ constant, cone tangency along ω. Speed labels "3x", "2.5x" match the code.

## Layout and frame review (fresh eyes)

- 2:30–2:59 (#16–#18): the ω_⊥ label is fixed at the upper right of the circle while the arrow turns; at the end of #17 and #18 the arrow points lower left, far from its label. Attach the label to the moving arrow tip (always_redraw, outward offset) or label the dashed circle instead.
- 0:05–0:20 (#1–#2): the yellow sweep ellipse touches the left edge of the Jupiter disc.
- 4:10–4:28 (#27–#28): the b₃ label sits on the white rim of the disc (touches the outline).
- 5:55–6:08 (#37–#38, prolate cones): the ω label touches the green body-cone rim at times (e.g. end of #37, 6:03).
- 6:45–6:56 (#42): the Δϑ label crosses the tilted (new) H arrow.
- 7:31–7:54 (#47–#49): "large torque or long time" and "momentum-bias wheel" are scaled below the 30 pt phone minimum (about 24–27 pt; mark_small hides them from the audit). Shorten the text or use two lines.
- 0:34–0:50 (#4): third recap thumbnail has three unlabelled coloured lines; the dot almost touches the blue line (optional: labels).
- Cross-fades of about 1 s put two texts on the same spot: 4:28–4:31 "Does the tilt of b3 change?" over "nutation angle: constant"; ~4:58 "θ = ∠(b₃, H)" over the fading ‖H‖ work; 5:27 the two chapter headings. Minor.
- Minor notation: plain text "+b3", "b3, omega, H:", "Does the tilt of b3", "touch along omega" beside the symbols b₃, ω elsewhere. The 3:00–3:42 views still run 3x faster without the speed label (narration gives no rate, so optional).
- Narration and picture otherwise match at every block end; no clipped text; nothing outside the content area; long silences are only the seven planned think pauses (L3.json).

## Examiner rule (drills m02.nutation, m02.precession, m02.gyro-stiffness; derivations D5, D6; lesson exercises)

- WRONG: #39 (see table). The tile layout reveals the order of the three rotations of the closed-form attitude (lesson task, checked by the grader). Note for the tool owner: lessons/m02/L3_axisymmetric.md ("The closed-form attitude") lists the three factors in the same sequence; consider rewording it too (outside this lecture).
- Not revealed: λ in terms of the moments (D5), the precession rate (D6), ψ̇ vs λ, the reason for coplanarity (check-yourself 1), the thruster direction (check-yourself 3; only the lesson's rule "along the torque, not the force"). No rate value is printed. Drill answers: no λ, period or φ̇ value; nutation angle only as the lesson's cos θ formula and a fixed worked example; τ/H only at lesson level (the drill's rpm → H step is not shown).
- Pointers (recommended, not required): the citation band shows "Eq. (3.98)" in #18 next to "find lambda: D5", and "Eq. (3.109)" in #27 next to "find it: derivation D6"; these are the exact book equations that hold the D5 and D6 targets. Cite the pages without the equation numbers (e.g. "M&C §3.3.4.1, pp. 90–91" and "pp. 92–93").
- Borderline (author decision): #36–#37 and the screen "oblate: space cone inside" imply the answer to check-yourself 2 (which of the two angles to b₃ is larger for an oblate body), although the code docstring says the lecture does not reveal it. It is a check-yourself item, not a drill or derivation target, and it is the p.94 fact behind the lesson's "See it" task.

## Claims table

Consistent in count with the lecture (36 cited blocks; rows 4, 8 and 27 cover two blocks each, rows 30–33 are appended out of order). Row 23 should note the wording fix of #40. Row 29 needs "relative to the spin" with #51. Row 2 matches p.6 but the narration says "the reason"; fix the lecture (#2), not the row. Row 22 should record the layout change of #39.

## Optional points

- #4: label the lines of the third recap thumbnail.
- #7: add p.87 (J_t, "t" = transverse) to the cite.
- #21: "Its direction relative to the spin depends on the shape."
- #18, #27: drop the equation numbers from the on-screen cites (above).
- Title card "about 8 minutes" for a 509.6 s render (8.5 min): acceptable.

## Change 2026-12-15 (source audit SRC-V01-01, -02, -03)

- SRC-V01-01 (medium, spoiler by geometry, check-yourself 2): for an oblate
  body ω lies on the far side of H from b₃ (M&C Eq. 3.111, p. 92; p. 94, Fig.
  3.4b), so any correct picture of the coin with b₃, ω and H together, and any
  correct picture of the oblate cones, shows which angle to b₃ is larger.
  Changes: (a) chapter 3, blocks 1–3 ("one plane", "ω splits", "in plain
  words") now show the pencil (prolate, I_a = 4, ω(0) = (0.4, 0, 0.5)), where ω
  lies between b₃ and H; label "prolate (pencil)"; narration "... and take a
  pencil shape". (b) From block 4 ("Back to the coin, and watch what that
  means ...") the coin is drawn without ω (body, b₃, H, trail, θ arc); the
  worked θ = 33.7° and all its asserts are unchanged; label "oblate (coin)".
  (c) Chapter 4 draws only the prolate cones (intro, rolling at real time, no
  speed note). The old quick check "for a pencil, where is the space cone?"
  is replaced, because the prolate cones are now on screen from the start: the
  rolling block says "For a prolate body, the space cone is on the outside of
  the body cone" (p. 94), and the new quick check asks what happens to the two
  cones when ω points along b₃. Answer: both shrink to one line, θ = 0, no
  nutation (Eqs. 3.106, 3.107, 3.114; α = |θ − β|, p. 94; p. 85), asserted for
  the pencil with ω = (0, 0, 0.5). The coin pointer to check-yourself 2 stays.
  (d) The recap thumbnail "rolling cones" now shows the prolate cones. The
  oblate β > θ assert stays in the code (not shown).
- SRC-V01-02 (check-yourself 3): the narration "H moves along the torque
  vector, not along the force that makes the torque" and the screen lines
  "H moves along the torque / not along the force" are removed. New narration:
  "Careful with the direction of that turn. The thruster question in the lesson
  tests exactly this." Screen: "direction of the turn: / thruster question / in
  the lesson"; the H, τ, τΔt picture (Eq. 3.58, already shown in the block
  before) stays without the "same direction" label.
- SRC-V01-03 (grader internals): "The automatic check compares your answer
  with a numerical run over about seventeen minutes of motion. A wrong order
  shows at once." became "The automatic check catches a wrong order."; screen
  "check: numerical run, 1000 s ≈ 17 min" became "the automatic check catches
  a wrong order".
- Docstring examiner rule updated (oblate pictures, thruster rule, grader).
- Sources: M&C pp. 92, 93, 94 re-read (text layer) for Eqs. 3.106, 3.107,
  3.111, 3.114 and the p. 94 statements on the cones and α = |θ − β|.
- Lead, check in the rendered frames: chapter 3 start (old cut 03:45–04:25:
  pencil with the plane fan, b₃ label placement, "prolate (pencil)" label);
  the switch to the coin without ω at block 4 (old cut about 04:25); chapter 4
  (old cut 05:30–06:15: prolate cones, ω label clear of the rims, the new
  quick-check question and answer texts in the right column, nothing below
  y = −3.1); the direction block (old cut 07:26); the tiles block (old cut
  06:30); the recap thumbnail 4 (old cut 08:00) fits its cell.
