# m07.L3 — State feedback: claims table

Lecture source: `lectures/m07/L3_state_feedback.py` (six ideas, each ending in a quick
check, a prediction pause or a key sentence; recap as a picture montage; layout, helpers
and colours from the approved M01 lectures and M07 L1–L2).

Keys: **FBS** = K. J. Åström, R. M. Murray, *Feedback Systems: An Introduction for
Scientists and Engineers*, 2nd ed., electronic edition v3.1.5, free from fbsbook.org
(printed chapter-page numbers, e.g. 7-28). **Kashyap** = M. Kashyap, L. Lessard,
"Guaranteed Stability Margins for Decentralized Linear Quadratic Regulators",
arXiv:2304.07576v2 (printed page numbers). **Müllhaupt** = Ph. Müllhaupt, "A quotient
framework for single-input pole placement and associated algorithms", arXiv:2311.05750v1
(printed page numbers). Both arXiv papers were downloaded to `$S/open/kashyap2304/` and
`$S/open/acker2311/`.

"Page image" means that I read the passage or equation from a rendered image of the page,
not from the text layer. Page images read in this session: FBS pp. 3-12, 5-6, 7-4, 7-6,
7-10, 7-15, 7-22, 7-23, 7-25, 7-26, 7-28, 7-36, 8-7, 8-8, 8-12, 8-13, 10-16, 11-19,
12-14, 13-23, 14-2, 14-3; Kashyap pp. 2, 3; Müllhaupt p. 15. Text layer read in addition:
FBS pp. 7-1, 7-3, 7-5, 7-7, 7-11–7-14, 7-16, 7-24, 7-27, 7-29, 7-30, 8-4–8-6, 8-14,
10-15; Kashyap pp. 1–3, reference list; Müllhaupt pp. 14–15.

**Notation.** The lecture follows the lesson: u = −Kx (FBS Eq. 7.10 without the
feedforward k_f r), W_c (FBS W_r, "reachability matrix"), Q, R, P (FBS Q_x, Q_u, S),
e = x − x̂ (FBS x̃). Kashyap writes u = Fx with F = −R⁻¹BᵀX; the lecture says so in one
sentence ("some papers write plus"). The circle "radius one around −1" for the LQR loop
K(sI − A)⁻¹B is Kashyap's reading of the Kalman inequality |1 − L| ≥ 1 for their sign
(L = F(sI − A)⁻¹B), i.e. |1 + K(sI−A)⁻¹B| ≥ 1 in the lesson's sign.

**Examiner rule.** No gain K and no observer gain L is shown or spoken as numbers (drills
m07.pole-placement: companion-form K and double-integrator observer gain). The only
controllability example is two identical copies ẋᵢ = xᵢ + u (W_c with equal columns; the
FBS Fig. 7.3 idea), not a random pair (drill m07.controllability). No scalar LQR gain or
closed-loop pole (derivation D5, drill m07.lqr). The augmented A_a, B_a are only in the
scene code (lesson exercise). The separation picture shows the union of two pole sets, as
the lesson text does; no "slowest eigenvalue" is asked (drill m07.separation). The lecture
names the notebook, `gnclab check m07.L3` and D5. The effort ratio of chapter 3 is shown
as a ratio only (×8.5), not as peak values that would expose K.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | A rocket is a balance system: a gimballed nozzle at the bottom stabilises the body above it; FBS models this class with an inverted pendulum ("a simplified version of the problem of stabilizing a rocket"). The pendulum sketch is drawn as FBS Fig. 5.4(b): rod leaning left, θ from the dashed vertical counter-clockwise (arc with a tip), u at the pivot pointing right (2026-12-15, SRC-V07-01). | FBS §3.2, Example 3.2, p. 3-12, Fig. 3.6; §5.2, Example 5.4, p. 5-6, Fig. 5.4 | page images |
| 2 | The state variables are the angle θ and the angular velocity dθ/dt. | FBS Example 5.4, p. 5-6 | page image |
| 3 | Recap of L2: loop gain large at low frequency, small at high frequency (loop shaping); stability margin s_m = shortest distance from the Nyquist curve to −1 (s_m = 1/M_s); an ideal derivative amplifies high-frequency noise, so it is replaced by a low-pass filtered derivative; spoken: "so high frequency sensor noise is amplified much less". | FBS §12.3, p. 12-14; §10.3, pp. 10-15–10-16; §11.5, p. 11-19 | page images (12-14, 10-16, 11-19); text (10-15, Fig. 10.11 caption) |
| 4 | Balance model: ẋ = Ax + Bu, input = pivot acceleration; Eq. (5.5) with mgl/J_t = 1, l/J_t = 1, c = 0, linearised at upright: A = [[0,1],[1,0]], B = [0;1]. | FBS Example 5.4, p. 5-6, Eq. (5.5) | page image; linearisation computed (sin x₁ ≈ x₁, cos x₁ ≈ 1) |
| 5 | u = −Kx gives ẋ = (A − BK)x; the closed-loop eigenvalues are those of A − BK; the minus sign is a convention for negative feedback. | FBS §7.2, p. 7-10, Eqs. (7.10)–(7.11); p. 7-11 | page image |
| 6 | Sign: FBS writes −Kx; Kashyap writes u = Fx (F = −R⁻¹BᵀX). | FBS p. 7-10; Kashyap §2, p. 2, Proposition 1 | page images |
| 7 | Key: state feedback moves the eigenvalues; K chosen, A − BK decides the motion. | FBS §7.2, pp. 7-10–7-11 | as row 5 |
| 8 | Two identical systems with the same input cannot be made to do different things; such a system is not reachable. | FBS §7.1, p. 7-6, Fig. 7.3 | page image |
| 9 | Reachability (controllability) matrix W = [B AB … A^{n−1}B]; the system is reachable iff it has full rank (n). FBS calls it reachability. | FBS §7.1, p. 7-4, Eq. (7.3), Theorem 7.1 | page image |
| 10 | If the unreachable part is unstable, the system cannot be stabilised by state feedback (stabilisable iff the unreachable part is stable). With full rank (reachable), the closed-loop characteristic polynomial can be chosen arbitrarily (real coefficients, so complex roots in conjugate pairs). (One key block.) | FBS §14.1, pp. 14-2–14-3, Eq. (14.1); §7.2, p. 7-15, Theorem 7.3 | page images; example computed (one pole stays at +1 for three gains) |
| 11 | (merged into row 10) | — | — |
| 12 | One input: K is given by Ackermann's formula K = e_nᵀ W_c⁻¹ α_c(A), with α_c the desired characteristic polynomial (FBS: the same result as Eq. 7.21); for one input it is unique. | Müllhaupt §3, p. 15, Theorem 2, Eq. (2); FBS §7.2, p. 7-15, Theorem 7.3, Eq. (7.21) (existence and formula); uniqueness: Müllhaupt §1, p. 4 ("in the single-input case, where the exact solution is uniquely defined"), as in the lesson. On screen: "FBS §7.2, p. 7-15, Thm 7.3, Eq. (7.21); Müllhaupt, arXiv:2311.05750, §1 (unique), §3, Thm 2" | page images; text layer (Müllhaupt §1). Theorem 7.3 states existence only; uniqueness is cited to Müllhaupt §1 (2026-12-15) |
| 13 | Ackermann's formula is fine for numeric use; MATLAB `place` is preferable for high order because it is better conditioned. | FBS §7.2, p. 7-15 | page image |
| 14 | Large eigenvalues in general need large control signals. | FBS §7.3, p. 7-22 | page image; numeric (4× faster poles: settle 4.0× sooner, peak command ×8.5, asserted) |
| 15 | FBS balance system: the fast design needed an input "almost three times the force of gravity at its peak"; a redesign with slower dynamics gave a reasonable input. | FBS §7.3, Example 7.7, pp. 7-23–7-24, Fig. 7.11 | page image (7-23); text (7-24) |
| 16 | Key: pole placement fixes where, not the effort. | FBS §7.3, pp. 7-22–7-24 | as rows 14–15 |
| 17 | LQR minimises J = ∫(xᵀQx + uᵀRu)dt: a trade-off between state deviation and input cost. | FBS §7.5, p. 7-28, Eq. (7.29) | page image |
| 18 | Optimal law u = −Kx, K = R⁻¹BᵀP; P from the algebraic Riccati equation; if reachable (and Q_x ≻ 0, assumed on p. 7-29), a unique positive definite solution that makes the closed loop stable. | FBS §7.5, pp. 7-28–7-29, Eqs. (7.30), (7.33) | page image |
| 19 | Double integrator, Q = diag(1, 0), R = 0.01, 0.1, 1, 10: smaller R → faster x, larger u. | lesson "See it"; computed | numeric (peaks and settling order asserted) |
| 20 | Bryson's rule: diagonal Q, R with inverse squares of the largest acceptable values; then adjust for response time, damping and effort. | FBS Exercise 7.16, p. 7-36 | page image |
| 21 | Single input, full state: LQR loop gain stays outside the unit disc around −1 (Kalman inequality), so gain margin ½ … ∞ and phase margin ≥ 60°. | Kashyap §2, p. 2, Eq. (2) and text; FBS §13.4, p. 13-23 (PM ≥ 60°, infinite GM) | page images; numeric (min \|1 + L\| ≥ 1 for all four R, PM = 65.5°, asserted) |
| 22 | Pole placement gives no such promise (designs that ignore robustness can be poorly robust); the slow pole-placement design of chapter 3 cuts into the circle (min \|1+L\| = 0.70) and has PM ≈ 42°. | FBS §14.5, pp. 14-20–14-21; values computed | text (FBS); numeric (asserted) |
| 23 | Key: LQR chooses the trade-off; with one input the margins come with it. | FBS §7.5, p. 7-28; Kashyap §2, p. 2 | as rows 17, 21 |
| 24 | Without integral action the correct steady state needs an exact model (calibration); a constant disturbance (FBS: a hill) changes the steady output. | FBS §7.4, p. 7-24; p. 7-26, Fig. 7.12 | text (7-24); page image (7-26); numeric (offset 0.50) |
| 25 | Integral action: augmented state z with ż = y − r; control u = −Kx − k_i z. | FBS §7.4, p. 7-25, Eqs. (7.26)–(7.27) | page image |
| 26 | If the closed loop is stable, ż = 0 in steady state, so y = r, independent of A, B, K. | FBS §7.4, p. 7-25 | page image |
| 27 | Integral feedback compensates any constant disturbance; computed: d → 2d gives offset 0.5 → 1.0 without z, 0 → 0 with z. | FBS §7.4, p. 7-26 ("a general property") | page image; numeric (asserted) |
| 28 | Observer x̂' = Ax̂ + Bu + L(y − Cx̂): a model copy corrected by the output error. | FBS §8.2, p. 8-7, Eq. (8.8) | page image |
| 29 | Error dynamics ẋ̃ = (A − LC)x̃; duality A ↔ Aᵀ, B ↔ Cᵀ, K ↔ Lᵀ (eigenvalues of a matrix and its transpose are equal); observer design requires observability. | FBS §8.2, pp. 8-7–8-8, Eq. (8.9), Theorem 8.2 | page images; numeric (eig(A − LC) = eig(Aᵀ − CᵀLᵀ), rank [C; CA] = 2, asserted) |
| 30 | Observer of the double integrator (position only, observer poles 3× the LQR poles, estimate starts at 0): the velocity estimate locks on within a few seconds (error < 0.02 after ≈ 2 s). | computed | numeric (asserted) |
| 31 | With u = −Kx̂, in coordinates (x, x̃) the closed loop is block triangular [[A−BK, BK],[0, A−LC]]; its characteristic polynomial is the product, so the poles are the union; K and L are designed separately (separation principle). | FBS §8.3, pp. 8-12–8-13, Eq. (8.18), Theorem 8.3 | page images; numeric (union asserted) |
| 32 | The LQR margins do not survive the observer: PM 65.5° → 41.3°, the curve enters the circle (min \|1+L\| = 0.61); there are no guaranteed margins for LQG (Doyle 1978). | computed; Kashyap §2, p. 3 (citing Doyle [2]); FBS §8.3, p. 8-13 (evaluate robustness of the design) | page images; numeric (asserted) |
| 33 | The Kalman filter has the same structure as the eigenvalue-assignment observer, with gains from an optimisation; LQR + Kalman filter = LQG; no guaranteed margins, check them. | FBS §13.4, p. 13-23; Kashyap §2, p. 3 | page images |
| 34 | Recap (key): the six takeaways. | as rows 5–33 | as above |

## Computed on screen (no citation needed)

- Balance model eigenvalues ±1; pole path of A − B(sK) for s = 0 … 1, K placing poles at
  2(−0.7 ± 0.714j) (K not shown): the +1 root crosses zero, meets the other root, both leave
  the axis; θ(t) from θ₀ = 0.2 without feedback (grows) and with feedback (decays).
- Two copies: W_c = [[1, 1], [1, 1]], rank 1; K = [1, 1], [3, 0.5], [0, 5] move one pole to
  −1, −2.5, −4; the other stays at +1.
- Pole placement ωc = 1 and 4 (ζ = 0.7): settling (1 %) 2.90 s vs 0.72 s (4.0×), peak
  command ratio 8.5.
- LQR on ẍ = u for R = 0.01, 0.1, 1, 10 (curves only); Nyquist of K(sI − A)⁻¹B for R = 1,
  PM 65.5° (shown 66°); slow pole placement PM 42.5° (42°), min |1 + L| = 0.70.
- Disturbance d = 0.5 and 1.0 from t = 2 s on the double integrator: final offset 0.50 / 1.00
  with LQR only, ≈ 0 with the LQI design (Q = diag(1, 0, 1), R = 1; gains not shown).
- Observer (poles 3× LQR poles): velocity estimate from 0 to the true 0.8 start value;
  PM with observer 41.3° (41°), min |1 + L| = 0.61.
- L2 recap thumbnails: the L2 example loop C = 2 + 1/s, G = 8/((s+1)(s+2)(s+4)); the circle
  radius s_m = min |1 + L| = 0.58; derivative gains |0.5 jω| and |0.5 jω/(0.05 jω + 1)|.

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| x = [θ; θ̇] | FBS p. 5-6 |
| ẋ = Ax + Bu, A = [[0,1],[1,0]], B = [0;1] | FBS p. 5-6, Eq. (5.5) linearised (c = 0); the sketch beside it draws θ > 0 (lean left, counter-clockwise) and u > 0 (pivot to the right) as Fig. 5.4(b), so a positive u increases θ, as B = [0; 1] says |
| u = −Kx, ẋ = (A − BK)x; "FBS: u = −Kx · some papers: u = +Kx" | FBS p. 7-10, Eqs. (7.10)–(7.11); Kashyap p. 2 |
| W_c = [B AB ⋯ A^{n−1}B], rank W_c = n ⇔ controllable, "(FBS: reachability)" | FBS p. 7-4, Eq. (7.3), Thm 7.1 |
| ẋ₁ = x₁ + u, ẋ₂ = x₂ + u, W_c = [[1,1],[1,1]], rank = 1 < 2 | computed |
| K = [1, 1], [3, 0.5], [0, 5] (two-copy example, any K) | computed |
| rank W_c = n: poles of A − BK anywhere | FBS p. 7-15, Thm 7.3 |
| K = [0 ⋯ 0 1] W_c⁻¹ α_c(A), α_c(s) = sⁿ + a_{n−1}s^{n−1} + … + a₀ | Müllhaupt p. 15, Eq. (2) (e_nᵀ = [0 … 0 1]); lesson |
| "4× sooner", "peak u: × 8.5" | computed |
| FBS balance cart: force ≈ 3 × gravity; slower poles OK | FBS p. 7-23, p. 7-24 |
| J = ∫(xᵀQx + uᵀRu)dt | FBS p. 7-28, Eq. (7.29) (Q_x, Q_u, no terminal term for t_f = ∞, p. 7-30) |
| u = −Kx, K = R⁻¹BᵀP; AᵀP + PA − PBR⁻¹BᵀP + Q = 0 | FBS p. 7-28, Eqs. (7.30), (7.33); Kashyap p. 2 |
| "reachable, Q > 0: one stabilizing P > 0" | FBS pp. 7-28–7-29 |
| ẍ = u, x(0) = 1, R = 0.01 … 10 | lesson "See it"; computed |
| Q_ii = 1/x²_{i,max}, R_jj = 1/u²_{j,max}; "then adjust" | FBS p. 7-36, Ex. 7.16 |
| L = K(sI − A)⁻¹B, circle around −1, GM ½ … ∞, PM ≥ 60° | Kashyap p. 2 (sign converted); FBS p. 13-23 |
| PM ≈ 42° (slow pole placement), PM ≈ 66° / 41° | computed |
| ż = y − r, u = −K_x x − K_i z, ż = 0 ⇒ y = r | FBS p. 7-25, Eqs. (7.26)–(7.27) (k_i → K_i, k_f r = 0) |
| no z: 0.5 → 1.0, with z: 0 → 0 | computed |
| y = Cx = position only; x̂' = Ax̂ + Bu + L(y − Cx̂) | FBS p. 8-7, Eq. (8.8) |
| ė = (A − LC)e, λ(A − LC) = λ(Aᵀ − CᵀLᵀ), needs (A, C) observable | FBS pp. 8-7–8-8, Eq. (8.9), Thm 8.2 |
| d/dt [x; e] = [[A − BK, BK], [0, A − LC]] [x; e], u = −Kx̂ | FBS p. 8-12, Eq. (8.18) |
| "Kalman filter + LQR = LQG. Check margins at the plant input." | FBS p. 13-23; Kashyap p. 3 |

## Lesson text versus sources

Checked `lessons/m07/L3_state_feedback.md` against the pages above. Symbols agree (lesson
Q, R, P ↔ FBS Q_x, Q_u, S; W_c ↔ W_r). Remarks:

- FBS p. 8-12 calls the matrix of Eq. (8.18) "block diagonal"; it is block (upper)
  triangular. The lesson correctly says block-triangular; the lecture follows the lesson.
- The lesson cites FBS §13.4, p. 13-23 for "gain margin from 1/2 to ∞". FBS p. 13-23 says
  "phase margin of at least 60° and an infinite gain margin"; the lower limit ½ is in
  Kashyap §2 (p. 2), which the lesson also cites. No change needed.
- Uniqueness of K for one input: FBS Theorem 7.3 states existence (and the closed form);
  the word "unique" is not in FBS. The lesson (fixed 2026-12-15) cites arXiv:2311.05750, §1
  for uniqueness; the lecture now cites the same ("§1 (unique)") next to Theorem 7.3.
- "Pole placement has no such guarantee" (lesson) has no cited source; the lecture shows
  it by computation (slow pole placement design, PM ≈ 42°, enters the circle).

## Left out (no source read, or a spoiler)

- Cost of any stabilising gain by a Lyapunov equation (lesson; FBS §5.4 not read): left
  out for length.
- Multi-input LQR margins per channel only for diagonal R (Kashyap Corollary 3, read):
  left out for length.
- Feedforward gain k_f (FBS Eq. 7.13): not in the lesson.
- Scalar LQR (D5), observer gain values, companion-form gains: spoilers (see Examiner rule).

## Narration changes for the voice (Phonon, Preston)

- "B K", "L C", "P A" are never written as spaced capitals (they would be spoken
  "matrix B, K"); the narration says "B times K", "L times C".
- "gimballed nozzle" (final -ed risk) → "a swiveling nozzle".
- FBS is spoken "Feedback Systems".
- Changes after the take checks: "calls this a balance system" → "calls these balance
  systems"; "the pole at plus one" (heard "pull") → "the eigenvalue at plus one"; "turn the
  gains up" (heard "games") → "slowly turn up the feedback"; the controllability block was
  reworded three times for a 70 ms hiccup (final: "Put B first, then A times B, then A squared
  times B, and so on, n columns in all"); "better conditioned" (-ed dropped) → "better
  numerical conditioning"; "Feedback Systems shows the same" ("system") → "The book shows the
  same"; "y minus r" (heard "yr") → "the output minus the reference" (twice); "Faster. Effort
  is …" (heard "f four") → "Faster. Now effort is …"; "pole placement" in the last block
  (heard "pull") → "the placement of the poles"; "Try any gain" ("game") → "Try any K"; "times
  P. P solves" → "times P. And P solves".
- Two consecutive key blocks in chapter 2 were merged (a 1.4 s gap between them).

## Changes after the independent claim check (L3_state_feedback.verification.md)

- #4: "so sensor noise is not amplified" → "so high frequency sensor noise is amplified much less".
- #15: "n columns in all" → "and so on. With one input, that is one column per state." The block
  opening is now "Here is the test. Build the controllability matrix." (a 30 ms hiccup with
  "To test it").
- #26: "For a reachable system with Q positive definite, …"; screen "reachable, Q > 0: one
  stabilizing P > 0" (FBS pp. 7-28–7-29).
- #32: cite FBS §14.5, pp. 14-20–14-21 added to "Pole placement gives no such promise".
- #47 (WRONG): recap thumbnail 2 caption "rank W_c < n: stuck" (matches the stuck pole); recap
  sentence "at least sixty degrees".
- Layout: "peak u: ×8.5" moved below the t label; "A − LC" now sits beside its pole on the
  s-plane; the R = 1 curves are drawn from the start of their block.

- Coordinator frame check: s-plane tick labels "−1"/"+1" moved clear of their markers; the two
  red disturbance curves are labelled "push d" and "push 2d", with the legend "red: state
  feedback, no z" above the plot; "A − LC" has a clear gap to its marker. No narration change.

## Audit result (final render)

Rendered 8.7 min (521.8 s, final render after the label fixes), 48 say blocks, 1,350 words, 31 citations; title card "about
8 minutes". Visual findings: 0. Narration style warnings: 0. Take check: one block without
a clean take, "Ackermann's" → "Ackerman's" (the recogniser's spelling of the name; heard
correctly in the listen check). Clip audit and full-track audit: 2 items each, "balance
systems" → "balanced" and "Ackermann's" → "Ackerman's" (recogniser ambiguities); peak 0.864,
no clipping, clicks or overlaps. Long silences: only the three prediction pauses (1:51,
3:44, 4:49) and the three quick-check pauses (2:55, 6:23, 7:29).

Listen check of the changed blocks (faster-whisper small.en): all transcribed as written
("amplified much less", "one column per state", "Q positive definite", "no such promise",
"at least sixty degrees"). Earlier listen check: Riccati, Bryson's, reachability,
controllability, observable, duality, separation principle, LQR, LQG, swiveling: correct.
No new PHONON_RESPELL entry needed.

Frame review: a frame at the end of every block (renders 1 and 3), 1 frame/s over the pole
path and the moving pole, and the changed slides again in the final render.
