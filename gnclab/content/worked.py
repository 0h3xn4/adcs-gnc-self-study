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

from gnclab.worked import Example, Given, Step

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


def _sum(terms) -> str:
    """-0.1988 + 0.1007 - 0.0021: a sum of numbers with plain signs."""
    out = f"{float(terms[0]):.4f}"
    for t in terms[1:]:
        out += f" {'-' if t < 0 else '+'} {abs(float(t)):.4f}"
    return out


# REVIEW (DID-06): worked example draft of 2026-12-18 (layout 2026-12-19); check it
# against M&C Eq. 2.47 and p. 55 (as cited in lessons/m01/L1).
def m01_l1(rng) -> Example:
    a = float(rng.integers(15, 75))
    # Inputs are printed with 4 decimals and the answer uses the printed values.
    A_CB = np.round(_random_dcm(rng), 4)
    i, j = int(rng.integers(0, 3)), int(rng.integers(0, 2))   # column 3 of R3 is trivial
    col = np.round(_r3(a * D2R)[:, j], 4)
    row = A_CB[i]
    terms = np.round(row * col, 4)
    val = float(terms.sum())            # the sum of the printed products
    r, c = i + 1, j + 1
    el = f"A_CN({r},{c})"
    products = " + ".join(f"({x:+.4f})({y:+.4f})" for x, y in zip(row, col))
    return Example(
        lesson="m01.L1", concept="m01.composition",
        title="compose two rotations",
        given=[Given("A_BN", f"R_3({a:.0f}°)"), Given("A_CB", A_CB)],
        find=f"{el}, the element in row {r}, column {c} of A_CN",
        answer=f"{el} = {val:+.4f}",
        steps=[
            Step("Put the rotations in order", "A_CN = A_CB A_BN",
                 work=["The newest rotation stands on the left.",
                       "The inner subscripts (B) cancel."]),
            Step("Pick one row and one column",
                 f"{el} = (row {r} of A_CB) · (column {c} of A_BN)",
                 work=["Each element of A_CB A_BN is a row of A_CB times a column of A_BN."]),
            Step(f"Write column {c} of A_BN", _v(col),
                 f"Give column {c} of A_BN = R_3({a:.0f}°) as three numbers.", col,
                 work=[f"A_BN = R_3({a:.0f}°). Use the R_3 matrix of the lesson."],
                 atol=1e-3, rtol=0.0),
            Step("Take the dot product", f"{el} = {val:+.4f}",
                 f"Give {el}, the element in row {r}, column {c} of A_CN.", val,
                 work=[f"Row {r} of A_CB = {_v(row)}",
                       "Multiply entry by entry, then add:",
                       products,
                       "= " + _sum(terms)],
                 atol=1e-3, rtol=0.0),
        ],
        source="Markley & Crassidis, Eq. 2.47 (composition) and p. 55 (R_3).",
    )


# Unit axes with short exact components, so the arithmetic stays readable.
_AXES = [np.array(v, float) / n for v, n in [
    ((1, 2, 2), 3), ((2, -1, 2), 3), ((-2, 2, 1), 3), ((0, 3, 4), 5), ((3, 0, -4), 5),
    ((4, -3, 0), 5)]]


# REVIEW (DID-06): worked example draft of 2026-12-18 (layout 2026-12-19); check it
# against M&C Eq. 2.124 (as cited in lessons/m01/L3).
def m01_l3(rng) -> Example:
    e = _AXES[int(rng.integers(0, len(_AXES)))]
    phi = float(rng.choice([40, 70, 100, 110, 130, 140, 160]))
    half = phi / 2
    sc = np.array([np.sin(half * D2R), np.cos(half * D2R)])
    q = np.concatenate([e * sc[0], [sc[1]]])
    return Example(
        lesson="m01.L3", concept="m01.quat-def",
        title="quaternion from axis and angle",
        given=[Given("phi", f"{phi:.0f}°", "rotation angle"),
               Given("e", _v(e), "unit axis")],
        find="q = [q1, q2, q3, q4], scalar part last",
        answer=f"q = {_v(q)}",
        steps=[
            Step("Write the relation", "q = [e sin(phi/2); cos(phi/2)]",
                 work=["It uses the half angle.", "The scalar part q4 is last."]),
            Step("Halve the angle", f"phi/2 = {half:.0f}°",
                 "Give the half angle phi/2 in deg.", half, unit="deg", atol=0.01, rtol=0.0),
            Step("Take the sine and the cosine",
                 f"sin(phi/2) = {sc[0]:.4f},  cos(phi/2) = {sc[1]:.4f}",
                 "Give sin(phi/2) and cos(phi/2) as two numbers.", sc, atol=1e-3, rtol=0.0),
            Step("Build q", f"q = {_v(q)}",
                 "Give q = [q1, q2, q3, q4].", q,
                 work=[f"Vector part: e sin(phi/2) = {_v(q[:3])}",
                       f"Scalar part: q4 = cos(phi/2) = {q[3]:.4f}"],
                 note="Check: the norm of q is 1.", atol=1e-3, rtol=0.0),
        ],
        source="Markley & Crassidis, Eq. 2.124.",
    )


# REVIEW (DID-06): worked example draft of 2026-12-18 (layout 2026-12-19); check it
# against Vallado §8.5, p. 529 (as cited in lessons/m01/L4).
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
        given=[Given("", "classic RK4 on a smooth ODE over a fixed time span"),
               Given("h_old", f"{h1:g} s", "old step"),
               Given("e_old", f"{e1:.1e}", "global error with h_old"),
               Given("h_new", f"{h2:g} s", "new step")],
        find="e_new, the global error with h_new (an estimate)",
        answer=f"e_new ≈ {e2:.3e}",
        steps=[
            Step("Find the order p", "p = 4",
                 "Give the order p of classic RK4.", 4.0,
                 work=["Classic RK4 is a fourth-order method.",
                       "Its global error scales with h^p."],
                 atol=1e-9, rtol=0.0),
            Step("Find the step ratio", f"h_new / h_old = {h2:g} / {h1:g} = {ratio:g}",
                 "Give the step ratio h_new / h_old.", ratio, rtol=1e-6),
            Step("Find the error factor", f"(h_new / h_old)^p = {ratio:g}^4 = {factor:.6g}",
                 "Give the error factor (h_new / h_old)^p.", factor, rtol=1e-3),
            Step("Scale the error", f"e_new = {e1:.1e} × {factor:.6g} = {e2:.3e}",
                 "Give the new global error e_new.", e2,
                 work=["e_new = e_old × error factor"],
                 note="This is an estimate from the scaling rule, not an exact value.",
                 rtol=2e-3),
        ],
        source="Vallado, §8.5, p. 529.",
    )


EXAMPLES = {
    "m01.L1": m01_l1,
    "m01.L3": m01_l3,
    "m01.L4": m01_l4,
}
