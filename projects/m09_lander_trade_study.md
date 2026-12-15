# M09 project — Lander guidance trade study: polynomial vs convex

**Time:** 6–8 h · **Prerequisite:** all three Module 9 lessons pass their
graders · **Result:** a portfolio piece for lander GNC roles

## Scenario

A lander team must choose the terminal-descent guidance for a Mars-like
vehicle: the closed-form minimum-energy law of Lesson 2, or the convex
minimum-fuel guidance of Lesson 3. The GNC lead wants numbers, not
opinions: fuel, constraint margins, and robustness to dispersions in the
initial state. You write the trade study.

Use the Lesson 3 vehicle (`P` in the L3 "See it" cell) as the nominal case.
Its masses, $I_{sp}$ and thrust bounds are from the Mars example in the
Malyuta Tutorial (arXiv:2106.09125, Eq. 108, p. 47); gravity, initial state
and glide slope are the course's own (sources in `sources/m09.md`).
Put all code in `projects/m09/` (your own files) and use only your
workspace functions plus numpy, scipy, cvxpy and matplotlib.

## Tasks

1. **Nominal comparison.** For the nominal case, find the best $t_f$ for
   each method (L2: `select_tgo` with $a_{max}$ from $T_{max}/m_{wet}$; L3:
   `tof_search`). Report fuel, $t_f$, peak and minimum thrust, and the
   minimum glide-slope margin. Plot thrust magnitude versus time for both
   on one figure.
2. **Same-$t_f$ comparison.** Fix $t_f$ to the convex optimum. Fly the
   polynomial law with the same $t_f$. Which constraints does it violate,
   and by how much?
3. **Closed-loop simulation.** Write a 3-DOF simulator with mass depletion
   ($\dot m = -\|\mathbf T\|/(I_{sp}g_0)$), thrust saturation to
   $[T_{min}, T_{max}]$ and a guidance update rate of 2 Hz. For convex
   guidance, re-solve from the current state at each update (shrink $t_f$,
   keep $N$ or reduce it) or track the open-loop solution — state which,
   and why.
4. **Monte Carlo.** 200 runs per method. Disperse the initial position
   (σ = 50 m per axis), velocity (σ = 5 m/s per axis) and mass (σ = 10 kg),
   and add a thrust-magnitude error (σ = 1 %, constant per run). Use a fixed
   random seed. Report for each method: landing position and velocity
   error (mean, 99th percentile), fuel (mean, max), number of runs with a
   saturated or infeasible command, and minimum glide-slope margin.
5. **Recommendation.** One page: which law for which phase, and why. Name
   at least one risk of each method that the Monte Carlo does not cover.

## Acceptance criteria

- [ ] Nominal convex fuel ≤ nominal polynomial fuel for the same $t_f$,
      with the constraint check of task 2 explaining the difference.
- [ ] The simulator conserves what it should: with zero dispersion, the
      closed-loop polynomial run lands within 0.5 m and 0.1 m/s.
- [ ] The Monte Carlo is reproducible (seed stated) and its statistics are
      shown as histograms or CDFs, not only as numbers.
- [ ] Every number in the recommendation traces back to a figure or table.
- [ ] The write-up states the model limits (flat ground, uniform gravity,
      point mass, no attitude dynamics, no navigation error).

## Review

When all boxes are ticked, review the project yourself, offline: for each
acceptance criterion, write down the evidence (file and line, test output,
plot) in a short `projects/m09/REVIEW.md`, and mark each one met, partly
met or not met. The project does not gate the next module; the module
exam does (`gnclab exam m09`). Optional: with Claude Code, run
`/examine m09 project` for an outside review that points to weaknesses
but does not fix them.
