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
                f"Give the element in row {i + 1}, column {j + 1} (counting from one)."),
        answer=A[i, j],
        why=("R_k(a) has 1 at (k,k), cos a on the other two diagonal places, +sin a at the "
             "cyclic position (1,2), (2,3) or (3,1), and -sin a at its mirror place "
             "(M&C §2.9.6). The passive matrix is the transpose of the active "
             "one (M&C p. 26, Eq. 2.111b)."),
    )


def g_transform_vector(rng) -> Problem:
    axis = int(rng.integers(0, 3))
    ang = float(rng.integers(15, 75)) * float(rng.choice([-1, 1]))
    r_N = _round(rng.uniform(-5, 5, 3), 1)
    A = _A_elem(axis, ang * D2R)
    return Problem(
        prompt=(f"Frame B is frame N rotated by {ang:.0f} deg about axis {axis + 1}.\n"
                f"r_N = {_vec(r_N, 1)}.  Give r_B (3 numbers)."),
        atol=1e-3,
        answer=A @ r_N,
        why=("r_B = A_BN r_N with A_BN = R_k(angle): the passive matrix acts on components "
             "(M&C Eqs. 2.42, 2.99)."),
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
                f"Give the element in row {i + 1}, column {j + 1} (counting from one) of A_CN."),
        atol=1e-3,
        answer=A_CN[i, j],
        why=("A_CN = A_CB A_BN: the newest rotation stands on the left (subscripts cancel "
             "inside; M&C Eq. 2.47)."),
    )


def g_principal_angle(rng) -> Problem:
    e = _rand_unit(rng)
    phi = float(rng.uniform(20, 170))
    A = Rot.from_rotvec(e * phi * D2R).as_matrix().T
    return Problem(
        prompt=("Give the principal rotation angle (deg, 0..180) of this DCM. Use your "
                f"result of m01.D1 (the trace of A as a function of phi):\n{_mat(A)}"),
        answer=phi, atol=0.05, unit="deg",
        why=("Your D1 result ties trace(A) to phi alone. Solve it for phi on 0..180 deg "
             "(M&C §2.9.1; M&C write the angle as vartheta)."),
    )


def g_principal_axis(rng) -> Problem:
    e = _rand_unit(rng)
    phi = float(rng.uniform(30, 150))
    A = Rot.from_rotvec(e * phi * D2R).as_matrix().T
    return Problem(
        prompt=("Give the principal axis e (unit vector, 3 numbers) of this DCM.\n"
                f"The angle is between 0 and 180 deg.\n{_mat(A)}"),
        answer=e, atol=3e-3,
        why=("The axis is the eigenvector with eigenvalue 1 (M&C Eq. 2.100). With A passive: "
             "[e x] = (A^T - A) / (2 sin phi), so e1 = (A23 - A32) / (2 sin phi), etc. "
             "(M&C Eq. 2.114)."),
    )


def g_euler_pitch(rng) -> Problem:
    psi, th, ph = rng.uniform(-170, 170), rng.uniform(-80, 80), rng.uniform(-170, 170)
    A = Rot.from_euler("ZYX", [psi, th, ph], degrees=True).as_matrix().T
    return Problem(
        prompt=f"This DCM comes from a 3-2-1 Euler sequence. Give the pitch theta (deg):\n{_mat(A)}",
        answer=th, atol=0.05, unit="deg",
        why="For 3-2-1, A13 = -sin(theta), so theta = -asin(A13) (M&C §2.9.6, Eq. 2.171).",
    )


def g_euler_yaw(rng) -> Problem:
    psi, th, ph = rng.uniform(-170, 170), rng.uniform(-80, 80), rng.uniform(-170, 170)
    A = Rot.from_euler("ZYX", [psi, th, ph], degrees=True).as_matrix().T
    return Problem(
        prompt=f"This DCM comes from a 3-2-1 Euler sequence. Give the yaw psi (deg, -180..180):\n{_mat(A)}",
        answer=psi, atol=0.05, unit="deg", period=360,
        why=("For 3-2-1, psi = atan2(A12, A11) when cos(theta) > 0. atan2 keeps the quadrant. "
             "(M&C Eq. 2.172a, where this first angle is called phi.)"),
    )


def g_singularity(rng) -> Problem:
    seq = rng.choice(["3-2-1", "1-2-3", "3-1-3", "2-3-2", "1-2-1", "2-1-3"])
    symmetric = seq[0] == seq[-1]
    return Problem(
        prompt=(f"Euler sequence {seq}. Give the smallest non-negative value (deg) of the "
                "middle angle where the sequence is singular (gimbal lock)."),
        answer=0.0 if symmetric else 90.0, atol=1e-6, unit="deg",
        why=("Asymmetric sequences (all three axes differ) lock at +/-90 deg; symmetric "
             "sequences (first axis = last axis) lock at 0 and 180 deg. At lock the physical "
             "axes of the first and third rotations are collinear (M&C pp. 56-58)."),
    )


def g_quat_from_axis_angle(rng) -> Problem:
    axis = int(rng.integers(0, 3))
    phi = float(rng.choice([30, 45, 60, 90, 120, 150, 180, 240, 300]))
    e = np.eye(3)[axis] * float(rng.choice([-1, 1]))
    q = np.concatenate([e * np.sin(phi * D2R / 2), [np.cos(phi * D2R / 2)]])
    return Problem(
        prompt=(f"Rotation of {phi:.0f} deg about e = {_vec(e, 0)}.\n"
                "Give q = [q1, q2, q3, q4] (scalar last)."),
        atol=1e-3,
        answer=q, sign_ambiguous=True,
        why="q = [e sin(phi/2); cos(phi/2)] (M&C Eq. 2.124). q and -q are the same attitude (M&C p. 47).",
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
        atol=1e-3,
        answer=ans,
        why=("q ⊗ p = [q4 p_v + p4 q_v - q_v x p_v ;  q4 p4 - q_v . p_v] (M&C Eq. 2.82a). "
             "The minus sign on the cross product is the M&C convention; Hamilton's product "
             "has a plus sign (M&C Eq. 2.82b and p. 38)."),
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
        why=("dq = q ⊗ q_ref^-1 (M&C Eq. 7.2); angle = 2 atan2(|dq_v|, |dq4|) from "
             "q = [e sin(a/2); cos(a/2)] (M&C Eq. 2.124). The absolute value of dq4 picks the "
             "short way round, because q and -q are the same attitude (M&C p. 47)."),
    )


def g_small_angle(rng) -> Problem:
    ang = float(rng.uniform(0.5, 5))
    dq = np.concatenate([_rand_unit(rng) * np.sin(ang * D2R / 2), [np.cos(ang * D2R / 2)]])
    return Problem(
        prompt=(f"Error quaternion dq = {_vec(dq, 6)}.\n"
                "Use the small-angle form to give the error rotation vector dtheta (rad, 3 numbers)."),
        answer=2 * dq[:3], atol=2e-5,
        why="For small angles dq ≈ [dtheta/2; 1], so dtheta ≈ 2 dq_v (M&C Eq. 2.184).",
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
        why="dq/dt = 1/2 Xi(q) omega, Xi(q) = [q4 I + [q_v x]; -q_v^T] (M&C §3.2.1, §2.7).",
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
        atol=1e-3,
        answer=q, sign_ambiguous=True,
        why=("Constant omega about a fixed axis: total angle = |omega| t (M&C Eq. 2.134), "
             "q = [e sin(phi/2); cos(phi/2)] (M&C Eq. 2.124)."),
    )


def g_integrator_order(rng) -> Problem:
    name, order = [("forward Euler", 1), ("classic RK4", 4)][int(rng.integers(0, 2))]
    k = int(rng.choice([2, 4]))
    return Problem(
        prompt=(f"You integrate a smooth ODE over a fixed time span with {name}.\n"
                f"You divide the step size by {k}. By what factor does the global error shrink?"),
        answer=float(k ** order), atol=1e-6,
        why=("Global error of an order-p method scales with h^p. Vallado §8.5, p. 529, "
             "states this for RK4: fourth-order global error. Vallado calls forward Euler "
             "the first-order Taylor series (Eq. 8-5); its first-order global error follows "
             "by the same rule, but Vallado does not state it."),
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
        "notebooks/m01/L1_frames_and_dcms.ipynb", "graders/m01/test_l1_frames.py",
        ["m01.elementary", "m01.composition", "m01.axis-angle"],
        ["State what A_BN does to vector components (passive convention).",
         "Write R1, R2, R3 from memory and compose rotations in the right order.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Compute the principal axis and angle of a DCM, also near 0 and 180 deg."]),
    Lesson(
        "m01.L2", "Euler angles and gimbal lock",
        "notebooks/m01/L2_euler_angles.ipynb", "graders/m01/test_l2_euler.py",
        ["m01.euler321", "m01.gimbal-lock"],
        ["Convert between 3-2-1 Euler angles and a DCM in both directions.",
         "Derive the Euler angle rates from body rates.",
         "Explain gimbal lock with the rate equation and show it numerically."]),
    Lesson(
        "m01.L3", "Quaternions",
        "notebooks/m01/L3_quaternions.ipynb", "graders/m01/test_l3_quaternions.py",
        ["m01.quat-def", "m01.quat-product", "m01.quat-error"],
        ["Build q from axis and angle and A(q) from q.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Multiply quaternions in the M&C convention and explain how it differs from Hamilton's.",
         "Compute an attitude error that is correct for q and -q."]),
    Lesson(
        "m01.L4", "Attitude kinematics and integration",
        "notebooks/m01/L4_kinematics.ipynb", "graders/m01/test_l4_kinematics.py",
        ["m01.quat-kinematics", "m01.integration"],
        # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
        ["Derive the quaternion kinematic equation dq/dt = 1/2 Xi(q) omega and compute dq/dt with it.",
         "Propagate attitude exactly for constant rate and with RK4 for varying rate.",
         "Measure integrator order and norm drift."]),
]


# --------------------------------------------------------------------------
# Interview question bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m01.i01", "Why do flight codes prefer quaternions to Euler angles?", [
        "No singularity: every global 3-parameter set has one (M&C p. 45; gimbal lock for Euler "
        "angles); M&C call the quaternion the choice for estimation and control (p. 313).",
        "Kinematics are linear in q for given omega and in omega for given q, with no "
        "trigonometric functions (M&C §3.2.1).",
        "Composition is one bilinear quaternion product, A(q ⊗ p) = A(q) A(p) (M&C Eq. 2.133); "
        "one norm constraint instead of six for the DCM (M&C p. 46).",
        "Cost: 4 parameters with one constraint, and the 2:1 mapping (q and -q) must be "
        "handled (M&C p. 47).",
    ]),
    InterviewQuestion("m01.i02", "What is gimbal lock? Is it a physical problem?", [
        "For 3-2-1 at theta = +/-90 deg the physical axes of the first and third rotations "
        "are collinear (M&C pp. 57-58).",
        "psi and phi are no longer unique; only their sum or difference is defined (M&C Eq. 2.173).",
        "The rate equation has 1/cos(theta): the yaw and roll rates become infinite for a "
        "general finite body rate (M&C §3.2.5, p. 75).",
        "For a strapdown spacecraft it is a property of the parameterisation; on a gimbaled "
        "platform it is physical (M&C p. 75).",
    ]),
    InterviewQuestion("m01.i03", "q and -q: what do they mean and why should a control engineer care?", [
        "Both give the same A(q), because A is quadratic in q (2:1 mapping; M&C p. 47).",
        "With dq4 < 0 the error quaternion describes a rotation of more than 180 deg about "
        "its axis (from q = [e sin(a/2); cos(a/2)], M&C Eq. 2.124).",
        "A control law that ignores the sign may not take the shortest path; this is "
        "'unwinding' (M&C §7.2, p. 291; §7.6, p. 313).",
        "Fix: use sign(dq4) in the control law (M&C Eq. 7.12); with noise near 180 deg, a "
        "hysteresis region (M&C §7.6, Fig. 7.14).",
    ]),
    InterviewQuestion("m01.i04", "List the properties of a DCM and what its rows and columns mean.", [
        "Orthogonal: A^T A = I, and det(A) = +1 (proper rotation, no reflection; M&C pp. 27-31).",
        "9 numbers, 6 constraints, 3 degrees of freedom (M&C p. 42).",
        "Rows of A_BN are the B axes written in N; columns are the N axes written in B "
        "(M&C Eq. 2.45, p. 27).",
        "Inverse = transpose; A_CN = A_CB A_BN (M&C Eqs. 2.44, 2.47).",
    ]),
    InterviewQuestion("m01.i05", "How do you compute the attitude error between the estimate and the command?", [
        "dq = q ⊗ q_c^-1 (M&C Eq. 7.2; state the convention: error in body or reference "
        "frame, M&C Eqs. 2.178-2.179).",
        "Small angles: dq ≈ [dtheta/2; 1], so dtheta ≈ 2 dq_v (M&C Eq. 2.184); M&C's PD law "
        "feeds back dq_1:3 (Eq. 7.7).",
        "Angle: 2 atan2(|dq_v|, |dq4|); 2 acos(dq4) loses precision near zero (computed in "
        "the L1 'See it' cell).",
        "Handle the sign of dq4 (shortest rotation; M&C Eq. 7.12).",
    ]),
    InterviewQuestion("m01.i06", "Your quaternion propagator drifts off unit norm. What do you do?", [
        "Cause: the exact kinematics preserve the norm (M&C Eq. 3.19), so the drift comes "
        "from the numerical integration.",
        "Normalise: q / |q|. The course does it after each step. Solà re-normalises "
        "'if needed' (Solà 2017, p. 52); M&C normalise filter estimates after each update "
        "(M&C §5.8, p. 222).",
        "Better: closed-form step for constant omega over dt, a product of unit quaternions, so "
        "norm-preserving (Solà 2017, p. 52; M&C Eqs. 6.60-6.61).",
        "Check the evolution of the norm over time (Solà 2017, p. 52).",
    ]),
    InterviewQuestion("m01.i07", "Active versus passive rotation: explain and give a typical bug.", [
        "Active (alibi) rotates the vector in one frame; passive (alias) keeps the vector and "
        "changes the frame (M&C p. 26).",
        "Same magnitude, opposite sense: the matrices are transposes of each other "
        "(M&C p. 26, Eq. 2.111b).",
        "Typical bug: an unexpected minus sign; M&C report a real flight-software sign error "
        "(WMAP velocity aberration, p. 26, footnote 1).",
        "Remedy: write the convention down and unit-test against a hand-made 90 deg case.",
    ]),
    InterviewQuestion("m01.i08", "Hamilton versus JPL/Shuster quaternions: what is different?", [
        "Hamilton: ij = k. JPL: ij = -k, so the cross term of the product changes sign "
        "(Solà 2017, Eqs. 144-145, p. 36; M&C Eqs. 2.82a-b).",
        "Scalar-first versus scalar-last storage is a separate choice: Eigen stores the scalar "
        "last but is Hamilton (Solà 2017, §3.1.1, p. 35).",
        "With M&C's product, A(q ⊗ p) = A(q) A(p): same order as the DCM chain (M&C Eq. 2.133); "
        "with Hamilton's the order is reversed (M&C p. 47).",
        "Mixing them inverts compositions; Eigen, ROS, Ceres use Hamilton, JPL is mostly used "
        "in aerospace (Solà 2017, p. 34).",
    ]),
    InterviewQuestion("m01.i09", "State Euler's rotation theorem and how you get axis and angle from a DCM.", [
        "Any rotation equals one rotation about a fixed axis e by angle phi (M&C §2.8).",
        "e is the eigenvector of A with eigenvalue 1 (M&C Eq. 2.100).",
        "cos(phi) = (trace(A) - 1) / 2 (M&C §2.9.1); e from the antisymmetric part when "
        "sin(phi) is not small (Eq. 2.114).",
        "At 180 deg use A + I = 2 e e^T (M&C Eq. 2.115); near 180 deg the symmetric part "
        "of A in general.",
    ], level="deep"),
    InterviewQuestion("m01.i10", "Why is acos((trace - 1)/2) a poor way to compute small angles?", [
        "cos is flat near 0, so arccos near 1 is badly conditioned.",
        "In double precision arccos cannot return a non-zero angle below about 1.5e-8 rad "
        "(computed in the L1 'See it' cell).",
        "Use atan2(|antisymmetric part|, (trace - 1)/2) or the quaternion vector part.",
    ], level="deep"),
    InterviewQuestion("m01.i11", "You integrate gyro rates at 100 Hz on a flight computer. Which integrator and why?", [
        "Treat omega as constant over the step: exact quaternion exponential update "
        "(M&C Eqs. 6.60-6.61).",
        "Two axes oscillating out of phase cause coning; rotations do not commute "
        "(Blaha & Gilmore 1973, p. 5-15; M&C p. 38).",
        "Use a coning-compensating attitude algorithm; the coning error grows with coning "
        "frequency times step size (Blaha & Gilmore 1973, pp. 3-11, 5-21).",
        "Normalise and check the norm (Solà 2017, p. 52).",
    ], level="deep"),
    InterviewQuestion("m01.i12", "What is the dimension of SO(3)? Compare common attitude parameterisations.", [
        "3 degrees of freedom (M&C p. 42).",
        "Euler angles: 3, singular (gimbal lock). Rotation vector: 3, kinematics singular at "
        "multiples of 2*pi (M&C p. 73). MRPs: 3, singular at 360 deg; the shadow set avoids it "
        "(M&C pp. 51, 236). Gibbs vector: infinite at 180 deg (M&C p. 49).",
        "Quaternion: 4, one constraint, no singularity, 2:1 mapping (M&C pp. 46-47). "
        "DCM: 9, six constraints, one matrix per attitude (M&C p. 42).",
        "No global 3-parameter set without singular points (M&C p. 45, citing Stuelpnagel 1964).",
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
