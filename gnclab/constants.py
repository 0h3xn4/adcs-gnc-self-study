"""Physical constants used by the drills (``gnclab/content``) and explorers.

One place, so the content and the explorers cannot drift apart. The graders
and the workspace stubs keep their own copies on purpose (a grader must not
share code with the tool it checks); ``tests/test_constants.py`` checks
that every copy has the same value.
"""

MU_EARTH = 3.986004418e14      # m^3/s^2, Earth gravitational parameter (WGS-84)
R_EARTH = 6378137.0            # m, Earth equatorial radius (WGS-84 a)
J2 = 1.08262668e-3             # -, Earth second zonal harmonic
OMEGA_EARTH = 7.292115e-5      # rad/s, Earth rotation rate
G0 = 9.80665                   # m/s^2, standard gravity

# The same values in km (Module 3 drills work in km).
MU_EARTH_KM = 398600.4418      # km^3/s^2
R_EARTH_KM = 6378.137          # km
