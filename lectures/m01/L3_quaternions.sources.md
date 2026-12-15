# m01.L3 — Quaternions: claims table

Lecture source: `lectures/m01/L3_quaternions.py` (five ideas, each ending in a
quick check or a prediction pause; recap as a picture montage; layout, helpers
and colours from the approved L1 and L2 lectures).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. Pages are printed page numbers.
"Page image" means that I read the passage or equation from a rendered image of
the page, not from the text layer. Page images read in this session: M&C pp. 2,
37, 38, 39, 40, 42, 45, 46, 47, 48, 59, 289, 290, 291. Text layer read: M&C
pp. 2–3, 10–11, 37–40, 45–48, 58–59, 289–291, 313, 318–321.

**Quaternion convention (stated in the lecture and checked on the pages).**
The course follows the lesson and M&C exactly:

- scalar **last**: q = [q_v; q4] (M&C write q_{1:3} for q_v, Eq. 2.81, p. 37);
- q(e, φ) = [e sin(φ/2); cos(φ/2)] (M&C Eq. 2.124, p. 45; M&C write ϑ for the
  lesson's φ);
- passive attitude matrix A(q) = (q4² − ‖q_v‖²) I − 2 q4 [q_v×] + 2 q_v q_vᵀ
  (M&C Eq. 2.125, first line, p. 45), equal to the axis–angle matrix of Eq. 2.108
  (p. 42) — checked numerically in the scene code;
- product ⊗ of M&C (Eq. 2.82a, p. 37) with A(q ⊗ p) = A(q) A(p) (Eq. 2.133,
  p. 47), so quaternions chain in the same order as attitude matrices;
- Hamilton's product corresponds to M&C's ⊙ (Eq. 2.82b; p. 38), and
  q ⊗ p = p ⊙ q (Eq. 2.83), so with Hamilton's product the order is reversed
  (p. 47). The lecture writes Hamilton's product with M&C's symbol ⊙; the
  lesson writes ⊗_H for the same product.

In the scene code, scipy (`Rotation`, scalar-last, active) is used only as an
independent check: A_M&C(q) = R_scipy(q)ᵀ, and scipy's composition is
Hamilton's product, which reproduces A_CB A_BN only in the reversed order
(asserted).

**Examiner rule.** The lecture does not show the multiplied-out A(q) or any of
its elements in symbols (derivation D4), the second-order Taylor form of δq4
(derivation D5), either quaternion product written out, or which place the two
products differ in (the lesson's "find it yourself" exercise; the lecture only
says "they differ in exactly one place", as the lesson does), or the
DCM-to-quaternion formulas of Eq. (2.135) (graded function `dcm_to_quat`). It
names D4 and D5 and the exercise instead. The worked numbers (axis (2, 3, 6)/7,
120°; 20° error) are fixed examples, not drill items. The error-angle formula
2 arccos|δq4| and the small-angle relation δϑ ≈ 2 δq_v are stated in the
lesson's Read section and are used at that level.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | The first known paper with a Kalman filter for attitude estimation (Farrell, 1970) used Euler angles; implementations with the quaternion had gained prominence by the mid-1970s; Shuster developed QUEST (QUaternion ESTimator) for the Magsat mission, launched in late 1979. | M&C Ch. 1, pp. 2–3 | text + page image (p. 2) |
| 2 | QUEST was the first algorithm (for Wahba's problem, "of its kind") suited to onboard computer processors and is still the most widely employed. | M&C Ch. 1, p. 2 | text + page image |
| 3 | Recap of L2: 3-2-1 turns about the moving axes, A_BN = R1 R2 R3; at 90° pitch yaw and roll share one axis; no three-component set is free of singular points. | M&C §2.9.6, pp. 55, 57–58, Eq. (2.164); §2.9.2, p. 45 | as in L2 sources; p. 45 page image re-read here |
| 4 | Any attitude is a single rotation by an angle about a fixed axis e (Euler's theorem); axis–angle attitude matrix. | M&C §2.8, p. 40; §2.9.1, p. 42, Eq. (2.108) | page images |
| 5 | q = [e sin(φ/2); cos(φ/2)]: first three components = axis times sine of half the angle; fourth = cosine of half the angle; scalar part q4, stored last. | M&C §2.9.3, p. 45, Eq. (2.124); §2.7, p. 37, Eq. (2.81) | page images |
| 6 | Plain words: vector part along the axis, growing with the angle up to half a turn; the four numbers have unit norm; four numbers with one constraint, while the attitude has three independent parameters. | M&C §2.9.3, p. 46 (unit quaternions; four components, one norm constraint); §2.9.1, p. 42 (three independent parameters) | page images |
| 7 | Trap: some authors label the scalar q0 and put it at the top; M&C (and the course) put it last as q4; check the convention. | M&C §2.7, p. 38 | page image |
| 8 | No rotation gives the identity quaternion [0, 0, 0, 1]ᵀ. | M&C §2.7, p. 39, Eq. (2.90); value from Eq. (2.124) at φ = 0 (computed) | page image; numeric |
| 9 | Key: q is the axis times the sine of half the angle, with the cosine of half the angle last. | M&C §2.9.3, p. 45, Eq. (2.124) | page image |
| 10 | A(q) follows from the axis–angle formula by substituting half-angle identities. | M&C §2.9.1, p. 42, Eq. (2.108); §2.9.3, p. 45, Eq. (2.125) and the sentence before Eq. (2.124) | page images; numeric (asserted equal) |
| 11 | A(q) is (homogeneous) quadratic in q with no trigonometric functions; four components with one constraint instead of nine with six. | M&C §2.9.3, p. 46; §2.9.1, p. 42 (six constraints) | page images |
| 12 | From a matrix back to q: the trace and the diagonal give all four 4q_i²; choose the vector with the largest |q_i| to minimise numerical errors. | M&C §2.9.3, p. 48, Eq. (2.135) and the text after it | page image |
| 13 | Key: A(q) is quadratic with no trigonometry; to go back use the largest of the four squares. | M&C §2.9.3, pp. 45–48, Eqs. (2.125), (2.135) | page images |
| 14 | A rotation by 360° maps q to −q; only 720° gives q again; the frame is back after 360°. | M&C §2.9.3, p. 47 (text after Eq. 2.134) | page image; numeric |
| 15 | A(q) is quadratic, so q and −q give the same attitude matrix (2:1 mapping). | M&C §2.9.3, p. 47 | page image; numeric |
| 16 | Plain words: every attitude has two quaternions, on opposite sides (M&C: opposite hemispheres of S³). | M&C §2.9.3, p. 47 | page image |
| 17 | Restricting to q4 ≥ 0 makes a smoothly varying quaternion jump; the 2:1 mapping cannot be removed without discontinuities; M&C call it a minor annoyance. | M&C §2.9.3, pp. 47–48 | page images |
| 18 | Quick check: q = [0, 0, 0, −1] is no rotation (minus the identity quaternion), A(q) = I. During the question the body frame, the axis e and the circle point are hidden (only N and the empty circle stay); the answer shows them at φ = 360°, i.e. q = (0, 0, 0, −1) (since 2026-12-15, SRC-V01-04). | M&C §2.7, p. 39, Eq. (2.90); §2.9.3, p. 47 | page images; numeric (asserted) |
| 19 | Key: q and −q are the same attitude; every attitude has exactly two quaternions. | M&C §2.9.3, p. 47 | page image |
| 20 | Lesson 1 chain: A_CN = A_CB A_BN. | M&C §2.4, p. 27, Eq. (2.47) | as in L1/L2 sources |
| 21 | The course uses M&C's product ⊗; with it A(q ⊗ p) = A(q) A(p), the same order as matrix multiplication. | M&C §2.7, p. 37, Eq. (2.82a); §2.9.3, p. 47, Eq. (2.133) and text after it | page images |
| 22 | Hamilton introduced quaternions in 1844; his product corresponds to M&C's ⊙; with it the order of multiplication is reversed. | M&C §2.7, pp. 37–38, Eqs. (2.82b), (2.83); §2.9.3, p. 47 | page images |
| 23 | The two products differ in exactly one place (which: not said; lesson exercise); understand the conventions of any quaternion equation you reuse. | M&C §2.7, pp. 37–38 | page images |
| 24 | The conjugate flips the sign of the vector part; for a unit quaternion it is the inverse. | M&C §2.7, p. 39, Eqs. (2.91), (2.95); §2.9.3, p. 46 | page images; numeric |
| 25 | Quick check: with Hamilton's product the newest turn goes on the right (order reversed). | M&C §2.7, p. 37, Eq. (2.83); §2.9.3, p. 47 | page images; numeric (scipy composition asserted) |
| 26 | Key: with the course product quaternions chain like matrices; check which product a source uses. | M&C §2.9.3, p. 47, Eq. (2.133); §2.7, p. 38 | page images |
| 27 | Error quaternion δq = q ⊗ q_ref⁻¹ (M&C: q ⊗ q_c⁻¹), so A(δq) = A(q) A(q_ref)ᵀ, the rotation from the reference frame to the body frame. | M&C §7.2, p. 289, Eq. (7.2); §2.7, p. 39, Eq. (2.95); §2.9.3, p. 47, Eq. (2.133) | page images; numeric (asserted) |
| 28 | For small errors, twice the vector part is the small rotation vector; M&C's regulation controllers (§7.2) feed back δq_{1:3}. | M&C §2.10, p. 59, Eq. (2.184); §7.2, p. 290, Eq. (7.7) | page images |
| 29 | A control law that ignores the sign of δq4 does not guarantee the shortest path (issue when δq4 < 0); in M&C's example the error first increases before going to zero; "unwinding"; the fix uses sign(δq4). | M&C §7.2, p. 291, Eqs. (7.7), (7.12); §7.6, p. 313 | page image (p. 291); text (p. 313) |
| 30 | Error angle with the absolute value: 2 arccos|δq4| gives the same angle for q and −q. | M&C §2.9.3, p. 45, Eq. (2.124) (q4 = cos(φ/2)); p. 47 (q, −q same attitude); lesson L3 "Attitude error" | page images; numeric |
| 31 | Key: δq = q ⊗ q_ref⁻¹; for the angle use |δq4|. | M&C §7.2, p. 289, Eq. (7.2); §2.9.3, p. 47 | page images |
| 32 | Recap (key): the five takeaways above. | M&C §2.9.3, pp. 45–47, Eqs. (2.124), (2.125), (2.133); §7.2, p. 289 | as rows 9, 13, 19, 26, 31 |

## Computed on screen (no citation needed)

- Example turn (chapter 1): e = (2, 3, 6)/7, φ = 120°; sin 60° = 0.87, cos 60° = 0.50;
  q = (0.25, 0.37, 0.74, 0.50), ‖q‖ = 1 (asserted). Scalar-first layout of the same q.
- Identity quaternion from φ = 0 (asserted).
- A(q) for the example = [[−0.38, 0.93, 0.00], [−0.56, −0.22, 0.80], [0.74, 0.30, 0.60]] = A(e, 120°) (asserted;
  also against scipy).
- Squares q_i² = (0.06, 0.14, 0.55, 0.25), largest q3²; at 180°: (0.08, 0.18, 0.73, 0.00) (asserted; squares also
  recovered from A by scipy).
- Spin 0 → 360° → 720° about e: q(φ + 360°) = −q(φ), q(φ + 720°) = q(φ), same A (asserted).
- q = (0, 0, 0, −1) gives A = I (asserted).
- Chain example: B = 60° about n3, C = 50° about the new b1; A_CN = A_CB A_BN; scipy (Hamilton) composition
  reproduces A_CN only as q_BN ⊙ q_CB; the other order differs (asserted).
- Conjugate of the example: (−0.25, −0.37, −0.74, 0.50); A(q*) A(q) = I (asserted).
- Error example: q_ref = example q, δq = 20° about axis 3 = (0, 0, 0.17, 0.98); A(δq) = A(q) A(q_ref)ᵀ;
  2 δq3 = 0.35 rad ≈ 20°; −δq: 2 arccos(−0.98…) = 340°; 2 arccos|…| = 20°; quick check 2 arccos(0.995) ≈ 11°
  (all asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| L2 recap: `A_BN = R1R2R3`, `θ = 90°: lock`, "3 numbers: a singular point somewhere" | M&C p. 55, Eq. (2.164); pp. 57–58; p. 45 |
| `q = [e sin(φ/2); cos(φ/2)]`, labels `q_v`, `q_4` | M&C p. 45, Eq. (2.124); p. 37, Eq. (2.81) (q_v = M&C q_{1:3}, φ = M&C ϑ) |
| half-angle circle, axes `q_4` and `e·q_v` | drawing of Eq. (2.124) (cos(φ/2), sin(φ/2)) |
| `‖q‖ = 1` | M&C p. 46 (unit quaternions, Eq. 2.124) |
| `A(e, φ) = cos φ I − sin φ [e×] + (1 − cos φ) e eᵀ` | M&C p. 42, Eq. (2.108) |
| `A(q) = (q4² − ‖q_v‖²) I − 2q4[q_v×] + 2 q_v q_vᵀ` | M&C p. 45, Eq. (2.125), first line |
| `A_BN: 9 numbers, 6 constraints`, `q: 4 numbers, 1 constraint` | M&C p. 46 (and p. 42) |
| numeric A(q), `= A(e, 120°)` | computed (asserted) |
| bar chart `q_i²`, "from the trace and the diagonal of A", "use the largest", `÷ q4 fails` at 180° | M&C p. 48, Eq. (2.135); values computed |
| `A(−q) = A(q)`, `2 : 1`, "keep only q4 ≥ 0", "q jumps" | M&C p. 47–48 |
| `A(q) = I` for q = (0,0,0,−1) | computed; M&C p. 39, Eq. (2.90) |
| `A_CN = A_CB A_BN` | M&C p. 27, Eq. (2.47) |
| `q_CN = q_CB ⊗ q_BN`, `A(q ⊗ p) = A(q) A(p)` | M&C p. 47, Eq. (2.133) |
| `A(q ⊙ p) = A(p) A(q)` (Hamilton, M&C's ⊙) | M&C p. 37, Eq. (2.83) with Eq. (2.133); p. 38 (Hamilton ↔ ⊙); p. 47 (order reversed) |
| `Hamilton: q_CN = q_BN ⊙ q_CB` | from the line above; numeric (scipy, asserted) |
| `q* = q⁻¹`, columns q → q* | M&C p. 39, Eqs. (2.91), (2.95); p. 46 |
| `δq = q ⊗ q_ref⁻¹`, `A(δq) = A(q) A(q_ref)ᵀ` | M&C p. 289, Eq. (7.2) (q_c → q_ref); p. 39, Eq. (2.95); p. 47, Eq. (2.133) |
| `2 δq_v ≈ δθ` | M&C p. 59, Eq. (2.184) (M&C write δϑ) |
| `2 δq3 = 0.35 rad ≈ 20°`, `2 arccos(δq4) = 340°`, `2 arccos|δq4| = 20°`, `2 arccos(0.995) ≈ 11°` | computed (asserted); angle from Eq. (2.124) |

## Lesson text versus book

Checked `lessons/m01/L3_quaternions.md` against the pages above. The symbols and
conventions agree: scalar last, q = [e sin(φ/2); cos(φ/2)] (Eq. 2.124), A(q) of
Eq. (2.125), A(q ⊗ p) = A(q) A(p) (Eq. 2.133), the Hamilton product equal to
M&C's ⊙ (Eq. 2.82b, p. 38), the order reversal (Eq. 2.83, p. 47), conjugate and
inverse (Eqs. 2.91, 2.95), δq = q ⊗ q_ref⁻¹ (Eq. 7.2), δϑ = 2 δq_{1:3}
(Eq. 2.184), shortest path and unwinding (pp. 291, 313), Eq. (2.135) with the
largest |q_i| (p. 48). Two small remarks, no disagreement:

- The lesson says "the trace gives 4q4² − 1"; M&C Eq. (2.135) gives
  1 + tr A = 4q4², the same statement.
- The lesson says the error is between "an estimate (or actual) q and a reference
  q_ref"; M&C Eq. (7.2) uses the actual and the commanded quaternion, and
  Eq. (2.179) writes the estimation error as A_BB̂ = A_BR A_B̂Rᵀ (true times
  estimate transposed). The lecture uses the control reading of Eq. (7.2) only.

## Left out (no source read, or a spoiler)

- Solà (2017) on Hamilton versus JPL conventions and the libraries that use them
  (Eigen, ROS, Ceres): not read in this session, so not in the lecture.
- Quaternion kinematics q̇ = ½ Ω(ω) q: lesson 4.
- The written-out products (Eqs. 2.82a, b) and the place where they differ: lesson exercise.
- The multiplied-out A(q) (Eq. 2.125, second line): derivation D4.
- Any small-angle form of δq4: derivation D5. The lecture shows only δϑ ≈ 2 δq_v (Eq. 2.184).
- Eq. (2.135) in detail: graded `dcm_to_quat`.
- Rodrigues/Euler history of the four parameters (p. 46): not needed.

## Narration changes for the voice (Phonon, Preston)

- "QUEST" is written "Quest" in the narration (the framework spells
  all-capital words letter by letter); the screen shows "QUEST".
- Quaternion symbols with subscripts (q_CN, q_CB) are not spoken: the framework
  would read "q C N" as an attitude matrix. The narration says "the newest
  turn", "the oldest turn" instead.
- "axes" avoided (one body axis per row).

Changes after the renders (Whisper or the signal checks found no clean take):

- Years "nineteen seventy", "nineteen seventy nine", "eighteen forty four"
  (Whisper writes digits, so the check could not match them): the narration now
  says "A few years later", "launched at the end of that decade" and "in the
  nineteenth century" (M&C pp. 2, 37: 1970, mid-1970s, late 1979, 1844). The
  years stay on screen.
- "course" (heard "coarse"): "the course product" → "the book's product"
  (the course uses M&C's product); goal 2 → "tell the two product conventions apart".
- "Is q back too?" (heard "cue") → "Is the quaternion back as well?";
  "But q has gone half way round" → "But the point has moved only half of the way
  around its circle"; "flipped sign" → "changed their sign".
- "Lesson one chained the matrices" (voice dropped "-ed") → "In lesson one, you
  multiplied the matrices".
- "flips sign too" (heard "sine two") → "changes sign as well".
- Hiccups: the error-angle sentence was split ("… gives twenty degrees. That
  holds for q, and for minus q.").
- "Can quaternions chain the same way?" (voice said "korternians") →
  "Can you chain quaternions the same way?".
- Goals reworded to "First… Second… Third…"; chapter 2 key now opens "A of q
  is quadratic in q, and it needs no trigonometry".

### Changes after the independent claim check (2026-12-08)

- Intro: "The first paper" became "The first known paper"; the 1970 label says "first known attitude Kalman filter paper" (M&C p. 2: "first known paper").
- Vector part "grows with the angle" now adds "up to half a turn" (it shrinks again beyond 180°).
- Full-turn passage: "All four numbers have changed their sign" was wrong for q = [0,0,0,1] (only q4 changes). Now: "The quaternion now has the opposite sign."
- Hemisphere: "q four is positive" became "not negative", matching the label q4 ≥ 0.
- Hamilton label: "(M&C write ⊙)" became "↔ M&C's ⊙" (M&C's ⊙ corresponds to Hamilton's product).
- Error feedback: "The controllers in the book" became "The book's regulation controllers" (source: §7.2 only).
- Error dial: the "reference" label moved off the dot.
