# m10.L2 Closed-loop software-in-the-loop: claims table (v7)

Lecture: `L2_closed_loop_sil.py`, script: `L2_closed_loop_sil.script.md` (94 passages, 24 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition v3.1.5, printed pages (chapter-page).
**NASA, H. Grip, 27 May 2021** = H. Grip, "Surviving an In-Flight Anomaly: What Happened on Ingenuity's Sixth Flight", NASA Science blog, 27 May 2021.
**NASA Tech Briefs NPO-30689, 2004** = M. Shahabuddin, W. Reinholtz, "Simulation Testing of Embedded Flight Software", NASA Tech Briefs, February 2004, p. 5, NTRS 20110016745.
**Martin & Sarras 2016** = P. Martin, I. Sarras, "A semi-global model-based state observer for the quadrotor using only inertial measurements", arXiv:1510.03249v2.
**PX4 parameters** = PX4-Autopilot, src/modules/control_allocator/module.yaml and src/modules/mc_att_control/mc_att_control_params.yaml (main branch, December 2026).
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Flight six, 91st sol, climb to 10 m, a flight of 150 m to take pictures. About 54 seconds into the flight the trouble began. | NASA, H. Grip, 27 May 2021 |
| open.2 | Roll and pitch excursions of more than 20 degrees and spikes in power. The delay of the signal (minutes) is general knowledge. | NASA, H. Grip, 27 May 2021 |
| open.4 | One image was lost, and all later images came with wrong time stamps, so the algorithm corrected with old information. | NASA, H. Grip, 27 May 2021 |
| open.6 | It landed safely about 5 m from the intended place. | NASA, H. Grip, 27 May 2021 |
| wall.3 | Testing on the target CPU needs an expensive test bed, testers take turns, debugging tools are missing. The timing of a workstation differs from the target. | NASA Tech Briefs NPO-30689, 2004 |
| chain.3 | Cascade control: the primary controller sets the reference of the secondary controller. | FBS §15.4, p. 15-18 |
| chain.6 | "A tight feedback in the inner loop reduces effects of disturbances and uncertainties", and it simplifies the outer loop. | FBS §15.4, p. 15-19 |
| chain.7 | The example wants 1 rad/s for the position, and the inner loop is designed for 10 rad/s. | FBS Example 12.9, pp. 12-27, 12-28 |
| chain.8 | The design uses the approximation that the roll angle can be commanded directly. | FBS Example 12.9, p. 12-27 |
| chain.10 | "Design is done loop by loop starting with the inner loop." | FBS §15.4, p. 15-19 |
| hold.6 | Integral action gives zero error in steady state, if there is one. | FBS §11.1, p. 11-4 |
| point.2 | F = m v̇ in an inertial frame. The subtraction of gravity is the definition of the lesson. | M&C §3.3.1, p. 79 |
| point.6 | The rows and columns of an attitude matrix are the axes of one frame, written in the other one. | M&C §2.4, p. 27 |
| point.8 | The error quaternion, Eq. (7.2). M&C write q ⊗ q_c⁻¹, the lecture only names it. | M&C §7.2, Eq. (7.2), p. 289 |
| point.10 | The factor sign(δq₄) gives the shorter path. | M&C §7.2, Eq. (7.12), p. 291 |
| point.13 | CA_METHOD has the simple clipping as one choice and a sequential desaturation as another one. MC_YAW_WEIGHT: yaw gets less weight than roll and pitch. | PX4 parameters CA_METHOD, MC_YAW_WEIGHT |
| feel.6 | "The specific acceleration vector (i.e. all the external forces except gravity)." | Martin & Sarras 2016, §II, p. 2 |
| feel.7 | Using the accelerometer as an inclinometer is the usual assumption and a "rather poor dynamic approximation". | Martin & Sarras 2016, §I, p. 1 |
| feel.9 | In the simple model only −T/m is left, along the z axis of the body. | Martin & Sarras 2016, §II, p. 2 |
| feel.11 | The drag of the propellers is small, but it dominates the first two accelerometer readings, and the paper builds an observer on it. | Martin & Sarras 2016, §§I–II, pp. 1–2 |
| blend.6 | The propagation of the quaternion with the closed form. | M&C §6.2.2, Eqs. (6.60)–(6.61), p. 251 |
| blend.9 | Complementary filtering: one sensor is slow but accurate, the other one fast but drifting, and G₁ + G₂ = 1. | FBS §15.4, pp. 15-23, 15-24 |
| blend.13 | One vector measurement does not give a whole attitude. TRIAD needs two. | M&C §5.1, p. 184 |
| rules.11 | Two reasons in the article: the "stability margin" for errors in timing and vision, and that the images are not used in the last phase of the descent. | NASA, H. Grip, 27 May 2021 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
All results come from our own simulation: a drone of 0.80 kg, 250 steps in a second, our own gains, noise and biases of the sensors. Its code is not in the repository, because the learner writes such a simulation. The key numbers were computed a second time with small separate models.

| Passage | Number | Second way |
|---|---|---|
| hold.5, hold.6 | drone 10 % heavier: 25 cm too low without the I part. With it 6 cm after 20 s, 1 cm after 40 s | only the vertical motion |
| feel.12 | accelerometer alone: on the ground after 6.3 s | simulation only |
| blend.2 | gyro alone: down is wrong by 7° after 10 s, by 21° after 30 s. Bias 0.57 and 0.46° per second | rotation vector |
| blend.3 | about 0.4 m away after 30 s, 420 m after 60 s | point mass: 0.4 m and 440 m |
| blend.11, blend.13 | with the filter: wrong by 1.07° at most, heading 20° after 60 s | bias times time for the heading |
| rules.5 | hover: 3.2 cm at most from the third second on. Step: inside 15 cm after 1.1 s, 4 cm over. Estimate 0.98° in 30 s of hover | step with one axis and small angles: 1.1 s, 5 cm |
| rules.8, rules.9 | delay from 4 s on: 0.15 s changes nothing, 0.30 s gives more than 20° after 7 s | the linear loop can take 0.23 s |

## Pictures

The curves are the stored results. The filters in blend.9 are first-order sketches with the property from the book. The nose in point.7 (right side) is a sketch without a number.

## Not shown on purpose

The formula for the error with a wrong mass (D3) and for the tilt error with a bias (D4), only results for our own drone. How gains are chosen, what the share k means as a time, the exact way to build the heading (the lecture only says that the simple way is nearly right, as the lesson does), the entries of the mixer, what the estimate does while the drone accelerates (notebook question), and how the grader runs its scenarios.
