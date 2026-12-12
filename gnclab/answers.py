"""Parse and compare numeric answers typed by the learner."""

from __future__ import annotations

import re

import numpy as np
import sympy as sp

from gnclab import safeparse

_ALLOWED = {
    "pi": sp.pi, "sqrt": sp.sqrt, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan, "atan2": sp.atan2,
    "exp": sp.exp, "log": sp.log, "deg": sp.pi / 180,
}


class AnswerError(ValueError):
    """The text could not be read as a number or a vector."""


def _to_float(token: str) -> float:
    try:
        value = safeparse.parse(token, _ALLOWED)
    except safeparse.ParseError as exc:
        raise AnswerError(str(exc)) from None
    if value.free_symbols:
        names = ", ".join(sorted(str(s) for s in value.free_symbols))
        raise AnswerError(f"unknown name(s) {names}; allowed: {', '.join(_ALLOWED)}")
    try:
        number = complex(sp.N(value))
    except (TypeError, ValueError, OverflowError) as exc:
        raise AnswerError(f"cannot read {token!r} as a number") from exc
    if number.imag != 0 or not np.isfinite(number.real):
        raise AnswerError(f"{token!r} is not a finite real number")
    return number.real


# "30 deg" and "30deg" mean 30*deg.
_DEG = re.compile(r"(?<=[0-9.)])\s*deg\b")


def parse(text: str) -> np.ndarray:
    """Read '0.5', 'sqrt(2)/2', '[1, 2, 3]' or '1 2 3' as a float array."""
    text = _DEG.sub("*deg", text.strip())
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
    atol: float | np.ndarray = 0.0,
    rtol: float = 2e-3,
    sign_ambiguous: bool = False,
    period: float | None = None,
) -> bool:
    """True if ``given`` equals ``expected`` within tolerance.

    Each component may differ from the truth by ``rtol * |truth| + atol``.
    The default is relative only (``atol = 0``): a wrong order of magnitude
    or a lost factor of 2 is never accepted, however small the answer.
    Give an ``atol`` only where the truth can be zero (or a component of a
    vector answer can be much smaller than the others).

    ``sign_ambiguous`` accepts ``-expected`` too (a quaternion and its
    negative describe the same attitude).

    ``period`` (for example 360 for an angle in deg) compares angles on the
    circle: 180 and -179.995 differ by 0.005, not by 359.995. The tolerance
    is still ``rtol * |truth| + atol``.
    """
    expected = np.atleast_1d(np.asarray(expected, dtype=float))
    given = np.atleast_1d(np.asarray(given, dtype=float))
    if given.shape != expected.shape:
        return False
    for target in ([expected, -expected] if sign_ambiguous else [expected]):
        if period:
            diff = (given - target + period / 2) % period - period / 2
            if np.all(np.abs(diff) <= atol + rtol * np.abs(target)):
                return True
        elif np.allclose(given, target, atol=atol, rtol=rtol):
            return True
    return False


def _fmt_one(x: float, tol: float) -> str:
    """Print ``x`` with enough digits that rounding uses at most tol / 10."""
    if x == 0 or (tol > 0 and abs(x) <= tol / 10):
        return "0"
    exp = int(np.floor(np.log10(abs(x))))
    decimals = int(np.ceil(np.log10(5.0 / tol))) if tol > 0 else 15
    sig = min(max(exp + decimals + 1, 4), 16)
    if -4 <= exp < 7:
        return f"{x:.{max(sig - exp - 1, 0)}f}"
    return f"{x:.{sig - 1}e}"


def fmt(
    value: np.ndarray | float,
    atol: float | np.ndarray = 0.0,
    rtol: float = 2e-3,
) -> str:
    """Print an answer precisely enough that the printed value is accepted."""
    arr = np.atleast_1d(np.asarray(value, dtype=float))
    tol = np.broadcast_to(np.asarray(atol, dtype=float), arr.shape) + rtol * np.abs(arr)
    parts = [_fmt_one(float(x), float(t)) for x, t in zip(arr, tol)]
    return parts[0] if len(parts) == 1 else "[" + ", ".join(parts) + "]"


def _num(x: float) -> str:
    return f"{x:g}"


def tolerance_text(atol: float | np.ndarray, rtol: float, unit: str = "") -> str:
    """The accepted error in words, for example "within 0.2 % of the answer"."""
    arr = np.atleast_1d(np.asarray(atol, dtype=float))
    unit = f" {unit}" if unit else ""
    if arr.size > 1 and np.any(arr != arr[0]):
        abs_part = "[" + ", ".join(_num(a) for a in arr) + "]" + unit
    else:
        abs_part = _num(float(arr[0])) + unit
    has_abs = bool(np.any(arr > 0))
    if rtol > 0 and has_abs:
        return f"within {_num(rtol * 100)} % of the answer + {abs_part}"
    if rtol > 0:
        return f"within {_num(rtol * 100)} % of the answer"
    return f"within ±{abs_part}"
