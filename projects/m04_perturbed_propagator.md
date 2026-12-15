# M04 project — Perturbed-orbit propagator and a Sun-synchronous design

**Time:** 6–8 h · **Prerequisite:** all four Module 4 lessons pass their
graders · **Result:** portfolio piece 4

## Scenario

A small Earth-observation start-up plans a 550 km Sun-synchronous mission.
The flight-dynamics lead asks you for two things:

1. A Cowell propagator (two-body + J2 + drag) that the team can trust,
   cross-checked against SGP4 on catalogue-style data.
2. A first orbit design: inclination, node for the wanted local time,
   drift of that local time over the mission, and the decay lifetime.

## Test data (embedded, no download)

Use these two TLEs. The first is a real ISS element set from 2008. The
second is a **fictitious** satellite (catalogue number 99901), written in
the real format, on a 550 km Sun-synchronous orbit. Both have valid
checksums.

```text
ISS (ZARYA)
1 25544U 98067A   08264.51782528 -.00002182  00000-0 -11606-4 0  2927
2 25544  51.6416 247.4627 0006703 130.5360 325.0288 15.72125391563537

EO-DEMO (fictitious)
1 99901U 26001A   26305.25000000  .00000000  00000-0  18000-3 0   128
2 99901  97.5900 270.1000 0011200  90.0000 123.4000 15.05490646 15010
```

## Tasks

1. **Propagator.** In `projects/m04/propagator.py` (your own file), write
   `propagate_orbit(y0, t, B=None, j2=True)` on top of your workspace
   functions. It returns states at the times `t`. Document units, frame
   and tolerances in the docstring.
2. **Verification without a reference.** For a 550 km orbit over 3 days:
   - a tolerance sweep (`rtol` from 1e-6 to 1e-12): final position change
     versus `rtol`, log-log;
   - drift of the J2 energy and of $h_z$ without drag;
   - with drag: the measured $\dot E$ against $\mathbf v\cdot\mathbf a_D$
     along the trajectory.
3. **Comparison with SGP4.** For both TLEs, start your propagator from the
   SGP4 state at the epoch (TEME treated as inertial). Over 3 days, plot
   the position difference in **radial, along-track and cross-track**
   components for three models: two-body, two-body + J2, and
   two-body + J2 + drag. For the drag case, **fit** the ballistic
   coefficient $B$ that minimises the along-track difference, and report
   it. Explain in three sentences why the remaining difference is not
   zero (name at least two modelling differences).
4. **Sun-synchronous design for 550 km.**
   - Inclination for a circular orbit at 550 km mean altitude.
   - The RAAN at the EO-DEMO epoch for a local time of the **descending**
     node of 10:30. You need the right ascension of the mean Sun at the
     epoch: use a low-precision Sun model from a named source (for
     example Vallado's algorithm or the Astronomical Almanac) and cite
     it.
   - LTAN drift over 5 years if the semi-major axis decays as your Lesson 3
     model predicts for $B$ = 50 kg/m² (drag only; Vallado §11.4.1 names
     the Sun's effect on $i$ as the main real drift, which this task
     leaves out). Then choose an inclination bias
     at launch that keeps the local time within ±15 minutes over the 5
     years. Show the drift curve.
5. **Lifetime and disposal.** Lifetime from 550 km for $B$ = 30, 50 and
   100 kg/m². Repeat with the course density multiplied by 0.5 and by 3
   (a course choice for a low-density and a high-density case; the real
   spread depends on the solar cycle, Vallado §8.6.2). Give the result as
   a range and compare it with the 25-year (IADC) and 5-year (US FCC)
   post-mission rules (Shukla & Sawant 2024, arXiv:2408.13562, §1).
6. **One-page write-up** (portfolio): problem, approach, verification,
   results, open points. One figure with the SGP4 comparison, one with
   the LTAN drift.

## Acceptance criteria

- [ ] All four Module 4 graders pass.
- [ ] Tolerance sweep shows convergence; the chosen tolerance changes the
      3-day position by less than 1 m.
- [ ] Without drag: relative drift of the J2 energy and of $h_z$ below
      1e-9 over 3 days.
- [ ] With drag: $\dot E$ and $\mathbf v\cdot\mathbf a_D$ agree to 1e-4
      (relative) at every sample.
- [ ] SGP4 comparison: RTN plots for both TLEs and all three models;
      fitted $B$ reported with units; the J2 model beats two-body by at
      least a factor 10 at 3 days for EO-DEMO.
- [ ] Sun-synchronous inclination at 550 km within 0.01 deg of your
      `sun_sync_inclination`; RAAN for 10:30 descending with the Sun
      model cited.
- [ ] LTAN stays within ±15 min over 5 years with your inclination bias
      (in your own propagation of the mean elements).
- [ ] Lifetime given as a range with the assumptions stated.
- [ ] The write-up fits one page and has no unexplained symbols.

## Review

When all boxes are ticked, review the project yourself, offline: for each
acceptance criterion, write down the evidence (file and line, test output,
plot) in a short `projects/m04/REVIEW.md`, and mark each one met, partly
met or not met. The project does not gate the next module; the module
exam does (`gnclab exam m04`). Optional: with Claude Code, run
`/examine m04 project` for an outside review that points to weaknesses
but does not fix them.
