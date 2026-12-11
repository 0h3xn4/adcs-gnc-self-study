# Verification v1: m04.L4 "TLEs, SGP4 and ground tracks"

> **Note (2026-12-11):** the scratchpad scripts that this record cites
> were not kept, so the numeric checks cannot be re-run from the
> repository. To re-check a number, recompute it independently. New
> verification scripts are kept in the private `gnclab-sources`
> repository (see `lectures/README.md`).

Verifier: independent agent. Lecture: lectures/m04/L4_tle_sgp4.py (46 `say` blocks incl. `key_after`; 33 cited, 13 uncited). Render: scratchpad lectures_v4/m04/L4.mp4 (521.3 s = 8.7 min, 46 narration clips; title card "about 9 minutes" correct).
Claims table lectures/m04/L4_tle_sgp4.sources.md not trusted; every claim re-checked against the source.
Pages opened as page IMAGES: Vallado pp. 105, 106, 107, 120, 121, 122, 132, 134, 135, 136, 140, 169, 170, 180, 183, 188, 220, 231, 232, 233, 247, 262, 263, 551, 565, 659, 676, 692, 693, 696, 697, 698; Vallado table of contents (section page ranges). Open sources (pdftotext per page): Levit & Marshall 2010 (arXiv:1002.2277v1) pp. 1–6; Acciarini et al. 2024 (arXiv:2402.04830v5) pp. 1–3. Package files: sgp4 2.27 README (`sgp4-2.27.dist-info/METADATA`, introduction and "Usage"), `sgp4/io.py` (`twoline2rv`, `compute_checksum`).
Numbers recomputed with /home/user/.venv-gnclab/bin/python (scratchpad v_m04L4/chk.py: own column parser, own checksum, own epoch and B* decoding, own two-body Kepler conversion and RIC frame, own GMST from Eq. 3-47, own geodetic iteration with Vallado p.132 R = 6378.1363 km and e = 0.081819221456; SGP4 from the `sgp4` library): 69/69 characters; checksums 1 and 2 valid; fields 51.6439, 211.2001, 0007417 → 0.0007417, 17.6667, 85.6398, 15.50103472; epoch 2019-12-09 16:38:29 UTC; B* = +0.38792 × 10⁻⁴; period 92.9 min; mean-as-osculating offset 7.64 km (6.84 radial, −2.50 along-track, 2.30 cross-track); θ_GMST = 327.76°; 0.9 s × ω⊕R = 419 m; Table 3-6 TEME − J2000 = 9.78 km; max φ_gd − φ_gc = 0.192° (≈ 21 km); ground track max latitude 51.8°, ascending crossings 92.84 min apart at −133.4° and −157.0° → shift 23.59° west, Earth's turn 23.27°, TEME node drift −0.32°; pass over 48° N, 11° E, 500 m: rise −2.52 min, el(0) = 12.8°, max 52.4° at +2.87 min, set +8.25 min (10.8 min), above 15°: 5.18 min. All on-screen numbers agree.
Conventions: the lecture uses the lesson's: r_PEF = R3(θ_GMST) r_TEME with the passive R3 of Module 1 (Vallado ROT3, Eq. 3-90); θ_GMST from Eq. (3-47) with the UTC epoch used as UT1 (lesson); geodetic latitude = angle of the ellipsoid normal (p.134); sin(el) = û·d/|d| with d = r_sat − r_station in Earth-fixed coordinates (Eq. 4-6 and p.263, ρ_Z/ρ with Z = third row of ROT2(90° − φ_gd)ROT3(λ) = û). Same as lessons/m04/L4_tle_sgp4.md.

| say # | first words | verdict | evidence | required change |
|---|---|---|---|---|
| 1 | "Welcome to the last lesson of Module four. Here is a real case. ESA flew two satellites" | CONFIRMED | Levit & Marshall §2, p.3: ESA uses TLEs from the public catalogue to "initially screen" its SSO spacecraft ERS2 and ENVISAT; "For screening against all other potentially conjuncting objects, only TLEs are used". Screen "(screening as of 2009)" matches the cited Flohrer et al. 2009 | none |
| 2 | "For most other objects, these element sets are the only data an operator has" | CONFIRMED | Levit & Marshall §1, p.2: for the majority of other objects the only source of knowledge at an operator's disposal is the public TLE sets; Acciarini §1, p.2: TLE → osculating not possible without errors/assumptions, use recommended only with a simplified-perturbations propagator (§2.1, p.3: SGP4 "the only one recommended"). Layout issue: see frame review | none |
| 3 | "This is lesson four, the last one of Module four" | OK-uncited | course map; m04 has L1–L4; m05 title "Estimation I: least squares and the Kalman filter" (gnclab/content/m05.py) | none |
| 4 | "First, a short look back at drag. Drag pulls against the velocity relative to the air" | CONFIRMED | p.551 Eq. (8-28) a_drag ∝ −v_rel/|v_rel| (Eq. 8-28 is on p.551, cited correctly); p.565 exponential model; p.676 drag paradox: speeds up as it spirals in. Thumbnails match | none (optional: p.565 states the exponential decay as the simple model's assumption, as accepted in the L3 verification) |
| 5 | "By the end, you can do three things" (key) | OK-uncited | goals = lesson objectives | none |
| 6 | "Here is the plan. Five ideas, then a short recap" | OK-uncited | agenda: 5 chapters + Recap | none |
| 7 | "Here is a real element set for the International Space Station" | UNSUPPORTED (screen line 2) | sgp4 2.27 README "Usage": this ISS set, verbatim; Acciarini p.2: two lines of 69 characters each; the US Space Force "routinely tracks objects in space and publicly releases their TLE elements" (narration: CONFIRMED). But the screen caption under the shown set reads "ISS · from the sgp4 library documentation / published by the US Space Force", which says that this 2019 set was published by the USSF. No source read gives the provenance of this set; Vallado p.105 names AFSPC as the public distributor | Screen line 2: "TLEs are released by the US Space Force" (generic), or drop it |
| 8 | "Line two holds the orbit. Inclination, the node, eccentricity" | CONFIRMED | p.107 Fig. 2-19 (field order and "Mean Motion (rev/day)"); io.py columns 9–16, 18–25, 27–33, 35–42, 44–51, 53–63; values recomputed | none |
| 9 | "Watch the eccentricity. Its decimal point is implied" | CONFIRMED | p.107 Fig. 2-19 caption: implied decimal points; io.py `float('0.' + line[26:33])`; e = 0.0007417 < 0.001 (computed) | none |
| 10 | "Line one holds the epoch, in UTC. Nineteen means twenty nineteen" | CONFIRMED | p.106: "The time is based on UTC"; io.py: year < 57 → 20xx, else 19xx; computed 9 Dec 2019, 16:38 UTC | none |
| 11 | "Next comes B star, a drag like term, per Earth radius" | CONFIRMED | p.106: B*, "a drag-like parameter"; p.107 Fig. 2-19 "Bstar (/ER)", B* in canonical units; io.py mantissa with implied point and exponent; +0.38792 × 10⁻⁴ (computed, = library) | none |
| 12 | "The last digit of each line is a checksum" | CONFIRMED | io.py `compute_checksum`: digits of columns 1–68, '-' counts 1, mod 10; screen rule identical | none (optional: "Add all digits" → "Add the digits of the first sixty eight columns", as on screen) |
| 13 | "Time for a quick check. A TLE shows a negative B star" | OK-uncited | question | none |
| 14 | "No. B star is a free parameter of the orbit fit" | CONFIRMED | p.106 footnote †: "an arbitrary free parameter in differential correction", may be unrelated to drag (maneuvers, SRP, third body, gravity mismodelling), "can even appear as a negative number"; Acciarini p.2: Bstar "often absorbs force model errors" | none |
| 15 | "A TLE is a fitted product. Decode each field" (key) | CONFIRMED | Acciarini p.2: SP theory + observations processed by batch least squares produce a single TLE; p.107 implied decimal points; io.py checksum | none |
| 16 | "The numbers in a TLE are mean elements" | CONFIRMED | p.106: "In fact, all the values are means"; Acciarini p.2 (fit; use only with SP propagator); p.698: mean elements of the analytical theories are "not interchangeable" | none |
| 17 | "SGP four is an analytic theory. It needs no step by step integration" | CONFIRMED | Acciarini p.2: general perturbations = analytical solutions, very fast to evaluate, versus numerical integration; p.698: gravity truncated to a few zonal terms, static density field with exponential decay; README: SDP4 for 225 min or longer, selected automatically. Period 92.9 min, library branch "n" (computed) | none |
| 18 | "Before I show it. You load the TLE numbers into a Kepler conversion" | OK-uncited | question | none |
| 19 | "Let's compute it at the epoch. SGP four puts the ISS here" | OK-uncited | computed: 7.64 km ("more than seven", "≈ 7.6 km"); the dot is placed by the radial (6.8 km) and along-track (−2.5 km) components | none (optional: the picture is the in-plane projection, 7.3 km, of the 7.6 km offset; "in-plane view" under the legend) |
| 20 | "In plain words, mean elements leave out the short periodic wiggles of J two" | UNSUPPORTED (screen equation) | p.693 (Kozai): a = ā + Δa_SP, but e = e₀ + Δe_LP + Δe_SP and likewise i, ω, Ω carry long-periodic terms; short-periodic variations caused by J2. The narration ("leave out the short periodic wiggles", "Osculating elements contain them") is CONFIRMED; "kilometers" = the computed 7.6 km. The screen "osculating = mean + short-periodic J2 terms" is an equality that drops the long-periodic terms | Screen: "osculating = mean + periodic J2 terms" (or "+ short-periodic J2 terms + …") |
| 21 | "Even used correctly, SGP four is not precise" | CONFIRMED | p.692: Knowles: these theories are "at best, about 1 km in total position error at epoch, with significant growth"; README: satellites deviate from the TLE orbits by 1–3 km/day; Levit & Marshall pp.5–6: about 1.5 km/day, bias 0.8 ± 0.3 km. Fan captioned "sketch: quoted rates" | none |
| 22 | "TLE elements are mean elements. Use them only with SGP four" (key) | CONFIRMED | as #16, #21 | none |
| 23 | "SGP four gives position and velocity in kilometers, in a frame called TEME" | CONFIRMED | p.231: SGP4 produces ephemerides in "true equator, mean equinox"; the result of SGP4 propagations is in TEME; README: km and km/s, centred on the Earth "but does not rotate with it" | none |
| 24 | "To reach the Earth, turn about z by one angle" | CONFIRMED | p.233 Eq. (3-90) r_PEF = ROT3(θ_GMST1982) r_TEME, rotation about Z (using UT1); polar motion "historically neglected" for GP work. Screen equation = Eq. (3-90) second line (ROT3 → R3). Layout issue: see frame review | none |
| 25 | "The angle comes from one formula, a cubic polynomial in time" | CONFIRMED | p.188 Eq. (3-47) and Algorithm 15 (T_UT1 = (JD_UT1 − 2451545.0)/36525): both screen lines and T_UT1 verbatim; p.180: T_UT1 = Julian centuries since J2000; p.183: JD 2451545.0 = 1 Jan 2000, 12:00. p.188 lies in §3.5.2 (pp.184–190). 327.8° computed | none |
| 26 | "The formula wants UT one. The TLE epoch is in UTC" | CONFIRMED | p.180: UTC designed to follow UT1 within ±0.9 s; p.106: TLE time based on UTC; 419 m → "≈ 420 m" (computed); course convention = lesson | none |
| 27 | "Time for a quick check. Can you treat TEME like J two thousand?" | OK-uncited | question | none |
| 28 | "No. In the book's example from April two thousand four" | CONFIRMED | p.220 Example 3-14: April 6, 2004; p.232 Table 3-6: TEME and J2000 rows → 9.78 km ("about ten", "≈ 9.8 km"); caption: precession effect "becomes larger as the epoch date increases from January 1, 2000" | none |
| 29 | "SGP four speaks TEME. One turn by GMST brings it to the Earth" (key) | CONFIRMED | pp.231–233, Eq. (3-90); Table 3-6 | none |
| 30 | "Now put the orbit on a map. The ground track is the path" | CONFIRMED | p.120: groundtracks are the locus of points on the Earth directly below the satellite. Track computed (SGP4 + GMST + geodetic) | none |
| 31 | "Before I show it. Where does the next revolution start" | OK-uncited | question | none |
| 32 | "West. While the ISS flies one orbit, the Earth turns under it" | CONFIRMED | p.121 Fig. 2-20: the Earth moves under the orbital plane; p.121: the end of one revolution shifts to the west; p.122: 15°/sidereal hr | none |
| 33 | "Let's measure it. One orbit takes about ninety three minutes" | CONFIRMED | computed: 92.8 min, 23.3°, 23.6°, node drift −0.32° = the difference; p.659: J2 regression of the node "for direct orbits" (the ISS is direct); lesson two | none |
| 34 | "Each orbit, the track moves west by the Earth's turn during that orbit, plus a little node drift" (key) | UNSUPPORTED (general rule from one case) | p.659: the node regresses (moves west) only "for direct orbits"; for retrograde orbits (e.g. Sun-synchronous) it moves east and the shift shrinks (the lesson says so). The key sentence states the ISS result as a general rule | "For a direct orbit like the ISS, the track moves west each orbit by the Earth's turn, plus a little node drift." |
| 35 | "A ground station sits on the Earth ellipsoid. Its up direction is the surface normal" | CONFIRMED | p.134: geodetic latitude = angle between the equatorial plane and the normal to the ellipsoid; p.136 Fig. 3-3: φ_gd vertex off the centre, φ_gc referenced to the centre; p.262: SEZ Z axis = ROT2(90° − φ_gd) = the normal. "flattening exaggerated" on screen | none (optional: cite p.134 for the definition and p.262 for "up") |
| 36 | "Let's compute the gap for the real Earth" | CONFIRMED (citation section wrong) | p.132: e⊕ = 0.081819221456; p.140 Eq. (3-11), valid on the surface; max 0.192° (computed); p.170: mixing them "can cause errors up to about 20 km". But p.170 lies in §3.4.4 (starts p.169), not §3.4.3 | Citation: "§3.4.4, p. 170" (the lesson has the same slip) |
| 37 | "Now draw the line of sight, d, from the station to the satellite" | CONFIRMED | p.262 Eq. (4-6) ρ_ECEF = r_ECEF − r_site,ECEF; p.263 sin(el) = ρ_Z/ρ, Fig. 4-6 (el above the horizon plane). Screen d = r_sat − r_station, "both Earth-fixed", sin(el) = û·d/|d| equal (up component = ρ_Z) | none |
| 38 | "Let's compute one pass. The station sits at forty eight degrees north" | WRONG (sentence 2 vs the plot) | computed: the ISS rises 2.5 min BEFORE the epoch; at the epoch it is already at 12.8°; the plot shows the curve crossing 0° left of the "0" tick. "Right at the TLE epoch, the ISS rises" contradicts the screen. 52.4° → "about fifty two" and 10.8 min → "within eleven minutes": correct | "Just before the TLE epoch, the ISS rises, climbs to about fifty two degrees, and sets again within eleven minutes." |
| 39 | "The lower atmosphere delays radio signals. A simple fix is an elevation mask" | CONFIRMED | p.247 (§4.2.1): the troposphere tends to delay signals; "A simple solution uses a 15 deg elevation mask" | none |
| 40 | "Time for a quick check. How long is the ISS above that mask?" | OK-uncited | question | none |
| 41 | "About five minutes. Only the part of the curve above the line counts" | OK-uncited | computed 5.18 min → "≈ 5 min" | none |
| 42 | "Elevation is the angle of the line of sight above the local horizon" (key) | CONFIRMED | pp.262–263; D8 named, not given | none |
| 43 | "Here are the five ideas again, one picture each" | OK-uncited | transition | none |
| 44 | "A TLE is a fitted product. Decode it field by field" (recap, key) | CONFIRMED | repeats #15, #16, #21 | none |
| 45 | "SGP four speaks TEME, and GMST turns it to the Earth" (recap, key) | CONFIRMED | repeats #24, #32, #37; "moves west each orbit" holds for LEO (p.121; at GEO the point repeats, footnote p.121). Thumbnails match captions | none |
| 46 | "Next, open the lesson notebook. Write the nine functions" | OK-uncited | instruction; nine functions, `gnclab check m04.L4`, the notebook's prediction prompt and D8 match the lesson | none |

## Counts (46 blocks)

- CONFIRMED: 30 (1, 2, 4, 8, 9, 10, 11, 12, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 28, 29, 30, 32, 33, 35, 36, 37, 39, 42, 44, 45)
- WRONG: 1 (#38 "Right at the TLE epoch, the ISS rises" while the plot shows the rise at −2.5 min)
- UNSUPPORTED: 3 (#7 screen "published by the US Space Force" under this set; #20 screen "osculating = mean + short-periodic J2 terms"; #34 general westward node drift)
- OK-uncited: 12 (3, 5, 6, 13, 18, 19, 27, 31, 40, 41, 43, 46)

Total 30 + 1 + 3 + 12 = 46. One citation fix inside a CONFIRMED block: #36 §3.4.3 → §3.4.4.

## Writer's open issues (extra check)

- The lesson's 2008 ISS TLE: the lecture does not use or mention it. It shows the set from the sgp4 2.27 README "Usage" (verbatim, checked) and says so on screen and in the narration.
- Eq. (8-28) page: the lecture cites "§8.6.2, p. 551, Eq. (8-28)" (#4). The page image confirms Eq. (8-28) on p.551. p.552 appears nowhere in the lecture.

## On-screen formulas and numbers

All correct: both TLE lines (README); 69 characters; field values; e = 0.0007417; 2019, day 343.69 → 9 Dec 2019, 16:38 UTC; year rule 57–99 → 19xx, 00–56 → 20xx; B* = +0.38792 × 10⁻⁴ per Earth radius; checksum rule; |Δr| ≈ 7.6 km; fan 1 km + 1 to 3 km/day; r_PEF = R3(θ_GMST) r_TEME (Eq. 3-90); Eq. (3-47) and T_UT1 (Algorithm 15) verbatim; θ_GMST ≈ 327.8°; |UT1 − UTC| ≤ 0.9 s; 0.9 s × ω⊕R ≈ 420 m; ≈ 9.8 km; T ≈ 92.8 min, Earth turns 23.3°, SGP4 track 23.6° west; φ_gd − φ_gc ≤ 0.19°; d = r_sat − r_station, sin(el) = û·d/|d|; ≈ 52°; mask 15°; ≈ 5 min. Issues: #20 screen equation (above); #7 caption (above); the θ_GMST arc (frame review).

## Frame review (frame at the end of every block; 1 frame/s over 352–370 s; full 1920×1080 crops at 29.0, 104.4, 129.1, 233.6, 288.8, 392.1 s)

- 17.7–29.0 s (#2): "other propagator" is wider than its red chip; the "o" and the "r" cross the border and the red arrow tip touches the "o". Fix: chip width about 4.4 (or two lines).
- 94.2–176.3 s (#8–#15): in the small TLE overview the field boxes touch each other (51.6439 | 211.2001 | 0007417) and the mean-motion box touches the next digit "2"; the checksum boxes sit on the line ends. Fix: larger box buff with a gap, alternate colours, or underlines.
- 113.7–129.1 s (#10): the year box (cols 19–20) and the day box (cols 21–32) overlap; their shared edge cuts through the "9" and the "3". Fix: one box with a divider tick, or a gap between the two boxes.
- 278.1–288.8 s (#24), and the recap thumbnail at 495.9–507.0 s: the θ_GMST label touches the Earth rim and the green arc. The arc labelled θ_GMST is the 32° clockwise wedge, while θ_GMST = 327.8° counter-clockwise from x̂_TEME; #25 then says "about three hundred twenty eight degrees". Fix: draw the 327.8° arc counter-clockwise with an arrowhead, or label it "θ_GMST = 327.8° (≡ −32.2°)", and move the label off the rim.
- 349.9–398.7 s (#30–#34): every caption inside the map ("ISS via SGP4 · grid only, no coastlines", the question, "each new track starts further west", "SGP4 track: 23.6° west (+ node drift)", "T ≈ 92.8 min: Earth turns 23.3°") lies on the grid; vertical grid lines cross the letters. Fix: put the captions outside the map frame or on a filled box. Optional: "(+ node drift)" reads as an addition to 23.6°; "23.6° = 23.3° + node drift" is clearer.
- 435.5–448.9 s (#38): narration and plot disagree on the rise time (see WRONG #38).
- 494.5–495.9 s: 1.4 s silence between recap blocks #44 and #45 (in long_silences; not a prediction pause).
- Track animation (#30) finishes at about 360 s, inside its block; the second track (#32) and the westward arrow appear while "further west" is said. No content outside the grid; the render reports 0 visual findings. Only the TLE overview is below the phone minimum (deliberate, every named field is shown again at full size).

## Audio

Not a listen check. The render JSON has take warnings on 26 blocks of the form "delete: 'matrix'" and "replace: 'matrix atle' → 'a tle'" (#1, #2, #5, #7, #10, #13, #15–#18, #19, #21, #22, #23, #25, #26, #27, #29, #30, #32, #33, #38, #40, #44, #45, #46): the take reference expands the spelled acronyms (E S A, T L E, S G P, U T C, G M S T) to the matrix-symbol form, and Whisper did not hear "matrix", so these look like a checker artefact, not a spoken "matrix". The writer must confirm this in the audio audit. Also listed: "plain" heard as "plane" (#19, recogniser ambiguity), digit readings ("two zero one nine", "zero zero zero") and seven short hiccups (40–70 ms) in six blocks.

## Examiner rule (drills m04.tle, m04.ground; derivation D8)

No spoiler found. Not shown or spoken: a checksum sum (g_checksum; only the rule, as in the lesson, and the code only asserts validity); a semi-major axis from a mean motion (g_tle_sma; computed internally, never shown); a longitude from a right ascension and GMST (g_longitude; the top view has no longitude value); the spherical-Earth elevation formula and the coverage angle (D8, g_elevation, g_coverage: only the vector definition of the lesson, and "Derive the spherical Earth version yourself, in derivation D eight"); the J2-versus-SGP4 difference curve (notebook prediction). The B* decoding of the shown field (" 38792-4") is at the level of the lesson's two worked B* examples (g_bstar asks for random fields). Chapters 2 and 3 answer the lesson's "Check yourself" questions 1 and 2, which the lesson's Read section already answers; these are not drill items.

## Claims table

Consistent in count with the lecture (36 rows: 33 cited blocks plus rows 14, 31, 33 for the computed blocks #19, #38, #41). Row 4 / the on-screen table: "published by the US Space Force" must become generic with #7. Row 15 and the screen table: "osculating = mean + short-periodic J2 terms" → "periodic" with #20. Row 27 needs "for direct orbits" with #34. Row 29 and the lesson: §3.4.3 → §3.4.4 for p.170. Row 31 correctly says the ISS rises 2.5 min before the epoch; fix the lecture (#38), not the row. The intro paragraph and the code comment give R = 6378.137 km as "Vallado p.132"; p.132 gives R⊕ = 6378.1363 km (6378.137 is the WGS-84 value). Recomputed with 6378.1363 km: every shown number is unchanged.

## Optional points

- #12: "Add all digits" → "Add the digits of the first sixty eight columns" (the screen says columns 1–68).
- #19: the double arrow shows the in-plane part (7.3 km) of the 7.6 km offset; caption "in-plane view".
- #35: add p.134 (definition of geodetic latitude) and p.262 (up = SEZ Z axis) to the citation.
- #4: p.565 gives the exponential decay as the simple model's assumption ("In the simple model, the air thins out exponentially").
- #28: the Table 3-6 caption says the gap grows "as the epoch date increases from January 1, 2000"; "the later the date after two thousand" is closer.
