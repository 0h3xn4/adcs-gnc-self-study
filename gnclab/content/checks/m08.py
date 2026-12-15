"""Module 8 exam statement sets.

SPOILER WARNING: this file holds the answers of exam questions. Do not read
it while you study Module 8.
"""

from gnclab.model import ConceptCheck as C

CHECKS = [
    C("m08.C1", "m08.L1", "Hohmann and bi-elliptic transfers",
      "You plan a transfer between two coplanar circular orbits.",
      [(True, "Hohmann is the minimum-delta-v two-impulse transfer between them."),
       (True, "Above a radius ratio of about 15.6, a bi-elliptic transfer can need less "
              "delta-v."),
       (True, "A bi-elliptic transfer takes much longer than a Hohmann transfer."),
       (False, "A bi-elliptic transfer is always cheaper because it uses three burns."),
       (False, "For a radius ratio of 2, the bi-elliptic transfer is cheaper."),
       (False, "The total delta-v of a Hohmann transfer is the difference of the two "
               "circular speeds.")]),
    C("m08.C2", "m08.L1", "Plane changes and the rocket equation",
      "A satellite in GTO must reach GEO, including a plane change.",
      [(True, "A plane change costs more at high speed, so it is done at apogee."),
       (True, "Combining the plane change with circularisation in one burn is cheaper than "
              "two separate burns."),
       (True, "A launch site near the equator needs less plane change for GEO."),
       (True, "For the same delta-v, a higher exhaust velocity needs less propellant."),
       (False, "The plane change is cheapest at perigee, where the satellite is fastest."),
       (False, "The propellant mass grows linearly with the delta-v.")]),
    C("m08.C3", "m08.L2", "Lambert's problem and porkchop plots",
      "You solve Lambert's problem for an interplanetary transfer.",
      [(True, "Given two positions and a time of flight, Lambert's problem finds the conic "
              "that connects them."),
       (True, "There is a short-way and a long-way solution, and more with multiple "
              "revolutions."),
       (True, "At a transfer angle of exactly 180 deg the transfer plane is undefined."),
       (True, "A porkchop plot shows departure C3 and arrival v_inf over a grid of "
              "departure and arrival dates."),
       (False, "Lambert's problem has exactly one solution for every geometry."),
       (False, "The minimum departure C3 and the minimum arrival v_inf always fall on the "
               "same dates."),
       (False, "Newton iteration on the universal variable never fails on hyperbolic "
               "cases.")]),
    C("m08.C4", "m08.L3", "Initial orbit determination",
      "You compute an initial orbit from a few observations.",
      [(True, "Gibbs and Herrick-Gibbs both give the velocity from three positions on one "
              "orbit."),
       (True, "Herrick-Gibbs suits closely spaced positions; Gibbs suits wider spacing."),
       (True, "Gauss's method uses lines of sight (angles) and the observer positions, no "
              "ranges."),
       (True, "Check that the three positions are coplanar first."),
       (False, "Herrick-Gibbs works well for positions 70 deg apart."),
       (False, "Gauss's method needs measured ranges."),
       (False, "Gibbs works best for positions less than 1 deg apart.")]),
    C("m08.C5", "m08.L4", "Batch orbit determination and covariance realism",
      "You run batch least-squares orbit determination with a state transition matrix.",
      [(True, "The problem is nonlinear, so the solution is iterated (differential "
              "correction)."),
       (True, "The STM can be tested against finite differences of the nonlinear "
              "propagation."),
       (True, "The covariance is realistic only if the noise model and the dynamics match "
              "reality."),
       (True, "Unmodelled drag or sensor biases can make the covariance far too "
              "optimistic."),
       (False, "One linear solve gives the converged orbit from any starting guess."),
       (False, "A small formal covariance guarantees that the next pass falls inside its "
               "bounds."),
       (False, "The STM of a two-body orbit is the identity matrix at all times.")]),
    C("m08.C6", "m08.L5", "Relative motion and approach strategies",
      "You plan a rendezvous with the Clohessy-Wiltshire (CW) equations.",
      [(True, "The CW equations are linearised relative motion about a circular chief "
              "orbit."),
       (True, "The cross-track motion is an oscillation at the orbit rate, decoupled from "
              "the in-plane motion."),
       (True, "A point at rest on V-bar is an equilibrium of the CW equations."),
       (True, "The CW model holds only for separations of a few km and a circular chief."),
       (False, "A pure radial offset with zero relative velocity stays fixed."),
       (False, "Station keeping on R-bar needs no thrust."),
       (False, "The CW equations hold well for a highly eccentric chief orbit.")]),
    C("m08.C7", "m08.L5", "Sizing a Monte Carlo campaign",
      "You size a Monte Carlo campaign for a rendezvous delta-v budget.",
      [(True, "Zero failures in N runs supports a failure probability below about 3/N at "
              "95 % confidence."),
       (True, "A percentile estimated from samples has its own uncertainty."),
       (True, "A fixed random seed makes the campaign reproducible."),
       (False, "100 runs without a failure prove a failure probability below 1e-4."),
       (False, "A 99th percentile from 50 runs is as reliable as one from 5000 runs."),
       (False, "Navigation errors need not be modelled when execution errors are.")]),
]
