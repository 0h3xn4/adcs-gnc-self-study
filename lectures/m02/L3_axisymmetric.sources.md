# m02.L3 — Axisymmetric torque-free motion: claims table

Lecture source: `lectures/m02/L3_axisymmetric.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout, helpers,
3-D view and colours from the approved M01 lectures and M02 L1–L2).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. Pages are printed page numbers.
"Page image" means that I read the passage or equation from a rendered image of
the page, not from the text layer. Page images read in this session: M&C pp. 6,
7, 8, 79, 84, 85, 86, 88, 90, 91, 92, 93, 94, 100, 113, 114, 115, 116.

**Conventions (stated in the lecture and checked on the pages).** The course
follows the lesson; M&C write J_t, J_3 for the course's I_t, I_a, e_3 for b₃, L
for the torque τ, and drop nothing else:

- I = diag(I_t, I_t, I_a), b₃ the symmetry axis; oblate I_a > I_t, prolate
  I_a < I_t (M&C §3.3.4.1, p. 90; Fig. 3.4, p. 94);
- ω̇₃ = 0 and the transverse pair ω̇₁ = −λω₂, ω̇₂ = λω₁ (M&C Eqs. 3.94a–c,
  p. 90, with M&C's body nutation rate ω_p = −λ, Eq. 3.98 and p. 91). The scene
  code checks the pair and the sign of λ numerically for both example bodies;
- ω = φ̇ ĥ + ψ̇ b₃ with constant rates (M&C p. 92, text after Eq. 3.111; the
  lecture shows only the lesson's symbolic form, not M&C's Eq. 3.111, which
  contains the rate values);
- cos θ = I_a ω₃ / ‖H‖, θ ∈ [0°, 180°] (M&C Eqs. 3.106, 3.107, p. 92);
- φ̇ is the course's "inertial precession rate"; M&C call the same rate the
  inertial nutation rate ω_ℓ (Eq. 3.109, p. 92).

**Examiner rule.** The lecture does not show or say: λ in terms of the moments
(derivation D5; Eq. 3.98 is cited only for the sign relation ω_p = −λ); the
precession rate (derivation D6; Eqs. 3.109 and 3.111 are not shown); the
relation between ψ̇ and λ (lesson exercise); the order of the three rotations
of the closed-form attitude (lesson exercise, grader); why b₃, ω and H are
coplanar (check-yourself 1; M&C Eq. 3.101 is not shown, and no H_B components
are shown); which of the two angles to b₃ is larger for an oblate body
(check-yourself 2; the angle between ω and b₃ is named but never labelled or
computed; since 2026-12-15, SRC-V01-01, ω is drawn together with H and b₃ only
for the prolate body: the oblate body in space is drawn without ω, and only the
prolate cones are drawn, because their geometry shows the answer); where a
thruster push moves the spin axis (check-yourself 3; since 2026-12-15,
SRC-V01-02, the direction rule is not stated, only pointed to); how the grader
checks the closed form (since 2026-12-15, SRC-V01-03). No rate value is
printed. The worked numbers (I_t = 10, I_a = 18 kg m², ω(0) = (0.6, 0, 0.5)
rad/s; τ = 0.01 N m for 100 s on H = 5 and 50 N m s) are fixed examples, not
drill items.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Pioneer 10 and 11 were early spinning spacecraft; as the spacecraft rotated, the spin swept the imaging photopolarimeter's telescope axis 360° about the spin axis, and its data made up the images of Jupiter. | M&C Ch. 1, pp. 6–7, Fig. 1.3 | page images |
| 2 | (spoken: "The book names one more reason to spin", after the Pioneer scan of row 1, p. 7) Spin stabilization rests on the direction of a rigid spinning body's angular momentum being relatively immune to disturbances; with no external torque H is constant (basis of spin stabilization). | M&C Ch. 1, p. 6; §3.3.3.1, p. 84 | page images |
| 3 | Recap of L2: Euler's equation gives ω̇; torque-free, ‖H‖ and the energy are constant, so H seen in the body (H_B) moves on the intersection of the momentum sphere and the energy ellipsoid; with energy dissipation only rotation about the major axis is stable (H²/J_max). | M&C §3.3.2, p. 84, Eq. (3.81); §3.3.3, p. 85 (‖H_B‖ = H), p. 86, Eq. (3.85) and Fig. 3.2, p. 88 | page images |
| 4a | Axial symmetry: two principal moments equal (transverse, J₁ = J₂ ≡ J_t, "t" = transverse), the third about the symmetry axis (axial). | M&C pp. 87, 90 | page images |
| 4b | Oblate = axial larger (disc/coin), prolate = axial smaller (pencil); two short blocks, one per shape. | M&C Fig. 3.4 and caption, p. 94 | page image |
| 5 | Spin-stabilized spacecraft are often (M&C: "commonly") designed more nearly disc-shaped than pencil-shaped, so that the spin is about the major axis, the stable outcome with energy dissipation. | M&C §3.3.3.2, p. 88 | page image |
| 6 | For axial symmetry the third Euler equation gives ω̇₃ = 0; the other two are a linear pair in ω₁, ω₂ (screen: course form with λ). | M&C §3.3.4.1, p. 90, Eqs. (3.94a–c) | page image; numeric (asserted) |
| 7 | Key: with two equal moments ω₃ is constant; only the transverse part moves (sinusoids of constant amplitude ω_t). | M&C §3.3.4.1, pp. 90–91, Eqs. (3.94c), (3.97), (3.100) | page images; numeric |
| 8a | Seen in the body, the transverse part keeps its length (constant amplitude ω_t). | M&C §3.3.4.1, pp. 90–91, Eqs. (3.97), (3.100) | page images; numeric |
| 8b | It rotates about the symmetry axis at a constant rate, the body nutation rate. | M&C §3.3.4.1, p. 91 (text after Eq. 3.100) | page image; numeric |
| 9 | Course sign: λ > 0 = right-handed about +b₃; M&C's body nutation rate has the opposite sign (ω_p = −λ); finding λ is D5. | lesson L3 "Sign convention"; M&C §3.3.4.1, pp. 90–91, Eqs. (3.94a,b), (3.98) (on-screen cite: pp. 90–91 only, no equation number, see the examiner rule) | page images; numeric (pair checked with the integrated rates) |
| 10 | ω_p has the sign of ω₃ if J_t > J₃ (prolate) and the opposite sign if J_t < J₃ (oblate); so λ = −ω_p has the sign of ω₃ for an oblate body and the opposite sign for a prolate one. | M&C §3.3.4.1, p. 91 (also p. 94 text) | page images; numeric (asserted: λ = +0.4 and −0.3 rad/s for the two bodies, not shown) |
| 11 | Key: seen from the body, ω⊥ circles b₃ at a constant rate; its direction relative to the spin depends on the shape. | M&C §3.3.4.1, pp. 90–91 | page images |
| 12 | Without torque H is fixed in the inertial frame; H, ω and e₃ are coplanar (reason: lesson exercise). Drawn with the pencil (prolate) since 2026-12-15 (SRC-V01-01); rows 13 and 32 keep that picture, row 14 onward goes back to the coin without ω. | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.4.1, p. 91 (text before Eq. 3.101) | page images; numeric (det asserted ≈ 0) |
| 13 | ω is the sum of two (non-orthogonal) vectors, one along H and one along e₃, with constant rates. | M&C §3.3.4.1, p. 92 (text after Eq. 3.111); Eqs. (3.108), (3.110) constant rates | page image; numeric (decomposition asserted) |
| 14 | The symmetry axis (and ω) rotate about the fixed H; M&C call this rate the inertial nutation rate ω_ℓ; the course calls it the inertial precession rate; finding it is D6. | M&C §3.3.4.1, pp. 92–93, Eq. (3.109) and text (on-screen cite: pp. 92–93 only); lesson L3 | page images; numeric (right-handed precession asserted) |
| 15 | The nutation angle θ between b₃ and H is constant, 0 ≤ θ ≤ π, cos θ = J₃ω₃/H (sin θ = J_t ω_t/H). | M&C §3.3.4.1, p. 92, Eqs. (3.106), (3.107) | page image; numeric (asserted constant) |
| 16 | θ is not the angle between ω and b₃; that is the body cone angle β (cos β = ω₃/‖ω‖), in general different (lesson: "differ in general"); with ω₃ < 0, cos θ < 0 so θ > 90°. | M&C §3.3.4.1, p. 92, Eq. (3.106); p. 93, Eq. (3.114) | page images |
| 17 | Key: in space, H stays fixed and b₃ cones around it at the constant nutation angle. | M&C §3.3.4.1, pp. 91–93 | page images |
| 18 | Body cone (about e₃, fixed in the body) and space cone (about H, fixed in inertial space); they are tangent along ω. Shown for the pencil (prolate) only since 2026-12-15 (SRC-V01-01). | M&C §3.3.4.1, p. 93; Fig. 3.4, p. 94 | page images; numeric (ω on both cones, asserted) |
| 19 | The body cone rolls without slipping on the space cone; the line of tangency is ω, the axis the rotation takes place about. | M&C §3.3.4.1, p. 93 | page image |
| 20 | Prolate: the space cone rolls on the outside of the body cone (spoken and shown; since 2026-12-15 in the rolling block, sentence 3, screen "space cone outside"). The oblate case is not stated or drawn: it is check-yourself question 2 (pointer only, now in the quick-check answer, screen "coin (oblate): Check yourself, question 2"). | M&C §3.3.4.1, p. 94 (text after Fig. 3.4), Fig. 3.4 | page image; numeric (β > θ oblate, β < θ prolate, asserted; not spoken) |
| 21 | Key: the body cone rolls on the space cone, touching along ω. | M&C §3.3.4.1, pp. 93–94 | page images |
| 22 | Both rotations have constant rates about axes fixed in their own frames (b₃ in B, H in N); with the initial attitude, the attitude is a product of three rotations. The order: lesson task. Layout: A(0) alone at the top, the two rotation tiles side by side below it (no row of three, no product reading); no order spoken. | M&C §3.3.4.1, pp. 91–92 (3-1-3 Euler angles with ψ, φ linear in time, Eqs. 3.108, 3.110, not shown); lesson L3 "The closed-form attitude" | page images |
| 23 | The automatic check catches a wrong order (spoken and on screen). Since 2026-12-15 (SRC-V01-03) the lecture no longer says how the grader checks it (it said "a numerical run over about seventeen minutes", screen "1000 s ≈ 17 min"). Course instruction, uncited. | lesson L3 | — |
| 24 | Ḣ = τ (inertial); a torque L transverse to H over Δt changes H by ‖ΔH‖ = LΔt ≈ HΔϑ, so H turns, at the rate τ/H; a transverse torque does not change ‖H‖ to first order (lesson). | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.3.1, p. 85, Eq. (3.82) | page images; numeric |
| 25 | Larger H → smaller angular motion for the same torque (one tenth the turn for ten times H). | M&C §3.3.3.1, p. 85, Eq. (3.82) and text | page image; numeric (asserted) |
| 26 | Pointer only since 2026-12-15 (SRC-V01-02): "Careful with the direction of that turn. The thruster question in the lesson tests exactly this." Screen: the H, τ, τΔt picture of row 24 (ΔH = τΔt, Eq. 3.58) and "direction of the turn: thruster question in the lesson". The earlier rule "along the torque, not along the force" is no longer stated (it nearly answered check-yourself 3). | M&C §3.3.1, p. 79, Eq. (3.58); lesson L3 "Gyroscopic stiffness" | page image |
| 27 | (two blocks: 27a spin stabilization and momentum bias, cited p. 84, p. 8, p. 116; 27b the price, cited Eq. 3.82) Spin stabilization stabilizes the pointing of one axis by spinning about it; a momentum-bias wheel (along pitch) is used by Earth-pointing spacecraft, and a large enough bias provides roll/yaw stabilization (spoken: "a large enough momentum bias wheel helps keep an Earth pointing spacecraft steady in roll and in yaw"); turning the axis on purpose needs τΔt = HΔϑ: large torque or long time. | M&C §3.3.3.1, pp. 84–85, Eq. (3.82); Ch. 1, p. 8; §3.3.8, p. 116 | page images |
| 28 | Key: a torque across H turns it at τ/H; large H, stiff axis. | M&C §3.3.3.1, p. 85, Eq. (3.82) | page image |
| 29 | Recap (one key block, five sentences): rows 7, 11 ("its direction relative to the spin"), 17, 21, 28. | M&C §3.3.4.1, pp. 90–94; §3.3.3.1, p. 85 | as above |
| 30 | An ideal reaction wheel is an axisymmetric body; its spin axis is the symmetry axis (chapter 1). | M&C §3.3.5.1, p. 100 | page image |
| 31 | Quick check: a coin (oblate) with ω₃ < 0 has λ < 0; for an oblate body λ has the sign of ω₃, so ω⊥ turns with the spin (chapter 2). | M&C §3.3.4.1, p. 91 (sign statement, as row 10) | page image; numeric (asserted with ω(0) = (0.6, 0, −0.5)) |
| 32 | In plain words: the body turns about the fixed H and about its own symmetry axis at the same time (restates row 13). | M&C §3.3.4.1, pp. 92–93 | page images |
| 34 | Quick check (chapter 4, since 2026-12-15, SRC-V01-01): with ω along b₃ (ω⊥ = 0) both cones shrink to one line: θ = 0 (sin θ = I_t ω_t/H = 0, Eqs. 3.106–3.107), β = 0 (Eq. 3.114) and α = \|θ − β\| = 0 (p. 94); ω, H and b₃ point the same way; no nutation (H along a principal axis, p. 85). | M&C §3.3.4.1, pp. 92–94, Eqs. (3.106), (3.107), (3.114); §3.3.3.1, p. 85 | page images (pp. 92, 93, 94 text layer re-read 2026-12-15); numeric (asserted for the pencil with ω = (0, 0, 0.5)) |
| 33 | When H is not aligned with a principal axis, the resulting motion is called nutation; this is the usual aerospace meaning of the term, other parts of classical mechanics use the word differently (chapter 3, over the precessing body). | M&C §3.3.3.1, p. 85 and footnote 7 | page image |

## Computed on screen (no citation needed)

- Oblate example: I_t = 10, I_a = 18 kg m², ω(0) = (0.6, 0, 0.5) rad/s;
  ω₁ = 0.6 cos λt, ω₂ = 0.6 sin λt, ω₃ = 0.5 over 40 s (integrated, asserted;
  no rate value shown). ‖H‖ = ‖Iω‖ = 10.82 N m s; cos θ = 18·0.5/10.82 = 0.83;
  θ = 33.7° (asserted, and sin θ by Eq. 3.107 cross-checked).
- All motions are integrations of dA/dt = −[ω×]A and Euler's equations
  (scipy, rtol 1e-11). Asserted along the run: H_N fixed, ω₃ and ‖ω⊥‖
  constant, θ constant, det[b₃, ω, H] ≈ 0, right-handed precession of b₃ about
  H, ω on the space cone. Top views run 3× faster than real time (said on
  screen). Since 2026-12-15 the prolate cones run in real time (no speed
  note; before, 2.5× with a note).
- Prolate example (pencil, no numbers shown): I_a = 4, ω(0) = (0.4, 0, 0.5);
  used for the plane picture at the start of chapter 3, the cones of chapter 4
  and the recap thumbnail "rolling cones" (since 2026-12-15, SRC-V01-01).
- Stiffness: τ = 0.01 N m for 100 s: H = 5 N m s → Δϑ ≈ 0.2 rad ≈ 11°;
  H = 50 → 0.02 rad ≈ 1° (asserted; the drawn angle is the exact
  arctan(τΔt/H) = 11.3°, 1.1°, which round to the same degrees).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| recap: I ω̇ = −ω × Iω + τ; sphere meets ellipsoid; "with loss: major axis" | M&C p. 84, Eq. (3.81); p. 86, Eq. (3.85), Fig. 3.2; p. 88 |
| I = diag(I_t, I_t, I_a); I_a > I_t oblate (coin), I_a < I_t prolate (pencil) | M&C p. 90; Fig. 3.4 caption, p. 94 |
| "spin-stabilized spacecraft: often more like a disc, spin axis = major axis" | M&C p. 88 ("commonly") |
| ω̇₃ = 0; ω̇₁ = −λω₂, ω̇₂ = λω₁ | M&C Eqs. (3.94a–c), p. 90, with ω_p = −λ (Eq. 3.98, sign only) |
| ω⊥ = (ω₁, ω₂), ‖ω⊥‖ = const, "rate λ: body nutation rate" | M&C pp. 90–91, Eqs. (3.97), (3.100) |
| "λ > 0: right-handed about +b₃", "M&C: ω_p = −λ" | lesson; M&C Eqs. (3.94), (3.98) (checked numerically) |
| "b₃, ω, H: always in one plane" | M&C p. 91 |
| ω = φ̇ ĥ + ψ̇ b₃, "φ̇, ψ̇ constant" | M&C p. 92 (text after Eq. 3.111); Eqs. (3.108), (3.110) |
| "φ̇: inertial precession rate", "M&C: inertial nutation rate ω_ℓ" | lesson; M&C p. 92, Eq. (3.109) and text |
| cos θ = I_a ω₃ / ‖H‖ | M&C p. 92, Eq. (3.106) (J₃ → I_a) |
| "θ = ∠(b₃, H)", "∠(b₃, ω): body cone angle, not θ", "ω₃ < 0 ⇒ θ > 90°" | M&C p. 92, Eq. (3.106); p. 93, Eq. (3.114) |
| "body cone: fixed in B", "space cone: fixed in N", "touch along ω", "rolls without slipping" | M&C p. 93; Fig. 3.4 |
| "space cone outside" (prolate); "coin (oblate): Check yourself, question 2" (pointer) | M&C p. 94; lesson L3 |
| "omega along b3: what happens to the cones?"; "both cones: one line", "ω⊥ = 0: θ = 0", "no nutation" | M&C pp. 92–94, Eqs. (3.106), (3.107), (3.114); p. 85 |
| "prolate (pencil)", "oblate (coin)" (chapter 3 and 4 labels) | M&C Fig. 3.4 caption, p. 94 |
| A(0) "initial attitude" alone on top; R(b₃, ψ̇t) and R(ĥ_N, φ̇t) side by side below; "three factors, order = ?" | lesson L3 (order deliberately not shown) |
| Ḣ = τ; ‖ΔH‖ = τΔt ≈ HΔϑ; turn rate = τ/H | M&C p. 79, Eq. (3.58); p. 85, Eq. (3.82) (L → τ) |
| τΔt = HΔϑ, "large torque or long time" | M&C Eq. (3.82); lesson |
| "momentum-bias wheel, roll and yaw" | M&C p. 8; p. 116 |
| "ideal reaction wheel" (spin axis = symmetry axis) | M&C p. 100 |
| "coin ω₃ < 0", "λ < 0", "coin: same sign as the spin" | M&C p. 91 (sign statement) |
| "H not along a principal axis", "nutation", "(the aerospace meaning)" | M&C p. 85 and footnote 7 |

## Lesson text versus book

Checked `lessons/m02/L3_axisymmetric.md` against the pages above. Agreement:
J_t, J₃ ↔ I_t, I_a; Eqs. (3.94), (3.97)–(3.100) for the body view; λ = −ω_p
and the sign statement (p. 91); H fixed and coplanarity (p. 91); the naming
"inertial nutation rate" (p. 92); Eqs. (3.106)–(3.107) for θ and Eq. (3.114)
for the body cone angle; cones (pp. 93–94, Fig. 3.4); ideal wheel axisymmetric
(p. 100); Eq. (3.82) (p. 85); spin stabilization (pp. 84–85); momentum bias
(§3.3.8, pp. 114–116). Remarks, no disagreement with the lesson:

- M&C p. 91 says H, ω and e₃ are coplanar "in the case of triaxial symmetry";
  the context (axial symmetry, Eq. 3.101 with J_t, J₃) shows this is a slip for
  axial symmetry. The lesson and lecture say coplanar for the axisymmetric body.
- M&C solve the attitude with 3-1-3 Euler angles (pp. 91–92); the lesson asks
  for a product of three rotations, which is the same content in matrix form.

## Left out (no source read, or a spoiler)

- Coning of a misaligned pointing axis, balance weights and movable balance
  weights, nutation dampers (pp. 85, 88): read, left out (an earlier draft had
  a coning block over the nutation picture; the picture shows nutation, not
  coning, so the block now names nutation instead).
- The herpolhode and Eq. (3.113): read, not needed.
- D5, D6, ψ̇ vs λ, the rotation order, the coplanarity proof, the two-angle
  comparison and the thruster direction: lesson exercises, named only.

## Narration changes for the voice (Phonon, Preston)

- I_t and I_a are spoken as "the transverse moment" and "the axial moment"
  (single letters with a lowercase subscript would be read as words).
- φ̇ and ψ̇ are not spoken; the narration says "one part along H, one along
  b three" and "the precession rate".

## Changes in the continuation session (2026-12-08)

All cited pages re-read as page images in this session: M&C pp. 6, 7, 8, 79,
84, 85, 88, 90, 91, 92, 93, 94, 100, 116.

- Disc sentence: "are designed" became "are often designed" (p. 88: "commonly
  the desired outcome"); screen "often more like a disc".
- Body cone angle: "it is different" became "in general it is different"
  (lesson: "differ in general"; equal only when ω_t = 0).
- Momentum bias: "does the same ... about the roll and yaw axes" became "a large
  enough momentum bias wheel helps keep ... steady in roll and in yaw" (p. 116:
  "a large enough ... momentum bias h can provide roll/yaw stabilization").
- Coning block removed: p. 85 coning is a pointing axis misaligned from the
  spin principal axis in pure spin; the picture on screen at that moment is
  nutation (b₃ about H). Replaced by the naming of nutation from p. 85 and
  footnote 7.
- L2 recap: "H moves" became "H, seen in the body, moves" (M&C Eq. 3.85 is
  for H_B); the three thumbnails now appear with sentences 2, 3 and 5.
- Grader: the voice read "one thousand seconds" as "one zero zero zero", so the
  narration keeps "about seventeen minutes" and the screen now says
  "1000 s ≈ 17 min" (1000/60 = 16.7).
- Three long blocks split in two for the voice (shape, body view, uses/price);
  rows 4, 8 and 27 now cover two blocks each.
- Voice rewordings (no change of meaning): "Now ride along with the body";
  "When the axial moment is the larger one, the body has an oblate shape" (the
  bare "is oblate" was heard as "a blade" in every take); "This rate is the
  body nutation rate. The lesson calls it lambda" ("nutation" at the clip end
  was heard as "mutation"); "There is a price, and it comes from ...".
- Recap: the two key blocks merged into one (the gap between them was a 1.4 s
  silence).
- Layout: intro caption moved off the spin axis; "fixed in space" raised to
  the height of the H tip (the ω label touched it); the b₃ label now sits
  outward and up from the tip (it lay on the dashed trail ring).
- b₃ label in the 3-D space view: placed by a search for the most clearance
  from the precession ring, H, ω and the b₃ shaft (it still touched the ring).
- "It is the part along the symmetry axis" became "It is omega three, the part
  along the symmetry axis" (the clip audit heard an extra word).

## Render and audits (2026-12-08, after the independent claim check)

Render `lectures_v4/m02/L3.mp4`: 514.5 s (8.6 min), 52 say blocks, 1,373 words,
36 citations, 0 visual findings, 0 style warnings, 0 take warnings. Silences
over 1.2 s: the seven planned think pauses, plus one 1.2 s block boundary at
3:27 (chapter-2 key, then the coin quick check). Clip audit: 52 clips, one
flag, "see" heard as "sea" (5:57, a homophone, so the audio is correct).
Full-video audit: no clipping, clicks or overlaps; one recogniser ambiguity,
"oblate" heard as "ablate" (3:07), in a clip that passes on its own. Frame
review at 1 fps of every changed passage (intro sweep, omega-perp label, b3
label, trap, chapter-4 start, prolate omega label, tiles, delta-theta label,
uses texts at 30 pt): no overlaps, nothing outside the content area.

## Changes after the independent claim check (2026-12-08)

From `L3_axisymmetric.verification.md` (v1):

- #39 (WRONG, spoiler by layout): the three tiles R(b₃, ψ̇t), A(0), R(ĥ_N, φ̇t)
  stood in a row that read as the product the lesson asks for. Now A(0)
  ("initial attitude") is alone at the top centre and the two rotation tiles
  sit side by side below it; the caption reads "three factors, order = ?". No
  order is spoken.
- #2 (UNSUPPORTED): "The book gives the reason to spin" became "The book names
  one more reason to spin" (p. 7 names scanning as another advantage).
- #40 (UNSUPPORTED): "a numerical run that lasts about seventeen minutes"
  became "a numerical run over about seventeen minutes of motion".
- #51 (UNSUPPORTED): the recap now says "the shape sets its direction relative
  to the spin"; #21 (optional) likewise "Its direction relative to the spin
  depends on the shape".
- Spoiler hygiene: the on-screen cites of #18 and #27 no longer show Eq. (3.98)
  and Eq. (3.109) (they hold the D5 and D6 targets); pages only.
- #36–#37: the lesson's Read section does not state where the space cone lies
  for an oblate body, so "oblate: space cone inside" and "the space cone sat
  inside" were removed. The prolate answer (p. 94) stays; the oblate case is a
  pointer: "For a coin, see check yourself, question two" (screen "coin (oblate): Check yourself, question 2").
- #7 (optional): cite now pp. 87, 90 (p. 87: "t" = transverse, read as image).
- Layout: the ω⊥ label follows its turning arrow (placed by a clearance search
  around the tip); Jupiter moved off the sweep ellipse; the b₃ label in the
  space view also avoids the disk rim; the ω label on the cones avoids both
  cone rims; the Δϑ label sits right of the tilted H; "momentum-bias / wheel"
  and "large torque / or long time" on two lines at 30 pt (no more scaling
  below the minimum); the cross-fades at 4:28, 4:58 and 5:27 now fade out
  first, then fade in.
- Not changed: the optional labels on the third lesson-2 thumbnail (no room at
  30 pt in a third of the frame).

