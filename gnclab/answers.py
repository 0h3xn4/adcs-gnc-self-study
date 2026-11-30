"""Parse and compare numeric answers typed by the learner."""

from __future__ import annotations

import re

import numpy as np
import sympy as sp

_ALLOWED = {
    "pi": sp.pi, "sqrt": sp.sqrt, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan, "atan2": sp.atan2,
    "exp": sp.exp, "log": sp.log, "deg": sp.pi / 180,
}


class AnswerError(ValueError):
    """The text could not be read as a number or a vector."""


def _to_float(token: str) -> float:
    try:
        value = sp.sympify(token.replace("^", "**"), locals=_ALLOWED)
        return float(sp.N(value))
    except (sp.SympifyError, TypeError, ValueError) as exc:
        raise AnswerError(f"cannot read {token!r} as a number") from exc


def parse(text: str) -> np.ndarray:
    """Read '0.5', 'sqrt(2)/2', '[1, 2, 3]' or '1 2 3' as a float array."""
    text = text.strip()
    if text.startswith("[") and text.endswith("]"):
        text = text[1:-1].strip()
    if not text:
        raise AnswerError("empty answer")
    if "," in text or ";" in text:
        tokens = [t for t in re.split(r"[;,]", text) if t.strip()]
    else:
        tokens = text.split()
    return np.array([_to_float(t.strip()) for t in tokens], dtype=float)


def matches(
    given: np.ndarray,
    expected: np.ndarray | float,
    atol: float = 2e-3,
    rtol: float = 2e-3,
    sign_ambiguous: bool = False,
) -> bool:
    """True if ``given`` equals ``expected`` within tolerance.

    ``sign_ambiguous`` accepts ``-expected`` too (a quaternion and its
    negative describe the same attitude).
    """
    expected = np.atleast_1d(np.asarray(expected, dtype=float))
    given = np.atleast_1d(np.asarray(given, dtype=float))
    if given.shape != expected.shape:
        return False
    if np.allclose(given, expected, atol=atol, rtol=rtol):
        return True
    return sign_ambiguous and np.allclose(given, -expected, atol=atol, rtol=rtol)


def fmt(value: np.ndarray | float, digits: int = 4) -> str:
    arr = np.atleast_1d(np.asarray(value, dtype=float))
    parts = [f"{x:.{digits}f}" for x in arr]
    return parts[0] if len(parts) == 1 else "[" + ", ".join(parts) + "]"
