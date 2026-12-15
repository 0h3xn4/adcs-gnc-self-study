# Verification v1: m04.L3 "Atmospheric drag and orbit lifetime"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m04/L3_drag.py (52 `say` blocks incl. `key_after`; 38 cited, 14 uncited). Render: scratchpad lectures_v4/m04/L3.mp4 (524.8 s = 8.7 min, 52 narration clips; title card "about 9 minutes" correct).
Claims table lectures/m04/L3_drag.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 106, 132, 551, 552, 553, 554, 555, 556, 560, 565, 566, 567, 656, 660, 675, 676, 677, 678, 833, 851, 863. Text layer: Vallado search for "Skylab", "space station", "drag paradox"; Shukla & Sawant 2024 (arXiv:2408.13562v1) pp. 1–2 (pdftotext per page).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad m04l3v/chk.py: own Table 8-4 typed from the p.567 image, own piecewise density, own decay rate from Ė = v·a_D (Eq. 9-51) and E = −μ/(2a) (p.676) by the chain rule, own lifetime quadrature with the band edges as break points, own two-body + drag Cowell integration, DOP853): ω_E r = 487 m/s → "0.49 km/s"; v = 7.726 km/s → "7.7 km/s"; 6.30 % → "≈ 6 %"; (1 − ω_E/n)² = 0.878 → "≈ 0.88" (linear form of p.675: 0.874); polar factor 1; ρ(150)/ρ(1000) = 6.857 × 10⁵ → "× 6.9 · 10⁵", log10 = 5.84 ("nearly six orders"); H = 5.877 km → "≈ 6 km", 268.00 km; band-edge jumps < 0.01 %; spiral B = 0.1 kg/m², 400 → 250 km: 4.82 revolutions, 7.36 h, speed 7.669 → 7.749 km/s → "7.67 … 7.75"; ΔPE/ΔE = 2.000, ΔKE/ΔE = −1.000; lifetime 400 km, B = 100: 309.5 days → "≈ 309 days" = 10.2 months ("about ten months"); end at 150 km instead of 100 km: −0.15 days; 87.5 % of the life above 300 km → "87 %"; 250 → 100 km: 10.6 days ("about eleven days"); H/|ȧ0| = 349.8 days → "≈ 350 days", ratio 0.88; density ×2: 154.7 days = 5.08 months ("about five months"); density ×½: 1.694 years → screen "1.7 years"; 5-year start altitude 498.8 km ("near five hundred"), 25 years at 597 km; lifetime 0.106 … 115 years over 300–700 km, monotone; B = 50 below B = 100 everywhere; per-revolution decay at 400 km negligible compared with a ("slow compared with one revolution"); 2026 − 1979 = 47 ("more than forty years ago").
Conventions: the lecture uses the lesson's: a_D = −½ (ρ/B)‖v_rel‖ v_rel with B = m/(C_D A) (= Eq. 8-28 with Vallado's BC, p.552), v_rel = v − ω_E × r with ω_E = [0, 0, ω_E] (p.552 component form), ρ(h) = ρ0,k exp(−(h − h0,k)/H_k) (Eq. 8-33 with h = |r| − R instead of h_ellp, a stated course simplification), E = −μ/(2a) (Vallado ξ). Same as lessons/m04/L3_drag.md. No lesson-versus-book disagreement found (the lesson's rotation-factor form ω_E/n is the circular case of p.675's r_p ω⊕/v_p).

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to lesson three of Module four. More than forty years ago, the space station Skylab" | UNSUPPORTED (as cited: "space station" and the date) | p.678 (image): "Our 1980 experience with Skylab reentry" shows the last few orbits could not be predicted accurately; the remote Australian impact "was fortunate, but unpredictable": CONFIRMED for sentences 3–5. But the book gives two years: p.833 (§10.10.2) "Skylab (July 11, 1979)" and p.851 (§11.2) "Space stations such as Skylab (May 14, 1973 to July 11, 1979)"; p.552 ("Skylab in 1980") and p.678 ("Our 1980 experience") say 1980. The screen label "Skylab · reentry 11 July 1979" rests on p.833 only, while the other cited page (p.678) says 1980. "Space station" is on p.851, which is not cited. Spoken "more than forty years ago" is true for both years | Cite "Vallado §10.10.2, p. 833; §11.2, p. 851; §9.6.2, p. 678", and record in the claims table that pp. 552 and 678 say 1980 while pp. 833 and 851 give 11 July 1979. (Alternative: label "Skylab · reentry" without the date.) |
| 2 | "Why is that so hard? Drag depends on the air density" | CONFIRMED | p.552: density "is perhaps the most difficult parameter to determine"; Eq. (8-28) on p.551 | none |
| 3 | "This is Module four, lesson three. In lesson two, J two left the mean semi-major axis alone" | CONFIRMED | p.656: no secular variation of a under J2; p.106: B*, "a drag-like parameter" in the TLE; course map m04 L1–L4 correct | none (optional: add p.678 "Secular changes occur in a, e, i" for "Drag does not") |
| 4 | "First, a short look back. Under J two, the elements wiggle" | CONFIRMED | p.656 (no secular a); p.863 (J2 dominates the node motion; Sun-synchronous: node rate = Sun's rate); p.660 (critical inclination 63.4°, ω̇ vanishes). Thumbnails "mean a: no drift", "node turns with the Sun", "i = 63.4° / perigee stays" match | none |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals; match lesson objectives | none |
| 6 | "Here is the plan. Six ideas, then a short recap" | OK-uncited | agenda: 6 chapters + Recap | none |
| 7 | "Your satellite flies through a very thin gas. The air particles hold it back" | CONFIRMED | p.551: the atmospheric particles "retard the satellite's motion"; p.552: the drag force opposes the (relative) velocity vector at all times | none |
| 8 | "The drag acceleration is minus one half, times rho over B" | CONFIRMED | p.551 Eq. (8-28) a = −½ (c_D A/m) ρ v_rel² v_rel/‖v_rel‖ with BC = m/(c_D A) (p.552) = screen a_D = −½ (ρ/B)‖v_rel‖ v_rel | none |
| 9 | "In plain words, drag grows with the air density, and with the square of the speed" (plain) | CONFIRMED | Eq. (8-28); screen "drag ∝ ρ v_rel²" | none |
| 10 | "B is the ballistic coefficient. It is the mass, over the drag coefficient times the area" | CONFIRMED | p.552: m/(c_D A) = ballistic coefficient; A normal to the velocity; attitude needed for high-precision studies; p.551: c_D for satellites "often approximately 2.2" (flat plate). Screen B = m/(C_D A), C_D ≈ 2.2, "A: area facing the flow", "so A depends on the attitude" | none |
| 11 | "Time for a quick check. Another team gives drag coefficient times area, over mass" | OK-uncited | question | none |
| 12 | "No. That is one over B, so a large value means a lot of drag" | CONFIRMED | p.552: "many organizations use the reciprocal (c_D A)/m"; low BC = much drag, "and vice versa" | none |
| 13 | "A large B means little drag. Always check which form is in use" (key) | CONFIRMED | p.552: "very important to understand which one is in use" | none |
| 14 | "The air is not at rest. Roughly, the atmosphere turns with the Earth" | CONFIRMED | p.552: mean motion of the atmosphere due to the Earth's rotation; v_rel = dr/dt − ω⊕ × r, components [ẋ + ω⊕y, ẏ − ω⊕x, ż] (ω along z: screen ω_E = [0, 0, ω_E]ᵀ) | none |
| 15 | "Let's put in numbers, three hundred kilometers above the equator" | OK-uncited | computed: 0.487 km/s, 7.726 km/s, 6.3 %; "moves east" = +z rotation. Air arrows captioned "4× too long" | none |
| 16 | "Before I show it. Your orbit is prograde" | OK-uncited | question | none |
| 17 | "It lowers it. The air moves along with you" | CONFIRMED | p.675 (image): Q = (1 − (r_p ω⊕/v_p) cos i)², "factor which includes the rotation of the atmosphere"; circular: r ω/v = ω/n (lesson; checked numerically). 0.878 → "≈ 0.88" (computed); equals ‖v_rel‖²/‖v‖² for the equatorial prograde orbit | none (optional: p.675 quotes 0.9 ≤ Q ≤ 1.1; 0.88 at 300 km lies just outside; no change needed, the value is computed) |
| 18 | "For a polar orbit, the cosine is zero, so the factor is one" | CONFIRMED | p.675 (cos 90° = 0 → Q = 1); p.552: the rotating atmosphere follows "a little behind the Earth", the air closest to the Earth rotates a little faster than higher up; winds are superimposed | none |
| 19 | "Use the velocity relative to the turning air. For a prograde orbit, it lowers the drag" (key) | CONFIRMED | p.552; p.675 (Q < 1 for cos i > 0) | none |
| 20 | "How dense is the air up there? The course uses a simple model" | CONFIRMED | p.565 Eq. (8-33) ρ = ρ_o exp[−(h_ellp − h_o)/H]; p.566: reference density, reference altitude and scale height per band (Table 8-4); screen formula = Eq. (8-33) with the lesson's h and band index k | none |
| 21 | "In plain words, go up by one scale height, and the density drops by a factor e" (plain) | CONFIRMED | Eq. (8-33) at h = h_0 + H; screen "h = h0 + H: ρ = ρ0/e" | none |
| 22 | "The numbers come from a table in the textbook, which calls it a very simple approach" | CONFIRMED | p.567 Table 8-4 caption: "a very simple approach", "moderate results for general studies"; CIRA-72 for 25–500 km and (T∞ = 1000 K) 500–1000 km → screen "100 to 1000 km (CIRA-72)". The 19 rows used = the image values. Log plot computed | none |
| 23 | "Look at the scale heights. Near one hundred kilometers, H is only about six kilometers" | CONFIRMED | p.567: 5.877 km (100 km), 268.00 km (1000 km) | none (optional: "At the top of the table" → "At one thousand kilometers"; the printed table's top row is 0 km) |
| 24 | "So the density falls fast down low, and slowly higher up" | CONFIRMED | Eq. (8-33) with the Table 8-4 scale heights | none |
| 25 | "Before I show it. From a thousand kilometers down to a hundred fifty" | OK-uncited | question | none |
| 26 | "Almost a million times. That is nearly six orders of magnitude" | CONFIRMED | Table 8-4; computed 6.86 × 10⁵, log10 5.84; lesson "about six orders of magnitude"; p.551: drag most strongly influences satellites near Earth | none (optional: "almost a million" is generous for 6.9 × 10⁵ on screen; "about seven hundred thousand times" matches the screen better) |
| 27 | "The real air is far more complex. Its density depends on the solar flux" | CONFIRMED | p.553 (solar flux, geomagnetic activity), p.554 (density depends on latitude, local time and time of year, diurnal bulge), p.555 (seasonal), p.556 (Ap), p.560 (F10.7); p.566 Fig. 8-16 lists NRLMSIS-00, JB-08, DTM | none |
| 28 | "The density falls exponentially with height. So drag matters most for low orbits" (key) | CONFIRMED | Eq. (8-33); p.551 ("near Earth") | none |
| 29 | "Drag does negative work. The energy changes at the rate of the velocity, dotted with the drag acceleration" | CONFIRMED | p.676 Eq. (9-51) Δξ = F·v Δt = −F_T v Δt; drag directly opposes the motion, Δξ < 0; p.551: drag changes mainly a and e. "A clean check" is the lesson's advice | none |
| 30 | "For a near circular orbit, the energy is minus mu over two a" | CONFIRMED | p.676: ξ = −μ/2a | none |
| 31 | "Before I show it. Drag pushes backward. Does the satellite slow down?" | OK-uncited | question | none |
| 32 | "Let's integrate it, with drag made much stronger, so you can see it" | OK-uncited | computed (own integration): 400 → 250 km, 4.8 revolutions, 7.67 → 7.75 km/s, speed readout never drops; captioned "computed, drag exaggerated", "B = 0.1 kg/m²", "height not to scale" | none |
| 33 | "This is the drag paradox. Drag removes some energy" | CONFIRMED | p.676 Eq. (9-52) ΔKE = −Δξ, ΔPE = 2Δξ; "drag paradox"; p.677 Table 9-3 (Δξ < 0: v increases). Bars −1, −2, +1 and screen ΔPE = 2ΔE, ΔKE = −ΔE correct | none |
| 34 | "Here is a second way to see it. Drag lowers the kinetic energy a little" | CONFIRMED | p.677: drag diminishes the kinetic energy, the centrifugal acceleration no longer balances gravity, the satellite is pulled toward the Earth trading potential for kinetic energy until the balance returns; "repeats over and over". Three steps on screen match | none |
| 35 | "Drag takes energy away. The orbit shrinks, and the satellite speeds up" (key) | CONFIRMED | pp.676–677, Table 9-3; names D6 without giving it | none |
| 36 | "How long until it comes down? The decay is slow compared with one revolution" | CONFIRMED | lesson "Lifetime" (method statement; no book source); computed: the per-revolution change of a at 400 km is negligible compared with a. Screen integral = lesson | none |
| 37 | "Before I show it. Where does the satellite spend most of its life?" | OK-uncited | question | none |
| 38 | "Let's compute it. Start at four hundred kilometers, with B equal to one hundred" | OK-uncited | computed: 309.5 days, 250 → 100 km in 10.6 days | none |
| 39 | "So most of the lifetime is spent near the start" (plain) | CONFIRMED | lesson "Lifetime"; computed 87.5 % above 300 km, end at 150 km changes the lifetime by 0.15 days | none |
| 40 | "With one scale height, the integral has a closed form. That is derivation D seven" | CONFIRMED | lesson "Lifetime": "roughly H/|ȧ0|"; computed 349.8 days; dashed start tangent reaches h0 − H at that time (consistent) | none |
| 41 | "Most of the life is spent near the start. The lifetime is roughly H over the starting decay rate" (key) | CONFIRMED | lesson | none |
| 42 | "A lifetime prediction is uncertain. It depends heavily on the density model" | CONFIRMED | p.833: when an object reenters is a function of lifetime, "heavily dependant on the atmospheric model chosen, and the predicted solar flux"; p.552: A inherently uncertain, c_D seldom known to more than three digits | none |
| 43 | "The Sun drives large swings. Over its eleven year cycle" | CONFIRMED | p.555: the solar cycle "strongly varies the amount of incoming solar radiation"; p.553: solar flux changes the density through heating. Wave captioned "(sketch)" | none |
| 44 | "Let's see what a factor of two in density does" | WRONG (spoken number does not match the screen) | computed: density ×2 → 154.7 days (5.1 months), ×½ → 1.69 years; screen "5 months to 1.7 years", but the narration says "to one and a half years" (also heard so in the audio check) | "…the answer now spans from about five months to about one point seven years." |
| 45 | "Debris rules use such numbers. The inter-agency debris guidelines recommend at most twenty five years in orbit" | UNSUPPORTED ("in orbit") | Shukla & Sawant 2024, abstract, p.1: IADC recommends limiting the post-mission presence "in a protected region" to 25 years; "in orbit" is stronger (an object outside the protected regions is not limited). FCC: "no more than 5 years for satellites in LEO", introduced "recently": CONFIRMED. 5 years ↔ 499 km for B = 100 (computed) | "…recommend at most twenty five years in a protected region after the mission." |
| 46 | "Time for a quick check. You add a drag sail" | OK-uncited | question | none |
| 47 | "Shorter. The sail adds area, so B gets smaller" | CONFIRMED | p.552 B = m/(c_D A); Shukla & Sawant 2024, §1, p.2: dragNET deorbited a Minotaur upper stage in 2016 with a 14 m² sail. Screen "2016: a 14 m² sail deorbited a Minotaur stage"; B = 50 curve below B = 100 (computed; it lies on the lower band edge, as it must) | none |
| 48 | "Lifetimes are uncertain. Give a range, not one number" (key) | CONFIRMED | p.833; "give a range" is the lesson's advice | none |
| 49 | "Here are the six ideas again, one picture each" | OK-uncited | transition; 6 thumbnails | none |
| 50 | "A large B means little drag. Drag uses the velocity relative to the turning air" (recap, key) | CONFIRMED | pp.551–552, 565, Eqs. (8-28), (8-33) | none |
| 51 | "Drag removes energy, the orbit shrinks, and the satellite speeds up" (recap, key) | CONFIRMED | pp.676–677, p.833; lesson | none |
| 52 | "Next, open the lesson notebook. Write the five functions" | OK-uncited | instruction; five functions (density_exp, accel_drag, deriv_j2_drag, decay_rate_circular, lifetime_circular), the one-day propagation and D6/D7 match the lesson | none |

## Counts (52 blocks)

- CONFIRMED: 36 (2, 3, 4, 7, 8, 9, 10, 12, 13, 14, 17, 18, 19, 20, 21, 22, 23, 24, 26, 27, 28, 29, 30, 33, 34, 35, 36, 39, 40, 41, 42, 43, 47, 48, 50, 51)
- WRONG: 1 (#44 "one and a half years" while the screen shows "1.7 years")
- UNSUPPORTED: 2 (#1 cited p.678 says 1980 and "space station" is uncited; #45 "twenty five years in orbit" instead of "in a protected region")
- OK-uncited: 13 (5, 6, 11, 15, 16, 25, 31, 32, 37, 38, 46, 49, 52)

Total 36 + 1 + 2 + 13 = 52.

## Skylab year (extra check)

The lecture states 11 July 1979 (screen label, blocks 1–2) and says "more than forty years ago" (true for 1979 and 1980). Vallado is inconsistent: 11 July 1979 on p.833 (§10.10.2) and p.851 (§11.2, "May 14, 1973 to July 11, 1979"); "1980" on p.552 (§8.6.2) and p.678 (§9.6.2). The date is supported by two explicit passages, but one of the two pages the lecture cites (p.678) gives 1980. See #1 for the citation change.

## On-screen formulas and numbers

All correct: a_D = −½ (ρ/B)‖v_rel‖ v_rel (Eq. 8-28); drag ∝ ρ v_rel²; B = m/(C_D A), C_D ≈ 2.2; C_D A/m large ⇒ much drag; v_rel = v − ω_E × r, ω_E = [0, 0, ω_E]ᵀ; ω_E r ≈ 0.49 km/s, v ≈ 7.7 km/s (≈ 6 %); (1 − (ω_E/n) cos i)², i = 0°: ≈ 0.88, i = 90°: 1; ρ(h) = ρ0,k exp(−(h − h0,k)/H_k), h0,k ≤ h < h0,k+1 (Eq. 8-33); ρ0/e at h0 + H; H ≈ 6 km, 268 km; density × 6.9 · 10⁵; Ė = v · a_D < 0 (Eq. 9-51); E = −μ/(2a); ΔPE = 2ΔE, ΔKE = −ΔE (Eq. 9-52); spiral readout 400 → 250 km, 7.67 → 7.75 km/s; t_life = ∫ da/|ȧ(a)| (lesson); ≈ 309 days; 87 % above 300 km; H/|ȧ0| ≈ 350 days; 5 months to 1.7 years; FCC 5 years, IADC 25 years; B = 50 curve; 14 m², 2016, Minotaur. Only issue: #44 narration vs "1.7 years".

## Frame review (frame at the end of every block, 1 frame/s over 311–320 s, frames at 317.0–319.6 s, full 1920×1080 crops at 121.4, 259.8, 406.0, 463.7, 483.7 s)

- 114.5–132 s (#11): the yellow question fraction "C_D A / m large: ?" sits about 10 px below "so A depends on the attitude" (descender of "depends"); near-touch. Fix: move the question down (y ≈ −2.55) or the attitude line up.
- 252–279 s (#26–#28): the yellow factor arrow at the 1000 km level runs about 10 px below the axis label "altitude, km"; near-touch. Fix: put the label higher or left of the axis top, or draw the arrow below the 1000 km dot.
- 315–320 s (#32): the readout reaches "250 km / 7.75 km/s" at about 319.6 s, 0.3 s after the narration ends; at the end of the block the screen still shows 287 km / 7.73 km/s (minor). The five revolutions are drawn within 0.5 scene units, so the trail reads as a thick orange ring, not as a spiral, on a phone (optional: larger height scale).
- 444.9–488 s (#44–#48): "× ½ … × 2" uses \tfrac; the digits of ½ render at about 60 % of 44 pt (tiny on a phone). Fix: "×0.5 … ×2" or \frac at full size.
- 500.1–501.5 s: 1.5 s silence between recap blocks #50 and #51 (in long_silences; not a prediction pause).
- No clipped text, no content outside the grid; the render reports 0 visual findings. Thumbnails match their captions; the Skylab spiral is captioned "sketch"; the air arrows, spiral and solar-cycle wave are captioned as exaggerated or sketches.

## Audio (listen check with faster-whisper small.en on all 52 blocks, word timestamps on #4, #20, #50)

"Skylab" (#1) and "Minotaur" (#47) are heard correctly. Also clear: "ballistic coefficient", "rho", "prograde", "perigee", "critical inclination", "semi-major axis", "eccentricity", "geomagnetic", "exponentially", "scale height", "Federal Communications Commission", "inter-agency", "two line element sets", "J two", "D six", "D seven". "Sun synchronous" (#4) is heard once as "sun's synchronous" (p = 0.70) and once as "sun synchronous" (p = 0.77): recogniser ambiguity or a light liaison; no change required. #50 "A large B" is complete when the clip starts 0.5 s early. #44 is heard as "1.5 years" (see WRONG #44). The render reports no take warnings and no style warnings.

## Examiner rule (drills m04.atmosphere, m04.drag, m04.decay; derivations D6, D7)

No spoiler found. Not shown or spoken: the circular decay rate da/dt (D6: only "derive the decay rate yourself", "D6: derive da/dt yourself"; the scene code evaluates it numerically and does not contain the closed form); the closed-form lifetime (D7: only the lesson's "roughly H over the starting decay rate" and its computed value for the lecture's own example); the per-revolution loss of a (m04.decay); a drag acceleration for given inputs and a speed relative to the air in m/s (m04.drag: only ω_E r ≈ 0.49 km/s and ≈ 6 %, as in the lesson); a density inside a band or a scale height from a density ratio (m04.atmosphere); whether the notebook's numerical decay is faster or slower than the analytic rate. Note: "H/|ȧ0| ≈ 350 days" with H = 58.5 km is a numeric check value for one case (400 km, B = 100, non-integer H), not a drill item; no change required.

## Claims table

Consistent in count with the lecture (39 numbered rows + 18a and 25a; rows 12, 24, 28, 34 are the computed blocks #15, #32, #38, #44; row 18a covers #23 and #24). Row 1 needs p.851 and the note that pp.552/678 say 1980 (with #1). Row 34 records "one and a half years" against "1.7 years"; fix the lecture (#44), not the row. Row 35 has "in a protected region" correctly; the lecture must follow it (#45). The intro paragraph and the code docstring give ω_E as "Vallado §2.4.3, p. 132"; the page header of p.132 is §3.2 (the text-layer index is wrong).

## Optional points

- #3: add p.678 ("Secular changes occur in a, e, i") as the source of "Drag does not".
- #4: "The node does drift" holds except at i = 90° (p.656, p.660); acceptable in a recap.
- #17: p.675 gives 0.9 ≤ Q ≤ 1.1; the computed 0.88 at 300 km is just below that range.
- #23: "At the top of the table" → "At one thousand kilometers" (the printed table's top row is 0 km).
- #26: "almost a million times" for 6.9 × 10⁵ on screen; "about seven hundred thousand times" matches better.

## Source audit fixes (2026-12-15)

- SRC-V03-07 (#19, about 04:11-04:19): narration and screen said "almost a million times" next to the computed "ρ × 6.9 · 10⁵". Table 8-4, p. 567: ρ(150 km) = 2.070e-9, ρ(1000 km) = 3.019e-15 kg/m³, ratio 6.86 × 10⁵ (log10 5.84). Narration is now "About seven hundred thousand times. That is nearly six orders of magnitude."; the screen label is "about 700 000 times". New assert round(RATIO, -5) == 7e5; the existing assert (6.5e5 < RATIO < 7.0e5, log10 "5.8") is unchanged. Claims row 19 and the screen table updated.
- Code comment only: the rho() docstring said "below the first row use the first row", but the code extrapolates with the first row's ρ0 and H (and with the last row above 1000 km), which is the contract in the lesson (lessons/m04/L3_drag.md, density table paragraph). The docstring now says so. No behaviour, number or frame changed.
