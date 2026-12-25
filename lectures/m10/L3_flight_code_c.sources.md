# m10.L3 Flight code in C: claims table (v7)

Lecture: `L3_flight_code_c.py`, script: `L3_flight_code_c.script.md` (97 passages, 30 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**GAO/IMTEC-92-26** = U.S. General Accounting Office, *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia*, February 1992 (pages of the PDF).
**Holzmann P10** = G. J. Holzmann, *The Power of Ten: Rules for Developing Safety Critical Code*, NASA/JPL (pages of the PDF).
**Bagnara et al. 2021** = R. Bagnara, A. Bagnara, P. M. Hill, *A Rationale-Based Classification of MISRA C Guidelines*, arXiv:2112.12823.
**Bagnara et al. 2021b** = R. Bagnara et al., *Correct Approximation of IEEE 754 Floating-Point Arithmetic for Program Verification*, arXiv:1903.06119.
**N1256** = ISO/IEC 9899:TC3, Committee Draft WG14/N1256, 2007.
**FBS** = K. J. Åström, R. M. Murray, *Feedback Systems*, 2nd ed., electronic edition v3.1.5, printed pages (chapter-page).
**Caparroz et al. 2026** = M. Caparroz et al., *Anti-Windup in PID Control: Review, Analysis, and New Tuning Directions*, arXiv:2606.01959.
**Benner & Liu 2026** = P. Benner, X. Liu, *Mixed-precision iterative refinement for low-rank Lyapunov equations*, arXiv:2510.02126v3.
**Gundy-Burlet 2013** = K. Gundy-Burlet, *Validation and Verification of LADEE Models and Software*, AIAA 2013, NTRS 20130011682.
**GCC manual** = Using the GNU Compiler Collection, section "Options That Control Optimization".
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | Patriot battery at Dhahran, Saudi Arabia, February 1991, running for more than 100 hours. | GAO/IMTEC-92-26, pp. 1, 9 |
| open.2 | The range gate (where to look next) is calculated from the speed of the target and the time. | GAO/IMTEC-92-26, pp. 4, 5 |
| open.3 | It looked in the wrong place, did not see the Scud, and 28 soldiers died. | GAO/IMTEC-92-26, pp. 1, 9 |
| open.5 | Time was counted in tenths of a second as a whole number and multiplied with a value of 24 bits. The table on p. 15 gives 0.3433 s after 100 h. | GAO/IMTEC-92-26, pp. 5, 6, 15 |
| open.6 | 687 m of shift after 100 h (p. 15). The modified software reached Dhahran on the next day (p. 9). | GAO/IMTEC-92-26, pp. 9, 15 |
| move.4 | Safety-critical code at JPL is written in C, one reason is the long history and the many tools. | Holzmann P10, pp. 1, 2 |
| move.5 | LADEE: models were built first, and the C code was generated from them. | Gundy-Burlet 2013, p. 1 |
| rules.1 | Most guidelines have well over a hundred rules. To be effective, the set has to be small. The ten rules are called strict by the author. | Holzmann P10, pp. 1, 2 |
| rules.2 | Rule 3 is about dynamic memory after the start. | Holzmann P10, p. 2, Rule 3 |
| rules.4 | Dir 4.12: fragments fill the memory until there is none left, and the time of an allocation varies. Forgetting to free memory: Holzmann Rule 3 as well. | Bagnara et al. 2021, pp. 7, 8 |
| rules.5 | No dynamic memory allocation after initialization. | Holzmann P10, p. 2, Rule 3 |
| rules.6 | Rule 17.2: no recursion, because the size of the stack is hard to bound, and an overflow of the stack is serious. | Bagnara et al. 2021, p. 8 |
| rules.7 | All loops have a fixed upper bound. | Holzmann P10, p. 2, Rule 2 |
| rules.13 | The caller has to check the return value of each function. The numbers 0 and negative are from the contract. | Holzmann P10, p. 4, Rule 7 |
| guard.5 | Comparisons with a NaN are "unordered": neither greater nor less. | N1256 §7.12.14, p. 240 |
| guard.6 | `isfinite` is true for zero, subnormal and normal numbers, false for infinity and NaN. | N1256 §7.12.3.2, p. 216 |
| limit.3 | Large peak in the control signal from the derivative of the reference. With γ = 0 the derivative acts on the output only. | FBS §11.5, p. 11-20 |
| limit.4 | In Eq. (11.15) dr/dt is zero for a constant reference, so both forms are equal. | FBS §11.5, p. 11-20 |
| limit.5 | When the actuator saturates, the system runs as an open loop. | FBS §11.4, p. 11-15 |
| limit.7 | The integral term keeps growing. The error must have the opposite sign for a long time before it is back to normal. | FBS §11.4, p. 11-15 |
| limit.8 | Name and effect of integrator windup. The curves are our own simulation. | FBS §11.4, p. 11-15 |
| limit.9 | Conditional integration (clamping), Algorithm 2: integrate only while the output is not saturated. | Caparroz et al. 2026, §3, p. 8; p. 11 |
| digits.2 | binary64 has 53 bits, binary32 has 24 bits of significand. 16 and 7 digits are bits times log₁₀2. | Benner & Liu 2026, Table 1.1, p. 3 |
| digits.9 | Absorption: the result of the operation is equal to one of the operands. | Bagnara et al. 2021b, §1.3, p. 6 |
| digits.13 | Time as an integer in tenths, multiplied by 1/10, which has no finite binary form and was chopped to 24 bits. | GAO/IMTEC-92-26, pp. 5, 6 |
| digits.14 | The error grows with the running time (p. 6). A shift of 20 % after 8 h (p. 7). A reboot sets the clock to zero, and the warning said "very long run times" without a number (p. 9). | GAO/IMTEC-92-26, pp. 6, 7, 9 |
| twin.6 | Compilers may rearrange floating-point code, and mathematical libraries often give little guarantee about their results. | Bagnara et al. 2021b, §1, p. 2 |
| twin.12 | -ffast-math sets -ffinite-math-only, which allows the compiler to assume that there are no NaNs or infinities. | GCC manual, Optimize Options |
| twin.13 | Rule 10: all warnings on, at the most pedantic setting, from the first day, and no warning left. | Holzmann P10, p. 5, Rule 10 |
| twin.14 | The unit tests were kept as a regression suite. Processor-in-the-loop on flight-like processors, then hardware-in-the-loop. | Gundy-Burlet 2013, §§V–VI, pp. 4, 5 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| Passage | Number | Second way |
|---|---|---|
| open.5, open.6 | 1/10 chopped after 23 places behind the binary point: a rest of 9.5 · 10⁻⁸, 0.3433 s in 100 h, 687 m (table of the report) | integer arithmetic |
| rules.11 | the function `add`: 1, then 2 | - |
| guard.3 | sum 0.2, 0.3, 0.2, then NaN for ever | - |
| guard.12, guard.13 | quarter turn of (1, 0) written in place: (0, 0) | - |
| limit.8, limit.9 | rate loop with a limited motor, command 0 to 1.5 rad/s: 25 % over (25.5), with conditional integration 2 % (2.3) | exact steps of the plant: 25.5 % and 2.5 % |
| digits.2 | 53 bits are 16.0 digits, 24 bits are 7.2 digits | - |
| digits.6, digits.7 | float clock with 1 ms: 70 s slow after 1 h, fast after 5 h, stops after 6.99 h at 32768 s | the same clock as a C program, and a count per power of two |
| digits.9 | gap between two floats at 32768: 3.9 ms | power of two |
| digits.11 | 86 400 000 ms in a day | - |
| twin.8 | 2,000 inputs, one PI step: 1.1 · 10⁻¹⁶ with another order, 1.6 · 10⁻⁷ in float | own controller, other inputs: same size |
| twin.12 | gcc 13.3 -O2: isfinite(NaN) is 0. With -ffast-math: 1 | run in this session |

## Pictures

The curves are the stored results. The kick in limit.3 is a sketch. The numbers in twin.5 are an example, computed with another order of one product. The grid in twin.4 names the kinds of input that the lesson asks for.

## Not shown on purpose

The polynomial for the normalisation without a root (D5), the transfer functions of the two orders of integration (D6), a number for one step of the contract's rate controller, a general rule for the gap between two floats, why "unchanged" is better than "reset" (question of the lesson), and the answers to the questions of the section "Check yourself". The C code on screen (a static sum, a clock, a quarter turn, a limiter) isn't part of `gnc.c`.

## Lesson text and source

The lesson's example for a float clock is one day (86,400 s). The lecture lets the clock start at zero, where the rounding of each step also makes it slow and then fast before it stops. Both agree with float arithmetic.
