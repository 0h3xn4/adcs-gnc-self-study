"""Shared grader helpers for Module 2: the workspace proxy and independent references.

SPOILER WARNING - see graders/README.md.

The references here use scipy (Rotation, solve_ivp, eigh) and direct sums
over point-mass clouds. They never call the learner's code.
"""

from __future__ import annotations

import functools
import importlib
import os

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation as Rot


class _Workspace:
    """Attribute access returns the learner's function, wrapped so that a
    missing implementation fails with a clear message."""

    def __init__(self, module_name: str):
        self._name = module_name
        self._mod = None

    def _module(self):
        if self._mod is None:
            self._mod = importlib.import_module(self._name)
        return self._mod

    def __getattr__(self, attr):
        if attr.startswith("_"):
            raise AttributeError(attr)
        fn = getattr(self._module(), attr, None)
        if fn is None:
            pytest.fail(f"{attr}() is missing in {self._name}", pytrace=False)

        @functools.wraps(fn)
        def call(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except NotImplementedError:
                pytest.fail(f"{attr}() is not implemented yet", pytrace=False)

        return call


ws = _Workspace(os.environ.get("GNCLAB_WS_M02", "workspace.m02_dynamics"))

MU = 3.986004418e14

# ---- attitude (scipy is ACTIVE; transpose for the passive M&C DCM) ----------


def ref_A_q(q):
    return Rot.from_quat(np.asarray(q, float) / np.linalg.norm(q)).as_matrix().T


def ref_A_rotvec(v):
    return Rot.from_rotvec(v).as_matrix().T


def rand_quats(n, rng):
    q = rng.normal(size=(n, 4))
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def rand_dcm(rng):
    return Rot.random(random_state=rng).as_matrix().T


def wx(w):
    return np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])


# ---- mass clouds: inertia computed directly from its definition -------------


def cloud_inertia(m, p):
    """Inertia about the origin of point masses m (n,) at positions p (n, 3)."""
    r2 = np.sum(p * p, axis=1)
    return np.einsum("i,ijk->jk", m, r2[:, None, None] * np.eye(3) - p[:, :, None] * p[:, None, :])


def box_cloud(mass, a, b, c, n=3):
    """Gauss-Legendre point cloud of a homogeneous box centred at the origin.

    n Gauss points per edge integrate x^2 exactly, so cloud_inertia of this
    cloud is the exact box inertia.
    """
    x, w = np.polynomial.legendre.leggauss(n)
    X, Y, Z = np.meshgrid(x * a / 2, x * b / 2, x * c / 2, indexing="ij")
    W = np.einsum("i,j,k->ijk", w, w, w) / 8.0
    return mass * W.ravel(), np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])


def rand_body(rng):
    """A random rigid body as a point cloud: a few boxes, rotated and shifted."""
    ms, ps = [], []
    for _ in range(int(rng.integers(2, 5))):
        m, p = box_cloud(rng.uniform(1, 20), *rng.uniform(0.2, 2.0, 3))
        p = p @ rand_dcm(rng) + rng.uniform(-1.5, 1.5, 3)
        ms.append(m)
        ps.append(p)
    return np.concatenate(ms), np.concatenate(ps)


def rand_inertia(rng, lo=1.0, hi=50.0):
    """A random valid, non-diagonal inertia matrix about the centre of mass."""
    m, p = rand_body(rng)
    p = p - m @ p / m.sum()
    I = cloud_inertia(m, p)
    return I * rng.uniform(lo, hi) / np.trace(I) * 3


# ---- rigid-body reference dynamics --------------------------------------------


def ref_omega_dot(I, w, tau=None, h=None, hdot=None):
    H = I @ w + (0 if h is None else h)
    rhs = -np.cross(w, H) + (0 if tau is None else tau) - (0 if hdot is None else hdot)
    return np.linalg.solve(I, rhs)


def ref_qdot(q, w):
    """M&C kinematics dq/dt = 1/2 [w; 0] ⊗ q (checked against dA/dt = -[w x] A in tests/test_m02.py)."""
    qv, q4 = q[:3], q[3]
    return 0.5 * np.r_[q4 * w - np.cross(w, qv), -w @ qv]


def ref_solve(I, q0, w0, t_final, torque_fn=None, t_eval=None, rtol=1e-12, atol=1e-12):
    """High-accuracy (q, omega) trajectory with solve_ivp (DOP853)."""
    def f(t, x):
        q, w = x[:4], x[4:]
        tau = None if torque_fn is None else torque_fn(t, q / np.linalg.norm(q), w)
        return np.r_[ref_qdot(q, w), ref_omega_dot(I, w, tau)]
    sol = solve_ivp(f, (0, t_final), np.r_[q0, w0], method="DOP853", rtol=rtol, atol=atol,
                    t_eval=t_eval)
    return sol


def q_angle(q, p):
    """Attitude difference angle (rad) between two quaternions, sign-insensitive."""
    return float(Rot.from_matrix((ref_A_q(q) @ ref_A_q(p).T).T).magnitude())


# ---- formatting -----------------------------------------------------------------


def arr(x, shape=None, name="result"):
    """Convert a return value to a float array and check its shape."""
    try:
        a = np.asarray(x, dtype=float)
    except (TypeError, ValueError):
        pytest.fail(f"{name} is not numeric: {x!r}", pytrace=False)
    if shape is not None and a.shape != shape:
        pytest.fail(f"{name} has shape {a.shape}, expected {shape}", pytrace=False)
    return a


def num(x, name="result"):
    a = np.asarray(x, dtype=float)
    if a.size != 1:
        pytest.fail(f"{name} must be a single number, got shape {a.shape}", pytrace=False)
    return float(a.reshape(()))


def fmt(x):
    return np.array2string(np.asarray(x, dtype=float), precision=4, suppress_small=True)
