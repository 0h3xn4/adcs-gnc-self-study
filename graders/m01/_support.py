"""Shared grader helpers: the workspace proxy and the scipy reference.

SPOILER WARNING - see graders/README.md.
"""

from __future__ import annotations

import os

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as Rot

from graders._common import _Workspace, arr, fmt  # noqa: F401

ws = _Workspace(os.environ.get("GNCLAB_WS_M01", "workspace.m01_attitude"))

# ---- independent reference (scipy uses ACTIVE matrices, scalar-last q) ----


def ref_A_q(q):
    return Rot.from_quat(q).as_matrix().T


def ref_A_rotvec(v):
    return Rot.from_rotvec(v).as_matrix().T


def ref_A_321(psi, theta, phi):
    return Rot.from_euler("ZYX", [psi, theta, phi]).as_matrix().T


def ref_q_A(A):
    return Rot.from_matrix(np.asarray(A).T).as_quat()


def rand_quats(n, rng):
    q = rng.normal(size=(n, 4))
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def rand_axes(n, rng):
    e = rng.normal(size=(n, 3))
    return e / np.linalg.norm(e, axis=1, keepdims=True)


