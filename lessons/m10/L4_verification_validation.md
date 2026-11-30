# M10 · L4 — Verification and validation

**Read:** ~10 min · **Work:** 2–3 h · **Grader:** `gnclab check m10.L4`

**After this lesson you can:**

1. Write verifiable requirements and trace them to tests.
2. Run a Monte Carlo dispersion campaign and state pass rates with confidence bounds.
3. Explain what changes from SIL to HIL to flight test.

---

## Read

### Two questions

* **Verification:** did we build the thing right? The system meets its
  specified requirements.
* **Validation:** did we build the right thing? The requirements and the
  models fit the real mission and the real vehicle.

Your Lesson 1 checks verified the code. A comparison of the simulator
with flight logs (the drone lab) validates the model. A Monte Carlo
campaign verifies the GNC design, but only **inside** the model. Keep
these claims apart in every report.

### Requirements you can verify

A good requirement has one subject, one measurable quantity, a limit, and
the conditions:

> **R-01** In hover at 1 m with the sensor noise of Table 2, the position
> error shall stay within 0.1 m on each axis for $t \ge 3$ s after
> engagement.

"The vehicle shall hover precisely" cannot be verified. Each requirement
also gets a **verification method**. ECSS (ECSS-E-ST-10-02) uses four:
**test**, **analysis**, **review of design**, **inspection**. NASA uses
test, analysis, inspection and demonstration. "No dynamic allocation in
the flight code" is verified by inspection (or a tool, like the L3
grader's symbol check). "Hover within 0.1 m" is verified by test in SIL,
then HIL, then flight.

**Traceability** links them. Every requirement must have at least one
test (no gaps). Every test must verify a known requirement (no
**orphans**). A traceability matrix is a table of the two. Your
`trace_matrix` finds gaps and orphans automatically. Real projects run
such checks on every release.

### Monte Carlo dispersion campaigns

One nominal run proves little: the real vehicle is never nominal. A
**dispersion campaign** samples the uncertain parameters and runs the
closed loop many times:

| Parameter | Typical model |
| --- | --- |
| Mass, inertia | uniform ± a tolerance (only bounds known) |
| Motor thrust constant (per motor) | uniform ± a few % |
| Gyro and accelerometer bias | normal, σ from the datasheet or your Module 5 lab |
| Noise | the sensor models of Lesson 2, new seed per run |

Uniform on $[-b, b]$ has $\sigma = b/\sqrt3$. Keep the seed and every
sample. A failed run must be **reproducible** from its index alone. Never
"fix" a failure by rerunning with another seed. Investigate it: which
parameters were extreme, which requirement failed, why.

The controller always uses the **nominal** parameters. The plant gets the
dispersed ones. The sensor biases are something the flight software does
not know.

### How sure are you?

$n$ runs give $k$ passes. The pass fraction $k/n$ is only an estimate of
the true pass probability $p$. State it with a **confidence interval**.

* **Clopper–Pearson** ("exact"): the lower bound is the $p$ at which
  seeing $k$ or more passes has probability $\alpha/2$; the upper bound is
  the $p$ at which seeing $k$ or fewer has probability $\alpha/2$
  ($\alpha = 1 - $ confidence). It is conservative: the true coverage is at
  least the nominal one. You can compute it with quantiles of the beta
  distribution (`scipy.stats.beta`). Find the parameters yourself.
* **Wilson score:** solve $(\hat p - p)^2 = z^2 p(1-p)/n$ for $p$, with
  $z$ the normal quantile. Shorter than Clopper–Pearson, and still sensible
  at $\hat p = 1$. The common "Wald" interval $\hat p \pm z\sqrt{\hat p(1-\hat p)/n}$
  collapses to zero width at $\hat p = 1$. Do not use it for
  high-reliability claims.

The most useful special case: **zero failures**. If all $n$ runs pass, the
claim "$p \ge R$" holds with confidence $C$ when $R^n \le 1 - C$
(derivation **D7**). For $R = 0.99$ and $C = 0.9$ that is 230 runs, often
quoted in interviews. One failure raises the number a lot. Plan the
campaign size **before** you run it.

### The test report

A short ECSS-style test report has a fixed structure. The reader finds
each item in the same place:

1. **Purpose and scope** — which requirements, which item (software
   version, model version, commit hash).
2. **References** — requirement document, test procedure.
3. **Test set-up** — SIL configuration, rates, models, seeds, tools.
4. **Procedure** — scenarios and dispersions (tables).
5. **Results** — per requirement: method, pass/fail, the numbers, the
   confidence bound, plots.
6. **Non-conformances** — every failure, its analysis and its status.
7. **Conclusion** — which requirements are verified, at what level
   (SIL/HIL/flight).

### From SIL to HIL

In **HIL** (hardware in the loop), the real flight computer runs the real
flight code. A real-time simulator on a PC computes the plant and sends
simulated sensor data to the flight computer over its real interfaces
(here: a serial link). The motor commands come back the same way. Compared
with SIL, HIL adds:

* the real processor, compiler and floating-point unit (that alone is
  sometimes called **PIL**, processor in the loop),
* real timing: task scheduling, jitter, interrupt load, communication
  latency, and the question whether everything fits in its period,
* the real interfaces: byte order, scaling, packet loss, start-up order,
  watchdogs.

HIL does not add real aerodynamics or real sensor errors. Those come only
in flight. Run the **same scenarios and pass criteria** at every level.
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

1. 100 runs, 100 passes. What can you claim at 95 % confidence?
2. Which requirement in this module can SIL never verify, and why?
3. A run fails once in 500. Your colleague reruns it with a new seed and it
   passes. What do you say?

## Go deeper (optional)

* ECSS-E-ST-10-02 (Space engineering — Verification): verification
  methods, levels and stages.
* NASA Systems Engineering Handbook (NASA/SP-2016-6105 Rev 2), the
  chapters on product verification and validation.
* A. Agresti, B. A. Coull, "Approximate is better than 'exact' for
  interval estimation of binomial proportions", The American Statistician,
  1998.
