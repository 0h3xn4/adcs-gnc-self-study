"""Module 9 exam statement sets.

SPOILER WARNING: this file holds the answers of exam questions. Do not read
it while you study Module 9.
"""

from gnclab.model import ConceptCheck as C

CHECKS = [
    C("m09.C1", "m09.L1", "The gravity turn",
      "A launcher flies a gravity turn through the lower atmosphere.",
      [(True, "The thrust stays along the velocity, so gravity alone turns the flight "
              "path."),
       (True, "Zero angle of attack keeps aerodynamic loads small where the dynamic pressure "
              "is high."),
       (True, "The turn rate is large at low speed, so the initial pitch-over sets the whole "
              "turn."),
       (True, "Above the bulk of the atmosphere, closed-loop vacuum guidance usually takes "
              "over."),
       (False, "In a gravity turn the guidance commands a large angle of attack to turn "
               "faster."),
       (False, "The gravity turn is the fuel-optimal vacuum ascent."),
       (False, "The flight path turns fastest at high speed.")]),
    C("m09.C2", "m09.L1", "Linear tangent steering and its assumptions",
      "You use linear tangent steering for a vacuum ascent.",
      [(True, "The derivation assumes a flat planet, uniform gravity and no drag."),
       (True, "In the derivation the position costates are constant, so the velocity "
              "costates are linear in time."),
       (True, "The thrust points along minus the velocity costate."),
       (True, "Near orbital speed, a flat-planet model ignores the centrifugal term "
              "V^2 / r."),
       (False, "With a fixed downrange target the law stays linear tangent."),
       (False, "Flight guidance such as PEG flies the flat-planet solution open loop, "
               "without re-solving."),
       (False, "Linear tangent steering means that the pitch angle itself is linear in "
               "time.")]),
    C("m09.C3", "m09.L2", "ZEM/ZEV polynomial guidance",
      "Your lander uses ZEM/ZEV (polynomial) guidance with a fixed final time.",
      [(True, "ZEM and ZEV are the terminal position and velocity errors if the thrust were "
              "zero from now on, gravity included."),
       (True, "Re-evaluated every cycle, the law acts as feedback and rejects "
              "disturbances."),
       (True, "The gains grow strongly as the time-to-go approaches zero, so the last "
              "seconds need special handling."),
       (True, "The minimum-energy polynomial law is not fuel-optimal."),
       (False, "ZEM and ZEV ignore gravity."),
       (False, "A shorter time-to-go always saves fuel."),
       (False, "The acceleration limit needs a check only at the start of the profile.")]),
    C("m09.C4", "m09.L2", "Time-to-go and Apollo-style guidance",
      "You choose the time-to-go and the targets for polynomial descent guidance, as Apollo "
      "did.",
      [(True, "Too long a time-to-go costs extra delta-v, because hovering alone costs g "
              "times the time."),
       (True, "Apollo's braking and approach phases used the same law with their own "
              "targets."),
       (True, "Apollo guidance was explicit: it re-computed the command from the current "
              "state and the targets."),
       (False, "Apollo's commanded acceleration was constant in time over each phase."),
       (False, "The time-to-go has no effect on the delta-v."),
       (False, "Apollo's crew could not change the landing site once the descent had "
               "started.")]),
    C("m09.C5", "m09.L3", "Lossless convexification",
      "You pose minimum-fuel powered descent as a convex optimisation problem.",
      [(True, "The lower thrust bound makes the set of allowed thrust vectors non-convex."),
       (True, "Lossless convexification relaxes the bound with a slack variable; under stated "
              "conditions the relaxed optimum is still feasible for the original problem."),
       (True, "A change of variables to thrust per mass and log mass, plus Taylor "
              "approximations of the mass bounds, leads to a second-order cone program."),
       (True, "The minimum-fuel thrust magnitude profile is max-min-max."),
       (False, "Simply dropping the lower thrust bound is lossless."),
       (False, "The minimum-fuel thrust magnitude varies smoothly and never sits on its "
               "bounds."),
       (False, "A convex formulation cannot include a glide-slope constraint.")]),
    C("m09.C6", "m09.L3", "Glide slope and onboard convex guidance",
      "Your convex descent guidance has a glide-slope constraint and must run on board.",
      [(True, "The glide-slope constraint keeps the lander inside a cone above the landing "
              "site."),
       (True, "The glide-slope constraint is a second-order cone in position, so it is "
              "convex."),
       (True, "Interior-point solvers solve such problems in a few tens of iterations."),
       (True, "In discrete time, the path between nodes can clip the cone slightly."),
       (False, "Convex powered-descent guidance has never flown on a real vehicle."),
       (False, "The time of flight is normally a variable inside the same SOCP solve."),
       (False, "A feasible 3-DoF trajectory proves that the 6-DoF lander can fly it.")]),
]
