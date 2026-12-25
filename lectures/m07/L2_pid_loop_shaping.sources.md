# m07.L2 PID and loop shaping: claims table (v7)

Lecture: `L2_pid_loop_shaping.py`, script: `L2_pid_loop_shaping.script.md` (92 passages, 45 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition (fbswiki.org). Page numbers are chapter-page.
**Chen et al.** = S. Chen, C. Liu, W. Yao, J. Wang, S. Guo, Z. Liu, J. Liu, "A Novel αβ-Approximation Method Based on Numerical Integration for Discretizing Continuous Systems", arXiv:2601.09549, 2026.
**NTRS 19760023114** = E. A. Parrish, G. Cook, E. S. McVey, *Real Time Flight Simulation Methodology*, semi-annual report to NASA Langley, 1976, chapter 1 "Digital autopilot design".
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.4 | Survey of more than 11,000 controllers in refining, chemicals, pulp and paper: 97 % of the regulatory controllers had PID structure. | FBS §11, p. 11-1 |
| loop.2 | Error feedback e = r − y (Figure 11.1a). | FBS §11.1, p. 11-2 |
| loop.6 | Loop transfer function L = PC (GC in the lesson). | FBS §10.1, p. 10-2 |
| letters.1 | Proportional term: the instantaneous error. | FBS §11.1, p. 11-1 |
| letters.5 | Integral term: the integral of the error. | FBS §11.1, p. 11-1 |
| letters.7 | Derivative term: an estimate of the growth or decrease of the error in the future. | FBS §11.1, p. 11-1 |
| letters.10 | u = k_p e + k_i ∫e dt + k_d de/dt. | FBS §11.1, p. 11-2, Eq. (11.1) |
| noise.2 | High-frequency noise gives large variations of the control signal. | FBS §11.5, p. 11-19 |
| noise.5 | k_d s is replaced by k_d s/(1 + sT_f). τ_d in the lesson is T_f. | FBS §11.5, p. 11-19 |
| noise.6 | T_f = (k_d/k_p)/N with N from 5 to 20. | FBS §11.5, p. 11-19 |
| noise.7 | Large initial peak, caused by the derivative of the reference signal. | FBS §11.5, p. 11-20 |
| noise.8 | Setpoint weighting with γ = 0. Load disturbances and noise are answered in the same way. | FBS §11.5, p. 11-20, Eq. (11.15) |
| windup.1 | Integrator windup: the actuator saturates and the loop is broken. | FBS §11.4, p. 11-15 |
| windup.2 | Cruise control on a hill steep enough to saturate the throttle. The book uses 4° at 5 s and another car. The values of the lecture (6° for one minute, 1200 N) are chosen. | FBS §11.4, pp. 11-15 to 11-16, Example 11.5 |
| windup.6 | Back-calculation: extra feedback from the difference between the output of the actuator model and the controller output. | FBS §11.4, p. 11-16 |
| windup.7 | The integrator is reset, the overshoot becomes small. | FBS §11.4, p. 11-16 |
| windup.8 | Conditional integration. | FBS §11.4, Exercise 11.11, p. 11-26 |
| shape.2 | Response to a sinusoid: gain and phase. | FBS §6.3, p. 6-23 |
| shape.3 | S = 1/(1 + PC). | FBS §12.1, p. 12-3, Eq. (12.2) |
| shape.4 | Large loop gain gives good rejection of load disturbances and tracking. | FBS §12.3, p. 12-14 |
| shape.5 | T = PC/(1 + PC). | FBS §12.1, p. 12-3, Eq. (12.2); p. 12-4 |
| shape.6 | S + T = 1. | FBS §12.1, p. 12-4 |
| shape.7 | High loop gain at low frequencies, low loop gain at high frequencies. | FBS §12.3, p. 12-14 |
| shape.8 | Gain crossover: where |L| = 1. Loop shaping. | FBS §12.3, p. 12-14 |
| minus.3 | Negative feedback and the critical point. | FBS §10.1, p. 10-2 |
| minus.4 | An oscillation is kept up when the signal comes back unchanged. | FBS §10.1, p. 10-2, Eq. (10.1) |
| minus.5 | Condition for oscillation L(iω₀) = −1. | FBS §10.1, p. 10-2, Eq. (10.1) |
| minus.6 | Nyquist plot and critical point −1. | FBS §10.3, pp. 10-14 to 10-15 |
| minus.7 | g_m = 1/|L(iω_pc)|. The loop of the lecture is (2 + 1/s) · 8/((s+1)(s+2)(s+4)), chosen. | FBS §10.3, p. 10-15, Eq. (10.5) |
| minus.8 | φ_m = 180° + ∠L(iω_gc). | FBS §10.3, p. 10-15, Eq. (10.6) |
| minus.9 | More gain expands the Nyquist plot radially. | FBS §10.3, p. 10-15 |
| minus.10 | As above. | FBS §10.3, p. 10-15 |
| minus.11 | Reasonable values: φ_m from 30° to 60°, g_m from 2 to 5. | FBS §10.3, p. 10-17 |
| near.2 | φ_m = 70°, s_m = 0.27, highly oscillatory step response. **The gain margin differs from the book**, see "Checked against the source". | FBS §10.3, Example 10.8, pp. 10-16 to 10-17 |
| near.3 | The Nyquist curve is still close to the critical point (Figure 10.13a). | FBS §10.3, Example 10.8, pp. 10-16 to 10-17 |
| near.4 | Stability margin s_m = shortest distance of the curve to −1. | FBS §10.3, pp. 10-14 to 10-16 |
| near.5 | g_m ≥ M_s/(M_s − 1) and φ_m ≥ 2 arcsin(1/(2M_s)). With M_s = 2: 2 and 29°. | FBS §10.3, pp. 10-16 to 10-17, Eq. (10.7) |
| steps.1 | Steps of a computer controller: wait for the clock, read, compute, send. | FBS §11.5, p. 11-22 |
| steps.3 | α = 0 forward Euler, α = 1 backward Euler, α = 0.5 Tustin. | Chen et al. §II-A, p. 2, Eq. (7) |
| steps.7 | Left half plane maps to a disc with the centre 1 − 1/(2α) and the radius 1/(2α). | Chen et al. §II-B, pp. 3–4, Eqs. (14) and (15) |
| steps.8 | Tustin with pre-warping. The correction itself is not shown. | Chen et al. §II-C, p. 4, Eqs. (16) and (19) |
| steps.9 | Constant input over the sampling interval: Φ = e^{Ah}. Exact at the sampling times. | FBS §6.3, p. 6-27, Eqs. (6.27) and (6.28) |
| price.2 | Digital version of a continuous autopilot for a four-engine jet transport. | NTRS 19760023114, §1.1, pp. 2–3 |
| price.3 | Overshoot 27.3 % (continuous), 28.2 % (0.01 s), 41.0 % (0.1 s). Phase margin 27.4°, 26.7° (0.01 s), 21.0° (0.1 s). | NTRS 19760023114, Tables 1.1 and 1.2, p. 13 |
| price.4 | Choice of the sampling period from the allowed loss. | NTRS 19760023114, §1.0, p. 2 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| letters.2 to letters.4 | 1000 kg, drag ½v², engine lag 0.5 s; 3° = 513 N; k_p = 500 holds 19.0 m/s, 1000 holds 19.5 m/s | simulation, and the steady state solved directly |
| letters.6 | k_p = 500, k_i = 50: minimum 19.2 m/s, back to 20.0 m/s, integral 513 N | simulation |
| noise.2 to noise.5 | 0.1 m/s at 10 Hz: P 50 N, D (k_d = 500) 3142 N, with τ_d = 0.2 s 249 N | gain of the transfer functions |
| noise.7 | first push (k_p + k_d/τ_d)/k_p = 6 | initial value |
| windup.2 to windup.7 | 6° for 60 s, limit 1200 N, needed 1225 N; full power 7.4 s after the top, 26.5 m/s; with back-calculation (k_aw = 1/s) 20.7 m/s | simulation |
| shape.4, shape.5 | L = 100: S = 1/101, T = 0.990 | arithmetic |
| minus.7, minus.8 | gain margin 4.25, height 0.235, phase margin 53.7° | frequency response and polynomial of the closed loop |
| minus.10 | gain doubled: 2.1 and 25° | as above |
| near.2 | phase margin 69.8°, shortest distance 0.27 | as above |
| steps.5, steps.6 | 1 − 30 · 0.1 = −2 | arithmetic |

## Checked against the source

FBS Example 10.8 prints a gain margin of 266 for L = 0.38(s² + 0.1s + 0.55)/(s(s + 1)(s² + 0.06s + 0.5)). For this transfer function, Im L(iω) = 0 needs 0.96ω⁴ − 1.027ω² + 0.275 = 0, which has no real solution. The Nyquist curve never crosses the negative real axis, so the gain margin has no limit. The closed loop stays stable for every tested gain up to one million. The lecture says that, and does not repeat the number 266. The phase margin (70°) and the stability margin (0.27) of the book are confirmed.

## Pictures

Sketches without data: shower, tap, car, jet, satellite. The satellite curves are the answers of a mass on a spring with a damping of 0 and 0.7. The curves of the car, of L, S and T, all Nyquist plots, the step response of Example 10.8 and the frequency curve of Tustin are computed.

## Not shown on purpose

The gain crossover of the standard second-order loop and its link to the overshoot (D3). A pole mapped with Tustin or the zero-order hold, and the factor of backward Euler (D4, drills). The zero of a PI controller, the equation of the filter in steps, the delay margin, the pre-warping formula, the block matrix for the zero-order hold, the cost of a 100 Hz sample and hold (drills, notebook).
