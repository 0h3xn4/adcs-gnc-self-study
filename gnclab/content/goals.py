"""Which lesson goal each item practises or tests (didactic audit DID-02).

Every lesson has 1 to 3 goals (``Lesson.objectives``). This table links each
drill concept, each derivation and each exam statement set to the goals it
covers, by goal number (1 = the first goal of its lesson). An empty tuple
means "no goal": the alignment report (``gnclab report alignment``) lists
such items, and the goals that have no practice or no test item.

``GRADERS`` gives the goals that a lesson's code exercise (its pytest
grader) practises.

No answers here: only item ids and goal numbers. A tool test checks that
every item of the course is in the table and that every number names a goal.
"""

from __future__ import annotations

ITEMS: dict[str, tuple[int, ...]] = {
    # ---- m01 ----
    "m01.elementary": (2,), "m01.composition": (2,), "m01.axis-angle": (3,),
    "m01.D1": (3,), "m01.C1": (1,), "m01.C2": (3,), "m01.C3": (1,),
    "m01.euler321": (1,), "m01.gimbal-lock": (3,), "m01.D2": (1,), "m01.D3": (2,), "m01.C4": (3,),
    "m01.quat-def": (1,), "m01.quat-product": (2,), "m01.quat-error": (3,),
    "m01.D4": (1,), "m01.D5": (3,), "m01.C5": (2,), "m01.C6": (3,),
    "m01.quat-kinematics": (1,), "m01.integration": (3,), "m01.D6": (1,), "m01.C7": (2, 3),
    # ---- m02 ----
    "m02.parallel-axis": (1,), "m02.inertia-rotation": (2,), "m02.principal-axes": (3,),
    "m02.D1": (1,), "m02.D2": (3,), "m02.C1": (3,),
    "m02.euler-equations": (1,), "m02.energy-momentum": (2,), "m02.spin-stability": (3,),
    "m02.D3": (3,), "m02.D4": (1,), "m02.C2": (3,), "m02.C3": (1,), "m02.C4": (2,),
    "m02.nutation": (2,), "m02.precession": (2,), "m02.gyro-stiffness": (3,),
    "m02.D5": (1,), "m02.D6": (2,), "m02.C5": (1, 2), "m02.C6": (3,),
    "m02.step-size": (1,), "m02.gravity-gradient": (3,),
    "m02.D7": (3,), "m02.D8": (1,), "m02.C7": (2,), "m02.C8": (3,),
    # ---- m03 ----
    "m03.energy": (3,), "m03.period": (3,), "m03.conics": (3,),
    "m03.D1": (3,), "m03.D2": (2,), "m03.C1": (2,), "m03.C2": (3,),
    "m03.coe-h": (1,), "m03.coe-quadrants": (2,), "m03.special-angles": (3,),
    "m03.D3": (1,), "m03.D4": (1,), "m03.C3": (3,),
    "m03.kepler-eq": (1,), "m03.anomalies": (2,), "m03.time-of-flight": (2,), "m03.lagrange-fg": (3,),
    "m03.D5": (2,), "m03.D6": (1,), "m03.D7": (3,), "m03.C4": (1,), "m03.C5": (2, 3),
    "m03.julian-date": (1,), "m03.sidereal": (1, 2), "m03.geodetic": (3,), "m03.local-frames": (3,),
    "m03.D8": (3,), "m03.C6": (1, 2), "m03.C7": (3,),
    # ---- m04 ----
    "m04.j2-accel": (1,), "m04.j2-energy": (3,), "m04.D1": (1,), "m04.D2": (3,), "m04.C1": (2, 3),
    "m04.nodal-rates": (1,), "m04.sun-sync": (2,), "m04.critical-frozen": (2,),
    "m04.D3": (1,), "m04.D4": (2,), "m04.D5": (1, 2), "m04.C2": (1,), "m04.C3": (2,),
    "m04.atmosphere": (1,), "m04.drag": (1,), "m04.decay": (2, 3),
    "m04.D6": (2,), "m04.D7": (3,), "m04.C4": (1, 3),
    "m04.tle": (1,), "m04.ground": (3,), "m04.D8": (3,), "m04.C5": (1, 2), "m04.C6": (2, 3),
    # ---- m05 ----
    "m05.covariance": (1,), "m05.cholesky": (1,), "m05.wls": (2,), "m05.conditioning": (3,),
    "m05.D1": (1,), "m05.D2": (2,), "m05.C1": (2, 3),
    "m05.kf-update": (1,), "m05.kf-predict": (1,), "m05.joseph": (2,), "m05.kf-batch": (3,),
    "m05.D3": (1,), "m05.D4": (2,), "m05.C2": (2,), "m05.C3": (3,),
    "m05.zoh": (1,), "m05.process-noise": (2,), "m05.gauss-markov": (3,), "m05.sensor-noise": (3,),
    "m05.D5": (2,), "m05.D6": (2, 3), "m05.C4": (2, 3),
    "m05.nees": (1,), "m05.observability": (2,), "m05.steady-state": (), "m05.smoother": (3,),
    "m05.D7": (), "m05.C5": (1,), "m05.C6": (2, 3), "m05.C7": (2,),
    # ---- m06 ----
    "m06.rb-jacobian": (1,), "m06.kf-update": (2,), "m06.linearization": (3,), "m06.cv-noise": (2,),
    "m06.D1": (1,), "m06.D2": (2,), "m06.C1": (2, 3),
    "m06.gyro-noise": (1,), "m06.allan": (2,), "m06.gravity-ref": (3,),
    "m06.D3": (2,), "m06.D4": (2,), "m06.C2": (1, 2), "m06.C3": (3,),
    "m06.wahba": (2,), "m06.att-accuracy": (3,), "m06.D5": (3,), "m06.C4": (1, 2, 3),
    "m06.mekf-prop": (2,), "m06.mekf-update": (1, 2), "m06.consistency": (3,),
    "m06.D6": (2,), "m06.D7": (2,), "m06.C5": (1,), "m06.C6": (3,),
    "m06.ut-weights": (1,), "m06.ut-moments": (2,), "m06.D8": (2,), "m06.C7": (2, 3),
    # ---- m07 ----
    "m07.linearization": (1,), "m07.stability": (2,), "m07.transfer-function": (3,),
    "m07.step-response": (3,), "m07.D1": (1,), "m07.D2": (3,), "m07.C1": (1, 2),
    "m07.pid": (1,), "m07.margins": (2,), "m07.discretization": (3,),
    "m07.D3": (2,), "m07.D4": (3,), "m07.C2": (2,), "m07.C3": (1, 3),
    "m07.controllability": (1,), "m07.pole-placement": (1, 3), "m07.lqr": (2,), "m07.separation": (3,),
    "m07.D5": (2,), "m07.C4": (2, 3),
    "m07.attitude-pd": (1,), "m07.unwinding": (2,), "m07.torque-terms": (3,),
    "m07.D6": (1,), "m07.C5": (1, 2),
    "m07.cascade": (1,), "m07.mixer": (2,), "m07.allocation": (3,),
    "m07.D7": (2,), "m07.D8": (1,), "m07.C6": (1, 2, 3),
    # ---- m08 ----
    "m08.rocket": (1,), "m08.hohmann": (2,), "m08.plane-change": (3,),
    "m08.D1": (2,), "m08.C1": (2,), "m08.C2": (1, 3),
    "m08.lambert-geometry": (2,), "m08.departure": (3,), "m08.D2": (2,), "m08.D3": (1,), "m08.C3": (2, 3),
    "m08.iod-angles": (3,), "m08.gibbs": (1,), "m08.D4": (3,), "m08.C4": (1, 2, 3),
    "m08.lsq": (3,), "m08.od-models": (1, 2), "m08.D5": (1,), "m08.D6": (2,), "m08.C5": (3,),
    "m08.cw": (1, 2), "m08.monte-carlo": (3,), "m08.D7": (1,), "m08.D8": (1,),
    "m08.C6": (1, 2), "m08.C7": (3,),
    # ---- m09 ----
    "m09.gravity-turn": (1,), "m09.lts": (2,), "m09.ascent-budget": (),
    "m09.D1": (1,), "m09.D2": (2,), "m09.C1": (1,), "m09.C2": (2,),
    "m09.zem-zev": (1,), "m09.e-guidance": (1,), "m09.descent-dv": (3,),
    "m09.D3": (1,), "m09.D4": (), "m09.C3": (1, 2), "m09.C4": (3,),
    "m09.convexification": (1,), "m09.zoh-mass": (2,), "m09.glide-slope": (2,),
    "m09.D5": (1,), "m09.D6": (2,), "m09.C5": (1,), "m09.C6": (2,),
    # ---- m10 ----
    "m10.mixer": (2,), "m10.hover": (1,), "m10.euler-eq": (1,),
    "m10.D1": (2,), "m10.D2": (1,), "m10.C1": (1, 3),
    "m10.cascade": (1,), "m10.cf": (1,), "m10.specific-force": (2,),
    "m10.D3": (1,), "m10.D4": (1,), "m10.C2": (2,), "m10.C3": (1,),
    "m10.pid-discrete": (2,), "m10.numerics": (1,), "m10.D5": (1,), "m10.D6": (2,), "m10.C4": (1, 3),
    "m10.success-run": (2,), "m10.intervals": (2,), "m10.dispersion": (2,),
    "m10.D7": (2,), "m10.D8": (2,), "m10.C5": (1, 3), "m10.C6": (2,), "m10.C7": (3,),
}

# Goals that a lesson's code exercise (grader) practises.
GRADERS: dict[str, tuple[int, ...]] = {
    "m01.L1": (1, 2, 3), "m01.L2": (1, 2, 3), "m01.L3": (1, 2, 3), "m01.L4": (1, 2, 3),
    "m02.L1": (1, 2, 3), "m02.L2": (1, 2, 3), "m02.L3": (1, 2), "m02.L4": (1, 2, 3),
    "m03.L1": (1, 2, 3), "m03.L2": (1, 2, 3), "m03.L3": (1, 2, 3), "m03.L4": (1, 2, 3),
    "m04.L1": (1, 2), "m04.L2": (1, 2, 3), "m04.L3": (1, 2, 3), "m04.L4": (1, 2, 3),
    "m05.L1": (1, 2, 3), "m05.L2": (1, 2, 3), "m05.L3": (1, 2, 3), "m05.L4": (1, 2, 3),
    "m06.L1": (1, 2, 3), "m06.L2": (1, 2, 3), "m06.L3": (1, 2, 3), "m06.L4": (2, 3),
    "m06.L5": (1, 3),
    "m07.L1": (1, 2, 3), "m07.L2": (1, 2, 3), "m07.L3": (1, 2, 3), "m07.L4": (1, 2, 3),
    "m07.L5": (1, 2, 3),
    "m08.L1": (1, 2, 3), "m08.L2": (1, 2, 3), "m08.L3": (1, 2, 3), "m08.L4": (1, 2, 3),
    "m08.L5": (1, 2, 3),
    "m09.L1": (1, 3), "m09.L2": (1, 2, 3), "m09.L3": (1, 2, 3),
    "m10.L1": (1, 2, 3), "m10.L2": (1, 3), "m10.L3": (1, 2, 3), "m10.L4": (1, 2),
}
