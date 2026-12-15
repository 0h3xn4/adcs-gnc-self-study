# m01.L2 — Euler angles and gimbal lock: claims table

Lecture source: `lectures/m01/L2_euler_angles.py` (five ideas, each ending in a
quick check or a prediction pause; recap as a picture montage; layout, helpers
and colours from the approved L1 lecture).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. **TN D-8227** = M. D. Holley,
W. L. Swingle, S. L. Bachman, C. J. LeBlanc, H. T. Howard, H. M. Biggs,
*Apollo Experience Report – Guidance and Control Systems: Primary Guidance,
Navigation, and Control System Development*, NASA TN D-8227, May 1976
(NTRS 19760016247, open). Pages are printed page numbers. "Page image" means
that I read the passage or equation from a rendered image of the page, not
from the text layer. Page images read in this session: M&C pp. 26, 27, 40,
45, 54, 55, 56, 57, 74, 75, 313; TN D-8227 p. 5. Text layer read: M&C
pp. 52–58, 73–76, 77, 140.

**Angle names.** The course writes the 3-2-1 sequence as yaw ψ (axis 3,
first), pitch θ (axis 2), roll φ (axis 1, last): A_BN = R1(φ) R2(θ) R3(ψ).
M&C name the angles by their order in the sequence (Eq. 2.161), so M&C's
A321(φ, θ, ψ) = A(e1, ψ) A(e2, θ) A(e3, φ) has M&C φ = our yaw and M&C ψ = our
roll. M&C p. 55 names our convention as the one "followed by many authors".
Every citation below is converted to the course names.

**Examiner rule.** The lecture does not show the multiplied-out matrix
(derivation D2), the inverse rate map or any element of it (derivation D3),
or which element gives which angle (drills `m01.euler321`). It names D2 and
D3 and stays at the level of the lesson text ("first row and third column are
simple", "arc sine of one element", "atan2 of two elements"). The rate example
uses a different body rate and roll angle than the lesson's "Do it" exercise.
The gimbal-lock spin demo turns yaw and roll there-and-back, so it does not
show which combination leaves the frame unchanged (the notebook question).
The angles where symmetric sequences lock (drill `m01.gimbal-lock`) are not
named ("at other angles").

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | Apollo's guidance platform (IMU) had three gimbals; a three-degree-of-freedom gimbal system can run into gimbal lock; the 1961–62 design planned to avoid it with operational procedures, with direct means to warn of approaching difficulty. | TN D-8227, p. 5 ("Three-Gimbal-Platform Selection") | text + page image |
| 2 | A four-gimbal platform can accommodate all attitudes without gimbal lock; three gimbals were chosen for advantages in complexity, weight, power, reliability and cost ("simpler, lighter, cheaper"). | TN D-8227, p. 5 | text + page image |
| 3 | Recap of L1: r_B = A_BN r_N; the rows of A_BN are the body axes in N; chains read right to left (newest turn on the left). | M&C §2.8, p. 40, Eq. (2.99); §2.4, pp. 26–27, Eqs. (2.45), (2.47) | page images |
| 4 | Euler angles: three successive rotations, from the initial frame to a first intermediate frame, then a second, then the final frame; each turn is about an axis of the frame just reached. 3-2-1 is often used for Earth-pointing spacecraft. | M&C §2.9.6, p. 52, Eq. (2.152); p. 55 | text + page image (p. 55) |
| 5 | 3-2-1: yaw ψ about axis 3, pitch θ about the new axis 2, roll φ about the newest axis 1 (roll index 1, pitch 2, yaw 3; roll φ, pitch θ, yaw ψ). | M&C §2.9.6, p. 55 | page image |
| 6 | A_BN = R1(φ) R2(θ) R3(ψ): yaw, the first turn, stands on the right; chain rule from L1. | M&C §2.9.6, p. 55, Eq. (2.164) (first line, renamed); §2.4, p. 27, Eq. (2.47) | page image |
| 7 | Plain words: the first turn acts first on the vector, so it stands next to it, on the right. | M&C §2.4, p. 27, Eq. (2.47) (x_H = D_HG(D_GF x_F), Eq. 2.46) | page image |
| 8 | Notation trap: M&C name the angles by their order in the sequence, so M&C φ = our yaw, M&C ψ = our roll; check each source's convention. | M&C §2.9.6, p. 55, Eqs. (2.161), (2.164) and the paragraph on roll, pitch, yaw | page image |
| 9 | Twelve valid sequences: six with all three axes different (asymmetric; on screen labelled Tait-Bryan), six with first axis = last axis (symmetric, e.g. 3-1-3). | M&C §2.9.6, p. 54 (list of 12), p. 55 (Tait-Bryan) | page images |
| 10 | Quick check: roll first, yaw last is the 1-2-3 sequence, a different sequence; the computed attitude differs (b1 elsewhere). | M&C §2.9.6, p. 54 (list of sequences); attitude computed | page image; numeric |
| 11 | Key: A_BN = R1 R2 R3, first turn on the right. | M&C §2.9.6, p. 55, Eq. (2.164) | page image |
| 12 | Multiplying out gives a matrix whose first row and third column are simple; pitch comes from one element with an arc sine, yaw and roll each from two elements with atan2. (Elements not named: drills / D2.) | M&C §2.9.6, p. 55, Eq. (2.164); p. 57, Eqs. (2.171)–(2.172) | page images |
| 13 | Pitch as the principal value of the inverse sine stays in [−90°, +90°]; yaw and roll (from atan2) cover the full circle. | M&C §2.9.6, p. 57 (text after Eq. 2.171; Eq. 2.172) | page image |
| 14 | atan2(y, x) gives the argument of x + iy ("the angle of the point x, y"), so it uses both signs; yaw 150° is returned as 150°. | M&C §2.9.6, p. 56 (text after Eq. 2.167) | page image; numbers computed |
| 15 | Key: read the full-circle angles (yaw, roll) with atan2, because it keeps the quadrant. | M&C §2.9.6, pp. 56–57, Eq. (2.172) | page images |
| 16 | Spacecraft gyros are almost always used strapdown (fixed to the body); strapdown gyros give the body rate in body-frame components. | M&C §4.7, p. 140; §3.2.6, p. 77 | text |
| 17 | The body rate is the sum of the three angle rates, each along its own axis (roll about b1, pitch about the second axis after yaw, yaw about n3). | M&C §3.2.5, p. 74, Eq. (3.34) and text below it | page image |
| 18 | In B components each rate is rotated into B by the turns that come after it: roll none, pitch R1, yaw R1 R2 (formula on screen). | M&C §3.2.5, p. 74, Eq. (3.34); p. 75, Eq. (3.43) (renamed) | page images; formula also checked numerically against scipy |
| 19 | ω = M [ψ̇, θ̇, φ̇]ᵀ; propagating the angles needs the inverse of M (derivation D3, not shown). | M&C §3.2.5, p. 74, Eqs. (3.35), (3.38) | page image |
| 20 | Key: the body rate is the sum of the three angle rates, each along its own axis. | M&C §3.2.5, p. 74, Eq. (3.34) | page image |
| 21 | As pitch goes to 90°, the roll axis swings onto the line of the yaw axis; the physical axes of the first and third rotations become collinear. | M&C §2.9.6, pp. 57–58 (text after Eq. 2.173); picture computed | page image; numeric (b1 = −n3 at θ = 90°, asserted) |
| 22 | At lock only the sum or the difference of yaw and roll is determined; one degree of freedom is lost from the description; this is gimbal lock. | M&C §2.9.6, pp. 57–58, Eq. (2.173) and p. 58 text | page image |
| 23 | |det M| = |cos θ|; zero at 90°, so M has no inverse. | M&C §3.2.5, p. 74, Eqs. (3.36)–(3.37) with θ0 = −π/2 for 3-2-1 (p. 75) | page images; numeric (asserted) |
| 24 | With a fixed body rate (and the roll held at 20°, spoken and on screen since 2026-12-15, SRC-V01-05), yaw (and roll) rates grow without bound as pitch nears 90°, like one over cos θ. Values 1.2, 3.5, ≈35 °/s computed. | M&C §3.2.5, p. 75 (text after Eq. 3.39; sec θ in Eq. 3.44) | page image; numbers computed |
| 25 | Quick check: for a strapdown spacecraft only the description breaks down; on a gimbaled platform (like Apollo's three-gimbal IMU) the angles are the gimbal angles and the lock is physical. | M&C §3.2.5, p. 75; TN D-8227, p. 5 | page images |
| 26 | Key: for a strapdown spacecraft the lock lives only in the description; at 90° pitch yaw and roll share one axis. | M&C §2.9.6, pp. 56–58; §3.2.5, p. 75 | page images |
| 27 | Symmetric sequences lock too (at other angles); the rotation group has no global three-component parameterization without singular points. | M&C §2.9.6, pp. 56–57; §2.9.2, p. 45 (citing Stuelpnagel 1964, ref. [22]) | page images |
| 28 | The quaternion is the parameterization of choice for estimation and control because it avoids singularity issues. | M&C §7.6, p. 313 | page image |
| 29 | Euler angles stay useful: 3-2-1 is often used for Earth-pointing spacecraft; roll is about the axis closest to the direction of motion, yaw about the axis closest to local gravity; asymmetric (Tait-Bryan) sequences such as 3-2-1 have useful small-angle approximations (narration: "sequences like three two one"). | M&C §2.9.6, p. 55 (roll/yaw axes, Earth-pointing); p. 56 (small angles) | page images |
| 30 | Key: any three numbers lock somewhere; estimation and control use the quaternion. | M&C §2.9.2, p. 45; §7.6, p. 313 | page images |
| 31 | Recap (key): the five takeaways above. | M&C §2.9.6, pp. 55–58; §3.2.5, pp. 74–75; §2.9.2, p. 45 | as rows 6, 15, 20, 26, 30 |

## Computed on screen (no citation needed)

- Worked example (chapter 1): r_N = (0.60, 0.80, 0.90); yaw 40° → R3 r_N = (0.97, 0.23, 0.90);
  pitch 30° → (0.39, 0.23, 1.27); roll 20° → r_B = (0.39, 0.65, 1.11) = A_BN r_N (asserted).
- Quick check (chapter 1): R3(40°) R2(30°) R1(20°) (roll first) puts b1 elsewhere than A_BN (asserted, |Δb1| > 0.3).
- atan2 example: yaw 150° → y = 0.50, x = −0.87, arctan(y/x) = −30°, atan2 = 150°; quick check −150° → y = −0.50,
  x = −0.87, arctan(y/x) = +30°, atan2 = −150° (asserted).
- Pure yaw rate 1 °/s at roll 20°, pitch 30°: ω_B = R1(20°) R2(30°) (0, 0, 1)ᵀ = (−0.50, 0.30, 0.81) °/s = third column of
  A_BN = n3 in B (asserted).
- |det M| = |cos θ| checked at 0°, 30°, 60°, 80°, 89° (asserted).
- Rate plot: ω_B = (0.3, 0.4, 0.5) °/s, roll 20°, pitch 0…89°; yaw rate from `np.linalg.solve(M, ω)`: 1.2 °/s at 60°,
  3.5 °/s at 80°, ≈35 °/s at 89°, < 1 °/s at 0°; ψ̇ cos θ constant (asserted).
- Lock picture: b1 = −n3 at θ = 90° (asserted). The 3-2-1 matrices are checked against scipy's `from_euler("ZYX")`
  (transposed), so the multiplied-out matrix does not appear in the source file.
- Gimbal drawing: three nested rings driven by (yaw, pitch, roll); at pitch 90° the outer and middle rings are coplanar.
  A drawing, not a claim about the Apollo hardware layout.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| `r_B = A_BN r_N`, `row i = b_i in N`, `A_HF = A_HG A_GF` (L1 recap) | M&C p. 40, Eq. (2.99); p. 26, Eqs. (2.45a,b); p. 27, Eq. (2.47) |
| `A_BN = R1(φ) R2(θ) R3(ψ)`; `r_B = R1 R2 R3 r_N` | M&C p. 55, Eq. (2.164), first line, with M&C (φ, ψ) → course (ψ, φ) |
| `R3(40°)`, `R2(30°)`, `R1(20°)` arrows with the column vectors | elementary factors of M&C Eq. (2.164) (asserted in code); numbers computed |
| `A321(φ,θ,ψ) = A(e1,ψ) A(e2,θ) A(e3,φ)` (M&C names, grey) | M&C p. 55, Eq. (2.164), first line (verbatim symbols); p. 54, Eq. (2.161) |
| course/M&C angle table (yaw ψ↔φ, pitch θ↔θ, roll φ↔ψ) | M&C p. 55 (paragraph on roll, pitch, yaw), Eq. (2.161) |
| 12 sequences `1-2-3 … 3-2-1`, `1-2-1 … 3-2-3` | M&C p. 54 (list) |
| `pitch θ: sin⁻¹ of one element`, `yaw ψ, roll φ: atan2 of two elements` | M&C p. 57, Eqs. (2.171), (2.172a,b) |
| `+90°`, `−90°` range of pitch | M&C p. 57 (|θ| ≤ π/2) |
| `tan⁻¹(y/x) = −30°`, `atan2(y, x) = 150°`, `= −150°`, `+30°` | computed; atan2 definition M&C p. 56 |
| `ω = [φ̇,0,0]ᵀ + R1(φ)[0,θ̇,0]ᵀ + R1(φ)R2(θ)[0,0,ψ̇]ᵀ` | M&C p. 74, Eq. (3.34) (renamed); p. 75, Eq. (3.43) (same map, M&C names) |
| `ω = M [ψ̇, θ̇, φ̇]ᵀ` | M&C p. 74, Eq. (3.35) (M&C order ϕ̇ θ̇ ψ̇ = course ψ̇ θ̇ φ̇) |
| `R1(20°)R2(30°)[0,0,1]ᵀ = [−0.50, 0.30, 0.81]ᵀ °/s = n3 in B` | computed (asserted) |
| `|det M| = |cos θ|`, `θ = 90°: det M = 0` | M&C p. 74, Eq. (3.37) with θ0 = −π/2 (p. 75); numeric (asserted) |
| `ω_B = (0.3, 0.4, 0.5) °/s`, `roll φ = 20°`, rate curve and values 1.2, 3.5, 35 | computed (asserted; the yaw rate depends on roll, M&C §3.2.5, pp. 74–75, Eqs. 3.36–3.37) |

## Lesson text versus book

Checked `lessons/m01/L2_euler_angles.md` against the pages above. Symbols and
conventions agree (A_BN passive, roll φ / pitch θ / yaw ψ, A_BN = R1 R2 R3, the
rate sum of Eq. 3.34 renamed, ranges, 12 sequences, p. 45, p. 313). No
disagreement found. The lesson's "M&C p. 75" for the strapdown remark: M&C p. 75
says gimbal lock is a real physical phenomenon for gimbaled platforms; the word
"strapdown" itself is on M&C p. 140 and p. 77.

## Left out (no source read, or a spoiler)

- The famous Apollo 11/13 gimbal-lock anecdotes and the IMU warning angle: not in a source read here. Only TN D-8227 p. 5 is used.
- The analogy "longitude at the pole": not in M&C, and it would show which element gives pitch (drill). Not used.
- Where symmetric sequences lock (0°, 180°): drill answer; the lecture says "at other angles".
- The explicit 3-2-1 matrix (Eq. 2.164 last line), Eqs. (2.171)–(2.172) element indices, Eq. (3.44): D2, drill and D3 targets.

## Narration changes for the voice (Phonon, Preston)

Same meaning, new wording, because Whisper or the signal checks found no clean
take in the first render:

- "psi" was heard as "pess" or "c" in every take. The narration no longer says
  "psi": "First yaw, about axis three…", "R one of roll, times R two of pitch,
  times R three of yaw", "the book's first angle, phi, is our yaw, and its last
  angle is our roll". The symbols stay on screen.
- "Tait-Bryan" was heard as "tape brine" / "tight brine": the name is only on
  screen now ("sequences like three two one" in chapter 5).
- "Yaw does…" (heard "ja") → "The yaw turn does…"; "How fast do yaw, pitch and
  roll change?" (heard "y'all") → "How fast do the three angles change?".
- L1 recap "the rows … are the body axes" (heard "axis") → "Each row of A B N
  is one body axis, written in N."
- "plain arc tangent" (heard "plane") → "ordinary arc tangent"; "Why atan2…" →
  "Here is a question. Why use atan2…"; "Now y and x are both negative" → "Now
  both numbers are negative"; "cleverer" → "smarter"; "Gimbal lock lives…" →
  "The lock lives…".
- Hiccups: "A fourth gimbal would have avoided…" → "Four gimbals would have
  avoided…"; "applied one after another" → "one turn after another"; "each
  come from two elements, with atan2" → "you use atan2 on two elements each".
- Audit round 2: "route" (heard "root") → "plan"; "Three two one … three one
  three" (heard "three hundred twenty one") → "Three, two, one … three, one,
  three"; key "Read yaw and roll with atan2" (heard "jaw") → "Read the
  full-circle angles with atan2"; "run the grader" (heard "greater") → "run the
  lesson check".
- Audit round 3: chapter 5 "Three two one is common…" and "sequences like
  three two one" (heard "three hundred twenty one") → "Three, two, one".
- Left as is, explained: "atan2" items (the audit reference text is not
  SPOKEN-expanded; the voice says "two-argument arc tangent" correctly);
  "gimbaled" heard as "gimball" (recogniser spelling; the take sounds right);
  a video-pass CUT-END at 3:00 (a separate transcription of 180–198 s has the
  full sentence, so the cut is a segmentation artifact).

### Changes after the independent claim check (2026-12-07)

- Row 1: "They avoided it with flight procedures" became "They planned to avoid it with operational procedures, and with a warning of approaching trouble". TN D-8227 p. 5 states the plan, not the outcome.
- Row 26: the key sentence now says "For a strapdown spacecraft". The previous wording contradicted the screen (on a gimbaled platform the lock is physical).
- 3-2-1 use: "roll along the motion, yaw toward the Earth" became "close to" (M&C §2.9.6: "closest to").
- Ring sketch caption: "Apollo guidance platform" became "gimbal platform (sketch)"; the drawing is generic.
- Yaw-rate result: the label and narration now say "1 °/s along n3, in B" instead of equating a rate with a unit vector.
- Sequence chart: the label "locks" became "all six lock" per row.
- "gimbaled platform" became "gimbal platform" on screen and in the narration. The voice dropped the "-ed" in every spelling and seed tried.
- Row 1 again: "They planned to avoid it" became "Their plan was to avoid it". The voice said "plan" for "planned" in all six takes.
