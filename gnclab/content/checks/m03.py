"""Module 3 exam statement sets.

SPOILER WARNING: this file holds the answers of exam questions. Do not read
it while you study Module 3.
"""

from gnclab.model import ConceptCheck as C

CHECKS = [
    C("m03.C1", "m03.L1", "Conserved quantities of the two-body problem",
      "You propagate a pure two-body orbit numerically.",
      [(True, "The specific energy is conserved because the gravity force is "
              "conservative."),
       (True, "h = r x v is conserved because the force is central, so the motion stays in "
              "a plane."),
       (True, "The eccentricity vector stays constant and points to periapsis."),
       (True, "Drift of these quantities in the output shows integrator error."),
       (False, "The energy is conserved, but the orbit plane slowly turns because of the "
               "central force."),
       (False, "The speed is constant on an elliptic orbit."),
       (False, "The eccentricity vector points to apoapsis.")]),
    C("m03.C2", "m03.L1", "Energy, circular and escape speed",
      "A spacecraft is at r = 6778 km from the Earth's centre.",
      [(True, "Its circular speed is about 7.7 km/s."),
       (True, "Its escape speed is about 10.8 km/s."),
       (True, "On a hyperbolic trajectory, its speed at this radius is larger than the "
              "escape speed."),
       (False, "A negative specific energy means an escape trajectory."),
       (False, "The escape speed is twice the circular speed."),
       (False, "At a given radius and speed, the semi-major axis also depends on the "
               "direction of the velocity.")]),
    C("m03.C3", "m03.L2", "Singular cases of the orbital elements",
      "Your code converts state vectors to classical orbital elements for all kinds of "
      "orbits.",
      [(True, "For a circular orbit, the argument of periapsis and the true anomaly are "
              "undefined; the argument of latitude can replace them."),
       (True, "For an equatorial orbit, the right ascension of the ascending node is "
              "undefined."),
       (True, "Near these cases the angles change fast for small state changes; equinoctial "
              "elements or the Cartesian state avoid that."),
       (True, "Quadrant checks are necessary because arccos returns only 0 to 180 deg."),
       (False, "The inclination is undefined for a circular orbit."),
       (False, "The semi-major axis is undefined for a circular orbit."),
       (False, "For an equatorial orbit, the argument of periapsis is measured from the "
               "node as usual.")]),
    C("m03.C4", "m03.L3", "Solving Kepler's equation robustly",
      "Your propagator solves Kepler's equation with Newton's method.",
      [(True, "Near E = 0 with e close to 1 the derivative of the Kepler function is small, "
              "so a poor start value can fail."),
       (True, "Reduce M to one revolution first and add the revolutions back afterwards."),
       (True, "Limit the number of iterations and test convergence on the step size."),
       (True, "A hyperbolic orbit needs another form of Kepler's equation."),
       (False, "E0 = M is a safe start value for every eccentricity."),
       (False, "Kepler's equation has a closed-form solution for E, so iteration only makes "
               "it faster.")]),
    C("m03.C5", "m03.L3", "Anomalies and the f and g functions",
      "You work with mean, eccentric and true anomaly and with the Lagrange f and g "
      "functions.",
      [(True, "The mean anomaly grows linearly in time."),
       (True, "The true anomaly is the angle from periapsis, seen from the focus."),
       (True, "The eccentric anomaly is measured on the auxiliary circle, from the centre of "
              "the ellipse."),
       (True, "With f and g, the position stays in the plane of r0 and v0."),
       (False, "On an ellipse the true anomaly grows linearly in time."),
       (False, "f gdot - fdot g = 0 for all two-body motion."),
       (False, "f and g functions work only for circular orbits.")]),
    C("m03.C6", "m03.L4", "Earth rotation and time scales",
      "You convert an ECI position to ECEF with a single rotation by GMST about z.",
      [(True, "This ignores precession, nutation and polar motion."),
       (True, "In the IAU-82 model used in this course, GMST is computed from UT1, not "
               "from TT."),
       (True, "A geosynchronous orbit has a period of one sidereal day."),
       (True, "TT and TAI differ by a constant 32.184 s."),
       (False, "The sidereal day is longer than the solar day."),
       (False, "UTC is a continuous time scale without leap seconds."),
       (False, "Precession is negligible because it is only about 50 arcsec per "
               "century.")]),
    C("m03.C7", "m03.L4", "Geodetic latitude and local frames",
      "A ground station is given by geodetic latitude, longitude and height on WGS-84.",
      [(True, "Geodetic latitude is the angle of the ellipsoid normal above the equator."),
       (True, "Geodetic and geocentric latitude differ most near 45 deg latitude, by about "
              "0.19 deg."),
       (True, "A plumb line at the station can point slightly away from the ellipsoid "
              "normal (by up to about 40 arcsec)."),
       (False, "Geodetic and geocentric latitude are equal at 45 deg latitude."),
       (False, "atan(z / sqrt(x^2 + y^2)) of the ECEF position gives the geodetic "
               "latitude."),
       (False, "In the RIC frame the in-track axis is always along the velocity.")]),
]
