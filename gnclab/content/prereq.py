"""What each lesson builds on (didactic audit DID-03): the "Recall first" problems.

SPOILER WARNING: none here, but this file is part of the course content.

For each lesson: up to two drill concepts from EARLIER lessons that the lesson
uses. The lesson starts with one problem for each ("Recall first"), before the
Read part. A lesson that starts a new subject has none.

REVIEW (DID-03): prerequisite choice draft of 2026-12-18; check each pair
against the lesson text (it names the earlier lesson or module it uses).
"""

PREREQS: dict[str, tuple[str, ...]] = {
    "m01.L2": ("m01.elementary", "m01.composition"),
    "m01.L3": ("m01.axis-angle", "m01.composition"),
    "m01.L4": ("m01.quat-product", "m01.quat-def"),
    "m02.L1": ("m01.elementary", "m01.composition"),
    "m02.L2": ("m02.principal-axes", "m02.inertia-rotation"),
    "m02.L3": ("m02.euler-equations", "m02.energy-momentum"),
    "m02.L4": ("m01.integration", "m02.euler-equations"),
    "m03.L2": ("m03.conics", "m01.elementary"),
    "m03.L3": ("m03.period", "m03.conics"),
    "m03.L4": ("m01.elementary", "m01.composition"),
    "m04.L1": ("m03.energy", "m03.period"),
    "m04.L2": ("m04.j2-accel", "m03.coe-h"),
    "m04.L3": ("m03.energy", "m03.period"),
    "m04.L4": ("m03.kepler-eq", "m03.sidereal"),
    "m05.L2": ("m05.covariance", "m05.wls"),
    "m05.L3": ("m05.kf-predict", "m05.covariance"),
    "m05.L4": ("m05.kf-update", "m05.kf-predict"),
    "m06.L1": ("m05.kf-update", "m05.kf-predict"),
    "m06.L2": ("m05.gauss-markov", "m05.sensor-noise"),
    "m06.L3": ("m01.axis-angle", "m01.quat-def"),
    "m06.L4": ("m01.quat-error", "m06.kf-update"),
    "m06.L5": ("m05.covariance", "m06.linearization"),
    "m07.L2": ("m07.transfer-function", "m07.step-response"),
    "m07.L3": ("m07.stability", "m07.linearization"),
    "m07.L4": ("m01.quat-error", "m02.euler-equations"),
    "m07.L5": ("m07.pid", "m07.attitude-pd"),
    "m08.L1": ("m03.energy", "m03.conics"),
    "m08.L2": ("m03.time-of-flight", "m03.lagrange-fg"),
    "m08.L3": ("m03.coe-h", "m03.lagrange-fg"),
    "m08.L4": ("m05.wls", "m05.covariance"),
    "m08.L5": ("m03.period", "m08.hohmann"),
    "m09.L1": ("m08.rocket",),
    "m09.L2": ("m08.rocket", "m09.lts"),
    "m09.L3": ("m09.zem-zev", "m09.descent-dv"),
    "m10.L1": ("m01.quat-kinematics", "m02.euler-equations"),
    "m10.L2": ("m10.hover", "m07.pid"),
    "m10.L3": ("m07.discretization", "m01.integration"),
    "m10.L4": ("m08.monte-carlo",),
}
