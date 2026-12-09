# Batch status (lectures). Pipeline per lecture: writer -> verifier -> writer applies fixes -> I check render summary + audits + frames -> copy video to media/ -> ship in batches (branch from main, PR via gh api, squash merge, release; see CLAUDE.md).
# Two writers in flight (+ verifiers). Prompts: mkprompt.py writer|verifier MM L (+ CONTINUE_NOTE.md for lectures with files on disk).
m01/L4_kinematics: DONE (2026-12-08): 8.8 min, clean render, audio audit clean, frames reviewed. media/M01_L4_Kinematics.mp4. To ship with m02 L2/L3.
m02/L1_inertia: DONE, merged earlier. Re-rendered 2026-12-09 (9.0 min, 0 findings, 0 take warnings): media/M02_L1_Inertia.mp4.
m02/L2_euler_equations: DONE (2026-12-08): 9.75 min, verified (0 WRONG; 2 UNSUPPORTED fixed), clean render and audits, frames checked. media/M02_L2_Euler_Equations.mp4. Ships with m01 L4, m02 L3.
m02/L3_axisymmetric: DONE (2026-12-08): 8.6 min, verified (1 WRONG spoiler layout, 3 UNSUPPORTED fixed; lesson list order fixed), clean render and audits. media/M02_L3_Axisymmetric.mp4. Re-rendered 2026-12-09 with respellings (precession, noo-tation, oblate all heard right): media updated.
m02/L4_numerics: DONE (2026-12-08): 8.1 min, verified (2 WRONG, 4 UNSUPPORTED fixed), clean render and audits (take warning on "1962" is a checker number-format false positive; Whisper hears it right). media/M02_L4_Numerics.mp4.
m03/L1_two_body: DONE (2026-12-08): 8.6 min, verified (0 WRONG, 5 UNSUPPORTED + 7 layout fixed), clean render and audits (9 recogniser items only), frames checked. media/M03_L1_Two_Body.mp4. Re-rendered 2026-12-09 with apoapsis respelling (8.5 min, 0 visual).
m03/L2_orbital_elements: DONE (2026-12-09): 8.2 min, verified (0 WRONG, 3 UNSUPPORTED, ~10 layout fixed), clean render and audits, frames checked. media/M03_L2_Orbital_Elements.mp4.
m03/L3_kepler_propagation: DONE (2026-12-08): 10.1 min, verified (1 WRONG, 4 UNSUPPORTED, small text, 6 overlaps fixed), clean render and audits ("nu"->"new" is a homophone), frames checked. media/M03_L3_Kepler_Propagation.mp4.
m03/L4_frames_and_time: DONE (2026-12-09): 10.3 min, verified (1 WRONG, 4 UNSUPPORTED, layout, 8 pronunciation clips fixed), clean render, respelled words listen-checked, frames checked. media/M03_L4_Frames_and_Time.mp4.
m04/L1_cowell_and_j2: DONE (2026-12-09): 8.4 min, verified (1 WRONG, 5 UNSUPPORTED, layout fixed), clean render and audits, key words listen-checked, frames checked. media/M04_L1_Cowell_and_J2.mp4. Lesson fixed (J2/J3 ~427; along-track cite).
m04/L2_secular_j2: DONE (8.3 min; v1 fixes applied, frames + osculating listen-check OK; media/M04_L2_Secular_J2.mp4)
m04/L3_drag: DONE (2026-12-09): 8.8 min, verified (1 WRONG, 2 UNSUPPORTED, layout fixed), clean render and audits, frames checked. media/M04_L3_Drag.mp4.
m04/L4_tle_sgp4: DONE (2026-12-09): 8.7 min, verified (1 WRONG, 3 UNSUPPORTED, layout fixed), acronym clips re-synthesized, recap wording fixed, frames checked. media/M04_L4_TLE_SGP4.mp4.
m05/L1_least_squares: DONE (2026-12-09): 8.6 min, verified (2 WRONG, 2 UNSUPPORTED, layout fixed), clean render, Cholesky and recap listen-checked, frames checked. media/M05_L1_Least_Squares.mp4.
m05/L2_kalman_filter: DONE (2026-12-09): 8.3 min, verified (1 WRONG, 1 UNSUPPORTED, layout fixed), clean render, flagged clips listen-checked, frames checked. media/M05_L2_Kalman_Filter.mp4.
m05/L3_discretization: verified (2 WRONG, 2 UNSUPPORTED, layout, Gauss respelled); writer applying fixes. Lesson fixed (Allan deviation is in Module 6).
m05/L4_consistency: writer running
m06/L1_ekf: writer running
m06/L2_sensor_models: writer running
Shipped: Module 3 + M04 L1 in PR 48 (aa7038b), release PR 49 (0.3.0); M04 L2-L4 in PR 50 (090f83f), release PR 51 (0.4.0, f41b2cb). Next: Module 5.
Note: unspaced acronyms (RK4, EKF) are spoken as plain letters (checked with phonon_text); only spaced capitals become 'matrix ...'.
Releases: create in the GitHub UI (REST release creation is refused for this session type, HTTP 403): v0.2.0 on 47e84e4, v0.3.0 on 07d69ab, v0.4.0 on f41b2cb.
PHONON_RESPELL (2026-12-08): added precess*, nutation, sidereal. M02 L3 (already shipped) says "procession"/"mutation": re-render it (cached clips without these words stay as they are) and ship the fix with Module 3.
PHONON_RESPELL (2026-12-09): added apoapsis, oblate, perifocal (3 of 3 seeds each). Tested and NOT added: conic and equinoctial (already said right; Whisper only spells them differently), Vallado (no respelling clean; writers say "the book"). Re-render queue after this: M02 L3 (oblate x4), M03 L1 (apoapsis 368.7 s), M03 L4 (apoapsis 544.8 s).
PHONON_RESPELL (2026-12-09, later): nutation is now "noo-tation" ("new-tation" gave "mutation" in 2 M02 L3 clips; "noo-tation" 6/6 clean in context). M03 L1 done. Re-render M02 L3 and M03 L4 again (done, shipped).
Take checker note: it accepts one-letter slips ("mutation" for "nutation"); listen-check new technical terms with resp/clipchk.py-style transcripts, not only the take warnings.
Container restarts (3 on 2026-12-08/09) kill all running renders; files on disk and the scratchpad survive. Since restart 3: at most 2 heavy jobs (full renders, audio audits) at a time, through lectures/pipeline/renderslot.sh (copy in the scratchpad). After a restart: commit WIP, then tell every running agent to restart its last render through the slot script.
Tool fix (2026-12-09): take_reference() joins spelled acronyms before the take check; before, 'T L E' was expected as 'matrix T, L E' and every acronym sentence got false take warnings.
Note: Cholesky needs no respelling (clean in 4 of 6 seeds; 'Ko-lesky' is heard as 'Kolesky'). Elevation is the angle above the horizon, not 'measured from up' (M05 L1 verifier).
Respelling tests (M05 L3): 'Gauss' needs none (6 of 6 clean). 'Phi' is said 'fee' (valid); 'fie'/'Fye' are heard as 'five', so no respelling.
Parallel sessions (2026-12-09): Module 7 session_01HJsmieDbzvJ5zvxg7WSzEk (branch claude/lectures-m07), Module 8 session_01HJsmifqCB2MAoUFTPn4Piv (claude/lectures-m08), Module 9 session_01HJsmie2jAFCuqkBzuGXQeA (claude/lectures-m09), Module 10 session_01HJsmieRS9YpavCdYz9NAoa (claude/lectures-m10). Guide: lectures/pipeline/CHILD_SESSION.md. They report to this session; their status files are lectures/pipeline/status/mNN.md on their branches; renders come in transfer/mNN/ (never shipped). This session: M05 and M06, final check of every lecture, all shipping.
Shipping (from 2026-12-09): the repo allows auto-merge. After opening a PR, enable it with: gh api repos/0h3xn4/adcs-gnc-self-study/pulls/<n>/ccr/auto_merge -X PUT -f merge_method=squash (merges when CI passes; still check the result).
