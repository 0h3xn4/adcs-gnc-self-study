"""Worked examples with fading (didactic audit DID-06), Module 1 pilot.

SPOILER WARNING: this file computes the steps of worked examples. Read it
only to build the tool. The worked example itself is meant to be seen: it
shows the full solution of one problem, then the same kind of problem with
fewer steps shown (``gnclab worked <lesson>``).

Rules for these examples:
* Use only relations that the lesson page gives, with the same source.
* Never show a derivation target or how a grader checks something.
* All step texts are drafts: REVIEW against the cited source before release.

Lessons without an example, and why:
* m01.L2: the Euler extraction and rate formulas are derivation targets
  (m01.D2, m01.D3) and R1/R2 are left to the learner ("do the projection
  yourself"). A worked example would show them.
"""

from __future__ import annotations

import numpy as np

from gnclab.worked import Example, Step

D2R = np.pi / 180.0


def _r3(a: float) -> np.ndarray:
    """R3(a) as the lesson page prints it (M&C p. 55)."""
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])


def _random_dcm(rng) -> np.ndarray:
    """A random proper orthogonal matrix (QR of a Gaussian matrix)."""
    q, r = np.linalg.qr(rng.standard_normal((3, 3)))
    q = q @ np.diag(np.sign(np.diag(r)))
    if np.linalg.det(q) < 0:
        q[:, 0] = -q[:, 0]
    return q


def _v(x, n=4) -> str:
    return "[" + ", ".join(f"{float(v):+.{n}f}" for v in np.atleast_1d(x)) + "]"


ORD = {1: "first", 2: "second", 3: "third"}


# REVIEW (DID-06): worked example draft of 2026-12-18; check it against M&C
# Eq. 2.47 and p. 55 (as cited in lessons/m01/L1).
def m01_l1(rng) -> Example:
    a = float(rng.integers(15, 75))
    # Inputs are printed with 4 decimals and the answer uses the printed values.
    A_CB = np.round(_random_dcm(rng), 4)
    i, j = int(rng.integers(0, 3)), int(rng.integers(0, 2))   # column 3 of R3 is trivial
    col = np.round(_r3(a * D2R)[:, j], 4)
    row = A_CB[i]
    val = float(row @ col)
    rows = "\n".join("  " + _v(r) for r in A_CB)
    return Example(
        lesson="m01.L1", concept="m01.composition",
        title="compose two rotations",
        problem=(f"A_BN = R3({a:.0f} deg). A_CB is this matrix:\n{rows}\n"
                 f"Give the element in row {i + 1}, column {j + 1} of A_CN."),
        steps=[
            Step("Order: the newest rotation stands on the left, so A_CN = A_CB A_BN "
                 "(inner subscripts cancel; M&C Eq. 2.47). The element in row "
                 f"{i + 1}, column {j + 1} of A_CN is row {i + 1} of A_CB times column "
                 f"{j + 1} of A_BN.", "", None),
            Step(f"Column {j + 1} of R3({a:.0f} deg), from the R3 matrix of the lesson "
                 f"(M&C p. 55): {_v(col)}.",
                 f"Give column {j + 1} of A_BN = R3({a:.0f} deg) as three numbers.",
                 col, atol=1e-3, rtol=0.0),
            Step(f"Row {i + 1} of A_CB is {_v(row)}. The dot product with the column is "
                 f"{val:+.4f}.",
                 f"Give the element in row {i + 1}, column {j + 1} of A_CN.",
                 val, atol=1e-3, rtol=0.0),
        ],
        source="Markley & Crassidis, Eq. 2.47 (composition) and p. 55 (R3).",
    )


# Unit axes with short exact components, so the arithmetic stays readable.
_AXES = [np.array(v, float) / n for v, n in [
    ((1, 2, 2), 3), ((2, -1, 2), 3), ((-2, 2, 1), 3), ((0, 3, 4), 5), ((3, 0, -4), 5),
    ((4, -3, 0), 5)]]


# REVIEW (DID-06): worked example draft of 2026-12-18; check it against M&C
# Eq. 2.124 (as cited in lessons/m01/L3).
def m01_l3(rng) -> Example:
    e = _AXES[int(rng.integers(0, len(_AXES)))]
    phi = float(rng.choice([40, 70, 100, 110, 130, 140, 160]))
    half = phi / 2
    sc = np.array([np.sin(half * D2R), np.cos(half * D2R)])
    q = np.concatenate([e * sc[0], [sc[1]]])
    return Example(
        lesson="m01.L3", concept="m01.quat-def",
        title="quaternion from axis and angle",
        problem=(f"A rotation of {phi:.0f} deg about the unit axis e = {_v(e)}.\n"
                 "Give q = [q1, q2, q3, q4] (scalar last)."),
        steps=[
            Step("The relation: q = [e sin(phi/2); cos(phi/2)], scalar last "
                 "(M&C Eq. 2.124). It uses the half angle.", "", None),
            Step(f"Half angle: phi/2 = {half:.0f} deg.",
                 "Give the half angle phi/2 in deg.", half, unit="deg", atol=0.01, rtol=0.0),
            Step(f"sin(phi/2) = {sc[0]:.4f} and cos(phi/2) = {sc[1]:.4f}.",
                 "Give sin(phi/2) and cos(phi/2) as two numbers.", sc, atol=1e-3, rtol=0.0),
            Step(f"Vector part = e sin(phi/2) = {_v(q[:3])}; scalar part q4 = cos(phi/2) = "
                 f"{q[3]:.4f}. So q = {_v(q)}. Check: the norm is 1.",
                 "Give q = [q1, q2, q3, q4].", q, atol=1e-3, rtol=0.0),
        ],
        source="Markley & Crassidis, Eq. 2.124.",
    )


# REVIEW (DID-06): worked example draft of 2026-12-18; check it against
# Vallado §8.5, p. 529 (as cited in lessons/m01/L4).
def m01_l4(rng) -> Example:
    h1 = float(rng.choice([2.0, 5.0, 10.0, 20.0]))
    k = float(rng.choice([2.0, 4.0, 5.0, 10.0]))
    shrink = bool(rng.integers(0, 2))
    h2 = h1 / k if shrink else h1 * 2.0
    e1 = float(rng.choice([1.0, 2.0, 3.0, 5.0, 8.0])) * 10.0 ** -int(rng.integers(5, 9))
    ratio = h2 / h1
    factor = ratio ** 4
    e2 = e1 * factor
    return Example(
        lesson="m01.L4", concept="m01.integration",
        title="estimate the error of a new step size",
        problem=(f"You integrate a smooth ODE over a fixed time span with classic RK4. "
                 f"With step h = {h1:g} s the global error is {e1:.1e}.\n"
                 f"Estimate the global error with step h = {h2:g} s."),
        steps=[
            Step("Classic RK4 is a fourth-order method: its global error scales with h^p, "
                 "p = 4 (Vallado §8.5, p. 529).",
                 "Give the order p of classic RK4.", 4.0, atol=1e-9, rtol=0.0),
            Step(f"Step ratio: new h / old h = {h2:g} / {h1:g} = {ratio:g}.",
                 "Give the step ratio (new h / old h).", ratio, rtol=1e-6),
            Step(f"Error factor = (step ratio)^p = {ratio:g}^4 = {factor:.6g}.",
                 "Give the error factor (step ratio)^p.", factor, rtol=1e-3),
            Step(f"New error = {e1:.1e} × {factor:.6g} = {e2:.3e}. This is an estimate "
                 "from the scaling rule, not an exact value.",
                 "Give the new global error.", e2, rtol=2e-3),
        ],
        source="Vallado, §8.5, p. 529.",
    )


EXAMPLES = {
    "m01.L1": m01_l1,
    "m01.L3": m01_l3,
    "m01.L4": m01_l4,
}
