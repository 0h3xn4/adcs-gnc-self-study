# Verification v1: m02.L1 "Inertia: composite bodies and principal axes"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m02/L1_inertia.py (50 `say` blocks incl. `key_after`; 27 cited, 23 uncited). Render checked: scratchpad lectures_v4/m02/L1.mp4 (540.3 s; JSON narration identical to the .py; 0 style warnings, 0 visual findings, long silences = the 11 intended think pauses plus three 1.2–1.5 s gaps before key blocks).
Claims table lectures/m02/L1_inertia.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: M&C pp. 20, 27, 28, 29, 40, 67 (unnumbered chapter opening, PDF p. 81), 71, 78, 80, 81, 82, 83, 87, 88; Vallado p. 529.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad m02L1v/chk.py: own Eq. (3.64) sum, own Eq. (3.67) shift; dumbbell I, element check by Eq. (3.69a/d), H for ω ∥ b1 and ω ∥ b2 and their angles to ω (63.4°, 26.6°), distances 0.5 m / 1 m; bus + panel r_cm, panel I11 1.6 → 124.0, total I by Eq. (3.68) and cross-checked by shifting to the bus CM and back; R1(30°) I_N R1ᵀ, trace, eigenvalues, b2 = row 2 of A_BN at +30°; eigh of the spacecraft I: 30.566 / 138.434 / 143.6, det of the eigh column matrix = −1, minor axis 13.2° from b2 toward b3, largest moment on b1, b2 × b3 = b1 (out of the screen); H = 30.6 ω on the minor axis; 143.6 ≤ 169.0; 6 > 5; I1 + I2 − I3 = 2Σ m ρ3² on a random body in its principal frame).
Conventions: the lecture uses M&C's (J → I): H = I ω about the CM (Eqs. 3.63, 3.66), I = Σ m(‖ρ‖²I3 − ρρᵀ) (Eq. 3.64), I_O = I_cm + m(‖r‖²I3 − rrᵀ) with r from O to the CM (Eq. 3.67), I_B = A_BN I_N A_BNᵀ (Eq. 3.66 with passive A, Eq. 2.52), A_PB I_B A_PBᵀ = diag (Eq. 3.71 with A_PB = A_BPᵀ, rows = axes). Same as lessons/m02/L1_inertia.md. Course ordering I1 ≤ I2 ≤ I3 is the lesson's (M&C uses it only for the triaxial discussion, p. 87).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to Module two. Explorer one, the first satellite the United States launched successfully" | CONFIRMED | p.88: pencil-shaped Explorer 1, "the first Earth satellite successfully launched by the United States", intended to spin about its longitudinal axis; flat spin = rotation about an axis perpendicular to the preferred axis. Caption "pencil shape (sketch)" marks the drawing as generic | none |
| 2 | "The book traces this to energy loss in its flexible wire antennas" | CONFIRMED | p.88: entry into flat spin "attributed to" energy dissipation in the flexible turnstile antenna array of four wires; stable end state about the major axis, flat spin if the intended axis is minor (so the outcome depends on the moments). L2 = Euler's equations and spin stability (gnclab/content/m02.py) | none |
| 3 | "This is where you are. Module two, lesson one" | OK-uncited | course map; m02.L2 "Euler's equations and spin stability", m07 "Control" (content files) | none |
| 4 | "Here is a quick look back at lesson four of Module one" | CONFIRMED | p.67: kinematics = motion analysed without forces or torques; p.71 Eq. (3.18) q̇ = ½ ω ⊗ q (screen ½[ω;0] ⊗ q = course form); Vallado p.529 Eq. (8-6): four derivative evaluations per step | none (see layout: the RK4 thumbnail shows only three slope segments) |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals; match lesson objectives | none (optional: screen goal 3 says "principal axes", narration says "principal moments"; make them the same word) |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "In Module one, the rate omega was given" | CONFIRMED | p.67: p ≡ m v; H plays the role of p, ω the role of v; p.80 Eq. (3.63) H = J ω; p.81 Eq. (3.66) in the body frame; "about the center of mass" = superscript c | none |
| 8 | "Here is a dumbbell, spinning about b one" | OK-uncited | question | none |
| 9 | "Let's build I and find out" | CONFIRMED | p.80 Eq. (3.64), r^{ic} = position relative to the CM c. Screen formula = Eq. (3.64) with ρ for r^{ic} | none |
| 10 | "In plain words, each diagonal element is a moment of inertia" (plain) | CONFIRMED | p.81 Eqs. (3.69a–d) (screen I11 and I12 = 3.69a and 3.69d); ρ2² + ρ3² = squared distance from axis 1 (geometry); 0.5 m and 1 m computed | none (optional: M&C do not name J_kk "moments of inertia" in this passage; p.82 footnote 6 only relates J_kk to I_kk. Lesson wording, acceptable) |
| 11 | "Let's compute it. Each mass is two kilograms" | OK-uncited | computed: I = [[1,−2,0],[−2,4,0],[0,0,5]], H = (1, −2, 0), 63° from ω ("far away", "mostly along minus b two": correct) | none |
| 12 | "Here is a trap. Some authors call the off-diagonal elements the products of inertia" | CONFIRMED | p.82: the off-diagonal elements "or their negatives" are referred to as products of inertia; footnote 6: notation varies; p.80: MOI is defined in the frame of the vectors, and about a point (J^c vs J^p, p.81) | none |
| 13 | "Time for a quick check. Now spin it about b two" | OK-uncited | question | none |
| 14 | "No. Now H is minus two, four, and zero" | OK-uncited | computed: H = (−2, 4, 0), 26.6° from b2 toward −b1 | none |
| 15 | "H is the inertia matrix, times omega. In general" (key) | CONFIRMED | p.67: H "not a scalar multiple of the angular velocity in general"; p.81 Eq. (3.66) | none |
| 16 | "Your design model gives each part's inertia about that part's own center of mass" | UNSUPPORTED (claim about practice, uncited; screen "CAD: each part about its own CM") | No cited source. p.81 supports a weaker form: Eq. (3.68) uses each subassembly's MOI about its own CM, and these "can be directly measured or computed". Nothing read says what a CAD model outputs | Cite "M&C §3.3.2, p. 81, Eq. (3.68)"; narration "Suppose you know each part's inertia about that part's own center of mass."; label "given: each part / about its own CM" (drop "CAD") |
| 17 | "Use the parallel axis theorem" | CONFIRMED | p.81 Eq. (3.67) J^p = M[‖r^{cp}‖²I3 − r^{cp}r^{cpT}] + J^c, r^{cp} = CM relative to p. Screen formula = Eq. (3.67); arrow r from O to the panel CM correct | none |
| 18 | "Before I show it. Can this shift ever make a moment smaller?" | OK-uncited | question | none |
| 19 | "No. Each diagonal term of the shift is the mass, times the squared distance" | CONFIRMED | direct consequence of Eq. (3.67) (diagonal m(‖r‖² − r_k²) ≥ 0; lesson states it). Computed: 1.6 + 20·(2.4² + 0.6²) = 124.0 | none |
| 20 | "Now the whole spacecraft, in two steps" | WRONG (spoken count does not match the screen) | p.78 Eq. (3.54) CM; p.81 Eq. (3.68) and "the method used to compute MOIs in practice": CONFIRMED. Screen formula r_cm = Σm_k r_k / Σm_k = Eq. (3.54). But the narration says "in two steps" while the screen lists three numbered steps ("1. total mass and CM / 2. shift each part to the CM / 3. add") | Narration: "Now the whole spacecraft, in three steps. First, add the masses, and find the overall center of mass. Then shift each part to that point. Then add them all up." (or merge screen lines 2 and 3 into "2. shift each part, then add") |
| 21 | "Let's compute it. The center of mass moves zero point four meters" | OK-uncited | computed: r_cm = (0, 0.4, 0.1); I = [[143.6,0,0],[0,36.2,−24.0],[0,−24.0,132.8]]; −24 = −(100·0.4·0.1 + 20·2.0·0.5), from the offsets only (part matrices diagonal): correct | none |
| 22 | "Time for a quick check. The panel is mounted at an angle" | OK-uncited | question | none |
| 23 | "No. All parts must use the same frame before you add them" | CONFIRMED | p.80: the MOI is defined in the frame in which the vectors are represented; Eq. (3.68) sums matrices, so all terms must be in one frame (the lesson states it) | none |
| 24 | "Shift every part to the overall center of mass, in one common frame, then add" (key) | CONFIRMED | Eqs. (3.67), (3.68). Screen key formula = Eq. (3.68) with d_k for r^{c_k c} | none (optional: d_k is never defined on screen or in speech; write r_k − r_cm as the lesson does, or add "d_k: part CM from overall CM") |
| 25 | "Same body, same point, but a new frame" | OK-uncited | question | none |
| 26 | "H and omega are vectors. In the new frame, both are multiplied by A B N" | CONFIRMED | p.81 Eq. (3.66) H_B = A_BI J_I A_BIᵀ A_BI ω; p.80 footnote 5 (second-rank tensor, transforms by Eq. 2.52); p.28 Eq. (2.52) M_G = D_GF M_F D_GFᵀ, in §2.4 (running head p.27; §2.5 starts below Eq. 2.52 on p.28). Screen formulas correct | none |
| 27 | "Let's compute it. In N, the moments are ten, twenty and thirty" | OK-uncited | computed: I_B = [[10,0,0],[0,22.5,4.33],[0,4.33,27.5]]; b2 = row 2 of R1(30°) = (0, cos 30°, sin 30°) in N, drawn at +30° from n2: correct | none |
| 28 | "Before I show it. What happens to the sum of the diagonal?" | OK-uncited | question | none |
| 29 | "It stays sixty. The trace does not change, by the cyclic rule for traces" | CONFIRMED | p.20 Eq. (2.11c) cyclic invariance; eigenvalues: p.82 Eq. (3.71) gives the same diag(J1, J2, J3) from an arbitrary body frame (lesson shows the one-line proof); computed 60 = 60, eigenvalues 10, 20, 30 | none |
| 30 | "The inertia turns with A B N on both sides" (key) | CONFIRMED | Eq. (3.66); Eq. (2.11c) | none |
| 31 | "Back to our spacecraft. Is there a spin direction" | OK-uncited | question | none |
| 32 | "Watch omega turn in this plane. H follows, but off to the side" | CONFIRMED | p.83: angular momentum and angular velocity "are parallel if and only if the body rotates about a principal axis". Dial: H direction computed from the spacecraft I; lines at 13.2° and 103.2° are eigenvectors (computed); I13 = I12 = 0, so H stays in the plane | none |
| 33 | "These directions are the eigenvectors of I" | CONFIRMED | p.82 Eqs. (3.70), (3.71); A_BP = [e1 e2 e3], so rows of A_PB = A_BPᵀ are the axes in B: screen correct | none |
| 34 | "Let's compute it for our spacecraft. The moments are thirty point six" | OK-uncited | computed: 30.566 → 30.6, 138.434 → 138.4, 143.6 on b1; b1 = b2 × b3 out of the screen; minor axis 13.2° from b2 toward b3; ascending order = lesson convention | none |
| 35 | "Here is a trap. An eigenvector is fixed only up to its sign" | CONFIRMED | p.40: eigenvector determined only up to a scale factor, given as unit vectors (so up to sign); p.40: attitude matrices are proper orthogonal, SO(3); p.28 (§2.4): proper orthogonal = det +1; p.87: "right-handed orthogonal triad". eigh columns satisfy I V = V Λ and det V = −1 here (computed in the same venv) | none |
| 36 | "Two more facts. Any axis of rotational symmetry is a principal axis" | CONFIRMED | p.82: any axis of rotational symmetry is a principal axis; p.87 (§3.3.3.1): with two equal moments the other axes can be any two in the equatorial plane forming a right-handed triad with e3 | none (optional: "any perpendicular pair" omits "right-handed"; fine for this level) |
| 37 | "Time for a quick check. Spin the spacecraft about its minor axis" | OK-uncited | question | none (see layout: "b3" and "ω" labels touch) |
| 38 | "Along omega. H is thirty point six times omega" | OK-uncited | computed: I e1 = 30.566 e1 | none |
| 39 | "Each principal axis is an eigenvector of I. Only about such an axis" (key) | CONFIRMED | pp.82–83, Eq. (3.70) and the "if and only if" sentence on p.83 | none |
| 40 | "Not every symmetric matrix is an inertia" | OK-uncited | question | none |
| 41 | "Add two principal moments, and subtract the third" | CONFIRMED | p.82 Eqs. (3.72a–c): J1 + J2 − J3 = 2Σ m r_{P3}² (sum of the three equations; checked numerically); Eq. (3.73) triangle inequalities. Screen = same with the lesson's integral form | none |
| 42 | "Equality means all the mass lies in one plane, like a flat plate" | CONFIRMED | p.82: equality "only if" all mass is in the ℓ–m plane (the converse also holds from 3.72); moments all positive unless all mass is on a straight line | none |
| 43 | "Our spacecraft passes" | OK-uncited | computed: 143.6 ≤ 169.0 | none |
| 44 | "Time for a quick check. Principal moments two, three and six" | OK-uncited | question | none |
| 45 | "No. Six is more than two plus three" | CONFIRMED | Eq. (3.73); 6 > 5. The "why principal moments" exercise is named, not answered | none |
| 46 | "Each principal moment is at most the sum of the other two" (key) | CONFIRMED | Eq. (3.73) | none |
| 47 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 48 | "H is I times omega, and it need not point along omega" (recap, key) | CONFIRMED | repeats #15, #24, #30, #39; pages as above. Thumbnails match | none |
| 49 | "And no principal moment is larger than the other two added together" (key) | CONFIRMED | Eq. (3.73) | none |
| 50 | "Next, open the lesson notebook. Play with the inertia explorer" | OK-uncited | instruction; gnclab/viz_m02.py inertia_explorer() exists and plots the three principal moments against the panel angle (crossings visible); D1, D2 and `gnclab check m02.L1` match the lesson | none |

## Counts (50 blocks)

- CONFIRMED: 26 (1, 2, 4, 7, 9, 10, 12, 15, 17, 19, 23, 24, 26, 29, 30, 32, 33, 35, 36, 39, 41, 42, 45, 46, 48, 49)
- WRONG: 1 (#20 "in two steps" while the screen lists three numbered steps)
- UNSUPPORTED: 1 (#16 uncited claim about what the design model / CAD gives)
- OK-uncited: 22 (3, 5, 6, 8, 11, 13, 14, 18, 21, 22, 25, 27, 28, 31, 34, 37, 38, 40, 43, 44, 47, 50)

Total 26 + 1 + 1 + 22 = 50.

## On-screen formulas and numbers

All correct: H = Iω; p = mv; Eq. (3.64); I11 and I12 (Eq. 3.69a, d); dumbbell I = [[1,−2,0],[−2,4,0],[0,0,5]] kg m², H = (1,−2,0) and (−2,4,0), 0.5 m and 1 m; Eq. (3.67); m(‖r‖² − r_k²) ≥ 0; I11: 1.6 → 124.0; r_cm formula (Eq. 3.54) and r_cm = (0.0, 0.4, 0.1); I = [[143.6,0,0],[0,36.2,−24.0],[0,−24.0,132.8]]; key formula = Eq. (3.68) (d_k undefined, optional fix); H_B = A_BN H_N, ω_B = A_BN ω_N, I_B = A_BN I_N A_BNᵀ; I_N = diag(10,20,30), A_BN = R1(30°), I_B (4.33, 22.50, 27.50); 60 = 60; eigenvalues 10, 20, 30; A_PB I_B A_PBᵀ = diag(I1, I2, I3), rows of A_PB = axes in B; I1 = 30.6, I2 = 138.4, I3 = 143.6 (b1); minor axis 13.2° from b2; det = −1, need det A_PB = +1; H = 30.6 ω; I1 + I2 − I3 = 2∫ρ3² dm ≥ 0 (principal axes); I_k ≤ I_ℓ + I_m; 143.6 ≤ 30.6 + 138.4; 6 > 2 + 3; course order I1 ≤ I2 ≤ I3. No "−0" entries. Only issue: #20 narration vs the three-step list.

## Frame review (frame at the end of every say block, 1 frame/s in the dial and intro animations)

| time (s) | block | finding | required change |
|---|---|---|---|
| 42–56 | #4 | RK4 thumbnail: two of the four slope segments coincide at the midpoint, so only three short tangent segments are visible, and they lie almost on the curve; the caption says "RK4: 4 slopes" | Draw four distinct segments (two different slopes at the midpoint, as in Vallado Fig. 8-2), slightly lifted off the curve |
| 182–279 | ch. 2 | "b₃" label touches the bus square's left edge (≈8 px at 1080p) | Move the b2/b3 axis pair 0.3 left/down, or put the b3 label left of its arrow |
| 212–226 | #19 | top end of the dashed distance arc touches the "panel 20 kg" label | Start the arc below the panel (shorter angle span) |
| 240–253 | #21 | red highlight box's right edge lies on the matrix's right bracket; the box frames the whole 2×2 block while the narration points at "minus twenty four" | Box only the two −24.0 entries (or inset the box inside the brackets) |
| 253–279 | #22–24 | tilted panel is detached from the boom (boom ends ≈0.3 units above the panel end); "panel 20 kg" label touches the tilted panel's upper end | End the boom at the rotated panel's inner end; move the label up 0.2 |
| 279–336 | #25–30 | "30°" angle label crosses the block's right edge | Put the label outside the block (larger radius, or smaller block) |
| 287–301 | #26 | caption "new frame" and the H_B / ω_B lines are stacked with almost no gap (read as one block) | Add ≈0.3 units of space |
| 344–358 | #32 | as the arrows pass 90° the "H" label lands on the "b₃" label (≈346 s and ≈351 s); at the end ω's label sits on the dashed b₃ axis between "H" and "b₃" | Move the b₃ label to the left of the axis end, or place the H/ω labels on the inner side when within 20° of b₃ |
| 417–425 | #37 | confirmed: "b₃" and "ω" labels touch and read as one term "b₃ω" for the whole question and think pause | Start the quick-check dial at 50° (not 70°), or put the ω label on the other side of its arrow |
| 426–436 | #38–39 | ω label ≈10 px above the "b₂" label | Optional: shift the ω label up or the b₂ label down 0.1 |
| 462–471 | #42 | "equal: all mass in one plane" disappears mid-block; the end frame shows the mass in the plane with the caption about a line | Keep the plane caption and add the line caption below it (or show a line sketch for the second sentence) |
| 366–407 | #34–35 | both principal-axis lines on the craft are the same yellow, unlabelled, and the craft has no b2/b3 axes, so "minor axis 13.2° from b₂" cannot be matched to a line | Optional: colour or label the minor axis; add small b2/b3 arrows |

No clipped text, no text below the phone minimum, nothing outside the grid. Intro pencils, title card, course map, goals, agenda, recap montage and the notebook card are clean.

## Examiner rule (drills m02.parallel-axis, m02.inertia-rotation, m02.principal-axes; derivations D1, D2)

No spoiler found. Not shown or spoken: the closed-form eigenvalues of a 2×2 block (D2; the spacecraft moments appear only as numbers); any cylinder moment or end-face shift (D1); the two-part shortcut of the composite drill; any box inertia; the right-handedness fix; the parallel-axis proof; why the validity test needs principal moments. The element rule of Eq. (3.67), I_B = A I_N Aᵀ and the triangle inequality are stated at the level of the lesson's Read section. Worked examples (dumbbell, bus + panel, diag(10,20,30) at 30°) are not drill items.

## Lesson vs book

Confirmed: lessons/m02/L1_inertia.md ("Principal axes", first trap) cites "M&C §2.5, p. 28" for proper orthogonal matrices (det +1). On p.28 that text is above the §2.5 heading; it belongs to §2.4 (running head p.27 "2.4 Orthonormal Bases, Change of Basis"). The lesson should read "M&C §2.4, p. 28". The lecture already cites §2.4 (#26, #35).

## Claims table

Consistent in count with the lecture (26 rows; row 26 covers the two recap blocks #48 and #49 = 27 cited blocks). Row 11 should note "three steps" with the #20 fix. Add a row for #16 when its citation is added.

## Optional points

- #5: screen goal 3 "principal axes" vs spoken "principal moments".
- #10: "moment of inertia" for a diagonal element is lesson wording, not M&C's.
- #24: define d_k or write r_k − r_cm.
- #36: "any perpendicular pair" omits M&C's "right-handed triad with e3".
- Ch. 3: b₃ is drawn in the same blue as H; consider another colour for the body axis.

## Change 2026-12-15 (source audit SRC-V01-06)

- Quick check "Spin the spacecraft about its minor axis. Where does H point?"
  (about 06:56–07:04): the dial still showed ω and H of the previous
  non-principal example (ω at 70°, H apart from it) during the question. Now
  the dial is set to the minor axis (13.2° from b₂, `TILT`) before the
  question and shows only ω and its label; H and its label fade in with the
  answer, along ω, next to "H = 30.6 ω" (eigenvalue 30.57, asserted; M&C §3.3.2,
  p. 82). Narration unchanged. Lead: check the question frame (ω only) and the
  answer frame (H on ω, labels on opposite sides).
