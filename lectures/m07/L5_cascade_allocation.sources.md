# m07.L5 Cascaded loops and allocation: claims table (v7)

Lecture: `L5_cascade_allocation.py`, script: `L5_cascade_allocation.script.md` (99 passages, 20 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition (fbswiki.org). Page numbers are chapter-page.
**Lee et al.** = T. Lee, M. Leok, N. H. McClamroch, "Control of Complex Maneuvers for a Quadrotor UAV using Geometric Methods on SE(3)", arXiv:1003.2005.
**Demirbilek** = B. H. Demirbilek, "QuadSim: A Quadcopter Rotational Dynamics Simulation Framework For Reinforcement Learning Algorithms", arXiv:2202.07021.
**PX4** = PX4 User Guide (main branch, read on 2026-12-25): "Controller Diagrams", "Multicopter PID Tuning Guide" (section "Airmode & Mixer Saturation"), "Parameter Reference".
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| chain.4 | Fig. 1.13: three cascaded loops for the current, the velocity and the position of a drive. This structure is common. | FBS §1.5, pp. 1-16 to 1-17, Fig. 1.13 |
| chain.5 | The multicopter controllers are a cascade: position, velocity, attitude (angle), angular rate. | PX4 Guide, "Controller Diagrams" |
| split.3 | A finite difference of two noisy attitudes amplifies the noise of the rate. | M&C §12.2.1.1, p. 440 |
| split.5 | An inner loop reduces the effect of friction and of other disturbances before they reach the outer loop. | FBS §1.5, p. 1-17 |
| split.6 | The loops are tuned one after the other, starting with the inner loop. If the motor is replaced, only the inner controller has to be redesigned. | FBS §1.5, p. 1-17 |
| inner.3 | T = PC/(1 + PC). With a large loop gain at low frequency, T is close to 1. | FBS §12.1, pp. 12-3 to 12-4 |
| inner.4 | At high frequency the loop gain is small, and T goes to 0. | FBS §12.1, p. 12-4 |
| inner.6 | With a well-designed inner loop, the outer loop sees approximately an integrator. | FBS §1.5, p. 1-17 |
| apart.8 | VTOL aircraft: outer loop 1 rad/s, inner loop 10 rad/s. The approximation "may not be valid", so it must be verified. | FBS §12.6, Example 12.9, pp. 12-27 to 12-28 |
| props.3 | The thrust of each rotor is along the −b₃ axis of the body. | Lee et al. (arXiv:1003.2005) §II, p. 2 |
| props.7 | "Drag and thrust forces are proportional to the square of the propeller's speed." | Demirbilek (arXiv:2202.07021) §II, p. 1 |
| props.8 | The torque of each rotor is directly proportional to its thrust. | Lee et al. (arXiv:1003.2005) §II, p. 2 |
| props.9 | Two pairs of counter-rotating rotors. | Lee et al. (arXiv:1003.2005) §I, p. 1 |
| mixer.2 | Eq. (1): total thrust and the three moments are a linear 4 × 4 map of the four thrusts. The lecture doesn't show an entry. | Lee et al. (arXiv:1003.2005) §II, p. 2, Eq. (1) |
| weak.2 | d = 0.315 m, c_τf = 8.004 × 10⁻³ m. | Lee et al. (arXiv:1003.2005) §VII, p. 7 |
| full.7 | The total thrust points along −b₃, so a turn about b₃ doesn't change its direction. | Lee et al. (arXiv:1003.2005) §II, p. 2 |
| full.8 | Yaw is deprioritized because multicopters have much less control authority in yaw, and it "is not critical for stable hovering or 3D navigation". | PX4 parameter reference, MC_YAW_WEIGHT |
| empty.4 | Airmode off: the torque is reduced. With zero thrust there is no attitude correction. | PX4 Guide, "Airmode & Mixer Saturation" |
| empty.5 | Airmode: the thrust is raised, so that the full correction is possible. | PX4 Guide, "Airmode & Mixer Saturation" |
| empty.6 | With Airmode, a vehicle that oscillates because of too high gains can climb at zero throttle. | PX4 Guide, "Airmode & Mixer Saturation" |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| split.4 | 5° sin(πt) at 200 Hz with 1σ = 0.05°: √2 · 0.05° · 200 = 14.1°/s of noise, true rate at most 15.7°/s | closed form, sample with seed 3 |
| split.7, split.8 | satellite of lecture 4 (150°, 0.05 N m): one rule 59° too far and 106 s, two loops with at most 4°/s without overshoot and 60 s | simulation. The gains are not shown |
| inner.8 | outer gain 4, inner crossover 40 rad/s: crossover of the outer loop at 3.98 rad/s | closed form |
| apart.4 to apart.6 | outer gain 4 with an inner loop 10, 2, 1 and 0.5 times as fast | simulation. No overshoot is said or shown as a number |
| weak.4 | 0.315 / 0.008004 = 39.4 | closed form |
| full.2 to full.4 | 18 N, roll 0.15, pitch −0.10, yaw 0.10 N m, arm 0.125 m, k = 0.016 m, limits 0.3 to 6 N: largest motor 6.8 N. Cut at 6 N: 55 % of the roll and 32 % of the pitch are left | the example values of the lesson |
| full.10 | yaw turned down until the largest motor is at 6 N: about half of it is left, thrust, roll and pitch are exact | same |

## Pictures

Sketches without data: captain, helmsman and ship, drone from the side and from above, seesaw, propeller, water tap, door. The lag of the motor in p_apart_10 is a sketch. In p_weak_2 the lever and k_yaw are drawn to the same scale. The bars of the motors in p_full_2 to p_full_10 are sorted by size and carry no motor numbers. In p_props_8 to p_props_10 the arrows show the direction of spin, not the torque.

## Not shown on purpose

The closed outer loop, its damping ratio and its natural frequency (D8 and a drill). The mixer matrix, a row of it, its inverse and the thrust of a motor from a formula (D7 and a drill). Which pair of motors speeds up for a yaw torque (self-check of the lesson): the lecture only asks it. The factor of the yaw as a number.
