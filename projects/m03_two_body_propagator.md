# M03 project — Two-body propagator, validated

**Time:** 5–8 h · **Prerequisite:** all four Module 3 lessons pass their
graders · **Result:** a small, tested orbit package for your portfolio

## Scenario

A flight-dynamics lead asks: "Before we add J2 and drag, show me a
two-body propagator I can trust, and show me where our LEO satellite will
fly over in the next three hours." Your answer is a package with its own test
suite, a validation report against independent references, and one
ground-track figure. Module 4 builds directly on this package.

## Tasks

1. **Package.** Create `projects/m03/orbit2b/` (a Python package) with a
   clean public API built on your workspace functions: state ↔ elements,
   `propagate(r0, v0, t_array)` (vectorised over output times), and
   `ground_track(r0, v0, epoch_utc, t_array)` returning geodetic
   latitude, longitude and height. Use SI units. Write the conventions
   (frames, element ranges, special-angle rule, LVLH definition) in the
   package docstring.
2. **Validation against numerical integration.** In
   `projects/m03/test_validation.py` (your own pytest file) compare
   `propagate` with `solve_ivp` (DOP853, tight tolerances) for at least
   six orbit classes: LEO near-circular, GEO (e ≈ 0, i ≈ 0), Molniya-like
   (e ≈ 0.74, i = 63.4°; compare Vallado 4th ed., p. 420), e = 0.95, a hyperbolic flyby, and a retrograde orbit.
   Propagate 10 periods (or ±1 day for the hyperbola). Report the maximum
   position error per class.
3. **Textbook test cases.** Reproduce at least two worked examples from
   Vallado or Curtis (one RV2COE/COE2RV case, one Kepler propagation
   case) with the book's published numbers. Cite the example number and
   the edition you used.
4. **Invariants and identities.** Tests that the energy, $\mathbf h$ and
   $\mathbf e$ stay constant along your propagation, that
   $f\dot g - \dot f g = 1$, and that propagating by $+\Delta t$ then
   $-\Delta t$ returns the start state.
5. **Ground track.** Plot three hours of a LEO orbit (two-body only:
   $a$ = R_E + 420 km, $e$ = 0.0005, $i$ = 51.6°, RAAN, argument of
   perigee and anomaly of your choice) over a world map outline (a simple
   lat/lon grid is enough), starting at an epoch of your choice. Mark the
   start point. Measure the westward shift of the track per orbit and
   compare it with your prediction from the period and the sidereal rate.
6. **Write-up** (one page, `projects/m03/README.md`): what the package
   does, how you validated it, a table of errors, the ground-track
   figure, and the limits: two-body only, simplified ECI–ECEF (no
   precession, nutation, polar motion), UT1 = UTC.

## Acceptance criteria

- [ ] `propagate` agrees with `solve_ivp` to ≤ 1e-6 relative position
      error for every orbit class in task 2, over the full span.
- [ ] Both textbook cases reproduce the published numbers to the digits
      the book prints.
- [ ] Invariant drift of `propagate` ≤ 1e-10 relative over 10 periods;
      the round trip ±Δt returns the state to ≤ 1e-6 m.
- [ ] The ground-track westward shift per orbit agrees with your
      prediction to 0.1°.
- [ ] `pytest projects/m03` passes from a clean checkout in < 60 s.
- [ ] The write-up fits one page and states every simplification.

## Review

When all boxes are ticked, review the project yourself, offline: for each
acceptance criterion, write down the evidence (file and line, test output,
plot) in a short `projects/m03/REVIEW.md`, and mark each one met, partly
met or not met. The project does not gate the next module; the module
exam does (`gnclab exam m03`). Optional: with Claude Code, run
`/examine m03 project` for an outside review that points to weaknesses
but does not fix them.
