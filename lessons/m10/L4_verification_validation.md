# M10 · L4 — Verification and validation

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m10.L4`

**After this lesson you can:**

1. Write verifiable requirements and trace them to tests.
2. Run a Monte Carlo dispersion campaign and state pass rates with confidence bounds.
3. Explain what changes from SIL to HIL to flight test.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m10.L4")   # recall first: the answer and the reason come after
```

### Two questions

* **Verification:** was the product done right? It gives objective
  evidence that every "shall" in the requirements is met.
* **Validation:** was the right product done? The system works as
  expected in its intended environment (NASA SE Handbook Rev 2, §5.4,
  p. 116). For a simulation model, validation asks how well the model
  reflects reality (Gundy-Burlet 2013, §III).

Your Lesson 1 checks verified the code. A comparison of the simulator
with flight logs (the drone lab) validates the model. A Monte Carlo
campaign checks the GNC design, but only **inside** the model: its result
depends on correct input uncertainties and a correct system model
(Hanson & Beard 2010, §1.2). Keep these claims apart in every report.

### Requirements you can verify

A good requirement says what the product shall do, with a measurable
value, its tolerance and the conditions, and it can be verified (NASA SE
Handbook Rev 2, App. C, pp. 236–239):

> **R-01** In hover at 1 m with the nominal sensor noise of Lesson 2, the
> position error shall stay within 0.1 m on each axis for $t \ge 3$ s
> after engagement.

"The vehicle shall hover precisely" cannot be verified: "-ly" words are
on NASA's list of unverifiable terms (App. C.4). Each requirement also
gets a **verification method**. ECSS-E-ST-10-02C Rev.1 (§5.2.2, p. 15)
uses four: **test** (including demonstration), **analysis** (including
similarity), **review of design**, **inspection**, in this order of
confidence (§4.2.2, p. 12). NASA uses analysis, demonstration, inspection
and test (Handbook, p. 108). ECSS counts checking source code against
coding standards as inspection (§5.2.2.5), so "no dynamic allocation in
the flight code" is verified by inspection (or a tool, like the L3
grader's symbol check). Both standards count modelling and computational
simulation as **analysis** (ECSS §5.2.2.3; NASA Handbook §6.1, p. 142,
names a Monte Carlo simulation as analysis). So "hover within 0.1 m" is
verified by analysis in SIL, then by test in HIL and in flight.

**Traceability** links them, in both directions (NASA Handbook §6.2,
p. 150). Every requirement must have at least one test (no gaps). Every
test must verify a known requirement (no **orphans**). A traceability
matrix is a table of the two. Your `trace_matrix` finds gaps and orphans
automatically. LADEE, for example, generated its verification matrix
automatically from naming conventions (Gundy-Burlet 2013, §§VI–VII).

### Monte Carlo dispersion campaigns

One nominal run proves little: inputs and processes are never completely
deterministic (Hanson & Beard 2010, §1.2). A **dispersion campaign**
samples the uncertain parameters and runs the closed loop many times. The
distributions should come from the people who know each subsystem; if a
distribution is not known, a uniform one is a conservative choice (Hanson
& Beard 2010, §2.4). This module uses:

| Parameter | Model in this module |
| --- | --- |
| Mass, inertia | uniform ± a tolerance (only bounds known) |
| Motor thrust constant (per motor) | uniform ± a few % |
| Gyro and accelerometer bias | normal, σ from the datasheet or your Module 5 lab |
| Noise | the sensor models of Lesson 2, new seed per run |

Uniform on $[-b, b]$ has $\sigma = b/\sqrt3$ (Hanson & Beard 2010,
App. D.6). Keep the seed and every sample: a reused seed regenerates the
same random sequence, which makes debugging possible (Hanson & Beard 2010,
§4.5). A failed run must be **reproducible** from its index alone. Never
"fix" a failure by rerunning with another seed. Investigate every failed
run (Hanson & Beard 2010, §3): which parameters were extreme, which
requirement failed, why.

The controller always uses the **nominal** parameters. The plant gets the
dispersed ones. The sensor biases are something the flight software does
not know.

```python
from gnclab import try_it
try_it("m10.dispersion")   # quick check: the answer and the reason come after
```

### How sure are you?

$n$ runs give $k$ passes. The pass fraction $k/n$ is only an estimate of
the true pass probability $p$. State it with a **confidence interval**.

* **Clopper–Pearson** ("exact"): the lower bound is the $p$ at which
  seeing $k$ or more passes has probability $\alpha/2$; the upper bound is
  the $p$ at which seeing $k$ or fewer has probability $\alpha/2$
  ($\alpha = 1 - \text{confidence}$). It is conservative: the coverage is at
  least the nominal one for every $p$. You can compute it with quantiles
  of the beta distribution (`scipy.stats.beta`). Find the parameters
  yourself. (Thulin 2013, §2.1; Hanson & Beard 2010, App. B.2.)
* **Wilson score:** solve $(\hat p - p)^2 = z^2 p(1-p)/n$ for $p$, with
  $z$ the normal quantile (Thulin 2013, §2.3). Usually shorter than
  Clopper–Pearson, because exact intervals are wider by construction
  (Thulin 2013, §1). It always stays inside $[0, 1]$ and keeps a non-zero
  width at $\hat p = 1$ (O'Neill 2021, §1). The "Wald" interval
  $\hat p \pm z\sqrt{\hat p(1-\hat p)/n}$ has erratic coverage and is
  not recommended (Thulin 2013, §2.3); at $\hat p = 1$ its width is zero.
  Do not use it for high-reliability claims.

The most useful special case: **zero failures**. If all $n$ runs pass, the
claim "$p \ge R$" holds with confidence $C$ when $R^n \le 1 - C$
(derivation **D7**; one-sided Clopper–Pearson bound, Thulin 2013, §2).
For $R = 0.99$ and $C = 0.9$ that is 230 runs. If you allow one failure,
the same claim needs 388 runs (check it with your `clopper_pearson`).
Plan the campaign size **before** you run it.

```python
from gnclab import try_it
try_it("m10.success-run", "m10.intervals")   # quick check: the answer and the reason come after
```

### The test report

ECSS-E-ST-10-02C Rev.1 fixes the content of a test report (Annex C,
pp. 42–43). It contains the scope, the test description, the test article
and set-up configuration, and the results, in these sections:

1. **Introduction** — purpose, objective, open issues, assumptions.
2. **Applicable and reference documents** — including the test procedure
   and test specification.
3. **Definitions and abbreviations.**
4. **Test results** — the data, the as-run procedure, the analysis and a
   synthesis.
5. **Anomalies** — deviations from the procedure, non-conformances
   including failures.
6. **Conclusions** — the requirements verified (traced to the
   verification matrix), conformance or deviation, the close-out
   judgement, open issues.

For this module, also state in it: software and model versions (commit
hash), the SIL configuration (rates, models, seeds, tools), the
dispersion tables, and per requirement the method, pass count and
confidence bound.

### From SIL to HIL

In **HIL** (hardware in the loop), the real flight computer runs the real
flight code. In the lab, a simulator on a PC computes the plant and sends
simulated sensor data to the flight computer over its real interface (a
serial link). The motor commands come back the same way. Compared with
SIL, the steps add (LADEE practice, Gundy-Burlet 2013, §V):

* **PIL** (processor in the loop): the code on a flight-like processor.
  LADEE used it to test software integration, timing, communications and
  the effect of communication delay on control. PIL and HIL are also the
  usual place for worst-case execution time analysis and memory profiling
  (NASA TM-20200012040, §3.2.4).
* **HIL** with the flight avionics: LADEE's highest-fidelity tests,
  with definitive answers on integrated performance and resource use.
* Real interfaces: LADEE's early interface tests found defects that would
  otherwise have appeared only in spacecraft integration.

In this lab's HIL, the sensors and the air are still simulated. Real
aerodynamics and real sensor errors come only in flight. Run the **same scenarios and pass criteria** at every level.
Then a difference between levels points to the cause.

---

## See it

Same vehicle, same true pass probability 0.97, three campaign sizes. How
far can the observed pass fraction move?

```python
%matplotlib inline
from gnclab.viz_m10 import pass_count_spread
pass_count_spread(p_true=0.97, ns=(30, 100, 300))
```

---

## Do it

Implement the **Lesson 4** functions: `clopper_pearson`, `wilson_interval`,
`success_run_n`, `sample_dispersions`, `monte_carlo`, `trace_matrix`.

```python
from gnclab import check
check("m10.L4")
```

## See it — with your own code

A small campaign (20 runs, about a minute). Which runs fail, and which
parameters do they share?

```python
import numpy as np
from workspace import m10_sixdof as sim

spec = {"mass_pct": 10, "inertia_pct": 10, "motor_pct": 5,
        "gyro_bias_sigma": 0.01, "accel_bias_sigma": 0.1}
res = sim.monte_carlo(20, seed=100, spec=spec, t_end=6.0)
print(f"{res['k']}/{res['n']} pass, 95% CI {np.round(res['ci'], 3)}")
d = sim.sample_dispersions(20, 100, spec)
for i in np.argsort(res["max_err"])[-3:]:
    print(i, round(res["max_err"][i], 3), "gyro bias", np.round(d["gyro_bias"][i], 4),
          "accel bias", np.round(d["accel_bias"][i], 3))
```

---

## Derive it (paper first)

**D7.** $n$ runs, all pass. Give the real-valued $n$ at which "pass
probability $\ge R$" reaches confidence $C$ exactly.

**D8.** Give the centre of the Wilson interval (the mean of the two roots).

```python
from gnclab import derive
derive("m10.D7", "...")   # symbols: C, R
derive("m10.D8", "...")   # symbols: k, n, z
```

---

## Drill it

`gnclab drill m10.L4` in a terminal. Then the module project:
`projects/m10_sil_verification_campaign.md`, and the drone lab
`labs/m10_autonomous_hover.md`.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m10.L4`.

1. 100 runs, 100 passes. What can you claim at 95 % confidence?
2. Which requirement in this module can SIL never verify, and why?
3. A run fails once in 500. Your colleague reruns it with a new seed and it
   passes. What do you say?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m10.L4`. It comes back at your next review.

## Go deeper (optional)

* ECSS-E-ST-10-02C Rev.1 (Space engineering — Verification), 2018:
  verification methods, levels and stages (ecss.nl).
* NASA Systems Engineering Handbook (NASA/SP-2016-6105 Rev 2), §5.3
  (product verification) and §5.4 (product validation).
* J. M. Hanson, B. B. Beard, "Applying Monte Carlo simulation to launch
  vehicle design and requirements analysis", NASA/TP-2010-216447.
* M. Thulin, "The cost of using exact confidence intervals for a binomial
  proportion", arXiv:1303.1288.
* A. Agresti, B. A. Coull, "Approximate is better than 'exact' for
  interval estimation of binomial proportions", The American Statistician
  52, 1998, pp. 119–126.
