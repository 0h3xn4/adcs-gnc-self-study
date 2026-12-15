"""Physical constants used by the drills (``gnclab/content``) and explorers.

One place, so the content and the explorers cannot drift apart. The graders
and the workspace stubs keep their own copies on purpose (a grader must not
share code with the tool it checks); ``tests/test_constants.py`` checks
that every copy has the same value.
"""

# Sources: Vallado, Fundamentals of Astrodynamics and Applications, 4th ed.,
# "Constants and Conversions" table (inside back cover), unless noted.
MU_EARTH = 3.986004418e14      # m^3/s^2, Earth gravitational parameter (WGS-84/EGM-96)
R_EARTH = 6378137.0            # m, Earth equatorial radius (WGS-84 a)
J2 = 1.08262668e-3             # -, = -sqrt(5)*Cbar20 with Cbar20 = -484.1653717e-6 (Eq. 8-23,
                               #    p. 547); the table prints it rounded, 0.0010826267
OMEGA_EARTH = 7.292115e-5      # rad/s, Earth rotation rate (Vallado §3.2, p. 132)
G0 = 9.80665                   # m/s^2, standard gravity (adopted value; Module 8 cites U.S. Standard Atmosphere 1976, p. 3)

# The same values in km (Module 3 drills work in km).
MU_EARTH_KM = 398600.4418      # km^3/s^2
R_EARTH_KM = 6378.137          # km
