# m05.L4 — Tuning, consistency and smoothing: claims table

Lecture source: `lectures/m05/L4_consistency.py` (five ideas, each with a
prediction pause or a quick check; recap as a picture montage; layout,
helpers and colours from the approved M01 lectures and M05 L1–L3).

Keys: **M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude
Determination and Control*, Springer 2014. **NFBP** = J. R. Carpenter,
C. N. D'Souza (eds.), "Navigation Filter Best Practices",
NASA/TP-2018-219822, 2018 (NTRS 20180003657; PDF in `$S/open/nfbp/`;
printed page = PDF page − 18). **Chen 2018** = Z. Chen, C. Heckman,
S. Julier, N. Ahmed, "Weak in the NEES?: Auto-tuning Kalman Filters with
Bayesian Optimization", arXiv:1807.08855 (PDF in `$S/open/chen2018/`;
printed page = PDF page). **Chen 2023** = Z. Chen, H. Biggie, N. Ahmed,
S. Julier, C. Heckman, "Kalman Filter Auto-tuning through Enforcing
Chi-Squared Normalized Error Distributions with Bayesian Optimization",
arXiv:2306.07225v1 (PDF in `$S/open/chen2023/`; printed page = PDF page).
**Åström & Murray** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd
ed., Ch. 8 "Output Feedback" (chapter PDF from fbswiki.org, version of
2020-07-25, in `$S/open/fbs/`; pages 8-1 ff.). Pages are printed page
numbers. "Page image" means that I read the passage or equation from a
rendered image of the page, not from the text layer. Page images read in
this session: M&C pp. 213, 246, 450, 454, 463, 468; NFBP pp. 4, 27, 33,
34, 42, 93, 95; Chen 2018 pp. 2, 3; Chen 2023 pp. 6, 7; Åström & Murray pp. 8-2, 8-3. Text layer read: M&C
pp. 2, 450, 453–454, 463–468; NFBP pp. 4, 17, 27, 33–34, 41–44, 93–96;
Chen 2018 pp. 1–3; Chen 2023 pp. 1–8; Åström & Murray pp. 8-1 to 8-4.

**Notation (lesson versus sources).** The lecture follows the lesson:
e_k = x_k − x̂_k, NEES ε = eᵀP⁻¹e, innovation ν = z − Hx̂⁻ with covariance
S, NIS = νᵀS⁻¹ν, observability matrix 𝒪 = [H; HF; …; HF^{n−1}], RTS gain
C_k. Chen 2018/2023 write e_{x,k} = x_k − x̂_{k|k}, ε_{x,k} (NEES), e_{z,k},
S_{k|k−1}, ε_{z,k} (NIS); Chen 2018 defines the innovation with the
opposite sign (ẑ − z), which does not change NIS. NFBP §9.1 writes r for
the innovation, W = HPHᵀ + R for S and m_r² for NIS (Eqs. 9.1–9.2); NFBP
Eq. (1.25) writes W = [H; HΦ; …; HΦ^{n−1}] > 0 (Φ = the lesson's F).
Åström & Murray write W_o = [C; CA; …; CA^{n−1}] (continuous time).
M&C write 𝒦_k for C_k, Φ_k for F, and the smoothed covariance as
P^+_k − 𝒦_k(P^-_{k+1} − P_{s_{k+1}})𝒦_kᵀ (Eq. 12.139c); the lecture shows
the lesson's equivalent form P^+_k + C_k(P^s_{k+1} − P^-_{k+1})C_kᵀ.
M&C Eq. (5.140) writes the information matrix of one vector observation
as F = σ⁻²[I₃ − b(b)ᵀ] (F is M&C's symbol for the Fisher information).
On screen the matrix is labelled "information: σ⁻²(I₃ − b bᵀ)" without the
letter F, because the same chapter uses F for the state transition matrix.

**Examiner rule.** The lecture never computes a NEES value from a given
error and covariance (drill `g_nees_2d`): the error and ellipse pictures
have no numbers, and only the ratio is shown ("P four times smaller: ε four
times larger", asserted). It never gives the degrees of freedom of the SUM
of NEES over runs (drill `g_nees_dof`); it shows the lesson's own 95 % band
[1.63, 2.41] for n = 2, M = 100 and the lesson's statement "mean n". It
states no rank for any of the drill's observability cases (`g_obs_rank`):
the example is attitude from one measured vector (M&C §5.6.1), shown with
the information matrix, not a rank count; "absolute position from velocity
only" (the lesson's example, a drill case) is not mentioned. It shows no
steady-state Riccati equation, variance or gain (derivation D7, drill
`g_riccati`): the fading-memory bars (a scalar random walk) carry no
numbers and no axis values. It works no scalar RTS step with numbers
(`g_rts_scalar`); the RTS equations appear as in the lesson's Read section.
The mis-tuned filters use Q/4 and 4Q, not a case with average NEES 10
("Check yourself" 2); "Check yourself" 1 (NEES or NIS on flight data) is
answered as the Read section states it ("NIS needs no truth"); question 3
is not worked as such. The lecture does not say how the grader checks the
smoother. In the scene code the smoothed track is computed by conditioning
the joint Gaussian of the track on all measurements (no RTS recursion in
the file); the forward filter is the Lesson 2 filter. It names D7, the
notebook and `gnclab check m05.L4`.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | In the early seventies, in anticipation of Shuttle flights, it was noted that with large state errors and very precise measurements the standard EKF lets the error covariance decrease more rapidly than the actual errors; the EKF then begins to ignore new measurements even when the residual is large. | NFBP §4.1, pp. 33–34 | page images |
| 2 | Underweighting was introduced to slow the covariance convergence (overly optimistic covariance); it flew on the Space Shuttle and on Orion Exploration Flight Test 1. A consistent filter is "aware" of how wrong it could actually be. | NFBP §4.1, pp. 33–34; Chen 2018 §II.B, p. 2 | page images |
| 3 | Recap of lesson 3: Φ = e^{AΔt}; Q_d = the noise integrated through the dynamics; bias models random walk and first-order Gauss–Markov. | M&C §12.1.3, p. 435, Eq. (12.47a); NFBP Eq. (1.42), p. 6; §5.2.1, p. 43; §5.2.4, p. 45 | as in the L3 sources (page images there) |
| 4 | A filter gives an estimate and its covariance P; a consistent filter has unbiased errors whose covariance equals P ("the true state lands inside the ellipse about as often as P promises"). | Chen 2018 §II.A, p. 2, Eqs. (11)–(12) | page image |
| 5 | NEES ε = eᵀP⁻¹e with e = x − x̂; the same error inside a smaller ellipse gives a larger NEES. | Chen 2023 §III.A, p. 6, Eq. (7); numeric (P/4 → 4 × NEES, asserted) | page image; numeric |
| 6 | Whitening: b = P^{−1/2}e; when P is honest (the filter is tuned, P is the true error covariance of a Gaussian error), b is zero-mean with identity covariance (independent standard normal components); ε = bᵀb = Σ b_i². Narration: "When P is honest, the error becomes a vector of independent standard normal numbers." | Chen 2023 §III.A, p. 6, Eqs. (9)–(10) | page image; numeric (300-point cloud becomes round; ε = bᵀb asserted) |
| 7 | Hence ε is χ² with n degrees of freedom, mean n. | Chen 2023 §III.A, p. 6, Eqs. (10)–(11) | page image; numeric (4000 samples, mean 1.97, histogram fits χ²₂ within 0.03) |
| 8 | NEES needs the true state: simulation (or an external validation system); N Monte Carlo runs, the NEES averaged at each time step. | Chen 2023 §III.A–B, pp. 6–7, Eq. (12) | page images |
| 9 | Given a Type I error rate α, the χ² tests give lower and upper bounds; the tuning is consistent if the average lies inside with probability 100(1 − α) at each time. Band for n = 2, M = 100, α = 0.05: [1.63, 2.41]. | Chen 2018 §II.B, p. 3, Eq. (20) and the test after it; Chen 2023 §III.B, p. 7, Eq. (14); numeric (scipy.stats.chi2, as the lesson) | page images; numeric |
| 10 | The filter with the right Q stays inside the band at almost every step. | Chen 2018 §II.B, p. 3 (what consistency predicts); numeric (100 runs × 50 steps: 50 of 51 steps inside) | page image; numeric |
| 11 | Average above the upper bound: the filter is "optimistic" ("overconfident"), its covariance too small relative to the true values. | Chen 2023 §III.B, p. 7; Chen 2018 §II.B, p. 3 | page images |
| 12 | Below the lower bound: "pessimistic" ("underconfident"), covariance too large. | Chen 2023 §III.B, p. 7; Chen 2018 §II.B, p. 3 | as 11 |
| 13 | Key: above the band the filter trusts itself too much, below too little. | Chen 2023 §III.B, p. 7; NFBP §2.3.2, p. 27 (overly optimistic covariance, "filter smugness") | as 11; page image |
| 14 | On a real flight you usually do not know the true state (NEES needs simulation or an external validation system, Chen 2023 p. 6). NIS = νᵀS⁻¹ν, ν the innovation (measurement minus its prediction) with covariance S. | Chen 2023 §III.A, p. 6, Eq. (8); NFBP §9.1, p. 93, Eqs. (9.1)–(9.2) | page images |
| 15 | For a consistent filter NIS is χ² with m (number of measurements) degrees of freedom; it needs no ground truth, so it works on real sensor logs; online tests on one long run exploit ergodicity (average over time). | Chen 2023 §III.A, p. 6; Chen 2018 §II.B, p. 2 and footnote 1; NFBP §9.1, p. 93 | page images |
| 16 | The same statistic is compared with a χ² value to edit outlying measurements; for an EKF this editing is essential. | NFBP §9.1, p. 93, Eq. (9.2) | page image |
| 17 | For a consistent filter the innovations are white: E[ν_k ν_jᵀ] = δ_jk S_k (uncorrelated between steps). | Chen 2018 §II.A, p. 2, Eqs. (13)–(15) | page image |
| 18 | Key: NIS and whiteness need no truth, so they are the tests on real data. | Chen 2023 §III.A, p. 6; Chen 2018 §II.B, p. 2 | page images |
| 19 | Process noise compensates for model errors and gives the filter a fading memory: each observation has a gradually diminishing effect. | M&C §12.3.7, p. 463 | page image |
| 20 | As the covariance decreases, more weight is placed on the previous estimate and less on the residual (new data). | M&C §12.3.3, p. 454; NFBP §2.3.2, p. 27 | page images |
| 21 | Too small a Q: the real errors grow beyond what P claims (overly optimistic covariance); filters may be prone to divergence. | NFBP §2.3.2, p. 27; §4.1, p. 34; M&C §12.3.1, p. 450; numeric (Q/1000: errors up to 11.3 m, 2σ band 0.73 m at the end) | page images; numeric |
| 22 | "A second problem is a state that the measurements cannot see" (no source says an unobservable state causes divergence; the claim is only that such a state is not determined, rows 23–25). For a time-invariant model, observability test with [H; HΦ; …; HΦ^{n−1}]; a linear system is observable if and only if the observability matrix has full rank (n). | NFBP §1.1.3, p. 4, Eq. (1.25); Åström & Murray §8.1, p. 8-3, Eq. (8.4), Thm. 8.1 | page images |
| 23 | Each block row gives what a later output (derivative) says about the state; a vector in the null space as initial state gives zero output for all time, so it cannot be determined. | Åström & Murray §8.1, p. 8-3, Eq. (8.3) and the proof of Thm. 8.1 | page image |
| 24 | One vector observation: information matrix σ⁻²[I₃ − b bᵀ] (M&C's F); eigenvalues 0, σ⁻², σ⁻²; the zero eigenvalue's eigenvector is along b: rotations about the measured vector are not observable. | M&C §5.6.1, p. 213, Eq. (5.140) | page image; numeric (eigenvalues asserted) |
| 25 | σ across b shrinks with each measurement; about b, a random constant keeps its initial variance; with process noise (random walk) it grows without bound. | M&C §5.6.1, p. 213 (information along b is zero); NFBP §5.1.1, pp. 41–42 (random constant: unconditional covariance constant); §5.2.1, pp. 43–44 (random walk: variance becomes infinite, e.g. if unobservable); numeric | page images; numeric |
| 26 | Key: divergence hides behind a small P; check Q and what the sensors can see. | NFBP §2.3.2, p. 27; §5.2.1, p. 44 | page images |
| 27 | The filter estimate at k uses data up to k; a fixed-interval smoother uses the whole interval of observations and estimates the interior points. | M&C §12.3.7.3, p. 468 | page image |
| 28 | RTS: forward Kalman filter, then backward in time, initialized with the final forward estimate; storage of the forward estimates required. | M&C §12.3.7.3, p. 468, Eq. (12.138); NFBP Ch. 10, p. 95 | page images |
| 29 | Backward step with gain C_k (𝒦_k): x̂^s_k = x̂^+_k + C_k(x̂^s_{k+1} − x̂^-_{k+1}); covariance in the same pattern. | M&C §12.3.7.3, p. 468, Eqs. (12.139a)–(12.139c) | page image |
| 30 | At the last step the smoother equals the filter; elsewhere the smoothed covariance is smaller. | M&C §12.3.7.3, p. 468, Eq. (12.138) and the text after Eq. (12.139); numeric (2σ band narrower at every interior step, equal at N) | page image; numeric |
| 31 | Uses: trajectory reconstruction by ground analysts, aid to filter tuning with flight data; M&C's gyro calibration with a smoother; smoothing cannot be implemented for real-time application. | NFBP Ch. 10, p. 95; M&C §6.2.2, p. 246; §12.3.7.3, p. 468 | page images |
| 32 | NFBP: numerical difficulties can arise in the RTS smoother; the Fraser–Potter form avoids them and is generally preferred. | NFBP Ch. 10, p. 95 | page image |
| 33 | Key: the filter uses the past; the smoother uses all the data; its covariance is never larger than the filter's, and equal at the last step. | M&C §12.3.7.3, p. 468, Eqs. (12.138b)–(12.139) (Pˢ_N = P⁺_N; Pˢ_k = P⁺_k − K_k(P⁻_{k+1} − Pˢ_{k+1})K_kᵀ) and the text after Eq. (12.139) | page image |
| 34 | Recap (key, one block with row 35): NEES in units of the ellipse (of P); consistent inside the band; above overconfident, below pessimistic. | Chen 2023 §III.A–B, pp. 6–7, Eqs. (7)–(14) | as above |
| 35 | Recap (key, same block as row 34): NIS and whiteness on real data; a small Q causes divergence, and an unobservable state is never learned (rows 21, 24–25); the smoother uses all the data. | Chen 2018 §II.A, p. 2, Eq. (15); M&C pp. 454, 468; NFBP §2.3.2, p. 27 | as above |

## Computed on screen (no citation needed)

- Chapter 1: P = [[1.6, 0.7], [0.7, 0.9]], e = (1.25, −0.35): NEES inside the 2σ ellipse
  (below 4) for P and outside (above 4) for P/4; the ratio is exactly 4 (asserted; no NEES value
  on screen). 300 errors drawn from N(0, P) (seed 3), mapped with the symmetric P^{−1/2}: the sample
  covariance becomes I within 0.2 (asserted), ε = bᵀb for every point (asserted). 4000 NEES
  samples (seed 4): mean 1.97 (on screen), histogram (bin 0.5) within 0.03 of the χ²₂ density.
- Chapter 2: constant-velocity tracker as in the lesson notebook (Δt = 1 s, white acceleration of
  density q = 0.1, H = [1, 0], R = 1, P₀ = diag(10, 1)); Q_d from the lesson-3 integral by
  quadrature (never shown). 100 runs of 50 steps (seed 7); filters with the right Q, Q/4 and 4Q.
  Band [χ²₀.₀₂₅(200)/100, χ²₀.₉₇₅(200)/100] = [1.63, 2.41] (asserted, same as the lesson). Right Q:
  inside at 50 of 51 steps (> 90 % asserted). Q/4: above the band at every step from k = 5
  (asserted); 4Q: below at every step from k = 5 (asserted). Eight single-run traces drawn faintly
  (cut where they leave the plot).
- Chapter 3: one run of 600 steps (seed 3), the first 50 skipped. Time-averaged NIS 0.96 (m = 1,
  on screen). Autocorrelation of the normalized innovations at lags 1–8: right Q all inside
  ±2/√550 = ±0.085 (asserted); Q/100: 0.86 at lag 1, all above 0.35 (asserted). The outlier picture
  is a sketch.
- Chapter 4: fading memory: scalar random walk (q = 0.1, r = 1, p₀ = 10), weight of each of 30
  measurements in the last estimate (filter linearity); right Q: weights increase toward the newest
  (newest more than 10 × oldest); q = 10⁻⁴: flat within a factor 1.6 (asserted). Bars only, no
  numbers. Divergence: one run of 150 steps (seed 40); right Q: error outside its ±2σ band at
  fewer than 10 % of steps; Q/1000: outside at more than 90 % of steps after k = 20, maximum error
  11.3 m ("more than ten meters"), 2σ band 0.73 m at the end ("less than one meter"), error below
  3 m in the first 15 steps (all asserted). Attitude: b = (0, 0, 1), σ = 0.5, P₀ = I, 20
  measurements of information σ⁻²(I − bbᵀ); σ across b falls to below 0.15, σ about b stays 1;
  with a random walk q = 0.02 per step it grows as √(1 + qk) (asserted). The cube is a sketch.
- Chapter 5: one 50-step track (seed 12) of the same tracker. Smoothed track = conditional mean
  and covariance of the whole track given all 50 measurements (joint Gaussian); the filter equals
  the conditioning on z₁..z_k (checked at k = 1, 10, 25, 49, 50, to 10⁻⁸). The smoother's 2σ band
  is narrower at every interior step and equal at the end (asserted); its RMS position error on
  this track is smaller (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| intro sketch "real error", "filter's σ" (labelled sketch); "Space Shuttle navigation, extended Kalman filter: covariance shrinks faster than the real errors → new data ignored"; "fix: underweighting, flew on the Shuttle and on Orion Exploration Flight Test 1" | NFBP pp. 33–34 |
| "Every filter must know how wrong it can be." | Chen 2018 p. 2 ("aware" of how wrong it could actually be) |
| recap: `Φ = e^{AΔt}`, "Q_d: noise through the dynamics", random walk and Gauss–Markov traces | L3 sources (M&C Eq. 12.47a; NFBP Eq. 1.42, §5.2) |
| `x̂ and P`, `e = x − x̂`, "P (2σ)" | Chen 2023 p. 6 (e_{x,k} = x_k − x̂_{k|k}); Chen 2018 p. 2 |
| `ε = eᵀP⁻¹e`, "P four times smaller: ε four times larger" | Chen 2023 p. 6, Eq. (7); computed |
| `b = P^{−1/2} e`, "independent, standard normal", `ε = bᵀb = Σ b_i²` | Chen 2023 p. 6, Eqs. (9)–(10) |
| "χ² with n degrees of freedom", "mean = n", "4000 samples, n = 2", "sample mean: 1.97" | Chen 2023 p. 6, Eqs. (10)–(11); computed |
| "NEES needs the truth: simulation", "100 Monte Carlo runs", "average at each step" | Chen 2023 pp. 6–7, Eq. (12) |
| "95 % band", `n = 2, M = 100`, "from χ²", 1.63, 2.41 | Chen 2018 p. 3; Chen 2023 p. 7, Eq. (14); computed |
| "right Q: inside the band", "Q / 4: overconfident (optimistic)", "4 Q: pessimistic (underconfident)" | Chen 2023 p. 7; Chen 2018 p. 3; computed |
| `ν = z − Hx̂⁻`, `NIS = νᵀS⁻¹ν`, `±2√S` | Chen 2023 p. 6, Eq. (8); NFBP p. 93, Eqs. (9.1)–(9.2) |
| "χ² with m degrees of freedom", "no truth needed: flight data", "one long run: average over time", "600 steps: 0.96 (m = 1)" | Chen 2023 p. 6; Chen 2018 p. 2, footnote 1; computed |
| "outlier: NIS above the chi-square limit → edited out" | NFBP p. 93 |
| "second test: whiteness", `E[ν_k ν_jᵀ] = δ_jk S_k`, "uncorrelated from step to step" | Chen 2018 p. 2, Eq. (15) |
| autocorrelation bars "right Q", "Q / 100", "lag 1 … 8" | computed |
| "weight of each past measurement", "right Q", "Q far too small", "old", "new" | M&C p. 463 (fading memory); computed (no numbers) |
| divergence rows "right Q", "Q / 1000", "error", "± 2σ band", "errors > 10 m", "band < 1 m", "same scale, 150 steps" | computed; NFBP p. 27 |
| `𝒪 = [H; HF; HF²; …; HF^{n−1}]`, "observable ⇔ rank 𝒪 = n" | NFBP p. 4, Eq. (1.25); Åström & Murray p. 8-3, Thm. 8.1 |
| `𝒪 v = 0`, "this direction gives zero output, forever" | Åström & Murray p. 8-3, proof of Thm. 8.1 |
| cube with measured `b`; "the rotation about b: b does not change"; "information: `σ⁻²(I₃ − b bᵀ)`"; "zero eigenvalue along b" | M&C p. 213, Eq. (5.140) |
| "σ of the angle" vs "measurements": "across b: shrinks", "about b: stays", "about b, with Q: grows, no bound" | computed; NFBP pp. 41–44 |
| "filter at step k: data up to k", "smoother: all the data" | M&C p. 468 |
| "1 · Kalman filter forward, store the results", "2 · backward from the last step" | M&C p. 468, Eq. (12.138); NFBP p. 95 |
| `C_k = P⁺_k Fᵀ (P⁻_{k+1})⁻¹`, `x̂ˢ_k = x̂⁺_k + C_k(x̂ˢ_{k+1} − x̂⁻_{k+1})`, `Pˢ_k = P⁺_k + C_k(Pˢ_{k+1} − P⁻_{k+1})C_kᵀ`, `x̂ˢ_N = x̂⁺_N, Pˢ_N = P⁺_N` | M&C p. 468, Eqs. (12.138a)–(12.139c) (the covariance line rearranged: −𝒦(P⁻ − Pˢ)𝒦ᵀ = +C(Pˢ − P⁻)Cᵀ), as in the lesson |
| filter/smoother bands, "position, 50 steps", "at the end: smoother = filter" | computed; M&C p. 468 |
| "ground: trajectory reconstruction, help with filter tuning", "M&C: gyro calibration smoother", "not causal: no real-time loop" | NFBP p. 95; M&C pp. 246, 468 |
| "NFBP: RTS can have numerical problems; prefers the Fraser–Potter form", "this course: RTS, a simple structure" | NFBP p. 95; lesson |
| recap thumbnails and captions | as above |

## Lesson text versus sources

Checked `lessons/m05/L4_consistency.md` against the pages above. No
disagreement in substance. Remarks:

- The lesson cites Chen 2018 Eq. (20) for M ε̄ ~ χ²_{Mn}. Eq. (20) is only
  the average; the χ²_{Mn} statement is the lesson's own (sum of
  independent χ² variables), consistent with Chen 2023 Eqs. (10)–(11). The
  lecture shows only the band, computed as in the lesson.
- The lesson's "attitude from one vector measurement, such as gravity from
  an accelerometer" cites M&C §5.6.1, Eq. (5.140). M&C there speak of a
  single vector observation in general; the accelerometer is not
  mentioned. The lecture says "a single direction in the body".
- Åström & Murray Thm. 8.1 is stated for continuous time (C, CA, …); the
  discrete test is NFBP Eq. (1.25). The lesson says so ("for continuous
  time"); the lecture cites both.
- NFBP §9.1 says editing is unnecessary for a purely linear filter and
  essential for an EKF; the lecture says "in an extended Kalman filter".

## Left out (no source read, a spoiler, or time)

- Steady-state filter (DARE, detectability): D7 and drill `g_riccati`;
  only "derive D7 on paper" is said.
- "Compute NEES with a linear solve, not inv(P)" (lesson advice without a
  source; it stays in the lesson and the notebook).
- The lesson's statement that the smoother equals one big least-squares
  problem over the trajectory, and the grader's check of it (rule 2 of
  the repository's CLAUDE.md).
- The lesson's example "absolute position from velocity measurements
  only" (a drill case of `g_obs_rank`).
- Chen 2023's point that NEES/NIS are χ² only for a tuned filter
  (generalized χ² otherwise): beyond the lesson.

## Narration changes for the voice (Phonon, Preston)

- NEES and NIS are written unspaced and spelled as letters (checked:
  Whisper hears "NEES", "NIS"; the word forms "Nees"/"Niss" were heard as
  "knees"/"NIST").
- "H, then H times F, then H times F squared": two spaced capitals ("H F")
  would be read as an attitude-matrix symbol.
- Rauch, Tung and Striebel are not spoken (heard as "Roush Tongue
  Strivil"); only "RTS".
- "chi square": Phonon reads "chi" as "chee" (heard "G-square", "qi").
  Respelling request: chi → "kai" (2 of 2 seeds heard as "chi"/"CHI").
  In the full sentences of the render, Whisper heard "chi" right in all
  blocks (also in the independent listen check), so no respelling is needed.
- "grows without bound" was heard as "grows with outbound". The block now
  says "grows without limit" (same claim, NFBP §5.2.1: the variance becomes
  infinite). "what the filter's sigma does" became "the sigma of the filter".
- The signal check found "hiccups" where a sentence starts with a short
  unstressed word after a pause ("A filter", "If P", "It flew", "With
  process", "Across", "About"): a 70 ms burst, then 150 ms of near
  silence. These sentences now start with a stressed word ("Every filter",
  "When P", "The Shuttle flew with it", "For rotations across / about the
  vector", "Add process noise"). Same claims; checked with three seeds each.
- Take-check items left as recogniser ambiguity (the words are spoken
  right): the letter Q written as "cue"/"queue", "Q a hundred" as "Q one
  hundred"; "Its" as "it's"; "smoothed next" as "smooth next"; "chi
  square" once written "chi-squared". Listen check with faster-whisper
  small.en on the rendered clips heard NEES, NIS, chi square,
  underweighting, Monte Carlo, autocorrelation, observable, RTS, Fraser and
  Potter, and Markley and Crassidis ("Crassides") correctly.

## Changes after the independent claim check (verification v1)

- #10: "When P is honest, the error becomes a vector of independent standard
  normal numbers" (the standard-normal claim needs a tuned filter).
- #20: "you usually do not know the true state" (Chen 2023 names external
  validation systems).
- #30: "A second problem is a state that the measurements cannot see"; recap:
  "A small Q causes divergence, and an unobservable state is never learned."
  No cited page links unobservability to divergence.
- Screen 347–361 s: "information: σ⁻²(I₃ − b bᵀ)" instead of "F = …".
- Voice: #3 "gave you Phi and Q d"; #4 "One step of physics is Phi, one matrix
  exponential" (Phi was swallowed at the end of the sentence); #38 "The gain
  C k" ("A gain" was heard "Again"); recap "in units of the ellipse" (the
  one-letter sentence end "P." ran into the next sentence).
- Layout: histogram bars and χ² curve in one 1.5 s play inside the block; the
  recap is one block (no silence between two key blocks); band numbers 1.63
  and 2.41 on the y axis (the "2" tick fades out), away from the curve ends;
  recap thumbnail band taller, with edges; smoother chart bands drawn below
  both error lines; weights caption "(scalar example)".

## Changes after the re-render check (2026-12-13)

- RTS step: "the difference between the smoothed next state and the filter's
  prediction of it" became "the difference between the smoother's estimate of
  the next state and the filter's prediction of it". In all 20 takes the
  recogniser heard "smooth next" (the "d" merges into "next"), so the block
  never had a clean take. Same claim (M&C Eq. 12.138); clean on take 2.

## Changes after the source audit (2026-12-15)

- Row 33 (key block at the end of the smoother chapter): "a smaller
  covariance" / "its covariance is smaller" claimed a strict decrease at every
  step. M&C Eq. (12.138b) sets Pˢ_N = P⁺_N, and Eq. (12.139c) subtracts a
  positive semi-definite term, so the smoothed covariance is no larger than
  the filter's and equal at the last step (as fixed in `lessons/m05/L4`).
  Narration now: "Its covariance is never larger than the filter's, and equal
  at the last step." Screen: "smoother: all the data, a covariance no
  larger," / "equal at the last step". Cite: "M&C §12.3.7.3, p. 468, Eqs.
  (12.138b)–(12.139)". Row 30 is unchanged: it describes the one computed
  track (narrower at every interior step, asserted).

