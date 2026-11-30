"""Module 1 - Attitude representations and kinematics.

SPOILER WARNING: this file computes drill answers and holds derivation
targets. Do not read it while you study Module 1.

Conventions (Markley & Crassidis):
* A, the attitude matrix / DCM, maps reference-frame components to body-frame
  components: r_B = A r_N (passive / frame rotation).
* Quaternions are scalar-last: q = [q1, q2, q3, q4], q4 = cos(phi/2).
* Quaternion product: A(q ⊗ p) = A(q) A(p).
* Euler 3-2-1: A = R1(phi) R2(theta) R3(psi).
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation as Rot

from gnclab.model import (Concept, Derivation, InterviewQuestion, Lesson,
                          Module, Problem)

D2R = np.pi / 180.0


# --------------------------------------------------------------------------
# Answer helpers (built on scipy so no formula appears in plain sight)
# --------------------------------------------------------------------------

def _A_elem(axis: int, angle: float) -> np.ndarray:
    return Rot.from_rotvec(angle * np.eye(3)[axis]).as_matrix().T


def _A_q(q) -> np.ndarray:
    return Rot.from_quat(q).as_matrix().T


def _q_A(A) -> np.ndarray:
    q = Rot.from_matrix(np.asarray(A).T).as_quat()
    return q if q[3] >= 0 else -q


def _rand_unit(rng) -> np.ndarray:
    v = rng.normal(size=3)
    return v / np.linalg.norm(v)


def _rand_q(rng) -> np.ndarray:
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    return q if q[3] >= 0 else -q


def _round(x, n=3):
    return np.round(np.asarray(x, dtype=float), n)


def _mat(A) -> str:
    rows = ["  [" + ", ".join(f"{x:+.4f}" for x in row) + "]" for row in A]
    return "\n".join(rows)


def _vec(v, n=4) -> str:
    return "[" + ", ".join(f"{x:.{n}f}" for x in v) + "]"


# --------------------------------------------------------------------------
# Drill generators, grouped by concept
# --------------------------------------------------------------------------

def g_elem_entry(rng) -> Problem:
    axis = int(rng.integers(0, 3))
    ang = float(rng.integers(10, 80))
    i, j = [(r, c) for r in range(3) for c in range(3) if r != c and r != axis and c != axis][
        int(rng.integers(0, 2))]
    A = _A_elem(axis, ang * D2R)
    return Problem(
        prompt=(f"Passive elementary rotation R{axis + 1}({ang:.0f} deg).\n"
                f"Give the element in row {i + 1}, column {j + 1}."),
        answer=A[i, j],
        why=("R_k(a) has 1 at (k,k), cos a on the other two diagonal places, +sin a at the "
             "cyclic position (1,2), (2,3) or (3,1), and -sin a at its mirror place. "
             "The passive matrix is the transpose of the active one."),
    )


def g_transform_vector(rng) -> Problem:
    axis = int(rng.integers(0, 3))
    ang = float(rng.integers(15, 75)) * float(rng.choice([-1, 1]))
    r_N = _round(rng.uniform(-5, 5, 3), 1)
    A = _A_elem(axis, ang * D2R)
    return Problem(
        prompt=(f"Frame B is frame N rotated by {ang:.0f} deg about axis {axis + 1}.\n"
                f"r_N = {_vec(r_N, 1)}.  Give r_B (3 numbers)."),
        answer=A @ r_N,
        why="r_B = A_BN r_N with A_BN = R_k(angle): the passive matrix acts on components.",
    )


def g_compose(rng) -> Problem:
    a1, a2 = rng.choice([0, 1, 2], size=2, replace=False)
    t1, t2 = float(rng.integers(20, 70)), float(rng.integers(20, 70))
    A_BN = _A_elem(int(a1), t1 * D2R)
    A_CB = _A_elem(int(a2), t2 * D2R)
    A_CN = A_CB @ A_BN
    i, j = int(rng.integers(0, 3)), int(rng.integers(0, 3))
    return Problem(
        prompt=(f"A_BN = R{a1 + 1}({t1:.0f} deg), A_CB = R{a2 + 1}({t2:.0f} deg).\n"
                f"Give element ({i + 1},{j + 1}) of A_CN."),
        answer=A_CN[i, j],
        why="A_CN = A_CB A_BN: the newest rotation stands on the left (subscripts cancel inside).",
    )


def g_principal_angle(rng) -> Problem:
    e = _rand_unit(rng)
    phi = float(rng.uniform(20, 170))
    A = Rot.from_rotvec(e * phi * D2R).as_matrix().T
    return Problem(
        prompt=f"Give the principal rotation angle (deg, 0..180) of this DCM:\n{_mat(A)}",
        answer=phi, atol=0.05, unit="deg",
        why="trace(A) = 1 + 2 cos(phi), so phi = acos((trace(A) - 1) / 2).",
    )


def g_principal_axis(rng) -> Problem:
    e = _rand_unit(rng)
    phi = float(rng.uniform(30, 150))
    A = Rot.from_rotvec(e * phi * D2R).as_matrix().T
    return Problem(
        prompt=("Give the principal axis e (unit vector, 3 numbers) of this DCM.\n"
                f"The angle is between 0 and 180 deg.\n{_mat(A)}"),
        answer=e, atol=3e-3,
        why=("The axis is the eigenvector with eigenvalue 1. With A passive: "
             "[e x] = (A^T - A) / (2 sin phi), so e1 = (A23 - A32) / (2 sin phi), etc."),
    )


def g_euler_pitch(rng) -> Problem:
    psi, th, ph = rng.uniform(-170, 170), rng.uniform(-80, 80), rng.uniform(-170, 170)
    A = Rot.from_euler("ZYX", [psi, th, ph], degrees=True).as_matrix().T
    return Problem(
        prompt=f"This DCM comes from a 3-2-1 Euler sequence. Give the pitch theta (deg):\n{_mat(A)}",
        answer=th, atol=0.05, unit="deg",
        why="For 3-2-1, A13 = -sin(theta), so theta = -asin(A13).",
    )


def g_euler_yaw(rng) -> Problem:
    psi, th, ph = rng.uniform(-170, 170), rng.uniform(-80, 80), rng.uniform(-170, 170)
    A = Rot.from_euler("ZYX", [psi, th, ph], degrees=True).as_matrix().T
    return Problem(
        prompt=f"This DCM comes from a 3-2-1 Euler sequence. Give the yaw psi (deg, -180..180):\n{_mat(A)}",
        answer=psi, atol=0.05, unit="deg",
        why="For 3-2-1, psi = atan2(A12, A11). atan2 keeps the quadrant.",
    )


def g_singularity(rng) -> Problem:
    seq = rng.choice(["3-2-1", "1-2-3", "3-1-3", "2-3-2", "1-2-1", "2-1-3"])
    symmetric = seq[0] == seq[-1]
    return Problem(
        prompt=(f"Euler sequence {seq}. Give the smallest non-negative value (deg) of the "
                "middle angle where the sequence is singular (gimbal lock)."),
        answer=0.0 if symmetric else 90.0, atol=1e-6, unit="deg",
        why=("Asymmetric sequences (all three axes differ) lock at +/-90 deg; symmetric "
             "sequences (first axis = last axis) lock at 0 and 180 deg. At lock the first "
             "and third rotation axes coincide."),
    )


def g_quat_from_axis_angle(rng) -> Problem:
    axis = int(rng.integers(0, 3))
    phi = float(rng.choice([30, 45, 60, 90, 120, 150, 180, 240, 300]))
    e = np.eye(3)[axis] * float(rng.choice([-1, 1]))
    q = np.concatenate([e * np.sin(phi * D2R / 2), [np.cos(phi * D2R / 2)]])
    return Problem(
        prompt=(f"Rotation of {phi:.0f} deg about e = {_vec(e, 0)}.\n"
                "Give q = [q1, q2, q3, q4] (scalar last)."),
        answer=q, sign_ambiguous=True,
        why="q = [e sin(phi/2); cos(phi/2)]. q and -q are the same attitude.",
    )


def g_quat_product(rng) -> Problem:
    # The answer is computed from the printed (rounded) inputs, so it is exact
    # for what the learner sees. tests/test_tool.py checks it against
    # A(q ⊗ p) = A(q) A(p) with scipy.
    q, p = _round(_rand_q(rng), 4), _round(_rand_q(rng), 4)
    ans = np.concatenate([q[3] * p[:3] + p[3] * q[:3] - np.cross(q[:3], p[:3]),
                          [q[3] * p[3] - q[:3] @ p[:3]]])
    return Problem(
        prompt=(f"q = {_vec(q)}\np = {_vec(p)}\n"
                "Give q ⊗ p in the M&C convention, where A(q ⊗ p) = A(q) A(p)."),
        answer=ans,
        why=("q ⊗ p = [q4 p_v + p4 q_v - q_v x p_v ;  q4 p4 - q_v . p_v]. "
             "The minus sign on the cross product is the M&C (Shuster) convention; "
             "Hamilton has a plus sign."),
    )


def g_error_angle(rng) -> Problem:
    q_ref = _rand_q(rng)
    ang = float(rng.uniform(2, 120))
    dq = np.concatenate([_rand_unit(rng) * np.sin(ang * D2R / 2), [np.cos(ang * D2R / 2)]])
    q = _q_A(_A_q(dq) @ _A_q(q_ref)) * float(rng.choice([-1, 1]))
    return Problem(
        prompt=(f"q     = {_vec(q)}\nq_ref = {_vec(q_ref)}\n"
                "Give the attitude error angle between them (deg, 0..180)."),
        answer=ang, atol=0.05, unit="deg",
        why=("dq = q ⊗ q_ref^-1; angle = 2 atan2(|dq_v|, |dq4|). The absolute value of "
             "dq4 picks the short way round, because q and -q are the same attitude."),
    )


def g_small_angle(rng) -> Problem:
    ang = float(rng.uniform(0.5, 5))
    dq = np.concatenate([_rand_unit(rng) * np.sin(ang * D2R / 2), [np.cos(ang * D2R / 2)]])
    return Problem(
        prompt=(f"Error quaternion dq = {_vec(dq, 6)}.\n"
                "Use the small-angle form to give the error rotation vector dtheta (rad, 3 numbers)."),
        answer=2 * dq[:3], atol=2e-5,
        why="For small angles dq ≈ [dtheta/2; 1], so dtheta ≈ 2 dq_v.",
    )


def g_quat_dot(rng) -> Problem:
    q = _round(_rand_q(rng), 3)
    q /= np.linalg.norm(q)
    w = _round(rng.uniform(-0.3, 0.3, 3), 2)
    qv, q4 = q[:3], q[3]
    xi = np.vstack([q4 * np.eye(3) + np.array([[0, -qv[2], qv[1]], [qv[2], 0, -qv[0]],
                                               [-qv[1], qv[0], 0]]), -qv])
    return Problem(
        prompt=(f"q = {_vec(q)},  omega_B = {_vec(w, 2)} rad/s.\n"
                "Give dq/dt (4 numbers)."),
        answer=0.5 * xi @ w, atol=1e-4,
        why="dq/dt = 1/2 Xi(q) omega, Xi(q) = [q4 I + [q_v x]; -q_v^T].",
    )


def g_constant_spin(rng) -> Problem:
    axis = int(rng.integers(0, 3))
    rate = float(rng.integers(2, 12))
    t = float(rng.integers(5, 40))
    phi = rate * t * D2R
    q = np.concatenate([np.eye(3)[axis] * np.sin(phi / 2), [np.cos(phi / 2)]])
    return Problem(
        prompt=(f"The body starts aligned with N (q = [0,0,0,1]) and spins at a constant "
                f"{rate:.0f} deg/s about body axis {axis + 1} for {t:.0f} s.\nGive q at the end."),
        answer=q, sign_ambiguous=True,
        why="Constant omega about a fixed axis: total angle = |omega| t, q = [e sin(phi/2); cos(phi/2)].",
    )


def g_integrator_order(rng) -> Problem:
    name, order = [("forward Euler", 1), ("Heun (RK2)", 2), ("classic RK4", 4)][int(rng.integers(0, 3))]
    k = int(rng.choice([2, 4]))
    return Problem(
        prompt=(f"You integrate a smooth ODE over a fixed time span with {name}.\n"
                f"You divide the step size by {k}. By what factor does the global error shrink?"),
        answer=float(k ** order), atol=1e-6,
        why="Global error of an order-p method scales with h^p.",
    )


CONCEPTS = {c.id: c for c in [
    Concept("m01.elementary", "Elementary rotations R1, R2, R3", [g_elem_entry, g_transform_vector]),
    Concept("m01.composition", "Composing DCMs", [g_compose]),
    Concept("m01.axis-angle", "Principal axis and angle", [g_principal_angle, g_principal_axis]),
    Concept("m01.euler321", "3-2-1 Euler angles", [g_euler_pitch, g_euler_yaw]),
    Concept("m01.gimbal-lock", "Euler angle singularities", [g_singularity]),
    Concept("m01.quat-def", "Quaternion from axis and angle", [g_quat_from_axis_angle]),
    Concept("m01.quat-product", "Quaternion product convention", [g_quat_product]),
    Concept("m01.quat-error", "Attitude error quaternion", [g_error_angle, g_small_angle]),
    Concept("m01.quat-kinematics", "Quaternion kinematics", [g_quat_dot, g_constant_spin]),
    Concept("m01.integration", "Numerical integration order", [g_integrator_order]),
]}


# --------------------------------------------------------------------------
# Derivations (checked with sympy, see gnclab.derive)
# --------------------------------------------------------------------------

def _s_angle(rng):
    return {"phi": rng.uniform(0.05, 3.1)}


def _s_euler(rng):
    return {"psi": rng.uniform(-3, 3), "theta": rng.uniform(-1.4, 1.4), "phi": rng.uniform(-3, 3)}


def _s_euler_rate(rng):
    d = _s_euler(rng)
    d.update({f"w{i}": rng.uniform(-1, 1) for i in (1, 2, 3)})
    return d


def _s_quat(rng):
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    return {f"q{i + 1}": q[i] for i in range(4)}


def _s_quat_rate(rng):
    d = _s_quat(rng)
    d.update({f"w{i}": rng.uniform(-1, 1) for i in (1, 2, 3)})
    return d


def _s_dth(rng):
    return {"dth": rng.uniform(-0.5, 0.5)}


DERIVATIONS = {d.id: d for d in [
    Derivation(
        "m01.D1", "m01.L1",
        "Show that trace(A) depends only on the principal angle. Give trace(A) as a "
        "function of phi.",
        ["phi"], "1 + 2*cos(phi)", _s_angle),
    Derivation(
        "m01.D2", "m01.L2",
        "Multiply out A = R1(phi) R2(theta) R3(psi). Give the element in row 2, column 1.",
        ["psi", "theta", "phi"], "sin(phi)*sin(theta)*cos(psi) - cos(phi)*sin(psi)", _s_euler),
    Derivation(
        "m01.D3", "m01.L2",
        "Derive the 3-2-1 Euler angle rates from omega_B = [w1, w2, w3]. Give d(psi)/dt.",
        ["theta", "phi", "w1", "w2", "w3"], "(sin(phi)*w2 + cos(phi)*w3)/cos(theta)", _s_euler_rate),
    Derivation(
        "m01.D4", "m01.L3",
        "Expand A(q) = (q4^2 - |q_v|^2) I - 2 q4 [q_v x] + 2 q_v q_v^T. Give the element in "
        "row 1, column 2 in terms of q1..q4.",
        ["q1", "q2", "q3", "q4"], "2*(q1*q2 + q3*q4)", _s_quat),
    Derivation(
        "m01.D5", "m01.L3",
        "An error rotation of angle dth about a unit axis. Give the second-order Taylor "
        "polynomial of the scalar part dq4 in dth.",
        ["dth"], "1 - dth**2/8", _s_dth, mode="exact"),
    Derivation(
        "m01.D6", "m01.L4",
        "From dq/dt = 1/2 [omega; 0] ⊗ q (M&C product), give dq4/dt in terms of q1..q4 and w1..w3.",
        ["q1", "q2", "q3", "q4", "w1", "w2", "w3"], "-(q1*w1 + q2*w2 + q3*w3)/2", _s_quat_rate),
]}


# --------------------------------------------------------------------------
# Lessons
# --------------------------------------------------------------------------

LESSONS = [
    Lesson(
        "m01.L1", "Frames and direction cosine matrices",
        "lessons/m01/L1_frames_and_dcms.ipynb", "graders/m01/test_l1_frames.py",
        ["m01.elementary", "m01.composition", "m01.axis-angle"],
        ["State what A_BN does to vector components (passive convention).",
         "Write R1, R2, R3 from memory and compose rotations in the right order.",
         "Get the principal axis and angle from a DCM, also near 0 and 180 deg."]),
    Lesson(
        "m01.L2", "Euler angles and gimbal lock",
        "lessons/m01/L2_euler_angles.ipynb", "graders/m01/test_l2_euler.py",
        ["m01.euler321", "m01.gimbal-lock"],
        ["Convert between 3-2-1 Euler angles and a DCM in both directions.",
         "Derive the Euler angle rates from body rates.",
         "Explain gimbal lock with the rate equation and show it numerically."]),
    Lesson(
        "m01.L3", "Quaternions",
        "lessons/m01/L3_quaternions.ipynb", "graders/m01/test_l3_quaternions.py",
        ["m01.quat-def", "m01.quat-product", "m01.quat-error"],
        ["Build q from axis and angle and A(q) from q.",
         "Use the M&C product convention and know how it differs from Hamilton.",
         "Compute an attitude error that is correct for q and -q."]),
    Lesson(
        "m01.L4", "Attitude kinematics and integration",
        "lessons/m01/L4_kinematics.ipynb", "graders/m01/test_l4_kinematics.py",
        ["m01.quat-kinematics", "m01.integration"],
        ["Write dq/dt = 1/2 Xi(q) omega and use it.",
         "Propagate attitude exactly for constant rate and with RK4 for varying rate.",
         "Measure integrator order and norm drift."]),
]


# --------------------------------------------------------------------------
# Interview question bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m01.i01", "Why do flight codes prefer quaternions to Euler angles?", [
        "No singularity anywhere: every 3-parameter set has one (gimbal lock for Euler angles).",
        "Kinematics are bilinear in q and omega: no trigonometric functions, cheap and smooth.",
        "Composition is one quaternion product; normalisation is trivial.",
        "Cost: 4 parameters with one constraint, and the double cover (q and -q) must be handled.",
    ]),
    InterviewQuestion("m01.i02", "What is gimbal lock? Is it a physical problem?", [
        "For 3-2-1 at theta = +/-90 deg the first and third rotation axes line up.",
        "psi and phi are no longer unique; only their sum or difference is defined.",
        "The rate equation has 1/cos(theta): finite body rates need infinite Euler rates.",
        "It is a property of the parameterisation, not of the motion (a real gimbal is the physical analogue).",
    ]),
    InterviewQuestion("m01.i03", "q and -q: what do they mean and why should a control engineer care?", [
        "Both give the same A(q), because A is quadratic in q (double cover of SO(3)).",
        "An error quaternion with dq4 < 0 is the long way round (angle > 180 deg).",
        "Control laws that ignore the sign can 'unwind': rotate almost 360 deg needlessly.",
        "Fix: use sign(dq4) in the control law, or force dq4 >= 0 (with hysteresis near 180 deg).",
    ]),
    InterviewQuestion("m01.i04", "List the properties of a DCM and what its rows and columns mean.", [
        "Orthogonal: A^T A = I, and det(A) = +1 (proper rotation, no reflection).",
        "9 numbers, 6 constraints, 3 degrees of freedom.",
        "Rows of A_BN are the B axes written in N; columns are the N axes written in B.",
        "Inverse = transpose; A_CN = A_CB A_BN.",
    ]),
    InterviewQuestion("m01.i05", "How do you compute the attitude error between the estimate and the command?", [
        "dq = q ⊗ q_c^-1 (state the convention; error in body or reference frame).",
        "Small angles: dq ≈ [dtheta/2; 1], so dtheta ≈ 2 dq_v is the vector a PD law uses.",
        "Angle: 2 atan2(|dq_v|, |dq4|) is robust; 2 acos(dq4) loses precision near zero.",
        "Handle the sign of dq4 (shortest rotation).",
    ]),
    InterviewQuestion("m01.i06", "Your quaternion propagator drifts off unit norm. What do you do?", [
        "Cause: truncation and round-off in a general-purpose integrator.",
        "Normalise after each step: q / |q| (first-order correct, standard practice).",
        "Better: closed-form step for constant omega over dt, which is norm-preserving by construction.",
        "Monitor | |q| - 1 | as a health check; a big value means a bug, not round-off.",
    ]),
    InterviewQuestion("m01.i07", "Active versus passive rotation: explain and give a typical bug.", [
        "Active rotates the vector in one frame; passive keeps the vector and changes the frame.",
        "The matrices are transposes of each other (same angle).",
        "Typical bug: sign error or inverted attitude after mixing libraries (e.g. scipy is active).",
        "Remedy: write the convention down and unit-test against a hand-made 90 deg case.",
    ]),
    InterviewQuestion("m01.i08", "Hamilton versus JPL/Shuster quaternions: what is different?", [
        "Hamilton: ij = k. Shuster/JPL: ij = -k (the product of quaternions changes sign in the cross term).",
        "Scalar-first versus scalar-last storage is a separate, independent choice.",
        "With Shuster's product, A(q ⊗ p) = A(q) A(p): composition in natural order for passive DCMs.",
        "Mixing them silently inverts compositions; ROS/Eigen use Hamilton, M&C and many NASA codes use JPL.",
    ]),
    InterviewQuestion("m01.i09", "State Euler's rotation theorem and how you get axis and angle from a DCM.", [
        "Any rotation equals one rotation about a fixed axis e by angle phi.",
        "e is the eigenvector of A with eigenvalue 1.",
        "cos(phi) = (trace(A) - 1) / 2; e from the antisymmetric part when sin(phi) is not small.",
        "Near 180 deg use the symmetric part (A + A^T) / 2 + ... instead.",
    ], level="deep"),
    InterviewQuestion("m01.i10", "Why is acos((trace - 1)/2) a poor way to compute small angles?", [
        "cos is flat near 0: a round-off of eps in the argument gives an angle error of order sqrt(eps).",
        "With double precision that is about 1e-8 rad, far worse than the data.",
        "Use atan2(|antisymmetric part|, (trace - 1)/2) or the quaternion vector part.",
    ], level="deep"),
    InterviewQuestion("m01.i11", "You integrate gyro rates at 100 Hz on a flight computer. Which integrator and why?", [
        "Treat omega as constant over the step: exact quaternion exponential update.",
        "Multi-axis vibrating rates cause coning: the order of rotations matters (non-commutative).",
        "Use coning-compensated algorithms (e.g. two-sample rotation vector) or a higher rate.",
        "Normalise and monitor the norm.",
    ], level="deep"),
    InterviewQuestion("m01.i12", "What is the dimension of SO(3)? Compare common attitude parameterisations.", [
        "3 degrees of freedom.",
        "Euler angles: 3, singular. Rotation vector: 3, singular at 2*pi. MRPs: 3, singular at 360 deg (shadow set fixes it).",
        "Quaternion: 4, one constraint, no singularity, double cover. DCM: 9, six constraints, unique.",
        "No 3-parameter set is global and non-singular (topology of SO(3)).",
    ]),
]


MODULE = Module(
    id="m01",
    title="Attitude representations and kinematics",
    summary=("DCMs, Euler angles, quaternions and how attitude evolves in time. "
             "Everything later (estimation, control, guidance) is built on this."),
    lessons=LESSONS,
    concepts=CONCEPTS,
    derivations=DERIVATIONS,
    interview=INTERVIEW,
    project="projects/m01_attitude_toolkit.md",
    weeks=3,
    extra={"workspace": "workspace/m01_attitude.py"},
)
