# Verification v1: m05.L4 "Tuning, consistency and smoothing"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m05/L4_consistency.py (47 `say` blocks; 35 cited, 12 uncited). Render checked: lectures_v4/m05/L4.mp4 (495.5 s), its .json written after the last change to the .py file.
Claims table lectures/m05/L4_consistency.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES (rendered by the verifier): NFBP pp. 3, 4, 6, 27, 33, 34, 41, 42, 43, 44, 45, 93, 95; Chen 2018 pp. 2, 3; Chen 2023 pp. 6, 7; Åström & Murray pp. 8-2, 8-3; M&C pp. 213, 246, 435, 450, 454, 463, 468.
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad vm05L4/chk.py: own constant-velocity tracker with the analytic Q_d = q[[1/3, 1/2], [1/2, 1]], own Kalman filter, own NEES; same seeds as the lecture plus one other seed for robustness): NEES of the chapter-1 error 2.33 (inside the 2σ ellipse, NEES < 4) and 9.33 for P/4 (outside), ratio 4.000; mean of 4000 χ²₂ samples (seed 4) 1.9696 → 1.97; band [χ²₀.₀₂₅(200), χ²₀.₉₇₅(200)]/100 = [1.6273, 2.4106] → 1.63, 2.41; 100 runs × 50 steps (seed 7): right Q inside at 50 of 51 steps (one step above, k = 13), Q/4 above at every step from k = 5 (49 of 51 above), 4Q below at every step from k = 5 (48 of 51 below); seed 12345: 49/51 inside, 48 above, 45 below (same picture); one 600-step run (seed 3): time-averaged NIS 0.957 → 0.96, autocorrelation lags 1–8 all within ±2/√550 = ±0.085 (max 0.055), Q/100: 0.857 at lag 1, all ≥ 0.40; divergence run (seed 40): Q/1000 max |error| 11.28 (> 10), 2σ at the end 0.726 (< 1), outside its band at 85 % of steps, right Q outside at 2 %; F = σ⁻²(I − bbᵀ) with σ = 0.5: eigenvalues 0, 4, 4, Fb = 0; after 20 measurements σ across b 0.111, σ about b 1.000, with q = 0.02: 1.183 (= √1.4); fading-memory weights (scalar random walk): right q oldest 5e-5, newest 0.27; q = 1e-4: flat 0.033–0.034. Smoother: not re-implemented; the band ordering on screen matches M&C p. 468 and the lecture's own asserts.
Conventions: the lecture follows lessons/m05/L4_consistency.md: e = x − x̂, ε = eᵀP⁻¹e, ν = z − Hx̂⁻ with covariance S, 𝒪 = [H; HF; …; HF^{n−1}], RTS gain C_k with P^s_k = P^+_k + C_k(P^s_{k+1} − P^-_{k+1})C_kᵀ (equal to M&C Eq. 12.139c; M&C write 𝒦_k, Φ_k). Chen 2018 defines the innovation with the opposite sign (ẑ − z, no effect on NIS). One clash: on screen F is both the state transition matrix (𝒪, C_k) and M&C's Fisher information (Eq. 5.140), see below.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to the last lesson of Module five. Here is a real case from NASA's navigation best practice report" | CONFIRMED | NFBP §4.1 pp. 33–34: in the early seventies, "in anticipation of Shuttle flights", it was noted that with large state errors and very precise measurements the standard EKF lets the error covariance decrease more rapidly than the actual errors, and the EKF "begins to ignore new measurements". Screen text and the labelled sketch match | none |
| 2 | "Their fix is called underweighting" | CONFIRMED | NFBP p. 33: underweighting introduced by Lear for the Space Shuttle navigation system; it "successfully flew on the Space Shuttle and on Orion Exploration Flight Test 1"; p. 34: introduced to slow the covariance convergence. Chen 2018 p. 2: consistency makes the filter "aware" of how wrong it could be | none |
| 3 | "This is Module five, lesson four" | OK-uncited | course map; lessons/m06/L1_ekf.md tests EKF consistency with NEES. "F and Q": Lesson 3 and its lecture write Φ and Q_d (the next block shows Φ) | none (optional: "gave you Phi and Q d") |
| 4 | "First, a short look back. One step of physics is one matrix exponential, Phi" | CONFIRMED | M&C p. 435 Eq. (12.47a) Φ ≡ e^{FΔt} (M&C's F = course A); NFBP p. 6 Eq. (1.42); §5.2.1 p. 43 random walk; §5.2.4 p. 45 first-order Gauss–Markov | none (audio: see listen check) |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Every filter gives you two things. An estimate, and its covariance P" | CONFIRMED | Chen 2018 p. 2 Eqs. (11)–(12): unbiased errors, E[eeᵀ] = P; "lands inside it about as often as P promises" is the plain reading of Eq. (12) | none |
| 8 | "Before I show it. Two filters make the same error" | OK-uncited | question | none |
| 9 | "The small one. The normalized estimation error squared, NEES" | CONFIRMED | Chen 2023 p. 6 Eq. (7) ε = eᵀP⁻¹e, e = x − x̂; computed ratio 4 for P/4 | none |
| 10 | "Here is why that number is useful. Squeeze the ellipse into a round circle" | UNSUPPORTED (condition missing) | Chen 2023 p. 6 Eqs. (9)–(10): b = P^{−1/2}e, ε = bᵀb = Σ b_i²: CONFIRMED. But b is zero-mean with identity covariance (standard normal, independent) only "since the filter is tuned", i.e. when P is the true error covariance of a Gaussian error. The sentence states it for any filter | "When P is honest, the error becomes a vector of independent standard normal numbers." |
| 11 | "A sum of n squared standard normal numbers has a chi square distribution" | CONFIRMED | Chen 2023 p. 6 Eqs. (10)–(11): ε is χ² with n_x degrees of freedom, E[ε] ≈ n_x. Histogram fits χ²₂ (computed) | none (timing: see layout) |
| 12 | "In plain words, when P is honest, the NEES of a two state filter scatters around two" | OK-uncited | restates #11; sample mean 1.97 computed | none |
| 13 | "NEES needs the true state. So you use it in simulation" | CONFIRMED | Chen 2023 p. 6 (needs the true state: simulation or an external validation system), p. 7 Eq. (12): N Monte Carlo runs, average at each time step; Chen 2018 p. 2: N independent instances | none |
| 14 | "The average still scatters a little. So you set a band" | CONFIRMED | Chen 2018 p. 3 and Chen 2023 p. 7 Eq. (14): bounds from χ² tests for a Type I error rate α, consistent if the average is inside with probability 100(1 − α); band 1.63–2.41 computed | none |
| 15 | "Our filter with the right Q stays inside the band at almost every step" | CONFIRMED | computed 50 of 51 steps; Chen 2018 p. 3 | none |
| 16 | "Before I show it. Your Q is four times too small" | OK-uncited | question | none |
| 17 | "Above the band. The filter's P is too small for its real errors" | CONFIRMED | Chen 2023 p. 7, Chen 2018 p. 3: above the upper bound = "optimistic" ("overconfident"), covariance too small relative to the true values; computed | none |
| 18 | "Now make Q four times too large. The average falls below the band" | CONFIRMED | same pages: below = "pessimistic" ("underconfident"), covariance too large; computed | none |
| 19 | "Above the band, the filter trusts itself too much" (key) | CONFIRMED | Chen 2023 p. 7 (over-/underconfident); NFBP p. 27 ("overly optimistic", "filter smugness") | none |
| 20 | "On a real flight, you never know the true state" | UNSUPPORTED ("never") | Chen 2023 p. 6: NEES can only be computed in simulation "or in situations where an external validation system is being used"; NIS needs no ground truth: CONFIRMED. Eq. (8), NFBP p. 93 Eqs. (9.1)–(9.2): CONFIRMED. "never" excludes the validation-system case that the source names | "On a real flight, you usually do not know the true state." |
| 21 | "For a consistent filter, it is chi square with m degrees of freedom" | CONFIRMED | Chen 2023 p. 6 (NIS χ² with n_z dof); NFBP p. 93 (dof = number of measurements); Chen 2018 p. 2 (online with real sensor data logs) and footnote 1 (ergodicity); NIS 0.96 computed | none |
| 22 | "NASA's report uses the same number to edit outliers" | CONFIRMED | NFBP p. 93: m_r² = rᵀW⁻¹r compared with a χ² value to edit outlying measurements; for an EKF "editing is essential" | none |
| 23 | "There is a second test. For a consistent filter, the innovations are white" | CONFIRMED | Chen 2018 p. 2 Eqs. (13)–(15) | none |
| 24 | "Time for a quick check. Your Q is far too small" | OK-uncited | question | none |
| 25 | "They are not. Let's compute the autocorrelation of six hundred innovations" | OK-uncited | computed (see above) | none |
| 26 | "NIS and whiteness need no truth" (key) | CONFIRMED | Chen 2023 p. 6; Chen 2018 p. 2 (NIS online on real data logs; Eq. 15 holds "for any set of measurement data logs") | none |
| 27 | "Why does a small Q hurt so much? Process noise gives the filter a fading memory" | CONFIRMED | M&C p. 463: process noise compensates for model inaccuracy and "gives the filter a fading memory"; each observation has a gradually diminishing effect | none |
| 28 | "With Q too small, P shrinks too fast" | CONFIRMED | M&C p. 454: as the covariance decreases, more weight on the previous estimate, less residual correction; sentence 1 follows from P⁻ = FPFᵀ + Q (Lesson 2) | none |
| 29 | "Let's simulate it with a Q a thousand times too small" | CONFIRMED | computed (11.3 m, 0.73 m); M&C p. 450: filters "may be prone to divergence problems" | none |
| 30 | "A second cause is a state that the measurements cannot see" | UNSUPPORTED (sentence 1) | NFBP p. 4 Eq. (1.25) (LTI test, written "> 0") and Åström & Murray p. 8-3 Thm. 8.1 (iff full rank, continuous time): sentences 2–3 CONFIRMED. No cited page says that an unobservable state causes divergence: NFBP pp. 3–4 say only that a globally observable linear system cannot fail to converge; p. 27 makes the covariance optimistic only when the filter ignores such a parameter's uncertainty; pp. 42–44 say the variance stays or grows. The lecture's own picture (#34) shows an honest, growing σ, not divergence | "A second problem is a state that the measurements cannot see." |
| 31 | "Each block row says what a later measurement tells you" | CONFIRMED | Åström & Murray p. 8-3 Eq. (8.3) (rows = output derivatives; the discrete reading z_{k+j} = HF^j x_k is direct algebra) and the proof of Thm. 8.1 (null-space initial state → zero output) | none |
| 32 | "Time for a quick check. You measure a single direction" | OK-uncited | question | none |
| 33 | "The rotation about that direction itself" | CONFIRMED | M&C p. 213 Eq. (5.140): eigenvalues 0, σ⁻², σ⁻²; the zero eigenvalue's eigenvector is along b; rotations about it are unknown (computed) | screen symbol, see below |
| 34 | "Let's compute the sigma of the filter" | CONFIRMED | computed; M&C p. 213 (no information along b); NFBP §5.1.1 p. 42 (random constant: covariance constant), §5.2.1 pp. 43–44 (random walk: variance infinite as t → ∞, named for an unobservable bias) | none |
| 35 | "Divergence hides behind a small P" (key) | CONFIRMED | NFBP p. 27 (overly optimistic covariance), p. 34; p. 44 | none |
| 36 | "After a flight, you have all the data" | CONFIRMED | M&C p. 468 (fixed-interval smoother uses the whole interval); Chen 2018 p. 2 Eq. (1) | none |
| 37 | "The RTS smoother runs the Kalman filter forward" | CONFIRMED | M&C p. 468 Eq. (12.138): forward by the Kalman filter, backward initialised with the final forward estimates; storage of forward estimates required; NFBP p. 95 | none |
| 38 | "Each step back corrects the filter estimate" | CONFIRMED | M&C p. 468 Eqs. (12.139a)–(12.139c); screen equations = lesson form, equal to M&C | none (audio: see listen check) |
| 39 | "Before I show it. Where does the smoother help the least?" | OK-uncited | question | none |
| 40 | "At the end. There it has no later data" | CONFIRMED | M&C p. 468 Eq. (12.138) (start = final filter values); smoothed covariance "always less" than the forward one; narrower band computed in the lecture | none |
| 41 | "Ground analysts use smoothers to reconstruct trajectories" | CONFIRMED | NFBP p. 95 (trajectory reconstruction by ground-based analysts; aid to tuning a filter with flight data); M&C §6.2.2 p. 246 (gyro calibration Kalman smoother); M&C p. 468 (not for real-time application) | none |
| 42 | "One more note. NASA's report warns that the RTS form can have numerical problems" | CONFIRMED | NFBP p. 95: numerical difficulties can "sometimes" arise in the RTS smoother; the Fraser–Potter form avoids them and "is generally to be preferred" | none |
| 43 | "The filter uses the past. The smoother uses all the data" (key) | CONFIRMED | M&C p. 468 | none |
| 44 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 45 | "NEES measures the error in units of P" (recap, key) | CONFIRMED | repeats #9, #14, #17, #18 | none for content (audio: see listen check) |
| 46 | "NIS and whiteness work on real data. A small Q and unobservable states cause divergence" (recap, key) | UNSUPPORTED (sentence 2) | as #30: "unobservable states cause divergence" is in no cited page; sentence 1 and 3 CONFIRMED (#26, #43) | "NIS and whiteness work on real data. A small Q causes divergence, and an unobservable state is never learned. And the smoother uses all the data." |
| 47 | "Next, open the lesson notebook" | OK-uncited | instruction; the four functions (nees, chi2_bounds, observability_matrix, rts_smoother), `gnclab check m05.L4` and D7 match the lesson | none |

## Counts (47 blocks)

- CONFIRMED: 31 (1, 2, 4, 7, 9, 11, 13, 14, 15, 17, 18, 19, 21, 22, 23, 26, 27, 28, 29, 31, 33, 34, 35, 36, 37, 38, 40, 41, 42, 43, 45)
- WRONG: 0
- UNSUPPORTED: 4 (#10 standard normal without "when P is honest"; #20 "never know the true state"; #30 "a second cause" of divergence; #46 "unobservable states cause divergence")
- OK-uncited: 12 (3, 5, 6, 8, 12, 16, 24, 25, 32, 39, 44, 47)

Total 31 + 0 + 4 + 12 = 47.

## On-screen formulas and numbers

All correct: ε = eᵀP⁻¹e, e = x − x̂ (Chen 2023 Eq. 7); "P four times smaller: ε four times larger" (computed); b = P^{−1/2}e, ε = bᵀb = Σ b_i² (Eqs. 9–10); "χ² with n degrees of freedom", "mean = n", sample mean 1.97; band 1.63 / 2.41 for n = 2, M = 100; ν = z − Hx̂⁻, NIS = νᵀS⁻¹ν, ±2√S; "χ² with m degrees of freedom", 0.96 (m = 1); E[ν_kν_jᵀ] = δ_jk S_k (Chen 2018 Eq. 15); "errors > 10 m", "band < 1 m"; 𝒪 = [H; HF; HF²; ⋮; HF^{n−1}], observable ⇔ rank 𝒪 = n, 𝒪v = 0, z_k, z_{k+1}, z_{k+2} beside the rows; C_k = P⁺_kFᵀ(P⁻_{k+1})⁻¹, x̂ˢ_k = x̂⁺_k + C_k(x̂ˢ_{k+1} − x̂⁻_{k+1}), Pˢ_k = P⁺_k + C_k(Pˢ_{k+1} − P⁻_{k+1})C_kᵀ, x̂ˢ_N = x̂⁺_N, Pˢ_N = P⁺_N (M&C Eqs. 12.138–12.139); recap Φ = e^{AΔt}.

Required (symbol clash, 347–361 s): "F = σ⁻²(I₃ − b bᵀ)" uses F for M&C's Fisher information, while the same chapter (𝒪 at 312–338 s) and chapter 5 (C_k) use F for the state transition matrix. A learner can read it as the transition matrix. Change the label to "information: σ⁻²(I₃ − b bᵀ)" (or 𝓕 with the word "information").

## Frame review (end frame of every block, contact sheets; full 1920×1080 crops where needed)

- 144.5 s: unplanned 1.4 s silence after #11. The histogram bars (1.8 s) and the χ²₂ curve (1.2 s) start at sentence 3 and run past the narration; the curve is drawn in the silence. Shorten the two animations (one play of about 1.6 s) so they end inside the block.
- 477.0 s: unplanned 1.4 s silence between recap blocks #45 and #46. Merge the two recap blocks (lesson learned).
- 198–213 s: the label "1.63" sits about 15 px right of the end of the blue 4Q curve and at its height; it reads as the value of that curve. Move the band numbers to the left of the y axis, or put "1.63" below the band's left end.
- 465–487 s (recap thumbnail 2, "the 95 % band"): the green band is about 20 px tall and almost hidden under the yellow curve; on a phone the band that the key sentence names is not visible. Make the thumbnail band taller (larger ky) or draw its edges.
- 419–429 s (minor): the filter's blue error line lies under the semi-transparent yellow smoother band and shows green, so it no longer matches the blue legend entry. Draw the error lines after both bands.
- 285–299 s (optional): the bars are computed (scalar random walk), but the caption says "(sketch)"; "(scalar example)" is more accurate.
- No overlaps, clipped text or empty frames otherwise; all chapter visuals match the narration at the block ends. Cube, b arrow and rotation arc (338–361 s) clear of the labels.

## Listen check (faster-whisper small.en on each block clip of the mp4)

- "chi square" heard as "chi-square" / "chi square" in #5, #14, #21, #22, #45 and "chi-squared" in #11 (recogniser spelling after "n squared"; "chi" correct in all six). No respelling needed.
- Heard correctly: NEES, NIS, underweighting, Orion, Monte Carlo, autocorrelation, overconfident, pessimistic, eigenvalue, observable, Gauss Markov, RTS, Fraser and Potter. "Crassidis" heard "Crassides" (known). Q as "cue"/"queue", "Q too small" as "Q2 small": recogniser spellings.
- #4 (word timing): "Phi" gets almost no duration and joins the next sentence ("…exponential. Phi QD is the noise…"). Reword: "One step of physics is Phi, one matrix exponential."
- #38: "A gain C k multiplies" is heard "Again, C K multiplies". Reword: "The gain C k multiplies…".
- #45: no pause after the one-letter sentence end; heard "in units of PA consistent filter". Reword: "NEES measures the error in units of the ellipse. A consistent filter…" (as in #9).

## Examiner rule (drills g_nees_2d, g_nees_dof, g_obs_rank, g_riccati, g_rts_scalar; derivation D7)

No spoiler found. No NEES value of a given error and covariance is shown (only the ratio 4). The degrees of freedom of the SUM of NEES over runs is not said; "mean = n" (the answer of the average-NEES variant of g_nees_dof) is the lesson's own Read statement ("Its mean is n"), so it is at lesson level. No rank of any _OBS_CASES item; the attitude example is not a drill case. No Riccati equation, steady-state variance or gain (fading-memory bars carry no numbers). RTS equations as in the lesson Read section, no scalar step with numbers. The lecture answers "Check yourself" 1 and, through the attitude example, 3 at the level of the Read section; these are not drill items.

## Claims table

Row count 35 = 35 cited blocks. Update with the lecture: row 6 (#10, add the tuned-filter condition), row 14 (#20, "usually"), row 22 (#30: the sources support the rank test, not "second cause of divergence"), row 35 (#46). The table's note that the lesson cites Chen 2018 Eq. (20) for χ²_{Mn} is correct. Lesson remark for the owner: lessons/m05/L4_consistency.md also says "A second cause: a state that the measurements cannot see" under "Divergence" and the objective "Recognise divergence … from unobservable states" without a source for the divergence link.

## Optional points

- #3: "Lesson three gave you Phi and Q d" matches Lesson 3 and the recap screen.
- #29: the tracker has no units in the lesson; "meters" is the lecture's choice (harmless).
- #43: M&C say the smoothed covariance is "always less"; the lecture shows equality at the last step (#40), so "smaller" is fine as stated.

## Source audit fixes (2026-12-15)

- Key block after the Fraser–Potter note (#43, sources row 33): "The smoother
  uses all the data, and its covariance is smaller." → "The smoother uses all
  the data. Its covariance is never larger than the filter's, and equal at
  the last step." Screen line 2 "smoother: all the data, a smaller
  covariance" → two lines "smoother: all the data, a covariance no larger," /
  "equal at the last step" (the second line fades in with the third
  sentence). Source: M&C p. 468, Eqs. (12.138b), (12.139c) (page text read);
  agrees with the fixed lesson m05 L4. The three lines are scaled to the
  content width (font about 39, above the 30 minimum). Check the frame of
  this key block (last block before the recap).

