"""Read a typed math expression without running it as Python code.

``sympy.sympify`` evaluates its input with ``eval``. Typed answers and
derivation results come from the learner, and sometimes from a file (the
grade-derivation skill copies an expression from a submitted photo or
LaTeX file). This parser accepts only arithmetic: numbers, names, the
operators ``+ - * / ^ **``, brackets and commas. It refuses attribute
access, double underscores, unknown functions and very large powers.
"""

from __future__ import annotations

import io
import re
import tokenize

import sympy as sp
from sympy.core.function import AppliedUndef
from sympy.parsing.sympy_parser import auto_number, auto_symbol, convert_xor, parse_expr

MAX_LENGTH = 500          # characters
MAX_EXPONENT = 1000       # |exponent| of a power of two numbers

_CHARS = re.compile(r"[A-Za-z0-9_+\-*/^()., \t]*")
_TRANSFORMS = (auto_symbol, auto_number, convert_xor)
# The names sympy's parser needs to build numbers and symbols. No builtins.
_BASE = {"__builtins__": {}, "Integer": sp.Integer, "Float": sp.Float,
         "Rational": sp.Rational, "Symbol": sp.Symbol, "Function": sp.Function,
         "Add": sp.Add, "Mul": sp.Mul, "Pow": sp.Pow}


class ParseError(ValueError):
    """The text is not an arithmetic expression that the checker can read."""


def _check_text(text: str) -> None:
    if len(text) > MAX_LENGTH:
        raise ParseError(f"the expression is longer than {MAX_LENGTH} characters")
    if not _CHARS.fullmatch(text):
        bad = sorted({c for c in text if not _CHARS.fullmatch(c)})
        raise ParseError(f"character(s) {' '.join(bad)} not allowed; use + - * / ^ ( ) and numbers")
    if "__" in text:
        raise ParseError("'__' is not allowed")
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        raise ParseError("brackets do not match") from None
    for tok in tokens:
        if tok.type == tokenize.OP and tok.string == ".":
            raise ParseError("'.' is allowed only in numbers such as 0.5")
        if tok.type == tokenize.NAME and tok.string in {"lambda", "import", "and", "or", "not",
                                                        "if", "else", "for", "in", "is"}:
            raise ParseError(f"{tok.string!r} is not allowed")


def _check_powers(expr: sp.Basic) -> None:
    for node in sp.preorder_traversal(expr):
        if isinstance(node, sp.Pow) and not node.exp.free_symbols:
            if node.exp.is_Atom:
                size = abs(node.exp)
            else:
                size = abs(sp.N(node.exp, 5))
            if size.is_finite is False or size > MAX_EXPONENT:
                raise ParseError(f"a power with an exponent above {MAX_EXPONENT} is not allowed")


def _hint(text: str) -> str:
    if re.search(r"[0-9)]\s*[A-Za-z(]", text) or re.search(r"[A-Za-z0-9_)]\s+[A-Za-z(]", text):
        return "; write products with *, e.g. 2*phi"
    return ""


def parse(text: str, names: dict[str, sp.Basic]) -> sp.Expr:
    """Parse ``text``. ``names`` maps allowed names to sympy objects.

    A name that is not in ``names`` becomes a plain symbol (the caller
    reports it as unknown). A call of a name that is not a known function
    raises ``ParseError``.
    """
    text = text.strip()
    if not text:
        raise ParseError("empty expression")
    _check_text(text)
    glb = dict(_BASE)
    try:
        raw = parse_expr(text, local_dict=dict(names), global_dict=glb,
                         transformations=_TRANSFORMS, evaluate=False)
    except (SyntaxError, TypeError, ValueError, AttributeError, sp.SympifyError):
        raise ParseError(f"could not read {text!r}{_hint(text)}") from None
    if not isinstance(raw, sp.Basic):
        raise ParseError(f"{text!r} is not a mathematical expression")
    _check_powers(raw)
    try:
        expr = parse_expr(text, local_dict=dict(names), global_dict=dict(_BASE),
                          transformations=_TRANSFORMS)
    except (SyntaxError, TypeError, ValueError, AttributeError, ZeroDivisionError,
            OverflowError, sp.SympifyError):
        raise ParseError(f"could not read {text!r}{_hint(text)}") from None
    if not isinstance(expr, sp.Expr):
        raise ParseError(f"{text!r} is not a mathematical expression")
    calls = sorted({str(f.func) for f in expr.atoms(AppliedUndef)})
    if calls:
        known = sorted(k for k, v in names.items() if callable(v) and not isinstance(v, sp.Basic))
        raise ParseError(f"unknown function(s) {', '.join(calls)}; known: {', '.join(known)}")
    return expr
