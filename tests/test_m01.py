"""Self-tests of Module 1 drill generators (not of your workspace code).

SPOILER WARNING: these tests recompute drill answers with independent
references (textbook matrices written out by hand, scipy, numerical
integration).

Each test reads the numbers from the printed prompt, as a learner does,
and checks that the independent result is accepted by the drill's own
tolerance. More Module 1 checks are in tests/test_tool.py.
"""

import importlib
import re

import numpy as np
import pytest
from scipy.linalg import expm
from scipy.spatial.transform import Rotation as Rot

from gnclab import answers

m01 = importlib.import_module("gnclab.content.m01")

D2R = np.pi / 180


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))


def _nums(text):
    return [float(x) for x in re.findall(r"[-+]?\d+\.?\d*(?:e[-+]?\d+)?", text)]


def _each(gen, n=100, seed=0):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        yield gen(rng)


def _accepts(p, ref):
    return answers.matches(np.asarray(ref, dtype=float), p.answer, p.atol, p.rtol,
                           p.sign_ambiguous)


def _R(axis, a):
    """Passive elementary rotation, written out as in the textbook (M&C Eq. 2.164)."""
    c, s = np.cos(a), np.sin(a)
    return [np.array([[1, 0, 0], [0, c, s], [0, -s, c]]),
            np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]),
            np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])][axis]


def _A_of_q(q):
    """M&C Eq. 2.125, written out."""
    q1, q2, q3, q4 = q / np.linalg.norm(q)
    return np.array([
        [q1**2 - q2**2 - q3**2 + q4**2, 2 * (q1 * q2 + q3 * q4), 2 * (q1 * q3 - q2 * q4)],
        [2 * (q2 * q1 - q3 * q4), -q1**2 + q2**2 - q3**2 + q4**2, 2 * (q2 * q3 + q1 * q4)],
        [2 * (q3 * q1 + q2 * q4), 2 * (q3 * q2 - q1 * q4), -q1**2 - q2**2 + q3**2 + q4**2]])


def _matrix(prompt):
    return np.array(_nums(prompt.split(":", 1)[1] if ":" in prompt else prompt)[-9:]).reshape(3, 3)


def test_elem_entry_vs_textbook():
    for p in _each(m01.g_elem_entry):
        axis, ang, i, j = _nums(p.prompt)
        assert _accepts(p, _R(int(axis) - 1, ang * D2R)[int(i) - 1, int(j) - 1])


def test_transform_vector_vs_textbook():
    for p in _each(m01.g_transform_vector):
        ang, axis, *r = _nums(p.prompt)[:5]
        assert _accepts(p, _R(int(axis) - 1, ang * D2R) @ np.array(r))


def test_compose_vs_textbook():
    for p in _each(m01.g_compose):
        a1, t1, a2, t2, i, j = _nums(p.prompt.replace("A_BN", "").replace("A_CB", "")
                                     .replace("A_CN", ""))
        A = _R(int(a2) - 1, t2 * D2R) @ _R(int(a1) - 1, t1 * D2R)
        assert _accepts(p, A[int(i) - 1, int(j) - 1])


def test_principal_angle_vs_rodrigues():
    for p in _each(m01.g_principal_angle):
        A = _matrix(p.prompt)
        w, v = np.linalg.eig(A)
        # the two complex eigenvalues are exp(+-i phi)
        phi = np.degrees(np.max(np.abs(np.angle(w))))
        assert _accepts(p, phi)


def test_principal_axis_vs_eigenvector_and_rodrigues():
    for p in _each(m01.g_principal_axis):
        A = _matrix(p.prompt)
        w, v = np.linalg.eig(A)
        e = np.real(v[:, np.argmin(np.abs(w - 1))])
        e /= np.linalg.norm(e)
        phi = np.arccos((np.trace(A) - 1) / 2)
        ex = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]])
        # passive Rodrigues form (M&C Eq. 2.109); pick the sign that rebuilds A
        rebuilt = np.cos(phi) * np.eye(3) + (1 - np.cos(phi)) * np.outer(e, e) - np.sin(phi) * ex
        if not np.allclose(rebuilt, A, atol=1e-3):
            e = -e
        assert _accepts(p, e)


def test_euler_drills_rebuild_the_dcm():
    """Rebuild A = R1(phi) R2(theta) R3(psi) by brute-force search, not by the asin/atan2 formulas."""
    from scipy.optimize import least_squares
    for gen, k in [(m01.g_euler_pitch, 1), (m01.g_euler_yaw, 0)]:
        for p in _each(gen, n=40):
            A = _matrix(p.prompt)

            def res(x):
                return (_R(0, x[2]) @ _R(1, x[1]) @ _R(2, x[0]) - A).ravel()

            best = min((least_squares(res, x0) for x0 in
                        np.radians([[a, b, c] for a in (-120, 0, 120) for b in (-45, 45)
                                    for c in (-120, 0, 120)])), key=lambda r: r.cost)
            ang = np.degrees(best.x)
            ang[1] = (ang[1] + 180) % 360 - 180
            if abs(ang[1]) > 90:  # the other solution of the same DCM
                ang = ang + [180, 0, 180]
                ang[1] = np.sign(ang[1]) * 180 - ang[1]
            ang[[0, 2]] = (ang[[0, 2]] + 180) % 360 - 180
            assert best.cost < 1e-6 and abs(ang[1]) < 90
            assert _accepts(p, ang[k])


def _singular_middle_angle(seq):
    """Smallest middle angle in [0, 180) where the Euler-rate matrix loses rank."""
    i, j, k = [int(c) - 1 for c in seq.split("-")]
    e = np.eye(3)
    grid = np.radians(np.arange(0.0, 180.0, 0.5))
    for t2 in grid:
        # body rate = R_k(t3) R_j(t2) e_i * d1 + R_k(t3) e_j * d2 + e_k * d3; take t3 = 0.3
        M = np.column_stack([_R(k, 0.3) @ _R(j, t2) @ e[i], _R(k, 0.3) @ e[j], e[k]])
        if abs(np.linalg.det(M)) < 1e-9:
            return np.degrees(t2)
    raise AssertionError(seq)


def test_singularity_vs_rank_of_rate_matrix():
    for p in _each(m01.g_singularity, n=40):
        seq = re.search(r"(\d-\d-\d)", p.prompt).group(1)
        assert _accepts(p, _singular_middle_angle(seq))


def test_quat_from_axis_angle_vs_scipy():
    for p in _each(m01.g_quat_from_axis_angle):
        phi, *e = _nums(p.prompt)[:4]
        q = Rot.from_rotvec(np.array(e) * phi * D2R).as_quat()
        assert _accepts(p, q)
        # and the answer is the attitude of the textbook DCM
        assert np.allclose(_A_of_q(np.asarray(p.answer)), _A_of_q(q), atol=1e-9)


def _q(text):
    return np.array(_nums(text.split("=", 1)[1]))


def test_error_angle_vs_dcm_trace():
    for p in _each(m01.g_error_angle):
        line_q, line_r = p.prompt.splitlines()[:2]
        dA = _A_of_q(_q(line_q)) @ _A_of_q(_q(line_r)).T
        ang = np.degrees(np.arccos(np.clip((np.trace(dA) - 1) / 2, -1, 1)))
        assert _accepts(p, ang)


def test_small_angle_vs_exact_rotation_vector():
    for p in _each(m01.g_small_angle):
        dq = np.array(_nums(p.prompt.split("=", 1)[1].split("]")[0]))
        assert _accepts(p, Rot.from_quat(dq).as_rotvec())


def test_quat_dot_vs_dcm_propagation():
    """Propagate A with dA/dt = -[w x] A (M&C Eq. 3.21) and difference the quaternion."""
    h = 1e-5
    for p in _each(m01.g_quat_dot):
        nums = _nums(p.prompt)
        q, w = np.array(nums[:4]), np.array(nums[4:7])
        q /= np.linalg.norm(q)
        wx = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
        A1 = expm(-wx * h) @ _A_of_q(q)
        q1 = Rot.from_matrix(A1.T).as_quat()
        if q1 @ q < 0:
            q1 = -q1
        assert _accepts(p, (q1 - q) / h)


def test_constant_spin_vs_textbook_dcm():
    for p in _each(m01.g_constant_spin):
        _, _, _, _, rate, axis, t = _nums(p.prompt)
        A = _R(int(axis) - 1, rate * t * D2R)
        q = Rot.from_matrix(A.T).as_quat()
        assert _accepts(p, q)


def _global_error(method, h):
    """Integrate dy/dt = y from 0 to 2 with a fixed step."""
    def f(t, y):
        return y

    def exact(t):
        return np.exp(t)

    t, y = 0.0, 1.0
    for _ in range(int(round(2.0 / h))):
        if method == "forward Euler":
            y = y + h * f(t, y)
        else:
            k1 = f(t, y)
            k2 = f(t + h / 2, y + h / 2 * k1)
            k3 = f(t + h / 2, y + h / 2 * k2)
            k4 = f(t + h, y + h * k3)
            y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        t += h
    return abs(y - exact(2.0))


def test_integrator_order_vs_measured_error_ratio():
    for p in _each(m01.g_integrator_order, n=20):
        name = "forward Euler" if "Euler" in p.prompt else "RK4"
        k = _nums(p.prompt)[-1]
        h = 0.1
        ratio = _global_error(name, h) / _global_error(name, h / k)
        assert ratio == pytest.approx(p.answer, rel=0.1)
