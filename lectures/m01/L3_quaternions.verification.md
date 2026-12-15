# Verification v1: m01.L3 "Quaternions"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m01/L3_quaternions.py (54 `say` blocks incl. `key_after`; 32 cited, 22 uncited).
Claims table lectures/m01/L3_quaternions.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 2, 3, 27, 37, 38, 39, 40, 42, 45, 46, 47, 48, 52, 55, 57, 59, 289, 290, 291, 313.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad l3v/chk.py: own A(e,φ) typed from Eq. 2.108, own q(e,φ) from Eq. 2.124, own A(q) typed from the component form of Eq. 2.125, own ⊗ and ⊙ typed from Eqs. 2.82a/b; e = (2,3,6)/7, φ = 120°: sin/cos 60°, q, A(q), A·e = e, the four squares at 120° and 180° by the Eq. 2.135 trace/diagonal route, q at 360°/720°, A(−q), A([0,0,0,−1]), the 60°/50° chain with both products, conjugate, error example 20° about axis 3, −δq, 2δq3, naive/absolute error angles, 2 arccos 0.995).
Conventions: the lecture uses M&C's throughout: scalar last (Eq. 2.81), q = [e sin(φ/2); cos(φ/2)] (Eq. 2.124), passive A(q) (Eq. 2.125, first line on screen verbatim apart from q_v for q_{1:3}), ⊗ with A(q⊗p) = A(q)A(p) (Eq. 2.133), Hamilton = M&C's ⊙ (p. 38), conjugate Eq. 2.91, δq = q ⊗ q_ref⁻¹ (Eq. 7.2 with q_c → q_ref). Same as lessons/m01/L3_quaternions.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson three. The first paper on an attitude Kalman filter used Euler angles" | UNSUPPORTED (sentence 2 and the 1970 label) | p.2 (image): Farrell published "the first known paper" using a Kalman filter for attitude estimation in 1970, but a constant-gain filter "had been proposed earlier" and Kalman filters had "appeared previously" in contractor and conference reports; Farrell used Euler angles. The narration drops "known", and the screen label "first attitude Kalman filter: Euler angles" claims the first filter, not the first known paper. p.3: quaternion implementations "had gained prominence by the mid 1970s" ("a few years later": OK). p.2: QUEST developed for Magsat, launched late 1979: CONFIRMED | Narration: "The first known paper on an attitude Kalman filter used Euler angles." Screen label 1970: "first known Kalman filter paper:" / "Euler angles" |
| 2 | "Quest was the first algorithm of its kind suited to onboard computers" | CONFIRMED | p.2: among solutions to Wahba's problem, QUEST "was the first algorithm suited to onboard computer processors and is still the most widely employed". "why four numbers won": p.313 "parameterization of choice" | none |
| 3 | "This is where you are. Module one, lesson three" | OK-uncited | course map; m01.L4 = "Attitude kinematics and integration"; m06 = EKF, MEKF and UKF (gnclab/content/m01.py, m06.py) | none |
| 4 | "A quick look back at lesson two. Yaw, pitch and roll turn about the moving axis set" | CONFIRMED | p.52 Eq. (2.152): product of three rotations through intermediate frames; p.55 Eq. (2.164) A_321 = A(e1,·)A(e2,θ)A(e3,·) = R1R2R3 (course names); p.57 Eq. (2.173): lock at θ = ∓π/2, matrix depends only on the sum/difference of the outer angles; p.45: no global three-component parameterization without singular points. Thumbnails A_BN = R1R2R3, "θ = 90°: lock", "3 numbers: a singular point somewhere" match | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals; match lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Lesson one showed you a key fact. Any attitude is one single turn" | CONFIRMED | p.40: Euler's theorem, any rotation is a rotation about a fixed axis; p.42 Eq. (2.108). e = (2,3,6)/7 has norm 1 (computed); animation turns B about e by 120° with A(e,φ) | none |
| 8 | "How many numbers do you need to store this turn?" | OK-uncited | question | none |
| 9 | "The quaternion uses four. Its first three numbers are the axis, times the sine" | CONFIRMED | p.45 Eq. (2.124) q = [e sin(ϑ/2); cos(ϑ/2)]; p.37 Eq. (2.81) vector part q_{1:3}, scalar part q4 last. Screen q = [e sin(φ/2); cos(φ/2)], labels q_v / q_4, "scalar part: last" | none |
| 10 | "In plain words, the vector part points along the axis, and grows with the angle" | UNSUPPORTED ("grows with the angle", unqualified) | Eq. (2.124): the length of the vector part is sin(φ/2), which grows only for 0 ≤ φ ≤ 180° and shrinks again up to 360° (the lecture itself shows this in chapter 3). p.46: unit quaternions, 4 components and 1 constraint; p.42: the attitude has three independent parameters: CONFIRMED. Half-angle circle (x = q4, y = e·q_v) and ‖q‖ = 1 correct | "...points along the axis, and grows with the angle, up to half a turn." (or "...its length is the sine of half the angle.") |
| 11 | "Let's compute it for our turn. Half the angle is sixty degrees" | OK-uncited | computed: sin 60° = 0.866 → 0.87, cos 60° = 0.50; q = (0.2474, 0.3712, 0.7423, 0.5000) → (0.25, 0.37, 0.74, 0.50), ‖q‖ = 1 | none |
| 12 | "Here is a trap. Some authors call the scalar q zero, and put it first" | CONFIRMED | p.38: some authors label the scalar part q0 and put it at the top; M&C scalar last (Eq. 2.81); "Care must be taken" to understand the conventions. Screen columns (0.50, 0.25, 0.37, 0.74) vs (0.25, 0.37, 0.74, 0.50) correct | none |
| 13 | "Time for a quick check. What is q when there is no turn at all?" | OK-uncited | question | none |
| 14 | "Zero, zero, zero, and one. Half of zero has sine zero" | CONFIRMED | p.39 Eq. (2.90) identity quaternion [0₃; 1]; Eq. (2.124) at φ = 0 (computed) | none |
| 15 | "The quaternion is the axis times the sine of half the angle" (key) | CONFIRMED | p.45 Eq. (2.124); screen formula = Eq. (2.124) | none |
| 16 | "Your software stores q. To turn a vector into body components" | OK-uncited | question; r_B = A_BN r_N as in L1 (p.40 Eq. 2.99) | none |
| 17 | "Start from the axis and angle formula of lesson one" | CONFIRMED | p.45: substitute the half-angle forms of sin ϑ and cos ϑ into Eq. (2.108) and define q (2.124) → Eq. (2.125). Screen f1 = Eq. (2.108) verbatim; f2 = first line of Eq. (2.125) (q_v for q_{1:3}); numerically equal to (2.108) and to the component form (computed) | none |
| 18 | "The result is quadratic in q. It has no sine and no cosine at all" | CONFIRMED | p.46: homogeneous quadratic function, "no trigonometric or other transcendental function"; four components and one constraint instead of nine and six; p.42: six scalar constraints | none |
| 19 | "Let's compute it for our example. This is A of q" | OK-uncited | computed: A(q) = [[−0.378, 0.926, −0.004], [−0.559, −0.224, 0.798], [0.739, 0.304, 0.602]] → screen values correct ("0.00", no "−0" by _bracketed); equals A(e,120°); A e = e. "Each row is one body axis written in N" = L1 fact, p.27 (rows of a DCM = basis vectors of one frame in the other). Names D4 without giving it | none (optional: cite p.27 for the row statement) |
| 20 | "You can also go back, from a matrix to q. The trace and the diagonal give all four squares" | CONFIRMED | p.48 Eq. (2.135): 1 + 2A_ii − trA = 4q_i², 1 + trA = 4q4²; "Numerical errors are minimized" by choosing the largest |q_i|. Bars 0.06, 0.14, 0.55, 0.25 recomputed by this route; q3² largest | none |
| 21 | "Time for a quick check. The turn grows to one hundred eighty degrees" | OK-uncited | question | none |
| 22 | "q four squared. Half the angle is ninety degrees" | OK-uncited | computed: squares at 180° = 0.08, 0.18, 0.73, 0.00 (36/49 = 0.735 → 0.73); cos 90° = 0, so a division by q4 fails (direct consequence; matches the lesson) | none |
| 23 | "A of q is quadratic in q, and it needs no trigonometry" (key) | CONFIRMED | pp.45–46 Eq. (2.125); p.48 Eq. (2.135) + largest |q_i| | none |
| 24 | "Turn the body one full circle, three hundred sixty degrees" | OK-uncited | question | none |
| 25 | "Watch closely. After one full turn, the frame is back" | WRONG (sentence 3 contradicts the screen) | p.47: q(e, ϑ+2π) = −q(e, ϑ), q(e, ϑ+4π) = q(e, ϑ); 720° but not 360° is the identity in quaternion space: CONFIRMED, and the circle point at half way is correct. But the animation starts at φ = 0: the live column goes from [0, 0, 0, 1] to [0.00, 0.00, 0.00, −1.00] (computed). Only q4 changes sign on screen; three numbers are zero both times, yet the narration says "All four numbers have changed their sign" while the label "q flipped sign" appears | Either start the turn at the example attitude (φ = 120° → 480° → 840°, so the screen shows (0.25, 0.37, 0.74, 0.50) → all four negated → back), or reword sentence 3: "q is now zero, zero, zero, minus one. It has changed its sign." |
| 26 | "Why is that allowed? A of q is quadratic" | CONFIRMED | p.47: A(q) is a homogeneous quadratic function, "so q and −q give the same attitude matrix"; 2:1 mapping. Screen A(−q) = A(q), "2 : 1"; −q diametrically opposite on the half-angle circle | none |
| 27 | "In plain words, every attitude has two quaternions, on opposite sides of the circle" | CONFIRMED | p.47: q and −q on opposite hemispheres of S³; the lecture's circle is its own half-angle sketch (stated as such earlier) | none |
| 28 | "You could keep only the half where q four is positive" | CONFIRMED | p.47–48: restricting to the hemisphere q4 ≥ 0 lets a smoothly varying quaternion "jump discontinuously" across the equator; the 2:1 mapping is "a minor annoyance that cannot be removed without introducing discontinuities". Animation: kept dot jumps when the half angle passes 90° | none (optional: "not negative" to match the screen "q4 ≥ 0") |
| 29 | "Time for a quick check. A file says q is zero, zero, zero, minus one" | OK-uncited | question | none |
| 30 | "No turn at all. It is minus the identity quaternion" | CONFIRMED | p.39 Eq. (2.90); p.47 (q, −q same attitude); A([0,0,0,−1]) = I (computed) | none |
| 31 | "q and minus q are the same attitude. Every attitude has exactly two quaternions" (key) | CONFIRMED | p.47: "q and −q give the same attitude matrix", "2:1 mapping" | none |
| 32 | "Your drone turns sixty degrees about n three, then fifty degrees about its new axis b one" | CONFIRMED | p.27 Eq. (2.47) D_HF = D_HG D_GF. A_CB = A([1,0,0], 50°) is about b1 written in B (computed chain correct) | none |
| 33 | "Can you chain quaternions the same way?" | OK-uncited | question | none |
| 34 | "Yes, with a quaternion product. This course uses the product of Markley and Crassidis" | CONFIRMED | p.37 Eq. (2.82a); p.47 Eq. (2.133) A(q̄⊗q) = A(q̄)A(q), "the order of quaternion multiplication is identical to the order of matrix multiplication". A(q_CB ⊗ q_BN) = A_CN (computed with own Eq. 2.82a) | none |
| 35 | "Here is the trap. Hamilton introduced quaternions in the nineteenth century" | CONFIRMED | p.37: Hamilton, 1844; p.38: Hamilton's product "corresponds to our product ⊙"; p.47: order reversed with ⊙. Screen A(q⊙p) = A(p)A(q): follows from Eq. (2.83) + (2.133), verified numerically | none (optional: label "Hamilton's product (M&C write ⊙)" → "Hamilton's product ↔ M&C's ⊙", since p.37 calls Hamilton's quaternions conceptually different and scalar-first) |
| 36 | "The two products differ in exactly one place" | CONFIRMED | p.37: the definitions "differ only in the sign of the cross product" (not said in the lecture: correct, lesson exercise); p.38: understand the conventions of any quaternion equation you take from a source. Screen "scalar first or last? which product?" = the two issues on p.38 | none |
| 37 | "One more tool. To undo a turn, flip the sign of the vector part" | CONFIRMED | p.39 Eqs. (2.91), (2.92), (2.95); p.46: a unit quaternion's inverse "is identical with its conjugate". q* = (−0.25, −0.37, −0.74, 0.50), q⊗q* = I_q, A(q*) = A(q)ᵀ (computed); mirrored point on the half-angle circle correct | none |
| 38 | "Time for a quick check. With Hamilton's product, where does the newest turn go?" | OK-uncited | question | none |
| 39 | "On the right, because the order is reversed" | CONFIRMED | p.37 Eq. (2.83) q̄⊗q = q⊙q̄; p.47. Final screen q_CN = q_BN ⊙ q_CB: A(q_BN ⊙ q_CB) = A_CN, the other order is not (computed with own Eq. 2.82b) | none |
| 40 | "With the book's product, quaternions chain like matrices" (key) | CONFIRMED | p.47 Eq. (2.133); p.38 | none |
| 41 | "Your spacecraft should hold a reference attitude, q ref" | OK-uncited | question | none |
| 42 | "The error quaternion is q, times the inverse of q ref" | CONFIRMED | p.289 Eq. (7.2) δq = q ⊗ q_c⁻¹; p.39 Eq. (2.95); p.47 Eq. (2.133) → A(δq) = A(q)A(q_ref)ᵀ (verified numerically); A(q) = A(δq)A(q_ref), so δq is the turn from the reference to the actual frame (cf. p.59 Eq. 2.179) | none |
| 43 | "Let's compute it. Here the body is twenty degrees off, about its third axis" | OK-uncited | computed: δq = (0, 0, 0.1736, 0.9848) → (0, 0, 0.17, 0.98); δq = q ⊗ q_ref⁻¹ recovered; body axis 3 unchanged | none |
| 44 | "For a small error, twice the vector part is the small rotation vector" | UNSUPPORTED (sentence 3 scope) | p.59 Eq. (2.184) δϑ = 2δq_{1:3}: CONFIRMED; 2 × 0.1736 = 0.347 rad = 19.9° → "0.35 rad ≈ 20°" (computed). But "The controllers in the book feed back this vector part" covers the whole book; the cited source is §7.2 (Eq. 7.7, and 7.12–7.14 on p.291), and the book also has controllers that do not (e.g. other chapter 7 laws) | "The book's regulation controllers feed back this vector part." |
| 45 | "Here is the trap. Your filter outputs minus q instead" | OK-uncited | question; −q same attitude (p.47) | none |
| 46 | "The error quaternion changes sign as well. Now q four is minus zero point nine eight" | OK-uncited | (−q)⊗q_ref⁻¹ = −δq (bilinear product, Eq. 2.82a; computed (0, 0, −0.17, −0.98)); 2 arccos(−0.9848) = 340.0° (computed). "Read naively" marks it as the wrong reading. Long red arc from reference 340° to actual: consistent | none |
| 47 | "A control law that ignores this sign does not always take the shortest path" | CONFIRMED | p.291: Eq. (7.7) "does not guarantee that the shortest path is provided" when the initial δq4 is negative; fix Eq. (7.12) with sign(δq4); p.313: "unwinding"; in the example of Ref. [30] (Fig. 7.14a) "the controller increases the attitude error before driving it to zero" | none (optional: p.313 adds that the signum fix is not robust to noise; one clause "The fix uses the sign of q four, with care near one hundred eighty degrees") |
| 48 | "For the angle, use the absolute value of q four" | CONFIRMED | derived: Eq. (2.124) q4 = cos(φ/2) (p.45) and q, −q same attitude (p.47); M&C do not print the formula, the lesson states it. 2 arccos 0.9848 = 20.0° (computed). Green 20° arc correct | none |
| 49 | "Time for a quick check. The error has q four equal to minus zero point nine nine five" | OK-uncited | question | none |
| 50 | "Small. The absolute value is zero point nine nine five" | OK-uncited | computed: 2 arccos 0.995 = 11.46° → "about eleven degrees", "≈ 11°" | none |
| 51 | "The error is q times the inverse of q ref" (key) | CONFIRMED | p.289 Eq. (7.2); p.47; screen δq = q⊗q_ref⁻¹, angle = 2 arccos|δq4| | none |
| 52 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 53 | "The quaternion is the axis times the sine of half the angle, with the cosine last" (recap, key) | CONFIRMED | repeats #15, #23, #31, #40, #51; pages as above. Thumbnails (half-angle point, "quadratic, no trig", "4 numbers, 1 rule", q/−q opposite, q_CN = q_CB⊗q_BN, 20° vs 340° arcs, 2 arccos|δq4|) correct | none |
| 54 | "Next, open the lesson notebook. Run the double cover plot" | OK-uncited | instruction; gnclab/viz.py double_cover() exists (0–720°, sign flip at 360°); D4, D5 and `gnclab check m01.L3` match the lesson | none |

## Counts (54 blocks)

- CONFIRMED: 28 (2, 4, 7, 9, 12, 14, 15, 17, 18, 20, 23, 26, 27, 28, 30, 31, 32, 34, 35, 36, 37, 39, 40, 42, 47, 48, 51, 53)
- WRONG: 1 (#25 "All four numbers have changed their sign" while the screen shows [0, 0, 0, ±1])
- UNSUPPORTED: 3 (#1 "first paper" / "first attitude Kalman filter"; #10 unqualified "grows with the angle"; #44 "The controllers in the book")
- OK-uncited: 22 (3, 5, 6, 8, 11, 13, 16, 19, 21, 22, 24, 29, 33, 38, 41, 43, 45, 46, 49, 50, 52, 54)

Total 28 + 1 + 3 + 22 = 54.

## On-screen formulas and numbers

All correct: q = [e sin(φ/2); cos(φ/2)] (Eq. 2.124); e = (2,3,6)/7, φ = 120°, sin = 0.87, cos = 0.50, q = (0.25, 0.37, 0.74, 0.50); scalar-first column (0.50, 0.25, 0.37, 0.74); identity [0,0,0,1]; Eq. (2.108) and first line of Eq. (2.125); A(q) = [[−0.38, 0.93, 0.00], [−0.56, −0.22, 0.80], [0.74, 0.30, 0.60]] = A(e,120°); squares 0.06/0.14/0.55/0.25 and at 180° 0.08/0.18/0.73/0.00; q(360°) = −q, q(720°) = q; A(−q) = A(q); A([0,0,0,−1]) = I; A_CN = A_CB A_BN; A(q⊗p) = A(q)A(p); A(q⊙p) = A(p)A(q); q_CN = q_BN ⊙ q_CB (Hamilton slot answer); q* = (−0.25, −0.37, −0.74, 0.50) = q⁻¹; δq = q⊗q_ref⁻¹, A(δq) = A(q)A(q_ref)ᵀ; δq = (0, 0, 0.17, 0.98); 2δq3 = 0.35 rad ≈ 20°; −δq = (0, 0, −0.17, −0.98); 340° and 20°; 2 arccos 0.995 ≈ 11°. No "−0" entries (fnum and _bracketed suppress them). Only issue: #25 narration vs the live column (above).

## Examiner rule (drills m01.quat-def, m01.quat-product, m01.quat-error; derivations D4, D5)

No spoiler found. Not shown or spoken: the multiplied-out A(q) or any element in symbols (D4; only the numeric example matrix and the first line of Eq. 2.125, which the lesson and the D4 prompt already show); the second-order form of δq4 (D5; only "2δq_v ≈ δθ", which the lesson states, and the numeric 0.995 → 11°); where ⊗ and ⊙ differ ("exactly one place", left as the lesson exercise); either product written out; the Eq. (2.135) vectors used by `dcm_to_quat` (only "trace and diagonal give the squares, use the largest", as in the lesson). The error-angle rule 2 arccos|δq4| and the Hamilton order reversal are stated at the level of the lesson's Read section. The worked examples (axis (2,3,6)/7, 120°; 60°/50° chain; 20° error) are not drill items.

## Claims table

Consistent in count with the lecture (32 rows = 32 cited blocks). Row 1 says "first known paper" but the lecture does not: fix the lecture (#1), not the row. Row 6 needs the "up to half a turn" qualifier with #10. Row 28 says "M&C's controllers"; narrow it to §7.2 regulation controllers with #44.

## Optional points

- #19: add the p.27 citation for "each row is one body axis, written in N".
- #28: say "not negative" so the narration matches the screen "q4 ≥ 0".
- #35: the label "Hamilton's product (M&C write ⊙)" reads as identity; M&C say "corresponds to".
- #47: p.313 notes that the signum fix is not robust to noise near 180°.
- #48/#50: arccos is the form the lesson warns about for tiny angles (it points to 2 atan2(|δq_v|, |δq4|)); the lecture's examples are not tiny, so no change is required.

## Change 2026-12-15 (source audit SRC-V01-04)

- Quick check "q = (0, 0, 0, −1): which attitude?" (about 05:16–05:32): the
  picture kept the previous attitude (body frame turned, circle point about
  160° from +q4) while the question was asked. Now the body frame B, the axis
  e and the circle point fade out with the question (N and the empty circle
  stay). The answer block sets φ = 360° and fades B and the point back in:
  B on N (A = I) and the point on −q4. New assert: quat(e, 360°) =
  (0, 0, 0, −1); A_q((0, 0, 0, −1)) = I was already asserted (M&C §2.7, p. 39,
  Eq. 2.90; §2.9.3, p. 47). Narration unchanged. Lead: check the frames at the
  question (no rotated frame) and at the answer (B fades in on N, not
  rotated, and the point at −q4).
