# m10.L4 Verification and validation: claims table (v7)

Lecture: `L4_verification_validation.py`, script: `L4_verification_validation.script.md` (101 passages, 37 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**Ariane 501 report** = J. L. Lions et al., *Ariane 5 Flight 501 Failure, Report by the Inquiry Board*, Paris, 19 July 1996 (sections, the copy has no page numbers).
**NASA SE Handbook** = *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, NTRS 20170001761.
**Hanson & Beard 2010** = J. M. Hanson, B. B. Beard, *Applying Monte Carlo Simulation to Launch Vehicle Design and Requirements Analysis*, NASA/TP-2010-216447.
**Thulin 2013** = M. Thulin, *The cost of using exact confidence intervals for a binomial proportion*, arXiv:1303.1288.
**O'Neill 2021** = B. O'Neill, *Mathematical properties and finite-population correction for the Wilson score interval*, arXiv:2109.12464.
**Gundy-Burlet 2013** = K. Gundy-Burlet, *Validation and Verification of LADEE Models and Software*, AIAA 2013, NTRS 20130011682.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | 4 June 1996, maiden flight of Ariane 5, launched from Kourou. | Ariane 501 report, Foreword; §1.1 |
| open.2 | Nominal behaviour until 36 s after the ignition of the main engine, failure of the inertial reference system at 36.7 s, break-up under aerodynamic loads, self-destruction. | Ariane 501 report, §§1.1, 2.1 |
| open.3 | A 64-bit floating-point number was converted to a 16-bit signed integer and was too large. The backup unit had failed just before for the same reason. (32,767 is the largest 16-bit signed integer.) | Ariane 501 report, §2.1 |
| open.4 | The software was not changed, because it had worked well on Ariane 4. | Ariane 501 report, §2.2 |
| open.5 | The early trajectory of Ariane 5 has much higher horizontal velocities. The specification of the unit did not contain the trajectory data of Ariane 5 as a requirement. | Ariane 501 report, §§2.1, 2.3 |
| two.2 | Verification: "the product was done right", evidence that every "shall" statement is met. | NASA SE Handbook, §5.4, p. 116 |
| two.3 | Validation: "the right product was done", it works as expected in its intended environment. | NASA SE Handbook, §5.4, p. 116 |
| two.5 | The real units were left out of the closed-loop simulation tests, for reasons that the Board calls technically valid. With them, the failure could have been detected. | Ariane 501 report, §2.3 |
| two.6 | For a simulation model: verification asks how well it solves the equations, validation how well it reflects reality. | Gundy-Burlet 2013, §III, p. 3 |
| two.8 | The results depend heavily on correct uncertainties and a correct model (p. 5). In the end, the simulation should be validated with flight data (p. 19). | Hanson & Beard 2010, §1.2, p. 5; §3, p. 19 |
| words.3 | List of unverifiable terms: easy, fast, safe, robust, quickly, easily, clearly, other "ly" words. | NASA SE Handbook, App. C.4, p. 239 |
| words.4 | Complete with tolerances (p. 236), criteria for the verification can be stated (p. 239). The requirement is R-01 of the lesson. | NASA SE Handbook, App. C.2, p. 236; App. C.4, p. 239 |
| words.6 | Inspection, with the example of the red flag at the safety pin. | NASA SE Handbook, §5.3, p. 108 |
| words.7 | Demonstration, with the example of the controls that the pilot shall reach. Test: detailed data. Analysis: mathematical models. | NASA SE Handbook, §5.3, p. 108 |
| words.9 | Analysis includes modelling and simulation (p. 108). A Monte Carlo simulation (analysis) and real tests on a few key cases (p. 142). | NASA SE Handbook, p. 108; p. 142 |
| links.5 | Bidirectional traceability between requirements and test plans and procedures. | NASA SE Handbook, §6.2.1.2.2, p. 152 |
| links.6 | LADEE: a system of naming conventions, from which a manifest of all expected test artifacts was generated. The names on screen follow the pattern of the paper, "wheel" is our example. | Gundy-Burlet 2013, §VI, p. 5 |
| dice.2 | Inputs and processes are never completely deterministic. | Hanson & Beard 2010, §1.2, p. 5 |
| dice.4 | Fig. 1: vary each uncertainty, end-to-end simulation, loop many times, statistics. Models: propulsion, aerodynamics, winds. The trajectory simulations for Ares I are named on p. 29. | Hanson & Beard 2010, §1.1, p. 4 |
| dice.5 | The distributions should come from the experts of the subsystem. If they are not known, a uniform distribution is typically a conservative choice. | Hanson & Beard 2010, §2.3.3 and §2.4, p. 14 |
| spread.1 | Any failed run should always be investigated, even if some failures are allowed. It points to a problem in the simulation or in the design. | Hanson & Beard 2010, §3, p. 19 |
| spread.2 | The entire sequence can be regenerated if the seed is reused, "a boon to debugging". | Hanson & Beard 2010, §4.5, p. 29 |
| spread.10 | Underestimated input variations usually lead to underestimated output variations (p. 8). Early in a program, sufficient uncertainty has to be included (p. 5). | Hanson & Beard 2010, §1.5, p. 8; §1.2, p. 5 |
| sure.4 | Definition of the lower end: the p at which k or more successes have the probability α/2. | Thulin 2013, §2.1, p. 3, Eq. (1); Hanson & Beard 2010, App. B.2, p. 60 |
| sure.5 | α/2 = 2.5 % for 95 %. | Thulin 2013, §2.1, p. 3, Eq. (1) |
| sure.6 | Definition of the upper end: k or fewer successes have the probability α/2. | Thulin 2013, §2.1, p. 3, Eq. (2) |
| sure.8 | The exact interval covers the true value with at least 1 − α, for all p. | Thulin 2013, abstract and §1, pp. 1, 2 |
| sure.9 | Exact intervals are wider by construction than the best approximate ones. Wilson comes from a quadratic equation. | Thulin 2013, §1, p. 2; §2.3, p. 6; O'Neill 2021, §1, p. 4 |
| sure.11 | The Wald interval has erratic coverage and is not recommended. Its zero width for p̂ = 1 is computed. | Thulin 2013, §2.3, p. 6 |
| green.5 | Binomial formula with zero failures, and the one-sided bound. The rule Rⁿ ≤ 1 − C is in the lesson. | Hanson & Beard 2010, App. B.2, p. 58; Thulin 2013, §2.1, p. 4 |
| green.9 | Table 2: failure fraction 0.0027, consumer risk 10 %: 852 runs with no failure, 1,440 with one. A typical practice is 2,000 samples. | Hanson & Beard 2010, §4.1, p. 24, Table 2 |
| green.11 | It is not acceptable to keep increasing the number of runs, and to stop as soon as the required level is met. | Hanson & Beard 2010, §4.1, p. 25 |
| sky.2 | PIL: inexpensive flight-like processors, for integration, timing, communication, and the effect of the delay on the control. | Gundy-Burlet 2013, §V, pp. 4, 5 |
| sky.3 | HIL: flight avionics engineering units, highest fidelity. | Gundy-Burlet 2013, §V, p. 5 |
| sky.6 | The "Travelling Road Show": interface tests at the places where the payloads and subsystems were developed. Where it was not done, critical defects were found in the integration of the spacecraft. | Gundy-Burlet 2013, §V, p. 5 |
| sky.8 | The unit was qualified alone. Recommendation R2: a test facility with as much real equipment as feasible, realistic input data, complete closed-loop tests. | Ariane 501 report, §2.3; §4, R2 |
| sky.9 | Quoted as a saying in the box "Methods of Verification". | NASA SE Handbook, §5.3, p. 108 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
All results of our drone come from a small model of the vertical motion alone: the pilot of lecture 2 holds the height, mass and thrust differ by at most 10 % (even distribution), 10 s. The limit of 30 cm is our own.

| Passage | Number | Second way |
|---|---|---|
| dice.8 | 10 % heavier: 23 cm. 10 % less thrust: 26 cm | differential equation solver |
| dice.9, dice.11 | three campaigns of 40 (seeds 1, 2, 3): 40, 38 and 36 good | same drones, limit from the solver |
| spread.3, spread.5 | 400 drones (seed 1): 374 good, 26 not, all of them heavy and weak, 51 cm at most | same |
| spread.9 | 400 drones with 5 %: all good. Even the worst corner sinks only 24 cm | same |
| sure.1 | true share 92.4 % | area in the square of mass and thrust |
| sure.4 to sure.6 | 36 of 40: 76 % to 97 % | beta quantiles |
| sure.8 | 50 campaigns (seeds 1 to 50): the true share is inside each time | same |
| sure.12 | 374 of 400: 91 % to 96 % | beta quantiles |
| green.2 to green.4 | 1 in 13. All 40 good: 4 %. All 20 good: 20 % | - |
| green.7, green.8 | 230 without a failure, 388 with one (R = 0.99, C = 0.9, numbers of the lesson) | sums of the binomial formula |
| green.9 | 852 and 1,440 | table of the source, computed again |

## Pictures

The two paths in open.5 and the ticks on the list are sketches. The curve in words.5 is an example with the limit of R-01. The table in the chapter about gaps is an example. The coin in green.11 is one computed sequence that was picked, because it shows the effect in one picture.

## Not shown on purpose

The number of flights as a formula (D7), the middle of the Wilson interval (D8), the quantiles that give the exact interval directly (the lesson asks to find them), the bound after n good flights, the value of 100 good flights at 95 % (question of the lesson, the lecture only points to it), the spread of an even distribution, the share outside of k sigma, which requirement a simulation can never verify, what to say to a colleague who only repeats a run with a new seed, and which parameters matter in the learner's own simulator.

## Gap

ECSS-E-ST-10-02C, which the lesson cites, can't be reached from here. The lecture makes no claim that rests on it: it uses the four methods of the NASA handbook.
