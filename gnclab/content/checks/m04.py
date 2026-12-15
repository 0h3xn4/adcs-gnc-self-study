"""Module 4 exam statement sets.

SPOILER WARNING: this file holds the answers of exam questions. Do not read
it while you study Module 4.
"""

from gnclab.model import ConceptCheck as C

CHECKS = [
    C("m04.C1", "m04.L1", "Cowell's method and conserved quantities under J2",
      "You add the J2 acceleration to a Cowell propagator.",
      [(True, "The two-body energy is no longer constant, but the energy that includes the "
              "J2 potential is."),
       (True, "The z component of the angular momentum stays constant under J2 alone."),
       (True, "Tesseral terms fixed to the rotating Earth make the potential time-dependent "
              "in ECI, so that energy is then no longer conserved."),
       (True, "In Cowell's method, each perturbation is one more acceleration term."),
       (False, "Under J2 the whole angular momentum vector stays constant."),
       (False, "With drag added, the energy that includes the J2 potential stays "
               "constant."),
       (False, "Cowell's method needs mean elements as its state.")]),
    C("m04.C2", "m04.L2", "Secular J2 effects",
      "A satellite in low Earth orbit feels J2 only.",
      [(True, "In general, the node and the line of apsides drift secularly."),
       (True, "At first order, a, e and i have no secular change."),
       (True, "In an orbit like that of the ISS (400 km, 51.6 deg), the osculating "
              "semi-major axis oscillates by kilometres."),
       (True, "Near 63.4 deg inclination the secular drift of the argument of periapsis "
              "vanishes."),
       (False, "J2 makes the semi-major axis decay over time."),
       (False, "At the critical inclination the node stops drifting."),
       (True, "In a first-order rate formula, osculating instead of mean elements change "
              "the rate only at order J2^2.")]),
    C("m04.C3", "m04.L2", "Sun-synchronous and frozen orbits",
      "You design a Sun-synchronous orbit at 700 km altitude.",
      [(True, "The node must turn eastward by about 0.9856 deg per day."),
       (True, "The inclination is retrograde, a little under 100 deg."),
       (True, "The local time of the ascending node then stays about constant."),
       (False, "A Sun-synchronous orbit must be exactly polar (90 deg)."),
       (False, "Once set, the node stays in its window forever without manoeuvres."),
       (False, "A frozen orbit has zero eccentricity.")]),
    C("m04.C4", "m04.L3", "Atmospheric drag and orbit lifetime",
      "You model atmospheric drag on a LEO satellite to estimate its orbit lifetime.",
      [(True, "Drag uses the velocity relative to the co-rotating atmosphere."),
       (True, "Density is the most uncertain parameter; solar flux and geomagnetic activity "
              "drive it."),
       (True, "Density rises steeply as the orbit sinks, so the end of the decay goes "
              "fast."),
       (True, "A lifetime estimate should be a range, not one number."),
       (False, "Drag mainly reduces the inclination."),
       (False, "A larger ballistic coefficient B = m / (C_D A) makes the orbit decay "
               "faster."),
       (False, "As drag lowers a near-circular orbit, the orbital speed decreases.")]),
    C("m04.C5", "m04.L4", "TLEs and SGP4",
      "You get a TLE of a satellite and need its position.",
      [(True, "TLE elements are mean elements of SGP4; propagate them only with SGP4."),
       (True, "SGP4 gives the position in the TEME frame."),
       (True, "A TLE carries no accuracy information; errors of about 1 km at epoch grow by "
              "kilometres per day."),
       (True, "In a TLE, the two-digit years 57 to 99 mean 1957 to 1999."),
       (False, "TLE elements are osculating and can start any numerical propagator."),
       (False, "TEME is the same frame as GCRF (J2000)."),
       (False, "SGP4 uses the WGS-84 constants by default.")]),
    C("m04.C6", "m04.L4", "Comparing propagators and ground visibility",
      "Your J2 propagator and SGP4 disagree by 5 km after one day for the same satellite.",
      [(True, "This is not necessarily a bug: SGP4 also models drag and more zonal "
              "terms."),
       (True, "Using TLE mean elements as an osculating initial state gives kilometre "
              "errors at once."),
       (True, "Adding perturbations one at a time separates the effects."),
       (True, "1 s of time error (UT1 versus UTC) moves a point on the equator by about "
              "465 m."),
       (False, "Along-track errors are usually the smallest of the three error "
               "components."),
       (False, "A station can see the satellite whenever the distance between them is "
               "short enough, whatever the elevation.")]),
]
