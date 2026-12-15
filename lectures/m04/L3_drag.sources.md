# m04.L3 — Atmospheric drag and orbit lifetime: claims table

Lecture source: `lectures/m04/L3_drag.py` (six ideas, each with a prediction
pause or a quick check; recap as a picture montage; layout, helpers and colours
from the approved M01 lectures, M03 L1–L4 and M04 L1).

Keys: **Vallado** = D. A. Vallado, *Fundamentals of Astrodynamics and
Applications*, 4th ed., Microcosm Press, 2013 (main source). **Shukla & Sawant
2024** = A. Shukla, P. Sawant, "Plug-and-Play Drag Sail Module for LEO
Satellites: Implementation and Early Testing of AirDragMod (ADM)",
arXiv:2408.13562v1 (24 Aug 2024), 4 pages, downloaded to the scratchpad
(`src/open/shukla2024/`). **lesson** = `lessons/m04/L3_drag.md` (the course's
own method statements, used only where the lesson states them without a book
source; see "Lesson text versus book"). Pages are printed page numbers. "Page
image" means that I read the passage or equation from a rendered image of the
page, not from the text layer. Page images read in this session: Vallado pp.
551, 552, 565, 567, 675, 676, 677, 678. Text layer read: Vallado pp. 106–107,
132–133, 551–558, 563, 565–567, 616, 656, 660, 662, 670, 671–678, 679, 833,
863. Shukla & Sawant 2024: pp. 1–2 (text layer, pdftotext; no formulas used).

**Notation (lesson versus book).** The lecture follows the lesson. Vallado
writes BC for the ballistic coefficient (lesson and lecture: B), ω⊕ for ω_E,
h_ellp for the altitude above the ellipsoid (lesson and lecture: h = |r| − R,
a spherical Earth, which the lesson states as a course simplification), ρ_o and
h_o for ρ_0,k and h_0,k, and ξ for the specific energy (lecture: E, as in the
lesson). Eq. (8-28) is printed as a = −½ (c_D A/m) ρ v_rel² v_rel/|v_rel|;
with B = m/(c_D A) this is the lesson's a_D = −½ (ρ/B) |v_rel| v_rel. The
rotation factor on p. 675 is Q = (1 − (r_p ω⊕/v_p) cos i)²; for a circular
orbit r ω/v = ω/n (lesson), the form shown on screen. Units: SI, μ =
3.986004418 × 10¹⁴ m³/s², R = 6378.137 km (lesson), ω_E = 7.292115 × 10⁻⁵ rad/s
(Vallado §3.2, p. 132; the page header is §3.2).

**Examiner rule.** The lecture does not show or say the decay rate of a
circular orbit (derivation D6: it says "derive the rate of a yourself, in
derivation D six" and shows "D6: derive da/dt yourself"), and the scene code
does not contain it: da/dt is evaluated numerically as (da/dE)·(v · a_D), with
da/dE from a complex-step derivative of a(E) = −μ/(2E). It shows no change of a
per revolution (drill m04.decay) and no closed-form lifetime (D7); it states only
the lesson's sentence "the lifetime is roughly H over the starting decay rate"
and shows that ratio as a computed number of days for its own example. It gives
no drag acceleration for given inputs (drill m04.drag), no speed relative to the
air in m/s (drill m04.drag: only ω_E r ≈ 0.49 km/s and "about 6 %", which the
lesson states as ≈ 0.5 km/s and 6 %), no density at an altitude inside a band and
no scale height from a density ratio (drills m04.atmosphere). It does not say
whether the notebook's numerical decay is faster or slower than the analytic rate
(the notebook's prediction exercise; the closing pointer asks for a written
prediction). Its lifetime examples use B = 100 kg/m² (and 50 for the sail), not
the notebook's 300 km / B = 50 case. It does not pose the check-yourself
questions as such; the drag paradox is explained at the level of the lesson's
Read section.

| # | claim (paraphrase) | source + location | how checked |
|---|---|---|---|
| 1 | The space station Skylab (p. 851: "Space stations such as Skylab (May 14, 1973 to July 11, 1979)") reentered on 11 July 1979 (pp. 833 and 851; pp. 552 and 678 say 1980; spoken: "more than forty years ago", true for both years); the book says its last few orbits could not be predicted accurately; the remote Australian impact was fortunate (lecture: "luck") but unpredictable. Screen: "Skylab · reentry 11 July 1979", "last few orbits: not predictable", "remote Australian impact: luck"; spiral captioned "sketch". | Vallado §10.10.2, p. 833; §11.2, p. 851; §9.6.2, p. 678 | text (833, 851); page image (678) |
| 2 | Drag depends on the air density; the density is "perhaps the most difficult parameter to determine". | Vallado §8.6.2, pp. 551–552 | page images |
| 3 | Course map: J2 causes no secular variation in the semi-major axis (lecture: "J two left the mean semi-major axis alone"); drag does not leave it alone (row 22); two-line element sets (TLEs) carry B*, "a drag-like parameter". | Vallado §9.6.1, p. 656; §2.4.1, p. 106 | text |
| 4 | Recap of M04 L2: under J2 the elements wiggle (osculating elements include all periodic effects, p. 616) but the mean a has no secular drift (p. 656; lecture: "does not drift"); the node drifts and a Sun-synchronous orbit matches the node rate to the Sun's motion (p. 863); at the critical inclination 63.4° perigee does not move secularly (p. 660; lecture: "the perigee does not drift"). | Vallado §9.6.1, pp. 656, 660; §11.4.1, p. 863 | text |
| 5 | The satellite flies through a thin gas; the atmospheric particles retard (lecture: "hold back") the satellite; the drag force opposes the relative-velocity vector at all times. | Vallado §8.6.2, pp. 551–552 | page images |
| 6 | a_D = −½ (ρ/B) \|v_rel\| v_rel. | Vallado §8.6.2, p. 551, Eq. (8-28) | page image |
| 7 | Plain words: drag grows with the density and with the square of the relative speed (read off Eq. 8-28); screen "drag ∝ ρ v_rel²". | Vallado §8.6.2, p. 551, Eq. (8-28) | page image |
| 8 | B = m/(c_D A) is the ballistic coefficient; c_D is often about 2.2 (lecture: "near two point two") for satellites (flat-plate model); A is the cross-sectional area normal to the velocity vector; for high-precision studies A needs the attitude. | Vallado §8.6.2, pp. 551–552 | page images |
| 9 | (Quick-check answer) many organizations use the reciprocal c_D A/m, so a large value means much drag (with BC, a low value means much drag). | Vallado §8.6.2, p. 552 | page image |
| 10 | Key: a large B means little drag; always check which form is in use ("very important to understand which one is in use"). | Vallado §8.6.2, p. 552 | page image |
| 11 | The atmosphere has a mean motion due to the Earth's rotation; drag uses the velocity relative to the atmosphere, v_rel = v − ω⊕ × r (components on p. 552 show ω⊕ along K: ω_E = [0, 0, ω_E]). Lecture: "Roughly, the atmosphere turns with the Earth" (p. 552 adds the lag of the rotating profile). | Vallado §8.6.2, p. 552 | page image |
| 12 | (Computed) 300 km over the equator: ω_E r ≈ 0.49 km/s, v ≈ 7.7 km/s, about 6 %. Air arrows drawn 4 times too long (captioned). | computed; lesson ("≈ 0.5 km/s, about 6 %") | numeric (asserted) |
| 13 | For a prograde orbit the turning air lowers drag; the book's rotation factor (spoken: "one minus the Earth's rate over the orbit rate, times the cosine of the inclination, all squared") Q = (1 − (r_p ω⊕/v_p) cos i)² (0.9 ≤ Q ≤ 1.1); circular orbit: r ω/v = ω/n (lesson); 300 km, i = 0: 0.88 (computed; equals \|v_rel\|²/\|v\|² for the equatorial prograde orbit, asserted). | Vallado §9.6.2, p. 675; lesson m04 L3 | page image; numeric (asserted) |
| 14 | Polar orbit: cos i = 0, factor 1 (computed from the same formula); in reality the rotating atmosphere follows "a little behind the Earth" and the air closest to the Earth rotates a little faster than higher up (lecture: "the air higher up lags a little behind the Earth"), and winds are superimposed on this mean motion (p. 552); the course ignores both (lesson). | Vallado §9.6.2, p. 675; §8.6.2, p. 552 | page images |
| 15 | Key: use the velocity relative to the turning air; for a prograde orbit it lowers the drag (Q < 1 for cos i > 0). | Vallado §8.6.2, p. 552; §9.6.2, p. 675 | page images |
| 16 | The exponential model: in each band ρ = ρ_0 exp(−(h − h_0)/H), with base altitude, base density and scale height per band (Table 8-4). | Vallado §8.6.2, pp. 565–567, Eq. (8-33), Table 8-4 | page images |
| 17 | Plain words: one scale height up, the density drops by the factor e (Eq. 8-33 at h = h_0 + H; footnote p. 566: scale height is the fractional change in density with height). | Vallado §8.6.2, p. 565, Eq. (8-33) | page image |
| 18 | The numbers are the 100–1000 km rows of Table 8-4 (CIRA-72; T∞ = 1000 K above 500 km); the book calls the model "a very simple approach" that "yields moderate results for general studies" (lecture: "a very simple approach for general studies"). The log plot (computed from the table) shows almost straight lines whose slope changes band by band. | Vallado §8.6.2, p. 567, Table 8-4 | page image; numeric |
| 18a | Scale heights in Table 8-4: 5.877 km at 100 km ("only about six kilometers", screen "H ≈ 6 km") and 268.00 km at 1000 km; so the density falls fast down low and slowly higher up (separate one-sentence block, spoken "So the density falls fast down low, and slowly higher up"; read off Eq. 8-33 with these H). | Vallado §8.6.2, p. 567, Table 8-4 | page image; numeric (asserted) |
| 19 | (Answer) from 1000 km down to 150 km the density rises by 6.9 × 10⁵ ("about seven hundred thousand times", screen "about 700 000 times", "nearly six orders of magnitude"; computed from Table 8-4: 2.070e-9 / 3.019e-15 = 6.86 × 10⁵, log10 = 5.84; until 2026-12-15 "almost a million times", which overstated it, audit SRC-V03-07); so drag is weak high up and grows fast as the orbit sinks. | Vallado §8.6.2, p. 567, Table 8-4 | page image; numeric (asserted) |
| 20 | The real density depends on solar flux (F10.7, p. 560), geomagnetic activity (Ap, p. 556), local time, latitude and time of year (diurnal bulge, p. 554; seasonal, p. 555; p. 553); models such as NRLMSIS-00, JB-08, DTM (Fig. 8-16) capture this "with many more inputs". | Vallado §8.6.2, pp. 553–556, 560, 566, Fig. 8-16 | text |
| 21 | Key: the density falls exponentially with height (Eq. 8-33), so drag matters most for low orbits ("most strongly influences the motion of a satellite near Earth", p. 551). | Vallado §8.6.2, pp. 551, 565, Eq. (8-33) | page images |
| 22 | Drag does negative work: the energy changes by F · v Δt (Eq. 9-51), so Ė = v · a_D (spoken: "the velocity, dotted with the drag acceleration"), negative because drag opposes the motion (drag is nonconservative, p. 551); drag changes mainly the semi-major axis and the eccentricity (p. 551). "In your code, a clean check of the force model" is the lesson's advice. | Vallado §9.6.2, p. 676, Eq. (9-51); §8.6.2, p. 551 | page images |
| 23 | Near-circular orbit: E = −μ/(2a) (ξ = −μ/2a); less energy, smaller a; the orbit shrinks. | Vallado §9.6.2, p. 676 | page image |
| 24 | (Computed) Cowell integration with drag made much stronger (B = 0.1 kg/m², non-rotating air, equatorial): 400 → 250 km in about 5 revolutions, speed 7.67 → 7.75 km/s; height not to scale (captioned). | computed (DOP853, asserted) | numeric |
| 25 | The drag paradox (the book's name); drag removes energy Δξ < 0; ΔPE = 2Δξ, ΔKE = −Δξ (Eq. 9-52); the mean velocity increases (Table 9-3). | Vallado §9.6.2, pp. 676–677, Eq. (9-52), Table 9-3 | page images; numeric check of the split (asserted) |
| 25a | Second view: drag diminishes the kinetic energy, so the centrifugal acceleration no longer balances gravity (lecture: "too slow to balance gravity"); the satellite is pulled toward the Earth, trading potential for kinetic energy until the balance returns; the process repeats. | Vallado §9.6.2, p. 677 | page image |
| 26 | Key: drag takes energy away, the orbit shrinks, the satellite speeds up; D6 asks for da/dt (spoken: "derive the decay rate yourself"). | Vallado §9.6.2, pp. 676–677, Table 9-3 | page images |
| 27 | Lifetime method: the decay is slow compared with one revolution, so treat the orbit as circular at every instant and integrate t_life = ∫ da/\|ȧ(a)\| from a_end to a_0. | lesson m04 L3, "Lifetime" | lesson text (no book source cited by the lesson; see below) |
| 28 | (Computed) start 400 km, B = 100 kg/m²: lifetime 309 days ("about ten months"); the last 150 km (250 → 100 km) take about eleven days. | computed (asserted; quadrature and an ODE give the same lifetime) | numeric |
| 29 | Plain words: most of the lifetime is spent near the start (computed: 87 % above 300 km); the decay rate grows fast in denser air; the exact end altitude hardly matters (computed: 100 km vs 150 km end changes the lifetime by less than a quarter of a day). | lesson m04 L3, "Lifetime"; computed | lesson text; numeric (asserted) |
| 30 | With one scale height the integral has a closed form (derivation D7); it shows that the lifetime is roughly H / \|ȧ_0\| (computed for the example: 350 days vs 309 days). | lesson m04 L3, "Lifetime" | lesson text; numeric (asserted: 0.8 < ratio < 1) |
| 31 | Key: most of the life is spent near the start; lifetime ≈ H / \|ȧ_0\|. | lesson m04 L3, "Lifetime" | lesson text; numeric |
| 32 | A lifetime prediction depends heavily on the atmospheric (density) model chosen and the predicted solar flux; the drag coefficient and the area (attitude) are also uncertain. | Vallado §10.10.2, p. 833; §8.6.2, p. 552 | text (833); page image (552) |
| 33 | The 11-year solar cycle strongly varies the incoming solar radiation (p. 555); solar flux changes the density through heating (p. 553). Wave captioned "sketch". | Vallado §8.6.2, p. 555 (and p. 553) | text |
| 34 | (Computed) lifetime against start altitude for B = 100; band for the density ×½ … ×2 (a hypothetical factor, stated as "suppose"/"what a factor of two does"); from 400 km: 5 months to 1.7 years (spoken: "from about five months to about one point seven years"). | computed (asserted) | numeric |
| 35 | IADC guidelines recommend limiting the post-mission presence in a protected region to 25 years (spoken: "the inter-agency debris guidelines"); a newer rule of the Federal Communications Commission (FCC) allows no more than 5 years for satellites in LEO. (Computed) with B = 100, a 5-year life means a start near 500 km. | Shukla & Sawant 2024, abstract, p. 1 | text |
| 36 | (Quick-check answer) a drag sail adds area, so B = m/(c_D A) gets smaller and drag grows; computed curve for B = 50 lies below; dragNET deorbited a Minotaur upper stage in 2016 with a 14 m² drag sail (lecture: "a drag sail of fourteen square meters once brought down a Minotaur upper stage"; the year is on screen only). | Vallado §8.6.2, p. 552; Shukla & Sawant 2024, §1, p. 2 | page image (552); text (Shukla) |
| 37 | Key: lifetimes are uncertain; give a range, not one number (p. 833: heavily dependent on the model and the flux prediction; "give a range" is the lesson's advice). | Vallado §10.10.2, p. 833 | text |
| 38 | Recap key 1: large B, little drag; drag uses the velocity relative to the turning air; the density falls exponentially with height. | Vallado §8.6.2, pp. 551–552, 565, Eqs. (8-28), (8-33) | as rows 6–16 |
| 39 | Recap key 2: drag removes energy, the orbit shrinks, the satellite speeds up; most of the life near the start; a lifetime is a range. | Vallado §9.6.2, pp. 676–677; §10.10.2, p. 833 | as rows 25, 29, 32 |

## Computed on screen (no citation needed)

- Turning air at 300 km over the equator: ω_E r = 487 m/s ("≈ 0.49 km/s", "about half a kilometer per second"), v = 7.73 km/s ("≈ 7.7 km/s"), ratio 6.3 % ("≈ 6 %"); rotation factor (1 − ω_E/n)² = 0.878 ("≈ 0.88"), equal to |v − ω_E × r|²/|v|² for the prograde equatorial orbit; polar: exactly 1 (all asserted).
- Table 8-4 on a log scale (451 points, the course's piecewise model; the band edges are continuous to < 5 %): density always falls with height; ρ(150 km)/ρ(1000 km) = 6.86 × 10⁵ (shown "× 6.9 · 10⁵"; log10 = 5.8, "nearly six orders"); scale heights from 5.877 km ("H ≈ 6 km", spoken "about six kilometers") to 268 km (spoken "two hundred sixty eight kilometers") (asserted).
- Drag-paradox spiral: two-body + drag (Eq. 8-28, B = 0.1 kg/m², non-rotating air), DOP853 rtol 1e-10, from a circular 400 km orbit until 250 km: 4.8 revolutions, 7.4 h; the altitude decreases monotonically and the displayed speed (two decimals, 90 samples) never decreases, 7.67 → 7.75 km/s (asserted).
- Energy split for a 1 m drop of a: ΔPE/ΔE = 2, ΔKE/ΔE = −1 (asserted; bars drawn in units of |ΔE|).
- Decay history, start 400 km, B = 100 kg/m², non-rotating air, end at 100 km: lifetime 309 days by quadrature and by an ODE for h(t) (same to 0.1 %); 87 % of the lifetime above 300 km; 250 → 100 km in 10.6 days ("about eleven days"); ending at 150 km instead of 100 km shortens the lifetime by 0.15 days; scale height at 400 km H = 58.5 km, H/|ȧ_0| = 350 days (all asserted).
- Lifetime against start altitude 300–700 km for B = 100 (and 50): 0.11 … 115 years; 5 years near 500 km (spoken: "a start near five hundred kilometers"), 25 years near 600 km (not spoken) (asserted ranges); density ×2 / ×½ gives exactly half / twice the lifetime (asserted).

## On-screen formulas and where they were checked

| on screen | checked against |
|---|---|
| "Skylab · reentry 11 July 1979" (spoken: "more than forty years ago"), "last few orbits: not predictable", "remote Australian impact: luck" | Vallado pp. 833, 851 (date), p. 678 (page image) |
| "drag depends on the density / and the density is hard to know" | Vallado p. 552 (page image) |
| recap: "mean a: no drift", "node turns with the Sun", "i = 63.4°: perigee stays" | Vallado pp. 656, 863, 660 |
| a_D = −½ (ρ/B) ‖v_rel‖ v_rel | Vallado p. 551, Eq. (8-28) with B from p. 552 |
| drag ∝ ρ v_rel² | Eq. (8-28) |
| B = m/(C_D A), C_D ≈ 2.2, "A: the area that faces the flow", "so A depends on the attitude" | Vallado pp. 551–552 |
| C_D A/m large ⇒ much drag; B large ⇒ little drag | Vallado p. 552 |
| v_rel = v − ω_E × r, ω_E = [0, 0, ω_E]ᵀ | Vallado p. 552 (component form) |
| ω_E r ≈ 0.49 km/s, v ≈ 7.7 km/s (≈ 6 %) | computed |
| 100 km: H ≈ 6 km; 1000 km: H = 268 km | Vallado p. 567, Table 8-4 |
| "1 · drag lowers the kinetic energy", "2 · too slow to balance gravity", "3 · it falls inward and trades potential for kinetic energy" | Vallado p. 677 |
| (1 − (ω_E/n) cos i)², i = 0°: ≈ 0.88, i = 90°: cos i = 0 ⇒ 1, "rotation factor of the drag" | Vallado p. 675 (Q); lesson (ω/n); computed |
| ρ(h) = ρ_0,k exp(−(h − h_0,k)/H_k), h_0,k ≤ h < h_0,k+1, "H: the scale height" | Vallado p. 565, Eq. (8-33); p. 567, Table 8-4 |
| h = h_0 + H: ρ = ρ_0/e | Eq. (8-33) |
| density curve and band dots; "table: Vallado Table 8-4, 100 to 1000 km (CIRA-72)" | Vallado p. 567 (page image) |
| × 6.9 · 10⁵, "about 700 000 times" | computed from Table 8-4 |
| "solar flux (F10.7)", "geomagnetic activity (Ap)", "local time, latitude, season", "models: NRLMSIS-00, JB-08, DTM" | Vallado pp. 553–556, 560; Fig. 8-16 (p. 566) |
| Ė = v · a_D < 0, "in your code: a clean check" | Vallado p. 676, Eq. (9-51); lesson |
| E = −μ/(2a), E↓ ⇒ a↓ | Vallado p. 676 |
| h = … km, v = … km/s (live), "computed, drag exaggerated", B = 0.1 kg/m², "height not to scale" | computed |
| bars ΔE, ΔPE, ΔKE; ΔPE = 2ΔE, ΔKE = −ΔE; "the drag paradox" | Vallado p. 676, Eq. (9-52); p. 677, Table 9-3 |
| "D6: derive da/dt yourself" | gnclab content (derivation D6 exists; not shown) |
| t_life = ∫_{a_end}^{a_0} da/\|ȧ(a)\|, "circular at every instant", "slow decay: one revolution changes little" | lesson m04 L3 |
| decay history, "≈ 309 days", "about ten months", "87 % of the life above 300 km" | computed |
| H/\|ȧ_0\| ≈ 350 days, tangent line, "D7: the closed form" | lesson (statement); computed |
| "a lifetime depends on: density model, predicted solar flux, C_D, A (attitude)" | Vallado p. 833; p. 552 |
| "11-year solar cycle (sketch)" | Vallado p. 555 |
| lifetime curve, "band: density ×½ … ×2", "start at 400 km: 5 months to 1.7 years" | computed |
| "IADC: 25 years", "FCC: 5 years" | Shukla & Sawant 2024, abstract, p. 1 |
| "sail: more area, B = 50 kg/m²", "2016: a 14 m² sail deorbited a Minotaur stage" | Vallado p. 552 (B); Shukla & Sawant 2024, p. 2; computed curve |
| recap captions: B = m/(C_D A); v − ω_E × r; "exponential bands"; "less energy, more speed"; t_life ≈ H/\|ȧ_0\|; "a range, not one number" | as above |

## Lesson text versus book

Checked `lessons/m04/L3_drag.md` against the pages above. Symbols and equations
agree (Eq. 8-28 with B = m/(c_D A); v_rel = v − ω⊕ × r; Eq. 8-33 and the
100–1000 km rows of Table 8-4, all 19 rows compared digit by digit with the page
image; ξ = −μ/2a and Eqs. 9-51, 9-52, Table 9-3; Q on p. 675). Remarks:

- **Book versus book (Skylab year).** Vallado p. 678 and p. 552 say "Skylab in
  1980"; p. 833 (§10.10.2) and p. 851 (§11.2, "May 14, 1973 to July 11, 1979")
  give 11 July 1979. The lecture uses the two dated statements (pp. 833, 851),
  cites all three pages of the title block, and does not repeat "1980". The lesson does not
  mention Skylab.
- Table 8-4 caption: the lesson says Vallado "calls the model a very simple
  approach for general studies"; the caption says "Although a very simple
  approach, this method yields moderate results for general studies". The
  lecture's wording is close to the lesson's; no change needed.
- The lesson cites the 25-year and 5-year rules as "Shukla & Sawant 2024,
  arXiv:2408.13562, §1". In v1 of the paper both statements are in the
  **abstract** (p. 1); §1 (p. 2) only says "With the new FCC rule ...". Suggest
  changing the lesson citation to "abstract".
- The rotation factor: the lesson writes (1 − (rω_E/v) cos i)² and attributes
  it to §9.6.2; on p. 675 it is the factor Q inside Blitzer's per-revolution
  expressions, written with perigee radius and perigee speed, bounded 0.9 ≤ Q ≤
  1.1. Consistent; the lecture calls it "the textbook's rotation factor".
- The quasi-circular lifetime integral, "most of the lifetime is spent near the
  start", "the exact end altitude matters little" and "lifetime ≈ H/|ȧ_0|" are
  the lesson's own statements (no book location is cited for them). The lecture
  cites them as "lesson m04 L3, Lifetime" and backs each with a computation on
  screen.
- The lesson says "in Table 8-4 the density rises by about six orders of
  magnitude from 1000 km down to 150 km"; the table gives a factor 6.9 × 10⁵
  (5.8 orders). The lecture says "about seven hundred thousand times, nearly six
  orders of magnitude" (changed 2026-12-15 from "almost a million times", audit
  SRC-V03-07). No change needed in the lesson.

## Left out (no source read, or a spoiler)

- da/dt of a circular orbit (D6), Δa per revolution (drill), the closed-form
  single-scale-height lifetime (D7), Blitzer's per-revolution expressions
  (p. 675) beyond the rotation factor.
- Winds (Escobal's expression, p. 552): one sentence ("winds come on top"),
  ignored as in the lesson. Lift and side forces (p. 552), the diurnal bulge's
  timing (p. 554) and the height above the ellipsoid: dropped to keep six ideas.
- The Skylab year "1980" (pp. 552, 678; contradicted by pp. 833 and 851).
- Real density uncertainty values: none was read, so the ×½ … ×2 band is
  presented as a hypothetical ("what a factor of two in density does").

## Narration choices for the voice (Phonon, Preston)

- "Vallado" is never spoken ("the course textbook", "the textbook"). The first fast
  check flagged "TLEs", "IADC", "FCC" (the audit expected "matrix T, L Es" etc.), "v dot a D"
  (heard "vd"), "omega over n" ("n" heard "nin"), "the rate of a" ("a" dropped), and dates
  ("July eleventh, nineteen seventy nine", "twenty sixteen": the recognizer writes digits). The
  narration now says "two line element sets", "the inter-agency debris guidelines", "the Federal
  Communications Commission", "the velocity, dotted with the drag acceleration", "the Earth's rate
  over the orbit rate", "the decay rate", "more than forty years ago" (the recognizer writes spoken years as digits, so the years 1979 and 2016 are on screen only), "at the top of the table" (instead of "near one thousand", which the recognizer wrote as digits). "J2" is written "J two"; "D six",
  "D seven". Model names (NRLMSIS-00, JB-08, DTM, F10.7, Ap) are on screen only.
- "rho over B" and "you subtract omega cross r from v" (the full audit dropped the spoken "minus" in "v minus omega cross r") for the symbols being built on screen.
- "Minotaur" and "Skylab" are spoken as written (check in the clip audit).

## Render

Final render after the verifier findings (scratchpad `lectures_v4/m04/L3.mp4`):
8.8 min (527 s), 52 narration blocks, 1401 words, 38 citations, 0 visual
findings, 0 style warnings, 0 take warnings. Long silences: the four prediction
pauses (2.7–2.8 s) and the two quick-check pauses (3.7 s) only. Frame review: a
frame at the end of every block and 1 frame/s over the whole video (contact
sheets) on the render before the verifier, and frames of every changed block on
the final render.

Audio audit: 52 clips, 0 with problems; no clipping, clicks or overlaps (peak
0.89). One full-track finding is from the recognizer writing numbers as digits:
"a thousand kilometers" is transcribed as 1000 (cue similarity 0.80). Accepted.

Changes after the first full render: the prograde question is one line
("prograde: drag up or down?", it overlapped the speed line); "shrinks the
orbit", "the orbit lifetime" (the recognizer heard "an" as "in"); "you subtract
omega cross r from v" (the spoken "minus" was dropped); "It came down in a
remote part of Australia. That was luck." and a separate one-sentence block
"So the density falls fast down low, and slowly higher up." (both had a short
voice hiccup at the end of a long clip); the title card says "about 9 minutes".

Changes after verification v1: #44 "from about five months to about one point
seven years" (it said "one and a half years"; the screen and the computation
give 1.69 years); #1 cites "Vallado §10.10.2, p. 833; §11.2, p. 851; §9.6.2,
p. 678" and row 1 records 11 July 1979 (pp. 833, 851) against 1980 (pp. 552,
678); #45 "twenty five years in a protected region after the mission"
(Shukla & Sawant 2024, abstract, p. 1). Layout: more space between "so A
depends on the attitude" and the quick-check fraction; the density-ratio arrow
is a chord from the 1000 km dot to the 150 km dot (it ran just below the axis
label); the drag-paradox spiral uses a larger height scale (250 → 400 km drawn
over 1.1 scene units, asserted to stay outside the Earth disc) and a thinner
trail, and the readout reaches 250 km / 7.75 km/s before the narration ends
("Watch the speed readout … the speed goes up, not down."); the density band is
labelled with a full-size ½ (\frac); the second recap key block follows the
first without the 1.5 s gap. Eq. 8-28 is on p. 551 (code comments corrected);
ω_E is cited to §3.2, p. 132 (page header).
