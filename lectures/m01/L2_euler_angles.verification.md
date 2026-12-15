# Verification v1: m01.L2 "Euler angles and gimbal lock"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m01/L2_euler_angles.py (51 `say` blocks incl. `key_after`; 31 cited, 20 uncited).
Claims table lectures/m01/L2_euler_angles.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 26, 27, 40, 45, 52, 54, 55, 56, 57, 58, 74, 75, 77, 140, 313; NASA TN D-8227 p. 5 (open/l2_ntrs19760016247, image p5-13.png).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad l2v/chk.py: own R1/R2/R3 typed from M&C Eq. 2.164, worked example, 1-2-3 quick check, atan2 values, pure-yaw rate, det M at 0/30/60/80/89/90°, rate curve, b1 at lock, M&C Eq. 3.43 cross-check).
Course names: yaw ψ (axis 3, first), pitch θ, roll φ (axis 1, last); M&C names (Eq. 2.161) swap φ and ψ. All evidence below is converted to course names.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson two. Apollo's guidance platform hung inside three gimbals" | UNSUPPORTED (last sentence) | TN D-8227 p.5 "Three-Gimbal-Platform Selection" (image): three-gimbal IMU; gimbal lock "can occur with a three-degree-of-freedom system"; the 1961–62 assessment was that normal maneuvers "would be such that gimbal lock could be avoided by properly instituted operational procedures"; "Direct means were available to warn of approaching difficulty". Platform/three gimbals/designers knew: CONFIRMED. But "They avoided it" states a flight outcome; the source states the design expectation only | Change sentence 3 to: "They planned to avoid it with operational procedures, and with a warning of approaching trouble." (and the claims table row 1 to match) |
| 2 | "Four gimbals would have avoided the problem" | CONFIRMED | TN p.5: four-degree-of-freedom system "can be made and operated so that all attitudes ... can be accommodated without the problem of gimbal lock"; three gimbals "had several advantages over a four-gimbal IMU in terms of system complexity, weight, power, reliability, and cost". Screen "4 gimbals / no lock", "simpler, lighter, cheaper" = subset of the list. "pitch near 90°: almost locked" labels the generic drawing (middle ring 82°) | none (optional: the intro caption "Apollo guidance platform" sits over a generic yaw-pitch-roll ring drawing; a caption such as "a three-gimbal platform (sketch)" avoids implying Apollo's ring order) |
| 3 | "This is where you are. Module one, lesson two" | OK-uncited | course map; m06 = "EKF, MEKF and UKF", MEKF = quaternion attitude filter (gnclab/content/m06.py) | none |
| 4 | "A quick look back at lesson one. r in B equals A B N" | CONFIRMED | p.40 Eq. (2.99) A_GF x_F = x_G; p.26 Eq. (2.45a): columns of D_FF' = e'_i in F, so rows of A_BN = b_i in N; p.27 Eqs. (2.46)–(2.47) D_HF = D_HG D_GF (images). Thumbnails r_B = A_BN r_N, row i = b_i in N, A_HF = A_HG A_GF match | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals; match lesson objectives (lessons/m01/L2_euler_angles.md) | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda has 5 chapters + Recap | none |
| 7 | "Picture a spacecraft that points at the Earth" | CONFIRMED | p.55: 3-2-1 "often used to describe the attitude of an Earth-pointing spacecraft"; p.52 Eq. (2.152): product of three rotations I -> H -> G -> F, e_θ represented in the intermediate frames (axis of the frame just reached) | none |
| 8 | "Watch the three two one sequence. First yaw, about axis three" | CONFIRMED | p.55: roll index 1, pitch 2, yaw 3; A_321 = A(e1,·)A(e2,θ)A(e3,·), first rotation about e3. Animation: getR = R1(φ)R2(θ)R3(ψ) with yaw, then pitch, then roll tracked in that order; frame drawn as rows = b_i in N | none |
| 9 | "Before I write the matrix, here is a question" | OK-uncited | question | none |
| 10 | "The yaw turn does, because it comes first" | CONFIRMED | p.55 Eq. (2.164) first line (image) A_321(φ_MC,θ,ψ_MC) = A(e1,ψ_MC)A(e2,θ)A(e3,φ_MC) = course R1(φ)R2(θ)R3(ψ); p.27 Eq. (2.47). Own R1, R2, R3 equal the printed factors of (2.164) (sign of s above the diagonal for R1, R3; below for R2). Screen A_BN = R1(φ)R2(θ)R3(ψ), "first turn on the right" | none |
| 11 | "In plain words, the first turn acts first on the vector" | CONFIRMED | p.27 Eq. (2.46) x_H = D_HG(D_GF x_F) (image). Screen r_B = R1 R2 R3 r_N | none |
| 12 | "Let's push a vector through, with yaw forty" | OK-uncited | computed: R3(40°)r_N = (0.9739, 0.2272, 0.9) -> 0.97, 0.23, 0.90; then R2(30°) -> (0.3934, 0.2272, 1.2664) -> 0.39, 0.23, 1.27; then R1(20°) -> (0.3934, 0.6466, 1.1123) -> 0.39, 0.65, 1.11 = A_BN r_N. Screen labels R_3(40°), R_2(30°), R_1(20°) in time order | none |
| 13 | "Here is a trap for when you open the book" | CONFIRMED | p.54 Eq. (2.161) A_ijk(φ,θ,ψ) = A(e_k,ψ)A(e_j,θ)A(e_i,φ); p.55: Eq. (2.161) "assigns the variables φ, θ, and ψ based on the order of rotations"; "A different convention is followed by many authors who denote roll by φ, pitch by θ, and yaw by ψ"; "the reader consulting any source should be careful". Screen table (yaw ψ↔φ, pitch θ↔θ, roll φ↔ψ) and grey A_321(φ,θ,ψ) = A(e1,ψ)A(e2,θ)A(e3,φ) verbatim | none |
| 14 | "Three, two, one is one of twelve valid sequences" | CONFIRMED | p.54: i≠j, j≠k gives six symmetric (1-2-1, 1-3-1, 2-3-2, 2-1-2, 3-1-3, 3-2-3) and six asymmetric (1-2-3, 1-3-2, 2-3-1, 2-1-3, 3-1-2, 3-2-1); chips identical. p.55: asymmetric sets "often called the Tait-Bryan angles" (screen label) | none |
| 15 | "Time for a quick check. Keep the same three angles" | OK-uncited | question | none |
| 16 | "No. That is the one two three sequence" | CONFIRMED | p.54 Eq. (2.161) with i-j-k = 1-2-3 is A(e3,·)A(e2,·)A(e1,·), first turn about axis 1 = code R3(ψ)R2(θ)R1(φ). Computed b1: 3-2-1 (0.663, 0.557, -0.500), 1-2-3 (0.663, 0.735, -0.140), distance 0.40 | none |
| 17 | "A B N is R one, times R two, times R three" (key) | CONFIRMED | p.55 Eq. (2.164) renamed | none |
| 18 | "Now go backwards. Someone hands you A B N" | OK-uncited | question; screen grid has empty cells | none |
| 19 | "Multiply the product out once, on paper" | CONFIRMED | p.55 Eq. (2.164) last line (image): first row and third column contain products of at most two factors; p.57 Eq. (2.171) θ = sin⁻¹(−[A]13), Eqs. (2.172a,b) atan2 of two elements each. Highlighted cells = row 1 + (2,3), (3,3), as in the lesson text. No element index, no matrix entry, no D2 element (row 2, col 1) shown | none |
| 20 | "Pitch is the principal value of the arc sine" | CONFIRMED | p.57 after (2.171): principal value of the inverse sine "restricting its range to abs(θ) ≤ π/2"; atan2 in (2.172) and p.56 definition give the full circle. Screen half arc -90°..+90° and full circle | none |
| 21 | "Here is a question. Why use atan2" | OK-uncited | question | none |
| 22 | "Let's compute it. Take a yaw of one hundred fifty degrees" | OK-uncited | computed: sin150° = 0.5, cos150° = -0.866 -> "0.50", "-0.87"; arctan(y/x) = -30.0°; screen "tan⁻¹(y/x) = -30°", "wrong half of the circle" | none |
| 23 | "atan2 looks at both signs" | CONFIRMED | p.56 after (2.167): "atan2(y, x) is the standard function giving the argument of the complex number x + iy". Computed atan2 = 150.0°; screen "atan2(y, x) = 150°" | none |
| 24 | "Time for a quick check. Now both numbers are negative" | OK-uncited | question; screen y = -0.50, x = -0.87 (computed) | none |
| 25 | "Minus one hundred fifty degrees, in the third quadrant" | OK-uncited | computed: atan2(-0.5, -0.866) = -150.0°, point in quadrant III; arctan(y/x) = +30.0°, diametrically opposite. Screen -150°, +30° | none |
| 26 | "Read the full-circle angles with atan2" (key) | CONFIRMED | p.56 atan2 definition; p.57 Eq. (2.172) | none |
| 27 | "Spacecraft gyros are almost always fixed to the body" | CONFIRMED | p.140 §4.7: gyros "almost exclusively used in strapdown mode, which means that the gyro is solidly attached to the spacecraft"; p.77: "strapdown gyro measurements give the components of the body rate in the spacecraft body frame" | none |
| 28 | "How fast do the three angles change?" | OK-uncited | question | none |
| 29 | "Each angle turns about its own axis" | CONFIRMED | p.74 Eq. (3.34) and text: total angular velocity "as the sum of the components ψ̇e_ψ, θ̇e_θ, φ̇e_φ" (M&C names). Picture: roll axis = row 1 of A_BN (b1), pitch axis = row 2 of R3(ψ) (axis 2 after yaw), yaw axis = n3; chain lengths are picture-only | none |
| 30 | "In B components, it reads like this" | CONFIRMED | p.74 Eq. (3.34) + text: e_θ and e_φ "must be rotated by the matrices A(e_ψ,ψ) and A(e_ψ,ψ)A(e_θ,θ)"; renamed = screen formula ω = [φ̇,0,0]ᵀ + R1(φ)[0,θ̇,0]ᵀ + R1(φ)R2(θ)[0,0,ψ̇]ᵀ. Numerically equal to p.75 Eq. (3.43) (renamed) for 3 random states | none |
| 31 | "So omega is a matrix M, times the three angle rates" | CONFIRMED | p.74 Eqs. (3.35), (3.38). Note: the course M equals M&C's A(e_ψ,ψ)·M (Eq. 3.35 keeps the last rotation outside M); same determinant. Screen ω = M[ψ̇, θ̇, φ̇]ᵀ, "the inverse of M: derivation D3"; inverse not shown | none (optional: claims table row 19 could note course M = A(e1,φ)·M_MC) |
| 32 | "Time for a quick check. Only yaw is turning" | OK-uncited | question | none |
| 33 | "Along n three. Let's compute it" | OK-uncited | computed: M(30°,20°)[1,0,0]ᵀ = (-0.5000, 0.2962, 0.8138) = third column of A_BN = n3 in B (p.26 Eq. 2.45b); screen [-0.50, 0.30, 0.81] °/s, "= n3 in B" | none |
| 34 | "The body rate is the sum of the three angle rates" (key) | CONFIRMED | p.74 Eq. (3.34) | none |
| 35 | "Before I tilt the pitch, here is a question" | OK-uncited | question | none |
| 36 | "Watch. The roll axis swings down" | CONFIRMED | p.56 bottom and p.58 top: gimbal lock caused by "collinearity of the physical rotation axis vectors of the first and third rotations"; p.57: Tait-Bryan lock at cos θ = 0. Computed: b1 z-component = -sin θ, -0.5 -> -1; b1 = (0, 0, -1) at 90° (on the n3 line, below the origin: "down") | none |
| 37 | "Now yaw and roll turn the body about the same line" | CONFIRMED | p.57 Eq. (2.173) and p.58: "Only the sum or difference φ ± ψ is determined"; p.56: "This is known as gimbal lock". "One degree of freedom is gone" = direct reading of (2.173) (matrix depends on one combination). Computed: A_321(40°,90°,20°) = A_321(70°,90°,50°). Spin demo turns yaw and roll separately, there and back (no combination shown) | none |
| 38 | "The rate map shows the same thing" | CONFIRMED | p.74 Eq. (3.37) det M = -sin(θ - θ0); p.75 3-2-1 has θ0 = -π/2, so det M = -cos θ. Computed det = -cos θ at 0/30/60/80/89°, 6e-17 at 90°. Screen abs(det M) = abs(cos θ), "θ = 90°: det M = 0", "M has no inverse" | none |
| 39 | "So what happens to the yaw rate near ninety degrees?" | OK-uncited | question | none |
| 40 | "Let's compute it. Keep a small, fixed body rate" | CONFIRMED | p.75 after (3.39): ψ̇ and φ̇ "become infinitely large as sin(θ - θ0) -> 0" unless ω is in a special direction; Eq. (3.44) sec θ. Computed with ω_B = (0.3, 0.4, 0.5) °/s, roll 20°: yaw rate 0.607 (0°), 1.2133 (60°), 3.4936 (80°), 34.76 (89°); ψ̇ cos θ = 0.6067 constant. Screen 1.2, 3.5, 35, curve max 34.8 inside y axis 0..40. Differs from the lesson's "Do it" values | none |
| 41 | "Time for a quick check. A strapdown spacecraft pitches through ninety" | OK-uncited | question | none |
| 42 | "No. Only the three numbers that describe the attitude break down" | CONFIRMED | p.75: "Gimbal lock is a real physical phenomenon for gimbaled platforms, where the Euler or Bryan-Tait angles are the actual physical angles of the gimbal mechanisms"; strapdown half follows from p.140/p.77 (strapdown gyros measure ω directly, finite) and the p.75 contrast; TN p.5: Apollo three-gimbal IMU | none |
| 43 | "The lock lives in the description" (key) | UNSUPPORTED (as worded) | The block before just said, and the screen still shows in red, "gimbaled platform: the lock is physical" with the locked ring drawing; p.75 calls it "a real physical phenomenon for gimbaled platforms". The unqualified key contradicts the screen at that moment. Second sentence ("yaw and roll share one axis") CONFIRMED (p.56–58) | Change key to: "For a strapdown spacecraft, the lock lives only in the description. At ninety degrees of pitch, yaw and roll share one axis." |
| 44 | "Could a smarter choice of three angles avoid the lock?" | OK-uncited | question | none |
| 45 | "No. Symmetric sequences lock too, just at other angles" | CONFIRMED | p.57 top: "Gimbal lock occurs for all the symmetric Euler angle sequences when sin θ = 0" (angles not named in the lecture: OK); p.45: "It is an unavoidable fact that the rotation group has no global three-component parameterization without singular points [22]". Screen "locks" under both rows, "any 3 numbers -> a singular point somewhere" | none |
| 46 | "That is why the book calls the quaternion the parameterization of choice" | CONFIRMED | p.313: "The quaternion is the parameterization of choice for both estimation and control because it avoids singularity issues". L3 = quaternions (lessons/m01/L3_quaternions.md) | none |
| 47 | "Euler angles stay useful, though" | CONFIRMED | p.55: 3-2-1 for Earth-pointing; roll about the axis "closest to the vehicle's usual direction of motion", yaw about the axis "usually closest to the direction of local gravity"; p.56: Tait-Bryan "useful small-angle approximations". "along the motion" / "toward the Earth" simplify "closest to" | none (optional: "roughly along the motion", "roughly toward the Earth") |
| 48 | "Any three numbers lock somewhere" (key) | CONFIRMED | p.45 (no global three-component parameterization without singular points); p.313. "lock" stands for "singular point" | none (optional: "Any three numbers have a singular point somewhere") |
| 49 | "Here are the five ideas again" | OK-uncited | transition | none |
| 50 | "A B N is R one, times R two, times R three" (recap) | CONFIRMED | repeats #17, #26, #34, #36/#37, #45; pages as above. Thumbnails A_BN = R1R2R3, atan2 arc at 150°, ω = sum of 3 rates, θ = 90°: lock (b1 on the dashed n3 line, computed), "3 numbers: lock / 4 numbers: none" correct | none |
| 51 | "Next, open the lesson notebook" | OK-uncited | instruction; gnclab/viz.py euler_explorer() and gimbal_lock_rates() exist; `gnclab check m01.L2` matches the lesson | none |

## Counts (51 blocks)

- CONFIRMED: 29 (2, 4, 7, 8, 10, 11, 13, 14, 16, 17, 19, 20, 23, 26, 27, 29, 30, 31, 34, 36, 37, 38, 40, 42, 45, 46, 47, 48, 50)
- WRONG: 0
- UNSUPPORTED: 2 (#1 "They avoided it", #43 unqualified "The lock lives in the description")
- OK-uncited: 20 (3, 5, 6, 9, 12, 15, 18, 21, 22, 24, 25, 28, 32, 33, 35, 39, 41, 44, 49, 51)

## On-screen formulas and numbers

All correct: A_BN = R1(φ)R2(θ)R3(ψ); r_B = R1 R2 R3 r_N; M&C A_321(φ,θ,ψ) = A(e1,ψ)A(e2,θ)A(e3,φ) (verbatim p.55); name table; 12 sequence chips (p.54); worked-example vectors (0.60, 0.80, 0.90) -> (0.97, 0.23, 0.90) -> (0.39, 0.23, 1.27) -> (0.39, 0.65, 1.11); ±90° pitch range; y = ±0.50, x = -0.87, tan⁻¹ = -30°/+30°, atan2 = 150°/-150°; rate sum formula (p.74 Eq. 3.34 renamed, = Eq. 3.43); ω = M[ψ̇, θ̇, φ̇]ᵀ; R1(20°)R2(30°)[0,0,1]ᵀ = [-0.50, 0.30, 0.81]ᵀ °/s = n3 in B; abs(det M) = abs(cos θ); det M = 0 at 90°; ω_B = (0.3, 0.4, 0.5) °/s; 1.2, 3.5, 35 °/s. No "-0" entries possible (fnum/r2 add 0.0).

## Examiner rule (drills m01.euler321, m01.gimbal-lock; derivations D2, D3)

No spoiler found. Not shown or spoken: the multiplied-out 3-2-1 matrix (D2, incl. the row 2, column 1 element), the inverse rate map or ψ̇ formula (D3), which element gives pitch or which pair gives yaw/roll (euler321 drills), the lock angles of symmetric sequences (gimbal-lock drill: "at other angles"), the yaw/roll combination that leaves the frame unchanged at 90° (notebook question). Residual hints stay at the level of the lesson text: the highlighted first row + third column (#19), "grows like one over the cosine of pitch" (#40) and abs(det M) = abs(cos θ) (#38), "sum or difference" (#37). The rate example (ω_B, roll 20°) differs from the lesson's "Do it" values.

Outside this lecture (for information only): the `euler_explorer()` panel text already states the answer to the lesson's "See it" question.

## Claims table

Consistent with the lecture (31 rows = 31 cited blocks). Row 1 repeats the "avoided it" overreach (fix with #1). Row 26 should carry the strapdown qualifier (fix with #43). Optional: row 19 note that the course M = A(e1,φ)·M_MC.

## Change 2026-12-15 (source audit SRC-V01-05)

- Chapter 4 rate plot: the spoken yaw rates (1.2, 3.5, about 35 °/s) depend
  on the roll angle, which was neither shown nor said. The data line now has a
  second row "roll φ = 20°" (value taken from `PH`, asserted 20°), and the
  narration says "hold the roll at twenty degrees". Numbers unchanged and still
  asserted. Recomputed: with roll 20° the numerator of the yaw rate is
  sin 20°·0.4 + cos 20°·0.5 = 0.607 °/s, so 1.21 / 3.50 / 34.8 °/s at pitch
  60° / 80° / 89° (M&C §3.2.5, pp. 74–75, Eqs. 3.36–3.37); with roll 0° they
  would be 1.00 / 2.88 / 28.6 °/s. Lead: check the frame at about 06:31–06:50
  (two-line data label above the curve, no overlap with the 60° mark).
